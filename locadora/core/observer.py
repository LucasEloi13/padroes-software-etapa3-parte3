"""Padrão Observer clássico: avisar quando um jogo esgotado volta ao estoque."""

from __future__ import annotations

from abc import ABC, abstractmethod

from locadora.core.dominio.jogo import JogoPlataforma
from locadora.core.porta.saida import RepositorioDeReserva, ServicoDeNotificacao


class ObservadorDeDisponibilidade(ABC):
    """Observer: quem quer saber quando um jogo volta a ficar disponível."""

    @abstractmethod
    def ao_ficar_disponivel(self, jogo_plataforma: JogoPlataforma) -> None: ...


class NotificadorDeDisponibilidade:
    """Subject: guarda a lista de observadores e avisa todos, na hora."""

    def __init__(self):
        self._observadores: list[ObservadorDeDisponibilidade] = []

    def registrar(self, observador: ObservadorDeDisponibilidade) -> None:
        self._observadores.append(observador)

    def remover(self, observador: ObservadorDeDisponibilidade) -> None:
        self._observadores.remove(observador)

    def notificar(self, jogo_plataforma: JogoPlataforma) -> None:
        for observador in list(self._observadores):
            observador.ao_ficar_disponivel(jogo_plataforma)


class AvisoDeReservaObserver(ObservadorDeDisponibilidade):
    """Observador concreto: manda e-mail para quem reservou o jogo."""

    def __init__(self, repositorio_de_reserva: RepositorioDeReserva,
                 servico_de_notificacao: ServicoDeNotificacao):
        self._repositorio_de_reserva = repositorio_de_reserva
        self._servico_de_notificacao = servico_de_notificacao

    def ao_ficar_disponivel(self, jogo_plataforma: JogoPlataforma) -> None:
        jogo = f"{jogo_plataforma.jogo.titulo} ({jogo_plataforma.plataforma.nome})"
        for reserva in self._repositorio_de_reserva.buscar_ativas_por_jogo_plataforma(jogo_plataforma.id):
            self._servico_de_notificacao.enviar(
                reserva.cliente.email,
                "Jogo reservado disponível",
                f"Olá {reserva.cliente.nome}, o jogo {jogo} que você reservou está disponível.",
            )
            reserva.marcar_como_notificada()
            self._repositorio_de_reserva.salvar(reserva)
