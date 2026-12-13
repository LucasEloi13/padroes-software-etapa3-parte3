import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { useAvisos } from "../componentes/Avisos.jsx";
import Icone from "../componentes/Icone.jsx";
import Janela from "../componentes/Janela.jsx";
import { SemConexao } from "./Locacoes.jsx";
import { dinheiro } from "../formato.js";

export default function Clientes() {
  const avisos = useAvisos();
  const [clientes, setClientes] = useState(null);
  const [selecionado, setSelecionado] = useState(null);
  const [conta, setConta] = useState(null);
  const [cadastrando, setCadastrando] = useState(false);
  const [erroDeConexao, setErroDeConexao] = useState(null);

  const carregar = useCallback(async () => {
    try {
      const lista = await api.clientes();
      setClientes(lista);
      setErroDeConexao(null);
      setSelecionado((atual) => atual ?? lista[0]?.id ?? null);
    } catch (erro) {
      setErroDeConexao(erro.message);
    }
  }, []);

  useEffect(() => { carregar(); }, [carregar]);

  useEffect(() => {
    if (!selecionado) return;
    setConta(null);
    api.conta(selecionado).then(setConta).catch((e) => avisos.erro(e.message));
  }, [selecionado]);

  if (erroDeConexao) return <SemConexao mensagem={erroDeConexao} aoTentar={carregar} />;

  const cliente = clientes?.find((c) => c.id === selecionado);

  return (
    <div className="pagina">
      <header className="cabecalho">
        <h1>Clientes</h1>
        <button className="botao botao-principal" onClick={() => setCadastrando(true)}>
          <Icone nome="mais" /> Novo cliente
        </button>
      </header>

      <div className="mestre-detalhe">
        <ul className="linhas lista-simples" aria-label="Clientes">
          {(clientes ?? []).map((c) => (
            <li key={c.id}>
              <button className="linha-cliente" aria-pressed={c.id === selecionado} onClick={() => setSelecionado(c.id)}>
                <strong>{c.nome}</strong>
                <small>{c.email}</small>
              </button>
            </li>
          ))}
        </ul>

        <section className="painel" aria-label="Conta do cliente">
          {cliente ? (
            <>
              <h2 className="painel-titulo">{cliente.nome}</h2>
              <p className="ficha-sub">{cliente.email}{cliente.telefone ? `, ${cliente.telefone}` : ""}</p>
              <h3 className="subtitulo">Conta</h3>
              {!conta ? <p className="carregando">Carregando…</p> : conta.itens.length === 0 ? (
                <p className="vazio-linha">Ainda não alugou jogos nem usou consoles.</p>
              ) : (
                <ul className="conta">
                  {conta.itens.map((item, i) => (
                    <li key={i}>
                      <span>{item.descricao}</span>
                      <span className="valor">{dinheiro(item.valor)}</span>
                    </li>
                  ))}
                  <li className="conta-total">
                    <span>Total</span>
                    <span className="valor">{dinheiro(conta.total)}</span>
                  </li>
                </ul>
              )}
              <p className="ajuda">Soma as locações e o uso de consoles na loja. Locações canceladas ficam de fora.</p>
            </>
          ) : (
            <p className="vazio-linha">Cadastre um cliente para ver a conta.</p>
          )}
        </section>
      </div>

      <NovoCliente aberta={cadastrando} aoFechar={(novo) => {
        setCadastrando(false);
        if (novo?.id) {
          avisos.ok(`${novo.nome} cadastrado.`);
          setSelecionado(novo.id);
          carregar();
        }
      }} />
    </div>
  );
}

function NovoCliente({ aberta, aoFechar }) {
  const avisos = useAvisos();
  const vazio = { nome: "", email: "", telefone: "", senha: "" };
  const [dados, setDados] = useState(vazio);

  useEffect(() => { if (aberta) setDados(vazio); }, [aberta]);

  const mudar = (campo) => (e) => setDados((atuais) => ({ ...atuais, [campo]: e.target.value }));

  const salvar = async (evento) => {
    evento.preventDefault();
    try {
      aoFechar(await api.criarCliente({ ...dados, telefone: dados.telefone || null }));
    } catch (erro) {
      avisos.erro(erro.message);
    }
  };

  return (
    <Janela titulo="Novo cliente" aberta={aberta} aoFechar={() => aoFechar(null)}>
      <form className="formulario" onSubmit={salvar}>
        <label className="campo"><span className="rotulo">Nome</span>
          <input required autoFocus value={dados.nome} onChange={mudar("nome")} /></label>
        <label className="campo"><span className="rotulo">E-mail</span>
          <input required type="email" value={dados.email} onChange={mudar("email")} /></label>
        <label className="campo"><span className="rotulo">Telefone (opcional)</span>
          <input value={dados.telefone} onChange={mudar("telefone")} /></label>
        <label className="campo"><span className="rotulo">Senha</span>
          <input required type="password" minLength={6} value={dados.senha} onChange={mudar("senha")} />
          <small className="ajuda">Pelo menos 6 caracteres. É guardada criptografada.</small></label>
        <footer className="janela-acoes">
          <button type="button" className="botao" onClick={() => aoFechar(null)}>Voltar</button>
          <button className="botao botao-principal">Cadastrar cliente</button>
        </footer>
      </form>
    </Janela>
  );
}
