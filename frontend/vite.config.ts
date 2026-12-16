import { defineConfig } from "vite";

export default defineConfig({
  // pywebview の内蔵サーバーから配信するため、アセットは相対パスで参照する
  base: "./",
  server: {
    port: 5173,
    strictPort: true, // backend/main.py の DEV_SERVER_URL と合わせる
  },
  build: {
    outDir: "dist",
    emptyOutDir: true,
  },
});
