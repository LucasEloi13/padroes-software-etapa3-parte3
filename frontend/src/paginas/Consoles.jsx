import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { useAvisos } from "../componentes/Avisos.jsx";
import Icone from "../componentes/Icone.jsx";
import Janela from "../componentes/Janela.jsx";
import { SemConexao } from "./Locacoes.jsx";
import { dinheiro } from "../formato.js";

const EXTRAS = [
  { id: "CONTROLE", nome: "Controle extra" },
  { id: "HEADPHONE", nome: "Headphone" },
  { id: "KINECT", nome: "Kinect" },
];

// "2026-12-15T14:00" no fuso local, no formato do <input type="datetime-local">.
const paraCampo = (d) => new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);

export default function Consoles() {
  const avisos = useAvisos();
  const [consoles, setConsoles] = useState(null);
  const [clientes, setClientes] = useState([]);
  const [erroDeConexao, setErroDeConexao] = useState(null);
  const [cadastrando, setCadastrando] = useState(false);

  const agora = new Date();
  agora.setMinutes(0, 0, 0);
  const [uso, setUso] = useState({
    consoleId: "", clienteId: "",
    inicio: paraCampo(agora), fim: paraCampo(new Date(agora.getTime() + 3600000)), extras: [],
  });
  const [resultado, setResultado] = useState(null);

  const carregar = useCallback(async () => {
    try {
      const [listaConsoles, listaClientes] = await Promise.all([api.consoles(), api.clientes()]);
      setConsoles(listaConsoles);
      setClientes(listaClientes);
      setUso((u) => ({
        ...u,
        consoleId: u.consoleId || listaConsoles[0]?.id || "",
        clienteId: u.clienteId || listaClientes[0]?.id || "",
      }));
      setErroDeConexao(null);
    } catch (erro) {
      setErroDeConexao(erro.message);
    }
  }, []);

  useEffect(() => { carregar(); }, [carregar]);

  const alternarExtra = (id) => setUso((u) => ({
    ...u, extras: u.extras.includes(id) ? u.extras.filter((e) => e !== id) : [...u.extras, id],
  }));

  const registrar = async (evento) => {
    evento.preventDefault();
    try {
      const registrado = await api.registrarUso(Number(uso.consoleId), {
        clienteId: Number(uso.clienteId), inicio: uso.inicio, fim: uso.fim, extras: uso.extras,
      });
      setResultado(registrado);
      avisos.ok("Uso registrado na conta do cliente.");
    } catch (erro) {
      avisos.erro(erro.message);
    }
  };

  if (erroDeConexao) return <SemConexao mensagem={erroDeConexao} aoTentar={carregar} />;

  return (
    <div className="pagina">
      <header className="cabecalho">
        <h1>Consoles</h1>
        <button className="botao botao-principal" onClick={() => setCadastrando(true)}>
          <Icone nome="mais" /> Novo console
        </button>
      </header>

      <div className="mestre-detalhe">
        <ul className="linhas lista-simples" aria-label="Consoles da loja">
          {(consoles ?? []).map((c) => (
            <li key={c.id} className="linha-console">
              <strong>{c.nome}</strong>
              <span className="valor">{dinheiro(c.precoPorHora)} por hora</span>
              <small>{c.acessorios.length ? `Acompanha ${c.acessorios.join(", ").toLowerCase()}` : "Sem acessórios"}</small>
            </li>
          ))}
        </ul>

        <section className="painel" aria-labelledby="titulo-uso">
          <h2 className="painel-titulo" id="titulo-uso">Registrar uso na loja</h2>
          <form className="formulario" onSubmit={registrar}>
            <div className="duas-colunas">
              <label className="campo"><span className="rotulo">Console</span>
                <select value={uso.consoleId} onChange={(e) => setUso({ ...uso, consoleId: e.target.value })}>
                  {(consoles ?? []).map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
                </select></label>
              <label className="campo"><span className="rotulo">Cliente</span>
                <select value={uso.clienteId} onChange={(e) => setUso({ ...uso, clienteId: e.target.value })}>
                  {clientes.map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
                </select></label>
              <label className="campo"><span className="rotulo">Começou</span>
                <input type="datetime-local" required value={uso.inicio} onChange={(e) => setUso({ ...uso, inicio: e.target.value })} /></label>
              <label className="campo"><span className="rotulo">Terminou</span>
                <input type="datetime-local" required value={uso.fim} onChange={(e) => setUso({ ...uso, fim: e.target.value })} /></label>
            </div>
            <fieldset className="grupo-campos">
              <legend className="rotulo">Acessórios extras alugados junto</legend>
              <div className="marcadores">
                {EXTRAS.map((x) => (
                  <label key={x.id} className={`marcador ${uso.extras.includes(x.id) ? "marcado" : ""}`}>
                    <input type="checkbox" checked={uso.extras.includes(x.id)} onChange={() => alternarExtra(x.id)} />
                    {x.nome}
                  </label>
                ))}
              </div>
            </fieldset>
            <p className="ajuda"><Icone nome="relogio" tamanho={14} /> Fração de hora é cobrada como hora cheia.</p>
            <div className="janela-acoes">
              <button className="botao botao-principal">Registrar uso</button>
            </div>
          </form>

          {resultado && (
            <div className="recibo" aria-live="polite">
              <span>{resultado.descricao}</span>
              <span>{resultado.horasCobradas} h x {dinheiro(resultado.precoPorHora)}</span>
              <strong className="valor">{dinheiro(resultado.total)}</strong>
            </div>
          )}
        </section>
      </div>

      <NovoConsole aberta={cadastrando} aoFechar={(novo) => {
        setCadastrando(false);
        if (novo?.id) { avisos.ok(`${novo.nome} cadastrado.`); carregar(); }
      }} />
    </div>
  );
}

function NovoConsole({ aberta, aoFechar }) {
  const avisos = useAvisos();
  const [nome, setNome] = useState("");
  const [preco, setPreco] = useState("");
  const [acessorios, setAcessorios] = useState("");

  useEffect(() => { if (aberta) { setNome(""); setPreco(""); setAcessorios(""); } }, [aberta]);

  const salvar = async (evento) => {
    evento.preventDefault();
    try {
      aoFechar(await api.criarConsole({
        nome,
        precoPorHora: Number(preco.replace(",", ".")),
        acessorios: acessorios.split(",").map((a) => a.trim()).filter(Boolean),
      }));
    } catch (erro) {
      avisos.erro(erro.message);
    }
  };

  return (
    <Janela titulo="Novo console" aberta={aberta} aoFechar={() => aoFechar(null)}>
      <form className="formulario" onSubmit={salvar}>
        <label className="campo"><span className="rotulo">Nome</span>
          <input required autoFocus value={nome} onChange={(e) => setNome(e.target.value)} placeholder="Nintendo Switch" /></label>
        <label className="campo"><span className="rotulo">Preço por hora</span>
          <input required inputMode="decimal" value={preco} onChange={(e) => setPreco(e.target.value)} placeholder="8,00" /></label>
        <label className="campo"><span className="rotulo">Acessórios inclusos</span>
          <input value={acessorios} onChange={(e) => setAcessorios(e.target.value)} placeholder="Joy-Con, Dock" />
          <small className="ajuda">Separe por vírgula.</small></label>
        <footer className="janela-acoes">
          <button type="button" className="botao" onClick={() => aoFechar(null)}>Voltar</button>
          <button className="botao botao-principal">Cadastrar console</button>
        </footer>
      </form>
    </Janela>
  );
}
