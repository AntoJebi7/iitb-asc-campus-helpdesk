import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    // The browser only calls /api here. Vite passes it to the Python API.
    proxy: { "/api": "http://127.0.0.1:8001" },
  },
});
