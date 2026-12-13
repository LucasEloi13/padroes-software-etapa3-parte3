from datetime import datetime
from decimal import Decimal

from locadora.core.dominio.console import Acessorio, Console, TipoAcessorioExtra, UtilizacaoDoConsolePeloCliente
from locadora.core.dominio.excecoes import RecursoNaoEncontrado
from locadora.core.porta.entrada import ConsoleService
from locadora.core.porta.saida import RepositorioDeCliente, RepositorioDeConsole
from locadora.core.servico.buscas import buscar_cliente


class ServicoDeConsole(ConsoleService):
    def __init__(self, repositorio_de_console: RepositorioDeConsole,
                 repositorio_de_cliente: RepositorioDeCliente):
        self._repositorio_de_console = repositorio_de_console
        self._repositorio_de_cliente = repositorio_de_cliente

    def cadastrar_console(self, nome: str, preco_por_hora: Decimal, acessorios: list[str] | None) -> Console:
        console = Console(None, nome, preco_por_hora, [Acessorio(None, a) for a in acessorios or []])
        return self._repositorio_de_console.salvar(console)

    def listar_consoles(self) -> list[Console]:
        return self._repositorio_de_console.listar_todos()

    def registrar_utilizacao(self, console_id: int, cliente_id: int, inicio: datetime, fim: datetime,
                             extras: list[TipoAcessorioExtra] | None) -> UtilizacaoDoConsolePeloCliente:
        console = self._repositorio_de_console.buscar_por_id(console_id)
        if console is None:
            raise RecursoNaoEncontrado("console.nao.encontrado", console_id)
        cliente = buscar_cliente(self._repositorio_de_cliente, cliente_id)
        utilizacao = UtilizacaoDoConsolePeloCliente(None, console, cliente, inicio, fim, extras)
        return self._repositorio_de_console.salvar_utilizacao(utilizacao)
