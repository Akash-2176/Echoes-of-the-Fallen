/* Saves (§10, §11): IndexedDB with a versioned schema and forward migrations.
   A save from a newer version is refused with a clear message, never silently broken.
   Photos are stored as separate records and referenced by id. "Erase all memory" wipes everything. */

import {
  BATTERY_MAX, RESOLVE_MAX, SAVE_SCHEMA_VERSION, TALLY_MAX, TALLY_MIN, WORLD_SEED,
} from '../core/tuning';

export const DB_NAME = 'echoes-of-the-fallen';
/** IndexedDB database version (object-store layout). Separate from the save-data schema version. */
const DB_VERSION = 1;
const STORE_SAVES = 'saves';
const STORE_PHOTOS = 'photos';
const STORE_META = 'meta';

export const LEVELS = ['gate', 'labs', 'wards', 'core', 'echo'] as const;
export type LevelId = (typeof LEVELS)[number];

/** Save file, schema version 1 (§11). */
export interface SaveV1 {
  version: 1;
  seed: number;
  level: LevelId;
  checkpoint: string;
  tally: number;
  flags: Record<string, boolean>;
  shards: string[];
  photos: string[];
  resolve: number;
  battery: number;
  endingsSeen: string[];
  meta: { lastVisit: string; pipRadio: boolean };
}

export type SaveData = SaveV1;

export class SaveVersionError extends Error {
  constructor(readonly found: number, readonly supported: number) {
    super(
      `This save was made by a newer version of Echoes of the Fallen (save schema ${found}). ` +
      `This version reads schema ${supported} and older. Update the game to load it.`,
    );
    this.name = 'SaveVersionError';
  }
}

export class SaveFormatError extends Error {
  constructor(detail: string) {
    super(`Save data is damaged or incomplete: ${detail}`);
    this.name = 'SaveFormatError';
  }
}

/** A migration upgrades a raw save object from schema n to n + 1. Keyed by n. */
export type Migration = (old: Record<string, unknown>) => Record<string, unknown>;

/** No earlier schemas exist yet. When schema 2 ships, add `1: (v1) => ({ ...v1, version: 2, ... })`. */
export const MIGRATIONS: Readonly<Record<number, Migration>> = {};

function isRecord(x: unknown): x is Record<string, unknown> {
  return typeof x === 'object' && x !== null && !Array.isArray(x);
}

function isStringArray(x: unknown): x is string[] {
  return Array.isArray(x) && x.every((s) => typeof s === 'string');
}

function inRange(x: unknown, min: number, max: number): x is number {
  return typeof x === 'number' && Number.isFinite(x) && x >= min && x <= max;
}

export function validateSaveV1(x: unknown): SaveV1 {
  if (!isRecord(x)) throw new SaveFormatError('not an object');
  const fail = (field: string): never => { throw new SaveFormatError(`bad field "${field}"`); };
  if (x.version !== 1) fail('version');
  if (typeof x.seed !== 'number' || !Number.isInteger(x.seed)) fail('seed');
  if (typeof x.level !== 'string' || !(LEVELS as readonly string[]).includes(x.level)) fail('level');
  if (typeof x.checkpoint !== 'string' || x.checkpoint.length === 0) fail('checkpoint');
  if (!inRange(x.tally, TALLY_MIN, TALLY_MAX) || !Number.isInteger(x.tally)) fail('tally');
  if (!isRecord(x.flags) || !Object.values(x.flags).every((v) => typeof v === 'boolean')) fail('flags');
  if (!isStringArray(x.shards)) fail('shards');
  if (!isStringArray(x.photos)) fail('photos');
  if (!inRange(x.resolve, 0, RESOLVE_MAX)) fail('resolve');
  if (!inRange(x.battery, 0, BATTERY_MAX)) fail('battery');
  if (!isStringArray(x.endingsSeen)) fail('endingsSeen');
  const meta = x.meta;
  if (!isRecord(meta)) return fail('meta');
  if (typeof meta.lastVisit !== 'string' || Number.isNaN(Date.parse(meta.lastVisit))) fail('meta.lastVisit');
  if (typeof meta.pipRadio !== 'boolean') fail('meta.pipRadio');
  return x as unknown as SaveV1;
}

/** Brings any supported raw save up to the current schema, or throws. */
export function migrateSave(
  raw: unknown,
  migrations: Readonly<Record<number, Migration>> = MIGRATIONS,
  target: number = SAVE_SCHEMA_VERSION,
  validate: (x: unknown) => SaveData = validateSaveV1,
): SaveData {
  if (!isRecord(raw)) throw new SaveFormatError('not an object');
  const v = raw.version;
  if (typeof v !== 'number' || !Number.isInteger(v) || v < 0) throw new SaveFormatError('missing version');
  if (v > target) throw new SaveVersionError(v, target);
  let data: Record<string, unknown> = raw;
  for (let n = v; n < target; n++) {
    const step = migrations[n];
    if (!step) throw new SaveFormatError(`no migration from schema ${n} to ${n + 1}`);
    data = step(data);
    if (data.version !== n + 1) throw new SaveFormatError(`migration ${n} did not produce schema ${n + 1}`);
  }
  return validate(data);
}

