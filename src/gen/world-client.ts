/* Main-thread side of the generation worker. */
import type { WorldReply, WorldRequest } from './world.worker';
import { unpackTerrain, type RidgeTerrain } from './terrain';
import { WORLD_SEED } from '../core/tuning';

export interface TerrainResult { terrain: RidgeTerrain; cached: boolean; workerMs: number }

export function generateRidgeInWorker(seed = WORLD_SEED): Promise<TerrainResult> {
  const worker = new Worker(new URL('./world.worker.ts', import.meta.url), { type: 'module' });
  return new Promise<TerrainResult>((resolve, reject) => {
    worker.onmessage = (e: MessageEvent<WorldReply>) => {
      worker.terminate();
      resolve({ terrain: unpackTerrain(e.data.data), cached: e.data.cached, workerMs: e.data.ms });
    };
    worker.onerror = (e) => { worker.terminate(); reject(new Error(e.message)); };
    worker.postMessage({ type: 'terrain', seed } satisfies WorldRequest);
  });
}
