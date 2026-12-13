const reais = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

export const dinheiro = (valor) => reais.format(valor ?? 0);

export const data = (iso) => {
  const [ano, mes, dia] = iso.split("-");
  return `${dia}/${mes}/${ano}`;
};

export const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;

// Cada plataforma ganha sempre a mesma cor, calculada pelo nome.
const CORES = ["#1F8A5B", "#2B3FD6", "#8A3FD1", "#C2410C", "#0E7490", "#B4236B", "#4D7C0F", "#9A6A00"];
const CONHECIDAS = { xbox: 0, ps3: 1, ps4: 1, ps5: 1, pc: 5, switch: 3 };

export function corDaPlataforma(nome) {
  const chave = nome.toLowerCase();
  if (chave in CONHECIDAS) return CORES[CONHECIDAS[chave]];
  let soma = 0;
  for (const letra of chave) soma = (soma * 31 + letra.charCodeAt(0)) >>> 0;
  return CORES[soma % CORES.length];
}
