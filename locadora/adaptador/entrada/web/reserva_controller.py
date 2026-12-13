from fastapi import APIRouter

from locadora.adaptador.entrada.web.dto import ReservaRequest, ReservaResponse
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.core.porta.entrada import ReservaService


def criar_router(reserva_service: ReservaService, banco: Banco) -> APIRouter:
    router = APIRouter(prefix="/reservas", tags=["Reservas"])

    @router.post("", status_code=201)
    @banco.transacional
    def reservar(request: ReservaRequest) -> ReservaResponse:
        reserva = reserva_service.reservar(request.cliente_id, request.jogo_id, request.plataforma_id)
        return ReservaResponse.de(reserva)

    return router
