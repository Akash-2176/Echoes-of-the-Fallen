"""Head of the Walker: dried skin on a long skull, a mouth that can open far too wide, eyes deep behind lids that are nearly always shut.
Looked at: the "screaming woman" and the Guanajuato mummies (skin drawn to strings round an open jaw, small worn teeth), men who shout (cords of the neck, hollow under the cheek bone).
Sculpted with the mouth a finger wide open; the jaw bone closes it or drops it."""

from _kit import *

PIV = V((0, -0.028, 2.432))
EYE = V((0.0325, -0.1125, 2.494))
ER = 0.0145
Z0 = 2.236  # jaw joint; left eye; height at which head and body meshes meet
CORNER = V((0.0345, -0.122, 2.377))
MOUTH = [
    (ell((0, -0.0985, 2.3785), (0.0325, 0.0510, 0.0190)), 0.004),
    (limb([(0, -0.170, 2.3755, 0.0335, 0.0120), (0, -0.130, 2.3760, 0.0325, 0.0120)], side=(1, 0, 0), n=2), 0.004),
    (limb([(0, -0.072, 2.376, 0.0170), (0, -0.040, 2.360, 0.0140), (0, -0.016, 2.330, 0.0100), (0, 0.004, 2.29, 0.007)]), 0.008),
]


def neck(f):
    """The part of the neck both meshes share."""
    f.add(
        limb(
            [
                (0, 0.062, 2.13, 0.044, 0.042),
                (0, 0.040, 2.25, 0.027, 0.031),
                (0, -0.004, 2.36, 0.027, 0.033),
                (0, -0.034, 2.40, 0.034, 0.038),
            ]
        ),
        0.022,
    )
    f.add(
        limb(
            [
                (0.052, -0.022, 2.415, 0.0100),
                (0.040, -0.034, 2.32, 0.0085),
                (0.028, -0.046, 2.20, 0.008),
                (0.014, -0.058, 2.112, 0.0085),
            ]
        ),
        0.008,
    )  # cords from the jaw to the collar bone
    f.add(limb([(0.050, 0.018, 2.425, 0.010), (0.036, 0.050, 2.32, 0.010), (0.050, 0.072, 2.20, 0.012)]), 0.010)
    f.add(limb([(0.010, -0.054, 2.330, 0.009), (0.009, -0.036, 2.25, 0.0095), (0.006, -0.044, 2.13, 0.009)]), 0.010)
    f.add(ell((0, -0.050, 2.292), (0.010, 0.012, 0.012)), 0.010)


