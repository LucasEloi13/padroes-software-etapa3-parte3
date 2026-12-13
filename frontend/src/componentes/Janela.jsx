import { useEffect, useRef } from "react";
import Icone from "./Icone.jsx";

// Janela modal acessível: usa o <dialog> nativo (Esc fecha, foco fica preso dentro).
export default function Janela({ titulo, aberta, aoFechar, children, largura = 460 }) {
  const ref = useRef(null);

  useEffect(() => {
    const dialogo = ref.current;
    if (aberta && !dialogo.open) dialogo.showModal();
    if (!aberta && dialogo.open) dialogo.close();
  }, [aberta]);

  return (
    <dialog ref={ref} className="janela" style={{ maxWidth: largura }} onClose={aoFechar}
            onClick={(e) => e.target === ref.current && aoFechar()}>
      {aberta && (
        <div className="janela-conteudo">
          <header className="janela-topo">
            <h2>{titulo}</h2>
            <button type="button" className="botao-icone" onClick={aoFechar} aria-label="Fechar">
              <Icone nome="fechar" />
            </button>
          </header>
          {children}
        </div>
      )}
    </dialog>
  );
}
