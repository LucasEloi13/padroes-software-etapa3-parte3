"""Adaptadores de saída de persistência: implementam as portas Repositorio* com SQLAlchemy.

Cada método pega a sessão da transação atual (banco.sessao()), grava ou lê
as entidades e devolve objetos do domínio usando o mapeador.
"""

from sqlalchemy import select

from locadora.adaptador.saida.persistencia import mapeador
from locadora.adaptador.saida.persistencia.banco import Banco
from locadora.adaptador.saida.persistencia.entidades import (
    AcessorioEntity,
    AvaliacaoEntity,
    ClienteEntity,
    ConsoleEntity,
    ItemLocacaoEntity,
    JogoEntity,
    JogoPlataformaEntity,
    LocacaoEntity,
    PlataformaEntity,
    ReservaEntity,
    UtilizacaoConsoleEntity,
)
from locadora.core.dominio.avaliacao import Avaliacao
from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.console import Console, UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.jogo import Jogo, Plataforma
from locadora.core.dominio.locacao import Locacao, StatusLocacao
from locadora.core.dominio.reserva import Reserva, StatusReserva
from locadora.core.porta.saida import (
    RepositorioDeAvaliacao,
    RepositorioDeCliente,
    RepositorioDeConsole,
    RepositorioDeJogo,
    RepositorioDeLocacao,
    RepositorioDePlataforma,
    RepositorioDeReserva,
)


class RepositorioDeLocacaoSql(RepositorioDeLocacao):
    def __init__(self, banco: Banco):
        self._banco = banco

    def salvar(self, locacao: Locacao) -> Locacao:
        sessao = self._banco.sessao()
        entity = sessao.get(LocacaoEntity, locacao.id) if locacao.id else LocacaoEntity()
        entity.data = locacao.data
        entity.status = locacao.status.value
        entity.cliente_id = locacao.cliente.id
        # Os itens são regravados a partir do domínio.
        entity.itens.clear()
        for item in locacao.itens:
            entity.itens.append(ItemLocacaoEntity(
                jogo_plataforma_id=item.jogo_plataforma.id,
                preco_diario=item.preco_diario,
                dias=item.dias,
                quantidade=item.quantidade,
            ))
        sessao.add(entity)
        sessao.flush()
        sessao.refresh(entity)
        return mapeador.locacao(entity)

    def buscar_por_id(self, id: int) -> Locacao | None:
        entity = self._banco.sessao().get(LocacaoEntity, id)
        return mapeador.locacao(entity) if entity else None

    def buscar_por_status(self, status: StatusLocacao) -> list[Locacao]:
        consulta = select(LocacaoEntity).where(LocacaoEntity.status == status.value).order_by(LocacaoEntity.id)
        return [mapeador.locacao(e) for e in self._banco.sessao().scalars(consulta)]

    def buscar_por_cliente(self, cliente_id: int) -> list[Locacao]:
        consulta = select(LocacaoEntity).where(LocacaoEntity.cliente_id == cliente_id).order_by(LocacaoEntity.id)
        return [mapeador.locacao(e) for e in self._banco.sessao().scalars(consulta)]

    def listar_todas(self) -> list[Locacao]:
        consulta = select(LocacaoEntity).order_by(LocacaoEntity.id.desc())
        return [mapeador.locacao(e) for e in self._banco.sessao().scalars(consulta)]


class RepositorioDeJogoSql(RepositorioDeJogo):
    def __init__(self, banco: Banco):
        self._banco = banco

    def salvar(self, jogo: Jogo) -> Jogo:
        sessao = self._banco.sessao()
        entity = sessao.get(JogoEntity, jogo.id) if jogo.id else JogoEntity()
        entity.titulo = jogo.titulo
        existentes = {jp.id: jp for jp in entity.plataformas}
        for jp in jogo.plataformas:
            jp_entity = existentes.get(jp.id)
            if jp_entity is None:
                jp_entity = JogoPlataformaEntity(plataforma_id=jp.plataforma.id)
                entity.plataformas.append(jp_entity)
            jp_entity.preco_diario = jp.preco_diario
            jp_entity.quantidade_disponivel = jp.quantidade_disponivel
        sessao.add(entity)
        sessao.flush()
        sessao.refresh(entity)
        return mapeador.jogo(entity)

    def buscar_por_id(self, id: int) -> Jogo | None:
        entity = self._banco.sessao().get(JogoEntity, id)
        return mapeador.jogo(entity) if entity else None

    def listar_todos(self) -> list[Jogo]:
        return [mapeador.jogo(e) for e in self._banco.sessao().scalars(select(JogoEntity).order_by(JogoEntity.id))]


class RepositorioDePlataformaSql(RepositorioDePlataforma):
    def __init__(self, banco: Banco):
        self._banco = banco

    def salvar(self, plataforma: Plataforma) -> Plataforma:
        sessao = self._banco.sessao()
        entity = sessao.get(PlataformaEntity, plataforma.id) if plataforma.id else PlataformaEntity()
        entity.nome = plataforma.nome
        sessao.add(entity)
        sessao.flush()
        return mapeador.plataforma(entity)

    def buscar_por_id(self, id: int) -> Plataforma | None:
        entity = self._banco.sessao().get(PlataformaEntity, id)
        return mapeador.plataforma(entity) if entity else None

    def listar_todas(self) -> list[Plataforma]:
        consulta = select(PlataformaEntity).order_by(PlataformaEntity.id)
        return [mapeador.plataforma(e) for e in self._banco.sessao().scalars(consulta)]


