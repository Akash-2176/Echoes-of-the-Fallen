import { afterEach, beforeEach, expect, test, vi } from 'vitest';
const good = (): Response => new Response(new Uint8Array([1, 2, 3]));
let get: typeof import('../src/get').get;
beforeEach(async () => {
  await fresh();
  vi.useFakeTimers();
});
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});
const fresh = async (): Promise<void> => {
  vi.resetModules();
  ({ get } = await import('../src/get'));
};
const run = async (f: ReturnType<typeof vi.fn>): Promise<number | string> => {
  vi.stubGlobal('fetch', f);
  const p = get('a.glb').then(
    (b) => b.byteLength,
    (e: Error) => e.message,
  );
  await vi.runAllTimersAsync();
  return p;
};
test('a dropped connection and a busy server are tried again', async () => {
  const f = vi
    .fn()
    .mockRejectedValueOnce(new TypeError('Failed to fetch'))
    .mockResolvedValueOnce(new Response('', { status: 503 }))
    .mockResolvedValueOnce(good());
  expect(await run(f)).toBe(3);
  expect(f).toHaveBeenCalledTimes(3);
});
test('a missing file is asked for once', async () => {
  const f = vi.fn().mockResolvedValue(new Response('', { status: 404 }));
  expect(await run(f)).toBe('a.glb: 404');
  expect(f).toHaveBeenCalledTimes(1);
});
test('it gives up in the end with a clear message', async () => {
  const f = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'));
  expect(await run(f)).toContain('connection was lost');
  expect(f).toHaveBeenCalledTimes(7);
});
test('after one file is given up the others give up sooner, until one arrives', async () => {
  const f = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'));
  await run(f);
  f.mockClear();
  await run(f);
  expect(f).toHaveBeenCalledTimes(4);
  expect(await run(vi.fn().mockResolvedValue(good()))).toBe(3);
  f.mockClear();
  await run(f);
  expect(f).toHaveBeenCalledTimes(7);
});
