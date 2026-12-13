"""Tabelas do banco (modelos do SQLAlchemy).

Ficam separadas das classes do domínio para o core não ter nenhum detalhe
de banco. O mapeador.py converte uma coisa na outra.
"""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import JSON, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class PlataformaEntity(Base):
    __tablename__ = "plataforma"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(50))


class JogoEntity(Base):
    __tablename__ = "jogo"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    plataformas: Mapped[list["JogoPlataformaEntity"]] = relationship(
        back_populates="jogo", cascade="all, delete-orphan", order_by="JogoPlataformaEntity.id")


class JogoPlataformaEntity(Base):
    __tablename__ = "jogo_plataforma"
    __table_args__ = (UniqueConstraint("jogo_id", "plataforma_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    jogo_id: Mapped[int] = mapped_column(ForeignKey("jogo.id"))
    plataforma_id: Mapped[int] = mapped_column(ForeignKey("plataforma.id"))
    preco_diario: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    quantidade_disponivel: Mapped[int]

    jogo: Mapped[JogoEntity] = relationship(back_populates="plataformas")
    plataforma: Mapped[PlataformaEntity] = relationship()


class ClienteEntity(Base):
    __tablename__ = "cliente"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(150))
    email: Mapped[str] = mapped_column(String(150), unique=True)
    telefone: Mapped[str | None] = mapped_column(String(30))
    senha: Mapped[str] = mapped_column(String(100))


class LocacaoEntity(Base):
    __tablename__ = "locacao"

    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date]
    status: Mapped[str] = mapped_column(String(20))
    cliente_id: Mapped[int] = mapped_column(ForeignKey("cliente.id"))

    cliente: Mapped[ClienteEntity] = relationship()
    itens: Mapped[list["ItemLocacaoEntity"]] = relationship(
        back_populates="locacao", cascade="all, delete-orphan", order_by="ItemLocacaoEntity.id")


class ItemLocacaoEntity(Base):
    __tablename__ = "item_locacao"

    id: Mapped[int] = mapped_column(primary_key=True)
    locacao_id: Mapped[int] = mapped_column(ForeignKey("locacao.id"))
    jogo_plataforma_id: Mapped[int] = mapped_column(ForeignKey("jogo_plataforma.id"))
    preco_diario: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    dias: Mapped[int]
    quantidade: Mapped[int]

    locacao: Mapped[LocacaoEntity] = relationship(back_populates="itens")
    jogo_plataforma: Mapped[JogoPlataformaEntity] = relationship()


class ConsoleEntity(Base):
    __tablename__ = "console"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    preco_por_hora: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    acessorios: Mapped[list["AcessorioEntity"]] = relationship(
        back_populates="console", cascade="all, delete-orphan", order_by="AcessorioEntity.id")


class AcessorioEntity(Base):
    __tablename__ = "acessorio"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    console_id: Mapped[int] = mapped_column(ForeignKey("console.id"))

    console: Mapped[ConsoleEntity] = relationship(back_populates="acessorios")


class UtilizacaoConsoleEntity(Base):
    __tablename__ = "utilizacao_console"

    id: Mapped[int] = mapped_column(primary_key=True)
    console_id: Mapped[int] = mapped_column(ForeignKey("console.id"))
    cliente_id: Mapped[int] = mapped_column(ForeignKey("cliente.id"))
    inicio: Mapped[datetime]
    fim: Mapped[datetime]
    extras: Mapped[list[str]] = mapped_column(JSON, default=list)

    console: Mapped[ConsoleEntity] = relationship()
    cliente: Mapped[ClienteEntity] = relationship()


class AvaliacaoEntity(Base):
    __tablename__ = "avaliacao"
    __table_args__ = (UniqueConstraint("cliente_id", "jogo_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("cliente.id"))
    jogo_id: Mapped[int] = mapped_column(ForeignKey("jogo.id"))
    nota: Mapped[int]
    comentario: Mapped[str | None] = mapped_column(String(500))
    data: Mapped[date]

    cliente: Mapped[ClienteEntity] = relationship()
    jogo: Mapped[JogoEntity] = relationship()


class ReservaEntity(Base):
    __tablename__ = "reserva"

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("cliente.id"))
    jogo_plataforma_id: Mapped[int] = mapped_column(ForeignKey("jogo_plataforma.id"))
    data: Mapped[date]
    status: Mapped[str] = mapped_column(String(20))

    cliente: Mapped[ClienteEntity] = relationship()
    jogo_plataforma: Mapped[JogoPlataformaEntity] = relationship()
