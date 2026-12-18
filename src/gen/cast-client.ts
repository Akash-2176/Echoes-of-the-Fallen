/* Main-thread side of the cast worker: one worker, jobs queued in order. If the worker cannot
   start, jobs run in place on the GPU mesher instead (slower to the eye, same result). */
import type { WebGPURenderer } from 'three/webgpu';
import type { CastReply, CastRequest } from './cast.worker';
import { castJobData, type CastJob, type CastSource } from './cast';
import { gpuBodyMesher } from './characters';

export function castWorkerSource(renderer: WebGPURenderer): CastSource & { stats: { workerMs: number[]; fellBack: boolean } } {
  let worker: Worker | null = null;
  let next = 1;
  const pending = new Map<number, { resolve: (b: ArrayBuffer) => void; reject: (e: Error) => void }>();
  const state = { workerMs: [] as number[], fellBack: false };
  const inPlace = (job: CastJob): Promise<ArrayBuffer> => castJobData(job, gpuBodyMesher(renderer));
  const fail = (why: string): void => {
    state.fellBack = true;
    worker?.terminate();
    worker = null;
    for (const p of pending.values()) p.reject(new Error(why));
    pending.clear();
  };
  try {
    worker = new Worker(new URL('./cast.worker.ts', import.meta.url), { type: 'module' });
    worker.onmessage = (e: MessageEvent<CastReply>) => {
      const p = pending.get(e.data.id);
      if (!p) return;
      pending.delete(e.data.id);
      if ('error' in e.data) p.reject(new Error(e.data.error));
      else { state.workerMs.push(e.data.ms); p.resolve(e.data.buf); }
    };
    worker.onerror = (e) => fail(e.message || 'cast worker failed');
  } catch (err) {
    fail(String(err));
  }
  const source = (job: CastJob): Promise<ArrayBuffer> => {
    if (!worker) return inPlace(job);
    const id = next++;
    return new Promise<ArrayBuffer>((resolve, reject) => {
      pending.set(id, { resolve, reject });
      worker!.postMessage({ id, job } satisfies CastRequest);
    }).catch(() => inPlace(job));
  };
  return Object.assign(source, { stats: state });
}