def head(body, rough):
    f = Field((0, -0.190, Z0 - 0.012), (0.092, 0.110, 2.655), 0.00185)
    f.sample(body)
    A = f.add
    C = f.cut
    A(ell((0, -0.030, 2.520), (0.0755, 0.112, 0.108)), 0.030)
    A(ell((0, -0.086, 2.452), (0.0500, 0.060, 0.070)), 0.034)
    # lower jaw: a thin bow of bone, skin sunk behind it
    A(
        limb(
            [
                (0.0570, -0.026, 2.430, 0.0100),
                (0.0530, -0.044, 2.362, 0.0115),
                (0.0360, -0.094, 2.322, 0.0115),
                (0.0130, -0.138, 2.308, 0.0125),
            ]
        ),
        0.014,
    )
    A(ell((0, -0.143, 2.309), (0.0190, 0.0140, 0.0140)), 0.012)
    A(ell((0, -0.092, 2.336), (0.0360, 0.046, 0.0165)), 0.016)
    # skin of the lips, drawn back
    A(
        limb(
            [
                (0, -0.1535, 2.4060, 0.0060),
                (0.0180, -0.1470, 2.4060, 0.0060),
                (0.0330, -0.1270, 2.4010, 0.0056),
                (0.0400, -0.1050, 2.3950, 0.0060),
            ]
        ),
        0.012,
    )
    A(
        limb(
            [
                (0, -0.1510, 2.3440, 0.0060),
                (0.0180, -0.1440, 2.3450, 0.0060),
                (0.0330, -0.1235, 2.3530, 0.0056),
                (0.0400, -0.1020, 2.3640, 0.0060),
            ]
        ),
        0.012,
    )
    A(limb([(0, -0.147, 2.326, 0.0115), (0.022, -0.131, 2.330, 0.0105), (0.034, -0.106, 2.338, 0.010)]), 0.012)
    A(
        limb(
            [
                (0.0530, -0.072, 2.455, 0.0070, 0.030),
                (0.0462, -0.080, 2.415, 0.0072, 0.036),
                (0.0448, -0.080, 2.375, 0.0078, 0.037),
                (0.0460, -0.070, 2.340, 0.007, 0.030),
            ],
            side=(1, 0, 0),
        ),
        0.014,
    )  # cheek: one thin sheet
    C(ell((0.0650, -0.076, 2.405), (0.0160, 0.034, 0.036), (0, 8, 22)), 0.012)
    # cheek bone, brow, nose
    A(
        limb(
            [
                (0.0280, -0.1340, 2.4560, 0.0085),
                (0.0500, -0.1150, 2.4640, 0.0105),
                (0.0625, -0.0720, 2.4710, 0.0088),
                (0.0660, -0.0250, 2.4680, 0.0072),
            ]
        ),
        0.010,
    )
    A(
        limb(
            [
                (0.0060, -0.1440, 2.5210, 0.0085),
                (0.0320, -0.1400, 2.5310, 0.0100),
                (0.0580, -0.1060, 2.5210, 0.0090),
                (0.0660, -0.0820, 2.5000, 0.0070),
            ]
        ),
        0.012,
    )
    A(
        limb(
            [
                (0, -0.1400, 2.5200, 0.0065),
                (0, -0.1500, 2.4880, 0.0060),
                (0, -0.1555, 2.4680, 0.0058),
                (0, -0.1515, 2.4560, 0.0045),
            ]
        ),
        0.013,
    )
    A(limb([(0.0090, -0.1470, 2.4560, 0.0040), (0.0125, -0.1420, 2.4420, 0.0036)]), 0.006)
    C(ell((0.0060, -0.1520, 2.4450), (0.0052, 0.0130, 0.0125), (10, 0, 10)), 0.0030)
    C(limb([(0, -0.170, 2.432, 0.0014), (0, -0.164, 2.418, 0.0014)]), 0.004)
    C(ell((0.0820, -0.084, 2.520), (0.0150, 0.036, 0.036)), 0.018)  # temple
    C(ell((0.0330, -0.1510, 2.4930), (0.0220, 0.0350, 0.0200), (0, -14, 0)), 0.010)  # socket
    A(ell(EYE, (0.0180,) * 3), 0.0045)
    C(limb([(0.0180, -0.1330, 2.5080, 0.0009), (0.0330, -0.1355, 2.5100, 0.0011), (0.0470, -0.1270, 2.5055, 0.0009)]), 0.0030)
    C(limb([(0.0190, -0.1330, 2.4810, 0.0009), (0.0330, -0.1345, 2.4775, 0.0011), (0.0470, -0.1260, 2.4805, 0.0009)]), 0.0030)

    def slit(x, y, z):
        u = (x - EYE.x) / 0.0148
        c = np.maximum(1 - u * u, 0)
        zc = z - EYE.z - 0.0010 * u
        return np.maximum(
            np.maximum(np.maximum(zc - 0.0030 * c**0.6, -0.0030 * c**0.6 - zc) * 0.9, (np.abs(u) - 1) * 0.009),
            y - (EYE.y - 0.004),
        )

    C((slit, np.array([0.015, -0.17, 2.484]), np.array([0.050, EYE.y, 2.504])), 0.0006)
    C(ell(EYE, (0.0152,) * 3), 0.0004)
    # the mouth: a cavity that is already there, open to the front, and the way down the throat
    A(ell((0, -0.040, 2.385), (0.046, 0.046, 0.046)), 0.014)
    for sh, k in MOUTH:
        C(sh, k)
    # skin shrunk to fine folds: up the forehead, round the mouth, beside the eyes
    d = lambda x, y, z: np.sqrt((x / 1.15) ** 2 + (z - 2.376) ** 2)
    f.disp(
        lambda x, y, z: 0.0011
        * np.sin(np.arctan2(z - 2.376, x) * 17 + 2.2 * np.sin(d(x, y, z) * 120))
        * sstep(0.026, 0.034, d(x, y, z))
        * (1 - sstep(0.044, 0.070, d(x, y, z)))
        * sstep(-0.085, -0.115, y)
    )
    f.disp(
        lambda x, y, z: 0.0017
        * np.sin(z * 330 + 14 * x + 30 * y * y + 3 * np.sin(x * 60))
        * sstep(0, 0.05, z - 2.530)
        * (1 - sstep(0, 0.05, z - 2.585))
        * sstep(-0.05, -0.09, y)
    )
    f.disp(
        lambda x, y, z: 0.0010
        * np.sin((z - 2.494) * 520 + 4 * np.sin(x * 150))
        * sstep(0.050, 0.058, x)
        * (1 - sstep(0.066, 0.074, x))
        * sstep(-0.070, -0.085, y)
        * (1 - sstep(2.515, 2.53, z))
        * sstep(2.470, 2.480, z)
    )
    f.disp(
        lambda x, y, z: 0.0012
        * np.sin(y * 190 + z * 60 + 3 * np.sin(z * 70))
        * sstep(2.330, 2.342, z)
        * (1 - sstep(2.42, 2.45, z))
        * sstep(-0.105, -0.080, y)
        * (1 - sstep(-0.045, -0.030, y))
        * (x > 0.02)
    )
    f.mirror()
    f.disp(rough)
    f.disp(
        lambda x, y, z: 0.0010 * np.sin(x * 133 + z * 47 + 3 * np.sin(z * 61)) * np.sin(z * 121 - y * 77) * sstep(2.29, 2.33, z)
    )
    lips = lambda P: (P[:, 1] < -0.098) & (np.abs(P[:, 0]) < 0.050) & (P[:, 2] > 2.330) & (P[:, 2] < 2.418)
    eyes = lambda P: (P[:, 1] < -0.100) & (P[:, 2] > 2.470) & (P[:, 2] < 2.518) & (np.abs(P[:, 0]) < 0.056)
    return f.mesh(
        "head",
        [
            (lambda P: P[:, 2] < Z0 + 0.004, 10**6),
            (lips, 2200),
            (eyes, 1600),
            (lambda P: P[:, 1] < -0.05, 2700),
            (lambda P: P[:, 2] > 2.36, 760),
            (None, 560),
        ],
        trim=lambda P: P[:, 2] < Z0,
    ).normals()


