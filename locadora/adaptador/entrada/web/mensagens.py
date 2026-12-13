"""Tradução das mensagens para o idioma pedido no header Accept-Language.

O core só lança códigos (ex.: "locacao.nao.encontrada"). Quem transforma o
código em texto, no idioma do cliente, é este adaptador.
"""

import json
from decimal import Decimal
from pathlib import Path

_PASTA = Path(__file__).parent / "i18n"
_TEXTOS = {idioma: json.loads((_PASTA / f"{idioma}.json").read_text(encoding="utf-8"))
           for idioma in ("pt", "en", "es")}
IDIOMA_PADRAO = "pt"


def idioma_do_header(accept_language: str | None) -> str:
    """'en-US,en;q=0.9' -> 'en'. Se não reconhecer, usa português."""
    if accept_language:
        for parte in accept_language.split(","):
            idioma = parte.split(";")[0].strip().lower()[:2]
            if idioma in _TEXTOS:
                return idioma
    return IDIOMA_PADRAO


class Tradutor:
    def __init__(self, idioma: str = IDIOMA_PADRAO):
        self.idioma = idioma if idioma in _TEXTOS else IDIOMA_PADRAO

    def traduzir(self, codigo: str, *argumentos) -> str:
        texto = _TEXTOS[self.idioma].get(codigo, codigo)
        return texto.format(*argumentos)

    def formatar_real(self, valor: Decimal) -> str:
        """Ex.: pt 'R$ 1.234,56' | en 'R$1,234.56' | es '1.234,56 R$'."""
        numero = f"{valor:,.2f}"  # 1,234.56
        if self.idioma == "en":
            return f"R${numero}"
        numero = numero.replace(",", "_").replace(".", ",").replace("_", ".")  # 1.234,56
        if self.idioma == "es":
            return f"{numero} R$"
        return f"R$ {numero}"
