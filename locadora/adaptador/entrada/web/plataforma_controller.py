from fastapi import APIRouter

from locadora.adaptador.entrada.web.dto import PlataformaRequest, PlataformaResponse
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.core.porta.entrada import JogoService


def criar_router(jogo_service: JogoService, banco: Banco) -> APIRouter:
    router = APIRouter(prefix="/plataformas", tags=["Plataformas"])

    @router.post("", status_code=201)
    @banco.transacional
    def cadastrar(request: PlataformaRequest) -> PlataformaResponse:
        return PlataformaResponse.de(jogo_service.cadastrar_plataforma(request.nome))

    @router.get("")
    @banco.transacional
    def listar() -> list[PlataformaResponse]:
        return [PlataformaResponse.de(p) for p in jogo_service.listar_plataformas()]

    return router
