from locadora.core.dominio.excecoes import ErroDeNegocio, RecursoNaoEncontrado
from locadora.core.dominio.jogo import Jogo, JogoPlataforma, Plataforma
from locadora.core.porta.entrada import JogoService, PlataformaDoJogo
from locadora.core.porta.saida import RepositorioDeJogo, RepositorioDePlataforma
from locadora.core.servico.controle_de_estoque import ControleDeEstoque
from locadora.core.servico.buscas import buscar_jogo


class ServicoDeJogo(JogoService):
    def __init__(self, repositorio_de_jogo: RepositorioDeJogo,
                 repositorio_de_plataforma: RepositorioDePlataforma,
                 controle_de_estoque: ControleDeEstoque):
        self._repositorio_de_jogo = repositorio_de_jogo
        self._repositorio_de_plataforma = repositorio_de_plataforma
        self._controle_de_estoque = controle_de_estoque

    def cadastrar_plataforma(self, nome: str) -> Plataforma:
        return self._repositorio_de_plataforma.salvar(Plataforma(None, nome))

    def listar_plataformas(self) -> list[Plataforma]:
        return self._repositorio_de_plataforma.listar_todas()

    def cadastrar_jogo(self, titulo: str, plataformas: list[PlataformaDoJogo]) -> Jogo:
        if not plataformas:
            raise ErroDeNegocio("jogo.sem.plataforma")
        jogo = Jogo(None, titulo)
        for dados in plataformas:
            plataforma = self._repositorio_de_plataforma.buscar_por_id(dados.plataforma_id)
            if plataforma is None:
                raise RecursoNaoEncontrado("plataforma.nao.encontrada", dados.plataforma_id)
            jogo.adicionar_plataforma(None, plataforma, dados.preco_diario, dados.quantidade)
        return self._repositorio_de_jogo.salvar(jogo)

    def buscar_jogo(self, jogo_id: int) -> Jogo:
        return buscar_jogo(self._repositorio_de_jogo, jogo_id)

    def listar_jogos(self) -> list[Jogo]:
        return self._repositorio_de_jogo.listar_todos()

    def consultar_disponibilidade(self, jogo_id: int) -> list[JogoPlataforma]:
        return list(self.buscar_jogo(jogo_id).plataformas)

    def repor_estoque(self, jogo_id: int, plataforma_id: int, quantidade: int) -> Jogo:
        return self._controle_de_estoque.devolver(jogo_id, plataforma_id, quantidade)