class RepositorioDeClienteSql(RepositorioDeCliente):
    def __init__(self, banco: Banco):
        self._banco = banco

    def salvar(self, cliente: Cliente) -> Cliente:
        sessao = self._banco.sessao()
        entity = sessao.get(ClienteEntity, cliente.id) if cliente.id else ClienteEntity()
        entity.nome = cliente.nome
        entity.email = cliente.email
        entity.telefone = cliente.telefone
        entity.senha = cliente.senha
        sessao.add(entity)
        sessao.flush()
        return mapeador.cliente(entity)

    def buscar_por_id(self, id: int) -> Cliente | None:
        entity = self._banco.sessao().get(ClienteEntity, id)
        return mapeador.cliente(entity) if entity else None

    def existe_por_email(self, email: str) -> bool:
        consulta = select(ClienteEntity.id).where(ClienteEntity.email == email)
        return self._banco.sessao().scalar(consulta) is not None

    def listar_todos(self) -> list[Cliente]:
        consulta = select(ClienteEntity).order_by(ClienteEntity.nome)
        return [mapeador.cliente(e) for e in self._banco.sessao().scalars(consulta)]


class RepositorioDeConsoleSql(RepositorioDeConsole):
    def __init__(self, banco: Banco):
        self._banco = banco

    def salvar(self, console: Console) -> Console:
        sessao = self._banco.sessao()
        entity = sessao.get(ConsoleEntity, console.id) if console.id else ConsoleEntity()
        entity.nome = console.nome
        entity.preco_por_hora = console.preco_por_hora
        entity.acessorios.clear()
        for acessorio in console.acessorios:
            entity.acessorios.append(AcessorioEntity(nome=acessorio.nome))
        sessao.add(entity)
        sessao.flush()
        sessao.refresh(entity)
        return mapeador.console(entity)

    def buscar_por_id(self, id: int) -> Console | None:
        entity = self._banco.sessao().get(ConsoleEntity, id)
        return mapeador.console(entity) if entity else None

    def listar_todos(self) -> list[Console]:
        consulta = select(ConsoleEntity).order_by(ConsoleEntity.id)
        return [mapeador.console(e) for e in self._banco.sessao().scalars(consulta)]

    def salvar_utilizacao(self, utilizacao: UtilizacaoDoConsolePeloCliente) -> UtilizacaoDoConsolePeloCliente:
        sessao = self._banco.sessao()
        entity = UtilizacaoConsoleEntity(
            console_id=utilizacao.console.id,
            cliente_id=utilizacao.cliente.id,
            inicio=utilizacao.inicio,
            fim=utilizacao.fim,
            extras=[e.value for e in utilizacao.extras],
        )
        sessao.add(entity)
        sessao.flush()
        sessao.refresh(entity)
        return mapeador.utilizacao(entity)

    def buscar_utilizacoes_do_cliente(self, cliente_id: int) -> list[UtilizacaoDoConsolePeloCliente]:
        consulta = (select(UtilizacaoConsoleEntity)
                    .where(UtilizacaoConsoleEntity.cliente_id == cliente_id)
                    .order_by(UtilizacaoConsoleEntity.id))
        return [mapeador.utilizacao(e) for e in self._banco.sessao().scalars(consulta)]


class RepositorioDeAvaliacaoSql(RepositorioDeAvaliacao):
    def __init__(self, banco: Banco):
        self._banco = banco

    def salvar(self, avaliacao: Avaliacao) -> Avaliacao:
        sessao = self._banco.sessao()
        entity = AvaliacaoEntity(
            cliente_id=avaliacao.cliente.id,
            jogo_id=avaliacao.jogo.id,
            nota=avaliacao.nota,
            comentario=avaliacao.comentario,
            data=avaliacao.data,
        )
        sessao.add(entity)
        sessao.flush()
        sessao.refresh(entity)
        return mapeador.avaliacao(entity)

    def buscar_por_jogo(self, jogo_id: int) -> list[Avaliacao]:
        consulta = select(AvaliacaoEntity).where(AvaliacaoEntity.jogo_id == jogo_id).order_by(AvaliacaoEntity.id)
        return [mapeador.avaliacao(e) for e in self._banco.sessao().scalars(consulta)]

    def existe_por_cliente_e_jogo(self, cliente_id: int, jogo_id: int) -> bool:
        consulta = select(AvaliacaoEntity.id).where(AvaliacaoEntity.cliente_id == cliente_id,
                                                    AvaliacaoEntity.jogo_id == jogo_id)
        return self._banco.sessao().scalar(consulta) is not None


class RepositorioDeReservaSql(RepositorioDeReserva):
    def __init__(self, banco: Banco):
        self._banco = banco

    def salvar(self, reserva: Reserva) -> Reserva:
        sessao = self._banco.sessao()
        entity = sessao.get(ReservaEntity, reserva.id) if reserva.id else ReservaEntity()
        entity.cliente_id = reserva.cliente.id
        entity.jogo_plataforma_id = reserva.jogo_plataforma.id
        entity.data = reserva.data
        entity.status = reserva.status.value
        sessao.add(entity)
        sessao.flush()
        sessao.refresh(entity)
        return mapeador.reserva(entity)

    def buscar_ativas_por_jogo_plataforma(self, jogo_plataforma_id: int) -> list[Reserva]:
        consulta = (select(ReservaEntity)
                    .where(ReservaEntity.jogo_plataforma_id == jogo_plataforma_id,
                           ReservaEntity.status == StatusReserva.ATIVA.value)
                    .order_by(ReservaEntity.id))
        return [mapeador.reserva(e) for e in self._banco.sessao().scalars(consulta)]
