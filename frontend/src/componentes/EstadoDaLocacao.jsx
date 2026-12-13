const ETAPAS = [
  { status: "ABERTA", nome: "Aberta" },
  { status: "PAGA", nome: "Paga" },
  { status: "DEVOLVIDA", nome: "Devolvida" },
];

// Régua com o caminho da locação. É uma sequência de verdade (padrão State no core).
export default function EstadoDaLocacao({ status }) {
  if (status === "CANCELADA") {
    return <p className="regua-cancelada">Locação cancelada. Os jogos voltaram ao estoque.</p>;
  }
  const atual = ETAPAS.findIndex((e) => e.status === status);
  return (
    <ol className="regua" aria-label="Andamento da locação">
      {ETAPAS.map((etapa, i) => (
        <li key={etapa.status} className={i < atual ? "feita" : i === atual ? "atual" : ""}
            aria-current={i === atual ? "step" : undefined}>
          <span className="regua-marca">{i + 1}</span>
          {etapa.nome}
        </li>
      ))}
    </ol>
  );
}
