import * as THREE from 'three';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
/** The parts of the bloom step that three.js keeps to itself. */
interface Inside {
  _fsQuad: { material: THREE.Material; render(r: THREE.WebGLRenderer): void };
  highPassUniforms: Record<string, THREE.IUniform>;
  materialHighPassFilter: THREE.Material;
  renderTargetBright: THREE.WebGLRenderTarget;
  renderTargetsHorizontal: THREE.WebGLRenderTarget[];
  renderTargetsVertical: THREE.WebGLRenderTarget[];
  separableBlurMaterials: THREE.ShaderMaterial[];
  compositeMaterial: THREE.ShaderMaterial;
  nMips: number;
}
const X = new THREE.Vector2(1, 0),
  Y = new THREE.Vector2(0, 1);
/** Light that spills over bright edges. The sums are those of three's bloom, but the result stays a small picture of its own, added in the last step.
 *  Bloom as it comes paints it back over the big picture, which costs a second set of soft edges for nothing. */
export class Glow {
  private readonly pass: UnrealBloomPass;
  private readonly in: Inside;
  constructor(strength: number, radius: number, threshold: number) {
    this.pass = new UnrealBloomPass(new THREE.Vector2(4, 4), strength, radius, threshold);
    this.in = this.pass as unknown as Inside;
    const u = this.in.compositeMaterial.uniforms;
    u['bloomStrength']!.value = strength;
    u['bloomRadius']!.value = radius;
    this.in.highPassUniforms['luminosityThreshold']!.value = threshold;
  }
  setSize(w: number, h: number): void {
    this.pass.setSize(w, h);
  }
  render(r: THREE.WebGLRenderer, from: THREE.Texture): THREE.Texture {
    const I = this.in,
      q = I._fsQuad,
      draw = (m: THREE.Material, to: THREE.WebGLRenderTarget): void => {
        q.material = m;
        r.setRenderTarget(to);
        q.render(r);
      };
    I.highPassUniforms['tDiffuse']!.value = from;
    draw(I.materialHighPassFilter, I.renderTargetBright);
    let source = I.renderTargetBright.texture;
    for (let i = 0; i < I.nMips; i++) {
      const m = I.separableBlurMaterials[i]!;
      m.uniforms['colorTexture']!.value = source;
      m.uniforms['direction']!.value = X;
      draw(m, I.renderTargetsHorizontal[i]!);
      m.uniforms['colorTexture']!.value = I.renderTargetsHorizontal[i]!.texture;
      m.uniforms['direction']!.value = Y;
      draw(m, I.renderTargetsVertical[i]!);
      source = I.renderTargetsVertical[i]!.texture;
    }
    draw(I.compositeMaterial, I.renderTargetsHorizontal[0]!);
    return I.renderTargetsHorizontal[0]!.texture;
  }
}
