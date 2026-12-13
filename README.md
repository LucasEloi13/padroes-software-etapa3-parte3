# Locadora de jogos

Atividade de Padrões de Software (IFMA): locadora de jogos digitais com arquitetura hexagonal.

![Arquitetura hexagonal da locadora](docs/arquitetura/hexagono.svg)

- `ROTEIRO.md`: roteiro da apresentação, em 10 minutos, dividido entre duas pessoas.
- `RESUMO.md`: explicação completa da arquitetura, das regras de negócio e dos padrões.
- `docs/arquitetura/`: o hexágono acima e os diagramas C4 (contexto, containers, componentes, fluxos e implantação).

## Como rodar

São três partes, cada uma num terminal.

**1. API (backend).** Na raiz do projeto:

```bash
uv run python -m locadora
```

Sobe em `http://localhost:8080`, já com plataformas, jogos, dois clientes e dois consoles de exemplo. A documentação interativa dos endpoints fica em `http://localhost:8080/docs`. Os e-mails e pagamentos simulados aparecem neste terminal.

Sem o uv, com Python 3.11 ou mais novo: `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install fastapi uvicorn sqlalchemy bcrypt pytest httpx2` e `python -m locadora`.

**2. Frontend.** Em outro terminal:

```bash
cd frontend
npm install     # só na primeira vez
npm run dev
```

Abra `http://localhost:5173`. O frontend precisa da API rodando.

**3. Diagramas C4 (Structurizr).** Na raiz do projeto, crie o container uma vez. Ele fica rodando em segundo plano e volta sozinho quando o Docker reinicia:

```bash
docker run -d --name structurizr-locadora --restart unless-stopped -p 8081:8080 \
  -v "$PWD/docs/arquitetura":/usr/local/structurizr structurizr/structurizr local
```

Abra `http://localhost:8081/workspace/1/diagrams`. A porta é 8081 porque a 8080 é da API. Depois de editar o `workspace.dsl`, basta recarregar a página. Para parar e voltar a ligar: `docker stop structurizr-locadora` e `docker start structurizr-locadora`. As imagens já exportadas estão em `docs/arquitetura/imagens/`, então não é preciso rodar o Structurizr para vê-las.

## Testes

```bash
uv run pytest
```

O arquivo `requisicoes.http` tem um roteiro de chamadas à API para a demonstração (extensão REST Client do VS Code).
