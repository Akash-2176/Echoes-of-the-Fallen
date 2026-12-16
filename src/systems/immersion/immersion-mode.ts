/* Full immersion mode (§9 feature 4): fullscreen, Keyboard Lock and Pointer Lock with
   unadjusted (raw) movement. Each request is feature-detected and may fail on its own;
   the report says exactly what was granted. Holding Esc still leaves, as Chrome guarantees. */

export interface ImmersionReport {
  fullscreen: boolean;
  keyboardLock: boolean;
  pointerLock: 'unadjusted' | 'standard' | 'none';
  notes: string[];
}

interface KeyboardLockApi { lock(keys?: string[]): Promise<void>; unlock(): void }

/** Must be called synchronously from a user gesture (the consent form's Sign). */
export async function enterImmersion(target: HTMLElement): Promise<ImmersionReport> {
  const report: ImmersionReport = { fullscreen: false, keyboardLock: false, pointerLock: 'none', notes: [] };

  /* Both requests start inside the gesture, before any await. Pointer lock goes first: it
     needs transient activation, and requestFullscreen consumes it. */
  const notesLock: string[] = [];
  const pointerP = lockPointer(target, notesLock);
  const fs = document.documentElement.requestFullscreen
    ? document.documentElement.requestFullscreen({ navigationUI: 'hide' })
    : Promise.reject(new Error('Fullscreen API missing'));
  try {
    await fs;
    report.fullscreen = true;
  } catch (err) {
    report.notes.push(`fullscreen refused: ${String(err)}`);
  }

  /* Keyboard Lock only works in fullscreen. Locking all keys sends Esc to the game. */
  const kb = (navigator as unknown as { keyboard?: KeyboardLockApi }).keyboard;
  if (report.fullscreen && kb?.lock) {
    try {
      await kb.lock();
      report.keyboardLock = true;
    } catch (err) {
      report.notes.push(`keyboard lock refused: ${String(err)}`);
    }
  } else if (!kb?.lock) {
    report.notes.push('Keyboard Lock API missing');
  }

  report.pointerLock = await pointerP;
  report.notes.push(...notesLock);
  /* Chrome also grants pointer lock without a fresh gesture to a fullscreen document. */
  if (report.pointerLock === 'none' && report.fullscreen && document.pointerLockElement !== target) {
    report.pointerLock = await lockPointer(target, report.notes);
  }
  return report;
}

/** Tries raw (unadjusted) pointer lock, then standard pointer lock. */
export async function lockPointer(target: HTMLElement, notes: string[] = []): Promise<ImmersionReport['pointerLock']> {
  type LockFn = (opts?: { unadjustedMovement?: boolean }) => Promise<void> | void;
  const lock = target.requestPointerLock as unknown as LockFn | undefined;
  if (!lock) {
    notes.push('Pointer Lock API missing');
    return 'none';
  }
  try {
    await lock.call(target, { unadjustedMovement: true });
    return 'unadjusted';
  } catch (err) {
    notes.push(`raw pointer lock refused: ${String(err)}`);
  }
  try {
    await lock.call(target);
    return 'standard';
  } catch (err) {
    notes.push(`pointer lock refused: ${String(err)}`);
    return 'none';
  }
}
