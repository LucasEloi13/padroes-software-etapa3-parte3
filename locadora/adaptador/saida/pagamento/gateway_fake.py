import logging
import uuid
from decimal import Decimal

from locadora.core.porta.saida import GatewayDePagamento, ResultadoPagamento

log = logging.getLogger("locadora")


class GatewayDePagamentoFake(GatewayDePagamento):
    """Simula um gateway (ex.: Stripe, PagSeguro). Trocar por um real não muda nada no core."""

    def processar(self, locacao_id: int, valor: Decimal) -> ResultadoPagamento:
        aprovado = valor is not None and valor > 0
        codigo = str(uuid.uuid4()) if aprovado else None
        log.info("[PAGAMENTO] locação #%s valor R$ %s aprovado=%s", locacao_id, valor, aprovado)
        return ResultadoPagamento(aprovado, codigo)
