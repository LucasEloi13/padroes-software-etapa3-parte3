from locadora.core.dominio.cliente import Cliente
from locadora.core.dominio.conta import ContaDoCliente
from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.dominio.locacao import StatusLocacao
from locadora.core.porta.entrada import ClienteService
from locadora.core.porta.saida import (
    CriptografiaDeSenha,
    RepositorioDeCliente,
    RepositorioDeConsole,
    RepositorioDeLocacao,
)
from locadora.core.servico.buscas import buscar_cliente


class ServicoDeCliente(ClienteService):
    TAMANHO_MINIMO_SENHA = 6

    def __init__(self, repositorio_de_cliente: RepositorioDeCliente,
                 repositorio_de_locacao: RepositorioDeLocacao,
                 repositorio_de_console: RepositorioDeConsole,
                 criptografia_de_senha: CriptografiaDeSenha):
        self._repositorio_de_cliente = repositorio_de_cliente
        self._repositorio_de_locacao = repositorio_de_locacao
        self._repositorio_de_console = repositorio_de_console
        self._criptografia = criptografia_de_senha

    def cadastrar_cliente(self, nome: str, email: str, telefone: str | None, senha: str) -> Cliente:
        if senha is None or len(senha) < self.TAMANHO_MINIMO_SENHA:
            raise ErroDeNegocio("cliente.senha.curta", self.TAMANHO_MINIMO_SENHA)
        cliente = Cliente(None, nome, email, telefone, self._criptografia.codificar(senha))
        if self._repositorio_de_cliente.existe_por_email(cliente.email):
            raise ErroDeNegocio("cliente.email.duplicado", cliente.email)
        return self._repositorio_de_cliente.salvar(cliente)

    def buscar_cliente(self, cliente_id: int) -> Cliente:
        return buscar_cliente(self._repositorio_de_cliente, cliente_id)

    def listar_clientes(self) -> list[Cliente]:
        return self._repositorio_de_cliente.listar_todos()

    def consultar_conta(self, cliente_id: int) -> ContaDoCliente:
        """Junta tudo o que o cliente consumiu, menos as locações canceladas."""
        cliente = self.buscar_cliente(cliente_id)
        locacoes = [l for l in self._repositorio_de_locacao.buscar_por_cliente(cliente_id)
                    if l.status != StatusLocacao.CANCELADA]
        utilizacoes = self._repositorio_de_console.buscar_utilizacoes_do_cliente(cliente_id)
        return ContaDoCliente(cliente, locacoes, utilizacoes)