def neck_w(P):
    """Weights of the neck chain, the same function for both meshes: {bone: 0..1}, sums to 1."""
    x, y, z = P.T
    q = z - 0.9 * (np.minimum(y, 0.02) + 0.03) * sstep(2.30, 2.36, z)
    k = z - 0.3 * (y - 0.03)
    a = sstep(2.10, 2.185, k)
    b = sstep(2.225, 2.310, k)
    c = sstep(2.335, 2.410, q)
    return {"chest": 1 - a, "neck1": a * (1 - b), "neck2": b * (1 - c), "head": c}


G_ = lambda P, c, r: np.exp(
    -(((np.abs(P[:, 0]) - c[0]) / r[0]) ** 2 + ((P[:, 1] - c[1]) / r[1]) ** 2 + ((P[:, 2] - c[2]) / r[2]) ** 2)
)


def weigh(sk):
    P = sk.P.astype(float)
    x, y, z = P.T
    ax = np.abs(x)
    N = neck_w(P)
    names = list(N)
    W = np.stack([N[b] for b in names], 1)
    al = np.degrees(np.arctan2(-(z - PIV.z), -(y - PIV.y)))
    front = sstep(-0.095, -0.120, y)
    be = 13 - 10 * front
    a0 = 26 - 2.5 * front
    j = sstep(-1, 1, (al - a0) / be) * (1 - sstep(88, 118, al))
    names, W = carve(names, W, "jaw", j, ["head"])
    names, W = carve(names, W, "jaw", 0.55 * j * sstep(-0.045, -0.075, y), ["neck2"])
    W = sk.smooth(W, 26)
    le = np.sqrt((ax - EYE.x) ** 2 + (y - EYE.y) ** 2 + (z - EYE.z) ** 2)
    lid = sstep(0.0212, 0.0192, le) * (y < EYE.y + 0.001)
    up = z > EYE.z
    for s, m in (("l", x > 0), ("r", x < 0)):
        for nm, c, r, k in (
            ("cheek_", (0.0480, -0.088, 2.412), (0.016, 0.030, 0.026), 0.75),
            ("corner_", CORNER, (0.013, 0.020, 0.016), 0.90),
            ("brow_", (0.034, -0.138, 2.530), (0.024, 0.022, 0.014), 0.85),
        ):
            names, W = carve(names, W, nm + s, k * G_(P, c, r) * m)
        names, W = carve(names, W, "lidu_" + s, lid * up * m)
        names, W = carve(names, W, "lidd_" + s, lid * ~up * m)
        names, W = carve(names, W, "cord_" + s, 0.8 * G_(P, (0.038, -0.036, 2.305), (0.014, 0.022, 0.055)) * m)
    names, W = carve(names, W, "lip_up", 0.85 * G_(P, (0, -0.155, 2.402), (0.026, 0.024, 0.013)) * (z > 2.378))
    names, W = carve(names, W, "lip_lo", 0.85 * G_(P, (0, -0.153, 2.350), (0.026, 0.024, 0.013)) * (z < 2.374))
    names, W = carve(names, W, "throat", 0.7 * G_(P, (0, -0.055, 2.290), (0.016, 0.022, 0.030)))
    sk.set_w(names, W / W.sum(1, keepdims=True))
    return sk


