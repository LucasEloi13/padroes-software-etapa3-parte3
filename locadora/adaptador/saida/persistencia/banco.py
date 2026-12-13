"""Conexão com o banco e controle de transação (detalhe de infraestrutura).

Cada requisição HTTP roda dentro de uma transação. Se der erro, tudo é desfeito (rollback).
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, scoped_session, sessionmaker

from locadora.adaptador.saida.persistencia.entidades import Base


class Banco:
    def __init__(self, url: str):
        argumentos = {"check_same_thread": False} if url.startswith("sqlite") else {}
        self.engine = create_engine(url, connect_args=argumentos)
        self._fabrica = sessionmaker(bind=self.engine, expire_on_commit=False)
        # Uma sessão por thread: cada requisição usa a sua.
        self._sessoes = scoped_session(self._fabrica)

    def criar_tabelas(self) -> None:
        Base.metadata.drop_all(self.engine)
        Base.metadata.create_all(self.engine)

    def sessao(self) -> Session:
        """Sessão da transação atual. Os repositórios usam este método."""
        return self._sessoes()

    @contextmanager
    def transacao(self) -> Iterator[Session]:
        sessao = self._sessoes()
        try:
            yield sessao
            sessao.commit()
        except BaseException:
            sessao.rollback()
            raise
        finally:
            self._sessoes.remove()

    def transacional(self, funcao: Callable) -> Callable:
        """Roda a função inteira dentro de uma transação. Uso: @banco.transacional."""

        @functools.wraps(funcao)
        def envoltorio(*args, **kwargs):
            with self.transacao():
                return funcao(*args, **kwargs)

        return envoltorio
