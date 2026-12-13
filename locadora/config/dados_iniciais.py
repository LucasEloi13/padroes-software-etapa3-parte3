"""Carrega dados de exemplo usando as próprias portas de entrada."""

from decimal import Decimal

from locadora.core.porta.entrada import ClienteService, ConsoleService, JogoService, PlataformaDoJogo


def carregar(jogos: JogoService, clientes: ClienteService, consoles: ConsoleService) -> None:
    xbox = jogos.cadastrar_plataforma("Xbox")
    ps3 = jogos.cadastrar_plataforma("PS3")
    ps4 = jogos.cadastrar_plataforma("PS4")
    pc = jogos.cadastrar_plataforma("PC")

    jogos.cadastrar_jogo("God of War", [PlataformaDoJogo(ps3.id, Decimal("5.00"), 2),
                                        PlataformaDoJogo(ps4.id, Decimal("8.00"), 3)])
    jogos.cadastrar_jogo("Forza Horizon 5", [PlataformaDoJogo(xbox.id, Decimal("7.50"), 2),
                                             PlataformaDoJogo(pc.id, Decimal("6.00"), 4)])
    jogos.cadastrar_jogo("Minecraft", [PlataformaDoJogo(xbox.id, Decimal("4.00"), 5),
                                       PlataformaDoJogo(pc.id, Decimal("3.50"), 5)])
    jogos.cadastrar_jogo("Elden Ring", [PlataformaDoJogo(pc.id, Decimal("9.90"), 0)])  # esgotado, para testar reserva

    clientes.cadastrar_cliente("Maria Silva", "maria@email.com", "(98) 99999-0001", "senha123")
    clientes.cadastrar_cliente("João Souza", "joao@email.com", "(98) 99999-0002", "senha456")

    consoles.cadastrar_console("Xbox Series X", Decimal("12.00"), ["Controle", "Headphone"])
    consoles.cadastrar_console("PlayStation 5", Decimal("15.00"), ["Controle"])