def bones(r):
    r.bone("jaw", "head", PIV, (0, -0.140, 2.330)).bone("lip_lo", "jaw", (0, -0.150, 2.350), (0, -0.165, 2.350)).bone(
        "lip_up", "head", (0, -0.152, 2.402), (0, -0.167, 2.402)
    ).bone("throat", "neck2", (0, -0.045, 2.290), (0, -0.060, 2.290))
    for s, m in (("l", 1), ("r", -1)):
        q = lambda p: V((p[0] * m, p[1], p[2]))
        e = q(EYE)
        r.bone("corner_" + s, "head", q(CORNER), q(CORNER) + V((0, -0.02, 0))).bone(
            "cheek_" + s, "head", q((0.048, -0.088, 2.412)), q((0.048, -0.108, 2.412))
        ).bone("brow_" + s, "head", q((0.034, -0.138, 2.530)), q((0.034, -0.158, 2.530)))
        r.bone("eye_" + s, "head", e, e + V((0, -0.02, 0))).bone("lidu_" + s, "head", e, e + V((0, -0.019, 0.005))).bone(
            "lidd_" + s, "head", e, e + V((0, -0.019, -0.005))
        ).bone("cord_" + s, "neck2", q((0.038, -0.036, 2.305)), q((0.038, -0.056, 2.305)))


def gvert(o, table):
    for b, w in table.items():
        g = o.vertex_groups.new(name=b)
        for i, q in enumerate(w):
            if q > 0.001:
                g.add([i], float(q), "REPLACE")


def eyeballs():
    """Clouded, dry, with a small pupil that still finds you."""
    out = []
    n = 14
    ring_ = [(0.0013, 0.10), (0.0024, 0.30), (0.0044, 0.46), (0.0053, 0.20), (0.0070, 0.07), (0.0110, 0.05), (0.0140, 0.03)]
    for sg, s in ((1, "l"), (-1, "r")):
        vs = [(0, -ER * 1.02, 0)]
        c = [lin("050506")]
        fs = []
        for q, k in ring_:
            for i in range(n):
                a = 2 * math.pi * i / n
                vs.append((q * math.cos(a), -math.sqrt(max(ER * ER - q * q, 0)), q * math.sin(a)))
                c.append(np.array((0.95, 0.93, 0.86)) * k * (1 + 0.18 * math.sin(a * 5 + sg) * (q > 0.003)))
        for i in range(n):
            fs.append((0, 1 + i, 1 + (i + 1) % n))
        for k in range(len(ring_) - 1):
            for i in range(n):
                a, b = 1 + k * n + i, 1 + k * n + (i + 1) % n
                fs.append((a, a + n, b + n, b))
        o = mesh("eye", vs, fs, "ink", True)
        _out(o)
        o.data.transform(Matrix.Translation((EYE.x * sg, EYE.y, EYE.z)) @ Matrix.Rotation(math.radians(sg * 4), 4, "Z"))
        set_tint(o, np.array(c), "wetskin", True)
        gvert(o, {"eye_" + s: np.ones(len(vs))})
        out.append(o)
    return out


def _out(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y for f in bm.faces) * 1.0 > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


