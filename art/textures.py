"""Packs the CC0 photo textures (ambientCG, see art/refs/textures.md) into three strips for the game: one 512 px tile per surface layer.
   python -X utf8 art/textures.py <folder with *_Color.jpg etc.>
   surf_c: detail or colour (root encoded); surf_n: normal x, normal y, roughness; surf_m: where the photo's own colour replaces the paint, metalness, height."""

import sys, os, numpy as np
from PIL import Image

src = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "textures")
os.makedirs(out, exist_ok=True)
N = 512


def img(n, k, d=None):
    p = f"{src}/{n}_{k}.jpg"
    if not os.path.exists(p):
        return np.full((N, N, 3), d, np.float32)
    im = Image.open(p)
    a = np.asarray(
        im
        if im.mode == "RGB"
        else im.convert("RGB") if im.mode != "I;16" else Image.fromarray((np.asarray(im) / 256).astype(np.uint8)).convert("RGB")
    )
    return np.asarray(Image.fromarray(a).resize((N, N), Image.LANCZOS), np.float32) / 255


def gen():
    """Surfaces no photo library has: old glazed wall tiles with cracks, ceiling boards with worm holes, and the skin of the molds (after real slime molds: a crust of small round heads)."""
    r = np.random.default_rng(5)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N

    def noise(f, o=4):
        a = np.zeros((N, N), np.float32)
        w = 1.0
        for _ in range(o):
            g = r.random((f, f)).astype(np.float32)
            u = x * f
            v = y * f
            i = u.astype(int) % f
            j = v.astype(int) % f
            fu = u % 1
            fv = v % 1
            fu = fu * fu * (3 - 2 * fu)
            fv = fv * fv * (3 - 2 * fv)
            i1 = (i + 1) % f
            j1 = (j + 1) % f
            a += w * ((g[j, i] * (1 - fu) + g[j, i1] * fu) * (1 - fv) + (g[j1, i] * (1 - fu) + g[j1, i1] * fu) * fv)
            w *= 0.5
            f *= 2
        return a / a.max()

    def cells(n):
        p = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1) + r.uniform(0.1, 0.9, (n, n, 2))) / n
        p = p.reshape(-1, 2)
        d = np.full((2, N, N), 9.0, np.float32)
        k = np.zeros((N, N), int)
        for q, (a, b) in enumerate(p):
            dx = np.abs(x - a)
            dx = np.minimum(dx, 1 - dx)
            dy = np.abs(y - b)
            dy = np.minimum(dy, 1 - dy)
            e = np.sqrt(dx * dx + dy * dy) * n
            m = e < d[0]
            d[1] = np.where(m, d[0], np.minimum(d[1], e))
            k = np.where(m, q, k)
            d[0] = np.where(m, e, d[0])
        return d[0], d[1], k

    def put(n, c, h, ro):
        gx = np.roll(h, -1, 1) - np.roll(h, 1, 1)
        gy = np.roll(h, 1, 0) - np.roll(h, -1, 0)
        nn = np.dstack([-gx, -gy, np.ones_like(h)])
        nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        for k, a in (
            ("Color", c),
            ("NormalGL", nn * 0.5 + 0.5),
            ("Roughness", np.dstack([ro] * 3)),
            ("Displacement", np.dstack([h / h.max()] * 3)),
        ):
            Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f"{src}/{n}_{k}.jpg", quality=95)

    n = 6
    u = x * n % 1
    v = y * n % 1
    e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    g = np.clip((e - 0.008) / 0.016, 0, 1)
    rim = 1 - np.clip((e - 0.02) / 0.10, 0, 1)
    ti = (np.floor(x * n) + np.floor(y * n) * n).astype(int)
    sh = r.uniform(0.90, 1.04, n * n)[ti]
    tilt = (u - 0.5) * r.uniform(-1, 1, n * n)[ti] * 0.35 + (v - 0.5) * r.uniform(-1, 1, n * n)[ti] * 0.35
    d1, d2, _ = cells(5)
    crack = np.clip(1 - (d2 - d1) / 0.018, 0, 1) * (r.random(n * n)[ti] < 0.22)
    st = noise(5)
    dirt = np.clip((st - 0.50) * 2, 0, 1)
    c = np.dstack([0.80 * sh, 0.81 * sh, 0.77 * sh]) * (1 - 0.40 * crack[..., None])
    c = c * g[..., None] + np.array([0.50, 0.47, 0.41]) * (0.65 + 0.5 * (1 - dirt))[..., None] * (
        1 - g[..., None]
    )  # thin grey joints, dirt sits in them and along the tile edges
    c *= 1 - (dirt * (0.25 + 0.75 * rim))[..., None] * np.array([0.16, 0.23, 0.33])
    put("gen_tile", c, g * 3 + tilt * 2 - crack * 1.4 + noise(24, 2) * 0.25, 0.16 + 0.6 * (1 - g) + 0.35 * dirt + 0.3 * crack)
    a1, a2, k = cells(26)
    b1, b2, _ = cells(9)
    bump = np.sqrt(np.clip(1 - (a1 * 1.25) ** 2, 0, 1))
    fold = np.clip((b2 - b1) * 1.6, 0, 1)
    f = noise(4)
    c = (
        np.dstack([0.62 + 0.25 * bump, 0.40 + 0.30 * bump, 0.38 + 0.26 * bump])
        * (0.35 + 0.65 * fold)[..., None]
        * (0.75 + 0.4 * f)[..., None]
    )
    put("gen_flesh", c, bump * 4 * (0.4 + 0.6 * fold) + fold * 9, 0.30 + 0.35 * (1 - bump) * fold)
    # ceiling boards: the photo's 6 x 6 boards, each its own shade, with the worm holes of old mineral fibre boards and grey edges
    c = img("OfficeCeiling001", "Color")
    h = img("OfficeCeiling001", "Displacement", 0.5)[..., 0]
    ro = img("OfficeCeiling001", "Roughness", 0.8)[..., 0]
    hole = np.zeros((N, N), np.float32)
    u = x * n % 1
    v = y * n % 1
    e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))
    for _ in range(5200):  # short crooked worm holes
        px, py = r.random(2) * N
        a = r.random() * 6.283
        big = r.random() < 0.18
        for k in range(int(r.integers(2, 6)) if big else 1):
            X_, Y_ = int(px) % N, int(py) % N
            hole[Y_, X_] = max(hole[Y_, X_], 0.9 if big else 0.55)
            a += r.uniform(-0.8, 0.8)
            px += np.cos(a)
            py += np.sin(a)
    hole *= np.clip((e - 0.05) / 0.02, 0, 1)
    shade = r.uniform(0.86, 1.05, n * n)[ti] * (1 - 0.14 * (1 - np.clip(e / 0.12, 0, 1)))
    c = c * (shade * (1 - 0.62 * hole))[..., None]
    put("gen_ceiling", c, h * 3 - hole * 1.5, ro)


