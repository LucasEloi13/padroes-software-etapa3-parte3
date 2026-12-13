import bcrypt

from locadora.core.porta.saida import CriptografiaDeSenha


class CriptografiaBCrypt(CriptografiaDeSenha):
    """Guarda só o hash da senha, nunca a senha pura."""

    def codificar(self, senha_pura: str) -> str:
        return bcrypt.hashpw(senha_pura.encode(), bcrypt.gensalt()).decode()
