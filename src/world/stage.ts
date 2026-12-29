import type * as THREE from 'three';
import type { Effects } from './effects';
import type { Models } from './models';
import type { Solids } from './solids';
/** Something that gives light. The nearest few get a real light; the number of real lights never changes. */
export interface Emitter {
  pos: THREE.Vector3;
  color: THREE.Color;
  power: number;
  range: number;
  level: number;
  target: number;
  flicker: number;
}
/** A warm place no monster can enter. */
export interface Haven {
  name: string;
  x: number;
  z: number;
  r: number;
  on: boolean;
}
export type Surface = 'snow' | 'wood' | 'concrete' | 'tile';
/** What a place must offer so that Maren can walk in it. Every area has one. */
export interface Stage {
  readonly scene: THREE.Scene;
  readonly models: Models;
  readonly solids: Solids;
  readonly effects: Effects;
  readonly havens: Haven[];
  readonly land: { height(x: number, z: number): number; slope(x: number, z: number, e?: number): readonly [number, number] };
  readonly prints: { add(x: number, z: number, yaw: number, kind: 0 | 1 | 2, w: number, l: number): void };
  readonly drifts: { loose(x: number, z: number): number; tread(x: number, z: number, r: number, amount: number): void };
  readonly weather: { readonly storm: number; readonly gust: number; readonly dir: { x: number; y: number } };
  roofed(x: number, z: number): boolean;
  floor(x: number, z: number, from?: number): number;
  havenAt(x: number, z: number, margin?: number): Haven | null;
  /** 0 free, 1 stuck in powder */ wade(x: number, z: number): number;
  /** what a foot meets here */ surface(x: number, y: number, z: number): Surface;
  /** a pit with no way out */ pit(x: number, y: number, z: number): boolean;
}
