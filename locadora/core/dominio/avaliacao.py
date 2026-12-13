from datetime import date

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.dominio.jogo import Jogo


class Avaliacao:
    TAMANHO_MAXIMO_COMENTARIO = 500

    def __init__(self, id: int | None, cliente: Cliente, jogo: Jogo, nota: int,
                 comentario: str | None, data: date):
        if nota < 1 or nota > 5:
            raise ErroDeNegocio("avaliacao.nota.invalida")
        if comentario is not None and len(comentario) > self.TAMANHO_MAXIMO_COMENTARIO:
            raise ErroDeNegocio("avaliacao.comentario.muito.grande", self.TAMANHO_MAXIMO_COMENTARIO)
        self.id = id
        self.cliente = cliente
        self.jogo = jogo
        self.nota = nota
        self.comentario = comentario
        self.data = data
