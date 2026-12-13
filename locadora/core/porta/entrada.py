"""Portas de entrada: o que o sistema oferece para quem está de fora.

Os adaptadores de entrada (API REST, agendador) só conversam com o core
por estas interfaces. As implementações ficam em locadora/core/servico.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from locadora.core.dominio.avaliacao import Avaliacao
from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.console import Console, TipoAcessorioExtra, UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.conta import ContaDoCliente
from locadora.core.dominio.jogo import Jogo, JogoPlataforma, Plataforma
from locadora.core.dominio.locacao import Locacao
from locadora.core.dominio.reserva import Reserva
from locadora.core.porta.saida import RedeSocial


class LocacaoService(ABC):
    """Porta de entrada principal: os casos de uso da locação."""

    @abstractmethod
    def criar_locacao(self, cliente_id: int) -> Locacao: ...

    @abstractmethod
    def adicionar_jogo_a_locacao(self, locacao_id: int, jogo_id: int, plataforma_id: int,
                                 dias: int, quantidade: int = 1) -> Locacao: ...

    @abstractmethod
    def calcular_custo_total(self, locacao_id: int) -> Decimal: ...

    @abstractmethod
    def buscar_locacao(self, locacao_id: int) -> Locacao: ...

    @abstractmethod
    def listar_locacoes(self) -> list[Locacao]: ...

    @abstractmethod
    def remover_jogo_da_locacao(self, locacao_id: int, jogo_id: int, plataforma_id: int) -> Locacao: ...

    @abstractmethod
    def pagar_locacao(self, locacao_id: int) -> Locacao: ...

    @abstractmethod
    def devolver_locacao(self, locacao_id: int) -> Locacao: ...

    @abstractmethod
    def cancelar_locacao(self, locacao_id: int) -> Locacao: ...

    @abstractmethod
    def compartilhar_locacao(self, locacao_id: int, rede: RedeSocial) -> str: ...

    @abstractmethod
    def enviar_lembretes_de_devolucao(self) -> int: ...


@dataclass(frozen=True)
class PlataformaDoJogo:
    """Dados para cadastrar um jogo em uma plataforma."""

    plataforma_id: int
    preco_diario: Decimal
    quantidade: int


class JogoService(ABC):
    @abstractmethod
    def cadastrar_plataforma(self, nome: str) -> Plataforma: ...

    @abstractmethod
    def listar_plataformas(self) -> list[Plataforma]: ...

    @abstractmethod
    def cadastrar_jogo(self, titulo: str, plataformas: list[PlataformaDoJogo]) -> Jogo: ...

    @abstractmethod
    def buscar_jogo(self, jogo_id: int) -> Jogo: ...

    @abstractmethod
    def listar_jogos(self) -> list[Jogo]: ...

    @abstractmethod
    def consultar_disponibilidade(self, jogo_id: int) -> list[JogoPlataforma]: ...

    @abstractmethod
    def repor_estoque(self, jogo_id: int, plataforma_id: int, quantidade: int) -> Jogo: ...


class ClienteService(ABC):
    @abstractmethod
    def cadastrar_cliente(self, nome: str, email: str, telefone: str | None, senha: str) -> Cliente: ...

    @abstractmethod
    def buscar_cliente(self, cliente_id: int) -> Cliente: ...

    @abstractmethod
    def listar_clientes(self) -> list[Cliente]: ...

    @abstractmethod
    def consultar_conta(self, cliente_id: int) -> ContaDoCliente: ...


class ConsoleService(ABC):
    @abstractmethod
    def cadastrar_console(self, nome: str, preco_por_hora: Decimal, acessorios: list[str] | None) -> Console: ...

    @abstractmethod
    def listar_consoles(self) -> list[Console]: ...

    @abstractmethod
    def registrar_utilizacao(self, console_id: int, cliente_id: int, inicio: datetime, fim: datetime,
                             extras: list[TipoAcessorioExtra] | None) -> UtilizacaoDoConsolePeloCliente: ...


class AvaliacaoService(ABC):
    @abstractmethod
    def avaliar_jogo(self, cliente_id: int, jogo_id: int, nota: int, comentario: str | None,
                     compartilhar: bool) -> Avaliacao: ...

    @abstractmethod
    def listar_avaliacoes(self, jogo_id: int) -> list[Avaliacao]: ...

    @abstractmethod
    def calcular_media(self, jogo_id: int) -> float: ...


class ReservaService(ABC):
    @abstractmethod
    def reservar(self, cliente_id: int, jogo_id: int, plataforma_id: int) -> Reserva: ...
