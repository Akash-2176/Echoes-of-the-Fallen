/* Batteries (§4, §11). Cells lie where the level places them, BATTERIES_PER_ZONE_MIN to _MAX
   per zone, each +BATTERY_PICKUP_AMOUNT, clamped to BATTERY_MAX; Maren picks one up by hand
   (interaction verb "take"). Powered lit rooms slowly recharge the flashlight to
   ROOM_RECHARGE_CAP at ROOM_RECHARGE_PER_S, never higher (and never lower a fuller battery).
   placeBatteries() is the deterministic placement helper: the level hands it candidate anchor
   points per zone and it picks the cells from the seeded stream. */

import { CylinderGeometry, Group, Mesh, Vector3, type Object3D } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import { stream } from '../core/rng';
import {
  BATTERIES_PER_ZONE_MAX, BATTERIES_PER_ZONE_MIN, BATTERY_PICKUP_AMOUNT, BATTERY_RIG as B, ROOM_RECHARGE_CAP,
  ROOM_RECHARGE_PER_S, WORLD_SEED,
} from '../core/tuning';
import { addContourHull } from '../render/ink/gbuffer';
import type { FlashlightSystem } from './flashlight';
import type { InteractSystem } from './interact';
import type { Triple } from './physics';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    'battery:pickup': { id: string; level: number };
    /** She entered or left a room volume; `powered` rooms are lit and recharge the light. */
    'room:enter': { id: string; powered: boolean };
    'room:leave': { id: string };
  }
}

/** Picks the zone's cells from candidate anchors: BATTERIES_PER_ZONE_MIN..MAX of them (fewer
    if there are fewer anchors), spread at least BATTERY_RIG.anchorMinSpacingM apart where the
    anchors allow. Same zone name, anchors and seed: same cells. */
export function placeBatteries(zone: string, anchors: ReadonlyArray<Triple>, seed: number = WORLD_SEED): Triple[] {
  const rng = stream(`batteries:${zone}`, seed);
  const count = Math.min(anchors.length, rng.int(BATTERIES_PER_ZONE_MIN, BATTERIES_PER_ZONE_MAX));
  const order = anchors.map((_, i) => i);
  for (let i = order.length - 1; i > 0; i--) {
    const j = rng.int(0, i);
    [order[i], order[j]] = [order[j]!, order[i]!];
  }
  const picked: number[] = [];
  const far = (i: number): boolean => picked.every((k) => {
    const a = anchors[i]!, b = anchors[k]!;
    return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) >= B.anchorMinSpacingM;
  });
  for (const i of order) if (picked.length < count && far(i)) picked.push(i);
  for (const i of order) if (picked.length < count && !picked.includes(i)) picked.push(i);
  return picked.map((i) => anchors[i]!);
}

/** A D cell lying on its side, with the ink contour hull props get (§5 pass 3). */
export function buildBatteryMesh(): Group {
  const g = new Group();
  const body = new Mesh(
    new CylinderGeometry(B.cellRadiusM, B.cellRadiusM, B.cellLengthM, 16, 1),
    new MeshStandardNodeMaterial({ color: B.cellColour, roughness: 0.6, metalness: 0.2 }),
  );
  const nub = new Mesh(
    new CylinderGeometry(B.cellRadiusM * 0.35, B.cellRadiusM * 0.35, B.cellRadiusM * 0.3, 10, 1),
    new MeshStandardNodeMaterial({ color: '#9A9A94', roughness: 0.4, metalness: 0.8 }),
  );
  nub.position.y = B.cellLengthM / 2 + B.cellRadiusM * 0.15;
  body.add(nub);
  body.rotation.z = Math.PI / 2;
  body.position.y = B.cellRadiusM;
  g.add(body);
  addContourHull(g);
  return g;
}

/** A room volume: a box with a yaw, `powered` when its lights work. */
export interface RoomVolume { id: string; center: Triple; halfExtents: Triple; rotY?: number; powered: boolean }

export interface BatteryOptions {
  flashlight: FlashlightSystem;
  events: EventBus;
  /** Her feet (PlayerSystem.feet). */
  feet: () => Vector3;
  /** Pickups register here as "take" objects; without it, call take() directly. */
  interact?: InteractSystem;
  /** Where cell meshes are added (the scene); without it, pickups have no mesh. */
  parent?: Object3D;
}

interface Pickup { id: string; at: Vector3; mesh: Group | null; unregister: (() => void) | null }

export class BatterySystem implements System {
  readonly name = 'batteries';
  readonly phase = 'light' as const;
  private readonly pickups = new Map<string, Pickup>();
  private readonly rooms = new Map<string, RoomVolume>();
  private room: string | null = null;

  constructor(private readonly opts: BatteryOptions) {}

  addPickup(id: string, at: Triple): void {
    const pos = new Vector3(at[0], at[1], at[2]);
    let mesh: Group | null = null;
    if (this.opts.parent) {
      mesh = buildBatteryMesh();
      mesh.position.copy(pos);
      mesh.rotation.y = stream(`battery-yaw:${id}`).range(0, Math.PI * 2);
      this.opts.parent.add(mesh);
    }
    const unregister = this.opts.interact?.register({
      id, position: pos.clone().setY(pos.y + B.cellRadiusM), radius: B.pickupRadiusM, verb: B.verb, onUse: () => { this.take(id); },
    }) ?? null;
    this.pickups.set(id, { id, at: pos, mesh, unregister });
  }

  /** Picks up a cell: +BATTERY_PICKUP_AMOUNT, clamped. False if it is already gone. */
  take(id: string): boolean {
    const p = this.pickups.get(id);
    if (!p) return false;
    this.pickups.delete(id);
    if (p.mesh) p.mesh.removeFromParent();
    p.unregister?.();
    const level = this.opts.flashlight.addCharge(BATTERY_PICKUP_AMOUNT);
    this.opts.events.emit('battery:pickup', { id, level });
    return true;
  }

  /** Cells still lying in the world. */
  remaining(): Array<{ id: string; at: Vector3 }> {
    return [...this.pickups.values()].map((p) => ({ id: p.id, at: p.at.clone() }));
  }

  addRoom(room: RoomVolume): void {
    this.rooms.set(room.id, { ...room });
  }

  setRoomPowered(id: string, powered: boolean): void {
    const r = this.rooms.get(id);
    if (r) r.powered = powered;
  }

  /** The room she is in, or null. */
  currentRoom(): string | null {
    return this.room;
  }

  private contains(r: RoomVolume, p: Vector3): boolean {
    const dx = p.x - r.center[0], dy = p.y - r.center[1], dz = p.z - r.center[2];
    const a = -(r.rotY ?? 0);
    const lx = dx * Math.cos(a) + dz * Math.sin(a);
    const lz = -dx * Math.sin(a) + dz * Math.cos(a);
    return Math.abs(lx) <= r.halfExtents[0] && Math.abs(dy) <= r.halfExtents[1] && Math.abs(lz) <= r.halfExtents[2];
  }

  update(_world: World, dt: number): void {
    const feet = this.opts.feet();
    let inside: RoomVolume | null = null;
    for (const r of this.rooms.values()) if (this.contains(r, feet)) { inside = r; break; }
    const id = inside?.id ?? null;
    if (id !== this.room) {
      if (this.room) this.opts.events.emit('room:leave', { id: this.room });
      if (inside) this.opts.events.emit('room:enter', { id: inside.id, powered: inside.powered });
      this.room = id;
    }
    if (inside?.powered) this.opts.flashlight.rechargeToward(ROOM_RECHARGE_CAP, ROOM_RECHARGE_PER_S * dt);
  }
}
