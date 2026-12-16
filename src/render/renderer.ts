/* Renderer (§10): three.js WebGPURenderer only. If three falls back to its WebGL backend the
   game refuses to run, because there is no fallback renderer. */

import { Color, PerspectiveCamera, Scene, Vector3, WebGPURenderer } from 'three/webgpu';
import { uniform } from 'three/tsl';
import { FOV_DEFAULT_DEG, PAPER_BONE } from '../core/tuning';

export class RendererUnsupportedError extends Error {
  constructor(detail: string) {
    super(detail);
    this.name = 'RendererUnsupportedError';
  }
}

export interface RenderContext {
  renderer: WebGPURenderer;
  scene: Scene;
  camera: PerspectiveCamera;
  resize(): void;
}

export async function createRenderer(
  canvas: HTMLCanvasElement,
  powerPreference?: 'low-power' | 'high-performance',
  opts: { trackTimestamp?: boolean } = {},
): Promise<RenderContext> {
  const renderer = new WebGPURenderer({
    canvas, antialias: false, alpha: false, ...(powerPreference ? { powerPreference } : {}),
    ...(opts.trackTimestamp ? { trackTimestamp: true } : {}),
  });
  await renderer.init();
  const backend = renderer.backend as unknown as { isWebGPUBackend?: boolean };
  if (!backend.isWebGPUBackend) {
    renderer.dispose();
    throw new RendererUnsupportedError('three.js could not start its WebGPU backend.');
  }
  const scene = new Scene();
  scene.background = new Color(PAPER_BONE);
  const camera = new PerspectiveCamera(FOV_DEFAULT_DEG, 1, 0.05, 2000);

  const resize = (): void => {
    const w = canvas.clientWidth || window.innerWidth;
    const h = canvas.clientHeight || window.innerHeight;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    camera.updateProjectionMatrix();
  };
  resize();
  return { renderer, scene, camera, resize };
}

/** A colour uniform holding linear RGB in a vec3, set from an sRGB hex string. */
export function colourUniform(hex: string): ReturnType<typeof vec3Uniform> {
  const u = vec3Uniform();
  setColour(u, hex);
  return u;
}
const vec3Uniform = () => uniform(new Vector3());
export function setColour(u: ReturnType<typeof vec3Uniform>, hex: string): void {
  const c = new Color(hex);
  u.value.set(c.r, c.g, c.b);
}
