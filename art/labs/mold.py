"""The Mold. It stands where furniture stands. After real slime molds: swollen coral-red heads on thin black stalks (Arcyria, Stemonitis), here grown to the size of a dog.
The mouth is made after the octopus stinkhorn (Clathrus archeri): fleshy arms, wrinkled and chambered, that open out of a bud.
Front -Y. Clips: fold (loop, hidden, breathing, 4 s), open (unfolds, 0.6 s), ready (loop, 2 s), crawl (loop, 0.9 s = three double steps of 1.05 m), grab (1.2 s, made for an eye 1.12 m in front and 1.62 m up), flinch (loop, 1 s, burned by a photo).
Every petal has three bones, the threads in the throat have six pairs, eight heads swell, the threads under the body swing. `at_mouth` sits in the middle of the mouth."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "characters"))
from _kit import *

common.KIND.setdefault("moldskin", (0.38, 0))
reset()
bpy.context.scene.render.fps = 30
bpy.context.scene.render.fps_base = 1
rnd = np.random.RandomState(12)
BZ = 0.60
# ---- body: heads grown together
f = Field((-0.42, -0.36, 0.22), (0.42, 0.52, 1.12), 0.0062)
f.add(ell((0, 0.06, BZ), (0.17, 0.25, 0.15), (8, 0, 0)))
f.add(ell((0, -0.14, BZ + 0.06), (0.13, 0.14, 0.12)), 0.08)
f.add(ell((0, 0.26, BZ - 0.02), (0.13, 0.14, 0.12)), 0.08)
LOBES = []
for i in range(17):
    a = i * 2.399
    t = (i + 0.5) / 17
    y = -0.16 + 0.52 * t
    w = 0.155 * math.sin(math.pi * min(1, 0.22 + t * 0.8)) + 0.03
    an = math.radians(-20 + (i * 137.5) % 220)
    d = V((math.cos(an), rnd.uniform(-0.25, 0.25), math.sin(an))).normalized()
    c = V((0, y, BZ + 0.03)) + V((d.x * w, d.y * w, d.z * w * 0.95))
    r = rnd.uniform(0.062, 0.115) * (1.1 if d.z > 0.4 else 0.85)
    L = rnd.uniform(0.04, 0.16) if d.z > 0.3 else 0.03
    tip = c + d * L
    LOBES.append((tip, r))
    f.add(limb([(*c, r * 0.72), (*(c + d * L * 0.6), r * 0.86), (*tip, r)], n=4), 0.028)
f.disp(
    lambda x, y, z: 0.0045 * np.sin(x * 95 + 3 * np.sin(z * 40)) * np.sin(y * 88 + 2 * np.sin(x * 37)) * np.sin(z * 92)
    + 0.006 * np.sin(x * 31 + y * 17) * np.sin(z * 29 - y * 21)
)
f.cut(ell((0, -0.30, BZ + 0.075), (0.075, 0.13, 0.075)), 0.02)  # the throat behind the petals
body = f.mesh("body", 5000).normals()
# ---- four petals that close to a bud in front
petals = []
for k in range(4):
    a = math.radians(45 + 90 * k)
    u = V((math.cos(a), 0, math.sin(a)))
    P0 = V((0, -0.225, BZ + 0.075))
    g = Field((-0.24, -0.60, BZ - 0.20), (0.24, -0.12, BZ + 0.34), 0.0050)
    pts = [
        (P0 + u * 0.075, 0.050),
        (P0 + u * 0.108 + V((0, -0.085, 0)), 0.064),
        (P0 + u * 0.086 + V((0, -0.185, 0)), 0.055),
        (P0 + u * 0.030 + V((0, -0.268, 0)), 0.026),
    ]
    s = u.cross(V((0, -1, 0)))
    ua, sa = np.array(u), np.array(s)
    c0 = np.array(P0)
    g.add(limb([(*p, r * 1.35, r * 0.60) for p, r in pts], side=tuple(s), n=5))
    along = lambda x, y, z: (x - c0[0]) * ua[0] + (z - c0[2]) * ua[2]
    across = lambda x, y, z: (x - c0[0]) * sa[0] + (z - c0[2]) * sa[2]
    g.disp(
        lambda x, y, z: 0.0042 * np.sin(across(x, y, z) * 150 + 3 * np.sin(y * 46)) * np.sin(y * 105)
        + 0.0030 * np.sin(across(x, y, z) * 70 + 1.5) * np.sin(y * 61)
    )  # chambered like the arms of a stinkhorn
    g.cut(limb([(*(p - u * 0.030), r * 1.05, r * 0.34) for p, r in pts], side=tuple(s), n=5), 0.012)
    g.cut(limb([(*(p - u * (r * 0.10)), 0.0035) for p, r in pts[:3]], n=4), 0.014)
    for j in range(7):  # two rows of soft knobs on the inside
        t = 0.10 + 0.12 * j
        q = V(spline([tuple(p) for p, r in pts], 10)[int(t * 30)])
        w = float(np.interp(t, (0, 0.33, 0.66, 1), [r for _, r in pts]))
        for e in (1, -1):
            g.add(
                ell(q + s * (e * w * 0.62) - u * (w * 0.16), (0.0085 * (1.15 - t * 0.5), 0.0095, 0.0085 * (1.15 - t * 0.5))),
                0.006,
            )
    petals.append((g.mesh(f"petal{k}", 960).normals(), u))
# ---- legs: bundles of black stalks
SIDE = [(sx, k) for sx in (1, -1) for k in range(3)]
HIP = {}
KNEE = {}
FOOT = {}
for sx, k in SIDE:
    HIP[sx, k] = V((sx * 0.105, (-0.11, 0.07, 0.25)[k], BZ - 0.07))
    KNEE[sx, k] = V((sx * (0.34, 0.38, 0.33)[k], (-0.27, 0.07, 0.42)[k], (0.80, 0.84, 0.80)[k]))
    FOOT[sx, k] = V((sx * (0.46, 0.53, 0.45)[k], (-0.50, 0.06, 0.66)[k], 0))
h = Field((-0.62, -0.60, -0.02), (0.62, 0.78, 0.94), 0.0062)
for key in SIDE:
    a, b, c = HIP[key], KNEE[key], FOOT[key]
    ax = (b - a).cross(c - b).normalized()
    for q in range(4):
        L = []
        ph = q * 1.571 + key[1]
        for i in range(15):
            t = i / 14
            m = a.lerp(b, min(1, t * 2)) if t < 0.5 else b.lerp(c, (t - 0.5) * 2)
            m = m + ax.cross((c - a).normalized()) * 0
            bend = (b - (a + c) / 2).normalized() * (-0.03 * math.exp(-(((t - 0.5) / 0.10) ** 2)))
            rad = 0.020 * (1 - t * 0.75) + 0.010 * math.exp(-(((t - 0.5) / 0.09) ** 2))
            w = V((math.cos(ph + t * 9), math.sin(ph + t * 9), math.sin(ph + t * 6) * 0.4)) * rad
            L.append((*(m + bend + w), 0.0115 * (1 - t * 0.62)))
        h.add(limb(L, n=2), 0.006)
    h.add(ell(c + V((0, 0, 0.008)), (0.022, 0.026, 0.012)), 0.012)
    for q in range(3):
        p = a.lerp(b, 0.35 + 0.25 * q)
        h.add(ell(p + V((0, 0, 0.012)), (0.020, 0.022, 0.024)), 0.008)  # small heads along the stalk
legs = h.mesh("legs", 5000, keep=0).normals()
# ---- threads in the throat and hanging under the body
vs = []
fs = []
TH = []  # per thread: (kind, group, first vertex, rings, sides)


def thread(p, d, L, r, dr=0.5, n=6, m=4, kind="throat", group=0):
    q = len(vs)
    P = V(p)
    D = V(d).normalized()
    TH.append((kind, group, q, n + 1, m))
    for i in range(n + 1):
        t = i / n
        o = V((math.cos(i * 1.1 + q), math.sin(i * 1.3 + q), 0)) * 0.010 * t
        c = P + D * L * t + V((0, 0, -dr * L * t * t)) + o
        rr = r * (1 - t * 0.8)
        A = D.orthogonal().normalized()
        B = D.cross(A)
        for j in range(m):
            g_ = 2 * math.pi * j / m
            vs.append(tuple(c + A * rr * math.cos(g_) + B * rr * math.sin(g_)))
    for i in range(n):
        for j in range(m):
            fs.append((q + i * m + j, q + i * m + (j + 1) % m, q + (i + 1) * m + (j + 1) % m, q + (i + 1) * m + j))


MO = V((0, -0.20, BZ + 0.075))
for i in range(30):
    a = i * 2.399
    r_ = 0.058 * math.sqrt(i / 30)
    thread(
        MO + V((r_ * math.cos(a), 0, r_ * math.sin(a))),
        (math.cos(a) * 0.35, -1, math.sin(a) * 0.35),
        0.11 + 0.10 * rnd.rand(),
        0.0044,
        0.10,
        group=int((a % (2 * math.pi)) / (math.pi / 3)) % 6,
    )
for k, (o, u) in enumerate(petals):  # a fringe on the edges of every petal, thin as eyelashes
    s_ = u.cross(V((0, -1, 0)))
    for j in range(7):
        t = 0.22 + 0.115 * j
        w = float(np.interp(t, (0, 0.33, 0.66, 1), (0.050, 0.064, 0.055, 0.026)))
        q_ = (
            V((0, -0.225, BZ + 0.075))
            + u * float(np.interp(t, (0, 0.33, 0.66, 1), (0.075, 0.108, 0.086, 0.030)))
            + V((0, -0.268 * t, 0))
        )
        for e in (1, -1):
            thread(
                q_ + s_ * (e * w * 1.18),
                s_ * e + V((0, -0.7, 0)) - u * 0.25,
                0.030 + 0.028 * rnd.rand(),
                0.0024,
                0,
                n=3,
                m=3,
                kind="petal",
                group=k,
            )
for i in range(22):
    x_ = rnd.uniform(-0.11, 0.11)
    y_ = rnd.uniform(-0.14, 0.32)
    thread(
        (x_, y_, BZ - 0.13),
        (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), -1),
        0.10 + 0.20 * rnd.rand(),
        0.0046,
        0,
        n=5,
        kind="hang",
        group=int(np.clip((y_ + 0.14) / 0.155, 0, 2)),
    )
thr = mesh("threads", vs, fs, "fabric_dark", True)
# ---- skeleton
r = Rig("mold_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False).bone("body", "root", (0, 0.16, BZ), (0, -0.08, BZ + 0.03)).bone(
    "rear", "body", (0, 0.16, BZ), (0, 0.42, BZ)
).bone("head", "body", (0, -0.08, BZ + 0.03), (0, -0.22, BZ + 0.07))
for k, (o, u) in enumerate(petals):
    p0 = V((0, -0.205, BZ + 0.075)) + u * 0.060
    p1 = p0 + u * 0.035 + V((0, -0.105, 0))
    p2 = p0 + u * 0.022 + V((0, -0.190, 0))
    r.bone(f"petal{k}", "head", p0, p1).bone(f"petal{k}_mid", f"petal{k}", p1, p2).bone(
        f"petal{k}_tip", f"petal{k}_mid", p2, p0 - u * 0.030 + V((0, -0.285, 0))
    )
for g_ in range(6):
    a = (g_ + 0.5) * math.pi / 3
    d_ = V((math.cos(a), 0, math.sin(a)))
    r.bone(f"throat{g_}", "head", MO + d_ * 0.030 + V((0, 0.02, 0)), MO + d_ * 0.045 + V((0, -0.065, 0))).bone(
        f"throat{g_}_tip", f"throat{g_}", MO + d_ * 0.045 + V((0, -0.065, 0)), MO + d_ * 0.060 + V((0, -0.150, 0))
    )
for g_ in range(3):
    r.bone(f"hang{g_}", "body" if g_ < 2 else "rear", (0, -0.0625 + 0.155 * g_, BZ - 0.12), (0, -0.0625 + 0.155 * g_, BZ - 0.30))
BIG = sorted(
    sorted(range(len(LOBES)), key=lambda i: -LOBES[i][1] * (1 + 0.5 * (LOBES[i][0].z > BZ + 0.05)))[:8],
    key=lambda i: LOBES[i][0].y,
)
for j, i in enumerate(BIG):
    c, q = LOBES[i]
    d_ = (c - V((0, c.y, BZ))).normalized()
    r.bone(f"lobe{j}", "body" if c.y < 0.16 else "rear", c - d_ * q * 0.7, c + d_ * q * 0.5)
NM = lambda key, x: f'leg{x}_{"l" if key[0] > 0 else "r"}{key[1]}'
for key in SIDE:
    r.bone(NM(key, "a"), "body", HIP[key], KNEE[key]).bone(NM(key, "b"), NM(key, "a"), KNEE[key], FOOT[key])
r.build()


def swelling(names, A, P):
    for j, i in enumerate(BIG):
        c, q = LOBES[i]
        names, A = carve(names, A, f"lobe{j}", 0.95 * sstep(1.55, 0.85, np.linalg.norm(P - np.array(c), axis=1) / q))
    return names, A


body.bind(r, ["body", "rear", "head"], it=60, post=swelling)
r.attach(body.o)
for k, (o, u) in enumerate(petals):
    y = o.P[:, 1]
    a0, a1, a2 = sstep(-0.200, -0.245, y), sstep(-0.275, -0.345, y), sstep(-0.365, -0.430, y)
    o.set_w([f"petal{k}", "head", f"petal{k}_mid", f"petal{k}_tip"], np.stack([a0 * (1 - a1), 1 - a0, a1 * (1 - a2), a1 * a2], 1))
    r.attach(o.o)
legs.bind(r, [NM(k, x) for k in SIDE for x in "ab"], it=22)
r.attach(legs.o)
GV = {}


def vw(i, b, w):
    if w > 0.002:
        (GV.get(b) or GV.setdefault(b, thr.vertex_groups.new(name=b))).add([i], float(w), "REPLACE")


for kind, g_, q, n_, m_ in TH:
    for i in range(n_ * m_):
        t = (i // m_) / (n_ - 1)
        if kind == "throat":
            e = float(sstep(0.0, 0.35, t))
            f_ = float(sstep(0.40, 0.75, t))
            vw(q + i, "head", 1 - e)
            vw(q + i, f"throat{g_}", e * (1 - f_))
            vw(q + i, f"throat{g_}_tip", e * f_)
        elif kind == "hang":
            e = float(sstep(0, 0.5, t))
            vw(q + i, "body" if g_ < 2 else "rear", 1 - e)
            vw(q + i, f"hang{g_}", e)
        else:
            y = vs[q][1]
            a0, a1, a2 = [float(sstep(*z, y)) for z in ((-0.200, -0.245), (-0.275, -0.345), (-0.365, -0.430))]
            [
                vw(q + i, b_, w_)
                for b_, w_ in (
                    (f"petal{g_}", a0 * (1 - a1)),
                    ("head", 1 - a0),
                    (f"petal{g_}_mid", a1 * (1 - a2)),
                    (f"petal{g_}_tip", a1 * a2),
                )
            ]
r.attach(thr)
e_ = marker("at_mouth", MO, parent=r.o)
e_.parent_type = "BONE"
e_.parent_bone = "head"
bpy.context.view_layer.update()
e_.matrix_world = Matrix.Translation(MO)
bpy.context.view_layer.update()
# ---- colours
CORAL, ROSE, DEEP, BLACK, PALE = lin("C4564E"), lin("E39A8C"), lin("5E1C22"), lin("170C0E"), lin("EBC7B4")


def skin_c(P, N):
    n = np.sin(P[:, 0] * 23 + P[:, 1] * 11) * np.sin(P[:, 2] * 19 - P[:, 1] * 13)
    up = N[:, 2]
    d = np.full(len(P), 9.0)
    for c, q in LOBES:
        d = np.minimum(d, np.linalg.norm(P - np.array(c), axis=1) / q)
    c = blend(np.repeat(DEEP[None], len(P), 0), CORAL, sstep(1.55, 0.95, d) + 0.15 * n)
    c = blend(c, ROSE, 0.75 * sstep(1.12, 0.80, d) * sstep(-0.2, 0.7, up))
    return blend(blend(c, BLACK, 0.85 * sstep(BZ - 0.03, BZ - 0.14, P[:, 2])), PALE, 0.35 * sstep(0.75, 1.0, up) * (n > 0.1))


body.tint(skin_c, "moldskin")
for o, u in petals:
    ua = np.array(u)
    o.tint(
        lambda P, N, ua=ua: blend(
            blend(np.repeat(CORAL[None], len(P), 0), ROSE, sstep(-0.35, -0.46, P[:, 1])),
            DEEP * 0.6,
            0.95 * sstep(0.1, -0.45, N @ ua),
        )
        * (
            1
            - 0.45
            * sstep(
                -0.2,
                0.9,
                np.sin(((P - np.array((0, -0.225, BZ + 0.075))) @ np.cross(ua, (0, -1, 0))) * 150 + 3 * np.sin(P[:, 1] * 46))
                * np.sin(P[:, 1] * 105),
            )
        )[:, None],
        "moldskin",
    )
legs.tint(
    lambda P, N: blend(
        np.repeat(lin("241517")[None], len(P), 0),
        DEEP,
        0.5 * sstep(0.45, 0.75, P[:, 2]) * (0.5 + 0.5 * np.sin(P[:, 0] * 60 + P[:, 1] * 50)),
    ),
    "moldskin",
)
TC = np.repeat(lin("1C1012")[None], len(vs), 0)
for kind, g_, q, n_, m_ in TH:
    for i in range(n_ * m_):
        t = (i // m_) / (n_ - 1)
        TC[q + i] = lin("1C1012") * (1 - t**2) + (lin("B4685A") if kind != "hang" else lin("4A2428")) * t**2
set_tint(thr, TC, "moldskin")
# ---- movement
S = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph))
OPEN = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
ORDER = (0, 1, 2, 3)


def petal(p, i, a, b=0, c=0, tw=0):
    """Open petal i by a, then its middle by b and its tip by c more (degrees); tw turns it sideways."""
    sx, sz = OPEN[i]
    ax = V((-sz, 0, sx)).normalized()
    for n_, q in (("", a), ("_mid", b), ("_tip", c)):
        p.Q[f"petal{i}{n_}"] = Matrix.Rotation(math.radians(q), 3, ax)
    p.Q[f"petal{i}"] = Matrix.Rotation(math.radians(tw), 3, V((0, -1, 0))) @ p.Q[f"petal{i}"]


def snap(t):
    """One bite of one petal, 0 shut .. 1 wide: shuts in a tenth of the time it needs to open."""
    return loop_spline([(0, 1), (0.10, 0.22), (0.16, 0.10), (0.26, 0.20), (0.62, 0.86), (0.86, 1.04)], t)


def writhe(p, t, k, amp, out=0):
    """The threads in the throat feel about, each group after the one before; out > 0 spreads them."""
    for g_ in range(6):
        a = (g_ + 0.5) * math.pi / 3
        q = g_ / 6
        p.r(f"throat{g_}", x=amp * S(t, k, q) - out * math.sin(a), z=amp * S(t, k, q * 2 + 0.3) + out * math.cos(a)).r(
            f"throat{g_}_tip",
            x=1.5 * amp * S(t, k, q - 0.18) - out * 0.6 * math.sin(a),
            z=1.5 * amp * S(t, k, q * 2 + 0.12) + out * 0.6 * math.cos(a),
        )
        p.move(f"throat{g_}", y=-0.012 * S(t, k, q * 3))


def pulse(p, t, k, amp):
    """A swelling that runs from the back to the mouth."""
    for j in range(8):
        u = 0.5 + 0.5 * S(t, k, -0.11 * (7 - j))
        u = u**2.2
        p.swell(f"lobe{j}", 1 + amp * u, 1 + amp * 0.8 * u)


def pose(body_y=0, body_z=0, rx=0, rz=0, foot=None, spread=1.0, head=(0, 0), rear=0, ry=0, body_x=0):
    p = Pose(r)
    p.move("body", x=body_x, y=body_y, z=body_z).r("body", x=rx, y=ry, z=rz)
    p.r("head", x=head[0], z=head[1])
    p.r("rear", x=rear)
    for g_ in range(3):
        p.world(f"hang{g_}", eul(x=0, y=0, z=0))
    p.foot = (foot, spread)
    return stand(p)


def stand(p):
    foot, spread = p.foot
    for key in SIDE:
        F_ = FOOT[key]
        o = foot(key) if foot else V((0, 0, 0))
        T = V((F_.x * spread, F_.y * (0.35 + 0.65 * spread), 0)) + o
        out = V((key[0], (F_.y - 0.07) * 0.9, 1.4 + 0.8 * (1 - spread)))
        p.ik(NM(key, "a"), NM(key, "b"), T, out, V((key[0] * 0.4, 0, 1)))
    return p


def sway(p, t, k, a, back=0):
    for g_ in range(3):
        p.world(f"hang{g_}", eul(x=back + a * S(t, k, 0.12 * g_), y=a * 0.7 * S(t, k, 0.12 * g_ + 0.27)))


def fold(t):
    b = S(t)
    p = pose(0, -0.10 + 0.012 * b, 3 + 1.2 * b, 0, spread=0.40 + 0.012 * b, head=(6 - 2 * b, 0), rear=-10 + 3 * b)
    pulse(p, t, 1, 0.07)
    writhe(p, t, 1, 4)
    sway(p, t, 1, 2)
    peek = max(0, S(t, 1, 0.55)) ** 10  # once in four seconds one petal lifts a little, as if it tasted the air
    for i in range(4):
        petal(p, i, 1.5 + 2 * max(0, b) + (9 * peek if i == 0 else 0), -5 - 2 * b, -9 - 3 * b + (12 * peek if i == 0 else 0))
    return p


def ready(t, o=0.35):
    b = S(t, 2)
    p = pose(-0.02, 0.02 + 0.012 * b, -4 + 1.5 * b, 3 * S(t), spread=1.0, head=(-4 + 3 * b, 9 * S(t, 1, 0.2)), rear=6 * b)
    pulse(p, t, 2, 0.13)
    writhe(p, t, 2, 13, 6)
    sway(p, t, 2, 7)
    for i in range(4):
        f_ = S(t, 2, -0.14 * ORDER[i])
        petal(
            p,
            i,
            62 * (o + 0.12 * f_),
            26 * o + 15 * S(t, 2, -0.14 * ORDER[i] - 0.12),
            20 * o + 24 * S(t, 2, -0.14 * ORDER[i] - 0.24),
            5 * S(t, 1, 0.25 * i),
        )
    return p


def opening(u):
    """The bud bursts: petals one after another, each past its place and back, tips last."""
    k = ease(u / 0.42)
    q = fold(0).mix(ready(0, 0.95), k)
    q.foot = (None, 0.40 + 0.60 * k)
    stand(q)
    e = ready(0, 0.95)
    for i in range(4):
        v = u - 0.05 - 0.055 * i
        g = lambda d, w: ease((v - d) / w) * (1 + 0.34 * math.exp(-(((v - d - w) / 0.05) ** 2)))
        a = g(0, 0.16)
        b = g(0.06, 0.16)
        c = g(0.11, 0.15)
        j = 5 * math.sin(u * 70 + i * 2) * math.exp(-(((u - 0.42) / 0.13) ** 2))
        petal(
            q,
            i,
            1.5 + (62 * 0.95 - 1.5) * a + j,
            -5 + (26 * 0.95 + 15 * S(0, 2, -0.14 * i - 0.12) + 5) * b + j,
            -9 + (20 * 0.95 + 24 * S(0, 2, -0.14 * i - 0.24) + 9) * c + 1.5 * j,
            5 * S(0, 1, 0.25 * i) * a,
        )
    r_ = 1 - ease((u - 0.40) / 0.2)
    if u < 0.6:
        q.r("head", x=-10 * math.sin(math.pi * min(1, u / 0.5)) * r_)
    return q


def crawl(T):
    """Three double steps. The petals bite one after the other round the mouth, twice round in 0.9 s, never in time with the legs."""
    t = (T * 3) % 1

    def ft(key):
        ph = (t + (0 if (key[1] + (key[0] > 0)) % 2 else 0.5) + 0.04 * key[1]) % 1
        L = 0.54
        if ph < 0.5:
            return V((0, -L / 2 + L * ph * 2, 0))
        u = (ph - 0.5) * 2
        e = u * u * (3 - 2 * u)
        return V((key[0] * 0.03 * math.sin(math.pi * u), L / 2 - L * e, 0.16 * math.sin(math.pi * u)))

    p = pose(
        -0.05,
        -0.07 + 0.018 * S(t, 2),
        7 + 2.5 * S(t, 2, 0.2),
        5 * S(t),
        foot=ft,
        head=(-14 + 3 * S(T, 2, 0.1), -5 * S(t) + 3 * S(T)),
        rear=8 * S(t, 1, 0.25),
        ry=3 * S(t, 1, 0.1),
    )
    pulse(p, T, 2, 0.16)
    writhe(p, T, 4, 15, 9)
    sway(p, t, 1, 12, 34)
    for i in range(4):
        q = T * 2 - 0.25 * ORDER[i]
        a, b, c = snap(q % 1), snap((q - 0.05) % 1), snap((q - 0.10) % 1)
        petal(p, i, 4 + 62 * a, -14 + 42 * b, -26 + 66 * c, 6 * S(T, 2, 0.25 * i))
    return p


EYE_ = V((0, -1.12, 1.62))
LOOK = (
    V((0, -0.30, 1.16)) - EYE_
).normalized()  # where the game puts her eye and what it makes her look at (src/game/mold.ts take, labs.ts grasp)


def mouth_at(p, target):
    """Shift the body so that the middle of the mouth is at a world point, feet after that."""
    p.T["body"] = p.T.get("body", V((0, 0, 0))) + V(target) - p.at("head", MO)
    return stand(p)


def grab(u):
    """0 crouches, .10 jumps, .34 its mouth is round her face; then the petals fold in from outside, one by one, and it does not let go."""
    a = ready(0, 0.5)
    c = pose(0.10, -0.16, -8, 0, head=(8, 0), rear=-14, spread=1.05)
    k = ease((u - 0.10) / 0.22)
    g = ease((u - 0.36) / 0.8)
    sh = ease((u - 0.22) / 0.15)
    s1, s2, s3 = math.sin(u * 83), math.sin(u * 127 + 1), math.sin(u * 59 + 2)
    for i in range(4):
        petal(c, i, 10, -10, -20)
    hug = lambda key: (
        V((-key[0] * (0.20 + 0.06 * g), -0.60 - 0.10 * g, 1.06 + 0.05 * s1 * sh * 0.2))
        if key[1] == 0
        else V((0, (0.02 if key[1] == 1 else -0.10) * k, 0))
    )
    e = pose(
        rx=-46 + 1.1 * s3 * sh,
        rz=1.2 * s2 * sh,
        foot=hug,
        head=(16 - 1.0 * s1 * sh, 1.6 * s2 * sh),
        rear=24 + 2 * s3 * sh,
        ry=1.0 * s1 * sh,
    )
    d = keys([(0, 0.62), (0.34, 0.44), (0.55, 0.40), (1.2, 0.315)], u)
    mouth_at(e, EYE_ + LOOK * d + V((0.0035 * s2 * sh, 0, 0.0035 * s1 * sh)))
    for i in range(4):
        w = ease((u - 0.40 - 0.10 * i) / 0.22)
        f_ = math.sin(u * 21 - i * 1.6) * sh
        petal(
            e,
            i,
            76 - 22 * w + 4 * f_ + 1.2 * s1 * sh,
            34 - 46 * w + 9 * math.sin(u * 21 - i * 1.6 - 0.7) * sh,
            30 - 52 * w + 14 * math.sin(u * 21 - i * 1.6 - 1.4) * sh + 2.5 * s2 * sh,
            7 * math.sin(u * 9 + i * 1.6),
        )
    for q in (a, c, e):
        pulse(q, u, 2.2, 0.20)
    writhe(e, u, 3.1, 17, 16 + 8 * g)
    sway(e, u, 3, 14, 20 * (1 - g))
    for g_ in range(6):
        e.move(f"throat{g_}", y=-0.030 * g - 0.012 * math.sin(u * 19 + g_))
    m = ease(u / 0.10)
    p = a.mix(c, m) if u < 0.10 else c.mix(e, k)
    lift = k
    lf = lambda key: hug(key) * lift + V((0, 0, 0))
    p.foot = (lf, 1.05 * m * (1 - k) + 1.0 * (1 - m) + 1.0 * k if u >= 0.10 else 1 + 0.05 * m)
    return stand(p)


def flinch(t):
    """Burned: the petals clench over the mouth and spring apart again, everything shivers."""
    s = S(t, 6) * 0.6 + S(t, 11, 0.3) * 0.4
    cl = 0.5 + 0.5 * S(t, 2, 0.1)
    p = pose(
        0.04,
        -0.24 + 0.008 * s,
        10 + 1.2 * s,
        3 * S(t, 5),
        spread=0.72 + 0.015 * s,
        head=(-16 + 3 * s + 6 * cl, 3 * S(t, 7)),
        rear=-20 + 3 * cl,
    )
    pulse(p, t, 4, 0.18)
    writhe(p, t, 5, 16, 10 * (1 - cl))
    sway(p, t, 3, 10)
    for i in range(4):
        e = 0.5 + 0.5 * S(t, 2, 0.1 - 0.10 * i)
        petal(
            p,
            i,
            58 - 46 * e + 4 * S(t, 11, 0.2 * i),
            30 - 52 * e + 5 * S(t, 9, 0.3 * i),
            34 - 78 * e + 8 * S(t, 13, 0.2 * i),
            9 * S(t, 2, 0.25 * i),
        )
    return p


N = 120
r.action("fold", [fold(i / N) for i in range(N + 1)])
r.action("open", [opening(i / 30) for i in range(19)])
N = 27
r.action("crawl", [crawl(i / N) for i in range(N + 1)])
r.action("grab", [grab(i / 30) for i in range(37)])
N = 30
r.action("flinch", [flinch(i / N) for i in range(N + 1)])
N = 60
r.action("ready", [ready(i / N) for i in range(N + 1)])
r.rest()
C_ = (0, 0, 0.5)
seen = lambda fr: (f"grab_seen{fr}", tuple(EYE_), tuple(EYE_ + LOOK), "grab", fr, 25)
face = lambda cl, fr: (f"{cl}_mouth{fr}", (0.35, -1.35, 0.95), (0, -0.25, 0.66), cl, fr, 60)
shots = [
    ("fold", (1.2, -2.0, 1.0), C_, "fold", 0, 50),
    ("ready", (1.1, -1.9, 1.0), C_, "ready", 0, 50),
    ("side", (2.4, -0.1, 0.8), C_, "crawl", 3, 50),
    ("grab", (1.9, -2.0, 1.4), (0, -0.4, 0.9), "grab", 30, 45),
    ("front", (0, -1.7, 1.2), C_, "open", 18, 45),
    ("flinch", (1.3, -1.8, 1.2), C_, "flinch", 5, 50),
    face("crawl", 0),
    face("crawl", 4),
    face("crawl", 8),
    face("crawl", 12),
    face("flinch", 6),
    seen(8),
    seen(20),
    seen(36),
]
finish("mold", budget=18000, samples=32, look=C_, dist=2.6, clips=True, shots=shots, views=())
