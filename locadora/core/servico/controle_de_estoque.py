from locadora.core.dominio.excecoes import RecursoNaoEncontrado
from locadora.core.dominio.jogo import Jogo
from locadora.core.observer import NotificadorDeDisponibilidade
from locadora.core.porta.saida import RepositorioDeJogo


class ControleDeEstoque:
    """Devolve jogos ao estoque e dispara o Observer quando um jogo esgotado volta."""

    def __init__(self, repositorio_de_jogo: RepositorioDeJogo,
                 notificador_de_disponibilidade: NotificadorDeDisponibilidade):
        self._repositorio_de_jogo = repositorio_de_jogo
        self._notificador = notificador_de_disponibilidade

    def devolver(self, jogo_id: int, plataforma_id: int, quantidade: int) -> Jogo:
        jogo = self._repositorio_de_jogo.buscar_por_id(jogo_id)
        if jogo is None:
            raise RecursoNaoEncontrado("jogo.nao.encontrado", jogo_id)
        voltou_a_ficar_disponivel = jogo.buscar_plataforma(plataforma_id).adicionar_ao_estoque(quantidade)
        salvo = self._repositorio_de_jogo.salvar(jogo)
        if voltou_a_ficar_disponivel:
            self._notificador.notificar(salvo.buscar_plataforma(plataforma_id))
        return salvo
