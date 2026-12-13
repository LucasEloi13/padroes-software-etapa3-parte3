from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from locadora.core.dominio.locacao import ItemLocacao

DIAS_PARA_LONGO_PRAZO = 7


class EstrategiaDePreco(ABC):
    """Padrão Strategy: cada política de preço é uma classe."""

    nome: str

    @abstractmethod
    def calcular(self, item: ItemLocacao) -> Decimal:
        ...


class PrecoPadrao(EstrategiaDePreco):
    """Preço diário da plataforma x dias x quantidade."""

    nome = "PADRAO"

    def calcular(self, item: ItemLocacao) -> Decimal:
        return arredondar(item.preco_diario * item.dias * item.quantidade)


class PrecoLongoPrazo(EstrategiaDePreco):
    """10% de desconto para locações de 7 dias ou mais."""

    nome = "LONGO_PRAZO"
    FATOR = Decimal("0.90")

    def calcular(self, item: ItemLocacao) -> Decimal:
        return arredondar(item.preco_diario * item.dias * item.quantidade * self.FATOR)


def escolher_estrategia(dias: int) -> EstrategiaDePreco:
    if dias >= DIAS_PARA_LONGO_PRAZO:
        return PrecoLongoPrazo()
    return PrecoPadrao()


def arredondar(valor: Decimal) -> Decimal:
    return valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
