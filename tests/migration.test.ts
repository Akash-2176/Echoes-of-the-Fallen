import 'fake-indexeddb/auto';
import { IDBFactory } from 'fake-indexeddb';
import { describe, expect, it } from 'vitest';
import {
  SaveFormatError, SaveStore, SaveVersionError, migrateSave, newGameSave, validateSaveV1, type Migration,
} from '../src/systems/save';

/* The exact example from section 11. */
const DOC_EXAMPLE = {
  version: 1, seed: 1987, level: 'wards', checkpoint: 'vorne_office', tally: 3,
  flags: { tess_helped: true, cell_released: true, hum_found: true },
  shards: [], photos: ['photo-0007', 'photo-0012'], resolve: 72, battery: 41, endingsSeen: [],
  meta: { lastVisit: '2026-10-31T21:12:00Z', pipRadio: true },
};

describe('save schema v1', () => {
  it('accepts the section 11 example', () => {
    expect(validateSaveV1(structuredClone(DOC_EXAMPLE))).toEqual(DOC_EXAMPLE);
  });

  it('rejects out-of-range and malformed fields', () => {
    expect(() => validateSaveV1({ ...DOC_EXAMPLE, tally: 8 })).toThrow(SaveFormatError);
    expect(() => validateSaveV1({ ...DOC_EXAMPLE, level: 'basement' })).toThrow(SaveFormatError);
    expect(() => validateSaveV1({ ...DOC_EXAMPLE, flags: { x: 'yes' } })).toThrow(SaveFormatError);
    expect(() => validateSaveV1({ ...DOC_EXAMPLE, meta: { lastVisit: 'never', pipRadio: true } })).toThrow(SaveFormatError);
  });

  it('refuses a save from a newer version with a clear message', () => {
    const future = { ...DOC_EXAMPLE, version: 2 };
    expect(() => migrateSave(future)).toThrow(SaveVersionError);
    expect(() => migrateSave(future)).toThrow(/newer version/);
  });

  it('runs a migration chain step by step and validates the result', () => {
    /* A synthetic schema 0 (no checkpoint, "health" instead of resolve) proves the runner. */
    const migrations: Record<number, Migration> = {
      0: (old) => {
        const { health, ...rest } = old as Record<string, unknown> & { health: number };
        return { ...rest, version: 1, checkpoint: 'level_start', resolve: health };
      },
    };
    const v0 = { ...DOC_EXAMPLE, version: 0, health: 55 } as Record<string, unknown>;
    delete v0.checkpoint;
    delete v0.resolve;
    const migrated = migrateSave(v0, migrations, 1);
    expect(migrated.version).toBe(1);
    expect(migrated.resolve).toBe(55);
    expect(migrated.checkpoint).toBe('level_start');
    expect(() => migrateSave(v0, {}, 1)).toThrow(/no migration/);
  });
});

describe('SaveStore (IndexedDB)', () => {
  it('round-trips a save across closing and reopening the database', async () => {
    const factory = new IDBFactory();
    const a = await SaveStore.open(factory, 'test-db');
    await a.writeSave('auto', structuredClone(DOC_EXAMPLE) as never);
    await a.writeMeta('consent', { immersion: true, microphone: false });
    a.close();
    const b = await SaveStore.open(factory, 'test-db');
    expect(await b.readSave('auto')).toEqual(DOC_EXAMPLE);
    expect(await b.readMeta('consent')).toEqual({ immersion: true, microphone: false });
    expect(await b.readSave('empty-slot')).toBeNull();
    b.close();
  });

  it('keeps photos as separate records referenced by id', async () => {
    const store = await SaveStore.open(new IDBFactory(), 'photos-db');
    const bytes = new Uint8Array([1, 2, 3, 4]).buffer;
    await store.putPhoto('photo-0007', bytes);
    const back = await store.getPhoto('photo-0007');
    expect(new Uint8Array(back as ArrayBuffer)).toEqual(new Uint8Array([1, 2, 3, 4]));
    store.close();
  });

  it('refuses to write an invalid save', async () => {
    const store = await SaveStore.open(new IDBFactory(), 'invalid-db');
    await expect(store.writeSave('auto', { ...newGameSave(), tally: 99 })).rejects.toThrow(SaveFormatError);
    store.close();
  });

  it('erases all memory', async () => {
    const store = await SaveStore.open(new IDBFactory(), 'erase-db');
    await store.writeSave('auto', newGameSave(new Date('2026-10-01T00:00:00Z')));
    await store.writeMeta('consent', { immersion: true });
    await store.putPhoto('p', new ArrayBuffer(2));
    await store.eraseAll();
    expect(await store.readSave('auto')).toBeNull();
    expect(await store.readMeta('consent')).toBeNull();
    expect(await store.getPhoto('p')).toBeNull();
    store.close();
  });

  it('starts a new game at the opening drive with full resolve and battery', () => {
    const s = newGameSave(new Date('2026-10-01T00:00:00Z'));
    expect(validateSaveV1(s)).toEqual(s);
    expect([s.level, s.checkpoint, s.tally, s.seed, s.resolve, s.battery]).toEqual(['gate', 'opening_drive', 0, 1987, 100, 100]);
  });
});
