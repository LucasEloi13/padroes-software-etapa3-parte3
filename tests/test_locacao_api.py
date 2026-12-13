"""Teste de ponta a ponta: HTTP -> controller -> core -> SQLAlchemy (SQLite)."""

import pytest
from fastapi.testclient import TestClient

from locadora.config.configuracoes import Configuracoes
from locadora.main import criar_app


@pytest.fixture
def api(tmp_path):
    config = Configuracoes(url_do_banco=f"sqlite:///{tmp_path / 'teste.db'}",
                           dados_iniciais=False, agendador_ativo=False)
    with TestClient(criar_app(config)) as cliente_http:
        yield cliente_http


def postar(api, url, json=None, esperado=200, **kwargs):
    resposta = api.post(url, json=json, **kwargs)
    assert resposta.status_code == esperado, resposta.text
    return resposta.json()


def test_fluxo_completo_de_locacao(api):
    xbox = postar(api, "/plataformas", {"nome": "Xbox"}, 201)["id"]
    pc = postar(api, "/plataformas", {"nome": "PC"}, 201)["id"]
    jogo_x = postar(api, "/jogos", {"titulo": "Jogo X", "plataformas": [
        {"plataformaId": xbox, "precoDiario": 5.00, "quantidade": 2},
        {"plataformaId": pc, "precoDiario": 3.00, "quantidade": 2}]}, 201)["id"]
    jogo_y = postar(api, "/jogos", {"titulo": "Jogo Y", "plataformas": [
        {"plataformaId": pc, "precoDiario": 4.00, "quantidade": 1}]}, 201)["id"]
    cliente = postar(api, "/clientes", {"nome": "Ana", "email": "ana@teste.com", "telefone": "9999",
                                        "senha": "segredo1"}, 201)["id"]
    locacao = postar(api, "/locacoes", {"clienteId": cliente}, 201)["id"]

    postar(api, f"/locacoes/{locacao}/jogos", {"jogoId": jogo_x, "plataformaId": xbox, "dias": 2})
    postar(api, f"/locacoes/{locacao}/jogos", {"jogoId": jogo_y, "plataformaId": pc, "dias": 7})

    # 5 x 2 = 10,00 + (4 x 7 = 28,00 - 10%) = 25,20 -> 35,20
    assert api.get(f"/locacoes/{locacao}/custo").json()["valor"] == 35.20
    detalhes = api.get(f"/locacoes/{locacao}").json()
    assert detalhes["itens"][1]["estrategiaDePreco"] == "LONGO_PRAZO"
    assert detalhes["statusDescricao"] == "Aberta"

    # remove o jogo Y e adiciona de novo: o estoque volta e baixa
    removido = api.delete(f"/locacoes/{locacao}/jogos/{jogo_y}/plataformas/{pc}")
    assert removido.status_code == 200, removido.text
    assert api.get(f"/jogos/{jogo_y}/disponibilidade").json()[0]["quantidadeDisponivel"] == 1
    postar(api, f"/locacoes/{locacao}/jogos", {"jogoId": jogo_y, "plataformaId": pc, "dias": 7})

    paga = postar(api, f"/locacoes/{locacao}/pagamento", headers={"Accept-Language": "en"})
    assert paga["status"] == "PAGA"
    assert paga["statusDescricao"] == "Paid"

    # State: depois de paga não aceita jogo novo
    postar(api, f"/locacoes/{locacao}/jogos", {"jogoId": jogo_x, "plataformaId": pc, "dias": 1}, 422)

    postar(api, f"/jogos/{jogo_y}/avaliacoes",
           {"clienteId": cliente, "nota": 5, "comentario": "Muito bom", "compartilhar": True}, 201)
    assert api.get(f"/jogos/{jogo_y}/avaliacoes").json()["media"] == 5.0

    conta = api.get(f"/clientes/{cliente}/conta")
    assert conta.status_code == 200
    assert conta.json()["total"] == 35.20

    postar(api, f"/locacoes/{locacao}/devolucao")


def test_erro_traduzido_conforme_o_idioma(api):
    em_ingles = api.get("/locacoes/999", headers={"Accept-Language": "en"})
    assert em_ingles.status_code == 404
    assert em_ingles.json()["mensagem"] == "Rental 999 not found."
    assert api.get("/locacoes/999").json()["mensagem"] == "Locação 999 não encontrada."


def test_valida_campos_obrigatorios(api):
    resposta = api.post("/clientes", json={"nome": "", "email": "invalido", "senha": "123"})
    assert resposta.status_code == 400
    assert set(resposta.json()["campos"]) == {"nome", "email", "senha"}


def test_custo_formatado_no_idioma(api):
    pc = postar(api, "/plataformas", {"nome": "PC"}, 201)["id"]
    jogo = postar(api, "/jogos", {"titulo": "Jogo", "plataformas": [
        {"plataformaId": pc, "precoDiario": 27.00, "quantidade": 1}]}, 201)["id"]
    cliente = postar(api, "/clientes", {"nome": "Bia", "email": "bia@teste.com", "senha": "segredo1"}, 201)["id"]
    locacao = postar(api, "/locacoes", {"clienteId": cliente}, 201)["id"]
    postar(api, f"/locacoes/{locacao}/jogos", {"jogoId": jogo, "plataformaId": pc, "dias": 2})

    custo = api.get(f"/locacoes/{locacao}/custo").json()
    assert custo == {"locacaoId": locacao, "valor": 54.0, "valorFormatado": "R$ 54,00"}
