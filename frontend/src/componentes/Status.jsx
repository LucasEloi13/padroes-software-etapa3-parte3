const NOMES = { ABERTA: "Aberta", PAGA: "Paga", DEVOLVIDA: "Devolvida", CANCELADA: "Cancelada" };

export default function Status({ status }) {
  return <span className={`status status-${status.toLowerCase()}`}>{NOMES[status]}</span>;
}
