from fastapi import APIRouter

from locadora.adaptador.entrada.web.dto import (
    ConsoleRequest,
    ConsoleResponse,
    UtilizacaoRequest,
    UtilizacaoResponse,
)
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.core.porta.entrada import ConsoleService


def criar_router(console_service: ConsoleService, banco: Banco) -> APIRouter:
    router = APIRouter(prefix="/consoles", tags=["Consoles"])

    @router.post("", status_code=201)
    @banco.transacional
    def cadastrar(request: ConsoleRequest) -> ConsoleResponse:
        console = console_service.cadastrar_console(request.nome, request.preco_por_hora, request.acessorios)
        return ConsoleResponse.de(console)

    @router.get("")
    @banco.transacional
    def listar() -> list[ConsoleResponse]:
        return [ConsoleResponse.de(c) for c in console_service.listar_consoles()]

    @router.post("/{id}/utilizacoes", status_code=201)
    @banco.transacional
    def registrar_utilizacao(id: int, request: UtilizacaoRequest) -> UtilizacaoResponse:
        utilizacao = console_service.registrar_utilizacao(id, request.cliente_id, request.inicio,
                                                          request.fim, request.extras)
        return UtilizacaoResponse.de(utilizacao)

    return router
