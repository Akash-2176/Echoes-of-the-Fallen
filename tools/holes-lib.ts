import * as THREE from 'three';
export function run(open: boolean, step: number, limit: number): unknown {
  const e = (window as any).echoes,
    g = e.game,
    L = g.floor ?? g.level,
    R: THREE.WebGLRenderer = e.pic.renderer,
    W = 160,
    H = 90,
    t = new THREE.WebGLRenderTarget(W, H),
    cam = new THREE.PerspectiveCamera(74, W / H, 0.05, 400),
    mat = new THREE.MeshNormalMaterial({ side: THREE.DoubleSide }),
    a = new Uint8Array(W * H * 4),
    b = new Uint8Array(W * H * 4);
  cam.layers.enable(1);
  cam.layers.enable(2);
  const doors = [...L.doors.values()] as any[];
  if (open)
    for (const d of doors) {
      d.open = d.to = 1;
      d.leaf.rotation.y = d.turn;
    }
  const S: THREE.Scene = L.scene,
    old = S.overrideMaterial,
    bg = S.background;
  S.overrideMaterial = mat;
  S.background = new THREE.Color(1, 0, 1);
  const auto = R.shadowMap.enabled;
  R.shadowMap.enabled = false;
  const real = L.view.look.bind(L.view),
    bad: unknown[] = [];
  let n = 0,
    worst = 0;
  const t0 = performance.now(),
    keep: string[][] = [],
    png = (d: Uint8Array): string => {
      const v = document.createElement('canvas');
      v.width = W;
      v.height = H;
      const x = v.getContext('2d')!,
        i = x.createImageData(W, H);
      for (let y = 0; y < H; y++) i.data.set(d.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
      x.putImageData(i, 0, 0);
      return v.toDataURL('image/png').slice(22);
    };
  const spots: [number, number, string][] = [];
  for (const r of L.rooms.values())
    for (let x = Math.max(r.x0, -20) + 0.4; x < Math.min(r.x1, 20) - 0.3; x += r.id === 'white' ? 6 : step)
      for (let z = Math.max(r.z0, -105) + 0.4; z < r.z1 - 0.3; z += r.id === 'white' ? 6 : step) {
        const p = { x, z };
        L.solids.push(p, 0.3, 0.4, 1.7);
        if (Math.hypot(p.x - x, p.z - z) < 0.05) spots.push([x, z, r.id]);
      }
  for (let i = spots.length - 1; i > 0; i--) {
    const j = (i * 7919) % (i + 1);
    [spots[i], spots[j]] = [spots[j]!, spots[i]!];
  }
  for (const [x, z, id] of spots) {
    if (performance.now() - t0 > limit) break;
    const eye = new THREE.Vector3(x, 1.6, z);
    for (let k = 0; k < 6; k++) {
      cam.position.copy(eye);
      cam.rotation.set(0, (k * Math.PI) / 3, 0);
      cam.updateMatrixWorld();
      const shot = (o: Uint8Array): void => {
        R.setRenderTarget(t);
        R.clear();
        R.render(S, cam);
        R.readRenderTargetPixels(t, 0, 0, W, H, o);
      };
      L.view.look = real;
      L.cull(L.room(x, z), eye);
      const seen = [...L.view.rooms];
      shot(a);
      L.view.look = () => {
        for (const r of L.rooms.keys()) L.view.rooms.add(r);
      };
      L.cull(L.room(x, z), eye);
      shot(b);
      let c = 0;
      for (let q = 0; q < a.length; q += 4)
        if (Math.abs(a[q]! - b[q]!) + Math.abs(a[q + 1]! - b[q + 1]!) + Math.abs(a[q + 2]! - b[q + 2]!) > 40) c++;
      n++;
      worst = Math.max(worst, c);
      if (c > 12 && keep.length < 6 && !keep.some((q) => q[0] === id)) keep.push([id, png(a), png(b)]);
      if (c > 12) bad.push([id, +x.toFixed(1), +z.toFixed(1), k * 60, c, seen.join('+')]);
    }
  }
  L.view.look = real;
  S.overrideMaterial = old;
  S.background = bg;
  R.shadowMap.enabled = auto;
  R.setRenderTarget(null);
  return {
    spots: spots.length,
    pictures: n,
    worst,
    bad: bad.length,
    keep,
    list: bad.sort((p: any, q: any) => q[4] - p[4]).slice(0, 14),
  };
}
