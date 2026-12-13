from __future__ import annotations

from decimal import Decimal

from locadora.core.dominio.excecoes import ErroDeNegocio, RecursoNaoEncontrado


class Plataforma:
    """Xbox, PS4, PC..."""

    def __init__(self, id: int | None, nome: str):
        if not nome or not nome.strip():
            raise ErroDeNegocio("plataforma.nome.obrigatorio")
        self.id = id
        self.nome = nome.strip()


class JogoPlataforma:
    """Classe de associação Jogo x Plataforma.

    Guarda o preço diário e o estoque do jogo naquela plataforma.
    Assim o mesmo jogo pode ter preços diferentes em cada plataforma.
    """

    def __init__(self, id: int | None, jogo: Jogo, plataforma: Plataforma,
                 preco_diario: Decimal, quantidade_disponivel: int):
        if preco_diario is None or preco_diario <= 0:
            raise ErroDeNegocio("jogo.preco.invalido")
        if quantidade_disponivel < 0:
            raise ErroDeNegocio("jogo.quantidade.invalida")
        self.id = id
        self.jogo = jogo
        self.plataforma = plataforma
        self.preco_diario = Decimal(preco_diario)
        self.quantidade_disponivel = quantidade_disponivel

    def esta_disponivel(self) -> bool:
        return self.quantidade_disponivel > 0

    def retirar_do_estoque(self, quantidade: int) -> None:
        if quantidade > self.quantidade_disponivel:
            raise ErroDeNegocio("jogo.indisponivel", self.jogo.titulo, self.plataforma.nome)
        self.quantidade_disponivel -= quantidade

    def adicionar_ao_estoque(self, quantidade: int) -> bool:
        """Devolve True quando o jogo estava esgotado e voltou a ficar disponível."""
        if quantidade <= 0:
            raise ErroDeNegocio("jogo.quantidade.invalida")
        estava_esgotado = not self.esta_disponivel()
        self.quantidade_disponivel += quantidade
        return estava_esgotado


class Jogo:
    def __init__(self, id: int | None, titulo: str):
        self.id = id
        self.titulo = ""
        self._plataformas: list[JogoPlataforma] = []
        self.renomear(titulo)

    def adicionar_plataforma(self, jogo_plataforma_id: int | None, plataforma: Plataforma,
                             preco_diario: Decimal, quantidade_disponivel: int) -> JogoPlataforma:
        if plataforma is None or plataforma.id is None:
            raise ErroDeNegocio("plataforma.nao.cadastrada")
        if self.roda_na_plataforma(plataforma.id):
            raise ErroDeNegocio("jogo.plataforma.duplicada", self.titulo, plataforma.nome)
        jogo_plataforma = JogoPlataforma(jogo_plataforma_id, self, plataforma,
                                         preco_diario, quantidade_disponivel)
        self._plataformas.append(jogo_plataforma)
        return jogo_plataforma

    def roda_na_plataforma(self, plataforma_id: int) -> bool:
        return any(jp.plataforma.id == plataforma_id for jp in self._plataformas)

    def buscar_plataforma(self, plataforma_id: int) -> JogoPlataforma:
        for jp in self._plataformas:
            if jp.plataforma.id == plataforma_id:
                return jp
        raise RecursoNaoEncontrado("jogo.plataforma.nao.encontrada", self.titulo, plataforma_id)

    def renomear(self, novo_titulo: str) -> None:
        if not novo_titulo or not novo_titulo.strip():
            raise ErroDeNegocio("jogo.titulo.obrigatorio")
        self.titulo = novo_titulo.strip()

    @property
    def plataformas(self) -> tuple[JogoPlataforma, ...]:
        return tuple(self._plataformas)
