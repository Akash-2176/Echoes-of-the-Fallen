/* Renderer (§10): three.js WebGPURenderer only. If three falls back to its WebGL backend the
   game refuses to run, because there is no fallback renderer. */

import { Color, PerspectiveCamera, Scene, WebGPURenderer } from 'three/webgpu';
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
): Promise<RenderContext> {
  const renderer = new WebGPURenderer({
    canvas, antialias: false, alpha: false, ...(powerPreference ? { powerPreference } : {}),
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
