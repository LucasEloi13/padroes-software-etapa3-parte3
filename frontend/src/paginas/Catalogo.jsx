import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { useAvisos } from "../componentes/Avisos.jsx";
import Icone from "../componentes/Icone.jsx";
import Janela from "../componentes/Janela.jsx";
import Plataforma from "../componentes/Plataforma.jsx";
import { SemConexao } from "./Locacoes.jsx";
import { dinheiro } from "../formato.js";

export default function Catalogo() {
  const avisos = useAvisos();
  const [jogos, setJogos] = useState(null);
  const [busca, setBusca] = useState("");
  const [erroDeConexao, setErroDeConexao] = useState(null);
  const [janela, setJanela] = useState(null); // { tipo, jogo, plataforma }

  const carregar = useCallback(async () => {
    try {
      setJogos(await api.jogos());
      setErroDeConexao(null);
    } catch (erro) {
      setErroDeConexao(erro.message);
    }
  }, []);

  useEffect(() => { carregar(); }, [carregar]);

  const repor = async (jogo, p) => {
    try {
      await api.reporEstoque(jogo.id, p.plataformaId, 1);
      carregar();
      avisos.ok(p.disponivel
        ? `Mais uma unidade de ${jogo.titulo} (${p.plataforma}) no estoque.`
        : `${jogo.titulo} (${p.plataforma}) voltou ao estoque. Quem reservou foi avisado por e-mail.`);
    } catch (erro) {
      avisos.erro(erro.message);
    }
  };

  const fechar = (mensagem) => {
    setJanela(null);
    if (typeof mensagem === "string") {
      avisos.ok(mensagem);
      carregar();
    }
  };

  if (erroDeConexao) return <SemConexao mensagem={erroDeConexao} aoTentar={carregar} />;

  const filtrados = (jogos ?? []).filter((j) => j.titulo.toLowerCase().includes(busca.trim().toLowerCase()));

  return (
    <div className="pagina">
      <header className="cabecalho">
        <h1>Catálogo</h1>
        <div className="cabecalho-acoes">
          <label className="campo-busca">
            <Icone nome="busca" />
            <input placeholder="Buscar jogo" value={busca} onChange={(e) => setBusca(e.target.value)} />
          </label>
          <button className="botao botao-principal" onClick={() => setJanela({ tipo: "novo" })}>
            <Icone nome="mais" /> Novo jogo
          </button>
        </div>
      </header>

      {jogos === null ? <p className="carregando">Carregando…</p> : (
        <div className="tabela-rolagem">
          <table className="tabela">
            <thead>
              <tr>
                <th scope="col">Jogo</th>
                <th scope="col">Plataforma</th>
                <th scope="col" className="num">Preço por dia</th>
                <th scope="col" className="num">Estoque</th>
                <th scope="col"><span className="sr">Ações</span></th>
              </tr>
            </thead>
            {filtrados.map((jogo) => (
              <tbody key={jogo.id} className="grupo-jogo">
                {jogo.plataformas.map((p, i) => (
                  <tr key={p.plataformaId}>
                    {i === 0 && (
                      <th scope="rowgroup" rowSpan={jogo.plataformas.length} className="celula-jogo">
                        <span>{jogo.titulo}</span>
                      </th>
                    )}
                    <td><Plataforma nome={p.plataforma} /></td>
                    <td className="num">{dinheiro(p.precoDiario)}</td>
                    <td className="num">
                      {p.disponivel ? p.quantidadeDisponivel : <span className="esgotado">Esgotado</span>}
                    </td>
                    <td>
                      <div className="celula-acoes">
                      {!p.disponivel && (
                        <button className="botao botao-pequeno" onClick={() => setJanela({ tipo: "reservar", jogo, plataforma: p })}>
                          <Icone nome="sino" tamanho={16} /> Reservar
                        </button>
                      )}
                      <button className="botao botao-pequeno" onClick={() => repor(jogo, p)}>
                        <Icone nome="caixa" tamanho={16} /> Repor 1
                      </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            ))}
          </table>
          {filtrados.length === 0 && <p className="vazio-linha">Nenhum jogo com esse nome.</p>}
        </div>
      )}

      <NovoJogo aberta={janela?.tipo === "novo"} aoFechar={fechar} />
      <Reservar dados={janela?.tipo === "reservar" ? janela : null} aoFechar={fechar} />
    </div>
  );
}

function NovoJogo({ aberta, aoFechar }) {
  const avisos = useAvisos();
  const [plataformas, setPlataformas] = useState([]);
  const [titulo, setTitulo] = useState("");
  const [linhas, setLinhas] = useState([]);

  useEffect(() => {
    if (!aberta) return;
    setTitulo("");
    api.plataformas().then((lista) => {
      setPlataformas(lista);
      setLinhas([{ plataformaId: lista[0]?.id ?? "", precoDiario: "", quantidade: 1 }]);
    }).catch((e) => avisos.erro(e.message));
  }, [aberta]);

  const mudarLinha = (i, campo, valor) =>
    setLinhas((atuais) => atuais.map((l, j) => (j === i ? { ...l, [campo]: valor } : l)));

  const salvar = async (evento) => {
    evento.preventDefault();
    try {
      const jogo = await api.criarJogo({
        titulo,
        plataformas: linhas.map((l) => ({
          plataformaId: Number(l.plataformaId),
          precoDiario: Number(String(l.precoDiario).replace(",", ".")),
          quantidade: Number(l.quantidade),
        })),
      });
      aoFechar(`${jogo.titulo} entrou no catálogo.`);
    } catch (erro) {
      avisos.erro(erro.message);
    }
  };

  return (
    <Janela titulo="Novo jogo" aberta={aberta} aoFechar={aoFechar} largura={560}>
      <form className="formulario" onSubmit={salvar}>
        <label className="campo">
          <span className="rotulo">Título</span>
          <input required value={titulo} onChange={(e) => setTitulo(e.target.value)} autoFocus />
        </label>
        <fieldset className="grupo-campos">
          <legend className="rotulo">Plataformas, preço por dia e estoque</legend>
          {linhas.map((l, i) => (
            <div key={i} className="linha-plataforma">
              <select aria-label="Plataforma" value={l.plataformaId} onChange={(e) => mudarLinha(i, "plataformaId", e.target.value)}>
                {plataformas.map((p) => <option key={p.id} value={p.id}>{p.nome}</option>)}
              </select>
              <input aria-label="Preço por dia" placeholder="Preço, ex.: 7,50" required inputMode="decimal"
                     value={l.precoDiario} onChange={(e) => mudarLinha(i, "precoDiario", e.target.value)} />
              <input aria-label="Estoque" type="number" min="0" required value={l.quantidade}
                     onChange={(e) => mudarLinha(i, "quantidade", e.target.value)} />
              {linhas.length > 1 && (
                <button type="button" className="botao-icone" aria-label="Remover plataforma"
                        onClick={() => setLinhas((atuais) => atuais.filter((_, j) => j !== i))}>
                  <Icone nome="fechar" />
                </button>
              )}
            </div>
          ))}
          <button type="button" className="link-discreto"
                  onClick={() => setLinhas((atuais) => [...atuais, { plataformaId: plataformas[0]?.id ?? "", precoDiario: "", quantidade: 1 }])}>
            <Icone nome="mais" tamanho={14} /> Outra plataforma
          </button>
        </fieldset>
        <footer className="janela-acoes">
          <button type="button" className="botao" onClick={aoFechar}>Voltar</button>
          <button className="botao botao-principal">Cadastrar jogo</button>
        </footer>
      </form>
    </Janela>
  );
}

function Reservar({ dados, aoFechar }) {
  const avisos = useAvisos();
  const [clientes, setClientes] = useState([]);
  const [clienteId, setClienteId] = useState("");

  useEffect(() => {
    if (!dados) return;
    api.clientes().then((lista) => { setClientes(lista); setClienteId(lista[0]?.id ?? ""); })
      .catch((e) => avisos.erro(e.message));
  }, [dados]);

  const reservar = async (evento) => {
    evento.preventDefault();
    try {
      const reserva = await api.reservar({
        clienteId: Number(clienteId), jogoId: dados.jogo.id, plataformaId: dados.plataforma.plataformaId,
      });
      aoFechar(`Reserva feita. Quando ${reserva.jogo} voltar, o cliente recebe um e-mail.`);
    } catch (erro) {
      avisos.erro(erro.message);
    }
  };

  return (
    <Janela titulo="Reservar jogo esgotado" aberta={Boolean(dados)} aoFechar={aoFechar}>
      {dados && (
        <form className="formulario" onSubmit={reservar}>
          <p className="ajuda">
            {dados.jogo.titulo} no {dados.plataforma.plataforma} está sem estoque.
            O cliente é avisado por e-mail assim que uma unidade voltar.
          </p>
          <label className="campo">
            <span className="rotulo">Cliente</span>
            <select value={clienteId} onChange={(e) => setClienteId(e.target.value)}>
              {clientes.map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
            </select>
          </label>
          <footer className="janela-acoes">
            <button type="button" className="botao" onClick={aoFechar}>Voltar</button>
            <button className="botao botao-principal">Reservar</button>
          </footer>
        </form>
      )}
    </Janela>
  );
}
