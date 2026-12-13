from typing import Annotated

from fastapi import Depends, Header

from locadora.adaptador.entrada.web.mensagens import Tradutor, idioma_do_header


def obter_tradutor(accept_language: Annotated[str | None, Header()] = None) -> Tradutor:
    return Tradutor(idioma_do_header(accept_language))


TradutorDaRequisicao = Annotated[Tradutor, Depends(obter_tradutor)]