gen()
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
# name: photo, how much of its own colour shades stay (0 grey), contrast, normal strength, roughness offset, where the photo colour replaces ours
L = [
    ("plain", "Paper003", 0, 0.35, 0.5, 0, None),
    ("snow", "Snow006", 0, 0.6, 1, 0, None),
    ("rock", "Rock058", 0.5, 1, 1.3, 0, None),
    ("bark", "Bark012", 0.35, 1.1, 1.4, 0, None),
    ("needle", "Bark006", 0, 0.7, 1, 0, None),
    ("wood", "Planks023A", 0.5, 1.25, 1.3, 0, None),
    ("concrete", "Concrete031", 0.3, 1.15, 1.2, 0, None),
    ("clay", "Concrete034", 0, 1.6, 1.4, 0, None),
    ("paint", "PaintedMetal012", 0.3, 1, 1.2, 0, "chips"),
    ("rust", "Rust009", 0.6, 1, 1.2, 0, "half"),
    ("steel", "Metal063", 0.8, 1.3, 1.2, 0, "stain"),
    ("fabric", "Fabric061", 0.0, 1.0, 1.2, 0, None),
    ("wool", "Carpet016", 0, 1.2, 1.4, 0, None),
    ("leather", "Leather030", 0.3, 1.3, 1.3, 0, None),
    ("rubber", "Rubber004", 0, 1, 1, 0, None),
    ("paper", "Paper003", 0.3, 1.6, 1, 0, None),
    ("earth", "Ground068", 0.08, 1.2, 1.3, 0, None),
    ("ice", "Ice002", 0.2, 0.8, 0.5, 0, None),
    ("skin", "Leather037", 0.2, 2, 1.0, 0, None),
    ("grime", "Concrete034", 0.5, 1.0, 0.35, 0, None),
    ("tile", "gen_tile", 0.6, 1, 1, 0, None),
    ("terrazzo", "Terrazzo004", 0.6, 1.3, 0.6, 0, None),
    ("ceiling", "gen_ceiling", 0.2, 1.5, 1.2, 0, None),
    ("flesh", "gen_flesh", 0.5, 1, 1, 0, None),
]
C = []
M = []
X = []
for name, ph, keep, con, ns, ro, mode in L:
    c = lin(img(ph, "Color", 0.5))
    n = img(ph, "NormalGL", 0.5)
    r = img(ph, "Roughness", 0.8)[..., 0]
    h = img(ph, "Displacement", 0.5)[..., 0]
    me = img(ph, "Metalness", 0.0)[..., 0]
    g = c.mean(2, keepdims=True)
    mean = np.median(c.reshape(-1, 3), 0)
    d = (1 - keep) * (g / np.median(g)) + keep * (c / np.maximum(mean, 1e-3))
    d = np.clip(d, 0.02, 4) ** con
    a = np.zeros((N, N), np.float32)
    if mode == "chips":
        lum = g[..., 0] / np.median(g)
        sat = (c.max(2) - c.min(2)) / np.maximum(c.max(2), 1e-3)
        a = np.clip(np.maximum((sat - 0.28) / 0.16, (0.62 - lum) / 0.12), 0, 1)
    if mode == "half":
        a[:] = 0.55
    if mode == "stain":
        sat = (c.max(2) - c.min(2)) / np.maximum(c.max(2), 1e-3)
        a = np.clip((sat - 0.22) / 0.3, 0, 0.8)
    e = np.sqrt(np.clip(d / 2.5, 0, 1))
    ab = np.sqrt(np.clip(c, 0, 1))
    col = e * (1 - a[..., None]) + ab * a[..., None]
    nn = np.clip((n[..., :2] - 0.5) * ns + 0.5, 0, 1)
    h = (h - h.min()) / max(1e-3, h.max() - h.min())
    C.append(col)
    M.append(np.dstack([nn, np.clip(r + ro, 0, 1)]))
    X.append(np.dstack([a, me * (1 - a) if mode != "chips" else a * 0.35, h]))
    print(name, ph, "chips %.2f" % a.mean())
for f, l, q in (("surf_c", C, 86), ("surf_n", M, 90), ("surf_m", X, 84)):
    Image.fromarray((np.concatenate(l, 0) * 255 + 0.5).astype(np.uint8)).save(f"{out}/{f}.webp", quality=q, method=4)
    print(f, os.path.getsize(f"{out}/{f}.webp") // 1024, "KB")
