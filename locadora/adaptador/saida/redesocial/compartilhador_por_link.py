from urllib.parse import quote_plus

from locadora.core.porta.saida import CompartilhadorRedeSocial, RedeSocial


class CompartilhadorPorLink(CompartilhadorRedeSocial):
    """Gera o link de compartilhamento de cada rede social."""

    _enderecos = {
        RedeSocial.FACEBOOK: "https://www.facebook.com/sharer/sharer.php?quote=",
        RedeSocial.X: "https://twitter.com/intent/tweet?text=",
        RedeSocial.WHATSAPP: "https://wa.me/?text=",
    }

    def compartilhar(self, rede: RedeSocial, mensagem: str) -> str:
        return self._enderecos[rede] + quote_plus(mensagem)
