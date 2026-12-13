"""DTOs da API: o formato do JSON que entra e sai.

Ficam no adaptador para o core não depender do formato HTTP. O Pydantic
valida os campos (obrigatório, mínimo, máximo...) antes de chegar ao core.
No Python os nomes são snake_case; no JSON viram camelCase (clienteId, jogoId...).
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer
from pydantic.alias_generators import to_camel

from locadora.core.dominio.avaliacao import Avaliacao
from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.console import Console, TipoAcessorioExtra, UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.conta import ContaDoCliente
from locadora.core.dominio.jogo import Jogo, JogoPlataforma, Plataforma
from locadora.core.dominio.locacao import ItemLocacao, Locacao, StatusLocacao
from locadora.core.dominio.reserva import Reserva, StatusReserva
from locadora.core.porta.saida import RedeSocial

# Valores em dinheiro saem no JSON como número (e não como texto).
Dinheiro = Annotated[Decimal, PlainSerializer(float, return_type=float)]


class Dto(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, serialize_by_alias=True)


# ============================================================ requisições

class PlataformaRequest(Dto):
    nome: str = Field(min_length=1)


class PlataformaDoJogoRequest(Dto):
    plataforma_id: int
    preco_diario: Decimal = Field(gt=0)
    quantidade: int = Field(ge=0)


class JogoRequest(Dto):
    titulo: str = Field(min_length=1)
    plataformas: list[PlataformaDoJogoRequest] = Field(min_length=1)


class ReporEstoqueRequest(Dto):
    plataforma_id: int
    quantidade: int = Field(gt=0)


class ClienteRequest(Dto):
    nome: str = Field(min_length=1)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    telefone: str | None = None
    senha: str = Field(min_length=6)


class CriarLocacaoRequest(Dto):
    cliente_id: int


class AdicionarJogoRequest(Dto):
    jogo_id: int
    plataforma_id: int
    dias: int = Field(ge=1)
    quantidade: int = Field(default=1, ge=1)


class CompartilharRequest(Dto):
    rede: RedeSocial


class ReservaRequest(Dto):
    cliente_id: int
    jogo_id: int
    plataforma_id: int


class AvaliacaoRequest(Dto):
    cliente_id: int
    nota: int = Field(ge=1, le=5)
    comentario: str | None = Field(default=None, max_length=500)
    compartilhar: bool = False


class ConsoleRequest(Dto):
    nome: str = Field(min_length=1)
    preco_por_hora: Decimal = Field(gt=0)
    acessorios: list[str] = []


class UtilizacaoRequest(Dto):
    cliente_id: int
    inicio: datetime
    fim: datetime
    extras: list[TipoAcessorioExtra] = []


# ============================================================ respostas

class PlataformaResponse(Dto):
    id: int
    nome: str

    @staticmethod
    def de(p: Plataforma) -> PlataformaResponse:
        return PlataformaResponse(id=p.id, nome=p.nome)


class JogoPlataformaResponse(Dto):
    plataforma_id: int
    plataforma: str
    preco_diario: Dinheiro
    quantidade_disponivel: int
    disponivel: bool

    @staticmethod
    def de(jp: JogoPlataforma) -> JogoPlataformaResponse:
        return JogoPlataformaResponse(plataforma_id=jp.plataforma.id, plataforma=jp.plataforma.nome,
                                      preco_diario=jp.preco_diario,
                                      quantidade_disponivel=jp.quantidade_disponivel,
                                      disponivel=jp.esta_disponivel())


class JogoResponse(Dto):
    id: int
    titulo: str
    plataformas: list[JogoPlataformaResponse]

    @staticmethod
    def de(jogo: Jogo) -> JogoResponse:
        return JogoResponse(id=jogo.id, titulo=jogo.titulo,
                            plataformas=[JogoPlataformaResponse.de(jp) for jp in jogo.plataformas])


class ClienteResponse(Dto):
    """A senha nunca sai na resposta."""

    id: int
    nome: str
    email: str
    telefone: str | None

    @staticmethod
    def de(c: Cliente) -> ClienteResponse:
        return ClienteResponse(id=c.id, nome=c.nome, email=c.email, telefone=c.telefone)


class ItemContaResponse(Dto):
    descricao: str
    valor: Dinheiro


class ContaResponse(Dto):
    cliente_id: int
    nome_cliente: str
    itens: list[ItemContaResponse]
    total: Dinheiro

    @staticmethod
    def de(conta: ContaDoCliente) -> ContaResponse:
        itens = [ItemContaResponse(descricao=l.descricao(), valor=l.calcular_custo()) for l in conta.locacoes]
        itens += [ItemContaResponse(descricao=u.descricao(), valor=u.calcular_custo()) for u in conta.utilizacoes]
        return ContaResponse(cliente_id=conta.cliente.id, nome_cliente=conta.cliente.nome,
                             itens=itens, total=conta.calcular_custo())


class ItemLocacaoResponse(Dto):
    jogo_id: int
    titulo: str
    plataforma_id: int
    plataforma: str
    preco_diario: Dinheiro
    dias: int
    quantidade: int
    estrategia_de_preco: str
    subtotal: Dinheiro
    data_devolucao: date

    @staticmethod
    def de(item: ItemLocacao, data_da_locacao: date) -> ItemLocacaoResponse:
        jp = item.jogo_plataforma
        return ItemLocacaoResponse(
            jogo_id=jp.jogo.id, titulo=jp.jogo.titulo,
            plataforma_id=jp.plataforma.id, plataforma=jp.plataforma.nome,
            preco_diario=item.preco_diario, dias=item.dias, quantidade=item.quantidade,
            estrategia_de_preco=item.estrategia_de_preco().nome,
            subtotal=item.calcular_custo(),
            data_devolucao=item.calcular_data_de_devolucao(data_da_locacao),
        )


class LocacaoResponse(Dto):
    id: int
    cliente_id: int
    nome_cliente: str
    data: date
    status: StatusLocacao
    status_descricao: str
    itens: list[ItemLocacaoResponse]
    total: Dinheiro

    @staticmethod
    def de(locacao: Locacao, status_descricao: str) -> LocacaoResponse:
        return LocacaoResponse(
            id=locacao.id, cliente_id=locacao.cliente.id, nome_cliente=locacao.cliente.nome,
            data=locacao.data, status=locacao.status, status_descricao=status_descricao,
            itens=[ItemLocacaoResponse.de(i, locacao.data) for i in locacao.itens],
            total=locacao.calcular_custo(),
        )


class CustoResponse(Dto):
    locacao_id: int
    valor: Dinheiro
    valor_formatado: str


class CompartilhamentoResponse(Dto):
    rede: RedeSocial
    link: str


class LembretesResponse(Dto):
    lembretes_enviados: int


class ReservaResponse(Dto):
    id: int
    cliente_id: int
    jogo: str
    plataforma: str
    data: date
    status: StatusReserva

    @staticmethod
    def de(r: Reserva) -> ReservaResponse:
        return ReservaResponse(id=r.id, cliente_id=r.cliente.id, jogo=r.jogo_plataforma.jogo.titulo,
                               plataforma=r.jogo_plataforma.plataforma.nome, data=r.data, status=r.status)


class AvaliacaoResponse(Dto):
    id: int
    cliente: str
    nota: int
    comentario: str | None
    data: date

    @staticmethod
    def de(a: Avaliacao) -> AvaliacaoResponse:
        return AvaliacaoResponse(id=a.id, cliente=a.cliente.nome, nota=a.nota, comentario=a.comentario, data=a.data)


class AvaliacoesDoJogoResponse(Dto):
    jogo_id: int
    media: float
    quantidade: int
    avaliacoes: list[AvaliacaoResponse]


class ConsoleResponse(Dto):
    id: int
    nome: str
    preco_por_hora: Dinheiro
    acessorios: list[str]

    @staticmethod
    def de(c: Console) -> ConsoleResponse:
        return ConsoleResponse(id=c.id, nome=c.nome, preco_por_hora=c.preco_por_hora,
                               acessorios=[a.nome for a in c.acessorios])


class UtilizacaoResponse(Dto):
    id: int
    console_id: int
    cliente_id: int
    descricao: str
    preco_por_hora: Dinheiro
    horas_cobradas: int
    total: Dinheiro

    @staticmethod
    def de(u: UtilizacaoDoConsolePeloCliente) -> UtilizacaoResponse:
        return UtilizacaoResponse(id=u.id, console_id=u.console.id, cliente_id=u.cliente.id,
                                  descricao=u.descricao(), preco_por_hora=u.preco_por_hora(),
                                  horas_cobradas=u.calcular_horas_cobradas(), total=u.calcular_custo())


class ErroResponse(Dto):
    status: int
    mensagem: str
    campos: dict[str, str] | None = None
