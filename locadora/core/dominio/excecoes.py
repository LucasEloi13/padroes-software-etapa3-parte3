class ErroDeNegocio(Exception):
    """Regra de negócio violada.

    O core só conhece o código da mensagem. A tradução para o idioma do
    cliente acontece no adaptador web.
    """

    def __init__(self, codigo: str, *argumentos):
        super().__init__(codigo)
        self.codigo = codigo
        self.argumentos = argumentos


class RecursoNaoEncontrado(ErroDeNegocio):
    """Algo que foi pedido pelo id e não existe (vira HTTP 404)."""
