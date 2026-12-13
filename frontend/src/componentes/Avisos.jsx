import { createContext, useCallback, useContext, useState } from "react";
import Icone from "./Icone.jsx";

const Contexto = createContext(null);

export function ProvedorDeAvisos({ children }) {
  const [avisos, setAvisos] = useState([]);

  const mostrar = useCallback((tipo, texto) => {
    const id = Math.random();
    setAvisos((atuais) => [...atuais, { id, tipo, texto }]);
    setTimeout(() => setAvisos((atuais) => atuais.filter((a) => a.id !== id)), tipo === "erro" ? 6000 : 3500);
  }, []);

  const valor = {
    ok: (texto) => mostrar("ok", texto),
    erro: (texto) => mostrar("erro", texto),
  };

  return (
    <Contexto.Provider value={valor}>
      {children}
      <div className="avisos" role="status" aria-live="polite">
        {avisos.map((a) => (
          <div key={a.id} className={`aviso aviso-${a.tipo}`}>
            <Icone nome={a.tipo === "ok" ? "ok" : "alerta"} />
            <span>{a.texto}</span>
          </div>
        ))}
      </div>
    </Contexto.Provider>
  );
}

export const useAvisos = () => useContext(Contexto);
