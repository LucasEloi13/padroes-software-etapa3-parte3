"""Padrão State."""

from datetime import date
from decimal import Decimal

import pytest

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.dominio.jogo import Jogo, Plataforma
from locadora.core.dominio.locacao import Locacao, StatusLocacao

HOJE = date(2026, 12, 15)


@pytest.fixture
def cliente():
    return Cliente(1, "Ana", "ana@email.com", "9999", "hash")


@pytest.fixture
def jogo():
    halo = Jogo(1, "Halo")
    return halo.adicionar_plataforma(1, Plataforma(911, "Xbox"), Decimal("4.00"), 5)


def test_locacao_nova_comeca_aberta_com_a_data_de_hoje(cliente):
    locacao = Locacao.nova(cliente, HOJE)
    assert locacao.status == StatusLocacao.ABERTA
    assert locacao.data == HOJE


def test_nao_pode_pagar_locacao_sem_jogos(cliente):
    with pytest.raises(ErroDeNegocio):
        Locacao.nova(cliente, HOJE).pagar()


def test_fluxo_completo_aberta_paga_devolvida(cliente, jogo):
    locacao = Locacao.nova(cliente, HOJE)
    locacao.adicionar_jogo(jogo, 3, 1)
    locacao.pagar()
    assert locacao.status == StatusLocacao.PAGA
    locacao.devolver()
    assert locacao.status == StatusLocacao.DEVOLVIDA


def test_depois_de_paga_nao_aceita_novos_jogos_nem_cancelamento(cliente, jogo):
    locacao = Locacao.nova(cliente, HOJE)
    locacao.adicionar_jogo(jogo, 3, 1)
    locacao.pagar()
    with pytest.raises(ErroDeNegocio):
        locacao.adicionar_jogo(jogo, 1, 1)
    with pytest.raises(ErroDeNegocio):
        locacao.cancelar()


def test_nao_pode_devolver_locacao_que_nao_foi_paga(cliente):
    with pytest.raises(ErroDeNegocio):
        Locacao.nova(cliente, HOJE).devolver()


def test_locacao_cancelada_nao_aceita_mais_nada(cliente, jogo):
    locacao = Locacao.nova(cliente, HOJE)
    locacao.cancelar()
    assert locacao.status == StatusLocacao.CANCELADA
    with pytest.raises(ErroDeNegocio):
        locacao.adicionar_jogo(jogo, 1, 1)
    with pytest.raises(ErroDeNegocio):
        locacao.pagar()


def test_nao_permite_mesmo_jogo_na_mesma_plataforma_duas_vezes(cliente, jogo):
    locacao = Locacao.nova(cliente, HOJE)
    locacao.adicionar_jogo(jogo, 3, 1)
    with pytest.raises(ErroDeNegocio):
        locacao.adicionar_jogo(jogo, 2, 1)
