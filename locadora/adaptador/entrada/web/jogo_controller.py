from fastapi import APIRouter

from locadora.adaptador.entrada.web.dto import (
    AvaliacaoRequest,
    AvaliacaoResponse,
    AvaliacoesDoJogoResponse,
    JogoPlataformaResponse,
    JogoRequest,
    JogoResponse,
    ReporEstoqueRequest,
)
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.core.porta.entrada import AvaliacaoService, JogoService, PlataformaDoJogo


def criar_router(jogo_service: JogoService, avaliacao_service: AvaliacaoService, banco: Banco) -> APIRouter:
    router = APIRouter(prefix="/jogos", tags=["Jogos"])

    @router.post("", status_code=201)
    @banco.transacional
    def cadastrar(request: JogoRequest) -> JogoResponse:
        plataformas = [PlataformaDoJogo(p.plataforma_id, p.preco_diario, p.quantidade) for p in request.plataformas]
        return JogoResponse.de(jogo_service.cadastrar_jogo(request.titulo, plataformas))

    @router.get("")
    @banco.transacional
    def listar() -> list[JogoResponse]:
        return [JogoResponse.de(j) for j in jogo_service.listar_jogos()]

    @router.get("/{id}")
    @banco.transacional
    def buscar(id: int) -> JogoResponse:
        return JogoResponse.de(jogo_service.buscar_jogo(id))

    @router.get("/{id}/disponibilidade")
    @banco.transacional
    def disponibilidade(id: int) -> list[JogoPlataformaResponse]:
        return [JogoPlataformaResponse.de(jp) for jp in jogo_service.consultar_disponibilidade(id)]

    @router.post("/{id}/estoque")
    @banco.transacional
    def repor_estoque(id: int, request: ReporEstoqueRequest) -> JogoResponse:
        return JogoResponse.de(jogo_service.repor_estoque(id, request.plataforma_id, request.quantidade))

    @router.post("/{id}/avaliacoes", status_code=201)
    @banco.transacional
    def avaliar(id: int, request: AvaliacaoRequest) -> AvaliacaoResponse:
        avaliacao = avaliacao_service.avaliar_jogo(request.cliente_id, id, request.nota,
                                                   request.comentario, request.compartilhar)
        return AvaliacaoResponse.de(avaliacao)

    @router.get("/{id}/avaliacoes")
    @banco.transacional
    def listar_avaliacoes(id: int) -> AvaliacoesDoJogoResponse:
        avaliacoes = avaliacao_service.listar_avaliacoes(id)
        return AvaliacoesDoJogoResponse(jogo_id=id, media=avaliacao_service.calcular_media(id),
                                        quantidade=len(avaliacoes),
                                        avaliacoes=[AvaliacaoResponse.de(a) for a in avaliacoes])

    return router
