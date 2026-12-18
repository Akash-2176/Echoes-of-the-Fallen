/* Development helper: a Vite dev server with file watching and HMR off, so pages under test are
   never reloaded mid-run while other files change. Restart it to pick up edits.
   usage: node tools/dev-server-frozen.mjs <port> */
import { createServer } from 'vite';

const port = Number(process.argv[2] ?? 5180);
const server = await createServer({ server: { port, strictPort: true, hmr: false, watch: null }, logLevel: 'error' });
await server.listen();
console.log(`frozen dev server on http://localhost:${port}`);
