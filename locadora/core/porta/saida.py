"""Portas de saída: o que o core precisa do mundo de fora.

São só interfaces (classes abstratas). Quem implementa são os adaptadores
em locadora/adaptador/saida. Os testes do core usam outras implementações,
em memória (tests/fakes.py).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from locadora.core.dominio.avaliacao import Avaliacao
from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.console import Console, UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.jogo import Jogo, Plataforma
from locadora.core.dominio.locacao import Locacao, StatusLocacao
from locadora.core.dominio.reserva import Reserva


# ----------------------------- Repositórios 

class RepositorioDeLocacao(ABC):
    @abstractmethod
    def salvar(self, locacao: Locacao) -> Locacao: ...

    @abstractmethod
    def buscar_por_id(self, id: int) -> Locacao | None: ...

    @abstractmethod
    def buscar_por_status(self, status: StatusLocacao) -> list[Locacao]: ...

    @abstractmethod
    def buscar_por_cliente(self, cliente_id: int) -> list[Locacao]: ...

    @abstractmethod
    def listar_todas(self) -> list[Locacao]: ...


class RepositorioDeJogo(ABC):
    @abstractmethod
    def salvar(self, jogo: Jogo) -> Jogo: ...

    @abstractmethod
    def buscar_por_id(self, id: int) -> Jogo | None: ...

    @abstractmethod
    def listar_todos(self) -> list[Jogo]: ...


class RepositorioDePlataforma(ABC):
    @abstractmethod
    def salvar(self, plataforma: Plataforma) -> Plataforma: ...

    @abstractmethod
    def buscar_por_id(self, id: int) -> Plataforma | None: ...

    @abstractmethod
    def listar_todas(self) -> list[Plataforma]: ...


class RepositorioDeCliente(ABC):
    @abstractmethod
    def salvar(self, cliente: Cliente) -> Cliente: ...

    @abstractmethod
    def buscar_por_id(self, id: int) -> Cliente | None: ...

    @abstractmethod
    def existe_por_email(self, email: str) -> bool: ...

    @abstractmethod
    def listar_todos(self) -> list[Cliente]: ...


class RepositorioDeConsole(ABC):
    @abstractmethod
    def salvar(self, console: Console) -> Console: ...

    @abstractmethod
    def buscar_por_id(self, id: int) -> Console | None: ...

    @abstractmethod
    def listar_todos(self) -> list[Console]: ...

    @abstractmethod
    def salvar_utilizacao(self, utilizacao: UtilizacaoDoConsolePeloCliente) -> UtilizacaoDoConsolePeloCliente: ...

    @abstractmethod
    def buscar_utilizacoes_do_cliente(self, cliente_id: int) -> list[UtilizacaoDoConsolePeloCliente]: ...


class RepositorioDeAvaliacao(ABC):
    @abstractmethod
    def salvar(self, avaliacao: Avaliacao) -> Avaliacao: ...

    @abstractmethod
    def buscar_por_jogo(self, jogo_id: int) -> list[Avaliacao]: ...

    @abstractmethod
    def existe_por_cliente_e_jogo(self, cliente_id: int, jogo_id: int) -> bool: ...


class RepositorioDeReserva(ABC):
    @abstractmethod
    def salvar(self, reserva: Reserva) -> Reserva: ...

    @abstractmethod
    def buscar_ativas_por_jogo_plataforma(self, jogo_plataforma_id: int) -> list[Reserva]: ...


# ----------------------------- Serviços externos

@dataclass(frozen=True)
class ResultadoPagamento:
    aprovado: bool
    codigo_transacao: str | None


class GatewayDePagamento(ABC):
    @abstractmethod
    def processar(self, locacao_id: int, valor: Decimal) -> ResultadoPagamento: ...


class ServicoDeNotificacao(ABC):
    @abstractmethod
    def enviar(self, email: str, assunto: str, mensagem: str) -> None: ...


class RedeSocial(StrEnum):
    FACEBOOK = "FACEBOOK"
    X = "X"
    WHATSAPP = "WHATSAPP"


class CompartilhadorRedeSocial(ABC):
    @abstractmethod
    def compartilhar(self, rede: RedeSocial, mensagem: str) -> str:
        """Devolve o link de compartilhamento."""


class CriptografiaDeSenha(ABC):
    @abstractmethod
    def codificar(self, senha_pura: str) -> str: ...

