/* The §5 ink pipeline, composed in render order:
     1 G-buffer  2 light bands + rim + fog  3 contour hulls  4 Sobel edges  5 wobble  6 boil
     7 hatching  8 paper + vignette  9 Echo bleed
   then low-Resolve ghosting and the viewfinder negative. `stage` cuts the chain after any pass
   (1..9), which the P1 evidence uses to show each pass on its own; the game always runs at 9.

   Everything is linear until three's output transform converts to sRGB. Post-processing nodes
   read camera values from uniforms set here each frame, never from TSL's camera nodes, which
   would name the full-screen quad's camera. */

import { CanvasTexture, Color, LinearFilter, Matrix4, RepeatWrapping, SRGBColorSpace, Vector2, type PerspectiveCamera, type Scene } from 'three';
import { RenderPipeline, type Node, type PassNode, type WebGPURenderer } from 'three/webgpu';
import {
  unpackRGBToNormal, convertToTexture, float, length, luminance, max, mix, normalize, perspectiveDepthToViewZ, pow,
  screenCoordinate, screenSize, screenUV, select, smoothstep, step, texture, uniform, vec2, vec3, vec4,
} from 'three/tsl';
import { INK, PAPER_BONE, ZONE_COLOURS, ZONE_FOG } from '../../core/tuning';
import { paperTile } from './paper';
import { colourUniform, setColour } from '../renderer';
import { createGBuffer, hullInk, hullProjYY } from './gbuffer';
import { lightBands, lightTint } from './light-bands';
import { edgeFadeFar, sobelEdges } from './sobel';
import { WobbleBoil } from './wobble-boil';
import { Hatching } from './hatching';
import { EchoBleed } from './echo-bleed';
import { Viewfinder } from '../viewfinder';

export const INK_PIPELINE_VERSION = 1;

export type ZoneName = keyof typeof ZONE_COLOURS;

export interface InkFrameInput {
  timeS: number;
  dt: number;
  /** 0..1, 1 is full Resolve. */
  resolve: number;
}

export class InkPipeline {
  readonly gbuffer: PassNode;
  readonly wobble = new WobbleBoil();
  readonly hatching = new Hatching();
  readonly bleed = new EchoBleed();
  readonly viewfinder: Viewfinder;
  /** Cut the chain after this pass (1..9). */
  readonly stage = uniform(9);
  /** 1 full Resolve, 0 none. */
  readonly resolve = uniform(1);
  /** Debug output: 0 final, 1 hatch coverage only (hatching rotation proof), 2 line mask only. */
  readonly debugView = uniform(0);
  readonly inkColour = colourUniform('#000000');
  readonly fogColour = colourUniform('#ffffff');
  /** The practical light's colour, which tints the lit band. */
  readonly lightColour = colourUniform('#ffffff');
  /** Fog distances (§5 "the one gradient"): per zone, and moved by the Ridge's dusk. */
  readonly fogNear = uniform(INK.fogNearM);
  readonly fogFar = uniform(INK.fogFarM);
  readonly fogMax = uniform(INK.fogMax);
  /** Paper value multiplier (1 by day; the Ridge's night lowers it so night reads as night). */
  readonly exposure = uniform(1);
  private readonly near = uniform(0.05);
  private readonly far = uniform(2000);
  private readonly projInverse = uniform(new Matrix4());
  private readonly camWorld = uniform(new Matrix4());
  private readonly pipeline: RenderPipeline;
  private readonly paper: CanvasTexture;

  constructor(private readonly renderer: WebGPURenderer, scene: Scene, private readonly camera: PerspectiveCamera) {
    this.gbuffer = createGBuffer(scene, camera);
    this.viewfinder = new Viewfinder(scene, camera);
    this.paper = new CanvasTexture(paperTile());
    this.paper.wrapS = this.paper.wrapT = RepeatWrapping;
    this.paper.colorSpace = SRGBColorSpace;
    this.paper.generateMipmaps = false;
    this.paper.minFilter = this.paper.magFilter = LinearFilter;
    this.pipeline = new RenderPipeline(renderer, this.compose());
    this.setZone('wards');
  }

