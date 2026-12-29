"""The Archivist, 3.1 m: Dr. Vorne's tired face, two and a half times too big, on a body of file drawers, folders, ledgers and paper strips.
Front -Y. Clips: sit (loop 4 s, at a desk 0.95 high whose near edge stands at y = -0.45), rise (2.2 s, from sit to stand), stand (loop 4 s), walk (loop 1.2 s, 1.5 m), point (1.2 s, ends with the arm held out),
roar (1.6 s, all drawers fly open, paper tape shoots out of the mouth, ends as stand begins), take (1.2 s, made for a viewer 1.6 m in front, eyes at 1.62 m)."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _monsterkit import *
import _people as Q, _head as H

start()
mat("brow_hair", "4A372C", "matte")
mat("lash", "17100E", "matte")
mat("nail", "C99A88", "gloss")
rnd = np.random.RandomState(12)
mx = lambda v: V((-v[0], v[1], v[2]))
K = 2.45
E0 = V((0, -0.500, 2.735))
hp = lambda x, y, z: V((x, y, z)) * K + E0
SH, EB, WR = V((0.500, 0.030, 2.300)), V((0.720, 0.130, 1.640)), V((0.740, -0.170, 1.040))
HD = (WR - EB).normalized()
HIP, KNEE, ANK, BALL, TOE = (
    V((0.200, 0.100, 1.240)),
    V((0.245, -0.045, 0.745)),
    V((0.245, 0.075, 0.200)),
    V((0.250, -0.225, 0.030)),
    V((0.250, -0.265, 0.030)),
)
PAPER = [lin(h) for h in ("CDC3A8", "BBAF90", "D6CFBC", "C5BA9C", "AA9E82")]
FOLD = [lin(h) for h in ("A8936C", "9A865F", "B5A27C", "7F8A8E", "977F78", "868A76")]
STEEL, STEEL2, RUST, DARK, INK = lin("666C5E"), lin("575D52"), lin("5C3B27"), lin("14110D"), lin("1A1816")
pick = lambda L: L[rnd.randint(len(L))]


class Parts:
    """Flat pieces (boxes, sheets, ribbons) collected in one mesh; every piece hangs on one bone, or on what bone(p) says."""

    def __init__(s):
        s.v, s.f, s.c, s.w = [], [], [], []

    def raw(s, vs, fs, col, bone):
        q = len(s.v)
        s.v += [tuple(p) for p in vs]
        s.f += [tuple(q + i for i in f) for f in fs]
        s.c += list(col) if np.ndim(col) == 2 else [col] * len(vs)
        b = bone(V(vs[0])) if callable(bone) else bone
        s.w += [b if isinstance(b, dict) else {b: 1.0}] * len(vs) if not isinstance(b, list) else b

    def box(s, M, half, col, bone, ends=None):
        """M: 4x4; half sizes; ends: colour of the narrow sides (cut paper)."""
        M = Matrix(M)
        a, b, c = half
        P = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        F_ = [([(x, y, 1) for x, y in P], col), ([(x, y, -1) for x, y in P[::-1]], col)]
        for i in range(4):
            p, q = P[i], P[(i + 1) % 4]
            F_.append(([(*p, -1), (*q, -1), (*q, 1), (*p, 1)], col if ends is None else ends))
        for f, k in F_:
            s.raw([M @ V((x * a, y * b, z * c)) for x, y, z in f], [(0, 1, 2, 3)], np.array(k) * rnd.uniform(0.94, 1.05), bone)

    def sheet(s, o, down, n, w, h, col, bone, lift=0.10, curl=0.12, lines=0, turn=0.0):
        """A paper that is held at its upper edge o and lies along `down`; its lower end stands off."""
        n = V(n).normalized()
        d = V(down)
        d = (d - n * d.dot(n)).normalized()
        d = Matrix.Rotation(turn, 3, n) @ d
        sd = d.cross(n)
        R = []
        q = V(o) - d * h * 0.12
        a = lift * 0.3
        for j in range(3):
            R.append((q, n))
            dd = d * math.cos(a) + n * math.sin(a)
            q = q + dd * h * 0.5
            a += curl * (1 + j)
        P = [c + sd * x * w * 0.5 + n * e for e in (0, -0.0022) for (c, _) in R for x in (-1, 1)]
        c0 = np.array(col)
        C = [np.clip(c0 * rnd.uniform(0.9, 1.06) * (1 if j < 2 else 0.80), 0, 1) for j in range(3) for _ in (0, 1)]
        fr = [(0, 1, 3, 2), (2, 3, 5, 4)]
        m = (P[1] - P[0]).cross(P[2] - P[0]).dot(n) > 0
        fr = [f if m else f[::-1] for f in fr]
        s.raw(P, fr + [tuple(6 + i for i in f[::-1]) for f in fr], np.array(C + [x * 0.55 for x in C]), bone)
        for i in range(lines):
            u = 0.22 + i * (0.60 / max(1, lines))
            j = 0 if u < 0.5 else 1
            g = (u - 0.5 * j) * 2
            c_ = P[2 * j].lerp(P[2 * j + 2], g) + (P[2 * j + 1] - P[2 * j]) * 0.5
            e = (P[2 * j + 2] - P[2 * j]).normalized() * h * 0.012
            up = e.cross(sd).normalized()
            up = up if up.dot(n) > 0 else -up
            L = w * 0.36 * rnd.uniform(0.55, 1)
            x0 = -(w * 0.36 - L)
            q4 = [
                c_ + sd * (x0 - L) - e + up * 0.0022,
                c_ + sd * (x0 + L) - e + up * 0.0022,
                c_ + sd * (x0 + L) + e + up * 0.0022,
                c_ + sd * (x0 - L) + e + up * 0.0022,
            ]
            f = (0, 1, 2, 3) if (q4[1] - q4[0]).cross(q4[2] - q4[0]).dot(n) > 0 else (3, 2, 1, 0)
            s.raw(q4, [f], INK * 1.6, bone)

    def ribbon(s, P, w, col, W, side=(1, 0, 0), punched=False):
        """A strip of paper seen from both sides; W: weights per point."""
        n = len(P)
        vs, C, ww = [], [], []
        for e in (0, 1):
            for j, p in enumerate(P):
                d = (V(P[min(j + 1, n - 1)]) - V(P[max(j - 1, 0)])).normalized()
                sd = V(side)
                sd = (sd - d * sd.dot(d)).normalized()
                sd = Matrix.Rotation(0.9 * math.sin(j * 1.1 + len(s.v)), 3, d) @ sd
                nn = d.cross(sd)
                for x in (-1, 1):
                    vs.append(V(p) + sd * x * w * 0.5 + nn * (-0.0009 if e else 0.0009))
                    C.append(np.clip(np.array(col) * (1.05 - 0.35 * (j / (n - 1)) ** 3) * (0.72 if e else 1), 0, 1))
                    ww.append(W[j])
        q = 2 * n
        fr = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n - 1)]
        d = V(P[1]) - V(P[0])
        fr = [f if (vs[1] - vs[0]).cross(vs[2] - vs[0]).dot(vs[0] - vs[q]) > 0 else f[::-1] for f in fr]
        s.raw(vs, fr + [tuple(q + i for i in f[::-1]) for f in fr], np.array(C), [w_ for w_ in ww])

    def mesh(s, name, tex, kind="cloth"):
        o = mesh(name, s.v, s.f, "walker", True)
        W = {}
        for i, w in enumerate(s.w):
            for b, x in w.items():
                W.setdefault(b, np.zeros(len(s.v)))[i] = x
        groups(o, W)
        tintx(o, np.array(s.c), tex, kind)
        print("PARTS", name, tris(o))
        return o


PA, ME = Parts(), Parts()
DR = []
at = lambda p, R=None: Matrix.Translation(p) @ (R.to_4x4() if R is not None else Matrix.Identity(4))


# ---------------------------------------------------------------- three steel cabinets, one on the other
def cabinet(c, half, tilt, rows, cols, bone):
    R = eul(tilt, 0, 0)
    c = V(c)
    a, b, h = half
    w = lambda x, y, z: c + R @ V((x, y, z))
    X_ = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    ed = lambda z: blend(np.repeat(STEEL[None], 4, 0), RUST, np.array([0.2, 0.2, 0.2, 0.2]) + rnd.uniform(0, 0.5, 4))
    faces = [
        [(-a, b, -h), (-a, -b, -h), (-a, -b, h), (-a, b, h)],
        [(a, -b, -h), (a, b, -h), (a, b, h), (a, -b, h)],
        [(a, b, -h), (-a, b, -h), (-a, b, h), (a, b, h)],
        [(-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)],
        [(-a, b, -h), (a, b, -h), (a, -b, -h), (-a, -b, -h)],
    ]
    for f in faces:
        ME.raw([w(*p) for p in f], [(0, 1, 2, 3)], ed(0), bone)
    i_ = 0.012
    D_ = b * 1.55
    n = [
        [(-a + i_, -b, -h + i_), (-a + i_, -b + D_, -h + i_), (-a + i_, -b + D_, h - i_), (-a + i_, -b, h - i_)],
        [(a - i_, -b + D_, -h + i_), (a - i_, -b, -h + i_), (a - i_, -b, h - i_), (a - i_, -b + D_, h - i_)],
        [(-a + i_, -b + D_, -h + i_), (a - i_, -b + D_, -h + i_), (a - i_, -b + D_, h - i_), (-a + i_, -b + D_, h - i_)],
        [(-a, -b + D_, h - i_), (a, -b + D_, h - i_), (a, -b, h - i_), (-a, -b, h - i_)],
        [(-a, -b, -h + i_), (a, -b, -h + i_), (a, -b + D_, -h + i_), (-a, -b + D_, -h + i_)],
    ]
    for f in n:
        ME.raw([w(*p) for p in f], [(0, 1, 2, 3)], DARK, bone)
    for x in np.linspace(-a, a, cols + 1):
        ME.box(
            at(w(x * (1 - 0.012 / a), -b + 0.004, 0), R), (0.012, 0.012, h), blend(STEEL2[None], RUST, np.array([0.35]))[0], bone
        )
    for z in np.linspace(-h, h, rows + 1):
        ME.box(
            at(w(0, -b + 0.006, z * (1 - 0.010 / h)), R), (a, 0.012, 0.010), blend(STEEL2[None], RUST, np.array([0.25]))[0], bone
        )
    for i in range(cols):
        for j in range(rows):
            nm = f"drawer{len(DR)}"
            hw, hh = a / cols - 0.016, h / rows - 0.014
            o = w(-a + (2 * i + 1) * a / cols, -b, -h + (2 * j + 1) * h / rows)
            DR.append((nm, bone, o, R @ V((0, -1, 0)), min(0.36, b * 1.5)))
            t = R @ eul(0, rnd.uniform(-1.6, 1.6), rnd.uniform(-2, 2))
            g = lambda x, y, z: o + t @ V((x, y, z))
            L = DR[-1][4]
            nx, nz = 5, 4
            dent = rnd.uniform(-0.7, 0.7, 2)
            vs, C = [], []  # the front: beaten steel, rust at the rim
            for q in range(nz):
                for p in range(nx):
                    u, v = 2 * p / (nx - 1) - 1, 2 * q / (nz - 1) - 1
                    vs.append(
                        g(u * hw, -0.016 + 0.014 * math.exp(-(((u - dent[0]) / 0.45) ** 2 + ((v - dent[1]) / 0.6) ** 2)), v * hh)
                    )
                    e = max(abs(u), abs(v)) > 0.99
                    C.append(
                        blend(STEEL[None], RUST, np.array([0.55 * rnd.rand() * (1.3 if e else 0.35)]))[0] * rnd.uniform(0.85, 1.1)
                    )
            ME.raw(
                vs,
                [
                    (q * nx + p, q * nx + p + 1, (q + 1) * nx + p + 1, (q + 1) * nx + p)
                    for q in range(nz - 1)
                    for p in range(nx - 1)
                ],
                np.array(C),
                nm,
            )
            rim = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            for k in range(4):
                (x0, z0), (x1, z1) = rim[k], rim[(k + 1) % 4]
                ME.raw(
                    [
                        g(x1 * hw, -0.016, z1 * hh),
                        g(x0 * hw, -0.016, z0 * hh),
                        g(x0 * hw, 0.004, z0 * hh),
                        g(x1 * hw, 0.004, z1 * hh),
                    ],
                    [(3, 2, 1, 0)],
                    STEEL2,
                    nm,
                )
            ME.box(at(g(0, -0.030, hh * 0.10), t), (hw * 0.42, 0.014, 0.010), STEEL2 * 1.25, nm)
            ME.box(at(g(0, -0.022, hh * 0.10 - 0.012), t), (hw * 0.42, 0.006, 0.014), DARK, nm)  # cup handle
            ME.box(at(g(0, -0.020, hh * 0.58), t), (hw * 0.46, 0.004, hh * 0.22), STEEL2 * 1.2, nm)
            PA.raw(
                [g(x * hw * 0.40, -0.0252, hh * 0.58 + z * hh * 0.16) for x, z in rim],
                [(0, 1, 2, 3)],
                PAPER[2] * rnd.uniform(0.8, 1.05),
                nm,
            )
            PA.raw([g((x * 0.6 - 0.1) * hw * 0.40, -0.0262, hh * 0.58 + z * hh * 0.030) for x, z in rim], [(0, 1, 2, 3)], INK, nm)
            for x in (-1, 1):
                ME.box(
                    at(g(x * (hw - 0.012), L * 0.5, -hh * 0.28), t), (0.004, L * 0.5, hh * 0.52), STEEL2 * 0.8, nm
                )  # the tray behind it
            ME.box(at(g(0, L * 0.5, -hh * 0.80), t), (hw - 0.012, L * 0.5, 0.004), STEEL2 * 0.7, nm)
            for k in range(5):  # full of folders, with tabs
                y = 0.025 + k * (L - 0.04) / 5
                tl = eul(rnd.uniform(-9, 16), 0, rnd.uniform(-2, 2))
                top_ = hh * rnd.uniform(0.70, 0.92)
                M_ = at(g(0, y, -hh * 0.78), t @ tl)
                hz = (top_ + hh * 0.78) / 2
                col = pick(FOLD) if k % 2 else pick(PAPER)
                PA.box(M_ @ Matrix.Translation((0, 0, hz)), (hw - 0.022, 0.006 if k % 2 else 0.016, hz), col, nm, PAPER[2])
                if k % 2:
                    PA.box(
                        M_ @ Matrix.Translation(((k - 2) * hw * 0.30, 0, 2 * hz + 0.006)),
                        (hw * 0.16, 0.0030, 0.010),
                        PAPER[2],
                        nm,
                    )


cabinet((0, 0.110, 1.300), (0.300, 0.200, 0.150), -3, 1, 2, "hips")
cabinet((0, 0.160, 1.690), (0.335, 0.230, 0.185), -5, 2, 2, "spine")
cabinet((0, 0.080, 2.160), (0.430, 0.260, 0.225), 13, 2, 3, "chest")


def pile(c, half, n, bone, dz=0.012, R=None, wild=5):
    for i in range(n):
        f = i % 3
        PA.box(
            at(
                V(c) + V((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), (i - (n - 1) / 2) * dz * 2)),
                (R or eul()) @ eul(rnd.uniform(-2, 2), rnd.uniform(-2.5, 2.5), rnd.uniform(-wild, wild)),
            ),
            (half[0] * rnd.uniform(0.86, 1.05), half[1] * rnd.uniform(0.86, 1.05), dz * 0.95),
            pick(FOLD) if f else pick(PAPER),
            bone,
            PAPER[2],
        )


pile((0, 0.125, 1.478), (0.300, 0.215, 0), 2, {"hips": 0.5, "spine": 0.5})
pile((0, 0.125, 1.902), (0.345, 0.235, 0), 3, {"spine": 0.5, "chest": 0.5}, R=eul(4))
pile((0, 0.110, 1.135), (0.255, 0.170, 0), 2, "hips")
# ---------------------------------------------------------------- the mound of paper on his shoulders, neck, arms, legs
f = Field((-0.72, -0.62, 2.10), (0.72, 0.62, 3.12), 0.013)
f.add(ell((0, 0.130, 2.500), (0.430, 0.300, 0.300)))
f.add(ell((0, 0.200, 2.700), (0.290, 0.240, 0.260)), 0.10)
f.add(ell((0.430, 0.040, 2.330), (0.170, 0.165, 0.150)), 0.10, both=True)
f.cut(rbox((0, -0.36, 2.3), (0.8, 0.20, 0.12)), 0.03)
f.disp(lambda x, y, z: -0.010 * rough(x * 0.35, y * 0.35, z * 0.35, 1.0, 3))
mound = f.mesh("mound", 480)
f = Field((-0.24, -0.72, 2.18), (0.24, 0.22, 2.86), 0.0085)
f.add(
    limb(
        [
            (0, 0.100, 2.440, 0.190, 0.170),
            (0, -0.100, 2.500, 0.160, 0.150),
            (0, -0.260, 2.515, 0.132, 0.125),
            (0, -0.350, 2.520, 0.100, 0.100),
        ]
    )
)
f.disp(lambda x, y, z: -0.007 * np.sin((y * 0.9 - z * 0.3 + 0.10 * np.sin(np.arctan2(x, z - 2.51) * 2)) * 2 * np.pi / 0.052))
neck = f.mesh("neckroll", 420)


def bundle(name, P, tri, k=0.0, wrap=0.075):
    """A limb of tightly rolled and tied paper."""
    q = np.array([p[:4] for p in P])
    m = q[:, 3].max() + 0.03
    g = Field(q[:, :3].min(0) - m, q[:, :3].max(0) + m, 0.0088)
    g.add(limb(P, n=5))
    S = spline(P, 6)

    def tied(x, y, z):
        d = np.full(np.broadcast_shapes(x.shape, y.shape, z.shape), 9.0, F)
        s_ = np.zeros_like(d)
        L = 0
        for A, B in zip(S[:-1], S[1:]):
            e = B[:3] - A[:3]
            l = np.linalg.norm(e)
            t = np.clip(((x - A[0]) * e[0] + (y - A[1]) * e[1] + (z - A[2]) * e[2]) / (l * l), 0, 1)
            r_ = (x - A[0] - t * e[0]) ** 2 + (y - A[1] - t * e[1]) ** 2 + (z - A[2] - t * e[2]) ** 2
            u = r_ < d
            d = np.where(u, r_, d)
            s_ = np.where(u, L + t * l, s_)
            L += l
        return 0.012 * np.exp(-(((((s_ + 0.02) % (wrap * 2.6)) - wrap) / 0.012) ** 2)) - 0.004 * np.sin(
            s_ * 2 * np.pi / 0.031 + x * 20
        )

    g.disp(tied)
    return g.mesh(name, tri)


ARM = [
    (*(SH + V((-0.06, 0, 0.03))), 0.120),
    (*SH.lerp(EB, 0.12), 0.118),
    (*SH.lerp(EB, 0.5), 0.092),
    (*EB, 0.080),
    (*EB.lerp(WR, 0.3), 0.088),
    (*EB.lerp(WR, 0.7), 0.068),
    (*WR, 0.052),
]
arm = bundle("arm_l", ARM, 620)
LEG = [
    (*(HIP + V((0, 0, 0.05))), 0.130),
    (*HIP.lerp(KNEE, 0.5), 0.130),
    (*KNEE, 0.110),
    (*KNEE.lerp(ANK, 0.4), 0.112),
    (*KNEE.lerp(ANK, 0.8), 0.092),
    (*ANK, 0.086),
    (*(ANK - V((0, 0, 0.08))), 0.084),
]
leg = bundle("leg_l", LEG, 440, wrap=0.09)
hs, J, FR = hand(
    WR,
    HD,
    (-0.10, -1, 0.45),
    L=0.500,
    palm=0.240,
    width=0.205,
    flen=(0.44, 0.48, 0.45, 0.36),
    r=0.0215,
    bony=0.75,
    curl=10,
    splay=(5, 1, -3, -9),
    thick=0.86,
    tipr=0.60,
)
h = Field(WR + V((-0.36, -0.56, -0.62)), WR + V((0.36, 0.28, 0.22)), 0.0062)
h.add(hs[-3:], 0.026)
h.add([s for i, s in enumerate(hs[:-3]) if i % 2], 0.020)
h.add([s for i, s in enumerate(hs[:-3]) if not i % 2], 0.006)
h.add(limb([(*WR, 0.056, 0.048), (*(WR - HD * 0.08), 0.058, 0.052)], n=3), 0.02)
h.disp(lambda x, y, z: -0.0024 * np.sin((z * 0.8 + y * 0.6 + x * 0.3) * 2 * np.pi / 0.026 + 3 * np.sin(x * 25)))
hl = h.mesh("hand_l", 1000).normals()
for s, m in (("l", V), ("r", mx)):  # his feet are ledgers
    b = "foot_" + s
    c = m((0.250, -0.060, 0))
    r_ = eul(0, 0, -6 if s == "l" else 5)
    for z, hx, hy, hz, dy, tw, col in (
        (0.040, 0.120, 0.205, 0.038, 0, 0, FOLD[1] * 0.5),
        (0.108, 0.112, 0.180, 0.028, 0.010, 7, lin("4E3430")),
        (0.162, 0.100, 0.150, 0.024, 0.035, -9, FOLD[3] * 0.7),
    ):
        M_ = at(c + V((0, dy, z)), r_ @ eul(0, 0, tw))
        PA.box(M_, (hx - 0.008, hy - 0.008, hz - 0.006), PAPER[1], b, PAPER[1] * 0.9)
        for g in (1, -1):
            ME.box(M_ @ Matrix.Translation((0, 0, g * (hz - 0.004))), (hx, hy, 0.005), col, b)
        ME.box(M_ @ Matrix.Translation((hx - 0.003, 0, 0)), (0.006, hy, hz), col, b)


# ---------------------------------------------------------------- skin of papers: they lie over each other like feathers
def near_bone(A, B, a, b, c=None):
    """Which of two bones a paper on a limb belongs to; soft at the joint."""
    return lambda p: {b: 1.0} if (p - A).dot((B - A).normalized()) > 0 else {a: 1.0}


def feathers(o, pts, down, bone, w, h_, lines=0.35, lift=0.16, cols=None):
    T = tree(o)
    for p in pts:
        l, n, _, _ = T.find_nearest(V(p))
        if n.dot(V(p) - l) < 0 and (V(p) - l).length > 0.002:
            n = n
        k = rnd.uniform(0.75, 1.2)
        PA.sheet(
            l + n * 0.006,
            down(l) if callable(down) else down,
            n,
            w * k * rnd.uniform(0.8, 1.15),
            h_ * k,
            pick(cols or PAPER + PAPER + PAPER + FOLD),
            bone,
            lift * rnd.uniform(0.5, 1.6),
            rnd.uniform(0.02, 0.28),
            int(rnd.randint(3, 6)) if rnd.rand() < lines else 0,
            rnd.normal(0, 0.22),
        )


pm = []
for i in range(300):
    a = i * 2.39996
    z = 1 - 2 * (i + 0.5) / 300
    q = math.sqrt(1 - z * z)
    d = V((q * math.cos(a), q * math.sin(a), z))
    p = V((0, 0.15, 2.52)) + V((d.x * 0.55, d.y * 0.38, d.z * 0.44))
    if d.z < -0.42 or (d.y < -0.35 and abs(d.x) < 0.55):
        continue
    pm.append(p)
pm.sort(key=lambda p: p.z)
feathers(
    mound.o,
    pm,
    lambda l: V((l.x * 0.7, (l.y - 0.12) * 0.9, -1.0)),
    lambda p: ({"chest": 1.0} if abs(p.x) < 0.36 else {"clavicle_" + ("l" if p.x > 0 else "r"): 0.75, "chest": 0.25}),
    0.172,
    0.225,
    0.45,
    0.20,
)


def along(P, n, turns=2.39996, t0=0.03, t1=0.97):
    S = spline(P, 8)
    o = []
    for i in range(n):
        t = t0 + (t1 - t0) * (1 - (i + 0.5) / n)
        x = t * (len(S) - 1)
        j = min(int(x), len(S) - 2)
        c = S[j] + (S[j + 1] - S[j]) * (x - j)
        d = V(S[j + 1][:3] - S[j][:3]).normalized()
        a = i * turns
        u = d.orthogonal().normalized()
        e = u * math.cos(a) + d.cross(u) * math.sin(a)
        o.append(V(c[:3]) + e * c[3] * 1.3)
    return o


for s, m in (("l", V), ("r", mx)):
    M0 = PA
    o = arm.o if s == "l" else mirrored(arm.o, "tmpa")
    q = leg.o if s == "l" else mirrored(leg.o, "tmpl")
    A_, B_ = m(EB), m(WR)
    feathers(
        o,
        [m(p) for p in along(ARM, 44)],
        lambda l: (B_ - A_) if (l - A_).dot(B_ - A_) > 0 else (A_ - m(SH)),
        near_bone(A_, B_, "upperarm_" + s, "forearm_" + s),
        0.115,
        0.170,
        0.30,
        0.14,
    )
    feathers(
        q,
        [m(p) for p in along(LEG, 27, t1=0.86)],
        (0, 0, -1),
        near_bone(m(KNEE), m(ANK), "thigh_" + s, "shin_" + s),
        0.150,
        0.190,
        0.25,
        0.12,
    )
    if s == "r":
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.objects.remove(q, do_unlink=True)
feathers(
    neck.o,
    [
        V((0.17 * math.cos(a), y, 2.50 + 0.16 * math.sin(a)))
        for y in (-0.33, -0.22, -0.10)
        for a in np.linspace(0.5, math.pi - 0.5, 5)
    ]
    + [V((0.15 * math.cos(a), y, 2.50 + 0.15 * math.sin(a))) for y in (-0.30, -0.16) for a in (3.6, 4.2, 5.2, 5.8)],
    (0, 0.55, -1),
    lambda p: {"neck": 1.0},
    0.125,
    0.150,
    0.3,
    0.10,
)
for x in (-1, 1):
    PA.sheet(
        V((x * 0.085, -0.415, 2.455)),
        (x * 0.55, -0.35, -1),
        (x * 0.35, -1, 0.25),
        0.150,
        0.230,
        PAPER[2] * 1.15,
        {"neck": 1.0},
        0.05,
        0.05,
        0,
        x * 0.15,
    )  # the points of a shirt collar
# ---------------------------------------------------------------- strips
SK = [(math.radians(a), r_) for a, r_ in ((-90, 0), (-50, 0), (-12, 0), (25, 0), (65, 0), (115, 0), (155, 0), (192, 0), (230, 0))]
NS_ = len(SK)
hipP = lambda a, k=1.0: V(
    (0.315 * k * max(-1, min(1, 1.35 * math.cos(a))), 0.110 + 0.215 * k * max(-1, min(1, 1.35 * math.sin(a))), 1.165)
)
SZ = (1.165, 0.930, 0.620)


def hang(P, chainz, names):
    return [dict(zip(names, w)) for w in np.array(chain(np.array([p.z for p in P]), chainz)).T]


for i in range(42):
    a = 2 * math.pi * (i + rnd.uniform(-0.3, 0.3)) / 42
    L = rnd.uniform(0.26, 0.56)
    p = hipP(a, rnd.uniform(0.96, 1.06))
    k = int(np.argmin([abs((a - b + math.pi) % (2 * math.pi) - math.pi) for b, _ in SK]))
    P = [p + V((0.030 * math.sin(j * 1.3 + i) * j / 6, 0.030 * math.cos(j * 1.1 + i * 2) * j / 6, -L * j / 6)) for j in range(7)]
    PA.ribbon(
        P, rnd.uniform(0.022, 0.060), pick(PAPER), hang(P, SZ, (f"strip{k}a", f"strip{k}b")), (-math.sin(a), math.cos(a), 0)
    )
for s, m in (("l", V), ("r", mx)):
    for i in range(11):
        t = rnd.uniform(0.02, 0.85)
        up = i % 2
        p = m((SH.lerp(EB, 0.35 + 0.6 * t) if up else EB.lerp(WR, t))) - V((0, 0, 0.06))
        L = rnd.uniform(0.18, 0.42)
        P = [p + V((0.02 * math.sin(j + i), 0.02 * math.cos(j * 1.3 + i), -L * j / 5)) for j in range(6)]
        PA.ribbon(P, rnd.uniform(0.020, 0.045), pick(PAPER), [{("astrip_" if up else "fstrip_") + s: 1.0}] * 6, (0, 1, 0))
for x, z, b in (
    (-0.16, 1.80, "spine"),
    (0.12, 1.76, "spine"),
    (0.20, 2.20, "chest"),
    (-0.10, 2.26, "chest"),
    (0.02, 1.40, "hips"),
):
    PA.sheet(
        V((x, 0.395 if b == "spine" else 0.335 if b == "chest" else 0.312, z)),
        (rnd.normal(0, 0.1), 0.02 if b != "chest" else 0.25, -1),
        (0, 1, 0),
        0.17,
        0.23,
        pick(PAPER),
        b,
        0.06,
        0.06,
        4,
    )  # slips pinned to his back
TIE = [
    V((0, -0.470, 2.440)),
    V((0, -0.425, 2.330)),
    V((0.004, -0.330, 2.22)),
    V((0.006, -0.300, 2.02)),
    V((0.004, -0.300, 1.82)),
    V((0, -0.300, 1.66)),
    V((0, -0.300, 1.60)),
]
tw = (0.060, 0.062, 0.085, 0.105, 0.125, 0.130, 0.010)
for e in (0, 1):  # the tie he always wore
    vs = [p + V((x * w * 0.5, e * 0.006, 0)) for p, w in zip(TIE, tw) for x in (-1, 1)]
    fr = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(6)]
    C = [lin("2E2A33") * (1 + 0.5 * (j % 2)) * (0.6 if e else 1) for j in range(7) for _ in (0, 1)]
    ww = [w for w in hang(TIE, (2.44, 2.22, 1.92, 1.60), ("neck", "tie_a", "tie_b")) for _ in (0, 1)]
    ME.raw(vs, [f if not e else f[::-1] for f in fr], np.array(C), ww)
ME.box(at((0, -0.478, 2.425), eul(20)), (0.034, 0.018, 0.030), lin("2E2A33"), "neck")
TAPE = []
for i in range(3):  # what he keeps in his mouth
    o = hp((i - 1) * 0.008, -0.058, -0.0655 - 0.001 * i)
    TAPE.append(o)
    L = (0.62, 0.80, 0.52)[i]
    P = [
        o
        + V(
            (
                (i - 1) * 0.10 * t + 0.030 * math.sin(t * 9 + i * 2),
                -L * t,
                0.085 * ease(t / 0.16) + 0.05 * math.sin(t * math.pi) - (0.30 + 0.1 * i) * t * t + 0.03 * math.sin(t * 14 + i),
            )
        )
        for t in np.linspace(0, 1, 11)
    ]
    PA.ribbon(P, 0.036, PAPER[2] * 1.1, [{f"tape{i}": 1.0}] * 11, (1, 0, 0))


# ---------------------------------------------------------------- the face of Dr. Vorne
def mouth(f):
    m = -0.0638
    f.cut(rbox((0, -0.090, m - 0.0002), (0.0192, 0.026, 0.0017), 0.0008), 0.0008)
    f.cut(ell((0, -0.056, m - 0.001), (0.0215, 0.0225, 0.0150)), 0.004)
    f.cut(ell((0, -0.030, m - 0.010), (0.0140, 0.0240, 0.0140)), 0.006)


m0 = Field.mesh


def hooked(s, name, *a, **k):
    if name == "head":
        mouth(s)
    return m0(s, name, *a, **k)


Field.mesh = hooked
hd, p_, bare = Q.head(
    4700,
    split=(0.62, 0.20, 0.10, 0.08),
    skull=(0.0715, 0.0890, 0.0790),
    skz=0.043,
    mid=(0.0580, 0.0590, 0.0860),
    fore=(0.0555, 0.0460, 0.0480),
    forez=0.046,
    jaw=[
        (0.0570, 0.000, -0.030, 0.0115),
        (0.0500, -0.012, -0.068, 0.0095),
        (0.0270, -0.054, -0.1020, 0.0088),
        (0.008, -0.0750, -0.1130, 0.0095),
    ],
    chin=((0, -0.0815, -0.1095), (0.0120, 0.0115, 0.0120)),
    cheek=((0.0400, -0.0600, -0.0270), (0.0170, 0.0175, 0.0140)),
    hollow=1.15,
    temple=1.0,
    jowl=0.5,
    brow=1.0,
    browz=0.0005,
    nose=((0.0855, 0.0130, 0.0056), (0.0955, 0.0000, 0.0054), (0.1040, -0.0140, 0.0056), (0.1100, -0.0290, 0.0058)),
    ball=(0.1115, -0.0350, 0.0072, 0.0072),
    wing=(0.0098, 0.0060),
    mw=0.0235,
    lu=0.72,
    ll=0.80,
    droop=0.0016,
    fold=1.5,
    lines=1.1,
    crow=0.5,
    bags=1.6,
    hood=1.35,
    up=0.0040,
    lo=0.0044,
    ear=1.15,
    flare=24,
    neck=0.0455,
    cords=0.9,
    adam=1.2,
)
Field.mesh = m0


def crease(P):
    return np.stack(
        [
            0 * P[:, 0],
            0 * P[:, 0],
            0.0016 * np.tanh(P[:, 0] / 0.02) * np.exp(-(((P[:, 2] - 0.022) / 0.012) ** 2)) * (P[:, 1] < -0.05)
            - 0.0012 * np.exp(-(((P[:, 0] + 0.024) / 0.010) ** 2) - ((P[:, 2] + 0.066) / 0.012) ** 2),
        ],
        1,
    )


Q.skew(hd, crease)
KC = dict(base="B9A28D", rose="9C7566", lip="84625A", bag="76646A", cold="A3948A", spot="8C6E56")


def face_c(P, N):
    c = Q.skin_c(P, N, p_, KC, 0.6, 1.2, 12)
    x, y, z = P.T
    ins = (np.abs(x) < 0.0235) * (y > -0.0835) * (y < -0.004) * (z > -0.0875) * (z < -0.0475)
    c = blend(c, lin("120B0A"), ins * 1.0)
    ln = sstep(0.86, 1.0, np.sin(z * 620 + 2 * np.sin(x * 70))) * (z > 0.035) * (y < 0.0)
    return blend(c, lin("6E5A4A"), 0.30 * ln + 0.25 * sstep(0.2, 1.0, rough(x, y, z, 1.5, 4)))


hd.tint(face_c, "skin")
HT = tree(hd.o)
LO = Strands()
lc = []
out = lambda c: c
for sg in (1, -1):
    for i in range(14):  # thin white hair, strips of paper among it, combed back over the ears
        j = rnd.uniform(-1, 1, 6)
        t = i / 13
        P = Q.comb(
            HT,
            (
                sg * (0.076 - 0.030 * max(0, t - 0.6)),
                -0.028 + 0.075 * t + 0.004 * j[0],
                0.050 - 0.050 * t * (1 - t) * 2 + 0.004 * j[1],
            ),
            lambda c: (sg * 0.05, 0.75, -0.95 - 0.6 * t),
            0.105 + 0.030 * j[2] + 0.03 * t,
            5,
            0.0010,
            0.014 + 0.010 * abs(j[3]),
            0.012,
        )
        LO.add([p * K for p in P], 0.0185 + 0.006 * j[4], 0.22, 3, tip=0.10, root=0.5, side=(0, 0.3, 1))
        lc.append(j[5])
for i in range(11):
    j = rnd.uniform(-1, 1, 5)
    x = -0.060 + 0.120 * i / 10
    P = Q.comb(
        HT,
        (x, 0.10 - 0.30 * x * x / 0.06 * 0.06, 0.050 + 0.02 * j[0]),
        lambda c: (x * 3, 0.15, -1),
        0.115 + 0.02 * j[1],
        5,
        0.0010,
        0.010 + 0.008 * abs(j[2]),
        0.0,
    )
    LO.add([p * K for p in P], 0.0190 + 0.004 * j[3], 0.22, 3, tip=0.12, root=0.6, side=(1, 0, 0))
    lc.append(j[4])
locks = LO.mesh("locks")
lc = np.array(lc)[LO.id]
set_tint(locks, blend(np.repeat(lin("A6A39C")[None], len(lc), 0), lin("DAD7CE"), 0.5 + 0.45 * lc), "cloth")
bl = Q.brows(hd, "A9A5A0", "E2DFDA", n=15, wd=0.0021, L=0.0175, worry=0.0022, bush=1.8, seed=7)
la = Q.lashes(p_, "3E322C")
ey = Q.eyes("5E6E74")
TE = []
for s, z0, n in ((1, -0.0560, 9), (-1, -0.0725, 9)):  # long yellow teeth
    vs, fs = [], []
    for i in range(n):
        a = (i - (n - 1) / 2) * 0.165
        c = V((0.0215 * math.sin(a), -0.0590 - 0.0215 * math.cos(a), z0))
        w = 0.0019
        t = V((math.cos(a), math.sin(a), 0))
        u = V((-t.y, t.x, 0))
        q0 = len(vs)
        L = 0.0104 - 0.0016 * (i % 2) + 0.0014 * rnd.rand()
        vs += [
            tuple(c + t * w * gx * (1 - 0.15 * k) + u * 0.0020 * gy - V((0, 0, s * L * k)))
            for k in (0, 1)
            for gx, gy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        fs += [(q0 + a_, q0 + (a_ + 1) % 4, q0 + 4 + (a_ + 1) % 4, q0 + 4 + a_) for a_ in range(4)] + [
            (q0 + 4, q0 + 5, q0 + 6, q0 + 7),
            (q0 + 3, q0 + 2, q0 + 1, q0),
        ]
    o = outward(mesh("teeth", vs, fs, "walker", False))
    set_tint(o, np.repeat(lin("8C7F62")[None], len(vs), 0) * rnd.uniform(0.8, 1.05, (len(vs), 1)), "gloss", True)
    TE.append(o)
MS = Matrix.Translation(E0) @ Matrix.Scale(K, 4)
for o in ey + bl + la + TE:
    o.data.transform(MS)
locks.data.transform(Matrix.Translation(E0))
hd.o.data.transform(MS)
hd.P = hd.P * K + np.array(E0, F)
# ---------------------------------------------------------------- skeleton
r = Rig("archivist_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False).bone("hips", "root", (0, 0.110, 1.200), (0, 0.125, 1.480)).bone(
    "spine", "hips", (0, 0.125, 1.480), (0, 0.130, 1.905)
).bone("chest", "spine", (0, 0.130, 1.905), (0, 0.090, 2.420)).bone("neck", "chest", (0, 0.020, 2.480), (0, -0.400, 2.540)).bone(
    "head", "neck", (0, -0.420, 2.560), (0, -0.440, 2.980)
)
Q.face_bones(r, E0, K, 0.0235)
for i, o in enumerate(TAPE):
    r.bone(f"tape{i}", "jaw", o, o + V((0, -0.3, 0)), up=(0, 0, 1))
for n, b, o, d, L in DR:
    r.bone(n, b, o, o + d * 0.12, up=(0, 0, 1))
for i, (a, _) in enumerate(SK):
    p = hipP(a)
    r.bone(f"strip{i}a", "hips", p, V((p.x, p.y, SZ[1]))).bone(
        f"strip{i}b", f"strip{i}a", V((p.x, p.y, SZ[1])), V((p.x, p.y, SZ[2]))
    )
r.bone("tie_a", "neck", (0, -0.330, 2.220), (0, -0.300, 1.920)).bone("tie_b", "tie_a", (0, -0.300, 1.920), (0, -0.300, 1.600))
for s, m in (("l", V), ("r", mx)):
    r.bone("thigh_" + s, "hips", m(HIP), m(KNEE), up=(0, -1, 0)).bone(
        "shin_" + s, "thigh_" + s, m(KNEE), m(ANK), up=(0, -1, 0)
    ).bone("foot_" + s, "shin_" + s, m(ANK), m(BALL), up=(0, 0, 1)).bone("toe_" + s, "foot_" + s, m(BALL), m(TOE), up=(0, 0, 1))
    r.bone("clavicle_" + s, "chest", m((0.10, 0.05, 2.36)), m(SH)).bone(
        "upperarm_" + s, "clavicle_" + s, m(SH), m(EB), up=(0, -1, 0)
    ).bone("forearm_" + s, "upperarm_" + s, m(EB), m(WR), up=(0, -1, 0))
    hand_bones(r, J, WR, FR, s, "forearm_" + s, s == "r")
    u = m(SH.lerp(EB, 0.7))
    r.bone("astrip_" + s, "upperarm_" + s, u, u - V((0, 0, 0.3)))
    u = m(EB.lerp(WR, 0.5))
    r.bone("fstrip_" + s, "forearm_" + s, u, u - V((0, 0, 0.3)))
r.build()
r.heel = 0.13
r.HF = FR
r.elbow = V((0.25, 1, -0.1))
mound.bind(r, ["chest", "clavicle_l", "clavicle_r"], it=6, rad={"chest": 0.18})
neck.bind(r, ["chest", "neck", "head"], it=8)
arm.bind(r, ["clavicle_l", "upperarm_l", "forearm_l"], it=8)
leg.bind(r, ["hips", "thigh_l", "shin_l", "foot_l"], it=8, rad={"hips": -0.10})
hl.bind(r, ["forearm_l", "hand_l"] + [x + str(k) + "_l" for x in FING + ("thumb",) for k in (1, 2, 3)], it=8)
OLD = lambda P, N, c=PAPER[1]: blend(
    blend(np.repeat(c[None], len(P), 0), lin("5E4E38"), 0.5 * sstep(0.0, 1.0, rough(*(P * 0.4).T, 1.0, 2))),
    lin("3A3024"),
    0.55 * sstep(0.1, -0.8, N[:, 2]),
)


def hand_c(P, N):
    c = OLD(P, N, lin("B0A182"))
    tip = min
    d = np.min(np.stack([np.linalg.norm(P - np.array(q[3]), axis=1) for q in J.values()]), 0)
    vein = sstep(0.8, 1.0, np.sin(P[:, 1] * 70 + P[:, 0] * 40 + 3 * np.sin(P[:, 2] * 22)))
    return blend(
        blend(c, lin("4B4A52"), 0.30 * vein), INK, 0.92 * sstep(0.155, 0.045, d + 0.018 * np.sin(P[:, 0] * 160 + P[:, 2] * 90))
    )  # fingers black with ink


tintx(mound, lambda P, N: OLD(P, N, PAPER[4]) * 0.55, "paper")
tintx(neck, lambda P, N: OLD(P, N) * 0.75, "paper")
tintx(arm, lambda P, N: OLD(P, N) * 0.7, "paper")
tintx(leg, lambda P, N: OLD(P, N, FOLD[1]) * 0.6, "paper")
tintx(hl, hand_c, "paper")
two = []
for o, n in ((arm.o, "arm_r"), (leg.o, "leg_r"), (hl.o, "hand_r")):
    q = mirrored(o, n)
    q.vertex_groups.clear()
    W = {}
    for i, w in enumerate(bone_weights(o)):
        for b, x in w.items():
            W.setdefault(b[:-2] + "_r" if b.endswith("_l") else b, np.zeros(len(q.data.vertices)))[i] = x
    groups(q, W)
    two.append(q)
for o in [mound.o, neck.o, arm.o, leg.o, hl.o] + two + [PA.mesh("papers", "paper"), ME.mesh("steel", "paint", "leather")]:
    r.attach(o)
Q.face_weights(hd, E0, p_, K)
r.attach(hd.o)
cull(hd.o, lambda c: c.z < E0.z - 0.142 * K)
stick = lambda o, b: (groups(o, {b: 1.0}), r.attach(o))
stick(locks, "head")
for o, b in list(zip(ey, ("eye_l", "eye_r"))) + list(zip(la, ("lid_l", "lid_r"))) + list(zip(TE, ("head", "jaw"))):
    stick(o, b)
for o in bl:
    Q.ride(r, o, hd)
FC = hp(0, -0.092, -0.030)
MO = hp(0, -0.094, -0.064)
e_ = marker("at_face", FC, parent=r.o)
e_.parent_type = "BONE"
e_.parent_bone = "head"
bpy.context.view_layer.update()
e_.matrix_world = Matrix.Translation(FC)
bpy.context.view_layer.update()
print(
    "ALL",
    sum(tris(o) for o in bpy.data.objects if o.type == "MESH"),
    [(o.name, tris(o)) for o in bpy.data.objects if o.type == "MESH" and tris(o) > 300],
)
# ---------------------------------------------------------------- movement
ND = len(DR)


def drawers(p, fn):
    for i, (n, b, o, d, L) in enumerate(DR):
        p.move(n, *(d * (L * 0.86 * max(0.0, min(1.0, fn(i))))))


def tape(p, k, u=0.0):
    for i in range(3):
        q = max(0.004, min(1, k * (1.15 - 0.18 * i)))
        p.swell(f"tape{i}", q, q, q)
        p.r(f"tape{i}", x=9 * math.sin(u * 23 + i * 2), z=12 * math.sin(u * 17 + i * 1.7))


def strips(p, t, k=1, amp=4.0, back=(0, 0), flare=0.0, front=0.0):
    """Strips hang whatever he does. front: those before the belly lie forward on his knees."""
    for i, (a, _) in enumerate(SK):
        for j, n in enumerate("ab"):
            f_ = max(0, -math.sin(a)) * front * (1 if j == 0 else 0.75)
            p.world(
                f"strip{i}{n}",
                lean(
                    V((math.cos(a), math.sin(a), 0)) * (flare * (1.2 - 0.3 * j) + amp * 0.5 * S1(t, k, 0.13 * i - 0.15 * j))
                    + V((back[0], back[1] - f_, 0))
                    + V((amp * 0.5 * S1(t, k, 0.2 - 0.12 * j), amp * 0.5 * S1(t, k, -0.12 * j), 0))
                ),
            )
    for s, m in (("l", 1), ("r", -1)):
        p.world("astrip_" + s, lean((amp * S1(t, k, 0.1 * m) + flare * m * 0.6, amp * S1(t, k, 0.3) + back[1] * 0.6)))
        p.world("fstrip_" + s, lean((amp * 1.3 * S1(t, k, 0.05 * m) + flare * m, amp * 1.3 * S1(t, k, 0.2) + back[1])))
    p.world("tie_a", lean((amp * 0.4 * S1(t, k), -7 + back[1] * 0.3 + amp * 0.3 * S1(t, k, 0.2))))
    p.world("tie_b", lean((amp * 0.6 * S1(t, k, -0.1), 2 + back[1] * 0.6 - flare * 0.7)))


def tired(p, t, jaw=0.0, brow=0.0, worry=0.8, lid=0.32, yaw=0.0, pitch=-3.0, smile=-0.5, pout=0.0, k=1.0):
    Q.eyes_(p, yaw, pitch, lid, 0)
    Q.mimic(p, 1.0 + jaw, smile, brow, worry, pout, K * k)
    return p


def nod(p, x, y=0, z=0):
    p.world("neck", eul(x * 0.4, y * 0.4, z * 0.5))
    p.world("head", eul(x, y, z))


def feet(p, l=(0, 0, 0, 0), r_=(0, 0, 0, 0)):
    for s, m, v in (("l", 1, l), ("r", -1, r_)):
        plant(p, s, x=v[0] * m, y=v[1], z=v[2], pitch=v[3], toe=0, yaw=m * 6, knee=(m * 0.25, -1, 0))


def arms(p, l, r_, cu=(16, 16)):
    """Hanging arms: (x forward, y out, forearm)."""
    for s, m, v, c in (("l", 1, l, cu[0]), ("r", -1, r_, cu[1])):
        p.r("upperarm_" + s, x=-v[0], y=-m * v[1]).r("forearm_" + s, x=-v[2])
        fingers(p, s, c, -1, 10, wave=lambda i: 5 * math.sin(i * 1.9 + m))


def blink(t, *at):
    return max([max(0, 1 - abs((t - a) / 0.022)) ** 0.6 for a in at])


def stand(t):
    """He breathes; with every breath the drawers slide out a little and fall shut; the head is too heavy."""
    p = Pose(r)
    b = S1(t)
    p.move("hips", x=0.020 * S1(t, 1, 0.2), z=-0.030 + 0.012 * b).r("hips", x=3, y=0.8 * S1(t, 1, 0.2)).r(
        "spine", x=4 + 1.6 * b
    ).r("chest", x=5 + 2.2 * S1(t, 1, -0.06), z=1.5 * S1(t, 1, 0.3))
    nod(p, 5 + 2.5 * S1(t, 1, -0.18), 7 + 2 * S1(t, 1, 0.1), 3 * S1(t, 1, 0.35))
    feet(p, (0.02, -0.05, 0, 0), (0.03, 0.06, 0, 0))
    arms(p, (6 + 3 * b, 1, 8), (3 + 3 * S1(t, 1, 0.1), 2, 11), (18 + 4 * S1(t, 1, 0.3), 20 + 4 * S1(t, 1, 0.5)))
    drawers(p, lambda i: 0.05 + 0.05 * S1(t, 1, 0.07 * i) + (0.10 if i == 7 else 0))
    tape(p, 0)
    strips(p, t, 1, 2.5)
    return tired(p, t, 1.5 + 1.5 * S1(t, 2, 0.1), 0.15 * b, 0.9, 0.30 + 0.7 * blink(t, 0.22, 0.71), 2 * S1(t, 1, 0.4), -4, -0.5)


SITZ = -0.500


def sitting(t):
    p = Pose(r)
    b = S1(t)
    p.move("hips", y=0.10, z=SITZ + 0.004 * b).r("hips", x=5).r("spine", x=8 + 1.4 * b).r(
        "chest", x=9 + 2 * S1(t, 1, -0.06), z=2 * S1(t, 1, 0.2)
    )
    nod(p, 17 + 3 * S1(t, 1, -0.2), 9 + 2 * S1(t, 1, 0.1), 5 * S1(t, 1, 0.4))
    for s, m in (("l", 1), ("r", -1)):
        plant(p, s, x=m * 0.10, y=-0.34, yaw=m * 9, toe=0, knee=(m * 0.18, -0.6, 1))
    for s, m in (("l", 1), ("r", -1)):
        w = 0.055 * S1(t, 1, 0.1) + 0.030 * S1(t, 2, 0.3) if s == "r" else 0
        p.hand_to(
            s,
            (m * (0.44 if s == "l" else 0.30) + w, -0.66 - (0.02 * S1(t, 2) if s == "r" else 0), 1.045),
            (m * 1, 0.75, -0.35),
            (-m * 0.42, -1, -0.12),
            (0, -0.12, -1),
        )
        fingers(p, s, 7, 2, 6, wave=lambda i: 9 * max(0, S1(t, 4, -0.09 * i)) * (s == "l") * max(0, S1(t, 1, 0.1)))
    drawers(p, lambda i: 0.04 + 0.04 * S1(t, 1, 0.07 * i) + (0.16 if i == 3 else 0))
    tape(p, 0)
    strips(p, t, 1, 1.5, front=62)
    return tired(p, t, 1 + 1.6 * max(0, S1(t, 5)), 0.1 * b, 1.0, 0.42 + 0.58 * blink(t, 0.35, 0.80), 5 * S1(t, 2, 0.1), -10, -0.6)


def rise(u):
    """He looks up, puts his weight on his hands, and the whole archive gets to its feet."""
    a, z = sitting(0), stand(0)
    k = ease((u - 0.40) / 1.25)
    lk = ease(u / 0.35)
    w = math.sin(math.pi * min(1, max(0, (u - 0.30) / 1.4)))
    p = a.mix(z, k)
    p.r("spine", x=13 * w).r("chest", x=12 * w)
    p.T["hips"] = V(a.T["hips"]).lerp(V(z.T["hips"]), ease((u - 0.50) / 1.15)) + V((0, -0.16 * w, 0))
    s_ = ease((u - 1.2) / 0.5)
    for s, m in (("l", 1), ("r", -1)):
        q = 1 - ease((u - (1.05 if s == "l" else 1.40)) / 0.40)
        lf = math.sin(math.pi * q)
        plant(
            p,
            s,
            x=m * (0.10 * q + 0.02 * (1 - q)),
            y=-0.34 * q + (-0.05 if s == "l" else 0.06) * (1 - q),
            z=0.05 * lf if 0 < q < 1 else 0,
            yaw=m * (9 * q + 6 * (1 - q)),
            toe=0,
            knee=(m * 0.2, -1, 0.8 * q),
        )
    g = Pose(r, p)
    push = 1 - ease((u - 1.05) / 0.55)
    for s, m in (("l", 1), ("r", -1)):
        g.hand_to(
            s,
            (m * 0.46, -0.66, 1.045 + 0.03 * math.sin(math.pi * min(1, u / 0.4))),
            (m * 1, 0.9, 0.1),
            (-m * 0.42, -1, -0.12),
            (0, -0.12, -1),
        )
        fingers(g, s, 9, 3, 6)
    p = p.mix(g, push * ease(u / 0.15) if u < 1.05 else push)
    jolt = math.exp(-max(0, u - 1.72) * 7) * (u > 1.72)
    nod(p, 17 - 23 * lk * (1 - ease((u - 0.8) / 0.9)) - 12 * ease((u - 0.8) / 0.9) + 3 * jolt, 9 - 2 * k, 4 * math.sin(u * 3) * w)
    drawers(p, lambda i: 0.06 + 0.30 * w * (0.5 + 0.5 * math.sin(i * 2.1 + u * 4)) + 0.35 * jolt * (i % 3 == 0))
    tape(p, 0)
    strips(p, u, 1.6, 2 + 5 * w, (0, 8 * w), 0, 62 * (1 - ease((u - 0.45) / 0.7)))
    return (
        tired(p, 0, 2 + 8 * w, 0.3 * lk, 1 - 0.6 * w, 0.30 - 0.18 * w, 0, -4 + 9 * lk * (1 - k), -0.5) if u < 2.15 else stand(0)
    )


def walk(t):
    """Heavy, from side to side; the hands almost drag. At every step the drawers run out and slam."""
    p = Pose(r)
    c = C1(t)
    LS = 1.5
    p.move("hips", x=0.075 * S1(t, 1, 0.07), y=-0.03, z=-0.105 + 0.030 * C1(t, 2, 0.42)).r(
        "hips", x=7, y=3.0 * S1(t, 1, 0.07), z=7 * c
    ).r("spine", x=8 + 1.5 * S1(t, 2, 0.1), z=-4 * c, y=-2.5 * S1(t, 1, 0.05)).r(
        "chest", x=7 + 2.5 * S1(t, 2, 0.0), z=-7 * c, y=-3 * S1(t, 1, 0.0)
    )
    for s, m, ph in (("l", 1, t), ("r", -1, t + 0.5)):
        y, z_, pt, _ = stride(ph, LS * 0.62, 0.62, 0.115, strike=9, off=24)
        plant(p, s, x=-m * 0.03, y=y, z=z_, pitch=pt, toe=0, yaw=m * 7, knee=(m * 0.25, -1, 0))
    nod(p, 4 + 4 * S1(t, 2, -0.08), 5 * S1(t, 1, -0.05), 5 * S1(t, 1, 0.2))
    arms(p, (8 + 17 * c, 1 + 2 * S1(t), 13 + 7 * c), (8 - 17 * c, 1 - 2 * S1(t), 13 - 7 * c), (24, 24))
    hit = lambda ph: math.exp(-((ph % 0.5) / 0.10))
    drawers(
        p,
        lambda i: 0.05
        + 0.34
        * math.sin(math.pi * min(1, ((t + 0.02 + 0.012 * (i % 4)) % 0.5) / 0.30))
        * (0.35 + 0.65 * ((i * 7) % 5) / 4)
        * ((t + 0.02 + 0.012 * (i % 4)) % 0.5 < 0.30),
    )
    tape(p, 0)
    strips(p, t, 2, 7, (3 * S1(t, 1, 0.1), 10))
    return tired(p, t, 4 + 4 * S1(t, 2, -0.05), -0.35, -0.2, 0.10, 0, -5, -0.8)


def point(u):
    """Slowly the long arm comes up, one finger unfolds, and the brows go down."""
    a = stand(0)
    k = ease((u - 0.06) / 0.62)
    f_ = ease((u - 0.34) / 0.36)
    p = Pose(r)
    d = 0.010 * math.sin(u * 40) * ease((u - 0.6) / 0.2) * (1 - ease((u - 0.8) / 0.3))
    p.move("hips", x=0.03 * k, y=-0.05 * k, z=-0.03 - 0.02 * k).r("hips", x=3 + 4 * k, z=9 * k).r(
        "spine", x=4 + 5 * k, z=5 * k
    ).r("chest", x=5 + 4 * k, z=9 * k)
    feet(p, (0.02, -0.05, 0, 0), (0.03, 0.06, 0, 0))
    arms(p, (6 - 10 * k, 1 + 6 * k, 8 + 10 * k), (3, 2, 11), (18 + 14 * k, 20))
    nod(p, 5 + 2 * k - 4 * f_, 7 - 12 * k, 5 * k)
    q = Pose(r, p)
    q.r("clavicle_r", z=12)
    q.hand_to("r", (-0.30 + 0.16 * k, -1.22 + d, 2.02 + d), (-1, 0.35, -0.75), (0.12, -1, -0.24), (0.35, -0.25, -1))
    p = p.mix(q, k)
    c = 20 + 42 * f_
    for i, x in enumerate(FING):
        w = (3 if x == "index" else c + 5 * i) if f_ > 0 else 20
        w = 20 * (1 - f_) + w * f_
        hrot(p, "r", x + "1", w, 0)
        hrot(p, "r", x + "2", w * 1.25)
        hrot(p, "r", x + "3", w * 0.8)
    hrot(p, "r", "thumb1", 14 * f_, -8 * f_)
    hrot(p, "r", "thumb2", 28 * f_)
    hrot(p, "r", "thumb3", 20 * f_)
    drawers(p, lambda i: 0.05 + 0.12 * k * (i % 3 == 1) + (0.10 if i == 7 else 0))
    tape(p, 0)
    strips(p, u, 0.8, 2.5 + 3 * math.sin(math.pi * min(1, u / 0.9)), (0, 6 * math.sin(math.pi * min(1, u / 0.8))))
    tired(p, 0, 2.5 + 7 * f_, -0.9 * k, 0.9 - 1.5 * k, 0.30 - 0.26 * k, 0, -4 + 1 * k, -0.5 - 0.5 * k)
    return a.mix(p, ease(u / 0.10))


def roar(u):
    """Breath in: he draws back and everything shuts. Then out: drawers, tape, arms."""
    a = stand(0)
    i_ = ease(u / 0.34) * (1 - ease((u - 0.36) / 0.14))
    o = ease((u - 0.36) / 0.14) * (1 - ease((u - 1.12) / 0.40))
    e = ease((u - 1.18) / 0.42)
    sh = math.sin(u * 97) * o
    p = Pose(r)
    p.move("hips", y=0.05 * i_ - 0.10 * o, z=-0.03 - 0.05 * o + 0.02 * i_).r("hips", x=3 - 5 * i_ + 7 * o).r(
        "spine", x=4 - 9 * i_ + 8 * o + 0.5 * sh
    ).r("chest", x=5 - 13 * i_ + 9 * o + 0.8 * sh, z=0.8 * math.sin(u * 71) * o)
    feet(p, (0.02, -0.05 - 0.0 * o, 0, 0), (0.03, 0.06, 0, 0))
    nod(p, 5 - 20 * i_ - 9 * o + 1.6 * sh, 7 - 7 * o + 1.5 * math.sin(u * 61) * o, 4 * math.sin(u * 37) * o)
    arms(
        p,
        (6 - 10 * i_ + 34 * o, 1 + 4 * i_ + 34 * o, 8 + 22 * i_ + 34 * o),
        (3 - 10 * i_ + 30 * o, 2 + 4 * i_ + 38 * o, 11 + 22 * i_ + 30 * o),
        (18 + 30 * i_ - 14 * o, 20 + 30 * i_ - 14 * o),
    )
    drawers(p, lambda i: 0.05 * (1 - i_) + o * (0.72 + 0.26 * math.sin(i * 2.3) + 0.05 * math.sin(u * 80 + i)) + 0.02)
    tape(p, ease((u - 0.44) / 0.22) * (1 - ease((u - 1.05) / 0.30)), u)
    strips(p, u, 3, 2.5 + 7 * o, (0, -10 * o), 24 * o)
    tired(
        p,
        0,
        3 * i_ + 37 * o + 1.6 * sh,
        0.5 * i_ - 0.9 * o,
        0.9 - 1.8 * o,
        0.30 - 0.36 * o + 0.25 * i_,
        0,
        -4 + 4 * o,
        -0.5 * (1 - o) + 0.35 * o,
        0.4 * i_,
    )
    return a.mix(p, ease(u / 0.08) * (1 - e))


DT = 1.60
EYE_ = V((0, -DT, 1.62))


def take(u):
    """He bends down over her like a cupboard that falls: hands round her on both sides, the face, the mouth."""
    a = stand(0)
    g = ease(u / 0.55)
    m1 = ease((u - 0.28) / 0.40)
    fin = ease((u - 0.62) / 0.55)
    sh = math.sin(u * 89) * ease((u - 0.5) / 0.2)
    p = Pose(r)
    p.r("hips", x=6 + 17 * g).r("spine", x=6 + 15 * g).r("chest", x=6 + 13 * g + 0.6 * sh, z=2 * math.sin(u * 5) * g)
    nod(p, 5 - 3 * g - 8 * m1 + 1.0 * sh, 7 * (1 - g) - 5 * fin, 3 * math.sin(u * 47) * fin)
    p.T["hips"] = V((0, 0, 0))
    st = stand(0).at("head", MO)
    tg = EYE_ + V((0.004 * sh, 0.62 - 0.30 * fin, 0.045))
    base = st.lerp(tg, g)
    p.T["hips"] = base - p.at("head", MO)
    y = p.T["hips"].y
    l = ease((u - 0.08) / 0.38)
    plant(p, "l", x=0.03, y=-0.05 * (1 - l) + (y - 0.20) * l, z=0.10 * math.sin(math.pi * l), yaw=6, toe=0, knee=(0.3, -1, 0))
    plant(p, "r", x=-0.05, y=0.06 * (1 - g) + (y + 0.42) * g * 0.9, pitch=-16 * g, toe=0, yaw=-6, knee=(-0.3, -1, 0))
    q = Pose(r, p)
    c = ease((u - 0.30) / 0.45)
    arms(p, (6, 1, 8), (3, 2, 11))
    for s, m in (("l", 1), ("r", -1)):
        q.r("clavicle_" + s, z=-m * 10)
        q.hand_to(
            s,
            EYE_ + V((m * (0.66 - 0.27 * c), 0.36 + 0.05 * (1 - c), -0.06 + (0.10 if s == "l" else -0.02) * c)),
            (m * 1, 0.30, -0.35),
            (-m * (0.10 + 0.30 * c), -1, 0.16),
            (-m, 0.25 - 0.35 * c, 0),
        )
        fingers(q, s, 6 + 26 * c, 8 * (1 - c), 10 + 16 * c, wave=lambda i: 6 * S1(u, 2.4, -0.1 * i) * c)
    p = p.mix(q, ease((u - 0.02) / 0.34))
    drawers(p, lambda i: 0.05 + 0.85 * ease((u - 0.34 - 0.02 * i) / 0.20) * (0.8 + 0.2 * math.sin(i * 2.3)))
    tape(p, 0.55 * ease((u - 0.62) / 0.30), u)
    strips(p, u, 1.6, 4, (0, 24 * g * (1 - m1)), 10 * m1)
    tired(
        p,
        0,
        4 + 13 * m1 + 22 * fin + 1.2 * sh,
        -0.8 * g,
        0.9 - 1.7 * g,
        0.30 - 0.38 * g,
        0,
        -4 - 6 * g * (1 - fin) + 4 * fin,
        -0.5 + 0.8 * fin,
    )
    return a.mix(p, ease(u / 0.08))


N = 120
r.action("sit", [sitting(i / N) for i in range(N + 1)])
r.action("rise", [rise(i / 30) for i in range(67)])
r.action("stand", [stand(i / N) for i in range(N + 1)])
r.action("walk", [walk(i / 36) for i in range(37)])
r.action("point", [point(i / 30) for i in range(37)])
r.action("roar", [roar(i / 30) for i in range(49)])
r.action("take", [take(i / 30) for i in range(37)])
r.rest()
c_ = (0, -0.1, 1.55)
shots = [
    ("stand", (1.9, -5.2, 1.7), c_, "stand", 0, 50),
    ("back", (-2.4, 5.0, 2.2), c_, "stand", 0, 50),
    ("roar", (1.0, -5.4, 1.7), c_, "roar", 22, 50),
]
import _slim

_slim.slim.__defaults__ = (0.0032, 0.0016)  # slow, heavy movement: fewer keys are enough
single(r, "archivist")
finish("archivist", budget=20000, samples=32, look=c_, dist=6.0, clips=True, shots=shots, views=())
