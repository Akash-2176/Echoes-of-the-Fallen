"""The Echo as the finder shows it: an empty gown that hangs in the air, wet hair, and where the face was a hollow hung with folds of skin.
Looked at: the hooded plaster figures of St. George in Lukova (cloth that keeps the shape of somebody who is not there), long-stay hospital gowns, stage curtains in swags.
Front -Y, 1.95 m, the threads end 0.15 above the floor. Clips: drift (loop 3 s), call (loop 2.4 s, the right arm beckons), burnt (1.1 s, once), take (1.3 s, once, made for an eye 1.1 m in front and 1.62 m up).
Bones: gown0..7 a-d (cloth), hair0..5 a,b, swag0..6 (folds of the face), jaw, blank (the smooth face that comes out of the hollow in `take`). `at_face` sits in the middle of the hollow."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _monsterkit import *

start()
rnd = np.random.RandomState(7)
# ---------------------------------------------------------------- head, built upright and then bowed
HX = Matrix.Translation((0, -0.105, 1.765)) @ Matrix.Rotation(math.radians(24), 4, "X")  # +x lowers the brow (front is -Y)
hp = lambda x, y, z: HX @ V((x, y, z))
hd3 = HX.to_3x3()
h = Field((-0.125, -0.150, -0.215), (0.125, 0.135, 0.165), 0.0026)
h.add(ell((0, 0.012, 0.038), (0.078, 0.100, 0.106)))
h.add(ell((0, -0.018, -0.075), (0.056, 0.062, 0.092)), 0.05)
h.add(limb([(0, 0.030, -0.09, 0.036), (0, 0.050, -0.20, 0.032)]), 0.03)
h.add(
    limb(
        [
            (
                0.062 * math.sin(a),
                -0.068 + 0.020 * abs(math.sin(a)) + 0.018 * (math.cos(a) < 0) * 0,
                -0.022 + 0.106 * math.cos(a),
                0.0125,
            )
            for a in np.linspace(0, 2 * math.pi, 17)
        ],
        n=2,
    ),
    0.016,
)  # the rim: skin rolled in


def pleat(x, y, z):
    a = np.arctan2(z + 0.022, x)
    d = np.sqrt((x / 0.062) ** 2 + ((z + 0.022) / 0.106) ** 2)
    return 0.0032 * np.sin(a * 19 + 2 * np.sin(a * 3)) * sstep(0.8, 1.0, d) * sstep(1.75, 1.15, d) * sstep(-0.01, -0.045, y)


h.disp(pleat)
h.cut(ell((0, -0.104, -0.022), (0.049, 0.120, 0.093)), 0.010)
h.cut(ell((0, -0.045, -0.020), (0.043, 0.055, 0.080)), 0.012)
for i in range(5):
    h.disp(
        lambda x, y, z, i=i: 0.0022
        * np.sin(np.sqrt(x * x * 4 + (z + 0.02) ** 2) * 260)
        * (y < -0.0)
        * (np.sqrt((x / 0.05) ** 2 + ((z + 0.022) / 0.095) ** 2) < 0.95)
        / 5
    )
head = h.mesh("head", [(lambda P: P[:, 1] < -0.02, 1900), (None, 350)]).normals()
# folds: seven swags of loose skin, each hung from both sides of the rim
swv, swf, swu, swi, swe = [], [], [], [], []
ZS = [0.064, 0.041, 0.018, -0.006, -0.030, -0.055, -0.081]
SAG = [0.012, 0.017, 0.021, 0.024, 0.024, 0.021, 0.017]
for i, (z0, sg) in enumerate(zip(ZS, SAG)):
    w = 0.056 * math.sqrt(max(0.05, 1 - ((z0 + 0.022) / 0.108) ** 2))
    n, m_ = 13, 5
    q0 = len(swv)
    for a in range(n):
        u = -1 + 2 * a / (n - 1)
        k = 1 - u * u
        rip = 0.0035 * math.sin(u * 9 + i * 2.1) * k
        c = V(
            (
                w * 1.04 * u,
                -0.070 + (0.020 + 0.006 * (i % 2) + 0.010 * math.sin(math.pi * i / 6)) * k + 0.012 * abs(u) ** 3,
                z0 - sg * k + rip,
            )
        )
        H_ = 0.0165 * (0.55 + 0.45 * k)
        for j in range(m_):
            g = 2 * math.pi * j / m_
            y_ = math.cos(g) * 0.0040
            z_ = math.sin(g) * H_
            swv.append(tuple(c + V((0, y_ - 0.34 * (-z_) * (1 if z_ < 0 else 0.5) * -1 * (-1), z_))))
            swu.append(u)
            swi.append(i)
            swe.append(math.sin(g))
    swf += [
        (q0 + a * m_ + j, q0 + a * m_ + (j + 1) % m_, q0 + (a + 1) * m_ + (j + 1) % m_, q0 + (a + 1) * m_ + j)
        for a in range(n - 1)
        for j in range(m_)
    ] + [tuple(range(q0, q0 + m_))[::-1], tuple(range(q0 + (n - 1) * m_, q0 + n * m_))]
swag = outward(mesh("folds", swv, swf, "walker", True))
swu, swi, swe = np.array(swu), np.array(swi), np.array(swe)
# strings from fold to fold
ST = Strands()
STB = []
for i, x in (
    (0, -0.020),
    (0, 0.012),
    (1, 0.024),
    (1, -0.006),
    (2, -0.026),
    (2, 0.010),
    (3, 0.022),
    (3, -0.012),
    (4, 0.004),
    (4, -0.020),
):
    j = min(6, i + 2)
    a, b = [V((x * (1 if e else 0.9), -0.054, ZS[q] - SAG[q] * (1 - (x / 0.05) ** 2))) for e, q in enumerate((i, j))]
    ST.add([a.lerp(b, t) + V((0, 0.010 * math.sin(math.pi * t), 0)) for t in np.linspace(0, 1, 5)], 0.0016, 1.0, 3, tip=1.0)
    STB.append((i, j))
strings = ST.mesh("face_strings")
b_ = Field((-0.06, -0.05, -0.09), (0.06, 0.06, 0.09), 0.0022)  # the blank face
b_.add(ell((0, 0.012, 0.008), (0.042, 0.040, 0.062)))
b_.add(ell((0, 0.006, -0.030), (0.030, 0.033, 0.040)), 0.03)
b_.add(limb([(0, -0.030, 0.014, 0.004), (0, -0.036, -0.008, 0.006)]), 0.02)
b_.cut(ell((0.017, -0.040, 0.014), (0.0125, 0.021, 0.0115)), 0.010, True)
b_.cut(ell((0, -0.040, -0.038), (0.014, 0.016, 0.0085)), 0.008)
blank = b_.mesh("blank", 620).normals()
BL0 = V((0, 0.010, -0.020))
# ---------------------------------------------------------------- arms: thin, wet, too long in the hands
SH, EB, WR = V((0.158, -0.020, 1.500)), V((0.222, 0.035, 1.165)), V((0.232, -0.075, 0.850))
HD = V((0.02, -0.22, -1)).normalized()
hs, J, FR = hand(
    WR,
    HD,
    (0.15, -1, 0.1),
    L=0.235,
    palm=0.098,
    width=0.074,
    flen=(0.50, 0.56, 0.53, 0.43),
    r=0.0062,
    bony=1.1,
    curl=13,
    splay=(4, 1, -3, -8),
    thick=0.72,
    tipr=0.55,
)
f = Field((0.10, -0.24, 0.56), (0.34, 0.12, 1.56), 0.0027)
f.add(
    limb(
        [
            (*SH.lerp(EB, 0.06), 0.016),
            (*SH.lerp(EB, 0.12), 0.021),
            (*SH.lerp(EB, 0.3), 0.021),
            (*SH.lerp(EB, 0.7), 0.0165),
            (*SH.lerp(EB, 0.93), 0.0175),
            (*EB, 0.0205),
        ]
    ),
    0.02,
)
f.add(
    limb([(*EB, 0.0200), (*EB.lerp(WR, 0.18), 0.0195), (*EB.lerp(WR, 0.5), 0.0145), (*EB.lerp(WR, 0.9), 0.0125), (*WR, 0.0150)]),
    0.010,
)
f.add(ell(EB + V((0.004, 0.014, 0)), (0.012, 0.012, 0.016)), 0.010)
f.add(hs[-3:], 0.010)
f.add([q for i, q in enumerate(hs[:-3]) if i % 2], 0.007)
f.add([q for i, q in enumerate(hs[:-3]) if not i % 2], 0.0025)
ax_ = (WR - EB).normalized()
f.disp(lambda x, y, z: 0.0012 * np.sin(x * 160 + z * 30) * np.sin(z * 75 - y * 90))
arm = f.mesh("arm_l", [(lambda P: P[:, 2] < 0.87, 1450), (None, 420)]).normals()
# ---------------------------------------------------------------- the gown
PZ = [
    (1.600, 0.062, 0.058, -0.030),
    (1.592, 0.078, 0.066, -0.026),
    (1.570, 0.118, 0.078, -0.016),
    (1.535, 0.160, 0.088, -0.008),
    (1.49, 0.182, 0.096, 0),
    (1.40, 0.172, 0.102, 0.004),
    (1.28, 0.156, 0.098, 0.006),
    (1.14, 0.156, 0.104, 0.008),
    (1.00, 0.172, 0.122, 0.010),
    (0.82, 0.196, 0.150, 0.014),
    (0.62, 0.220, 0.178, 0.018),
    (0.42, 0.238, 0.200, 0.022),
    (0.20, 0.250, 0.216, 0.026),
]
prof = lambda z: [np.interp(-z, [-q[0] for q in PZ], [q[i] for q in PZ]) for i in (1, 2, 3)]


def wall(a, z, off=0.0):
    """A point of the cloth: folds grow from nothing at the shoulders to deep pleats at the hem."""
    rx, ry, cy = prof(z)
    k = sstep(1.46, 0.70, z)
    fo = (
        (0.030 * np.sin(a * 9 + 1.1 * np.sin(a * 2 + 0.5) + (1.4 - z) * 0.9) + 0.013 * np.sin(a * 17 + 2 + z * 3)) * k
        + 0.006 * np.sin(a * 5 + z * 9) * sstep(1.55, 1.40, z)
        + 0.0055 * np.sin(z * 40 + a * 4) * np.exp(-(((z - 1.10) / 0.12) ** 2))
    )
    q = 1 + fo / np.maximum(rx, 0.05) * 0.9
    return np.array(
        [(rx + off) * np.cos(a) * q, cy + (ry + off) * np.sin(a) * q, z + 0.012 * np.sin(a * 2) * sstep(1.59, 1.5, z) * 0]
    )


NG = 15
COL = 4
LEN = rnd.uniform(0.20, 0.50, NG)
LEN[[1, 4, 8, 12]] = (0.62, 0.22, 0.60, 0.21)
SL = rnd.uniform(0.48, 0.92, NG)
gv, gf, ends = [], [], []
for g in range(NG):
    a0, a1 = 2 * math.pi * g / NG, 2 * math.pi * (g + 1) / NG
    z1 = LEN[g]
    s0 = max(SL[g], z1 + 0.10)
    s1 = max(SL[(g + 1) % NG], z1 + 0.10)
    zs = np.concatenate([[q[0] for q in PZ[:6]], np.linspace(1.33, z1, 14)])
    q0 = len(gv)
    am = (a0 + a1) / 2
    for j, z in enumerate(zs):
        for i in range(COL + 1):
            u = i / COL
            a = a0 + (a1 - a0) * u
            e = sstep(s0, s0 - 0.30, z) if u < 0.5 else sstep(s1, s1 - 0.30, z)
            e2 = sstep(z1 + 0.16, z1, z)
            nar = 1 - 0.30 * e * abs(2 * u - 1) - 0.62 * e2**1.5
            a = am + (a - am) * nar
            zz = z + (0.030 * math.sin(i * 2.3 + g) * e2 if j == len(zs) - 1 else 0)
            gv.append(tuple(wall(a, zz)))
    W_ = COL + 1
    gf += [
        (q0 + j * W_ + i, q0 + j * W_ + i + 1, q0 + (j + 1) * W_ + i + 1, q0 + (j + 1) * W_ + i)
        for j in range(len(zs) - 1)
        for i in range(COL)
    ]
    ends.append((q0 + (len(zs) - 1) * W_, W_, am, z1))
gown = mesh("gown", gv, gf, "walker", True)
bm = bmesh.new()
bm.from_mesh(gown.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
if sum(q.calc_center_median().x * q.normal.x for q in bm.faces) < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(gown.data)
bm.free()
md = gown.modifiers.new("s", "SOLIDIFY")
md.thickness = 0.0035
md.offset = -1
apply(gown)
gown.data.shade_smooth()
TH = Strands()  # threads from the torn ends down to 0.15 above the floor, and the ties
for q0, W_, am, z1 in ends:
    for k in range(4):
        p = V(gv[q0 + int(rnd.randint(1, W_ - 1))])
        L = min(p.z - 0.15, rnd.uniform(0.10, 0.42))
        d = V((math.cos(am), math.sin(am), 0)) * rnd.uniform(-0.03, 0.03)
        TH.add(
            [
                p
                + V((0, 0, 0.015))
                + V((d.x * t + 0.006 * math.sin(t * 9 + k), d.y * t + 0.006 * math.cos(t * 7 + k), -(L + 0.015) * t))
                for t in np.linspace(0, 1, 6)
            ],
            rnd.uniform(0.0018, 0.0040),
            0.6,
            3,
            tip=0.15,
        )
threads = TH.mesh("threads")


def sleeve():
    """A short wide sleeve; its beginning lies inside the shoulder of the gown."""
    o_ = []
    D = (EB - SH).normalized()
    n = 18
    ctr = [
        V((0.070, -0.004, 1.470)),
        V((0.118, -0.010, 1.485)),
        SH + V((-0.006, 0.004, -0.016)),
        SH + D * 0.055,
        SH + D * 0.115,
        SH + D * 0.175,
        SH + D * 0.235,
    ]
    R_ = (0.030, 0.050, 0.056, 0.060, 0.066, 0.074, 0.083)
    for j, c in enumerate(ctr):
        d = (ctr[min(j + 1, 6)] - ctr[max(j - 1, 0)]).normalized()
        B_ = d.cross(V((0, 1, 0))).normalized()
        A2 = d.cross(B_)
        for i in range(n):
            a = 2 * math.pi * i / n
            q = R_[j] * (1 + 0.10 * math.sin(a * 5 + j * 0.5) * min(1, j / 5))
            e = (0.022 * math.sin(i * 2.7) + 0.012 * math.sin(i * 5.1)) if j == 6 else 0
            o_.append(tuple(c + d * e + B_ * q * math.cos(a) + A2 * q * 0.86 * math.sin(a)))
    fa = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(6) for i in range(n)]
    o = outward(mesh("sleeve_l", o_, fa, "walker", True))
    m = o.modifiers.new("s", "SOLIDIFY")
    m.thickness = 0.0035
    m.offset = -1
    apply(o)
    o.data.shade_smooth()
    return o


slv = sleeve()
# ---------------------------------------------------------------- wet hair
for o in (head.o, swag, strings):
    o.data.transform(HX)
blank.o.data.transform(HX @ Matrix.Translation(BL0))
sc = tree(head.o)
HR = Strands()
HB = []


def fall(px, py, pz, L, off=0.004, spread=0.0):
    """From the scalp down: along the skull as long as there is skull, then straight to the floor."""
    p = hp(px, py, pz)
    loc, nn, _, _ = sc.find_nearest(p)
    q = loc + nn * off
    P = [q - nn * 0.008]
    v = V((nn.x * 0.5, nn.y * 0.5, -0.2))
    s = 0.030
    n = int(L / s)
    for k in range(n):
        v = (v * 0.62 + V((0, 0, -1)) * 0.38).normalized()
        q = q + v * s
        loc, nn, _, d = sc.find_nearest(q)
        if (q - loc).dot(nn) < off:
            q = loc + nn * off
        rx, ry, cy = prof(min(q.z, 1.6))
        e = math.sqrt((q.x / (rx + 0.030)) ** 2 + ((q.y - cy) / (ry + 0.034)) ** 2)
        if q.z < 1.60 and e < 1:
            q.y = cy + math.copysign((ry + 0.036) * math.sqrt(max(0, 1 - (q.x / (rx + 0.030)) ** 2)), py + 0.010)
        P.append(q.copy())
    return [P[0]] + P[1:-1:2] + [P[-1]]


for i in range(110):
    a = i * 2.39996
    r_ = 0.96 * math.sqrt((i + 0.5) / 110)
    px = 0.078 * r_ * math.sin(a)
    py = 0.018 + 0.094 * r_ * math.cos(a)
    phi = abs(math.degrees(math.atan2(px, -(py - 0.018))))
    if phi < 58 and r_ > 0.25:
        continue  # parted: the hollow stays free
    P = fall(
        px * 1.02, py, 0.145 - 0.055 * r_ * r_, rnd.uniform(0.26, 0.60) * (1 if phi > 85 else 0.8), 0.0025 + 0.008 * rnd.rand()
    )
    if len(P) > 10:
        P = P[:2] + P[2:-1:2] + [P[-1]]
    h_ = rnd.uniform(-1, 1, 3)
    P = [
        q + V((h_[0] * 0.012 * math.sin(j * 1.3 + h_[1] * 5), h_[2] * 0.010 * math.sin(j * 1.1 + 2), 0)) * (j / len(P))
        for j, q in enumerate(P)
    ]
    HR.add(P, rnd.uniform(0.0044, 0.0100), 0.30, 3, tip=0.06, root=0.4, side=(1, 0, 0) if abs(px) < 0.045 else (0, 1, 0))
    HB.append(math.atan2(P[-1].y - HX.translation.y + 0.02, P[-1].x))
for x0, L in ((-0.024, 0.34), (0.033, 0.24), (-0.042, 0.42)):
    P = fall(x0, -0.080, 0.105, L, 0.010)
    HR.add(P, 0.0022, 0.5, 3, tip=0.1, side=(1, 0, 0))
    HB.append(-math.pi / 2 + x0 * 6)  # single strands across the hollow
hair = HR.mesh("hair")
cap = Field((-0.11, -0.13, -0.09), (0.11, 0.14, 0.17), 0.0032)
cap.add(ell((0, 0.008, 0.041), (0.0870, 0.1100, 0.1135)))
cap.cut(ell((0, -0.125, -0.030), (0.066, 0.100, 0.112)), 0.008)
cap.cut(rbox((0, 0, -0.13), (0.2, 0.2, 0.065), 0.002), 0.01)
cap.disp(lambda x, y, z: 0.0028 * np.sin(np.arctan2(x, 0.03 + np.abs(y)) * 26 + y * 30))
cap = cap.mesh("hair_cap", 460).normals()
cap.o.data.transform(HX)
# ---------------------------------------------------------------- skeleton
r = Rig("wraith_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False).bone("hips", "root", (0, 0.010, 0.98), (0, 0.008, 1.12)).bone(
    "spine", "hips", (0, 0.008, 1.12), (0, 0.004, 1.30)
).bone("chest", "spine", (0, 0.004, 1.30), (0, 0.010, 1.535)).bone("neck", "chest", (0, 0.010, 1.535), (0, -0.045, 1.675)).bone(
    "head", "neck", (0, -0.045, 1.675), hp(0, 0.01, 0.14)
)
r.bone("jaw", "head", hp(0, 0.0, -0.045), hp(0, -0.075, -0.125)).bone(
    "blank", "head", HX @ BL0, HX @ (BL0 + V((0, -0.05, 0))), up=(0, 0, 1)
)
for i in range(7):
    c = V((0, -0.075, ZS[i] - SAG[i]))
    r.bone(f"swag{i}", "head", HX @ c, HX @ (c + V((0, -0.02, 0))), up=(0, 0, 1))
GJ = (1.04, 0.82, 0.60, 0.38, 0.14)
GA = [2 * math.pi * k / 8 for k in range(8)]
for k, a in enumerate(GA):
    q = [V((prof(z)[0] * math.cos(a), prof(z)[2] + prof(z)[1] * math.sin(a), z)) for z in GJ]
    for j, n in enumerate("abcd"):
        r.bone(f"gown{k}{n}", "hips" if j == 0 else f'gown{k}{"abcd"[j-1]}', q[j], q[j + 1])
HA = [-math.pi * 0.72, -math.pi * 0.28, 0, math.pi, math.pi * 0.30, math.pi * 0.70]
HJ = (1.70, 1.52, 1.22)
for k, a in enumerate(HA):
    q = [V((0.095 * math.cos(a), -0.08 + 0.11 * math.sin(a), z)) for z in HJ]
    r.bone(f"hair{k}a", "head", q[0], q[1]).bone(f"hair{k}b", f"hair{k}a", q[1], q[2])
mx = lambda v: V((-v[0], v[1], v[2]))
for s, m in (("l", V), ("r", mx)):
    r.bone("clavicle_" + s, "chest", m((0.02, -0.005, 1.52)), m(SH)).bone(
        "upperarm_" + s, "clavicle_" + s, m(SH), m(EB), up=(0, -1, 0)
    ).bone("forearm_" + s, "upperarm_" + s, m(EB), m(WR), up=(0, -1, 0))
    hand_bones(r, J, WR, FR, s, "forearm_" + s, s == "r")
r.build()
r.HF = FR
r.elbow = V((0.1, 1, 0))
arm.bind(
    r,
    ["clavicle_l", "upperarm_l", "forearm_l", "hand_l"] + [x + str(k) + "_l" for x in FING + ("thumb",) for k in (1, 2, 3)],
    it=9,
)
Ps = points(slv)
t_ = np.clip(((Ps - np.array(SH)) @ np.array((EB - SH).normalized())) / 0.10 + 0.35, 0, 1)
t_ = t_ * sstep(0.10, 0.165, Ps[:, 0])
groups(slv, {"clavicle_l": 0.55 * (1 - t_), "chest": 0.45 * (1 - t_), "upperarm_l": t_})
arm_r = mirrored(arm.o, "arm_r")
slv_r = mirrored(slv, "sleeve_r")


def cloth_w(P):
    x, y, z = P.T
    cy = prof(z)[2]
    rx, ry, _ = prof(z)
    a = np.arctan2((y - cy) / ry, x / rx) % (2 * math.pi)
    W = {}
    low = sstep(1.12, 0.96, z)
    up = 1 - low
    ch = sstep(1.22, 1.38, z)
    sp = sstep(1.05, 1.18, z) * (1 - ch)
    arm_ = 0.55 * sstep(0.12, 0.175, np.abs(x)) * sstep(1.40, 1.48, z) * (z < 1.56)
    W["chest"] = up * ch * (1 - arm_)
    W["clavicle_l"] = up * ch * arm_ * (x > 0)
    W["clavicle_r"] = up * ch * arm_ * (x < 0)
    W["spine"] = up * sp
    W["hips"] = up * (1 - ch - sp)
    C = chain(z, GJ)
    k = a / (math.pi / 4)
    i0 = np.floor(k).astype(int) % 8
    w1 = k - np.floor(k)
    for j, n in enumerate("abcd"):
        for i in range(8):
            W[f"gown{i}{n}"] = low * C[j] * ((i0 == i) * (1 - w1) + ((i0 + 1) % 8 == i) * w1)
    return W


groups(gown, cloth_w(points(gown)))
Pt = points(threads)
top_ = np.zeros((TH.n, 3))
for i in range(TH.n):
    top_[i] = Pt[(TH.id == i) & (TH.t == 0)].mean(0)
Pt[:, :2] = top_[TH.id][:, :2]
groups(threads, cloth_w(Pt))


def head_local(P):
    return (P - np.array(HX.translation)) @ np.array(hd3)


def head_w(P):
    Q = head_local(P)
    nk = sstep(-0.115, -0.170, Q[:, 2]) * sstep(-0.02, 0.02, Q[:, 1])
    j = sstep(-0.040, -0.095, Q[:, 2] + 0.25 * (Q[:, 1] + 0.06)) * sstep(0.02, -0.03, Q[:, 1])
    return {"head": (1 - nk) * (1 - j), "neck": nk, "jaw": (1 - nk) * j}


W = head_w(points(head.o))
groups(head.o, W)
stick_ = lambda o, b: groups(o, {b: 1.0})
stick_(blank.o, "blank")
stick_(cap.o, "head")
mid = (1 - swu**2) ** 0.8
groups(
    swag,
    {
        **{f"swag{i}": mid * (swi == i) for i in range(7)},
        "head": (1 - mid) * (1 - (swi >= 5) * 0.8),
        "jaw": (1 - mid) * (swi >= 5) * 0.8,
    },
)
groups(
    strings,
    {
        f"swag{i}": sum(
            ((ST.id == n) * ((1 - ST.t) if a == i else ST.t if b == i else 0) for n, (a, b) in enumerate(STB)),
            np.zeros(len(ST.t)),
        )
        for i in range(7)
    },
)
Ph = points(hair)
ha = np.array(HB)[HR.id]
dz = Ph[:, 2]
hang = sstep(1.76, 1.62, dz)
C = chain(dz, HJ)
W = {"head": 1 - hang}
near = np.stack([np.abs((ha - a + math.pi) % (2 * math.pi) - math.pi) for a in HA], 1)
nk_ = near.argmin(1)
for k in range(6):
    for j, n in enumerate("ab"):
        W[f"hair{k}{n}"] = hang * C[j] * (nk_ == k)
groups(hair, W)
for o in (head.o, blank.o, cap.o, swag, strings, hair, gown, threads, arm.o, arm_r, slv, slv_r):
    r.attach(o)
FC = hp(0, -0.070, -0.022)
e_ = marker("at_face", FC, parent=r.o)
e_.parent_type = "BONE"
e_.parent_bone = "head"
bpy.context.view_layer.update()
e_.matrix_world = Matrix.Translation(FC)
bpy.context.view_layer.update()
# ---------------------------------------------------------------- colours
GW, GD, STN = lin("A3A89D"), lin("55584F"), lin("6E604A")


def gown_c(P, N):
    x, y, z = P.T
    a = np.arctan2(y, x)
    n = np.sin(a * 3 + z * 9) * np.sin(z * 17 - a * 2)
    c = np.repeat(GW[None], len(P), 0)
    c = blend(c, GD, 0.62 * sstep(0.80, 0.22, z + 0.06 * n))
    c = blend(
        c,
        STN,
        0.55 * np.exp(-(((z - 0.86 - 0.05 * np.sin(a * 4)) / 0.016) ** 2))
        + 0.30 * sstep(0.86, 0.80, z - 0.05 * np.sin(a * 4)) * sstep(0.3, 0.8, z)
        + 0.45 * sstep(0.55, 0.95, n) * (z < 1.3),
    )
    c = blend(c, lin("5E6E74"), 0.8 * (np.abs(z - 1.577) < 0.010))
    return c * (0.93 + 0.14 * (np.sin(z * 230) * np.sin(a * 70) > 0.55))[:, None]  # woven band at the neck, faint print


for o in (gown, slv, slv_r):
    set_tint(o, gown_c(points(o), None), "cloth")
set_tint(threads, blend(np.repeat(GW[None] * 0.8, len(TH.t), 0), GD * 0.7, TH.t), "cloth")
SK, SD, SV = lin("A9ACAA"), lin("6D7177"), lin("4B4A55")


def arm_c(P, N):
    z = P[:, 2]
    d = np.zeros(len(P))
    d = np.maximum(d, sstep(0.76, 0.60, z))
    vein = 0.35 * sstep(0.75, 0.97, np.sin(P[:, 0] * 150 + 3 * np.sin(z * 26) + P[:, 1] * 60)) * (z > 0.84)
    return blend(
        blend(np.repeat(SK[None], len(P), 0), SD, 0.35 * np.clip(np.sin(z * 37 + P[:, 0] * 61), 0, 1) + vein), SV * 0.7, 0.85 * d
    )


arm.tint(arm_c, "skin")
set_tint(arm_r, np.array([q.color[:3] for q in arm.o.data.color_attributes["tint"].data]), "skin")


def head_c(P, N):
    Q = head_local(P) if abs(P[:, 2].mean()) > 1 else P
    d = np.sqrt((Q[:, 0] / 0.052) ** 2 + ((Q[:, 2] + 0.022) / 0.096) ** 2)
    ins = (d < 1) * sstep(-0.085, -0.045, Q[:, 1])
    return blend(blend(np.repeat(SK[None], len(P), 0), SD, 0.5 * sstep(1.5, 1.05, d)), lin("17120F"), np.clip(ins * 1.2, 0, 1))


head.tint(head_c, "skin")
set_tint(
    swag,
    blend(
        blend(np.repeat(SK[None] * 0.95, len(swu), 0), SV, 0.75 * np.clip(-swe, 0, 1)), SD * 0.55, 0.55 * mid + 0.15 * (1 - mid)
    ),
    "skin",
)
set_tint(strings, np.repeat(SK[None] * 0.8, len(ST.t), 0), "skin")
set_tint(blank.o, np.repeat(lin("B9BAB4")[None], len(blank.o.data.vertices), 0), "skin")
HK = lin("0D0C0E")
set_tint(
    hair,
    blend(np.repeat(HK[None], len(HR.t), 0), lin("2C2827"), 0.55 * np.random.RandomState(1).rand(HR.n)[HR.id] * (1 - 0.4 * HR.t)),
    "gloss",
    True,
)
cap.tint(lambda P, N: np.repeat(HK[None], len(P), 0), "gloss")


# ---------------------------------------------------------------- movement
def face(p, open_=0.0, breath=0.0, ph=0.0, sing=0.0, jaw=0.0, blank_=0.0, twist=0.0):
    """open_ 0..1.2 draws the folds apart; breath: a wave that is sucked in from the brow to the chin; sing: the middle folds part like lips; blank_ 0..1 brings the smooth face out."""
    H = hd3
    for i in range(7):
        w = S1(ph, 1, -i * 0.13)
        d = (3 - i) / 3
        up = open_ * (0.046 * d + (0.012 if i == 3 else 0) * 0) + sing * 0.016 * (
            1 if i < 3 else -1 if i > 3 else -0.4
        ) * math.exp(-(((i - 3) / 1.6) ** 2))
        p.move(
            f"swag{i}",
            *(
                H
                @ V(
                    (
                        0.004 * twist * math.sin(i * 2.0),
                        -0.007 * breath * w - 0.012 * open_ * abs(d) + 0.010 * open_,
                        up + 0.0035 * breath * w,
                    )
                )
            ),
        )
        p.r(f"swag{i}", x=(26 * breath * w * 0.5 - 38 * open_ * d), z=twist * 4 * math.sin(i * 1.7))
    p.r("jaw", x=jaw)
    p.move("blank", *(H @ V((0, -0.088 * blank_, -0.004 * blank_))))
    return p


def cloth(p, t, k=1, amp=(2.5, 4, 6, 8), back=(0, 0), flare=(0, 0, 0, 0), ph=0.0, still=1.0):
    """A wave runs down the gown and round it. back: where the hem trails to (degrees, x and y)."""
    for i, a in enumerate(GA):
        for j, n in enumerate("abcd"):
            o = V((math.cos(a), math.sin(a), 0))
            q = (
                o * (flare[j] + amp[j] * 0.55 * S1(t, k, ph - 0.16 * j - 0.18 * math.cos(a - 1)))
                + V((back[0], back[1], 0)) * (0.55, 0.75, 0.55, 0.35)[j]
                + V(
                    (
                        amp[j] * 0.5 * S1(t, k, ph + 0.3 - 0.15 * j),
                        amp[j] * 0.4 * S1(t, k, ph + 0.05 - 0.15 * j + 0.1 * math.sin(a)),
                        0,
                    )
                )
            )
            p.Q[f"gown{i}{n}"] = lean(q)


def locks(p, t, k=1, amp=5, back=(0, 0), wide=0.0):
    """Hair hangs down whatever the head does, and lags behind."""
    for i, a in enumerate(HA):
        for j, n in enumerate("ab"):
            v = (
                V((back[0], back[1], 0)) * (1, 0.6)[j]
                + V((math.cos(a), math.sin(a), 0)) * (wide + amp * 0.3 * S1(t, k, -0.15 * j + 0.13 * i))
                + V((amp * 0.6 * S1(t, k, 0.2 - 0.18 * j), amp * 0.6 * S1(t, k, -0.18 * j + 0.05 * i), 0))
            )
            p.world(f"hair{i}{n}", lean(v))


REST = {"l": WR, "r": mx(WR)}


def body(t, bob=1.0, k=1):
    p = Pose(r)
    b = S1(t, k)
    p.move("hips", x=0.010 * S1(t, k, 0.2) * bob, y=0, z=0.018 * b * bob).r("hips", y=1.5 * S1(t, k, 0.1) * bob)
    p.r("spine", x=2 + 1.2 * S1(t, k, -0.1) * bob).r("chest", x=3 + 1.5 * S1(t, k, -0.2) * bob, z=2 * S1(t, k, 0.3) * bob).r(
        "neck", x=2 + 2 * S1(t, k, -0.3) * bob
    ).r("head", x=2 * S1(t, k, -0.4) * bob, y=3 * S1(t, k, 0.15) * bob)
    return p


def hang_arm(p, s, t, k=1, fwd=0.0, amp=1.0):
    m = 1 if s == "l" else -1
    p.r("upperarm_" + s, x=-8 - fwd + 4 * amp * S1(t, k, 0.1 + 0.2 * m), y=m * (-3 + 2 * amp * S1(t, k, 0.3))).r(
        "forearm_" + s, x=-14 - fwd * 0.8 + 5 * amp * S1(t, k, -0.05 + 0.2 * m)
    ).r("hand_" + s, x=10 + 8 * amp * S1(t, k, -0.2 + 0.2 * m))
    fingers(p, s, 10, -1, 8, wave=lambda i: 6 * amp * S1(t, k, -0.10 * i + 0.2 * m))
    return p


def drift(t):
    p = body(t)
    face(p, 0.05 + 0.05 * S1(t, 2, 0.1), 1.0, t * 2, 0.15 + 0.15 * S1(t, 1, 0.4), 2 + 2 * S1(t, 2), 0, 0.5 * S1(t))
    cloth(p, t, 1, back=(0, 11))
    [hang_arm(p, s, t) for s in "lr"]
    locks(p, t, 1, 5, (0, 5))
    return p


def call(t):
    """The head comes up, the folds in the middle part as if they spoke a name, and one hand asks you to come nearer, finger by finger."""
    u = loop_spline([(0, 0), (0.16, 0.75), (0.32, 1), (0.62, 1), (0.80, 0.35)], t)
    p = body(t, 0.8)
    v = max(0, u)
    p.r("neck", x=-9 * v).r("head", x=-15 * v, y=9 * v, z=-3 * v)
    s_ = max(0, S1(t, 3, -0.05))
    face(p, 0.10 + 0.16 * v + 0.10 * v * s_, 0.8, t * 2, 0.5 * v + 0.7 * v * s_, 4 + 11 * v * (0.4 + 0.6 * s_))
    cloth(p, t, 1, (2, 3.5, 5, 7), (0, 4))
    hang_arm(p, "l", t)
    q = hang_arm(body(t, 0.8), "r", t)
    p.r("clavicle_r", z=6 * v, x=-4 * v)
    bk = max(0, S1(t, 2, 0.02)) ** 0.8 * v
    hang_arm(p, "r", t)
    a = Pose(r, p)
    a.hand_to(
        "r", (-0.185, -0.415 + 0.055 * bk, 1.300 + 0.03 * bk), (-0.55, 0.55, -1), (0.10, -1, 0.25 + 0.55 * bk), (0.15, 0.20, 1)
    )
    g = p.mix(a, ease(v))
    fingers(
        g,
        "r",
        10 + (4 - 10) * v,
        -2 * v,
        8,
        wave=lambda i: 6 * (1 - v) * S1(t, 1, -0.10 * i - 0.2) + 62 * max(0, S1(t, 2, 0.02 - 0.045 * i)) ** 0.7 * v,
    )
    locks(g, t, 1, 4, (0, 2))
    return g


def burnt(u):
    """The light takes the face off: head back, arms up before it, the folds clench; then it goes to pieces like burning paper, drawn upwards into itself."""
    a = drift(0)
    k = ease(u / 0.10)
    m = ease((u - 0.12) / 0.22)
    c = ease((u - 0.42) / 0.62)
    sh = math.sin(u * 97) * (1 - c * 0.6) * k
    p = body(0, 0)
    p.move("hips", y=0.10 * k + 0.16 * c, z=0.05 * k - 0.10 * c, x=0.004 * sh).r("hips", x=-4 * k + 16 * c, z=8 * c).r(
        "spine", x=-9 * k * (1 - m) + 20 * m + 8 * c
    ).r("chest", x=-12 * k * (1 - m) + 20 * m + 12 * c, z=-14 * c + 1.5 * sh).r("neck", x=-20 * k * (1 - m) + 16 * m).r(
        "head", x=-26 * k * (1 - m) + 20 * m, z=22 * m - 10 * c + 2 * sh, y=12 * m
    )
    face(p, 1.0 * k * (1 - m), 0.6, u * 5, 0, 24 * k * (1 - m) - 6 * m, 0, 2 * sh)
    cloth(
        p,
        u,
        3,
        (3, 5, 7, 9),
        (0, -20 * k * (1 - m) + 6 * m),
        (14 * k * (1 - c) - 5 * c, 16 * k - 6 * c, 18 * k - 10 * c + 16 * c, 26 * k),
    )
    hf = p.at("head", FC)
    q = Pose(r, p)
    for s, m_ in (("l", 1), ("r", -1)):
        q.hand_to(s, hf + V((m_ * 0.075, -0.105, -0.075)), (m_ * 0.7, -0.35, -1), (-m_ * 0.45, 0.12, 1), (0, 1, 0.1))
    p = p.mix(q, ease((u - 0.05) / 0.20))
    for s in "lr":
        fingers(p, s, 34 * k * (1 - m) + 20 * m + 18 * c, 5 * (1 - m), 20)
    locks(p, u, 2, 6, (0, -26 * k * (1 - m) + 8 * m), 12 * k * (1 - m))
    return a.mix(p, k)


EYE_ = V((0, -1.10, 1.62))


def put_face(p, target):
    p.T["hips"] = V(target) - (p.at("head", FC) - p.T.get("hips", V((0, 0, 0))))
    return p


def take(u):
    """It comes in one long breath: the hands close round the head of whoever looks, the folds are drawn apart, and in the hollow there is a face without anything on it."""
    a = drift(0)
    g = ease(u / 0.42)
    o = ease((u - 0.22) / 0.42)
    bl = ease((u - 0.55) / 0.55)
    sh = math.sin(u * 88) * ease((u - 0.4) / 0.3)
    s2 = math.sin(u * 131 + 1) * ease((u - 0.4) / 0.3)
    p = body(0, 0)
    p.r("hips", x=16 * g).r("spine", x=8 * g).r("chest", x=6 * g).r("neck", x=-14 * g).r(
        "head", x=-40 * g + 5 * o, y=10 * math.sin(math.pi * min(1, u / 0.7)) + 0.8 * sh, z=1.0 * s2
    )
    dist = keys([(0, 1.0), (0.42, 0.50), (0.75, 0.34), (1.3, 0.225)], u)
    face(p, 0.05 + 1.05 * o, 0.5 + 0.5 * o, u * 2.4, 0, 3 + 26 * o + 1.5 * sh, bl * 1.0, 0.3 + sh * 0.4)
    put_face(p, V((0, 0, 0)))
    st = drift(0).at("head", FC)
    tg = EYE_ + V((0.003 * sh, dist, -0.03 + 0.003 * s2))
    base = st.lerp(tg, ease(u / 0.40))
    put_face(p, base)
    cloth(p, u, 1.6, (3, 5, 7, 10), (0, 26 * g - 10 * o), (0, 0, 2, 6))
    q = Pose(r, p)
    c = ease((u - 0.30) / 0.40)
    for s, m in (("l", 1), ("r", -1)):
        q.hand_to(
            s,
            EYE_ + V((m * (0.34 - 0.185 * c), 0.20 * (1 - c) + 0.165, -0.13 + (0.06 if s == "l" else 0.10) * c)),
            (m * 1, 0.3, -0.55),
            (-m * (0.10 - 0.02 * c), -1, 0.38),
            (-m, -0.15 - 0.1 * c, 0),
        )
    p = p.mix(q, ease((u - 0.02) / 0.30))
    for s in "lr":
        fingers(p, s, 4 + (26 if s == "l" else 23) * c, 7 * (1 - c), 6 + 14 * c, wave=lambda i: 5 * S1(u, 2.5, -0.1 * i) * c)
    locks(p, u, 1.5, 5, (0, 20 * g * (1 - o) + 4), 6 * o)
    return a.mix(p, ease(u / 0.08))


N = 90
r.action("drift", [drift(i / N) for i in range(N + 1)])
N = 72
r.action("call", [call(i / N) for i in range(N + 1)])
r.action("burnt", [burnt(i / 30) for i in range(34)])
r.action("take", [take(i / 30) for i in range(40)])
r.rest()
c_ = (0, 0, 1.02)
shots = [
    ("drift", (1.0, -3.1, 1.5), c_, "drift", 0, 50),
    ("back", (-1.3, 2.9, 1.5), c_, "drift", 30, 50),
    ("call", (0.6, -3.0, 1.5), c_, "call", 32, 50),
    ("face", (0.12, -0.95, 1.60), (0, -0.15, 1.70), "call", 30, 60),
]
single(r, "wraith")
finish("wraith", budget=20000, samples=32, look=c_, dist=3.4, clips=True, shots=shots, views=())
