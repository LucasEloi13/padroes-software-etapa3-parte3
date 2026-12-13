from fastapi import APIRouter

from locadora.adaptador.entrada.web.dto import ClienteRequest, ClienteResponse, ContaResponse
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.core.porta.entrada import ClienteService


def criar_router(cliente_service: ClienteService, banco: Banco) -> APIRouter:
    router = APIRouter(prefix="/clientes", tags=["Clientes"])

    @router.post("", status_code=201)
    @banco.transacional
    def cadastrar(request: ClienteRequest) -> ClienteResponse:
        cliente = cliente_service.cadastrar_cliente(request.nome, request.email, request.telefone, request.senha)
        return ClienteResponse.de(cliente)

    @router.get("")
    @banco.transacional
    def listar() -> list[ClienteResponse]:
        return [ClienteResponse.de(c) for c in cliente_service.listar_clientes()]

    @router.get("/{id}")
    @banco.transacional
    def buscar(id: int) -> ClienteResponse:
        return ClienteResponse.de(cliente_service.buscar_cliente(id))

    @router.get("/{id}/conta")
    @banco.transacional
    def conta(id: int) -> ContaResponse:
        return ContaResponse.de(cliente_service.consultar_conta(id))

    return router
