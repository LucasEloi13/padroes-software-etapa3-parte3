import os
from dataclasses import dataclass


@dataclass
class Configuracoes:
    """Configurações da aplicação.

    Podem ser trocadas por variáveis de ambiente, sem mexer no código.
    Para usar outro banco basta mudar a URL, ex.: postgresql://usuario:senha@host/locadora
    """

    url_do_banco: str = os.getenv("LOCADORA_BANCO", "sqlite:///locadora.db")
    dados_iniciais: bool = os.getenv("LOCADORA_DADOS_INICIAIS", "true") == "true"
    agendador_ativo: bool = os.getenv("LOCADORA_AGENDADOR", "true") == "true"
    hora_dos_lembretes: int = int(os.getenv("LOCADORA_HORA_LEMBRETES", "9"))
