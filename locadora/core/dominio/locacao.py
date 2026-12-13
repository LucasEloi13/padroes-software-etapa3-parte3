from __future__ import annotations

from abc import ABC
from datetime import date, timedelta
from decimal import Decimal
from enum import StrEnum

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.dominio.jogo import JogoPlataforma
from locadora.core.dominio.preco import EstrategiaDePreco, escolher_estrategia


class ItemLocacao:
    """Um jogo dentro da locação, com a plataforma e os dias escolhidos."""

    def __init__(self, jogo_plataforma: JogoPlataforma, preco_diario: Decimal, dias: int, quantidade: int):
        if jogo_plataforma is None:
            raise ErroDeNegocio("locacao.item.jogo.obrigatorio")
        if dias < 1:
            raise ErroDeNegocio("locacao.item.dias.invalido")
        if quantidade < 1:
            raise ErroDeNegocio("locacao.item.quantidade.invalida")
        self.jogo_plataforma = jogo_plataforma
        self.preco_diario = Decimal(preco_diario)  # preço congelado no momento da locação
        self.dias = dias
        self.quantidade = quantidade

    @staticmethod
    def novo(jogo_plataforma: JogoPlataforma, dias: int, quantidade: int) -> ItemLocacao:
        return ItemLocacao(jogo_plataforma, jogo_plataforma.preco_diario, dias, quantidade)

    def estrategia_de_preco(self) -> EstrategiaDePreco:
        return escolher_estrategia(self.dias)

    def calcular_custo(self) -> Decimal:
        return self.estrategia_de_preco().calcular(self)

    def descricao(self) -> str:
        jp = self.jogo_plataforma
        return f"{jp.jogo.titulo} ({jp.plataforma.nome}) x{self.quantidade} por {self.dias} dia(s)"

    def calcular_data_de_devolucao(self, data_da_locacao: date) -> date:
        return data_da_locacao + timedelta(days=self.dias)

    def eh_do_jogo(self, jogo_id: int, plataforma_id: int) -> bool:
        return (self.jogo_plataforma.jogo.id == jogo_id
                and self.jogo_plataforma.plataforma.id == plataforma_id)


class StatusLocacao(StrEnum):
    """Usado para salvar o estado no banco e recriar o objeto de estado ao carregar."""

    ABERTA = "ABERTA"
    PAGA = "PAGA"
    DEVOLVIDA = "DEVOLVIDA"
    CANCELADA = "CANCELADA"

    def criar_estado(self) -> EstadoLocacao:
        estados = {
            StatusLocacao.ABERTA: EstadoAberta,
            StatusLocacao.PAGA: EstadoPaga,
            StatusLocacao.DEVOLVIDA: EstadoDevolvida,
            StatusLocacao.CANCELADA: EstadoCancelada,
        }
        return estados[self]()


