/* The camera (§4, §11): raise the viewfinder (0.4 s) to see what the eye cannot, press the
   shutter for a 0.15 s exposure, and the photo is kept as a real image in the journal (12 held,
   the oldest fades). A photo adds what it saw to the Archive: each photo subject in the frame
   (inside the cone, in range, in clear line of sight) is told it was photographed.

   The image is read from the game canvas straight after the frame is drawn (grab()), scaled to
   CAMERA_RIG.photoPx and stored as a JPEG record; nothing leaves the device. */

import { Vector3 } from 'three';
import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import { CAMERA_EXPOSURE_S, CAMERA_RAISE_S, CAMERA_RIG as C, JOURNAL_PHOTO_CAPACITY } from '../core/tuning';
import type { Viewfinder } from '../render/viewfinder';
import type { ControlSource } from './input';
import type { ViewSource } from './player';
import type { PhysicsWorld } from './physics';
import type { SaveStore } from './save';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    'camera:raised': { up: boolean };
    'camera:shutter': Record<string, never>;
    'camera:photo': { id: string; subjects: string[] };
  }
}

export interface PhotoSubject {
  id: string;
  position: () => Vector3;
  /** Extra reach for big subjects (a whole cell, a wraith), metres. */
  rangeM?: number;
  enabled?: boolean;
  onPhoto?: () => void;
}

export interface CameraOptions {
  input: ControlSource;
  view: ViewSource;
  viewfinder: Viewfinder;
  physics: PhysicsWorld;
  events: EventBus;
  store: SaveStore | null;
  /** Photo ids already held (from the save), oldest first. */
  photos: string[];
}

/** Which subjects a photo from `eye` looking along `dir` contains (pure, for tests). */
export function subjectsInFrame(eye: Vector3, dir: Vector3, subjects: readonly PhotoSubject[], clear: (a: Vector3, b: Vector3) => boolean): string[] {
  const cosCone = Math.cos((C.subjectConeDeg * Math.PI) / 180);
  const out: string[] = [];
  const to = new Vector3();
  for (const s of subjects) {
    if (s.enabled === false) continue;
    const p = s.position();
    to.subVectors(p, eye);
    const d = to.length();
    if (d > (s.rangeM ?? C.subjectRangeM) || d < 1e-3) continue;
    if (to.dot(dir) / d < cosCone) continue;
    if (!clear(eye, p)) continue;
    out.push(s.id);
  }
  return out;
}

export class CameraSystem implements System {
  readonly name = 'camera';
  readonly phase = 'capture' as const;
  enabled = true;
  /** Photo ids held, oldest first (the save's `photos`). */
  readonly photos: string[];
  /** Object URLs of the photos taken this session, for the journal. */
  readonly images = new Map<string, string>();
  private readonly subjects = new Map<string, PhotoSubject>();
  private exposing = 0;
  private wantGrab: string[] | null = null;
  private count: number;
  private raised = false;
  /** Seconds since the last flash (for the white flash in the frame). */
  flash = Infinity;

  constructor(private readonly o: CameraOptions) {
    this.photos = [...o.photos];
    this.count = o.photos.reduce((m, id) => Math.max(m, Number(id.split('-')[1]) || 0), 0);
  }

  addSubject(s: PhotoSubject): void { this.subjects.set(s.id, s); }
  removeSubject(id: string): void { this.subjects.delete(id); }
  setSubjectEnabled(id: string, on: boolean): void { const s = this.subjects.get(id); if (s) s.enabled = on; }

  /** True when the viewfinder is all the way up. */
  get up(): boolean { return this.o.viewfinder.amount.value >= 0.999; }

  update(_w: World, dt: number): void {
    const c = this.o.input.controls;
    const want = this.enabled && c.raise;
    if (want !== this.raised) { this.raised = want; this.o.events.emit('camera:raised', { up: want }); }
    this.o.viewfinder.setRaised(want);
    this.flash += dt;
    if (this.exposing > 0) {
      this.exposing -= dt;
      if (this.exposing <= 0) this.expose();
      return;
    }
    if (c.pressed.has('shutter') && this.up) {
      this.exposing = CAMERA_EXPOSURE_S;
      this.o.events.emit('camera:shutter', {});
    }
  }

  /** Takes the picture now (the evidence run and the end of an exposure). */
  expose(): string[] {
    const eye = this.o.view.eyePosition(new Vector3());
    const dir = this.o.view.viewDirection(new Vector3());
    const ids = subjectsInFrame(eye, dir, [...this.subjects.values()], (a, b) => this.o.physics.lineOfSight(a, b, 0.05));
    this.flash = 0;
    this.wantGrab = ids;
    for (const id of ids) this.subjects.get(id)?.onPhoto?.();
    return ids;
  }

  /** Called by the level right after the frame is drawn: reads the canvas into a photo. */
  grab(canvas: HTMLCanvasElement): void {
    const subjects = this.wantGrab;
    if (!subjects) return;
    this.wantGrab = null;
    const id = `photo-${String(++this.count).padStart(4, '0')}`;
    const small = document.createElement('canvas');
    [small.width, small.height] = C.photoPx;
    const ctx = small.getContext('2d');
    ctx?.drawImage(canvas, 0, 0, small.width, small.height);
    this.photos.push(id);
    while (this.photos.length > JOURNAL_PHOTO_CAPACITY) {
      const old = this.photos.shift()!;
      const url = this.images.get(old);
      if (url) URL.revokeObjectURL(url);
      this.images.delete(old);
      void this.o.store?.deletePhoto(old).catch(() => undefined);
    }
    small.toBlob((blob) => {
      if (!blob) return;
      this.images.set(id, URL.createObjectURL(blob));
      void this.o.store?.putPhoto(id, blob).catch(() => undefined);
    }, 'image/jpeg', C.jpegQuality);
    this.o.events.emit('camera:photo', { id, subjects });
  }
}

export { CAMERA_RAISE_S };
