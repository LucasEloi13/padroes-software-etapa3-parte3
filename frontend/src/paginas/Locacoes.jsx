import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { useAvisos } from "../componentes/Avisos.jsx";
import Icone from "../componentes/Icone.jsx";
import Janela from "../componentes/Janela.jsx";
import Status from "../componentes/Status.jsx";
import Ficha from "./locacoes/Ficha.jsx";
import { dinheiro, plural } from "../formato.js";

const FILTROS = [
  { id: "todas", nome: "Todas", aceita: () => true },
  { id: "abertas", nome: "Abertas", aceita: (l) => l.status === "ABERTA" },
  { id: "pagas", nome: "Pagas", aceita: (l) => l.status === "PAGA" },
  { id: "encerradas", nome: "Encerradas", aceita: (l) => l.status === "DEVOLVIDA" || l.status === "CANCELADA" },
];

export default function Locacoes() {
  const avisos = useAvisos();
  const [locacoes, setLocacoes] = useState(null);
  const [filtro, setFiltro] = useState("todas");
  const [selecionada, setSelecionada] = useState(null);
  const [criando, setCriando] = useState(false);
  const [erroDeConexao, setErroDeConexao] = useState(null);

  const carregar = useCallback(async () => {
    try {
      const lista = await api.locacoes();
      setLocacoes(lista);
      setErroDeConexao(null);
      setSelecionada((atual) => atual ?? lista[0]?.id ?? null);
    } catch (erro) {
      setErroDeConexao(erro.message);
    }
  }, []);

  useEffect(() => { carregar(); }, [carregar]);

  const aoCriar = (nova) => {
    setCriando(false);
    setSelecionada(nova.id);
    setFiltro("todas");
    carregar();
    avisos.ok(`Locação #${nova.id} criada para ${nova.nomeCliente}.`);
  };

  if (erroDeConexao) return <SemConexao mensagem={erroDeConexao} aoTentar={carregar} />;

  const visiveis = (locacoes ?? []).filter(FILTROS.find((f) => f.id === filtro).aceita);

  return (
    <div className="locacoes">
      <section className="lista-locacoes" aria-label="Lista de locações">
        <header className="cabecalho">
          <h1>Locações</h1>
          <button className="botao botao-principal" onClick={() => setCriando(true)}>
            <Icone nome="mais" /> Nova locação
          </button>
        </header>

        <div className="segmentos" role="tablist" aria-label="Filtrar locações">
          {FILTROS.map((f) => (
            <button key={f.id} role="tab" aria-selected={filtro === f.id} onClick={() => setFiltro(f.id)}>
              {f.nome}
            </button>
          ))}
        </div>

        {locacoes === null ? (
          <p className="carregando">Carregando…</p>
        ) : visiveis.length === 0 ? (
          <div className="vazio">
            <p>{locacoes.length === 0 ? "Nenhuma locação ainda." : "Nenhuma locação neste filtro."}</p>
            {locacoes.length === 0 && (
              <button className="botao" onClick={() => setCriando(true)}>Criar a primeira locação</button>
            )}
          </div>
        ) : (
          <ul className="linhas">
            {visiveis.map((l) => (
              <li key={l.id}>
                <button className="linha-locacao" aria-pressed={l.id === selecionada} onClick={() => setSelecionada(l.id)}>
                  <span className="linha-numero">#{l.id}</span>
                  <span className="linha-nome">
                    <strong>{l.nomeCliente}</strong>
                    <small>{l.itens.length ? plural(l.itens.length, "jogo", "jogos") : "Sem jogos"}</small>
                  </span>
                  <span className="linha-fim">
                    <span className="valor">{dinheiro(l.total)}</span>
                    <Status status={l.status} />
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="area-ficha" aria-label="Locação selecionada">
        {selecionada ? (
          <Ficha key={selecionada} id={selecionada} aoMudar={carregar} />
        ) : (
          <div className="vazio vazio-grande">
            <Icone nome="locacoes" tamanho={32} />
            <p>Selecione uma locação na lista ou crie uma nova para começar.</p>
          </div>
        )}
      </section>

      <NovaLocacao aberta={criando} aoFechar={() => setCriando(false)} aoCriar={aoCriar} />
    </div>
  );
}

function NovaLocacao({ aberta, aoFechar, aoCriar }) {
  const avisos = useAvisos();
  const [clientes, setClientes] = useState([]);
  const [clienteId, setClienteId] = useState(null);
  const [busca, setBusca] = useState("");
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    if (!aberta) return;
    setBusca("");
    setClienteId(null);
    api.clientes().then(setClientes).catch((e) => avisos.erro(e.message));
  }, [aberta]);

  const filtrados = clientes.filter((c) =>
    `${c.nome} ${c.email}`.toLowerCase().includes(busca.trim().toLowerCase()));

  const criar = async (evento) => {
    evento.preventDefault();
    setEnviando(true);
    try {
      aoCriar(await api.criarLocacao(clienteId));
    } catch (erro) {
      avisos.erro(erro.message);
    } finally {
      setEnviando(false);
    }
  };

  return (
    <Janela titulo="Nova locação" aberta={aberta} aoFechar={aoFechar}>
      <form onSubmit={criar} className="formulario">
        <p className="ajuda">Escolha o cliente. A data de hoje é registrada automaticamente.</p>
        <label className="campo-busca">
          <Icone nome="busca" />
          <input autoFocus placeholder="Buscar por nome ou e-mail" value={busca} onChange={(e) => setBusca(e.target.value)} />
        </label>
        <ul className="opcoes" role="radiogroup" aria-label="Cliente">
          {filtrados.map((c) => (
            <li key={c.id}>
              <label className={`opcao ${clienteId === c.id ? "marcada" : ""}`}>
                <input type="radio" name="cliente" checked={clienteId === c.id} onChange={() => setClienteId(c.id)} />
                <strong>{c.nome}</strong>
                <small>{c.email}</small>
              </label>
            </li>
          ))}
          {filtrados.length === 0 && <li className="ajuda">Nenhum cliente encontrado. Cadastre em Clientes.</li>}
        </ul>
        <footer className="janela-acoes">
          <button type="button" className="botao" onClick={aoFechar}>Voltar</button>
          <button className="botao botao-principal" disabled={!clienteId || enviando}>Criar locação</button>
        </footer>
      </form>
    </Janela>
  );
}

export function SemConexao({ mensagem, aoTentar }) {
  return (
    <div className="sem-conexao">
      <Icone nome="alerta" tamanho={32} />
      <h1>Sem conexão com a API</h1>
      <p>{mensagem}</p>
      <button className="botao botao-principal" onClick={aoTentar}>Tentar de novo</button>
    </div>
  );
}
