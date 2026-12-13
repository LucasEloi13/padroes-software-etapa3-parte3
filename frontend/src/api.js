// Cliente da API REST. Toda conversa com o backend passa por aqui.

export class ErroDaApi extends Error {}

async function requisitar(metodo, caminho, corpo) {
  let resposta;
  try {
    resposta = await fetch(`/api${caminho}`, {
      method: metodo,
      // pt-BR: a API devolve mensagens e valores formatados em português
      headers: { "Accept-Language": "pt-BR", ...(corpo ? { "Content-Type": "application/json" } : {}) },
      body: corpo ? JSON.stringify(corpo) : undefined,
    });
  } catch {
    throw new ErroDaApi("A API não respondeu. Confira se ela está rodando com: uv run python -m locadora");
  }
  const dados = await resposta.json().catch(() => null);
  if (!resposta.ok) {
    if (resposta.status >= 500 && !dados) {
      throw new ErroDaApi("A API não respondeu. Confira se ela está rodando com: uv run python -m locadora");
    }
    throw new ErroDaApi(dados?.mensagem ?? `Erro ${resposta.status}`);
  }
  return dados;
}

const get = (caminho) => requisitar("GET", caminho);
const post = (caminho, corpo) => requisitar("POST", caminho, corpo);
const remover = (caminho) => requisitar("DELETE", caminho);

export const api = {
  locacoes: () => get("/locacoes"),
  locacao: (id) => get(`/locacoes/${id}`),
  criarLocacao: (clienteId) => post("/locacoes", { clienteId }),
  adicionarJogo: (id, dados) => post(`/locacoes/${id}/jogos`, dados),
  custo: (id) => get(`/locacoes/${id}/custo`),
  removerJogo: (id, jogoId, plataformaId) => remover(`/locacoes/${id}/jogos/${jogoId}/plataformas/${plataformaId}`),
  pagar: (id) => post(`/locacoes/${id}/pagamento`),
  devolver: (id) => post(`/locacoes/${id}/devolucao`),
  cancelar: (id) => post(`/locacoes/${id}/cancelamento`),
  compartilhar: (id, rede) => post(`/locacoes/${id}/compartilhamentos`, { rede }),

  jogos: () => get("/jogos"),
  criarJogo: (dados) => post("/jogos", dados),
  reporEstoque: (jogoId, plataformaId, quantidade) => post(`/jogos/${jogoId}/estoque`, { plataformaId, quantidade }),
  plataformas: () => get("/plataformas"),
  criarPlataforma: (nome) => post("/plataformas", { nome }),
  reservar: (dados) => post("/reservas", dados),

  clientes: () => get("/clientes"),
  criarCliente: (dados) => post("/clientes", dados),
  conta: (id) => get(`/clientes/${id}/conta`),

  consoles: () => get("/consoles"),
  criarConsole: (dados) => post("/consoles", dados),
  registrarUso: (consoleId, dados) => post(`/consoles/${consoleId}/utilizacoes`, dados),
};
