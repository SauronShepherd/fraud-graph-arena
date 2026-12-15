import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import { cpSync, mkdirSync } from "node:fs";

function copyRuntimeAssets() {
  return {
    name: "copy-fga-runtime-assets",
    closeBundle() {
      const publicRoot = new URL("./public/assets/", import.meta.url);
      const distRoot = new URL("./dist/assets/", import.meta.url);
      for (const directory of ["audio", "board"]) {
        const source = new URL(`${directory}/`, publicRoot);
        const destination = new URL(`${directory}/`, distRoot);
        mkdirSync(destination, { recursive: true });
        cpSync(source, destination, { recursive: true, force: true });
      }
    },
  };
}

export default defineConfig({
  plugins: [react(), copyRuntimeAssets()],
  server: {
    port: 5173,
    strictPort: true,
    fs: { allow: ["../..", "."] },
    proxy: {
      "/api": "http://127.0.0.1:8000"
    }
  },
  test: {
    environment: "jsdom",
    setupFiles: "./src/test/setup.ts",
    css: true,
    clearMocks: true,
    exclude: ["e2e/**", "node_modules/**"]
  }
});
