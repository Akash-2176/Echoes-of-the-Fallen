/* Capability check (§10): desktop Google Chrome 157+ with a working WebGPU adapter.
   There is no fallback renderer; anything else gets the ink-drawn requirement page. */

import { MIN_CHROME_MAJOR } from '../core/tuning';

interface UaBrand { brand: string; version: string }
interface UaData { brands?: UaBrand[]; mobile?: boolean }
interface GpuAdapterLike { info?: { vendor?: string; architecture?: string; description?: string; device?: string } }

export type PowerPreference = 'low-power' | 'high-performance';

/** Test tooling may ask for a GPU with `?power=low-power` (the integrated GPU, where the OS allows
    the choice). Players never see this: without the parameter no preference is passed. */
export function requestedPowerPreference(search: string = location.search): PowerPreference | undefined {
  const v = new URLSearchParams(search).get('power');
  return v === 'low-power' || v === 'high-performance' ? v : undefined;
}
interface GpuLike { requestAdapter(opts?: { powerPreference?: string }): Promise<GpuAdapterLike | null> }

export interface QuickReport {
  chromeMajor: number | null;
  mobile: boolean;
  hasGpuApi: boolean;
  problems: string[];
}

export interface CapabilityReport extends QuickReport {
  adapter: { vendor: string; architecture: string; description: string; requested: PowerPreference | 'default' } | null;
  ok: boolean;
}

/** Chrome brands that count as Google Chrome. HeadlessChrome is the same browser under test. */
const CHROME_BRANDS = ['Google Chrome', 'HeadlessChrome'];

export function detectChromeMajor(nav: Navigator = navigator): number | null {
  const ua = (nav as unknown as { userAgentData?: UaData }).userAgentData;
  if (ua?.brands) {
    const b = ua.brands.find((x) => CHROME_BRANDS.includes(x.brand));
    return b ? parseInt(b.version, 10) : null;
  }
  /* No client hints means this is not a current Chromium build. */
  return null;
}

/** Synchronous checks that need no GPU work, run before the first frame. */
export function quickCheck(nav: Navigator = navigator): QuickReport {
  const problems: string[] = [];
  const chromeMajor = detectChromeMajor(nav);
  const mobile = Boolean((nav as unknown as { userAgentData?: UaData }).userAgentData?.mobile);
  const hasGpuApi = 'gpu' in nav && Boolean((nav as unknown as { gpu?: unknown }).gpu);
  if (chromeMajor === null) problems.push('This browser is not Google Chrome.');
  else if (chromeMajor < MIN_CHROME_MAJOR) problems.push(`Chrome ${chromeMajor} is too old.`);
  if (mobile) problems.push('Phones and tablets are not supported yet.');
  if (!hasGpuApi) problems.push('WebGPU is not available.');
  return { chromeMajor, mobile, hasGpuApi, problems };
}

/** Adds the adapter request. A null adapter means WebGPU is switched off or blocklisted. */
export async function fullCheck(nav: Navigator = navigator, power?: PowerPreference): Promise<CapabilityReport> {
  const quick = quickCheck(nav);
  let adapter: CapabilityReport['adapter'] = null;
  const problems = [...quick.problems];
  if (quick.hasGpuApi) {
    try {
      const gpu = (nav as unknown as { gpu: GpuLike }).gpu;
      /* No powerPreference by default: Chrome on Windows ignores it and logs a warning
         (crbug.com/369219127). It is passed only when test tooling asks for a specific GPU. */
      const a = await gpu.requestAdapter(power ? { powerPreference: power } : undefined);
      if (a) {
        adapter = {
          vendor: a.info?.vendor || 'unknown',
          architecture: a.info?.architecture || 'unknown',
          description: a.info?.description || a.info?.device || '',
          requested: power ?? 'default',
        };
      } else {
        problems.push('WebGPU found no usable graphics adapter.');
      }
    } catch (err) {
      problems.push(`WebGPU adapter request failed: ${String(err)}`);
    }
  }
  return { ...quick, adapter, problems, ok: problems.length === 0 };
}
