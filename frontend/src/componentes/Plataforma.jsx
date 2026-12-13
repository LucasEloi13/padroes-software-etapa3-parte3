import { corDaPlataforma } from "../formato.js";

export default function Plataforma({ nome }) {
  return (
    <span className="plataforma" style={{ "--cor": corDaPlataforma(nome) }}>
      {nome}
    </span>
  );
}
