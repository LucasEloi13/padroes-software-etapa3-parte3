"""Transforma exceções em respostas HTTP padronizadas e traduzidas.

404: recurso não encontrado | 422: regra de negócio | 400: dados inválidos
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from locadora.adaptador.entrada.web.dto import ErroResponse
from locadora.adaptador.entrada.web.mensagens import Tradutor, idioma_do_header
from locadora.core.dominio.excecoes import ErroDeNegocio, RecursoNaoEncontrado


def _tradutor(request: Request) -> Tradutor:
    return Tradutor(idioma_do_header(request.headers.get("accept-language")))


def _resposta(status: int, mensagem: str, campos: dict[str, str] | None = None) -> JSONResponse:
    corpo = ErroResponse(status=status, mensagem=mensagem, campos=campos)
    return JSONResponse(status_code=status, content=corpo.model_dump(by_alias=True))


def registrar_tratadores(app: FastAPI) -> None:
    @app.exception_handler(RecursoNaoEncontrado)
    def nao_encontrado(request: Request, erro: RecursoNaoEncontrado) -> JSONResponse:
        return _resposta(404, _tradutor(request).traduzir(erro.codigo, *erro.argumentos))

    @app.exception_handler(ErroDeNegocio)
    def regra_de_negocio(request: Request, erro: ErroDeNegocio) -> JSONResponse:
        return _resposta(422, _tradutor(request).traduzir(erro.codigo, *erro.argumentos))

    @app.exception_handler(RequestValidationError)
    def dados_invalidos(request: Request, erro: RequestValidationError) -> JSONResponse:
        tradutor = _tradutor(request)
        erros = erro.errors()
        # JSON quebrado ou parâmetro de URL com tipo errado (ex.: /locacoes/abc)
        if any(e["type"] == "json_invalid" or e["loc"][0] in ("path", "query") for e in erros):
            return _resposta(400, tradutor.traduzir("requisicao.invalida"))
        campos = {".".join(str(p) for p in e["loc"][1:]) or "corpo": e["msg"] for e in erros}
        return _resposta(400, tradutor.traduzir("requisicao.campos.invalidos"), campos)
