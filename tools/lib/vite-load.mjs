/* Loads the game's TypeScript modules in Node through Vite's SSR loader, so tools run the
   exact source the game ships (no separate build of the voice engine for tools). */
import { createServer } from 'vite';

export async function viteLoader() {
  const server = await createServer({
    configFile: false,
    root: new URL('../..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'),
    logLevel: 'error',
    server: { middlewareMode: true, hmr: false },
    appType: 'custom',
    optimizeDeps: { noDiscovery: true, include: [] },
  });
  return {
    load: (path) => server.ssrLoadModule(path),
    close: () => server.close(),
  };
}
