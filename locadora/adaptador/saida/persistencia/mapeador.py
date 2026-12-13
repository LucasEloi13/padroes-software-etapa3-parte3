"""Converte linhas do banco (entidades) em objetos do domínio.

O domínio não conhece o SQLAlchemy. Se trocar o banco, só este pacote muda.
"""

from locadora.adaptador.saida.persistencia.entidades import (
    AvaliacaoEntity,
    ClienteEntity,
    ConsoleEntity,
    JogoEntity,
    JogoPlataformaEntity,
    LocacaoEntity,
    PlataformaEntity,
    ReservaEntity,
    UtilizacaoConsoleEntity,
)
from locadora.core.dominio.avaliacao import Avaliacao
from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.console import Acessorio, Console, TipoAcessorioExtra, UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.jogo import Jogo, JogoPlataforma, Plataforma
from locadora.core.dominio.locacao import ItemLocacao, Locacao, StatusLocacao
from locadora.core.dominio.reserva import Reserva, StatusReserva


def plataforma(entity: PlataformaEntity) -> Plataforma:
    return Plataforma(entity.id, entity.nome)


def jogo(entity: JogoEntity) -> Jogo:
    resultado = Jogo(entity.id, entity.titulo)
    for jp in entity.plataformas:
        resultado.adicionar_plataforma(jp.id, plataforma(jp.plataforma), jp.preco_diario,
                                       jp.quantidade_disponivel)
    return resultado


def jogo_plataforma(entity: JogoPlataformaEntity) -> JogoPlataforma:
    return jogo(entity.jogo).buscar_plataforma(entity.plataforma_id)


def cliente(entity: ClienteEntity) -> Cliente:
    return Cliente(entity.id, entity.nome, entity.email, entity.telefone, entity.senha)


def locacao(entity: LocacaoEntity) -> Locacao:
    itens = [ItemLocacao(jogo_plataforma(item.jogo_plataforma), item.preco_diario, item.dias, item.quantidade)
             for item in entity.itens]
    return Locacao(entity.id, cliente(entity.cliente), entity.data, StatusLocacao(entity.status), itens)


def console(entity: ConsoleEntity) -> Console:
    acessorios = [Acessorio(a.id, a.nome) for a in entity.acessorios]
    return Console(entity.id, entity.nome, entity.preco_por_hora, acessorios)


def utilizacao(entity: UtilizacaoConsoleEntity) -> UtilizacaoDoConsolePeloCliente:
    extras = [TipoAcessorioExtra(e) for e in entity.extras or []]
    return UtilizacaoDoConsolePeloCliente(entity.id, console(entity.console), cliente(entity.cliente),
                                          entity.inicio, entity.fim, extras)


def avaliacao(entity: AvaliacaoEntity) -> Avaliacao:
    return Avaliacao(entity.id, cliente(entity.cliente), jogo(entity.jogo), entity.nota,
                     entity.comentario, entity.data)


def reserva(entity: ReservaEntity) -> Reserva:
    return Reserva(entity.id, cliente(entity.cliente), jogo_plataforma(entity.jogo_plataforma),
                   entity.data, StatusReserva(entity.status))