  setZone(zone: ZoneName): void {
    const z = ZONE_COLOURS[zone];
    setColour(this.inkColour, z.ink);
    setColour(hullInk, z.ink);
    setColour(this.fogColour, z.base);
    const light: string | undefined = z.light[0];
    setColour(this.lightColour, light ?? PAPER_BONE);
    const f = ZONE_FOG[zone];
    this.setFog(f.nearM, f.farM, f.max);
    edgeFadeFar.value = f.edgeFadeFarM;
  }

  setFog(nearM: number, farM: number, maxAmount: number): void {
    this.fogNear.value = nearM;
    this.fogFar.value = farM;
    this.fogMax.value = maxAmount;
  }

  /** Call after the renderer or camera changes size or field of view. */
  resize(): void {
    const size = this.renderer.getDrawingBufferSize(new Vector2());
    this.hatching.resize(this.camera.fov, size.y);
  }

  setReducedMotion(on: boolean): void { this.wobble.setReducedMotion(on); }

  render(f: InkFrameInput): void {
    const cam = this.camera;
    this.near.value = cam.near;
    this.far.value = cam.far;
    this.projInverse.value.copy(cam.projectionMatrixInverse);
    this.camWorld.value.copy(cam.matrixWorld);
    hullProjYY.value = cam.projectionMatrix.elements[5] ?? 1;
    this.resolve.value = f.resolve;
    const echoDist = cam.position.distanceTo(this.bleed.position.value);
    const echoProx = this.bleed.strength.value * Math.max(0, 1 - echoDist / 15);
    this.wobble.update(f.timeS, echoProx, f.resolve);
    this.viewfinder.update(f.dt);
    this.pipeline.render();
  }

