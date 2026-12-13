"""Uso de console na loja e conta do cliente."""

from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.conta import ContaDoCliente
from locadora.core.dominio.console import Acessorio, Console, TipoAcessorioExtra, UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.dominio.jogo import Jogo, Plataforma
from locadora.core.dominio.locacao import Locacao

CLIENTE = Cliente(1, "Ana", "ana@email.com", "9999", "hash")
INICIO = datetime(2026, 12, 15, 14, 0)


def xbox() -> Console:
    return Console(1, "Xbox One", Decimal("10.00"), [Acessorio(None, "Controle"), Acessorio(None, "Headphone")])


def test_nao_deixa_criar_console_sem_preco():
    with pytest.raises(ErroDeNegocio):
        Console(None, "PS5", None)


def test_acessorios_extras_somam_ao_preco_por_hora():
    uso = UtilizacaoDoConsolePeloCliente(None, xbox(), CLIENTE, INICIO, INICIO + timedelta(hours=1),
                                         [TipoAcessorioExtra.HEADPHONE, TipoAcessorioExtra.KINECT])
    assert uso.preco_por_hora() == Decimal("17.00")  # 10 + 2 + 5
    assert uso.descricao() == "Xbox One + Headphone + Kinect por 1h"


def test_fracao_de_hora_e_cobrada_como_hora_cheia():
    uso = UtilizacaoDoConsolePeloCliente(None, xbox(), CLIENTE, INICIO, INICIO + timedelta(minutes=70),
                                         [TipoAcessorioExtra.CONTROLE])
    assert uso.calcular_horas_cobradas() == 2
    assert uso.calcular_custo() == Decimal("26.00")  # (10 + 3) x 2


def test_conta_do_cliente_soma_locacoes_e_uso_de_console():
    jogo = Jogo(1, "Halo")
    jogo.adicionar_plataforma(1, Plataforma(921, "Xbox"), Decimal("4.00"), 5)
    locacao = Locacao.nova(CLIENTE, date(2026, 12, 15))
    locacao.adicionar_jogo(jogo.buscar_plataforma(921), 2, 1)  # 8.00
    uso = UtilizacaoDoConsolePeloCliente(None, xbox(), CLIENTE, INICIO, INICIO + timedelta(hours=1))  # 10.00

    conta = ContaDoCliente(CLIENTE, [locacao], [uso])

    assert conta.calcular_custo() == Decimal("18.00")
