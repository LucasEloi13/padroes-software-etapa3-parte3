from __future__ import annotations

from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.excecoes import ErroDeNegocio


class Acessorio:
    """Acessório que já vem com o console (incluso no preço)."""

    def __init__(self, id: int | None, nome: str):
        if not nome or not nome.strip():
            raise ErroDeNegocio("acessorio.nome.obrigatorio")
        self.id = id
        self.nome = nome.strip()


class Console:
    def __init__(self, id: int | None, nome: str, preco_por_hora: Decimal,
                 acessorios: list[Acessorio] | None = None):
        if not nome or not nome.strip():
            raise ErroDeNegocio("console.nome.obrigatorio")
        if preco_por_hora is None or Decimal(preco_por_hora) <= 0:
            raise ErroDeNegocio("console.preco.invalido")
        self.id = id
        self.nome = nome.strip()
        self.preco_por_hora = Decimal(preco_por_hora)
        self.acessorios = list(acessorios or [])


class TipoAcessorioExtra(StrEnum):
    """Acessórios alugados à parte, que somam um valor por hora."""

    HEADPHONE = "HEADPHONE"
    CONTROLE = "CONTROLE"
    KINECT = "KINECT"

    @property
    def valor_por_hora(self) -> Decimal:
        return {"HEADPHONE": Decimal("2.00"), "CONTROLE": Decimal("3.00"), "KINECT": Decimal("5.00")}[self.value]

    @property
    def nome(self) -> str:
        return {"HEADPHONE": "Headphone", "CONTROLE": "Controle extra", "KINECT": "Kinect"}[self.value]


class UtilizacaoDoConsolePeloCliente:
    """Uso do console na loja por um período."""

    def __init__(self, id: int | None, console: Console, cliente: Cliente,
                 inicio: datetime, fim: datetime, extras: list[TipoAcessorioExtra] | None = None):
        if console is None or cliente is None:
            raise ErroDeNegocio("utilizacao.dados.obrigatorios")
        if inicio is None or fim is None or fim <= inicio:
            raise ErroDeNegocio("utilizacao.periodo.invalido")
        self.id = id
        self.console = console
        self.cliente = cliente
        self.inicio = inicio
        self.fim = fim
        self.extras = list(extras or [])

    def calcular_horas_cobradas(self) -> int:
        """Hora ou fração conta como hora cheia (1h20 = 2h)."""
        segundos = int((self.fim - self.inicio).total_seconds())
        return (segundos + 3599) // 3600

    def preco_por_hora(self) -> Decimal:
        """Preço do console mais o valor de cada acessório extra."""
        return self.console.preco_por_hora + sum((extra.valor_por_hora for extra in self.extras), Decimal("0"))

    def calcular_custo(self) -> Decimal:
        total = self.preco_por_hora() * self.calcular_horas_cobradas()
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def descricao(self) -> str:
        nomes = [self.console.nome] + [extra.nome for extra in self.extras]
        return f"{' + '.join(nomes)} por {self.calcular_horas_cobradas()}h"
