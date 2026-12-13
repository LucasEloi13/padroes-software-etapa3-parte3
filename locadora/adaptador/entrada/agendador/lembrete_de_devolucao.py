import logging
import threading
from datetime import datetime, timedelta

from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.core.porta.entrada import LocacaoService

log = logging.getLogger("locadora")


class LembreteDeDevolucaoAgendador:
    """Adaptador de entrada acionado pelo relógio, e não por HTTP.

    Roda uma vez por dia, no horário configurado, e chama a mesma porta
    de entrada que o endpoint POST /locacoes/lembretes.
    """

    def __init__(self, locacao_service: LocacaoService, banco: Banco, hora: int = 9):
        self._locacao_service = locacao_service
        self._banco = banco
        self._hora = hora
        self._parar = threading.Event()
        self._thread = threading.Thread(target=self._laco, name="agendador-lembretes", daemon=True)

    def iniciar(self) -> None:
        self._thread.start()

    def parar(self) -> None:
        self._parar.set()

    def executar(self) -> int:
        with self._banco.transacao():
            enviados = self._locacao_service.enviar_lembretes_de_devolucao()
        log.info("[AGENDADOR] %s lembrete(s) de devolução enviado(s)", enviados)
        return enviados

    def _laco(self) -> None:
        while not self._parar.wait(self._segundos_ate_a_proxima_execucao()):
            try:
                self.executar()
            except Exception:
                log.exception("[AGENDADOR] falha ao enviar lembretes")

    def _segundos_ate_a_proxima_execucao(self) -> float:
        agora = datetime.now()
        proxima = agora.replace(hour=self._hora, minute=0, second=0, microsecond=0)
        if proxima <= agora:
            proxima += timedelta(days=1)
        return (proxima - agora).total_seconds()
