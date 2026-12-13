from collections.abc import Callable
from datetime import date

from locadora.core.dominio.avaliacao import Avaliacao
from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.porta.entrada import AvaliacaoService
from locadora.core.porta.saida import (
    CompartilhadorRedeSocial,
    RedeSocial,
    RepositorioDeAvaliacao,
    RepositorioDeCliente,
    RepositorioDeJogo,
    RepositorioDeLocacao,
)
from locadora.core.servico.buscas import buscar_jogo, buscar_cliente


class ServicoDeAvaliacao(AvaliacaoService):
    def __init__(self, repositorio_de_avaliacao: RepositorioDeAvaliacao,
                 repositorio_de_jogo: RepositorioDeJogo,
                 repositorio_de_cliente: RepositorioDeCliente,
                 repositorio_de_locacao: RepositorioDeLocacao,
                 compartilhador_rede_social: CompartilhadorRedeSocial,
                 relogio: Callable[[], date] = date.today):
        self._repositorio_de_avaliacao = repositorio_de_avaliacao
        self._repositorio_de_jogo = repositorio_de_jogo
        self._repositorio_de_cliente = repositorio_de_cliente
        self._repositorio_de_locacao = repositorio_de_locacao
        self._compartilhador = compartilhador_rede_social
        self._hoje = relogio

    def avaliar_jogo(self, cliente_id: int, jogo_id: int, nota: int, comentario: str | None,
                     compartilhar: bool) -> Avaliacao:
        cliente = buscar_cliente(self._repositorio_de_cliente, cliente_id)
        jogo = buscar_jogo(self._repositorio_de_jogo, jogo_id)
        if not self._cliente_ja_locou_jogo(cliente_id, jogo_id):
            raise ErroDeNegocio("avaliacao.cliente.nao.locou")
        if self._repositorio_de_avaliacao.existe_por_cliente_e_jogo(cliente_id, jogo_id):
            raise ErroDeNegocio("avaliacao.duplicada")
        salva = self._repositorio_de_avaliacao.salvar(
            Avaliacao(None, cliente, jogo, nota, comentario, self._hoje()))
        if compartilhar:
            self._compartilhador.compartilhar(
                RedeSocial.X, f"{cliente.nome} deu nota {nota} para {jogo.titulo} na Locadora de Jogos!")
        return salva

    def listar_avaliacoes(self, jogo_id: int) -> list[Avaliacao]:
        buscar_jogo(self._repositorio_de_jogo, jogo_id)
        return self._repositorio_de_avaliacao.buscar_por_jogo(jogo_id)

    def calcular_media(self, jogo_id: int) -> float:
        avaliacoes = self.listar_avaliacoes(jogo_id)
        if not avaliacoes:
            return 0.0
        return round(sum(a.nota for a in avaliacoes) / len(avaliacoes), 1)

    def _cliente_ja_locou_jogo(self, cliente_id: int, jogo_id: int) -> bool:
        """Só pode avaliar quem pagou uma locação com o jogo."""
        return any(locacao.foi_paga() and locacao.contem_jogo(jogo_id)
                   for locacao in self._repositorio_de_locacao.buscar_por_cliente(cliente_id))
