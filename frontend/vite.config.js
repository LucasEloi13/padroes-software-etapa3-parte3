import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// O frontend chama /api/... e o Vite repassa para a API Python na porta 8080.
// Assim o navegador fala com um endereço só e a API não precisa de CORS.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:8080",
        rewrite: (caminho) => caminho.replace(/^\/api/, ""),
      },
    },
  },
});
