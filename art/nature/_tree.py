"""Snowy spruce: a trunk with whorls of drooping boughs. Every bough is its own closed-looking spray:
a dark needle skirt underneath, thick snow lying on top, saw-tooth edge, dark gaps between the tiers."""

from _kit import *


def leaf(V, F, M, p, a, L, dr, rng, dark=0):
    """Cheap bough for high up: a bent leaf of needles with a leaf of snow on it (4 triangles)."""
    up = Vector((0, 0, 1))
    o = Vector((math.cos(a), math.sin(a), 0))
    sd = Vector((-o.y, o.x, 0))
    W = L * rng.uniform(0.50, 0.72)
    q = rng.uniform(0.45, 0.62)
    e = p + o * L - up * dr
    l = p + o * L * q + sd * W - up * dr * 0.95
    r = p + o * L * q - sd * W - up * dr * 0.95
    b = len(V)
    V += [p, l, e, r]
    F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    M += [0, dark]
    h = up * L * 0.12
    q = p + up * L * 0.16
    b = len(V)
    V += [q, q.lerp(l, 0.74) + h, q.lerp(e, 0.86) + h, q.lerp(r, 0.74) + h]
    F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    M += [2, 2]


def bough(V, F, M, p, ang, L, W, drop, rng, segs, snow, lift=0.12, slope=0.5, twigs=0):
    """Full spray: needle fingers fringing a drooping spine, a rounded pillow of snow lying along it."""
    c, s = math.cos(ang), math.sin(ang)
    side = Vector((-s, c, 0))
    out = Vector((c, s, 0))
    up = Vector((0, 0, 1))
    mid = lambda t: p + out * L * t + up * (L * lift * math.sin(math.pi * min(1, t * 1.1)) - drop * max(0, t) ** 1.8)
    pw = {5: (0.55, 0.86, 1.0, 0.88, 0.60), 4: (0.62, 1.0, 0.90, 0.58), 3: (0.75, 1.0, 0.62)}[segs]
    b = len(V)
    sp = [mid(0.06 + 0.90 * i / segs) for i in range(segs + 1)]
    V += sp
    fine = twigs or (2 if segs >= 4 else 1)
    for i in range(segs):
        for k in (1, -1):
            for h in range(fine):
                w = W * pw[i] * rng.uniform(0.80, 1.25)
                a = mid(0.06 + 0.90 * (i + (0.5 if fine == 1 else 0.25 + 0.5 * h)) / segs + 0.12 + rng.uniform(-0.03, 0.05))
                V.append(a + side * k * w - up * w * slope * rng.uniform(0.9, 1.35))
                (
                    F.append((b + i, b + i + 1, len(V) - 1))
                    if fine == 1
                    else (
                        V.append((sp[i] + sp[i + 1]) / 2),
                        F.append((b + i, len(V) - 1, len(V) - 2) if h == 0 else (len(V) - 1, b + i + 1, len(V) - 2)),
                    )
                )
                M.append(1 if rng.random() < 0.35 else 0)
    if snow:
        T = [0.14, 0.40, 0.66, 0.90] if segs >= 4 else [0.2, 0.74]
        pf = [0.26, 0.48, 0.50, 0.28] if segs >= 4 else [0.42, 0.42]
        rows = []
        th = W * snow
        for t, f in zip(T, pf):
            m = mid(t)
            rows.append(len(V))
            wl, wr = (W * f * rng.uniform(0.75, 1.3) for _ in (0, 1))
            j = rng.uniform(-0.05, 0.05) * L
            V += [
                m + side * wl + out * (j + 0.06 * L) - up * (wl * slope * 1.0),
                m + up * th * rng.uniform(0.75, 1.2) * (0.65 + f * 0.6),
                m - side * wr + out * (0.06 * L - j) - up * (wr * slope * 1.0),
            ]
        tip = len(V)
        V += [mid(1.01) + up * 0.02, mid(0.0) + up * th * 0.45]
        for r0, r1 in zip(rows, rows[1:]):
            F += [(r0, r0 + 1, r1 + 1, r1), (r0 + 1, r0 + 2, r1 + 2, r1 + 1)]
            M += [2, 2]
        r = rows[-1]
        F += [(r, r + 1, tip), (r + 1, r + 2, tip)]
        r = rows[0]
        F += [(tip + 1, r + 1, r), (tip + 1, r + 2, r + 1)]
        M += [2] * 4


