import { useEffect, useState } from "react";
import { ProvedorDeAvisos } from "./componentes/Avisos.jsx";
import Icone from "./componentes/Icone.jsx";
import Locacoes from "./paginas/Locacoes.jsx";
import Catalogo from "./paginas/Catalogo.jsx";
import Clientes from "./paginas/Clientes.jsx";
import Consoles from "./paginas/Consoles.jsx";

const AREAS = [
  { id: "locacoes", nome: "Locações", icone: "locacoes", Pagina: Locacoes },
  { id: "catalogo", nome: "Catálogo", icone: "catalogo", Pagina: Catalogo },
  { id: "clientes", nome: "Clientes", icone: "clientes", Pagina: Clientes },
  { id: "consoles", nome: "Consoles", icone: "consoles", Pagina: Consoles },
];

// A área aberta fica no endereço (#catalogo, #clientes...), assim o F5 não perde o lugar.
function useAreaAtual() {
  const ler = () => AREAS.find((a) => `#${a.id}` === window.location.hash)?.id ?? "locacoes";
  const [area, setArea] = useState(ler);
  useEffect(() => {
    const aoMudar = () => setArea(ler());
    window.addEventListener("hashchange", aoMudar);
    return () => window.removeEventListener("hashchange", aoMudar);
  }, []);
  return area;
}

export default function App() {
  const areaAtual = useAreaAtual();
  const { Pagina } = AREAS.find((a) => a.id === areaAtual);

  return (
    <ProvedorDeAvisos>
      <div className="app">
        <nav className="lateral" aria-label="Áreas">
          <a className="marca" href="#locacoes">
            <span className="marca-simbolo" aria-hidden="true" />
            <span className="marca-nome">Locadora</span>
          </a>
          <ul>
            {AREAS.map((a) => (
              <li key={a.id}>
                <a href={`#${a.id}`} aria-current={a.id === areaAtual ? "page" : undefined}>
                  <Icone nome={a.icone} />
                  {a.nome}
                </a>
              </li>
            ))}
          </ul>
        </nav>
        <main className="principal">
          <Pagina key={areaAtual} />
        </main>
      </div>
    </ProvedorDeAvisos>
  );
}
