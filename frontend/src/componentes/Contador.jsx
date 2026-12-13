import Icone from "./Icone.jsx";

// Campo numérico com botões de menos e mais, bom para dias e quantidade.
export default function Contador({ rotulo, valor, aoMudar, minimo = 1, maximo = 99 }) {
  const mudar = (novo) => aoMudar(Math.min(maximo, Math.max(minimo, novo)));
  return (
    <div className="contador">
      <span className="rotulo">{rotulo}</span>
      <div className="contador-controle">
        <button type="button" onClick={() => mudar(valor - 1)} disabled={valor <= minimo} aria-label={`Diminuir ${rotulo}`}>
          <Icone nome="menos" tamanho={16} />
        </button>
        <input type="number" value={valor} min={minimo} max={maximo} aria-label={rotulo}
               onChange={(e) => mudar(Number(e.target.value) || minimo)} />
        <button type="button" onClick={() => mudar(valor + 1)} disabled={valor >= maximo} aria-label={`Aumentar ${rotulo}`}>
          <Icone nome="mais" tamanho={16} />
        </button>
      </div>
    </div>
  );
}
