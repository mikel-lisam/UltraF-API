import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  base: process.env.ULTRAF_STUDIO_BASE || '/',
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    // Allow the Arena preview host (and the local dev hosts) so the dev
    // server does not reject requests proxied through the preview environment.
    allowedHosts: [
      'localhost',
      '127.0.0.1',
      '.e2b.app',
    ],
    proxy: {
      '/studio': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true },
    },
  },
  build: { outDir: 'dist', sourcemap: process.env.ULTRAF_STUDIO_SOURCEMAP === '1' },
});
