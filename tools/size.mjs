/* Section 10 / 18 gates on the production build:
   - download: all files Brotli-compressed must total under 6 MB, or the build fails;
   - asset audit: only index.html, JavaScript, WASM and worklet (JS) files may ship. */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, extname, sep } from 'node:path';
import { brotliCompressSync, constants } from 'node:zlib';

const DIST = 'dist';
const LIMIT = 6_000_000; // MAX_DOWNLOAD_BROTLI_BYTES in src/core/tuning.ts
const ALLOWED = new Set(['.js', '.mjs', '.wasm']);

function walk(dir) {
  return readdirSync(dir).flatMap((name) => {
    const p = join(dir, name);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

let total = 0;
const rows = [];
const violations = [];
for (const file of walk(DIST)) {
  const rel = relative(DIST, file).split(sep).join('/');
  const raw = readFileSync(file);
  const br = brotliCompressSync(raw, { params: { [constants.BROTLI_PARAM_QUALITY]: 11 } }).length;
  total += br;
  rows.push({ file: rel, raw: raw.length, brotli: br });
  if (rel !== 'index.html' && !ALLOWED.has(extname(rel))) violations.push(rel);
}
rows.sort((a, b) => b.brotli - a.brotli);
for (const r of rows) console.log(`${String(r.brotli).padStart(9)} B br  ${String(r.raw).padStart(9)} B raw  ${r.file}`);
console.log(`total brotli: ${total} B (${(total / 1e6).toFixed(3)} MB) of ${LIMIT / 1e6} MB limit`);
console.log(`asset audit: ${rows.length} files, ${violations.length} not allowed${violations.length ? ': ' + violations.join(', ') : ''}`);
if (total >= LIMIT || violations.length) process.exit(1);
