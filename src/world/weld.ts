import * as THREE from 'three';
/** A person is made of dozens of small parts on one skeleton. Joined by surface they look and move the same, and are drawn ten times faster. */
export function weld(root: THREE.Object3D, clips: readonly THREE.AnimationClip[]): void {
  root.updateWorldMatrix(true, true);
  const skinned: THREE.SkinnedMesh[] = [],
    rigid: THREE.Mesh[] = [];
  root.traverse((o) => {
    if (o instanceof THREE.SkinnedMesh) skinned.push(o);
    else if (o instanceof THREE.Mesh && !o.name.startsWith('col_')) rigid.push(o);
  });
  if (!skinned.length) return;
  const base = skinned.reduce((a, b) => (b.skeleton.bones.length > a.skeleton.bones.length ? b : a)),
    S = base.skeleton,
    moved = new Set(clips.flatMap((c) => c.tracks.map((t) => t.name.split('.')[0]!))),
    groups = new Map<THREE.Material, { g: THREE.BufferGeometry; to: THREE.Matrix4; bone: (i: number) => number }[]>(),
    gone: THREE.Mesh[] = [];
  const add = (m: THREE.Mesh, to: THREE.Matrix4, bone: (i: number) => number): void => {
    const l = groups.get(m.material as THREE.Material) ?? [];
    l.push({ g: m.geometry as THREE.BufferGeometry, to, bone });
    groups.set(m.material as THREE.Material, l);
    gone.push(m);
  };
  for (const m of skinned) {
    if (Array.isArray(m.material) || m.morphTargetInfluences?.length) continue;
    const map = m.skeleton.bones.map((b) => S.bones.indexOf(b));
    const same = m.skeleton.bones.every(
      (_, i) =>
        map[i]! >= 0 &&
        m.skeleton.boneInverses[i]!.elements.every((v, k) => Math.abs(v - S.boneInverses[map[i]!]!.elements[k]!) < 1e-4),
    );
    if (same) add(m, m.bindMatrix.clone().premultiply(base.bindMatrix.clone().invert()), (i) => map[i]!);
  }
  for (const m of rigid) {
    if (Array.isArray(m.material) || moved.has(m.name) || m.children.length) continue;
    let b: THREE.Object3D | null = m.parent;
    while (b && S.bones.indexOf(b as THREE.Bone) < 0) {
      if (moved.has(b.name)) {
        b = null;
        break;
      }
      b = b.parent;
    }
    if (!b) continue;
    const i = S.bones.indexOf(b as THREE.Bone);
    add(
      m,
      S.boneInverses[i]!.clone()
        .invert()
        .multiply(b.matrixWorld.clone().invert())
        .multiply(m.matrixWorld)
        .premultiply(base.bindMatrix.clone().invert()),
      () => i,
    );
  }
  const v = new THREE.Vector3(),
    n3 = new THREE.Matrix3(),
    holder = base.parent!;
  for (const [mat, l] of groups) {
    const count = l.reduce((a, b) => a + b.g.attributes['position']!.count, 0),
      pos = new Float32Array(count * 3),
      nor = new Float32Array(count * 3),
      uv = new Float32Array(count * 2),
      col = new Float32Array(count * 4).fill(1),
      si = new Uint16Array(count * 4),
      sw = new Float32Array(count * 4),
      idx: number[] = [];
    let o = 0;
    for (const { g, to, bone } of l) {
      const P = g.attributes['position']!,
        N = g.attributes['normal'],
        U = g.attributes['uv'],
        C = g.attributes['color'],
        I = g.attributes['skinIndex'],
        W = g.attributes['skinWeight'];
      n3.getNormalMatrix(to);
      for (let i = 0; i < P.count; i++) {
        const k = o + i;
        v.fromBufferAttribute(P, i)
          .applyMatrix4(to)
          .toArray(pos, k * 3);
        if (N)
          v.fromBufferAttribute(N, i)
            .applyMatrix3(n3)
            .normalize()
            .toArray(nor, k * 3);
        if (U) {
          uv[k * 2] = U.getX(i);
          uv[k * 2 + 1] = U.getY(i);
        }
        if (C) {
          col[k * 4] = C.getX(i);
          col[k * 4 + 1] = C.getY(i);
          col[k * 4 + 2] = C.getZ(i);
          if (C.itemSize > 3) col[k * 4 + 3] = C.getW(i);
        }
        if (I && W)
          for (let q = 0; q < 4; q++) {
            const w = W.getComponent(i, q);
            sw[k * 4 + q] = w;
            si[k * 4 + q] = w > 0 ? bone(I.getComponent(i, q)) : 0;
          }
        else {
          si[k * 4] = bone(0);
          sw[k * 4] = 1;
        }
      }
      if (g.index) for (let i = 0; i < g.index.count; i++) idx.push(o + g.index.getX(i));
      else for (let i = 0; i < P.count; i++) idx.push(o + i);
      o += P.count;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setAttribute('color', new THREE.BufferAttribute(col, 4));
    g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4));
    g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4));
    g.setIndex(idx);
    const m = new THREE.SkinnedMesh(g, mat);
    m.name = `welded_${mat.name}`;
    m.position.copy(base.position);
    m.quaternion.copy(base.quaternion);
    m.scale.copy(base.scale);
    holder.add(m);
    m.updateWorldMatrix(true, false);
    m.bind(S, base.bindMatrix);
  }
  for (const m of gone) m.removeFromParent();
}
