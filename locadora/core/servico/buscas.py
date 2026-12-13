"""Buscas usadas por vários serviços: lançam RecursoNaoEncontrado quando o id não existe."""

from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.excecoes import RecursoNaoEncontrado
from locadora.core.dominio.jogo import Jogo
from locadora.core.porta.saida import RepositorioDeCliente, RepositorioDeJogo


def buscar_jogo(repositorio: RepositorioDeJogo, jogo_id: int) -> Jogo:
    jogo = repositorio.buscar_por_id(jogo_id)
    if jogo is None:
        raise RecursoNaoEncontrado("jogo.nao.encontrado", jogo_id)
    return jogo


def buscar_cliente(repositorio: RepositorioDeCliente, cliente_id: int) -> Cliente:
    cliente = repositorio.buscar_por_id(cliente_id)
    if cliente is None:
        raise RecursoNaoEncontrado("cliente.nao.encontrado", cliente_id)
    return cliente
