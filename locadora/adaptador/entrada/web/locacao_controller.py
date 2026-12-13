"""Adaptador de entrada REST da locação: traduz HTTP em chamadas à porta LocacaoService."""

from fastapi import APIRouter

from locadora.adaptador.entrada.web.dependencias import TradutorDaRequisicao
from locadora.adaptador.entrada.web.dto import (
    AdicionarJogoRequest,
    CompartilhamentoResponse,
    CompartilharRequest,
    CriarLocacaoRequest,
    CustoResponse,
    LembretesResponse,
    LocacaoResponse,
)
from locadora.adaptador.entrada.web.mensagens import Tradutor
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.core.dominio.locacao import Locacao
from locadora.core.porta.entrada import LocacaoService


def criar_router(locacao_service: LocacaoService, banco: Banco) -> APIRouter:
    router = APIRouter(prefix="/locacoes", tags=["Locações"])

    def resposta(locacao: Locacao, tradutor: Tradutor) -> LocacaoResponse:
        status = tradutor.traduzir(f"status.locacao.{locacao.status.value}")
        return LocacaoResponse.de(locacao, status)

    @router.post("", status_code=201)
    @banco.transacional
    def criar(request: CriarLocacaoRequest, tradutor: TradutorDaRequisicao) -> LocacaoResponse:
        return resposta(locacao_service.criar_locacao(request.cliente_id), tradutor)

    @router.get("")
    @banco.transacional
    def listar(tradutor: TradutorDaRequisicao) -> list[LocacaoResponse]:
        return [resposta(l, tradutor) for l in locacao_service.listar_locacoes()]

    @router.get("/{id}")
    @banco.transacional
    def buscar(id: int, tradutor: TradutorDaRequisicao) -> LocacaoResponse:
        return resposta(locacao_service.buscar_locacao(id), tradutor)

    @router.post("/{id}/jogos")
    @banco.transacional
    def adicionar_jogo(id: int, request: AdicionarJogoRequest, tradutor: TradutorDaRequisicao) -> LocacaoResponse:
        locacao = locacao_service.adicionar_jogo_a_locacao(id, request.jogo_id, request.plataforma_id,
                                                           request.dias, request.quantidade)
        return resposta(locacao, tradutor)

    @router.delete("/{id}/jogos/{jogo_id}/plataformas/{plataforma_id}")
    @banco.transacional
    def remover_jogo(id: int, jogo_id: int, plataforma_id: int, tradutor: TradutorDaRequisicao) -> LocacaoResponse:
        return resposta(locacao_service.remover_jogo_da_locacao(id, jogo_id, plataforma_id), tradutor)

    @router.get("/{id}/custo")
    @banco.transacional
    def calcular_custo(id: int, tradutor: TradutorDaRequisicao) -> CustoResponse:
        valor = locacao_service.calcular_custo_total(id)
        return CustoResponse(locacao_id=id, valor=valor, valor_formatado=tradutor.formatar_real(valor))

    @router.post("/{id}/pagamento")
    @banco.transacional
    def pagar(id: int, tradutor: TradutorDaRequisicao) -> LocacaoResponse:
        return resposta(locacao_service.pagar_locacao(id), tradutor)

    @router.post("/{id}/devolucao")
    @banco.transacional
    def devolver(id: int, tradutor: TradutorDaRequisicao) -> LocacaoResponse:
        return resposta(locacao_service.devolver_locacao(id), tradutor)

    @router.post("/{id}/cancelamento")
    @banco.transacional
    def cancelar(id: int, tradutor: TradutorDaRequisicao) -> LocacaoResponse:
        return resposta(locacao_service.cancelar_locacao(id), tradutor)

    @router.post("/{id}/compartilhamentos")
    @banco.transacional
    def compartilhar(id: int, request: CompartilharRequest) -> CompartilhamentoResponse:
        link = locacao_service.compartilhar_locacao(id, request.rede)
        return CompartilhamentoResponse(rede=request.rede, link=link)

    @router.post("/lembretes")
    @banco.transacional
    def enviar_lembretes() -> LembretesResponse:
        """Mesmo caso de uso do agendador, exposto para testes manuais."""
        return LembretesResponse(lembretes_enviados=locacao_service.enviar_lembretes_de_devolucao())

    return router
