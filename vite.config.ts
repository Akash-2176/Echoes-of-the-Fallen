import { defineConfig } from 'vite';
/* `build` and not `dist`: the archived version may still be served from dist. */
export default defineConfig({ base: './', build: { outDir: 'build', target: 'es2022', chunkSizeWarningLimit: 1200 } });
