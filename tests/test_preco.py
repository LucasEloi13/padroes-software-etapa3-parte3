"""Strategy: preço padrão ou com desconto de longo prazo."""

from decimal import Decimal

from locadora.core.dominio.jogo import Jogo, Plataforma
from locadora.core.dominio.locacao import ItemLocacao
from locadora.core.dominio.preco import PrecoLongoPrazo, PrecoPadrao


def criar_jogo() -> Jogo:
    jogo = Jogo(1, "FIFA")
    jogo.adicionar_plataforma(1, Plataforma(901, "Xbox"), Decimal("5.00"), 3)
    jogo.adicionar_plataforma(2, Plataforma(902, "PS4"), Decimal("8.00"), 3)
    return jogo


def test_mesmo_jogo_tem_preco_diferente_por_plataforma():
    jogo = criar_jogo()
    assert jogo.buscar_plataforma(901).preco_diario == Decimal("5.00")
    assert jogo.buscar_plataforma(902).preco_diario == Decimal("8.00")


def test_locacao_curta_usa_preco_padrao():
    item = ItemLocacao.novo(criar_jogo().buscar_plataforma(902), dias=2, quantidade=1)
    assert isinstance(item.estrategia_de_preco(), PrecoPadrao)
    assert item.calcular_custo() == Decimal("16.00")  # 8 x 2


def test_locacao_de_sete_dias_ou_mais_tem_dez_por_cento_de_desconto():
    item = ItemLocacao.novo(criar_jogo().buscar_plataforma(902), dias=7, quantidade=2)
    assert isinstance(item.estrategia_de_preco(), PrecoLongoPrazo)
    assert item.calcular_custo() == Decimal("100.80")  # 8 x 7 x 2 = 112 - 10%
