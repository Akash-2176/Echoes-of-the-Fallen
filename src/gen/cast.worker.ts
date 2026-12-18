/* The cast worker (§12 "Generate in workers behind the consent form and drive"): meshes the
   facility's bodies on the CPU off the main thread, so building them never drops a frame. */
import { castJobData, type CastJob } from './cast';
import { cpuBodyMesher } from './characters';

export interface CastRequest { id: number; job: CastJob }
export type CastReply = { id: number; buf: ArrayBuffer; ms: number } | { id: number; error: string };

self.onmessage = async (e: MessageEvent<CastRequest>) => {
  const { id, job } = e.data;
  const t0 = performance.now();
  try {
    const buf = await castJobData(job, cpuBodyMesher);
    (self as unknown as Worker).postMessage({ id, buf, ms: performance.now() - t0 } satisfies CastReply, [buf]);
  } catch (err) {
    (self as unknown as Worker).postMessage({ id, error: err instanceof Error ? err.message : String(err) } satisfies CastReply);
  }
};
