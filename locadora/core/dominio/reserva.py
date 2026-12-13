from datetime import date
from enum import StrEnum

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.jogo import JogoPlataforma


class StatusReserva(StrEnum):
    ATIVA = "ATIVA"
    NOTIFICADA = "NOTIFICADA"


class Reserva:
    """Reserva de um jogo esgotado. O cliente é avisado quando ele voltar ao estoque."""

    def __init__(self, id: int | None, cliente: Cliente, jogo_plataforma: JogoPlataforma,
                 data: date, status: StatusReserva = StatusReserva.ATIVA):
        self.id = id
        self.cliente = cliente
        self.jogo_plataforma = jogo_plataforma
        self.data = data
        self.status = status

    def marcar_como_notificada(self) -> None:
        self.status = StatusReserva.NOTIFICADA