/** The save written when a new game starts (consent signed, opening drive begins). */
export function newGameSave(now: Date = new Date()): SaveV1 {
  return {
    version: 1,
    seed: WORLD_SEED,
    level: 'gate',
    checkpoint: 'opening_drive',
    tally: 0,
    flags: {},
    shards: [],
    photos: [],
    resolve: RESOLVE_MAX,
    battery: BATTERY_MAX,
    endingsSeen: [],
    meta: { lastVisit: now.toISOString(), pipRadio: false },
  };
}

function req<T>(r: IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error ?? new Error('IndexedDB request failed'));
  });
}

function done(tx: IDBTransaction): Promise<void> {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve();
    tx.onabort = () => reject(tx.error ?? new Error('IndexedDB transaction aborted'));
    tx.onerror = () => reject(tx.error ?? new Error('IndexedDB transaction failed'));
  });
}

export class SaveStore {
  private constructor(private readonly db: IDBDatabase) {}

  static open(factory: IDBFactory = indexedDB, name: string = DB_NAME): Promise<SaveStore> {
    return new Promise((resolve, reject) => {
      const r = factory.open(name, DB_VERSION);
      r.onupgradeneeded = () => {
        const db = r.result;
        if (!db.objectStoreNames.contains(STORE_SAVES)) db.createObjectStore(STORE_SAVES);
        if (!db.objectStoreNames.contains(STORE_PHOTOS)) db.createObjectStore(STORE_PHOTOS);
        if (!db.objectStoreNames.contains(STORE_META)) db.createObjectStore(STORE_META);
      };
      r.onsuccess = () => resolve(new SaveStore(r.result));
      r.onerror = () => reject(r.error ?? new Error('could not open save database'));
      r.onblocked = () => reject(new Error('save database is blocked by another open tab'));
    });
  }

  async writeSave(slot: string, save: SaveData): Promise<void> {
    const checked = validateSaveV1(save);
    const tx = this.db.transaction(STORE_SAVES, 'readwrite');
    tx.objectStore(STORE_SAVES).put(checked, slot);
    await done(tx);
  }

  /** Returns null when the slot is empty. Throws SaveVersionError or SaveFormatError otherwise. */
  async readSave(slot: string): Promise<SaveData | null> {
    const tx = this.db.transaction(STORE_SAVES, 'readonly');
    const raw = await req(tx.objectStore(STORE_SAVES).get(slot));
    if (raw === undefined) return null;
    return migrateSave(raw);
  }

  async putPhoto(id: string, image: Blob | ArrayBuffer): Promise<void> {
    const tx = this.db.transaction(STORE_PHOTOS, 'readwrite');
    tx.objectStore(STORE_PHOTOS).put(image, id);
    await done(tx);
  }

  async deletePhoto(id: string): Promise<void> {
    const tx = this.db.transaction(STORE_PHOTOS, 'readwrite');
    tx.objectStore(STORE_PHOTOS).delete(id);
    await done(tx);
  }

  async getPhoto(id: string): Promise<Blob | ArrayBuffer | null> {
    const tx = this.db.transaction(STORE_PHOTOS, 'readonly');
    const v = (await req(tx.objectStore(STORE_PHOTOS).get(id))) as Blob | ArrayBuffer | undefined;
    return v ?? null;
  }

  async writeMeta(key: string, value: unknown): Promise<void> {
    const tx = this.db.transaction(STORE_META, 'readwrite');
    tx.objectStore(STORE_META).put(value, key);
    await done(tx);
  }

  async readMeta<T>(key: string): Promise<T | null> {
    const tx = this.db.transaction(STORE_META, 'readonly');
    const v = (await req(tx.objectStore(STORE_META).get(key))) as T | undefined;
    return v ?? null;
  }

  /** "Erase all memory" (§9 feature 10): clears saves, photos and meta. */
  async eraseAll(): Promise<void> {
    const tx = this.db.transaction([STORE_SAVES, STORE_PHOTOS, STORE_META], 'readwrite');
    tx.objectStore(STORE_SAVES).clear();
    tx.objectStore(STORE_PHOTOS).clear();
    tx.objectStore(STORE_META).clear();
    await done(tx);
  }

  close(): void {
    this.db.close();
  }
}
