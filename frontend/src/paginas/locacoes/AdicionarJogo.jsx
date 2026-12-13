import { useEffect, useState } from "react";
import { api } from "../../api.js";
import { useAvisos } from "../../componentes/Avisos.jsx";
import Contador from "../../componentes/Contador.jsx";
import Icone from "../../componentes/Icone.jsx";
import { corDaPlataforma, dinheiro } from "../../formato.js";

// Escolha do jogo em um clique: cada linha mostra o jogo com as plataformas,
// o preço por dia e quantas unidades há. Depois é só ajustar dias e quantidade.
export default function AdicionarJogo({ locacaoId, aoAdicionar }) {
  const avisos = useAvisos();
  const [jogos, setJogos] = useState([]);
  const [busca, setBusca] = useState("");
  const [escolha, setEscolha] = useState(null); // { jogo, plataforma }
  const [dias, setDias] = useState(1);
  const [quantidade, setQuantidade] = useState(1);
  const [enviando, setEnviando] = useState(false);

  const carregarJogos = () => api.jogos().then(setJogos).catch((e) => avisos.erro(e.message));
  useEffect(() => { carregarJogos(); }, []);

  const filtrados = jogos.filter((j) => j.titulo.toLowerCase().includes(busca.trim().toLowerCase()));
  const estoque = escolha?.plataforma.quantidadeDisponivel ?? 1;

  const adicionar = async () => {
    setEnviando(true);
    try {
      const atualizada = await api.adicionarJogo(locacaoId, {
        jogoId: escolha.jogo.id,
        plataformaId: escolha.plataforma.plataformaId,
        dias,
        quantidade,
      });
      aoAdicionar(atualizada, escolha.jogo.titulo);
      setEscolha(null);
      setDias(1);
      setQuantidade(1);
      carregarJogos();
    } catch (erro) {
      avisos.erro(erro.message);
    } finally {
      setEnviando(false);
    }
  };

  return (
    <section className="adicionar" aria-labelledby="titulo-adicionar">
      <div className="adicionar-topo">
        <h3 id="titulo-adicionar">Adicionar jogo</h3>
        <label className="campo-busca campo-busca-pequeno">
          <Icone nome="busca" tamanho={16} />
          <input placeholder="Buscar jogo" value={busca} onChange={(e) => setBusca(e.target.value)} />
        </label>
      </div>

      <ul className="escolha-jogos">
        {filtrados.map((jogo) => (
          <li key={jogo.id}>
            <span className="escolha-titulo">{jogo.titulo}</span>
            <span className="escolha-plataformas">
              {jogo.plataformas.map((p) => {
                const marcada = escolha?.jogo.id === jogo.id && escolha?.plataforma.plataformaId === p.plataformaId;
                return (
                  <button key={p.plataformaId} type="button" className="ficha-plataforma"
                          style={{ "--cor": corDaPlataforma(p.plataforma) }}
                          aria-pressed={marcada} disabled={!p.disponivel}
                          onClick={() => { setEscolha({ jogo, plataforma: p }); setQuantidade(1); }}>
                    <span className="ficha-plataforma-nome">{p.plataforma}</span>
                    <span className="ficha-plataforma-preco">{dinheiro(p.precoDiario)}/dia</span>
                    <span className="ficha-plataforma-estoque">
                      {p.disponivel ? `${p.quantidadeDisponivel} em estoque` : "Esgotado"}
                    </span>
                  </button>
                );
              })}
            </span>
          </li>
        ))}
        {filtrados.length === 0 && <li className="ajuda">Nenhum jogo com esse nome.</li>}
      </ul>

      {escolha && (
        <div className="adicionar-ajuste">
          <p className="adicionar-escolhido">
            <strong>{escolha.jogo.titulo}</strong> no {escolha.plataforma.plataforma}
          </p>
          <Contador rotulo="Dias" valor={dias} aoMudar={setDias} maximo={60} />
          <Contador rotulo="Unidades" valor={quantidade} aoMudar={setQuantidade} maximo={estoque} />
          <button className="botao botao-principal" onClick={adicionar} disabled={enviando}>
            <Icone nome="mais" /> Adicionar à locação
          </button>
          <p className="adicionar-dica">Com 7 dias ou mais, o jogo sai com 10% de desconto.</p>
        </div>
      )}
    </section>
  );
}
