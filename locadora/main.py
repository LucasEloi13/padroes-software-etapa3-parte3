"""Monta a aplicação FastAPI: cria o container, registra as rotas e sobe o agendador."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from locadora.adaptador.entrada.web import (
    cliente_controller,
    console_controller,
    jogo_controller,
    locacao_controller,
    plataforma_controller,
    reserva_controller,
)
from locadora.adaptador.entrada.web.tratador_de_erros import registrar_tratadores
from locadora.config import dados_iniciais
from locadora.config.configuracoes import Configuracoes
from locadora.config.container import Container

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def criar_app(config: Configuracoes | None = None) -> FastAPI:
    config = config or Configuracoes()
    container = Container(config)

    @asynccontextmanager
    async def ciclo_de_vida(app: FastAPI):
        container.banco.criar_tabelas()
        if config.dados_iniciais:
            with container.banco.transacao():
                dados_iniciais.carregar(container.jogo_service, container.cliente_service,
                                        container.console_service)
        if config.agendador_ativo:
            container.agendador.iniciar()
        yield
        container.agendador.parar()

    app = FastAPI(title="Locadora de Jogos", description="Arquitetura hexagonal em Python",
                  lifespan=ciclo_de_vida)
    banco = container.banco
    app.include_router(plataforma_controller.criar_router(container.jogo_service, banco))
    app.include_router(jogo_controller.criar_router(container.jogo_service, container.avaliacao_service, banco))
    app.include_router(cliente_controller.criar_router(container.cliente_service, banco))
    app.include_router(locacao_controller.criar_router(container.locacao_service, banco))
    app.include_router(reserva_controller.criar_router(container.reserva_service, banco))
    app.include_router(console_controller.criar_router(container.console_service, banco))
    registrar_tratadores(app)
    app.state.container = container
    return app