def teeth():
    """Long worn pegs with the gums gone, a few missing."""
    rnd = np.random.RandomState(5)
    out = []
    for upper in (1, 0):
        vs, fs, c, n = [], [], [], 6
        X, Yb = (0.0285, 0.0390) if upper else (0.0262, 0.0365)
        for i, a in enumerate(np.linspace(-72, 72, 13 if upper else 12)):
            if (upper and i in (3, 11)) or (not upper and i in (8,)):
                continue
            a = math.radians(a + rnd.uniform(-2, 2))
            b = V((X * math.sin(a), -0.1080 - Yb * math.cos(a), 2.3965 if upper else 2.3545))
            o_ = V((math.sin(a), -math.cos(a), 0))
            t = V((math.cos(a), math.sin(a), 0))
            L = rnd.uniform(0.0120, 0.0165) * (1.12 if abs(abs(a) - 0.62) < 0.14 else 1) * (1 if upper else 0.88)
            d = V((rnd.uniform(-0.14, 0.14), rnd.uniform(-0.10, 0.10), -1 if upper else 1)).normalized()
            w = rnd.uniform(0.0030, 0.0038)
            base = len(vs)
            dk = rnd.uniform(0.7, 1.1)
            for k, (h, sx, sy, sh) in enumerate(
                (
                    (-0.25, 0.72, 0.9, 0.10),
                    (0.10, 0.82, 1.0, 0.35),
                    (0.55, 1.05, 0.82, 0.85),
                    (0.93, 0.95, 0.50, 1.0),
                    (1.0, 0.70, 0.32, 0.72),
                )
            ):
                for q in range(n):
                    g = 2 * math.pi * (q + 0.5) / n
                    vs.append(tuple(b + d * (L * h) + t * (w * sx * math.cos(g)) + o_ * (w * 0.85 * sy * math.sin(g))))
                    c.append(lin("A89A7C") * sh * dk * (1.5))
            for k in range(4):
                for q in range(n):
                    a_, b_ = base + k * n + q, base + k * n + (q + 1) % n
                    fs.append((a_, b_, b_ + n, a_ + n))
            fs.append(tuple(base + 4 * n + q for q in range(n)))
        o = mesh("teeth", vs, fs, "ink", True)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        set_tint(o, np.array(c), "wetskin", True)
        gvert(o, {"head" if upper else "jaw": np.ones(len(vs))})
        out.append(o)
    return out


