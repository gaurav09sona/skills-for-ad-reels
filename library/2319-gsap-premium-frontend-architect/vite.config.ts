import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/api": "http://localhost:3001",
    },
    watch: {
      // Anexos enviados pela API não são código-fonte — sem isso, o Vite
      // trataria cada upload como mudança de arquivo do front-end e forçaria
      // um full reload da página.
      ignored: ["**/server/uploads/**"],
    },
  },
});
