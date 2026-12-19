import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const api = process.env.VITE_API_PROXY ?? "http://127.0.0.1:8710";
const host = process.env.VITE_HOST ?? "127.0.0.1";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { host, port: 5180, strictPort: true, proxy: { "/api": api } },
  preview: { host, port: 5180, strictPort: true, proxy: { "/api": api } },
  build: { chunkSizeWarningLimit: 900 },
});