def strings():
    """Skin that still spans the mouth; it is drawn out thin when the jaw drops."""
    vs, fs, up, c = [], [], [], []
    n = 6
    R = 9
    for x0, x1, r, yb in (
        (-0.0275, -0.0215, 0.0024, 0.010),
        (-0.0170, -0.0185, 0.0016, 0.002),
        (-0.0065, -0.0030, 0.0026, 0.000),
        (0.0040, 0.0105, 0.0015, 0.000),
        (0.0200, 0.0165, 0.0027, 0.004),
        (0.0290, 0.0270, 0.0018, 0.012),
    ):
        a, b = V((x0, -0.1555 + yb + x0 * x0 * 9, 2.4005)), V((x1, -0.1540 + yb + x1 * x1 * 9, 2.3500))
        q = len(vs)
        for k in range(R):
            t = k / (R - 1)
            e = (2 * t - 1) ** 2
            m = a.lerp(b, t) + V((0, -0.0030 * (1 - e) * math.sin(x0 * 400), 0))
            rx = r * (0.42 + 2.3 * e**2)
            ry = r * (0.40 + 0.55 * e)
            for i in range(n):
                g = 2 * math.pi * i / n
                vs.append((m.x + rx * math.cos(g), m.y + ry * math.sin(g), m.z))
                up.append(1 - float(sstep(0.04, 0.96, t)))
                c.append(lin("6E665C") * (0.55 + 0.75 * e))
        for k in range(R - 1):
            for i in range(n):
                a_, b_ = q + k * n + i, q + k * n + (i + 1) % n
                fs.append((a_, b_, b_ + n, a_ + n))
    o = mesh("strings", vs, fs, "walker", True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    set_tint(o, np.array(c), "wetskin")
    up = np.array(up)
    gvert(o, {"head": up, "jaw": 1 - up})
    return o


def colour(P, N, c, mott):
    """Paint the face over the body colour c: pale dry skin on the bone, dark in every hollow."""
    ax = np.abs(P[:, 0])
    y, z = P[:, 1], P[:, 2]
    g = lambda q, r: G_(P, q, r)
    face = sstep(2.285, 2.345, z - 0.35 * (y + 0.09))
    PALE, UMBER, PIT, RAW = lin("8F8A82"), lin("322C29"), lin("050506"), lin("2B1614")
    s = blend(np.repeat(UMBER[None], len(P), 0), PALE, 0.25 + 0.75 * mott)
    c = blend(c, s, face)
    bone = np.maximum.reduce(
        [
            g((0.052, -0.112, 2.466), (0.020, 0.03, 0.010)),
            g((0.030, -0.142, 2.532), (0.026, 0.02, 0.010)),
            g((0, -0.158, 2.475), (0.007, 0.02, 0.026)),
            0.8 * g((0, -0.150, 2.308), (0.024, 0.02, 0.012)),
            0.7 * g((0.044, -0.070, 2.336), (0.012, 0.04, 0.012)),
            0.6 * sstep(2.56, 2.62, z),
        ]
    )
    c = blend(c, lin("B4ADA0"), 0.60 * bone)
    hol = np.maximum.reduce(
        [
            0.75 * g((0.060, -0.078, 2.404), (0.014, 0.032, 0.032)),
            0.92 * g((0.033, -0.132, 2.494), (0.021, 0.016, 0.018)),
            0.5 * g((0.074, -0.084, 2.52), (0.012, 0.03, 0.03)),
            0.9 * g((0.0060, -0.150, 2.445), (0.0062, 0.02, 0.0125)),
            0.6 * g((0, -0.13, 2.327), (0.03, 0.02, 0.007)),
        ]
    )
    c = blend(c, lin("17120F"), hol)
    r = np.sqrt((ax / 0.0375) ** 2 + ((z - 2.376) / 0.0205) ** 2)
    lip = np.exp(-(((r - 1.12) / 0.30) ** 2)) * (y < -0.095)
    c = blend(c, RAW, 0.78 * lip)
    deep = np.minimum.reduce([sh[0](P[:, 0], y, z) for sh, _ in MOUTH])
    c = blend(
        c, blend(np.repeat(PIT[None], len(P), 0), RAW, 0.8 * sstep(-0.095, -0.150, y)), sstep(0.0085, 0.0055, deep) * (y > -0.152)
    )
    le = np.sqrt((ax - EYE.x) ** 2 + (y - EYE.y) ** 2 + (z - EYE.z) ** 2)
    lid = sstep(0.0205, 0.0190, le) * (y < EYE.y)
    c = blend(c, lin("5A4C44"), 0.7 * lid)
    return np.where(((le < 0.0168) & (y < -0.10))[:, None], PIT, c)


# ------------------------------------------------------------------ performance
def face(p, jaw=0.17, side=0, snarl=0, lid=0, blink=0, eye=(0, 0), brow=0, strain=0, gulp=0, pull=0, skew=0):
    """jaw 0 shut .. 1 far too wide; snarl lifts the lips off the teeth; lid 0 a slit .. 1 staring; eye = (left, down) degrees; brow + up; strain: cords of the neck; pull: cheeks drawn back; skew: one side of the mouth hangs lower."""
    j = max(-0.04, jaw)
    p.r("jaw", x=-5.5 + 36 * j, y=3.0 * skew, z=2.5 * side).move(
        "jaw", x=0.004 * side, y=0.006 * j * j, z=-0.044 * max(0, j) ** 1.6
    )
    p.move("lip_up", z=0.0100 * snarl + 0.0050 * max(0, j - 0.3), y=0.0020 * snarl).move(
        "lip_lo", z=-0.0070 * snarl - 0.0030 * j, y=0.002 * snarl
    ).move("throat", y=-0.0050 * strain, z=0.0140 * gulp - 0.006 * j)
    for s, m in (("l", 1), ("r", -1)):
        k = m * skew
        p.move(
            "corner_" + s,
            x=m * (0.0060 * pull - 0.0085 * max(0, j - 0.25)),
            y=0.0090 * pull + 0.0060 * j,
            z=-0.024 * max(0, j) ** 1.2 + 0.0050 * pull + 0.004 * k - 0.0 + 0.0040 * snarl,
        )
        p.move(
            "cheek_" + s,
            x=-m * (0.0090 * max(0, j) + 0.003 * pull),
            y=0.0030 * j + 0.004 * pull,
            z=-0.010 * j + 0.0050 * snarl + 0.0040 * pull,
        )
        p.move("brow_" + s, z=0.0080 * brow + 0.0015 * k, y=-0.0015 * abs(brow), x=-m * 0.0030 * max(0, -brow))
        p.r("eye_" + s, x=eye[1], z=eye[0])
        p.r("lidu_" + s, x=-24 * lid + 13 * blink + 0.45 * eye[1]).r("lidd_" + s, x=13 * lid - 11 * blink)
        p.move("cord_" + s, x=m * 0.0085 * strain, y=-0.0100 * strain)
    return p
