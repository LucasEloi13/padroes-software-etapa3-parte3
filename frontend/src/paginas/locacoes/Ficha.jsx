import { useCallback, useEffect, useState } from "react";
import { api } from "../../api.js";
import { useAvisos } from "../../componentes/Avisos.jsx";
import EstadoDaLocacao from "../../componentes/EstadoDaLocacao.jsx";
import Icone from "../../componentes/Icone.jsx";
import Janela from "../../componentes/Janela.jsx";
import Plataforma from "../../componentes/Plataforma.jsx";
import AdicionarJogo from "./AdicionarJogo.jsx";
import { data, dinheiro, plural } from "../../formato.js";

export default function Ficha({ id, aoMudar }) {
  const avisos = useAvisos();
  const [locacao, setLocacao] = useState(null);
  const [custo, setCusto] = useState(null);
  const [ocupado, setOcupado] = useState(false);
  const [confirmarCancelamento, setConfirmarCancelamento] = useState(false);

  const carregar = useCallback(async () => {
    try {
      setLocacao(await api.locacao(id));
    } catch (erro) {
      avisos.erro(erro.message);
    }
  }, [id]);

  useEffect(() => { carregar(); }, [carregar]);

  useEffect(() => {
    if (!locacao) return;
    api.custo(id).then(setCusto).catch((e) => avisos.erro(e.message));
  }, [locacao]);

  // Executa uma ação da locação, mostra o resultado e atualiza a tela.
  const executar = async (acao, mensagem) => {
    setOcupado(true);
    try {
      const atualizada = await acao();
      setLocacao(atualizada);
      aoMudar();
      avisos.ok(mensagem);
    } catch (erro) {
      avisos.erro(erro.message);
    } finally {
      setOcupado(false);
    }
  };

  if (!locacao) return <p className="carregando">Carregando…</p>;

  const aberta = locacao.status === "ABERTA";
  const paga = locacao.status === "PAGA";
  const semJogos = locacao.itens.length === 0;

  return (
    <article className="ficha">
      <header className="ficha-topo">
        <div>
          <h2 className="ficha-titulo">Locação #{locacao.id}</h2>
          <p className="ficha-sub">{locacao.nomeCliente}, aberta em {data(locacao.data)}</p>
        </div>
        <EstadoDaLocacao status={locacao.status} />
      </header>

      <section className="ficha-itens" aria-label="Jogos da locação">
        {semJogos ? (
          <p className="vazio-linha">{aberta ? "Nenhum jogo ainda. Adicione o primeiro abaixo." : "Esta locação não tem jogos."}</p>
        ) : (
          <ul>
            {locacao.itens.map((item) => (
              <li key={`${item.jogoId}-${item.plataformaId}`} className="item">
                <div className="item-jogo">
                  <strong>{item.titulo}</strong>
                  <span className="item-detalhes">
                    <Plataforma nome={item.plataforma} />
                    {plural(item.dias, "dia", "dias")}, {plural(item.quantidade, "unidade", "unidades")}
                    {" "}a {dinheiro(item.precoDiario)} por dia
                  </span>
                </div>
                <div className="item-fim">
                  <span className="valor">{dinheiro(item.subtotal)}</span>
                  {item.estrategiaDePreco === "LONGO_PRAZO" && <span className="desconto">10% de desconto</span>}
                  <small>Devolver até {data(item.dataDevolucao)}</small>
                  {aberta && (
                    <button className="link-discreto" disabled={ocupado}
                            onClick={() => executar(() => api.removerJogo(id, item.jogoId, item.plataformaId),
                                                    `${item.titulo} retirado da locação.`)}>
                      Remover
                    </button>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>

      {aberta && (
        <AdicionarJogo locacaoId={id} aoAdicionar={(atualizada, titulo) => {
          setLocacao(atualizada);
          aoMudar();
          avisos.ok(`${titulo} adicionado à locação.`);
        }} />
      )}

      <footer className="ficha-rodape">
        <div className="total">
          <span className="total-rotulo">Total</span>
          <span className="total-valor">{custo ? custo.valorFormatado : "…"}</span>
        </div>

        <div className="acoes">
          {aberta && (
            <>
              <div className="acoes-secundarias">
                <button className="botao botao-perigo" disabled={ocupado} onClick={() => setConfirmarCancelamento(true)}>
                  Cancelar locação
                </button>
              </div>
              <button className="botao botao-principal botao-grande" disabled={ocupado || semJogos}
                      title={semJogos ? "Adicione pelo menos um jogo" : undefined}
                      onClick={() => executar(() => api.pagar(id), "Pagamento recebido. O cliente recebeu o e-mail de confirmação.")}>
                Receber pagamento
              </button>
            </>
          )}
          {paga && (
            <>
              <Compartilhar id={id} />
              <button className="botao botao-principal botao-grande" disabled={ocupado}
                      onClick={() => executar(() => api.devolver(id), "Devolução registrada. Os jogos voltaram ao estoque.")}>
                Registrar devolução
              </button>
            </>
          )}
          {locacao.status === "DEVOLVIDA" && <p className="ajuda">Locação encerrada. Todos os jogos foram devolvidos.</p>}
        </div>
      </footer>

      <Janela titulo="Cancelar esta locação?" aberta={confirmarCancelamento} aoFechar={() => setConfirmarCancelamento(false)}>
        <p className="ajuda">
          Os jogos voltam para o estoque e a locação não poderá mais ser alterada.
        </p>
        <footer className="janela-acoes">
          <button className="botao" onClick={() => setConfirmarCancelamento(false)}>Manter locação</button>
          <button className="botao botao-perigo-cheio" onClick={() => {
            setConfirmarCancelamento(false);
            executar(() => api.cancelar(id), "Locação cancelada.");
          }}>Cancelar locação</button>
        </footer>
      </Janela>
    </article>
  );
}

function Compartilhar({ id }) {
  const avisos = useAvisos();
  const [link, setLink] = useState(null);

  const gerar = async (rede) => {
    try {
      setLink((await api.compartilhar(id, rede)).link);
    } catch (erro) {
      avisos.erro(erro.message);
    }
  };

  const copiar = async () => {
    await navigator.clipboard.writeText(link);
    avisos.ok("Link copiado.");
  };

  return (
    <div className="compartilhar">
      <span className="rotulo"><Icone nome="compartilhar" tamanho={16} /> Compartilhar no</span>
      <div className="acoes-secundarias">
        <button className="botao" onClick={() => gerar("WHATSAPP")}>WhatsApp</button>
        <button className="botao" onClick={() => gerar("X")}>X</button>
        <button className="botao" onClick={() => gerar("FACEBOOK")}>Facebook</button>
      </div>
      {link && (
        <div className="link-gerado">
          <a href={link} target="_blank" rel="noreferrer">{link}</a>
          <button className="botao-icone" onClick={copiar} aria-label="Copiar link"><Icone nome="copiar" /></button>
        </div>
      )}
    </div>
  );
}
