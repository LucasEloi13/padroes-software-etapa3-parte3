"""Adaptadores falsos das portas de saída, usados nos testes do core.

São outra implementação das mesmas interfaces: guardam tudo em memória.
É a prova de que o core não depende do banco de dados nem de serviços externos.
"""

from decimal import Decimal

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.jogo import Jogo
from locadora.core.dominio.locacao import Locacao, StatusLocacao
from locadora.core.dominio.reserva import Reserva, StatusReserva
from locadora.core.porta.saida import (
    CompartilhadorRedeSocial,
    GatewayDePagamento,
    RedeSocial,
    RepositorioDeCliente,
    RepositorioDeJogo,
    RepositorioDeLocacao,
    RepositorioDeReserva,
    ResultadoPagamento,
    ServicoDeNotificacao,
)


class RepositorioDeClienteEmMemoria(RepositorioDeCliente):
    def __init__(self):
        self._dados: dict[int, Cliente] = {}
        self._sequencia = 0

    def salvar(self, cliente: Cliente) -> Cliente:
        if cliente.id is None:
            self._sequencia += 1
        id = cliente.id or self._sequencia
        salvo = Cliente(id, cliente.nome, cliente.email, cliente.telefone, cliente.senha)
        self._dados[id] = salvo
        return salvo

    def buscar_por_id(self, id: int) -> Cliente | None:
        return self._dados.get(id)

    def existe_por_email(self, email: str) -> bool:
        return any(c.email == email for c in self._dados.values())

    def listar_todos(self) -> list[Cliente]:
        return list(self._dados.values())


class RepositorioDeJogoEmMemoria(RepositorioDeJogo):
    """Guarda cópias, como um banco faria: mudar o objeto devolvido não muda o que está salvo."""

    def __init__(self):
        self._dados: dict[int, Jogo] = {}
        self._sequencia = 0
        self._sequencia_jogo_plataforma = 0

    def salvar(self, jogo: Jogo) -> Jogo:
        if jogo.id is None:
            self._sequencia += 1
        copia = Jogo(jogo.id or self._sequencia, jogo.titulo)
        for jp in jogo.plataformas:
            if jp.id is None:
                self._sequencia_jogo_plataforma += 1
            copia.adicionar_plataforma(jp.id or self._sequencia_jogo_plataforma, jp.plataforma,
                                       jp.preco_diario, jp.quantidade_disponivel)
        self._dados[copia.id] = copia
        return self._copiar(copia)

    def buscar_por_id(self, id: int) -> Jogo | None:
        jogo = self._dados.get(id)
        return self._copiar(jogo) if jogo else None

    def listar_todos(self) -> list[Jogo]:
        return [self._copiar(j) for j in self._dados.values()]

    @staticmethod
    def _copiar(jogo: Jogo) -> Jogo:
        copia = Jogo(jogo.id, jogo.titulo)
        for jp in jogo.plataformas:
            copia.adicionar_plataforma(jp.id, jp.plataforma, jp.preco_diario, jp.quantidade_disponivel)
        return copia


class RepositorioDeLocacaoEmMemoria(RepositorioDeLocacao):
    def __init__(self):
        self._dados: dict[int, Locacao] = {}
        self._sequencia = 0

    def salvar(self, locacao: Locacao) -> Locacao:
        if locacao.id is None:
            self._sequencia += 1
        id = locacao.id or self._sequencia
        self._dados[id] = self._copiar(id, locacao)
        return self._copiar(id, locacao)

    def buscar_por_id(self, id: int) -> Locacao | None:
        locacao = self._dados.get(id)
        return self._copiar(id, locacao) if locacao else None

    def buscar_por_status(self, status: StatusLocacao) -> list[Locacao]:
        return [self._copiar(l.id, l) for l in self._dados.values() if l.status == status]

    def buscar_por_cliente(self, cliente_id: int) -> list[Locacao]:
        return [self._copiar(l.id, l) for l in self._dados.values() if l.cliente.id == cliente_id]

    def listar_todas(self) -> list[Locacao]:
        return [self._copiar(l.id, l) for l in self._dados.values()]

    @staticmethod
    def _copiar(id: int, l: Locacao) -> Locacao:
        return Locacao(id, l.cliente, l.data, l.status, list(l.itens))


class RepositorioDeReservaEmMemoria(RepositorioDeReserva):
    def __init__(self):
        self._dados: dict[int, Reserva] = {}
        self._sequencia = 0

    def salvar(self, reserva: Reserva) -> Reserva:
        if reserva.id is None:
            self._sequencia += 1
        id = reserva.id or self._sequencia
        salva = Reserva(id, reserva.cliente, reserva.jogo_plataforma, reserva.data, reserva.status)
        self._dados[id] = salva
        return salva

    def buscar_ativas_por_jogo_plataforma(self, jogo_plataforma_id: int) -> list[Reserva]:
        return [r for r in self._dados.values()
                if r.status == StatusReserva.ATIVA and r.jogo_plataforma.id == jogo_plataforma_id]

    def todas(self) -> list[Reserva]:
        return list(self._dados.values())


class NotificacoesFalsas(ServicoDeNotificacao):
    def __init__(self):
        self.enviadas: list[str] = []

    def enviar(self, email: str, assunto: str, mensagem: str) -> None:
        self.enviadas.append(f"{email} | {assunto} | {mensagem}")


class PagamentoFalso(GatewayDePagamento):
    def __init__(self):
        self.aprovar = True

    def processar(self, locacao_id: int, valor: Decimal) -> ResultadoPagamento:
        return ResultadoPagamento(self.aprovar, f"TX-{locacao_id}" if self.aprovar else None)


class RedeSocialFalsa(CompartilhadorRedeSocial):
    def compartilhar(self, rede: RedeSocial, mensagem: str) -> str:
        return f"{rede}:{mensagem}"
