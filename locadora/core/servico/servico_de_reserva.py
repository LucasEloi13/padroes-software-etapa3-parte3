from collections.abc import Callable
from datetime import date

from locadora.core.dominio.excecoes import ErroDeNegocio
from locadora.core.dominio.reserva import Reserva, StatusReserva
from locadora.core.porta.entrada import ReservaService
from locadora.core.porta.saida import RepositorioDeCliente, RepositorioDeJogo, RepositorioDeReserva
from locadora.core.servico.buscas import buscar_jogo, buscar_cliente


class ServicoDeReserva(ReservaService):
    def __init__(self, repositorio_de_reserva: RepositorioDeReserva,
                 repositorio_de_jogo: RepositorioDeJogo,
                 repositorio_de_cliente: RepositorioDeCliente,
                 relogio: Callable[[], date] = date.today):
        self._repositorio_de_reserva = repositorio_de_reserva
        self._repositorio_de_jogo = repositorio_de_jogo
        self._repositorio_de_cliente = repositorio_de_cliente
        self._hoje = relogio

    def reservar(self, cliente_id: int, jogo_id: int, plataforma_id: int) -> Reserva:
        cliente = buscar_cliente(self._repositorio_de_cliente, cliente_id)
        jogo_plataforma = buscar_jogo(self._repositorio_de_jogo, jogo_id).buscar_plataforma(plataforma_id)
        # Só faz sentido reservar o que está esgotado.
        if jogo_plataforma.esta_disponivel():
            raise ErroDeNegocio("reserva.jogo.disponivel")
        reserva = Reserva(None, cliente, jogo_plataforma, self._hoje(), StatusReserva.ATIVA)
        return self._repositorio_de_reserva.salvar(reserva)
