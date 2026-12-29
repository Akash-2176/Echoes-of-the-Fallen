"""Shared by thomas, carl, vorne and helen: a head with many settings (nose, jaw, ears, age, hair), bare hands with nails, a body that sits,
and the small living movements. Built on art/characters/_kit.py and _head.py, which stay as they are.
Head space as in _head.py: z = 0 on the eye line, y = 0 through the ears, face towards -Y."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "characters"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *
import _head as H
import common
from types import SimpleNamespace as NS
from mathutils.bvhtree import BVHTree

EYE, ER = H.EYE, H.ER
I3 = Matrix.Identity(3)


def start():
    reset()
    bpy.context.scene.render.fps = 30
    bpy.context.scene.render.fps_base = 1
    mat("brow_hair", "4A372C", "matte")
    mat("lash", "17100E", "matte")
    mat("nail", "C99A88", "gloss")


mx = lambda v: V((-v[0], v[1], v[2]))


def tree(o):
    return BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons])


# ------------------------------------------------------------------ head
D_ = dict(
    skull=(0.0735, 0.0920, 0.0760),
    sky=0.014,
    skz=0.040,
    mid=(0.0625, 0.0600, 0.0830),
    fore=(0.0560, 0.0455, 0.0440),
    forey=-0.044,
    forez=0.040,
    jaw=[
        (0.0600, 0.000, -0.030, 0.0130),
        (0.0585, -0.014, -0.073, 0.0125),
        (0.0370, -0.056, -0.1045, 0.0120),
        (0.010, -0.0785, -0.1155, 0.0125),
    ],
    chin=((0, -0.0830, -0.1085), (0.0195, 0.0125, 0.0125)),
    cleft=0.0,
    cheek=((0.0400, -0.0620, -0.0290), (0.0190, 0.0185, 0.0170)),
    fat=0.0,
    hollow=0.0,
    temple=0.0,
    jowl=0.0,
    barrel=(0.0310, 0.0215, 0.0240),
    brow=1.0,
    browz=0.0,
    browy=0.0,
    nose=((0.0855, 0.0140, 0.0062), (0.0915, 0.0000, 0.0058), (0.0985, -0.0140, 0.0064), (0.1070, -0.0280, 0.0075)),
    ball=(0.1085, -0.0325, 0.0085, 0.0072),
    wing=(0.0105, 0.0066),
    nost=1.0,
    mz=-0.0636,
    mw=0.0225,
    lu=1.0,
    ll=1.0,
    droop=0.0,
    fold=1.0,
    lines=0.0,
    crow=0.0,
    bags=0.5,
    hood=0.0,
    up=0.0050,
    lo=0.0040,
    socket=1.0,
    ear=1.05,
    flare=24,
    earx=0.0695,
    neck=0.050,
    cords=0.0,
    adam=0.0,
    smile=0.0,
    jawk=1.0,
)


def head(tri, vox=0.00118, low=-0.170, split=(0.56, 0.22, 0.12, 0.10), **kw):
    """Returns the skin, the settings, and the field without ears (for the hair)."""
    p = NS(**{**D_, **kw})
    f = Field((0, -0.136, low), (0.102, 0.116, 0.130), vox)
    A = lambda sh, k=0.012: f.add(sh, k)
    C = lambda sh, k=0.004: f.cut(sh, k)
    A(ell((0, p.sky, p.skz), p.skull))
    A(ell((0, -0.030, -0.022), p.mid), 0.03)
    A(ell((0, p.forey, p.forez), p.fore), 0.03)
    A(limb(p.jaw), 0.026)
    A(ell(*p.chin), 0.018)
    A(ell(*p.cheek), 0.022)
    A(ell((0, -0.0735, p.mz + 0.0016), p.barrel), 0.020)
    A(ell((0, -0.0690, p.mz - 0.0230), (0.0290 * p.jawk, 0.0200, 0.0190)), 0.020)
    A(
        ell((0, -0.0420, -0.0990), (0.0370 * p.jawk, 0.0400, 0.0150), (-10, 0, 0)), 0.022
    )  # the bow of the teeth, the chin's root, the floor of the mouth
    if p.fat:
        A(ell((0.0370, -0.0610, -0.0560), (0.0190 * p.fat, 0.0190 * p.fat, 0.0230 * p.fat)), 0.024)  # full cheeks
    if p.jowl:
        A(
            ell((0.0385, -0.0500, -0.0960), (0.0085 + 0.004 * p.jowl, 0.0140, 0.0110 + 0.003 * p.jowl), (0, 0, 30)), 0.020
        )  # skin that hangs beside the chin
    b = p.brow
    Bz = p.browz
    By = p.browy
    if b:
        A(
            limb(
                [
                    (0.004, -0.0865 + By, 0.0165 + Bz, 0.0060 * b),
                    (0.024, -0.0880 + By, 0.0205 + Bz, 0.0066 * b),
                    (0.042, -0.0775 + By, 0.0170 + Bz, 0.0064 * b),
                    (0.055, -0.0560, 0.0060 + Bz, 0.0070 * b),
                ]
            ),
            0.018,
        )
    if p.hollow:
        C(
            ell((0.0560, -0.0560, -0.0560), (0.0100 + 0.006 * p.hollow, 0.0160, 0.0200), (0, 20, 38)), 0.026
        )  # below the cheek bone
    if p.temple:
        C(ell((0.0730, -0.0440, 0.0330), (0.0080 * p.temple, 0.0170, 0.0190), (0, 0, 40)), 0.022)
    C(ell((0.0305, -0.0960, 0.0005), (0.0165, 0.0125 * p.socket, 0.0120), (0, 0, 14)), 0.012)
    C(ell((0.0150, -0.0935, -0.0040), (0.0050, 0.0080, 0.0110)), 0.010)
    A(limb([(0, -y, z, r) for y, z, r in p.nose]), 0.012)
    A(ell((0, -0.0870, -0.0260), (0.0080, 0.0140, 0.0150)), 0.010)
    y, z, r, h = p.ball
    A(ell((0, -y, z), (r, r, h)), 0.006)
    wx, wr = p.wing
    wz = z - 0.0037
    wy = -y + 0.0110
    A(ell((wx, wy, wz), (wr, wr * 1.4, wr), (0, 0, 14)), 0.0055)
    A(ell((0, -y + 0.0070, wz - 0.0038), (0.0032, 0.0080, 0.0030)), 0.004)
    if p.nost:
        C(ell((wx * 0.55, wy - 0.0050, wz - 0.0050), (0.0030 * p.nost, 0.0050, 0.0030), (0, 0, 15)), 0.0022)
    C(
        limb(
            [
                (wx + wr * 0.7, wy + 0.001, wz + 0.0062, 0.0008),
                (wx + wr + 0.0008, wy + 0.004, wz, 0.0011),
                (wx + wr * 0.6, wy + 0.004, wz - 0.0060, 0.0008),
            ][wr < 0.0056 :]
        ),
        0.0030,
    )  # the wing stands clear of the cheek
    A(ell(EYE, (0.0142,) * 3), 0.0055)
    if p.hood:
        h = p.hood
        A(
            limb(
                [
                    (0.0180, -0.0880, 0.0095, 0.0020 * h),
                    (0.0310, -0.0893, 0.0108 - 0.0010 * h, 0.0028 * h),
                    (0.0440, -0.0815, 0.0070 - 0.0022 * h, 0.0030 * h),
                    (0.0500, -0.0740, 0.0020 - 0.0030 * h, 0.0020 * h),
                ]
            ),
            0.006,
        )  # upper lid gone slack, most at the outer end
    if p.bags:
        b = p.bags
        f.add(
            limb(
                [
                    (0.0180, -0.0862, -0.0072, 0.0018 * b),
                    (0.0310, -0.0885, -0.0112, 0.0028 * b),
                    (0.0430, -0.0820, -0.0078, 0.0018 * b),
                ]
            ),
            0.006,
        )
    if p.hood < 1:
        C(limb([(0.0190, -0.0900, 0.0070, 0.0009), (0.0310, -0.0915, 0.0100, 0.0011), (0.0440, -0.0830, 0.0068, 0.0010)]), 0.0022)
    if p.bags:
        C(
            limb(
                [
                    (0.0165, -0.0880, -0.0100, 0.0009),
                    (0.0300, -0.0905, -0.0160, 0.0011 * p.bags + 0.0004),
                    (0.0420, -0.0835, -0.0140, 0.0008),
                ]
            ),
            0.005,
        )
    f.cut(H.almond(up=p.up, lo=p.lo), 0.0008)
    if p.fold:
        g = p.fold
        C(
            limb(
                [
                    (wx + wr + 0.0020, wy + 0.003, wz + 0.0030, 0.0008 * g),
                    (0.0245, -0.0905, p.mz + 0.0190, 0.0013 * g),
                    (0.0300, -0.0840, p.mz + 0.0010, 0.0012 * g),
                    (0.0315, -0.0800, p.mz - 0.0130, 0.0006 * g),
                ]
            ),
            0.0070,
        )
    if p.jowl > 0.6:
        C(
            limb(
                [
                    (0.0265, -0.0830, p.mz - 0.0030, 0.0008),
                    (0.0290, -0.0800, p.mz - 0.0160, 0.0007 * p.jowl),
                    (0.0270, -0.0790, p.mz - 0.0290, 0.0004),
                ]
            ),
            0.0075,
        )  # line from the mouth down
    m = p.mz
    w = p.mw / 0.0225
    dr = p.droop
    C(ell((0, -0.1010, m + 0.0141), (0.0030, 0.0050, 0.0060)), 0.004)
    A(
        limb(
            [
                (0.0225 * w, -0.0838, m - 0.0004 - dr, 0.0016),
                (0.0140 * w, -0.0915, m + 0.0030, 0.0034 * p.lu),
                (0.0055, -0.0965, m + 0.0052 + 0.0004 * p.lu, 0.0042 * p.lu),
                (0, -0.0968, m + 0.0044, 0.0040 * p.lu),
            ]
        ),
        0.0035,
    )
    A(
        limb(
            [
                (0.0210 * w, -0.0840, m - 0.0019 - dr, 0.0016),
                (0.0120 * w, -0.0910, m - 0.0045, 0.0042 * p.ll),
                (0, -0.0945, m - 0.0057, 0.0051 * p.ll),
            ]
        ),
        0.0035,
    )
    C(ell((0, -0.0965, m - 0.0195), (0.0150, 0.0060, 0.0050)), 0.008)
    C(
        limb(
            [
                (0.0238 * w, -0.0850, m - 0.0018 - dr + p.smile, 0.0009, 0.0009),
                (0.0140 * w, -0.0935, m - 0.0004 - dr * 0.3 + p.smile * 0.2, 0.0007, 0.0040),
                (0.0050, -0.0970, m + 0.0004, 0.0006, 0.0060),
                (0, -0.0970, m - 0.0002, 0.0006, 0.0060),
            ],
            side=(0, 0, 1),
        ),
        0.0012,
    )
    if p.cleft:
        C(limb([(0, -0.0970, -0.1040, 0.0010), (0, -0.0975, -0.1130, 0.0010)]), 0.005)
    if p.lines > 0.3:
        f.disp(
            lambda x, y, z: sum(
                0.0010
                * p.lines
                * (1 - 0.25 * i)
                * np.exp(
                    -(((z - 0.0395 - 0.0110 * i - 0.0016 * np.cos(x * 75 + i) + 0.10 * np.maximum(y + 0.095, 0)) / 0.0017) ** 2)
                )
                for i in range(3)
            )
            * sstep(0.050 - 0.004 * 0, 0.022, x),
            (0, -0.12, 0.030),
            (0.056, -0.03, 0.078),
        )  # forehead
    if p.lines:
        C(
            limb(
                [
                    (0.0045, -0.0975, 0.0110, 0.0009 * p.lines),
                    (0.0062, -0.0975, 0.0210, 0.0009 * p.lines),
                    (0.0055, -0.0960, 0.0290, 0.0004),
                ]
            ),
            0.0040,
        )  # between the brows
    for i, (a, b, c) in enumerate(
        ((0.0015, 0.0040, 0.0070), (-0.0030, -0.0045, -0.0050), (-0.0065, -0.0115, -0.0160)) if p.crow else ()
    ):
        C(
            limb([(0.0500, -0.0785, a, 0.0005 * p.crow), (0.0555, -0.0705, b, 0.0007 * p.crow), (0.0605, -0.0610, c, 0.0003)]),
            0.0045,
        )
    n = p.neck
    A(limb([(0, 0.024, -0.100, n, n), (0, 0.032, -0.160, n, n * 0.98), (0, 0.038, -0.200, n * 1.05, n)]), 0.030)
    A(
        limb(
            [(0.0560, 0.0220, -0.062, 0.0090), (0.0380, -0.0050, -0.120, 0.0085), (0.0150, -0.0180, -0.172, 0.0070)]
            if n > 0.043
            else [(0.0480, 0.0220, -0.062, 0.0080), (0.0310, 0.0020, -0.120, 0.0070), (0.0200, 0.0060, -0.165, 0.0060)]
        ),
        0.016,
    )  # neck and its slanting muscle
    if p.cords:
        A(limb([(0, -0.0500, -0.1090, 0.0120), (0, 0.0420 - n, -0.1420, 0.0200)]), 0.022)
    if p.adam:
        A(ell((0, 0.024 - n - 0.001, -0.134), (0.0085, 0.0050 + 0.004 * p.adam, 0.0125)), 0.010)
    if p.cords:
        A(
            limb(
                [
                    (0.0110, -0.0560, -0.1200, 0.0040),
                    (0.0130, 0.0175 - n, -0.1380, 0.0036 * p.cords),
                    (0.0120, 0.0325 - n, -0.1680, 0.0030),
                ]
            ),
            0.010,
        )
        C(limb([(0.0, -0.0480, -0.1240, 0.003), (0, -0.0260, -0.150, 0.003)]), 0.010)
    bare = f.copy()
    e = p.ear
    fl = math.radians(p.flare)
    a = V((0.06, 0.24, 0.965)).normalized()
    b_ = V((math.sin(fl), math.cos(fl), 0))
    b_ = (b_ - a * b_.dot(a)).normalized()
    nn = b_.cross(a)
    R = np.array(Matrix((a, b_, nn)).transposed())
    c = V((p.earx, 0.010, -0.018))
    q = lambda i, j, k: c + (a * i + b_ * j) * e + nn * k
    A(ell(q(0, 0.004, 0), (0.0290 * e, 0.0165 * e, 0.0046), R), 0.005)
    A(ring(q(0.002, 0.003, 0.0040), 0.0152 * e, 0.0026, R, 1.70, 1.0), 0.0018)
    A(ell(q(-0.0275, -0.0035, 0.0010), (0.0095 * e, 0.0080 * e, 0.0044), R), 0.005)
    C(ell(q(-0.0035, -0.0030, 0.0070), (0.0125 * e, 0.0084 * e, 0.0078), R), 0.0025)
    A(
        limb(
            [
                (*q(0.0165, 0.0010, 0.0040), 0.0018),
                (*q(0.0060, 0.0080, 0.0052), 0.0026),
                (*q(-0.0090, 0.0075, 0.0050), 0.0024),
                (*q(-0.0150, 0.0010, 0.0045), 0.0018),
            ]
        ),
        0.002,
    )
    A(ell(q(-0.0030, -0.0125, 0.0035), (0.0052 * e, 0.0032 * e, 0.0034), R), 0.003)
    f.mirror()
    bare.mirror()
    ex = p.earx - 0.006
    face = lambda P: (P[:, 1] < -0.066) & (np.abs(P[:, 0]) < 0.052) & (P[:, 2] > -0.092) & (P[:, 2] < 0.026)
    ears = lambda P: (np.abs(P[:, 0]) > ex) & (P[:, 1] > -0.016) & (P[:, 1] < 0.040) & (P[:, 2] > -0.058) & (P[:, 2] < 0.026)
    s = f.mesh(
        "head",
        [
            (face, int(tri * split[0])),
            (ears, int(tri * split[2])),
            (lambda P: (P[:, 1] < 0.0) & (P[:, 2] < 0.070), int(tri * split[1])),
            (None, int(tri * split[3])),
        ],
    ).normals()
    return s, p, bare


SKIN = dict(base="CDA08A", rose="BE7568", lip="A0625A", bag="9C7C80", cold="BFA091", dark="4A2C28", spot="A47560", rim="8E5F58")


def skin_c(P, N, p, k={}, rose=1.0, spots=0.0, seed=1, stubble=0.0, stub="6F6A68", scalp=0.0, scalpc="6B5F58"):
    """Colour of the skin in head space: warm cheeks, nose and ears, lips, shadows round the eyes, age spots, shaven beard and scalp."""
    k = {a: lin(b) for a, b in {**SKIN, **k}.items()}
    x, y, z = P.T
    ax = np.abs(x)
    g = lambda X, Y, Z, r: np.exp(-(((ax - X) / r[0]) ** 2 + ((y - Y) / r[1]) ** 2 + ((z - Z) / r[2]) ** 2))
    c = np.repeat(k["base"][None], len(P), 0)
    c = blend(c, k["cold"], 0.45 * sstep(-0.10, -0.135, z) + 0.25 * sstep(0.02, 0.06, z))
    by, bz = -p.ball[0], p.ball[1]
    c = blend(
        c,
        k["rose"],
        rose
        * (
            0.70 * g(0.041, -0.072, -0.034, (0.019, 0.03, 0.016))
            + 0.8 * g(0, by, bz, (0.014, 0.014, 0.012))
            + 0.25 * g(0, -0.085, -0.108, (0.018, 0.02, 0.014))
            + 0.55 * (ax > p.earx - 0.003) * (y > -0.014) * (z > -0.06) * (z < 0.03)
        ),
    )
    if spots:
        r = np.random.RandomState(seed)
        n = int(26 * spots)
        S = np.stack([r.uniform(-0.075, 0.075, n), r.uniform(-0.09, 0.06, n), r.uniform(-0.03, 0.115, n)], 1)
        for q, w in zip(S, r.uniform(0.0022, 0.0050, n)):
            c = blend(c, k["spot"], 0.55 * np.exp(-(((P - q) ** 2).sum(1)) / w**2))
        c = blend(c, k["rose"], 0.22 * np.clip(np.sin(x * 260 + y * 120) * np.sin(z * 210 - x * 90), 0, 1) * (y < -0.04))
    if stubble:
        m = (
            sstep(-0.052, -0.066, z - 0.55 * np.maximum(ax - 0.030, 0) * 1.5)
            * sstep(0.0, 0.010, np.abs(z - p.mz) + 0.4 * np.maximum(ax - 0.021, 0) - 0.004)
            * (y < 0.014)
            * sstep(-0.135, -0.118, z)
        )
        m = np.maximum(m, 0.8 * g(0, -0.100, p.mz + 0.012, (0.022, 0.02, 0.0055)) * (z > p.mz + 0.004))
        c = blend(c, lin(stub), stubble * m)
    if scalp:
        m = sstep(0, 0.010, z - (0.066 - 0.95 * np.maximum(y + 0.058, 0) * 1.5) - 0.012 * np.sin(ax * 60)) * (y < 0.02) + (
            y >= 0.02
        ) * sstep(-0.055, -0.040, z)
        m = np.clip(m, 0, 1) * (1 - (ax > p.earx - 0.002) * (z < 0.02))
        c = blend(c, lin(scalpc), scalp * m)
    c = blend(
        c,
        k["bag"],
        0.70 * g(0.031, -0.088, -0.0115, (0.017, 0.012, 0.0055))
        + 0.40 * g(0.031, -0.088, 0.0080, (0.018, 0.014, 0.0055))
        + 0.5 * g(0.0165, -0.085, -0.001, (0.004, 0.012, 0.006)),
    )
    w = p.mw / 0.0225
    zc = p.mz - 0.0012 * (ax / 0.02) ** 2
    up = z > zc
    q = np.clip(1 - (ax / (0.0238 * w)) ** 2, 0, 1)
    lz = np.where(up, (z - zc) / (0.0082 * p.lu * q**0.6 + 0.0004), (zc - z) / (0.0108 * p.ll * q**0.6 + 0.0004))
    c = blend(c, k["lip"], 0.85 * (y < -0.080) * (ax < 0.0236 * w) * sstep(1.15, 0.75, lz))
    inner = (y > -0.0915 + 0.42 * np.clip(ax - 0.004, 0, 1)) * (np.abs(z - zc) < 0.0033) * (ax < 0.023 * w) * (y < -0.05)
    c = blend(c, k["dark"], 0.85 * inner)
    c = blend(c, k["dark"], 0.75 * g(p.wing[0] * 0.55, by + 0.0055, bz - 0.0083, (0.0026, 0.0045, 0.0022)))
    L = np.sqrt((ax - EYE.x) ** 2 + (y - EYE.y) ** 2 + z**2)
    return blend(c, k["rim"], 0.75 * (L < 0.0137) * (y < -0.07))


def skew(s, fn):
    """Moves every point of the sculpt and of the reduced mesh by fn(P) (both sides of a face are never the same)."""
    s.P = s.P + fn(s.P).astype(F)
    me = s.o.data
    n = len(me.vertices)
    c = np.empty(3 * n, F)
    me.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3)
    c = c + fn(c).astype(F)
    me.vertices.foreach_set("co", c.ravel())
    me.update()
    return s


class Tufts:
    """Many small tapered strands in one mesh. add(points, width, colour)."""

    def __init__(s):
        s.v, s.f, s.c = [], [], []

    def add(s, P, w, col, n=3, flat=0.5, out=None, prof=None, tip=None):
        q0 = len(s.v)
        K = len(P)
        col = np.array(col)
        tip = col if tip is None else np.array(tip)
        for j in range(K):
            d = (P[min(j + 1, K - 1)] - P[max(j - 1, 0)]).normalized()
            o = V(out(P[j]) if out else (0, -1, 0))
            o = o - d * o.dot(d)
            o = o.normalized() if o.length > 1e-6 else d.orthogonal().normalized()
            sd = d.cross(o)
            t = j / (K - 1)
            q = w * (prof(t) if prof else (1 - t**2.2) * (0.75 + 0.25 * min(1, t * 4))) + 0.00015
            for i in range(n):
                a = 2 * math.pi * (i + 0.25) / n
                s.v.append(tuple(P[j] + sd * q * math.cos(a) + o * q * flat * math.sin(a)))
                s.c.append(np.clip((col * (1 - t) + tip * t) * (1.12 if math.sin(a) > 0.3 else 0.85), 0, 1))
        s.f += [
            (q0 + j * n + i, q0 + j * n + (i + 1) % n, q0 + (j + 1) * n + (i + 1) % n, q0 + (j + 1) * n + i)
            for j in range(K - 1)
            for i in range(n)
        ] + [tuple(range(q0, q0 + n))[::-1], tuple(range(q0 + (K - 1) * n, q0 + K * n))]

    def obj(s, name, kind="matte"):
        o = mesh(name, s.v, s.f, "brow_hair", True)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        set_tint(o, np.array(s.c), kind)
        return o


def soften(o, skin, centre=(0, 0.012, 0.02), mixr=0.45):
    """Strands take the shading of the hair they lie on, so that they do not stand out as dark sticks."""
    kd = KDTree(len(skin.P[::6]))
    [kd.insert(V(q), i) for i, q in enumerate(skin.P[::6])]
    kd.balance()
    N = skin.N[::6]
    out = []
    c = V(centre)
    for v in o.data.vertices:
        n = V(N[kd.find(v.co)[1]])
        d = V((v.co.x - c.x, v.co.y - c.y, 0.4 * (v.co.z - c.z))).normalized()
        out.append(tuple((n * (1 - mixr) + d * mixr).normalized()))
    o.data.normals_split_custom_set_from_vertices(out)
    return o


def comb(T, p, way, L, n=5, off=0.001, lift=0.0, fall=0.0, free=2.0):
    """Points of a strand that follows the surface T from p along way(point)->direction; lift: how far its end stands off, fall: it drops when it leaves."""
    loc, nn, _, _ = T.find_nearest(V(p))
    q = loc + nn * off
    o = [q]
    st = L / (n - 1)
    for i in range(1, n):
        if i / (n - 1) > free:
            d = (d * 0.6 + V(way(q)).normalized() * 0.4).normalized()
            q = q + d * st
            o.append(q)
            continue
        d = V(way(q))
        d = (d - nn * d.dot(nn)).normalized()
        q = q + d * st
        loc, nn, _, _ = T.find_nearest(q)
        t = i / (n - 1)
        q = loc + nn * (off + lift * t * t) + V((0, 0, -fall * t * t))
        o.append(q)
    return o


def brows(hd, col, tip, n=16, wd=0.0013, L=0.011, worry=0.002, z0=0.0, arch=0.0, bush=0.0, seed=2, y0=0.0):
    """Two brows of separate hairs lying on the skin: left, right."""
    T = tree(hd.o)
    r = np.random.RandomState(seed)
    out = []
    B = [
        (0.0120, 0.0160 + worry * 0.6),
        (0.0230, 0.0208 + worry * 0.2 + arch * 0.5),
        (0.0360, 0.0220 - worry * 0.3 + arch),
        (0.0480, 0.0165 - worry * 0.7),
    ]
    S = spline(B, 8)
    for sg in (1, -1):
        q = Tufts()
        for i in range(n):
            t = (i + r.uniform(-0.3, 0.3)) / (n - 1)
            t = min(1, max(0, t))
            x, z = S[int(t * (len(S) - 1))]
            j = r.uniform(-1, 1, 4)
            up = 0.9 - 1.25 * t + 0.25 * j[0]
            d = (sg, 0.0, up)
            c = np.array(lin(col)) * (1 + 0.18 * j[1])
            th = 1 - 0.45 * t
            q.add(
                comb(
                    T,
                    (sg * x, -0.098, z + z0 + 0.0012 * j[2]),
                    lambda _: d,
                    L * (1 - 0.25 * t) * (1 + 0.2 * j[3]),
                    3,
                    0.0006,
                    0.0008 + bush * 0.0030 * max(0, j[0]),
                ),
                wd * th * (1 + 0.2 * j[1]),
                c,
                3,
                0.55,
                tip=lin(tip),
            )
        out.append(q.obj("brow_" + ("l" if sg > 0 else "r")))
    return out


def lashes(p, col="2A1F1B", s=1.0):
    b = H.brows_lashes(up=p.up, colours=("4A372C", col))
    [bpy.data.objects.remove(q, do_unlink=True) for q in b[0::2]]
    return b[1::2]


def eyes(iris):
    return [H.eyeball(1, iris), H.eyeball(-1, iris)]


def noise(P, s=1.0, seed=0):
    r = np.random.RandomState(seed)
    o = 0
    for i in range(4):
        k = r.normal(0, 1, 3) * s * (1 + 0.7 * i)
        o = o + np.sin(P[0] * k[0] + P[1] * k[1] + P[2] * k[2] + r.uniform(0, 6.3)) / (1 + 0.4 * i)
    return o / 2.2


def hair_shell(bare, thick, name, tri, line=None):
    """Hair as a thick skin over the skull: thick(x,y,z) in metres, below zero where there is none."""
    f = bare.copy()
    f.disp(lambda x, y, z: -thick(x, y, z))
    return f.mesh(name, tri, trim=(lambda P: line(*P.T) < -0.0050) if line else None).normals()


# ------------------------------------------------------------------ bones of the face (E0 = middle of the eye line, k = size of the head)
def face_bones(r, E0, k=1.0, mw=0.0225, mz=-0.0636):
    W = lambda x, y, z: V((x, y, z)) * k + E0
    r.bone("jaw", "head", W(0, 0.000, -0.030), W(0, -0.080, -0.100))
    for s, m in (("l", 1), ("r", -1)):
        e = W(EYE.x * m, EYE.y, 0)
        r.bone("eye_" + s, "head", e, e + V((0, -0.03, 0)), up=(0, 0, 1)).bone(
            "lid_" + s, "head", e, e + V((0, -0.028, 0.006)), up=(0, 0, 1)
        )
        b = W(0.018 * m, -0.088, 0.019)
        r.bone("brow_" + s, "head", b, b + V((0.028 * m, 0.010, 0)), up=(0, 0, 1))
        c = W(mw * m, -0.080, mz - 0.0014)
        r.bone("corner_" + s, "head", c, c + V((0.010 * m, 0.012, 0)), up=(0, 0, 1))


def face_weights(hd, E0, p, k=1.0):
    Q = (hd.P - np.array(E0)) / k
    x, y, z = Q.T
    ax = np.abs(x)
    L = x > 0
    dz = p.mz + 0.0636
    th = sstep(0.018, 0.034, ax)
    nk = np.maximum(sstep(-0.108, -0.140, z) * sstep(-0.066, -0.036, y), sstep(-0.130, -0.158, z))
    nk = np.maximum(nk, sstep(-0.045, -0.110, z) * sstep(0.020, 0.050, y))
    jw = (
        (sstep(-0.0618 + dz, -0.0658 + dz, z) * (1 - th) + sstep(-0.050, -0.088, z) * th)
        * sstep(0.012, -0.040, y)
        * (1 - nk)
        * sstep(-0.165, -0.120, z)
    )
    ld = np.sqrt((ax - EYE.x) ** 2 + (y - EYE.y) ** 2 + z**2)
    lw = (
        sstep(0.0172, 0.0146, ld)
        * sstep(0.0112, 0.0072, z)
        * (z > 0)
        * (y < EYE.y + 0.002)
        * sstep(0.0168, 0.0140, np.abs(ax - EYE.x))
    )
    free = 1 - lw
    bw = 0.9 * np.exp(-(((ax - 0.030) / 0.0190) ** 4 + ((z - 0.0215) / 0.0100) ** 2)) * (y < -0.050) * free
    cw = 0.85 * np.exp(-(((ax - p.mw) / 0.0100) ** 2 + ((z - p.mz + 0.0014) / 0.0110) ** 2)) * (y < -0.055) * free
    A = np.stack([jw * free * (1 - cw), nk * free, lw * L, lw * ~L, bw * L, bw * ~L, cw * L, cw * ~L], 1)
    A = np.concatenate([np.clip(1 - A.sum(1, keepdims=True), 0, 1), A], 1)
    A /= A.sum(1, keepdims=True)
    hd.set_w(["head", "jaw", "neck", "lid_l", "lid_r", "brow_l", "brow_r", "corner_l", "corner_r"], hd.smooth(A, 1))


def stick(r, o, bone):
    g_ = o.vertex_groups.new(name=bone)
    g_.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    r.attach(o)
    return o


def ride(r, o, hd):
    """Strands that lie on a living skin take the weights of the skin point below them."""
    kd = KDTree(len(hd.o.data.vertices))
    [kd.insert(v.co, i) for i, v in enumerate(hd.o.data.vertices)]
    kd.balance()
    nm = {g.index: g.name for g in hd.o.vertex_groups}
    G = {}
    for v in o.data.vertices:
        for g in hd.o.data.vertices[kd.find(v.co)[1]].groups:
            n = nm[g.group]
            if n not in G:
                G[n] = o.vertex_groups.new(name=n)
            G[n].add([v.index], g.weight, "REPLACE")
    r.attach(o)
    return o


# ------------------------------------------------------------------ bare hands
def bare_hand(
    W,
    d,
    w,
    name,
    tri=1000,
    L=0.185,
    r=0.0086,
    bony=0.35,
    curl=12,
    splay=(4, 0, -4, -9),
    thick=1.0,
    width=None,
    palm=None,
    sleeve=0.05,
    vox=0.0021,
    right=False,
    wrist=0.0255,
    skin={},
    spots=0.0,
    veins=0.0,
    nailc=None,
):
    """Left hand (right=True: built the same way and mirrored). Returns Skin, joints, frame, nail object."""
    W = V(W)
    hs, J, fr = hand(W, d, w, L=L, palm=palm, width=width, r=r, bony=bony, curl=curl, splay=splay, thick=thick)
    d_, w_, n_ = fr
    lo = W + V((-0.21,) * 3)
    hi = W + V((0.21,) * 3)
    pts = np.array([q[:] for j in J.values() for q in j] + [W[:], (W - d_ * (sleeve + 0.03))[:]])
    h = Field(pts.min(0) - 0.030, pts.max(0) + 0.030, vox)
    h.add(hs[-3:], 0.012)
    h.add([q for i, q in enumerate(hs[:-3]) if i % 2], 0.010)
    h.add([q for i, q in enumerate(hs[:-3]) if not i % 2], 0.0016)
    h.add(
        limb(
            [
                (*(W + d_ * 0.012), wrist * 1.12, wrist * 0.80),
                (*W, wrist * 1.05, wrist * 0.80),
                (*(W - d_ * sleeve * 0.6), wrist * 1.02, wrist * 0.82),
                (*(W - d_ * sleeve), wrist * 0.95, wrist * 0.80),
            ],
            side=w_,
            n=3,
        ),
        0.014,
    )
    P0 = W + d_ * (palm or L * 0.55) * 0.52 + n_ * 0.030 * thick
    h.cut(ell(P0, (0.030, 0.024, 0.013), np.array(Matrix((d_, w_, n_)).transposed())), 0.016)  # hollow of the palm
    for i, f_ in enumerate(FING):
        q = J[f_]
        a = q[0] - d_ * 0.050 - (q[0] - W).dot(w_) * w_ * 0.35 - n_ * r * 0.95
        b = q[0] - n_ * r * 1.05
        h.add(limb([(*a, r * 0.22), (*a.lerp(b, 0.6), r * 0.30), (*b, r * 0.42)], n=2), 0.006)  # tendons on the back
        for k in (1, 2):
            dr = (q[k + 1] - q[k - 1]).normalized()
            dn = -(n_ - dr * n_.dot(dr)).normalized()
            [
                h.cut(
                    ell(
                        q[k] + dn * r * 1.12 + dr * o_,
                        (0.0006, r * 0.8, 0.0010),
                        np.array(Matrix((dr, dr.cross(dn), dn)).transposed()),
                    ),
                    0.0022,
                )
                for o_ in (-0.0022, 0.0022)
            ]  # creases on the knuckles
    s = h.mesh(name, tri).normals()
    K = {a: lin(b) for a, b in {**SKIN, **skin}.items()}
    nails = []
    for f_ in FING + ("thumb",):
        q = J[f_]
        dr = (q[3] - q[2]).normalized()
        pn = n_ if f_ != "thumb" else (n_ * 0.75 - w_ * 0.65).normalized()
        dn = -(pn - dr * pn.dot(dr)).normalized()
        sd = dr.cross(dn)
        R = r * (0.80 if f_ != "thumb" else 1.0)
        R *= dict(pinky=0.86).get(f_, 1)
        c = q[3] - dr * R * 1.0
        ln = R * 0.64
        vs = []
        for i, u in enumerate((-1, 0, 1.06)):
            for j in range(5):
                t = (j - 2) / 2
                a = t * 1.05
                vs.append(
                    tuple(
                        c
                        + dr * ln * u
                        + sd * R * 0.80 * math.sin(a) * (1 - 0.12 * (i == 2) * abs(t))
                        + dn * (R * (0.92 * math.cos(a) + 0.05) - 0.22 * R * (i == 2) - 0.10 * R * (i == 0))
                    )
                )
        nails.append((f_, vs))

    def col(P, N):
        c = np.repeat(K["base"][None], len(P), 0)
        back = -(N @ np.array(n_))
        c = blend(c, K["cold"], 0.35 * sstep(0.2, 0.9, back))
        for f_, q in J.items():
            for k, m in ((0, 0.35), (1, 0.55), (2, 0.45), (3, 0.55)):
                c = blend(c, K["rose"], m * np.exp(-((P - np.array(q[k])) ** 2).sum(1) / (r * 1.25) ** 2))
        c = blend(c, K["rose"], 0.30 * sstep(0.3, 0.9, -back))
        rs = np.random.RandomState(4)
        for _ in range(int(14 * spots)):
            u = np.array(W + d_ * rs.uniform(0.02, 0.11) + w_ * rs.uniform(-0.035, 0.035) - n_ * 0.014)
            c = blend(c, K["spot"], 0.5 * np.exp(-((P - u) ** 2).sum(1) / rs.uniform(0.003, 0.006) ** 2))
        if veins:
            q = np.sin((P - np.array(W)) @ np.array(w_) * 330 + 6 * np.sin((P - np.array(W)) @ np.array(d_) * 38))
            c = blend(c, lin("8E8A93"), veins * sstep(0.86, 1.0, q) * sstep(0.4, 0.9, back))
        return c

    s.tint(col, "skin")
    no = []
    for f_, vs in nails:
        o = mesh(
            "nail",
            vs,
            [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(2) for j in range(4)],
            "nail",
            True,
        )
        o["b"] = f_ + "3"
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        q = sum((f.normal for f in bm.faces), V())
        dn = V(vs[7]) - (J[f_][2] + J[f_][3]) / 2
        (bmesh.ops.reverse_faces(bm, faces=bm.faces) if q.dot(dn) < 0 else 0)
        bm.to_mesh(o.data)
        bm.free()
        set_tint(o, np.repeat(lin(nailc or "CDA393")[None], len(vs), 0), "matte")
        no.append(o)
    if right:
        o = s.o
        o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        o.data.flip_normals()
        s.P[:, 0] *= -1
        s.N[:, 0] *= -1
        s.normals()
        for o in no:
            o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
            o.data.flip_normals()
    return s, J, fr, no


def bind_hand(r, q, nails, s, up="forearm_"):
    q.bind(r, [up + s, "hand_" + s] + [x + str(k) + "_" + s for x in FING + ("thumb",) for k in (1, 2, 3)], it=8)
    r.attach(q.o)
    [stick(r, o, o["b"] + "_" + s) for o in nails]


def halves(names, A, pairs):
    """Bones that turn half way take over where two bones meet, so that a deep bend keeps its thickness. pairs: (half, upper, lower)."""
    A = A.copy()
    ad = []
    for h, a, b in pairs:
        i, j = names.index(a), names.index(b)
        m = np.minimum(A[:, i], A[:, j])
        A[:, i] -= m
        A[:, j] -= m
        ad.append(2 * m)
        names = names + [h]
    return names, np.concatenate([A] + [q[:, None] for q in ad], 1)


def half(p, tab):
    for h, b in tab:
        p.Q[h] = I3.to_quaternion().slerp(p.Q.get(b, I3).to_quaternion(), 0.5).to_matrix()
    return p


# ------------------------------------------------------------------ life
S1 = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph))
C1 = lambda t, k=1, ph=0: math.cos(2 * math.pi * (k * t + ph))


def shut(t, at, w):
    return max([max(0, 1 - abs(((t - a + 0.5) % 1 - 0.5) / w)) ** 0.6 for a in at] + [0])


def eyes_(p, yaw=0, pitch=0, lid=0.0, rest=0.0):
    """Where the eyes look (degrees, pitch up) and how far the lids are shut (0..1); the lids follow the look."""
    for s in "lr":
        p.r("eye_" + s, x=-pitch, z=yaw)
        p.r("lid_" + s, x=max(-6, 39 * max(lid, rest) - pitch * 0.55 * (1 - lid)))


def mimic(p, jaw=0, smile=0, brow=0, worry=0, pout=0, k=1.0, one=0.0):
    p.r("jaw", x=jaw)
    for s, m in (("l", 1), ("r", -1)):
        u = smile + one * m
        p.move(
            "corner_" + s,
            x=k * m * (0.0026 * u - 0.0030 * pout),
            y=k * (0.0014 * u - 0.0012 * pout),
            z=k * (0.0026 * u - 0.00046 * jaw),
        )
        p.move("brow_" + s, x=-k * m * 0.0010 * max(0, worry), z=k * (0.0040 * brow + 0.0010 * worry))
        p.r("brow_" + s, y=m * 9 * worry)
    return p


def speech(t, loud=1.0, ph=0.0):
    """Jaw 0..1 and lips -1..1 of somebody who speaks in short groups of words; whole periods in a loop of 3 to 4 s."""
    e = max(0.0, 0.55 + 0.6 * S1(t, 1, 0.1 + ph) + 0.25 * S1(t, 3, 0.3 + ph))
    j = max(0, 0.45 + 0.40 * S1(t, 11, ph) + 0.32 * S1(t, 17, 0.2 + ph)) * min(1, e) * loud
    return j, S1(t, 7, 0.1 + ph) * min(1, e)


def fingers(p, s, c=14, sp=0, th=1.0, each=None):
    for i, x in enumerate(FING):
        k = c * (1 + 0.12 * i) + (each[i] if each else 0)
        hrot(p, s, x + "1", k, sp * (1.5 - i))
        hrot(p, s, x + "2", k * 1.3)
        hrot(p, s, x + "3", k * 0.8)
    hrot(p, s, "thumb1", c * 0.3 * th, sp * 0.8)
    hrot(p, s, "thumb2", c * 0.5 * th)
    hrot(p, s, "thumb3", c * 0.5 * th)


# ------------------------------------------------------------------ quick look at a head while it is being made
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews")


def bust(name, E0=V((0, 0, 1.2)), k=1.0, extra=()):
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    common._paint(objs, True, 24, False)
    print("BUST tris", sum(tris(o) for o in objs), {o.name: tris(o) for o in objs})
    c = E0 + V((0, -0.02, -0.02)) * k
    R0 = common.ROOT
    common.ROOT = OUT
    os.makedirs(OUT + "/art/previews", exist_ok=True)
    common.render(
        name,
        objs,
        (),
        None,
        None,
        [
            ("f", tuple(c + V((0.02, -0.95, 0.02))), c, None, 0, 85),
            ("q", tuple(c + V((0.62, -0.72, 0.03))), c, None, 0, 85),
            ("s", tuple(c + V((0.95, -0.05, 0.0))), c, None, 0, 85),
            *extra,
        ],
    )
    common.ROOT = R0


# ------------------------------------------------------------------ somebody who sits: trousers, shoes, cardigan, shirt, rig
def sitter(name, head_at, c):
    """c: namespace with the numbers of the body (see thomas.py). The rest pose is the sitting pose, hands on the thighs, seat 0.45 m high, front -Y."""
    J = c.J
    HIP, KNEE, ANK, BALL, TOE, SH, EB, WR = [V(J[k]) for k in ("hip", "knee", "ank", "ball", "toe", "sh", "eb", "wr")]
    HD = V(J["hd"]).normalized()
    O = NS(J=J)
    # trousers: cloth pulled tight over the knee, folds in the lap and behind the knee, the shin hangs straight
    g = Field((-0.001, -0.52, 0.03), (0.30, 0.24, 0.74), 0.0048)
    t = c.leg
    g.add(ell((0, HIP.y + 0.030, HIP.z + 0.020), (HIP.x + 0.088 * t, 0.125, 0.100)), 0.0)
    g.add(
        limb(
            [
                (HIP.x + 0.004, HIP.y + 0.02, HIP.z + 0.002, 0.090 * t, 0.084 * t),
                (*HIP.lerp(KNEE, 0.35), 0.084 * t, 0.080 * t),
                (*HIP.lerp(KNEE, 0.72), 0.070 * t, 0.068 * t),
                (KNEE.x, KNEE.y + 0.012, KNEE.z - 0.002, 0.062 * t, 0.063 * t),
            ],
            n=5,
        ),
        0.04,
    )
    A_ = V((ANK.x, ANK.y, ANK.z))
    g.add(
        limb(
            [
                (KNEE.x, KNEE.y + 0.004, KNEE.z - 0.006, 0.060 * t, 0.060 * t),
                (*(KNEE.lerp(A_, 0.30) + V((0, 0.012, 0))), 0.060 * t, 0.066 * t),
                (*(KNEE.lerp(A_, 0.65) + V((0, 0.010, 0))), 0.056 * t, 0.064 * t),
                (A_.x, A_.y + 0.004, A_.z + 0.015, 0.054 * t, 0.064 * t),
            ],
            n=5,
        ),
        0.025,
    )

    def tf(x, y, z):
        lap = np.exp(-(((y - HIP.y + 0.055) / 0.07) ** 2)) * sstep(HIP.z - 0.03, HIP.z + 0.05, z)
        an = np.arctan2(x - HIP.x * 0.3, HIP.y + 0.05 - y)
        thigh = sstep(HIP.y + 0.02, HIP.y - 0.06, y) * sstep(KNEE.z - 0.11, KNEE.z - 0.04, z)
        u = (y + 0.55 * np.abs(x - KNEE.x) + 0.02 * np.sin(x * 40)) * 2 * np.pi
        bk = np.exp(-(((z - KNEE.z + 0.075) / 0.055) ** 2)) * sstep(KNEE.y + 0.01, KNEE.y + 0.05, y) * (y < KNEE.y + 0.10)
        ank = np.exp(-(((z - A_.z - 0.045) / 0.045) ** 2)) * (y < KNEE.y + 0.13)
        kn = np.exp(-(((y - KNEE.y - 0.055) / 0.045) ** 2)) * sstep(KNEE.z, KNEE.z + 0.04, z)
        return -(
            0.0070 * lap * np.sin(an * 7 + 1.4 * np.sin(y * 40))
            + 0.0038 * thigh * np.sin(u / 0.075 + 2 * np.sin(x * 22)) * (0.3 + 0.7 * sstep(-0.05, 0.09, np.abs(x - KNEE.x)))
            + 0.0075 * bk * np.sin(z * 2 * np.pi / 0.040 + 5 * x)
            + 0.0055 * ank * np.sin((z + 0.25 * y) * 2 * np.pi / 0.036 + 2 * np.sin(x * 30))
            + 0.0030 * kn * np.sin(x * 2 * np.pi / 0.045)
        )

    g.disp(tf)
    g.add(
        limb(
            [
                (KNEE.x, KNEE.y - 0.058 * t, KNEE.z - 0.03, 0.0030),
                (*(KNEE.lerp(A_, 0.5) + V((0, -0.050 * t, 0))), 0.0034),
                (A_.x, A_.y - 0.058 * t, A_.z + 0.02, 0.0030),
            ]
        ),
        0.006,
    )  # the pressed crease
    g.cut(rbox((0, HIP.y + 0.08, 0.30), (0.5, HIP.y + 0.08 + 0.30, 0.150), 0.010), 0.012)
    g.cut(rbox((0, 0, A_.z - 0.10), (0.5, 0.6, 0.10), 0.001))
    g.cut(ring((A_.x, A_.y + 0.004, A_.z + 0.022), 0.059 * t, 0.0022, None, 1.0, 1.15), 0.003)
    g.mirror()
    leg = g.mesh("trousers", c.n_leg).normals()
    # shoes and socks
    h = Field((0, -0.60, -0.01), (0.24, -0.10, 0.20), 0.0036)
    k = c.shoe
    hl = V((ANK.x, ANK.y + 0.045, 0))
    fw = V((TOE.x - ANK.x, TOE.y - ANK.y, 0)).normalized()
    f_ = lambda a, z, b=0: (ANK.x + fw.x * a - fw.y * b, ANK.y + fw.y * a + fw.x * b, z)
    sock = Field((0, -0.60, -0.01), (0.24, -0.10, 0.20), 0.0036)
    sock.add(limb([(*f_(-0.004, 0.055), 0.036, 0.044), (*f_(0, 0.10), 0.034, 0.040), (*f_(0, 0.17), 0.036, 0.042)]))
    h.add(
        limb(
            [
                (*f_(-0.034, 0.046), 0.033 * k, 0.030),
                (*f_(0.010, 0.060), 0.036 * k, 0.040),
                (*f_(0.070, 0.052), 0.041 * k, 0.034),
                (*f_(0.130, 0.040), 0.047 * k, 0.025),
                (*f_(0.180, 0.034), 0.040 * k, 0.020),
                (*f_(0.205, 0.031), 0.026 * k, 0.016),
            ],
            side=(1, 0, 0),
            n=4,
        ),
        0.0,
    )
    h.cut(limb([(*f_(-0.004, 0.085), 0.030, 0.038), (*f_(-0.002, 0.13), 0.036, 0.046)]), 0.008)
    so = limb(
        [
            (*f_(-0.040, 0.010), 0.031 * k, 0.014),
            (*f_(0.030, 0.010), 0.033 * k, 0.014),
            (*f_(0.115, 0.010), 0.049 * k, 0.014),
            (*f_(0.180, 0.010), 0.043 * k, 0.014),
            (*f_(0.212, 0.010), 0.024 * k, 0.014),
        ],
        side=(1, 0, 0),
        n=4,
    )
    h.D = np.minimum(
        h.D, np.broadcast_to(np.maximum(so[0](*h.grid()) - 0.0015, np.maximum(-h.grid()[2], h.grid()[2] - 0.016)), h.D.shape)
    ).astype(F)
    h.disp(
        lambda x, y, z: -0.0016
        * np.sin((y + 0.3 * x) * 2 * np.pi / 0.014)
        * np.exp(-(((y - (ANK.y - 0.105)) / 0.022) ** 2))
        * (z > 0.045)
    )
    lace = [
        limb([(*f_(a, z, -0.018), 0.0026), (*f_(a + 0.002, z + 0.0045), 0.0028), (*f_(a, z, 0.018), 0.0026)])
        for a, z in ((0.052, 0.0855), (0.066, 0.0820), (0.080, 0.0780), (0.094, 0.0735))
    ]
    if c.lace:
        [h.add(q, 0.001) for q in lace]
    else:
        h.cut(
            limb([(*f_(0.020, 0.102, -0.036), 0.0022), (*f_(0.058, 0.087, 0), 0.0022), (*f_(0.020, 0.102, 0.036), 0.0022)]), 0.003
        )
    h.mirror()
    sock.mirror()
    shoe = h.mesh("shoes", c.n_shoe).normals()
    sock = sock.mesh("socks", 200).normals()
    # cardigan
    a, b = V(J["c0"]), V(J["c1"])
    R_ = c.trunk
    f = Field((-0.36, -0.34, 0.44), (0.36, 0.30, 1.16), 0.0046)
    f.add(limb(R_, n=5))
    if c.belly:
        f.add(ell(*c.belly), 0.06)
    body = f.copy()
    for m in (lambda v: v, mx):
        f.cut(
            limb([(*m(EB.lerp(WR, q)), 0.064 * c.arm) for q in (0.12, 0.5, 0.95)]), 0.012
        )  # room between the forearm and the belly
    for s, m in ((1, lambda v: v), (-1, mx)):
        p0, p1, p2 = m(SH), m(EB), m(WR)
        q = c.arm
        sd = (0, 1, 0)
        f.add(
            limb(
                [
                    (p0.x * 0.42, p0.y + 0.012, p0.z + 0.052, 0.054 * q),
                    (*p0, 0.063 * q),
                    (*p0.lerp(p1, 0.45), 0.057 * q),
                    (*p1, 0.052 * q),
                ],
                n=5,
            ),
            0.042,
        )
        f.add(
            limb(
                [
                    (*p1, 0.052 * q),
                    (*p1.lerp(p2, 0.30), 0.050 * q),
                    (*p1.lerp(p2, 0.62), 0.044 * q),
                    (*p1.lerp(p2, 0.87), 0.037 * q),
                ]
            ),
            0.006,
        )
    ax_ = (WR - EB).normalized()
    W0, W1 = R_[0], R_[-1]

    def cf(x, y, z):
        ax = np.abs(x)
        P = np.stack(np.broadcast_arrays(ax, y, z), -1)
        du = seg_dist(P.reshape(-1, 3), SH, EB).reshape(P.shape[:3])
        dl = seg_dist(P.reshape(-1, 3), EB, WR).reshape(P.shape[:3])
        arm = sstep(0.085, 0.062, np.minimum(du, dl)) * sstep(SH.x - 0.045, SH.x + 0.005, ax + (y < -0.02) * 0.05)
        s_ = (P - np.array(EB)) @ np.array(ax_)
        u_ = z - EB.z
        el = np.exp(-(((s_ + 0.01) / 0.055) ** 2)) * (dl < 0.08)
        low = np.exp(-(((s_ - 0.165 * c.k) / 0.040) ** 2)) * (dl < 0.075)
        an = np.arctan2(y - 0.02, x)
        w = z + 0.35 * ax + 0.012 * np.sin(an * 5)
        sl = (
            0.0062 * el * np.sin((z - 0.9 * y + 0.3 * x) * 2 * np.pi / 0.046 + 1.3 * np.sin(x * 38))
            + 0.0058 * low * np.sin(s_ * 2 * np.pi / 0.030 + 1.6 * np.sin(z * 55))
            + 0.0030 * np.sin((z + 0.5 * y) * 2 * np.pi / 0.085 + 2 * np.sin(ax * 20)) * (u_ > 0.08)
        )
        tr = (
            0.0068
            * np.sin(w * 2 * np.pi / 0.070 + 1.1 * np.sin(an * 3 + 0.7))
            * np.exp(-(((z - c.wz) / 0.075) ** 2))
            * (0.55 + 0.45 * np.sin(an * 2 + 1.1))
            + 0.0036 * np.sin(an * 9 + z * 14) * sstep(c.wz - 0.02, c.wz - 0.10, z)
            + 0.0036 * np.sin((z * 0.9 + x * 1.2) * 2 * np.pi / 0.10) * np.exp(-(((z - SH.z + 0.10) / 0.06) ** 2))
        )
        return -(sl * arm + tr * (1 - arm))

    f.disp(cf)
    for s, m in ((1, lambda v: v), (-1, mx)):
        q0, q1 = m(EB.lerp(WR, 0.80)), m(EB.lerp(WR, 0.955))
        f.add(limb([(*q0, 0.0385 * c.arm), (*q1, 0.0350 * c.arm)], n=2), 0.004)
        f.cut(
            ring(m(EB.lerp(WR, 0.785)), 0.042 * c.arm, 0.003, V((0, 0, 1)).rotation_difference(m(ax_)).to_matrix()), 0.006
        )  # ribbed cuff
    hem = c.hem
    f.cut(rbox((0, 0, hem - 0.30), (0.6, 0.6, 0.30), 0.002))
    f.add(ring((0, HIP.y + 0.012, hem + 0.012), c.hr, 0.012, None, 1.0, c.hs), 0.010) if c.hr else 0
    core = core_ = f.copy()

    def yf(x, z, core=None):  # y of the cloth at the front
        core = core or core_
        ix, iz = int(round((x - core.lo[0]) / core.v)), int(round((z - core.lo[2]) / core.v))
        q = core.D[ix, :, iz]
        n = int(np.argmax(q < 0))
        return float(core.lo[1] + (n - q[n] / min(q[n] - q[n - 1], -1e-6) * -1) * core.v) if n else 0.0

    X, Y, Z = f.grid()
    zv, zt = c.v
    hv = np.interp(Z, (zv, zv + 0.02, zt, zt + 0.03), (0.004, 0.018, c.vw + 0.012, c.vw + 0.026))
    f.D = smax(
        f.D, -np.broadcast_to(np.maximum(np.maximum(np.abs(X) - hv, zv - Z), Y - SH.y - 0.02), f.D.shape).astype(F), 0.004
    )  # the V
    f.cut(
        limb(
            [(0, SH.y - 0.01, SH.z - 0.02, 0.052), (0, SH.y + 0.005, SH.z + 0.06, 0.056), (0, SH.y - 0.005, SH.z + 0.14, 0.058)]
        ),
        0.01,
    )
    ZS = np.linspace(hem + 0.004, zv + 0.012, 7)
    YS = np.convolve(np.pad([yf(0, z) for z in ZS], 1, "edge"), (0.25, 0.5, 0.25), "valid")
    f.add(limb([(0.004, float(y) - 0.0010, z, 0.0165, 0.0052) for y, z in zip(YS, ZS)], side=(1, 0, 0), n=3), 0.0015)
    f.cut(limb([(0.0215, float(y) - 0.0040, z, 0.0018) for y, z in zip(YS, ZS)]), 0.002)  # button band, laps over
    vy = lambda z, x: yf(x, z)
    zs = (zv + 0.004, zv + 0.05 * c.k, zv + 0.10 * c.k, zt - 0.018)
    for sg in (1, -1):
        e = [
            (
                sg * np.interp(z, (zv, zt), (0.006, c.vw + 0.004)),
                vy(z, sg * np.interp(z, (zv, zt), (0.006, c.vw + 0.004))) - 0.001,
                z,
            )
            for z in zs
        ]
        if c.shawl:  # a rolled collar, widest over the collar bone, that goes round the neck
            f.add(
                limb(
                    [
                        (e[0][0], e[0][1] - 0.004, e[0][2] - 0.004, 0.012, 0.0070),
                        (e[1][0] + sg * 0.012, e[1][1] - 0.007, e[1][2], 0.025, 0.0090),
                        (e[2][0] + sg * 0.018, e[2][1] - 0.009, e[2][2], 0.031, 0.0100),
                        (sg * 0.080, SH.y - 0.062, zt + 0.006, 0.030, 0.0110),
                        (sg * 0.080, SH.y + 0.004, SH.z + 0.078, 0.026, 0.0120),
                        (sg * 0.052, SH.y + 0.052, SH.z + 0.092, 0.027, 0.0120),
                        (0, SH.y + 0.068, SH.z + 0.096, 0.028, 0.0120),
                    ],
                    side=(sg * 0.8, -0.30, -0.5),
                    n=5,
                ),
                0.003,
            )
        else:
            f.add(
                limb(
                    [
                        (*e[0], 0.0085, 0.0040),
                        (*e[1], 0.0090, 0.0042),
                        (*e[2], 0.0090, 0.0042),
                        (sg * (c.vw + 0.010), SH.y - 0.050, zt + 0.006, 0.0090, 0.0045),
                        (sg * 0.064, SH.y + 0.008, SH.z + 0.066, 0.0095, 0.0050),
                    ],
                    side=(sg * 0.8, -0.30, -0.5),
                    n=5,
                ),
                0.002,
            )
            f.add(
                limb(
                    [
                        (sg * 0.063, SH.y + 0.004, SH.z + 0.064, 0.0095, 0.0050),
                        (sg * 0.056, SH.y + 0.040, SH.z + 0.072, 0.0095, 0.0050),
                        (sg * 0.032, SH.y + 0.064, SH.z + 0.078, 0.0095, 0.0050),
                        (0, SH.y + 0.070, SH.z + 0.080, 0.0095, 0.0050),
                    ],
                    side=(0, 0.30, 0.95),
                    n=5,
                ),
                0.002,
            )
        px, pz = c.pocket
        ed = [
            px + 0.045 - 0.003 * i
            for i in range(16)
            if yf(px + 0.045 - 0.003 * i, pz, body) and yf(px + 0.045 - 0.003 * i, pz, body) < yf(px, pz, body) + 0.026
        ][:1]
        px = min(px, (ed or [px + 0.045])[0] - 0.045)
        y = yf(sg * px, pz, body)
        f.add(
            limb(
                [
                    (sg * (px - 0.045), yf(sg * (px - 0.045), pz, body) - 0.001, pz + 0.003, 0.012, 0.0045),
                    (sg * px, y - 0.0025, pz, 0.012, 0.0050),
                    (sg * (px + 0.045), yf(sg * (px + 0.045), pz, body) - 0.001, pz - 0.002, 0.012, 0.0045),
                ],
                side=(0, 0, 1),
            ),
            0.002,
        )  # ribbed edge of the pocket
    card = f.mesh("cardigan", c.n_card, trim=None).normals()
    bt = []
    for z in np.linspace(zv + 0.002, hem + 0.030, c.nb):
        y = float(np.interp(z, ZS, YS))
        q = cyl("button", 0.0082, 0.0045, (0.004, y - 0.0092, z), "nail", (math.pi / 2 + 0.10, 0, 0), 9, bevel=0)
        bt.append(q)
        q = cyl("button", 0.0050, 0.0012, (0.004, y - 0.0118, z), "nail", (math.pi / 2 + 0.10, 0, 0), 7)
        bt.append(q)
    but = join(bt, "buttons")
    set_tint(but, np.array([lin(c.button) * (0.55 if abs(v.co.y - 0) > 9 else 1.0) for v in but.data.vertices]), "matte")
    pat = None
    if c.patch:  # leather on the elbows, sewn on
        ps = []
        for m in (lambda v: v, mx):
            e = m(EB)
            q = core.copy()
            q.inflate(0.0022)
            back = (m(EB - SH).normalized() - m(WR - EB).normalized()).normalized()
            q.keep(ell(e + back * 0.045, (0.055, 0.055, 0.068), None))
            ps.append(q)
        q = ps[0]
        q.D = np.minimum(ps[0].D, ps[1].D)
        pat = q.mesh("patches", 260, keep=0).normals()
    # shirt: what shows in the V, its collar, cuffs
    s_ = Field((-0.13, -0.20, zv - 0.06), (0.13, 0.20, SH.z + 0.14), 0.0036)
    s_.sample(core)
    s_.D += 0.0065
    s_.add(
        limb(
            [
                (0, SH.y + 0.000, SH.z + 0.030, 0.056, 0.058),
                (0, SH.y - 0.004, SH.z + 0.080, 0.0545, 0.056),
                (0, SH.y - 0.016, SH.z + 0.100, 0.0540, 0.055),
            ]
        ),
        0.02,
    )
    s_.disp(
        lambda x, y, z: -0.0016 * np.sin((x * 1.0 + 0.25 * np.sin(z * 30) * 0.02) * 2 * np.pi / 0.034 + z * 9) * (z < SH.z + 0.03)
    )
    s_.cut(rbox((0, 0, SH.z + 0.092 + 0.05), (0.2, 0.2, 0.05), 0.001, (c.ct, 0, 0)))
    s_.cut(limb([(0, SH.y - 0.004, SH.z + 0.05, 0.046), (0, SH.y - 0.016, SH.z + 0.14, 0.051)]), 0.003)
    sy = lambda x, z: float(
        s_.lo[1] + np.argmax(s_.D[int(round((x - s_.lo[0]) / s_.v)), :, int(round((z - s_.lo[2]) / s_.v))] < 0) * s_.v
    )
    for sg in (1, -1):
        kx = c.ck
        s_.add(
            limb(
                [
                    (sg * 0.0, SH.y + 0.050, SH.z + 0.082, 0.014, 0.0034),
                    (sg * 0.050, SH.y + 0.016, SH.z + 0.080, 0.015, 0.0034),
                    (sg * 0.048, SH.y - 0.040, SH.z + 0.062, 0.018, 0.0034),
                    (sg * (0.030 + kx), SH.y - 0.079, SH.z + 0.032, 0.016, 0.0044),
                    (sg * (0.038 + kx), SH.y - 0.090, SH.z + 0.002, 0.0030, 0.0030),
                ],
                side=(sg * 0.35, -0.25, -0.9),
                n=4,
            ),
            0.0015,
        )
    if not c.tie:
        s_.cut(limb([(0.010, sy(0.01, z) - 0.002, z, 0.0014) for z in np.linspace(zv - 0.01, SH.z + 0.02, 4)]), 0.002)
    s_.cut(rbox((0, 0.20 + SH.y + 0.075, 0), (0.3, 0.20, 2.0), 0.001))
    s_.keep(rbox((0, 0, SH.z + 0.03), (0.118, 0.30, SH.z + 0.03 - zv + 0.03), 0.001))
    shirt = s_.mesh("shirt", c.n_shirt).normals()
    tie = None
    if c.tie:
        T_ = Field((-0.05, -0.20, zv - 0.05), (0.05, 0.10, SH.z + 0.10), 0.0026)
        zk = SH.z + 0.040
        yk = sy(0, zk - 0.01)
        pts = [
            (
                0,
                sy(0, max(z, zv + 0.012))
                - 0.0045
                - 0.004 * np.sin((zk - z) / (zk - zv) * 3.0)
                + 0.016 * sstep(zv + 0.035, zv - 0.02, z),
                z,
                w,
                0.0036,
            )
            for z, w in (
                (zk - 0.018, 0.0095),
                (zk - 0.050, 0.0140),
                (zk - 0.095, 0.0185),
                (zv + 0.045, 0.0210),
                (zv - 0.012, 0.0215),
            )
        ]  # its end is tucked behind the buttons
        T_.add(limb(pts, n=5))
        T_.add(
            limb(
                [
                    (0, yk - 0.0065, zk + 0.012, 0.0150, 0.0085),
                    (0, yk - 0.0085, zk - 0.004, 0.0125, 0.0090),
                    (0, yk - 0.0070, zk - 0.018, 0.0085, 0.0060),
                ],
                n=3,
            ),
            0.002,
        )
        T_.cut(limb([(0, yk - 0.020, zk - 0.024, 0.0022), (0.002, yk - 0.016, zk - 0.050, 0.0014)]), 0.006)
        tie = T_.mesh("tie", 260).normals()
        tie.tint(c.tie_c, "cloth")
    cu = [Field(m(WR) - V((0.07,) * 3), m(WR) + V((0.07,) * 3), 0.0028) for m in (lambda v: v, mx)]
    cuffs = []
    for q, m in zip(cu, (lambda v: v, mx)):
        q.add(limb([(*m(EB.lerp(WR, 0.93)), 0.0300 * c.arm), (*m(EB.lerp(WR, 1.0)), 0.0310 * c.arm, 0.0290 * c.arm)], n=2))
        w0 = m(EB.lerp(WR, 1.0))
        q.cut(limb([(*m(EB.lerp(WR, 0.985)), 0.0275 * c.arm, 0.0255 * c.arm), (*m(EB.lerp(WR, 1.3)), 0.034 * c.arm)], n=2))
        n_ = np.array(m(ax_))
        off = float(np.array(w0) @ n_)
        q.D = np.maximum(q.D, np.broadcast_to(sum(a_ * n_[i] for i, a_ in enumerate(q.grid())) - off - 0.010, q.D.shape)).astype(
            F
        )
        cuffs.append(q.mesh("cuff", 110).normals())
    # hands, flat on the thighs
    hk = dict(
        L=c.hl,
        r=c.hr_,
        bony=c.bony,
        curl=10,
        sleeve=0.036,
        splay=getattr(c, "splay", (5, 1, -3, -8)),
        spots=c.spots,
        veins=c.veins,
        skin=c.skin,
        wrist=0.0245 * c.arm,
        tri=c.n_hand,
    )
    handl, JL, FR, nl = bare_hand(WR, HD, J["hw"], "hand_l", **hk)
    handr, _, _, nr = bare_hand(WR, HD, J["hw"], "hand_r", right=True, **hk)
    # bones
    r = Rig(name + "_rig")
    r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False)
    S = J["spine"]
    r.bone("hips", "root", S[0], S[1]).bone("spine", "hips", S[1], S[2]).bone("chest", "spine", S[2], S[3]).bone(
        "neck", "chest", S[3], S[4]
    ).bone("head", "neck", S[4], V(S[4]) + V((0, 0, 0.19)))
    face_bones(r, head_at, 1.0, c.p.mw, c.p.mz)
    for s, m in (("l", V), ("r", mx)):
        r.bone("foot_" + s, "hips", m(ANK), m(BALL), up=(0, 0, 1)).bone("toe_" + s, "foot_" + s, m(BALL), m(TOE), up=(0, 0, 1))
        r.bone("clavicle_" + s, "chest", m((0.03, SH.y + 0.01, SH.z + 0.035)), m(SH)).bone(
            "upperarm_" + s, "clavicle_" + s, m(SH), m(EB), up=(0, -1, 0)
        ).bone("elbow_" + s, "upperarm_" + s, m(EB), m(EB + V((0, 0, -0.04))), up=(0, -1, 0)).bone(
            "forearm_" + s, "upperarm_" + s, m(EB), m(WR), up=(0, 0, 1)
        )
        hand_bones(r, JL, WR, FR, s, "forearm_" + s, s == "r")
    r.build()
    r.HF = FR
    r.elbow = (EB - (SH + (WR - SH) * ((EB - SH).dot(WR - SH) / (WR - SH).length_squared))).normalized()
    r.HALF = [("elbow_" + s, "forearm_" + s) for s in "lr"]
    B = ["hips", "spine", "chest", "neck", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "forearm_l", "forearm_r"]

    def post(n, A, P):
        n, A = halves(n, A, [("elbow_" + s, "upperarm_" + s, "forearm_" + s) for s in "lr"])
        lap = sstep(hem + 0.10, hem + 0.02, P[:, 2]) * (np.abs(P[:, 0]) < 0.20)
        return carve(n, A, "hips", lap, ["spine", "chest"])

    card.bind(
        r,
        B,
        it=22,
        rad=dict(
            chest=0.07, spine=0.07, hips=0.09, neck=-0.02, forearm_l=-0.02, forearm_r=-0.02, clavicle_l=0.02, clavicle_r=0.02
        ),
        post=post,
    )
    r.attach(card.o)
    for o in [but] + ([pat.o] if pat else []) + ([tie.o] if tie else []) + [shirt.o]:
        kd = KDTree(len(card.P))
        if o is but or o is not None:
            v0 = card.o.data.vertices
            kd = KDTree(len(v0))
            [kd.insert(v.co, i) for i, v in enumerate(v0)]
            kd.balance()
            nm = {g.index: g.name for g in card.o.vertex_groups}
            for v in o.data.vertices:
                W_ = {}
                for _, i, d in kd.find_n(v.co, 3):
                    for g in v0[i].groups:
                        W_[nm[g.group]] = W_.get(nm[g.group], 0) + g.weight / (d + 0.004)
                if o in (shirt.o, tie.o if tie else None):
                    W_ = {a_: w_ for a_, w_ in W_.items() if a_ in ("hips", "spine", "chest", "neck")} or {"chest": 1.0}
                if o is shirt.o:
                    k_ = float(sstep(SH.z + 0.055, SH.z + 0.10, v.co.z))
                    tot = sum(W_.values())
                    W_ = {a_: w_ * (1 - k_ * 0.8) for a_, w_ in W_.items()}
                    W_["neck"] = W_.get("neck", 0) + tot * k_ * 0.8
                top = sorted(W_.items(), key=lambda q: -q[1])[:4]
                tot = sum(w_ for _, w_ in top)
                for a_, w_ in top:
                    (o.vertex_groups.get(a_) or o.vertex_groups.new(name=a_)).add([v.index], w_ / tot, "REPLACE")
        r.attach(o)
    leg.rigid("hips")
    r.attach(leg.o)
    sock.rigid("hips")
    r.attach(sock.o)
    shoe.bind(r, ["foot_l", "toe_l", "foot_r", "toe_r"], it=6)
    r.attach(shoe.o)
    for q, s in zip(cuffs, "lr"):
        q.rigid("forearm_" + s)
        r.attach(q.o)
    bind_hand(r, handl, nl, "l")
    bind_hand(r, handr, nr, "r")
    card.tint(c.card_c, "knit")
    leg.tint(c.leg_c, "cloth")
    shoe.tint(c.shoe_c, "leather")
    sock.tint(c.sock_c, "knit")
    shirt.tint(c.shirt_c, "cloth")
    [q.tint(c.shirt_c, "cloth") for q in cuffs]
    pat and pat.tint(c.patch_c, "leather")
    r.G = NS(card=card, leg=leg, shoe=shoe, shirt=shirt, tie=tie, hl=handl, hr=handr, pat=pat)
    return r


def put_head(r, h, E0):
    face_weights(h.hd, E0, h.p)
    r.attach(h.hd.o)
    for o, b in zip(h.eye, ("eye_l", "eye_r")):
        stick(r, o, b)
    for o, b in zip(h.lash, ("lid_l", "lid_r")):
        stick(r, o, b)
    for o in h.brow:
        ride(r, o, h.hd)
    if h.must:
        ride(r, h.must, h.hd)
    for o in (h.hair.o, h.locks):
        stick(r, o, "head")


def sit_pose(r, **t):
    """The sitting body: breathing b (-1..1), lean, turn; hands stay where they are (t = dict of hand targets)."""
    raise NotImplementedError


def cloth_c(base, dark, light, k=0.35, kl=0.3, seed=0, f=30):
    """Worn cloth: lighter where it rubs, darker in the folds and below."""
    D, B, L = lin(dark), lin(base), lin(light)

    def c(P, N):
        n = noise(P.T, f, seed)
        return blend(
            blend(np.repeat(B[None], len(P), 0), D, k * sstep(0.2, -0.8, N[:, 2]) + 0.18 * np.clip(n, 0, 1)),
            L,
            kl * np.clip(-n, 0, 1) ** 1.5 + 0.10 * sstep(0.6, 1, N[:, 2]),
        )

    return c


def airy(r, pose):
    """The shadows are baked while the body holds this pose, so that a hand that lay on the knee is not dark inside."""
    p0 = common._paint

    def paint(objs, ao, samples, ground):
        for b in r.order:
            R3 = r.R[b].to_3x3()
            r.o.pose.bones[b].rotation_quaternion = (R3.inverted() @ pose.Q.get(b, I3) @ R3).to_quaternion()
        bpy.context.view_layer.update()
        p0(objs, ao, samples, ground)
        r.rest()

    common._paint = paint
