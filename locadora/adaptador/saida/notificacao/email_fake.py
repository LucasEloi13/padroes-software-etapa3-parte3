import logging

from locadora.core.porta.saida import ServicoDeNotificacao

log = logging.getLogger("locadora")


class NotificacaoPorEmailFake(ServicoDeNotificacao):
    """Simula o envio de e-mail escrevendo no log. Em produção usaria SMTP."""

    def enviar(self, email: str, assunto: str, mensagem: str) -> None:
        log.info('[EMAIL] para=%s assunto="%s" mensagem="%s"', email, assunto, mensagem)
