import { defineConfig } from 'vitest/config';

/* Cross-origin isolation (COOP + COEP) is required by section 10 so workers can share
   memory through SharedArrayBuffer. The same headers are sent by dev and preview. */
const isolationHeaders = {
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Embedder-Policy': 'require-corp',
};

export default defineConfig({
  server: { headers: isolationHeaders },
  preview: { headers: isolationHeaders },
  /* Worklets and workers are ES modules: in dev they import the game's modules directly, and
     the build bundles each into one file. */
  worker: { format: 'es' },
  build: {
    target: 'esnext',
    assetsInlineLimit: 0,
    reportCompressedSize: false,
  },
  test: {
    environment: 'node',
    include: ['tests/**/*.test.ts'],
  },
});