class Locacao:
    """Contexto do State: o comportamento depende do estado atual."""

    def __init__(self, id: int | None, cliente: Cliente, data: date,
                 status: StatusLocacao, itens: list[ItemLocacao] | None = None):
        if cliente is None:
            raise ErroDeNegocio("locacao.cliente.obrigatorio")
        if data is None:
            raise ErroDeNegocio("locacao.data.obrigatoria")
        self.id = id
        self.cliente = cliente
        self.data = data
        self._estado: EstadoLocacao = status.criar_estado()
        self._itens: list[ItemLocacao] = list(itens or [])

    @staticmethod
    def nova(cliente: Cliente, hoje: date) -> Locacao:
        """Toda locação nova começa ABERTA, com a data atual."""
        return Locacao(None, cliente, hoje, StatusLocacao.ABERTA)

    # As operações abaixo são repassadas ao estado atual (padrão State).
    # A Locacao não tem nenhum "if status == ..." espalhado.

    def adicionar_jogo(self, jogo_plataforma: JogoPlataforma, dias: int, quantidade: int) -> None:
        self._estado.adicionar_item(self, ItemLocacao.novo(jogo_plataforma, dias, quantidade))

    def remover_jogo(self, jogo_id: int, plataforma_id: int) -> ItemLocacao:
        return self._estado.remover_item(self, jogo_id, plataforma_id)

    def pagar(self) -> None:
        self._estado.pagar(self)

    def devolver(self) -> None:
        self._estado.devolver(self)

    def cancelar(self) -> None:
        self._estado.cancelar(self)

    # Métodos usados só pelos objetos de estado.

    def _incluir_item(self, novo_item: ItemLocacao) -> None:
        jogo_id = novo_item.jogo_plataforma.jogo.id
        plataforma_id = novo_item.jogo_plataforma.plataforma.id
        if any(item.eh_do_jogo(jogo_id, plataforma_id) for item in self._itens):
            raise ErroDeNegocio("locacao.jogo.duplicado")
        self._itens.append(novo_item)

    def _excluir_item(self, jogo_id: int, plataforma_id: int) -> ItemLocacao:
        for item in self._itens:
            if item.eh_do_jogo(jogo_id, plataforma_id):
                self._itens.remove(item)
                return item
        raise ErroDeNegocio("locacao.item.nao.encontrado")

    def _mudar_estado(self, novo_estado: EstadoLocacao) -> None:
        self._estado = novo_estado

    # Consultas

    def contem_jogo(self, jogo_id: int) -> bool:
        return any(item.jogo_plataforma.jogo.id == jogo_id for item in self._itens)

    def foi_paga(self) -> bool:
        return self.status in (StatusLocacao.PAGA, StatusLocacao.DEVOLVIDA)

    def calcular_custo(self) -> Decimal:
        return sum((item.calcular_custo() for item in self._itens), Decimal("0.00"))

    def descricao(self) -> str:
        return f"Locação #{self.id} de {self.data.strftime('%d/%m/%Y')}"

    @property
    def status(self) -> StatusLocacao:
        return self._estado.status

    @property
    def itens(self) -> tuple[ItemLocacao, ...]:
        return tuple(self._itens)


# ---------------------------------------------------------------------------
# Padrão State: cada estado da locação é uma classe.
# Por padrão toda operação é proibida; cada estado libera só o que pode.
# ---------------------------------------------------------------------------

class EstadoLocacao(ABC):
    status: StatusLocacao

    def adicionar_item(self, locacao: Locacao, item: ItemLocacao) -> None:
        raise self._operacao_invalida("adicionar jogo")

    def remover_item(self, locacao: Locacao, jogo_id: int, plataforma_id: int) -> ItemLocacao:
        raise self._operacao_invalida("remover jogo")

    def pagar(self, locacao: Locacao) -> None:
        raise self._operacao_invalida("pagar")

    def devolver(self, locacao: Locacao) -> None:
        raise self._operacao_invalida("devolver")

    def cancelar(self, locacao: Locacao) -> None:
        raise self._operacao_invalida("cancelar")

    def _operacao_invalida(self, operacao: str) -> ErroDeNegocio:
        return ErroDeNegocio("locacao.operacao.invalida", operacao, self.status.value)


class EstadoAberta(EstadoLocacao):
    """Único estado que aceita jogos e pagamento."""

    status = StatusLocacao.ABERTA

    def adicionar_item(self, locacao: Locacao, item: ItemLocacao) -> None:
        locacao._incluir_item(item)

    def remover_item(self, locacao: Locacao, jogo_id: int, plataforma_id: int) -> ItemLocacao:
        return locacao._excluir_item(jogo_id, plataforma_id)

    def pagar(self, locacao: Locacao) -> None:
        if not locacao.itens:
            raise ErroDeNegocio("locacao.sem.itens")
        locacao._mudar_estado(EstadoPaga())

    def cancelar(self, locacao: Locacao) -> None:
        locacao._mudar_estado(EstadoCancelada())


class EstadoPaga(EstadoLocacao):
    """Depois de paga, só pode ser devolvida."""

    status = StatusLocacao.PAGA

    def devolver(self, locacao: Locacao) -> None:
        locacao._mudar_estado(EstadoDevolvida())


class EstadoDevolvida(EstadoLocacao):
    """Estado final: nenhuma operação permitida."""

    status = StatusLocacao.DEVOLVIDA


class EstadoCancelada(EstadoLocacao):
    """Estado final: nenhuma operação permitida."""

    status = StatusLocacao.CANCELADA
