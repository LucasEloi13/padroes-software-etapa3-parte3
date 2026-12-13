from __future__ import annotations

from decimal import Decimal

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.console import UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.locacao import Locacao


class ContaDoCliente:
    """Tudo o que o cliente consumiu: locações de jogos e uso de consoles na loja."""

    def __init__(self, cliente: Cliente, locacoes: list[Locacao],
                 utilizacoes: list[UtilizacaoDoConsolePeloCliente]):
        self.cliente = cliente
        self.locacoes = locacoes
        self.utilizacoes = utilizacoes

    def calcular_custo(self) -> Decimal:
        total_locacoes = sum((l.calcular_custo() for l in self.locacoes), Decimal("0.00"))
        total_consoles = sum((u.calcular_custo() for u in self.utilizacoes), Decimal("0.00"))
        return total_locacoes + total_consoles
