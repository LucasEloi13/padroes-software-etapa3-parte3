import logging

from locadora.core.dominio.jogo import JogoPlataforma
from locadora.core.observer import ObservadorDeDisponibilidade

log = logging.getLogger("locadora")


class LogDeDisponibilidadeObserver(ObservadorDeDisponibilidade):
    """Segundo observador do Observer clássico: só registra no log."""

    def ao_ficar_disponivel(self, jogo_plataforma: JogoPlataforma) -> None:
        log.info("[ESTOQUE] %s (%s) voltou a ficar disponível: %s unidade(s)",
                 jogo_plataforma.jogo.titulo, jogo_plataforma.plataforma.nome,
                 jogo_plataforma.quantidade_disponivel)
