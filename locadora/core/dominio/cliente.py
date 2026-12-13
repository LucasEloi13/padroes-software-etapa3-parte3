from locadora.core.dominio.excecoes import ErroDeNegocio


class Cliente:
    def __init__(self, id: int | None, nome: str, email: str, telefone: str | None, senha: str):
        if not nome or not nome.strip():
            raise ErroDeNegocio("cliente.nome.obrigatorio")
        if not email or "@" not in email:
            raise ErroDeNegocio("cliente.email.invalido")
        if not senha or not senha.strip():
            raise ErroDeNegocio("cliente.senha.obrigatoria")
        self.id = id
        self.nome = nome.strip()
        self.email = email.strip().lower()
        self.telefone = telefone
        self.senha = senha  # sempre o hash, nunca a senha pura
