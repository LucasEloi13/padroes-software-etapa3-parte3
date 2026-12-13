from collections.abc import Callable
from datetime import date, timedelta
from decimal import Decimal

from locadora.core.dominio.excecoes import ErroDeNegocio, RecursoNaoEncontrado
from locadora.core.dominio.locacao import Locacao, StatusLocacao
from locadora.core.porta.entrada import LocacaoService
from locadora.core.porta.saida import (
    CompartilhadorRedeSocial,
    GatewayDePagamento,
    RedeSocial,
    RepositorioDeCliente,
    RepositorioDeJogo,
    RepositorioDeLocacao,
    ServicoDeNotificacao,
)
from locadora.core.servico.buscas import buscar_jogo
from locadora.core.servico.controle_de_estoque import ControleDeEstoque


class ServicoDeLocacao(LocacaoService):
    """Serviço de aplicação: implementa a porta de entrada usando só portas de saída.

    Não sabe se o banco é SQLite, Postgres ou uma lista em memória,
    nem se quem chama é uma API REST, um agendador ou um teste.
    """

    
    def __init__(self, repositorio_de_locacao: RepositorioDeLocacao,
                 repositorio_de_jogo: RepositorioDeJogo,
                 repositorio_de_cliente: RepositorioDeCliente,
                 gateway_de_pagamento: GatewayDePagamento,
                 servico_de_notificacao: ServicoDeNotificacao,
                 compartilhador_rede_social: CompartilhadorRedeSocial,
                 controle_de_estoque: ControleDeEstoque,
                 relogio: Callable[[], date] = date.today):
        self._repositorio_de_locacao = repositorio_de_locacao
        self._repositorio_de_jogo = repositorio_de_jogo
        self._repositorio_de_cliente = repositorio_de_cliente
        self._gateway_de_pagamento = gateway_de_pagamento
        self._servico_de_notificacao = servico_de_notificacao
        self._compartilhador_rede_social = compartilhador_rede_social
        self._controle_de_estoque = controle_de_estoque
        self._hoje = relogio

    # ------------------------------------------------ casos de uso da Etapa 01

    def criar_locacao(self, cliente_id: int) -> Locacao:
        cliente = self._repositorio_de_cliente.buscar_por_id(cliente_id)
        if cliente is None:
            raise RecursoNaoEncontrado("cliente.nao.encontrado", cliente_id)
        locacao = Locacao.nova(cliente, self._hoje())  # registra a data atual
        return self._repositorio_de_locacao.salvar(locacao)

    def adicionar_jogo_a_locacao(self, locacao_id: int, jogo_id: int, plataforma_id: int,
                                 dias: int, quantidade: int = 1) -> Locacao:
        locacao = self.buscar_locacao(locacao_id)
        jogo_plataforma = buscar_jogo(self._repositorio_de_jogo, jogo_id).buscar_plataforma(plataforma_id)
        locacao.adicionar_jogo(jogo_plataforma, dias, quantidade)  # o State recusa se não estiver aberta
        jogo_plataforma.retirar_do_estoque(quantidade)  # recusa se não houver cópias suficientes
        self._repositorio_de_jogo.salvar(jogo_plataforma.jogo)
        return self._repositorio_de_locacao.salvar(locacao)

    def remover_jogo_da_locacao(self, locacao_id: int, jogo_id: int, plataforma_id: int) -> Locacao:
        locacao = self.buscar_locacao(locacao_id)
        removido = locacao.remover_jogo(jogo_id, plataforma_id)  # o State recusa se não estiver aberta
        salva = self._repositorio_de_locacao.salvar(locacao)
        self._controle_de_estoque.devolver(jogo_id, plataforma_id, removido.quantidade)
        return salva

    def calcular_custo_total(self, locacao_id: int) -> Decimal:
        return self.buscar_locacao(locacao_id).calcular_custo()

    def buscar_locacao(self, locacao_id: int) -> Locacao:
        locacao = self._repositorio_de_locacao.buscar_por_id(locacao_id)
        if locacao is None:
            raise RecursoNaoEncontrado("locacao.nao.encontrada", locacao_id)
        return locacao

    def listar_locacoes(self) -> list[Locacao]:
        return self._repositorio_de_locacao.listar_todas()

    # ------------------------------------------------ mudanças de estado (State)

    def pagar_locacao(self, locacao_id: int) -> Locacao:
        locacao = self.buscar_locacao(locacao_id)
        valor = locacao.calcular_custo()
        locacao.pagar()  # o State valida se pode pagar antes de cobrar
        resultado = self._gateway_de_pagamento.processar(locacao_id, valor)
        if not resultado.aprovado:
            raise ErroDeNegocio("pagamento.recusado")
        salva = self._repositorio_de_locacao.salvar(locacao)
        self._servico_de_notificacao.enviar(
            salva.cliente.email,
            "Pagamento confirmado",
            f"Olá {salva.cliente.nome}, recebemos o pagamento de R$ {valor} "
            f"da locação #{salva.id}. Código: {resultado.codigo_transacao}",
        )
        return salva

    def devolver_locacao(self, locacao_id: int) -> Locacao:
        locacao = self.buscar_locacao(locacao_id)
        locacao.devolver()
        salva = self._repositorio_de_locacao.salvar(locacao)
        self._devolver_itens_ao_estoque(salva)
        return salva

    def cancelar_locacao(self, locacao_id: int) -> Locacao:
        locacao = self.buscar_locacao(locacao_id)
        locacao.cancelar()
        salva = self._repositorio_de_locacao.salvar(locacao)
        self._devolver_itens_ao_estoque(salva)
        return salva

    # ------------------------------------------------ Etapa 02

    def compartilhar_locacao(self, locacao_id: int, rede: RedeSocial) -> str:
        locacao = self.buscar_locacao(locacao_id)
        if not locacao.foi_paga():
            raise ErroDeNegocio("locacao.compartilhar.nao.paga")
        titulos = ", ".join(item.jogo_plataforma.jogo.titulo for item in locacao.itens)
        mensagem = f"Acabei de alugar {titulos} na Locadora de Jogos!"
        return self._compartilhador_rede_social.compartilhar(rede, mensagem)

    def enviar_lembretes_de_devolucao(self) -> int:
        """Avisa sobre itens que vencem amanhã ou que já venceram."""
        limite = self._hoje() + timedelta(days=1)
        enviados = 0
        for locacao in self._repositorio_de_locacao.buscar_por_status(StatusLocacao.PAGA):
            for item in locacao.itens:
                prazo = item.calcular_data_de_devolucao(locacao.data)
                if prazo <= limite:
                    self._servico_de_notificacao.enviar(
                        locacao.cliente.email,
                        "Lembrete de devolução",
                        f"Olá {locacao.cliente.nome}, o jogo {item.descricao()} da locação "
                        f"#{locacao.id} deve ser devolvido até {prazo.strftime('%d/%m/%Y')}.",
                    )
                    enviados += 1
        return enviados

    def _devolver_itens_ao_estoque(self, locacao: Locacao) -> None:
        for item in locacao.itens:
            self._controle_de_estoque.devolver(item.jogo_plataforma.jogo.id,
                                               item.jogo_plataforma.plataforma.id,
                                               item.quantidade)