  private compose(): Node<'vec4'> {
    const g = this.gbuffer;
    const tOut = g.getTextureNode('output');
    const tAlbedo = g.getTextureNode('albedo');
    const tNormal = g.getTextureNode('normal');
    const tId = g.getTextureNode('id');
    const tDepth = g.getTextureNode('depth');
    const on = (k: number): Node<'float'> => step(k - 0.5, this.stage);

    const outputScale = screenSize.y.div(1080);
    const pxToUv = vec2(1).div(screenSize);
    const depthToDist = (d: Node<'float'>): Node<'float'> => perspectiveDepthToViewZ(d, this.near, this.far).negate();
    const viewPosAt = (uv: Node<'vec2'>, d: Node<'float'>): Node<'vec3'> => {
      const ndc = vec4(uv.x.mul(2).sub(1), float(1).sub(uv.y.mul(2)), d, 1);
      const v = this.projInverse.mul(ndc);
      return v.xyz.div(v.w);
    };

    const uv = screenUV;
    const depth = tDepth.sample(uv).r;
    const sky = step(0.99999, depth);
    const viewPos = viewPosAt(uv, depth);
    const dist = length(viewPos);
    const worldPos = this.camWorld.mul(vec4(viewPos, 1)).xyz;
    const camPos = this.camWorld.mul(vec4(0, 0, 0, 1)).xyz;
    const dirWorld = normalize(worldPos.sub(camPos));

    /* 1. G-buffer only. */
    const raw = tOut.sample(uv).rgb;

    /* 2. Bands, rim and fog. */
    const normal = unpackRGBToNormal(tNormal.sample(uv).rgb);
    const shadowBias = float(INK.lowResolveShadowBias).mul(float(1).sub(this.resolve));
    const bands = lightBands(raw, tAlbedo.sample(uv).rgb, normal, normalize(viewPos.negate()), shadowBias);
    const paperBone = vec3(new Color(PAPER_BONE).r, new Color(PAPER_BONE).g, new Color(PAPER_BONE).b);
    /* 8. Paper: the tile in screen space, or flat bone before pass 8. */
    const paperSample = texture(this.paper, screenCoordinate.div(outputScale.mul(INK.paperTilePx))).rgb;
    const paper = mix(paperBone, paperSample, on(8));
    /* Live documents keep their own texture (handwriting on paper), shaded by the bands. */
    const doc = float(1).sub(step(0.2, tId.sample(uv).a.sub(0.5).abs())).mul(on(2));
    const docColour = tAlbedo.sample(uv).rgb.mul(pow(bands.tone, float(INK.documentToneGamma)));
    const tinted = mix(paper.mul(bands.tone).mul(lightTint(this.lightColour, bands.litAmount)).mul(this.exposure), docColour, doc);
    const fog = max(smoothstep(this.fogNear, this.fogFar, dist).mul(this.fogMax), sky);
    const fogged = mix(tinted, this.fogColour.mul(paper.div(paperBone)), fog);

    /* 5, 6. Wobble (boil is the seed stepping inside it). */
    const wob = this.wobble.offset(screenCoordinate, pxToUv, outputScale).mul(on(5));
    const uvW = uv.add(wob);

    /* 3. Contour hulls, and 4. Sobel edges, both read at the wobbled position. */
    const hull = tId.sample(uvW).g.mul(on(3));
    const edges = sobelEdges({
      depth: (p) => depthToDist(tDepth.sample(p).r),
      normal: (p) => unpackRGBToNormal(tNormal.sample(p).rgb),
      id: (p) => tId.sample(p).r,
    }, uvW, pxToUv.mul(outputScale).mul(INK.sobelStepPx)).mul(on(4));
    const lineMaskRaw = max(hull, edges).mul(float(1).sub(fog.mul(INK.fogInkFade)));
    const lineTex = convertToTexture(vec4(lineMaskRaw, lineMaskRaw, lineMaskRaw, 1));
    const lineMask = lineTex.sample(uv).r;

    /* 7. Hatching, pinned to the view sphere, fading into fog. */
    const hatch = this.hatching.coverage(dirWorld, normalize(viewPos), bands.band).mul(float(1).sub(fog)).mul(on(7))
      .mul(float(1).sub(doc.mul(INK.documentHatchCut)));
    const hatchedPaper = mix(fogged, this.inkColour, hatch);
    /* Creatures (id.a = 0.75): shadow and mid bands in solid ink, fading with fog like lines. */
    const creature = float(1).sub(step(0.1, tId.sample(uv).a.sub(0.75).abs())).mul(on(2));
    const solid = creature.mul(float(1).sub(step(1.5, bands.band))).mul(float(1).sub(fog.mul(INK.fogInkFade)));
    const hatched = mix(hatchedPaper, this.inkColour, solid);

    /* 9. Echo bleed: lines tint to the accent inside the radius and spread by blur-then-threshold. */
    const w = this.bleed.weight(worldPos).mul(on(9)).mul(float(1).sub(sky));
    const grain = luminance(paperSample).div(luminance(paperBone)).sub(1).mul(INK.bleedGrainContrast).add(0.5).clamp(0, 1);
    const bleedMask = this.bleed.mask(lineMask, w, grain).mul(on(9));
    const lineColour = mix(this.inkColour, this.bleed.accent, w.mul(INK.bleedLineTint).min(1));
    const bled = mix(hatched, this.bleed.accent.mul(paper), bleedMask.mul(0.85));
    const lined = mix(bled, lineColour, lineMask);

    /* Low Resolve: a second, offset set of lines and a closing vignette. */
    const lowR = float(1).sub(this.resolve);
    const ghostUv = uv.add(vec2(INK.lowResolveGhostPx, INK.lowResolveGhostPx * -0.6).mul(outputScale).mul(pxToUv));
    const ghost = lineTex.sample(ghostUv).r.mul(lowR).mul(INK.lowResolveGhostAlpha);
    const ghosted = mix(lined, this.inkColour, ghost);
    const vigAmount = mix(float(INK.vignette), float(INK.lowResolveVignette), lowR).mul(on(8));
    const centred = uv.sub(0.5).mul(vec2(screenSize.x.div(screenSize.y), 1));
    const vig = float(1).sub(vigAmount.mul(pow(length(centred).mul(1.1), float(2.2)))).max(0);
    const finalEye = ghosted.mul(vig);

    /* Before pass 2 the frame is the raw G-buffer colour. */
    const staged = select(this.stage.lessThan(1.5), raw, finalEye);

    /* Viewfinder negative with Echo traces. */
    const glow = this.viewfinder.traceGlow(dist, depthToDist);
    const shown = this.viewfinder.apply(staged, glow);

    const debug = select(this.debugView.equal(1), vec3(float(1).sub(hatch)),
      select(this.debugView.equal(2), vec3(float(1).sub(lineMask)), shown));
    return vec4(debug, 1);
  }
}