def spruce(
    name,
    H,
    R,
    base,
    tiers,
    seed,
    trunk=0.022,
    lean=0.0,
    squash=1.0,
    segs=3,
    crown=1.0,
    per=(7, 4),
    dead=6,
    finishit=True,
    budget=1200,
    near=0.17,
    far=0.43,
):
    """H height, R lowest bough length, base: height of the lowest tier."""
    rng = random.Random(seed)
    V = []
    F = []
    M = []
    axis = lambda z: Vector((lean * H * (z / H) ** 2 + 0.05 * math.sin(z * 0.9 + seed), 0.05 * math.cos(z * 0.7 + seed), z))
    a0 = rng.random() * 6
    for i in range(tiers):
        f = i / (tiers - 1)
        z = base + (H * 0.95 - base) * (f**0.84)  # tiers close up toward the top
        L = R * ((1 - f) ** 0.80 * 0.89 + 0.11) * rng.uniform(0.84, 1.12)
        n = max(per[1], round(per[0] + (per[1] - per[0]) * f**0.8))
        a0 += 2.399
        for k in range(n):
            if rng.random() < 0.07 and 0.05 < f < 0.8:
                continue  # missing bough: a dark gap
            ang = a0 + 2 * math.pi * (k + rng.uniform(-0.28, 0.28)) / n
            l = L * rng.uniform(0.70, 1.18)
            zz = z + rng.uniform(-0.24, 0.24) * (H - base) / tiers
            if f > far:
                leaf(
                    V,
                    F,
                    M,
                    axis(zz) + Vector((0, 0, 0.22 * l)),
                    ang,
                    l * 0.93,
                    l * rng.uniform(0.62, 0.95) * (1.12 - 0.75 * f),
                    rng,
                    1 if k % 3 == 0 else 0,
                )
            else:
                bough(
                    V,
                    F,
                    M,
                    axis(zz),
                    ang,
                    l,
                    min(l * 0.44, math.pi * l / n * 1.1),
                    l * rng.uniform(0.18, 0.42),
                    rng,
                    4 if f < near else 3,
                    rng.uniform(0.30, 0.46),
                    lift=0.12 + 0.2 * f,
                    slope=rng.uniform(0.42, 0.66),
                )
    o = mesh("boughs", V, F, "needles")
    me = o.data
    me.materials.append(mat("needles_dark"))
    me.materials.append(mat("snow"))
    me.polygons.foreach_set("material_index", M[: len(me.polygons)])
    soft(o, 120)
    # face everything outward and up so the light falls right
    orient(o, lambda c: (c.x * 0.25, c.y * 0.25, 1))
    r0 = H * trunk
    zs = [-0.1, 0.25, base + 0.5, H * 0.55, H * 0.97]
    T = limb("trunk", [axis(z) for z in zs], [r0 * 1.75, r0 * 1.05, r0 * 0.92, r0 * 0.5, 0.012], "bark", 6)
    P = [o, T]
    q = len(V)
    tv = []
    tf = []
    top = axis(H * 0.955)
    P.append(limb("leader", [axis(H * 0.93), axis(H)], [0.045 * crown, 0.008], "needles", 4))
    P.append(ball("tuft", 0.075 * crown, axis(H * 0.968), "snow", (1, 1, 1.8), 0))
    for k in range(dead):  # dead snags below the crown
        a = rng.random() * 6.28
        z = rng.uniform(0.9, base + 0.3)
        l = rng.uniform(0.35, 0.9)
        p = axis(z)
        d = Vector((math.cos(a), math.sin(a), -0.18))
        P.append(limb("sn", [p + d * r0 * 0.7, p + d * l], [0.022, 0.006], "bark_dark", 3))
    ring = [
        (1.0 * rr * math.cos(t), 1.0 * rr * math.sin(t))
        for t, rr in ((2 * math.pi * i / 8, r0 * rng.uniform(2.3, 3.6)) for i in range(8))
    ]
    P.append(snow_pad("mound", ring, lambda x, y: -0.02, 0.17, seed, 0.2, 0.03, rings=((1, -0.1), (0.62, 0.8)), scale=1.5))
    if not finishit:
        return P
    join(P, name)
    col("trunk", (r0 * 2.2, r0 * 2.2, 2.6), (0, 0, 1.3))
    return P


def far_spruce(name, H, R, base, seed, n=36):
    """Distant copy: 36 single boughs in a spiral, each a bent leaf of needles with a leaf of snow on it."""
    rng = random.Random(seed)
    V = []
    F = []
    M = []
    up = Vector((0, 0, 1))
    for i in range(n):
        f = i / (n - 1)
        z = base + (H * 0.95 - base) * f**0.86
        L = R * ((1 - f) ** 0.76 * 0.92 + 0.13) * rng.uniform(0.80, 1.18)
        a = i * 2.399 + rng.uniform(-0.35, 0.35)
        o = Vector((math.cos(a), math.sin(a), 0))
        sd = Vector((-o.y, o.x, 0))
        p = Vector((0, 0, z + 0.22 * L))
        W = L * rng.uniform(0.62, 0.80)
        dr = L * rng.uniform(0.45, 0.70) * (1 - 0.45 * f)
        e = p + o * L - up * dr
        l = p + o * L * 0.62 + sd * W - up * dr * 0.95
        r = p + o * L * 0.62 - sd * W - up * dr * 0.95
        b = len(V)
        V += [p, l, e, r]
        F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        M += [0, 1 if i % 4 == 0 else 0]
        h = up * L * 0.12
        q = p + up * L * 0.16
        b = len(V)
        V += [q, q.lerp(l, 0.74) + h, q.lerp(e, 0.86) + h, q.lerp(r, 0.74) + h]
        F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        M += [2, 2]
    o = mesh("b", V, F, "needles")
    o.data.materials.append(mat("needles_dark"))
    o.data.materials.append(mat("snow"))
    o.data.polygons.foreach_set("material_index", M)
    soft(o, 95)
    orient(o, lambda c: (c.x * 0.3, c.y * 0.3, 1))
    t = limb("t", [(0, 0, -0.1), (0, 0, H)], [0.24, 0.01], "bark", 3)
    return join([o, t], name)
