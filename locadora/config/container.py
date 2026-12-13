"""Composição da aplicação: o ÚNICO lugar que liga as portas aos adaptadores.

O core não sabe quais adaptadores existem;
é aqui que se decide, por exemplo, que o RepositorioDeLocacao será o de SQL
e que o GatewayDePagamento será o fake.
"""

from locadora.adaptador.entrada.agendador.lembrete_de_devolucao import LembreteDeDevolucaoAgendador
from locadora.adaptador.saida.log.log_de_disponibilidade import LogDeDisponibilidadeObserver
from locadora.adaptador.saida.notificacao.email_fake import NotificacaoPorEmailFake
from locadora.adaptador.saida.pagamento.gateway_fake import GatewayDePagamentoFake
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.adaptador.saida.persistencia.repositorios import (
    RepositorioDeAvaliacaoSql,
    RepositorioDeClienteSql,
    RepositorioDeConsoleSql,
    RepositorioDeJogoSql,
    RepositorioDeLocacaoSql,
    RepositorioDePlataformaSql,
    RepositorioDeReservaSql,
)
from locadora.adaptador.saida.redesocial.compartilhador_por_link import CompartilhadorPorLink
from locadora.adaptador.saida.seguranca.criptografia_bcrypt import CriptografiaBCrypt
from locadora.config.configuracoes import Configuracoes
from locadora.core.observer import AvisoDeReservaObserver, NotificadorDeDisponibilidade
from locadora.core.servico.controle_de_estoque import ControleDeEstoque
from locadora.core.servico.servico_de_avaliacao import ServicoDeAvaliacao
from locadora.core.servico.servico_de_cliente import ServicoDeCliente
from locadora.core.servico.servico_de_console import ServicoDeConsole
from locadora.core.servico.servico_de_jogo import ServicoDeJogo
from locadora.core.servico.servico_de_locacao import ServicoDeLocacao
from locadora.core.servico.servico_de_reserva import ServicoDeReserva


class Container:
    def __init__(self, config: Configuracoes):
        # ---------------- adaptadores de saída
        self.banco = Banco(config.url_do_banco)
        repositorio_de_locacao = RepositorioDeLocacaoSql(self.banco)
        repositorio_de_jogo = RepositorioDeJogoSql(self.banco)
        repositorio_de_plataforma = RepositorioDePlataformaSql(self.banco)
        repositorio_de_cliente = RepositorioDeClienteSql(self.banco)
        repositorio_de_console = RepositorioDeConsoleSql(self.banco)
        repositorio_de_avaliacao = RepositorioDeAvaliacaoSql(self.banco)
        repositorio_de_reserva = RepositorioDeReservaSql(self.banco)

        notificacao = NotificacaoPorEmailFake()
        pagamento = GatewayDePagamentoFake()
        rede_social = CompartilhadorPorLink()
        criptografia = CriptografiaBCrypt()

        # ---------------- Observer (subject + 2 observadores)
        notificador = NotificadorDeDisponibilidade()
        notificador.registrar(AvisoDeReservaObserver(repositorio_de_reserva, notificacao))
        notificador.registrar(LogDeDisponibilidadeObserver())
        estoque = ControleDeEstoque(repositorio_de_jogo, notificador)

        # ---------------- serviços do core (implementam as portas de entrada)
        self.locacao_service = ServicoDeLocacao(
            repositorio_de_locacao, repositorio_de_jogo, repositorio_de_cliente, pagamento, notificacao,
            rede_social, estoque)
        self.jogo_service = ServicoDeJogo(repositorio_de_jogo, repositorio_de_plataforma, estoque)
        self.cliente_service = ServicoDeCliente(repositorio_de_cliente, repositorio_de_locacao,
                                                repositorio_de_console, criptografia)
        self.console_service = ServicoDeConsole(repositorio_de_console, repositorio_de_cliente)
        self.avaliacao_service = ServicoDeAvaliacao(repositorio_de_avaliacao, repositorio_de_jogo,
                                                    repositorio_de_cliente, repositorio_de_locacao, rede_social)
        self.reserva_service = ServicoDeReserva(repositorio_de_reserva, repositorio_de_jogo, repositorio_de_cliente)

        # ---------------- adaptador de entrada acionado pelo relógio
        self.agendador = LembreteDeDevolucaoAgendador(self.locacao_service, self.banco,
                                                      config.hora_dos_lembretes)
