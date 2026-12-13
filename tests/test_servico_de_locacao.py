"""Casos de uso testados sem FastAPI e sem banco, só com adaptadores em memória."""

from datetime import date
from decimal import Decimal

import pytest

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.dominio.jogo import Jogo, Plataforma
from locadora.core.dominio.locacao import StatusLocacao
from locadora.core.dominio.reserva import StatusReserva
from locadora.core.observer import AvisoDeReservaObserver, NotificadorDeDisponibilidade
from locadora.core.servico.controle_de_estoque import ControleDeEstoque
from locadora.core.servico.servico_de_locacao import ServicoDeLocacao
from locadora.core.servico.servico_de_reserva import ServicoDeReserva
from tests.fakes import (
    NotificacoesFalsas,
    PagamentoFalso,
    RedeSocialFalsa,
    RepositorioDeClienteEmMemoria,
    RepositorioDeJogoEmMemoria,
    RepositorioDeLocacaoEmMemoria,
    RepositorioDeReservaEmMemoria,
)

HOJE = date(2026, 12, 15)
XBOX = 941
PC = 942


class Cenario:
    """Monta o serviço ligando as portas aos adaptadores em memória."""

    def __init__(self):
        self.repositorio_de_locacao = RepositorioDeLocacaoEmMemoria()
        self.repositorio_de_jogo = RepositorioDeJogoEmMemoria()
        self.repositorio_de_reserva = RepositorioDeReservaEmMemoria()
        repositorio_de_cliente = RepositorioDeClienteEmMemoria()
        self.notificacoes = NotificacoesFalsas()
        self.pagamento = PagamentoFalso()

        notificador = NotificadorDeDisponibilidade()
        notificador.registrar(AvisoDeReservaObserver(self.repositorio_de_reserva, self.notificacoes))
        estoque = ControleDeEstoque(self.repositorio_de_jogo, notificador)
        relogio = lambda: HOJE  # noqa: E731

        self.servico = ServicoDeLocacao(
            self.repositorio_de_locacao, self.repositorio_de_jogo, repositorio_de_cliente, self.pagamento,
            self.notificacoes, RedeSocialFalsa(), estoque, relogio)
        self.servico_de_reserva = ServicoDeReserva(
            self.repositorio_de_reserva, self.repositorio_de_jogo, repositorio_de_cliente, relogio)

        self.cliente = repositorio_de_cliente.salvar(Cliente(None, "Ana", "ana@email.com", "9999", "hash"))
        x = Jogo(None, "Jogo X")
        x.adicionar_plataforma(None, Plataforma(XBOX, "Xbox"), Decimal("5.00"), 2)
        self.jogo_x = self.repositorio_de_jogo.salvar(x)
        y = Jogo(None, "Jogo Y")
        y.adicionar_plataforma(None, Plataforma(PC, "PC"), Decimal("4.00"), 1)
        self.jogo_y = self.repositorio_de_jogo.salvar(y)

    def estoque_do_jogo_y(self) -> int:
        return self.repositorio_de_jogo.buscar_por_id(self.jogo_y.id).buscar_plataforma(PC).quantidade_disponivel


@pytest.fixture
def c() -> Cenario:
    return Cenario()


def test_exemplo_do_enunciado_jogo_x_no_xbox_por_2_dias_e_jogo_y_no_pc_por_5_dias(c):
    locacao = c.servico.criar_locacao(c.cliente.id)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_x.id, XBOX, dias=2)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_y.id, PC, dias=5)

    assert c.servico.buscar_locacao(locacao.id).data == HOJE
    assert c.servico.calcular_custo_total(locacao.id) == Decimal("30.00")  # 5x2 + 4x5


def test_adicionar_jogo_baixa_o_estoque(c):
    locacao = c.servico.criar_locacao(c.cliente.id)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_y.id, PC, dias=1)
    assert c.estoque_do_jogo_y() == 0

    outra = c.servico.criar_locacao(c.cliente.id)
    with pytest.raises(ErroDeNegocio):
        c.servico.adicionar_jogo_a_locacao(outra.id, c.jogo_y.id, PC, dias=1)


def test_remover_jogo_devolve_ao_estoque(c):
    locacao = c.servico.criar_locacao(c.cliente.id)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_x.id, XBOX, dias=2)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_y.id, PC, dias=5)

    depois = c.servico.remover_jogo_da_locacao(locacao.id, c.jogo_y.id, PC)

    assert len(depois.itens) == 1
    assert c.estoque_do_jogo_y() == 1  # estoque voltou


def test_pagar_muda_estado_e_envia_email(c):
    locacao = c.servico.criar_locacao(c.cliente.id)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_x.id, XBOX, dias=2)

    paga = c.servico.pagar_locacao(locacao.id)

    assert paga.status == StatusLocacao.PAGA
    assert any("Pagamento confirmado" in m and "10.00" in m for m in c.notificacoes.enviadas)
    with pytest.raises(ErroDeNegocio):  # depois de paga não dá mais para remover jogos
        c.servico.remover_jogo_da_locacao(locacao.id, c.jogo_x.id, XBOX)


def test_pagamento_recusado_nao_muda_o_estado(c):
    c.pagamento.aprovar = False
    locacao = c.servico.criar_locacao(c.cliente.id)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_x.id, XBOX, dias=2)

    with pytest.raises(ErroDeNegocio):
        c.servico.pagar_locacao(locacao.id)
    assert c.servico.buscar_locacao(locacao.id).status == StatusLocacao.ABERTA


def test_observer_avisa_quem_reservou_quando_o_jogo_e_devolvido(c):
    locacao = c.servico.criar_locacao(c.cliente.id)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_y.id, PC, dias=3)  # esgota o jogo Y
    c.servico.pagar_locacao(locacao.id)
    c.servico_de_reserva.reservar(c.cliente.id, c.jogo_y.id, PC)

    c.servico.devolver_locacao(locacao.id)

    assert c.estoque_do_jogo_y() == 1
    assert c.repositorio_de_reserva.todas()[0].status == StatusReserva.NOTIFICADA
    assert any("Jogo Y" in m for m in c.notificacoes.enviadas)


def test_nao_deixa_reservar_jogo_disponivel(c):
    with pytest.raises(ErroDeNegocio):
        c.servico_de_reserva.reservar(c.cliente.id, c.jogo_x.id, XBOX)


def test_envia_lembrete_para_itens_que_vencem_amanha(c):
    locacao = c.servico.criar_locacao(c.cliente.id)
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_x.id, XBOX, dias=1)  # vence amanhã
    c.servico.adicionar_jogo_a_locacao(locacao.id, c.jogo_y.id, PC, dias=5)    # vence depois
    c.servico.pagar_locacao(locacao.id)

    assert c.servico.enviar_lembretes_de_devolucao() == 1
    lembretes = [m for m in c.notificacoes.enviadas if "Lembrete" in m]
    assert "16/12/2026" in lembretes[0]
