"""What stands in the containment cell: Maren herself, eleven years younger and bloodless. Same olive coat, same gloves as the player's hands. Only the camera shows her.
Front -Y. Clips: stand (loop, 5 s), press (2 s, raises her right hand to the glass and keeps it there), walk (loop, 1 s, 1.2 m).
Her face lives a little and wrongly: the lids close one after the other, the eyes lead the head, and at the glass the mouth begins a smile."""

import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "characters"))
from _kit import *
import _head as H

reset()
bpy.context.scene.render.fps = 30
bpy.context.scene.render.fps_base = 1
mat("brow_hair", "4A372C", "matte")
mat("lash", "17100E", "matte")
E0 = V((0, -0.030, 1.572))
W_ = lambda x, y, z: V((x, y, z)) + E0
mx = lambda v: V((-v[0], v[1], v[2]))
SH, EB, WR = V((0.165, 0.018, 1.352)), V((0.236, 0.034, 1.098)), V((0.268, -0.022, 0.868))
HD = (WR - EB).normalized()
HIP, KNEE, ANK, BALL, TOE = (
    V((0.088, 0.010, 0.885)),
    V((0.098, -0.006, 0.490)),
    V((0.102, 0.024, 0.105)),
    V((0.112, -0.110, 0.035)),
    V((0.116, -0.190, 0.035)),
)
f = Field((0, -0.26, 0.60), (0.40, 0.27, 1.52), 0.0046)
f.add(
    limb(
        [
            (0, 0.012, 0.70, 0.172, 0.128),
            (0, 0.010, 0.82, 0.172, 0.132),
            (0, 0.008, 0.94, 0.160, 0.124),
            (0, 0.006, 1.06, 0.138, 0.108),
            (0, 0.008, 1.18, 0.146, 0.112),
            (0, 0.014, 1.28, 0.156, 0.112),
            (0, 0.024, 1.38, 0.118, 0.088),
            (0, 0.022, 1.44, 0.074, 0.070),
        ],
        n=5,
    )
)
f.add(limb([(SH.x * 0.40, 0.026, 1.402, 0.056), (*SH, 0.060), (*SH.lerp(EB, 0.45), 0.053), (*EB, 0.047)], n=5), 0.040)
f.add(limb([(*EB, 0.047), (*EB.lerp(WR, 0.5), 0.042), (*EB.lerp(WR, 0.92), 0.038)]), 0.018)


def bend(z, at, w):
    return np.exp(-(((z - at) / w) ** 2))


def coat_folds(x, y, z):
    """Cloth folds where the arm bends and where the sleeve ends, slack ones over the belt; hardly any on the upper arm."""
    ax = np.abs(x)
    cx = np.interp(z, (WR.z, EB.z, SH.z), (WR.x, EB.x, SH.x))
    cy = np.interp(z, (WR.z, EB.z, SH.z), (WR.y, EB.y, SH.y))
    a = np.arctan2(y - cy, ax - cx)
    arm = sstep(0.150, 0.185, ax + np.maximum(0, 1.0 - z) * -0.10) * (z < 1.36)
    env = 0.16 + 0.95 * bend(z, 1.105, 0.055) + 0.65 * bend(z, 0.945, 0.040) + 0.35 * bend(z, 1.26, 0.040)
    one = 0.5 + 0.5 * np.cos(a + 1.3 + 3 * np.sin(z * 19))
    q = np.sin(z * 2 * np.pi / 0.052 + 1.7 * np.sin(a + 0.6) + 1.3 * np.sin(z * 31))
    sleeve = 0.0062 * env * one * (np.abs(q) ** 0.7 * np.sign(q))
    t = np.arctan2(y, x)
    u = np.sin((z + 0.42 * ax + 0.02 * np.sin(t * 3 + 1)) * 2 * np.pi / 0.088 + 0.9 * np.sin(x * 17))
    trunk = (
        0.0052 * u * bend(z, 1.095, 0.055) * (0.45 + 0.55 * np.sin(t * 3 + z * 11))
        + 0.0050 * np.sin(t * 9 + 2.2 * np.sin(t * 2) + z * 4) * sstep(1.00, 0.72, z)
        + 0.0034 * np.sin((z * 0.8 + x * 1.1) * 2 * np.pi / 0.12) * bend(z, 1.27, 0.07)
    )
    return -(sleeve * arm + trunk * (1 - arm))


f.mirror()
f.disp(coat_folds)
f.cut(ring((0, 0.008, 1.045), 0.141, 0.006, None, 1.0, 0.78), 0.018)
f.cut(rbox((0, 0, 0.62), (0.5, 0.5, 0.075), 0.002))
f.add(ring((0, 0.012, 1.432), 0.066, 0.015, (12, 0, 0), 1.0, 0.95), 0.010)


def front(x, z):  # y of the cloth at the front
    c = f.D[int(round((x - f.lo[0]) / f.v)), :, int(round((z - f.lo[2]) / f.v))]
    n = int(np.argmax(c < 0))
    return float(f.lo[1] + (n - c[n] / min(c[n] - c[n - 1], -1e-6) * -1) * f.v) if n else 0.0


ZS = (0.70, 0.76, 0.82, 0.88, 0.94, 1.00, 1.06, 1.12, 1.18, 1.24, 1.30, 1.36)
YS = np.convolve(np.pad([front(-0.008, z) for z in ZS], 1, "edge"), (0.25, 0.5, 0.25), "valid")
ye = lambda z: np.interp(z, ZS, YS)
f.add(limb([(-0.010, float(ye(z)) - 0.0005, z, 0.025, 0.0068) for z in ZS], side=(1, 0, 0), n=4), 0.002)
f.cut(limb([(0.0165, float(ye(z)) - 0.004, z, 0.0020) for z in ZS]), 0.002)  # the front laps over
BT = (0.79, 0.90, 1.00, 1.11, 1.21, 1.31)
for z in BT:
    f.add(ell((-0.012, float(ye(z)) - 0.0088, z), (0.0090, 0.0036, 0.0090)), 0.0006)
    f.cut(ell((-0.012, float(ye(z)) - 0.0126, z), (0.0050, 0.0016, 0.0050)), 0.0006)
for sg in (1, -1):
    f.add(
        limb(
            [
                (sg * 0.000, 0.112, 1.462, 0.020, 0.0060),
                (sg * 0.066, 0.088, 1.458, 0.021, 0.0062),
                (sg * 0.100, 0.024, 1.450, 0.024, 0.0066),
                (sg * 0.080, -0.052, 1.420, 0.028, 0.0066),
                (sg * 0.044, -0.092, 1.374, 0.015, 0.0052),
            ],
            side=(sg * 0.55, -0.35, -0.75),
            n=4,
        ),
        0.002,
    )  # turned-down collar, points at the front
    f.add(rbox((sg * 0.092, -0.112, 0.826), (0.052, 0.019, 0.058), 0.010, (2, 0, sg * 22)), 0.004)
    f.add(rbox((sg * 0.093, -0.117, 0.884), (0.056, 0.021, 0.020), 0.006, (4, 0, sg * 22)), 0.0015)
    f.add(ell((sg * 0.100, -0.137, 0.875), (0.0065, 0.004, 0.0065)), 0.0006)  # pocket, flap, button
    m_ = (lambda v: v) if sg > 0 else mx
    c_ = m_(EB.lerp(WR, 0.84))
    h_ = m_(HD)
    f.cut(ring(c_, 0.043, 0.004, V((0, 0, 1)).rotation_difference(h_).to_matrix()), 0.004)
f.cut(ring((0, 0.012, 1.262), 0.160, 0.0024, None, 1.0, 0.72), 0.003)
coat = f.mesh("coat", 5400).normals()
g = Field((0, -0.28, -0.02), (0.25, 0.20, 0.80), 0.0050)
g.add(
    limb(
        [
            (0.078, 0.012, 0.78, 0.084, 0.096),
            (0.090, 0.006, 0.62, 0.072, 0.080),
            (0.096, -0.004, 0.50, 0.062, 0.068),
            (0.099, 0.006, 0.40, 0.062, 0.070),
            (0.101, 0.014, 0.29, 0.060, 0.068),
        ]
    ),
    0.02,
)
g.disp(
    lambda x, y, z: -(
        0.0062
        * (0.25 + bend(z, 0.47, 0.075) + 0.9 * bend(z, 0.335, 0.040))
        * np.sin((z + 0.30 * y + 0.35 * x) * 2 * np.pi / 0.066 + 1.2 * np.sin(z * 37))
        * (0.45 + 0.55 * np.cos(np.arctan2(y, x - 0.097) * 1.0 + 1.4 + 4 * np.sin(z * 13)))
    )
    * sstep(0.26, 0.31, z)
)
g.add(limb([(0.102, 0.018, 0.305, 0.064, 0.072), (0.102, 0.020, 0.19, 0.051, 0.060), (0.103, 0.024, 0.10, 0.048, 0.062)]), 0.008)
g.add(
    limb(
        [
            (0.103, 0.044, 0.056, 0.044, 0.044),
            (0.107, -0.03, 0.058, 0.044, 0.046),
            (0.112, -0.125, 0.042, 0.048, 0.035),
            (0.113, -0.165, 0.037, 0.040, 0.030),
        ],
        n=4,
    ),
    0.02,
)
g.disp(lambda x, y, z: np.maximum(0.004 - z, 0) * 4)
g.mirror()
legs = g.mesh("legs", 1700).normals()


def glove(name):
    hs, J, fr = hand(
        WR,
        HD,
        (0, -1, -0.05),
        L=0.178,
        palm=0.094,
        width=0.080,
        flen=(0.385, 0.425, 0.395, 0.310),
        r=0.0092,
        bony=0.06,
        curl=9,
        splay=(-3, -1, 2, 5),
        thick=1.0,
    )
    h = Field(WR + V((-0.17, -0.20, -0.22)), WR + V((0.17, 0.14, 0.12)), 0.0026)
    h.add(hs[-3:], 0.012)
    h.add([q for i, q in enumerate(hs[:-3]) if i % 2], 0.010)
    h.add([q for i, q in enumerate(hs[:-3]) if not i % 2], 0.003)
    e = WR - HD * 0.045
    h.add(limb([(*WR, 0.029, 0.025), (*e, 0.036, 0.033)], n=3), 0.012)
    return h.mesh(name, 950).normals(), J, fr


hl, J, FR = glove("glove_l")
hr, _, _ = glove("glove_r")
o = hr.o
o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
o.data.flip_normals()
hr.P[:, 0] *= -1
hr.N[:, 0] *= -1
hr.normals()
hd = H.face(5600, up=0.0052, bags=0)
pale = dict(H.SK, base=lin("B9A9A2"), rose=lin("A08886"), lip=lin("8A6A6A"), cold=lin("9FA0A6"))
eyes = [H.eyeball(1, "3F4A4E"), H.eyeball(-1, "3F4A4E")]
bl = H.brows_lashes(up=0.0052, worry=0.0014, thick=0.88)
for q in bl[0::2]:
    q.data.transform(Matrix.Translation((0, -0.0042, -0.0010)))  # brows clear of the forehead, as with tess
for q in eyes + bl:
    q.data.transform(Matrix.Translation(E0))
hd.shift(E0)
hair, line = H.parted_hair(hd, coat, E0)


def skin(P, N):
    c = H.skin_tint(P - np.array(E0), N, pale, 0.35)
    d = np.min(np.linalg.norm(P[:, None] - line[None], axis=2), 1)
    up = P[:, 2] > E0.z + 0.02
    return blend(c, lin("5A4438"), 0.75 * sstep(0.0085, 0.0015, d) * up)  # roots at the hair line


hd.tint(skin, "skin")
r = Rig("echo_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False)
r.bone("hips", "root", (0, 0.010, 0.930), (0, 0.010, 1.03)).bone("spine", "hips", (0, 0.010, 1.03), (0, 0.010, 1.17)).bone(
    "chest", "spine", (0, 0.010, 1.17), (0, 0.028, 1.40)
).bone("neck", "chest", (0, 0.028, 1.40), (0, 0.008, 1.495)).bone("head", "neck", (0, 0.008, 1.495), (0, 0.008, 1.69))
H.face_bones(r, E0)
for s, m in (("l", V), ("r", mx)):
    r.bone("thigh_" + s, "hips", m(HIP), m(KNEE), up=(0, -1, 0)).bone(
        "shin_" + s, "thigh_" + s, m(KNEE), m(ANK), up=(0, -1, 0)
    ).bone("foot_" + s, "shin_" + s, m(ANK), m(BALL), up=(0, 0, 1)).bone("toe_" + s, "foot_" + s, m(BALL), m(TOE), up=(0, 0, 1))
    r.bone("clavicle_" + s, "chest", m((0.03, 0.02, 1.385)), m(SH)).bone(
        "upperarm_" + s, "clavicle_" + s, m(SH), m(EB), up=(0, -1, 0)
    ).bone("forearm_" + s, "upperarm_" + s, m(EB), m(WR), up=(0, -1, 0))
    hand_bones(r, J, WR, FR, s, "forearm_" + s, s == "r")
r.build()
r.heel = 0.070
r.HF = FR
r.elbow = V((0.3, 1, 0))
coat.bind(
    r,
    [
        "hips",
        "spine",
        "chest",
        "neck",
        "thigh_l",
        "thigh_r",
        "clavicle_l",
        "clavicle_r",
        "upperarm_l",
        "upperarm_r",
        "forearm_l",
        "forearm_r",
    ],
    it=20,
    rad={"chest": 0.07, "spine": 0.06, "hips": 0.08, "thigh_l": -0.02, "thigh_r": -0.02, "forearm_l": -0.03, "forearm_r": -0.03},
)
r.attach(coat.o)
legs.bind(r, ["thigh_l", "shin_l", "foot_l", "toe_l", "thigh_r", "shin_r", "foot_r", "toe_r"], it=16)
r.attach(legs.o)
for q, s in ((hl, "l"), (hr, "r")):
    q.bind(r, ["forearm_" + s, "hand_" + s] + [x + str(k) + "_" + s for x in FING + ("thumb",) for k in (1, 2, 3)], it=10)
    r.attach(q.o)
H.face_weights(hd, E0)
r.attach(hd.o)


def stick(o, bone):
    g_ = o.vertex_groups.new(name=bone)
    g_.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    r.attach(o)


for o, b in zip(eyes, ("eye_l", "eye_r")):
    stick(o, b)
for o, b in zip(bl, ("brow_l", "lid_l", "brow_r", "lid_r")):
    stick(o, b)
G_ = [
    hair.vertex_groups.new(name=n) for n in ("head", "chest")
]  # the ends lie on the shoulders and stay there when she turns her head
for i, v in enumerate(hair.data.vertices):
    k = 0.45 * float(sstep(E0.z - 0.075, E0.z - 0.145, v.co.z))
    G_[0].add([i], 1 - k, "REPLACE")
    G_[1].add([i], k, "REPLACE")
r.attach(hair)
OL, OD = lin("6F6C58"), lin("413F33")


def coat_c(P, N):
    x, y, z = P.T
    c = blend(
        np.repeat(OL[None], len(P), 0),
        OD,
        0.45 * sstep(0.2, -0.7, N[:, 2])
        + 0.35 * (np.abs(x - 0.016) < 0.005) * (y < -0.05)
        + 0.45 * sstep(0.722, 0.705, z)
        + 0.30 * (np.abs(z - 1.045) < 0.008) * (np.abs(x) < 0.17),
    )
    worn = np.clip(np.sin(x * 37 + z * 29) * np.sin(z * 61 - y * 43), 0, 1)
    c = blend(
        c,
        lin("8E8C80"),
        0.30 * worn + 0.25 * sstep(1.40, 1.46, z) + 0.22 * np.exp(-(((z - EB.z) / 0.03) ** 2)) * (y > 0.05) * (np.abs(x) > 0.19),
    )
    b = (np.abs(x + 0.012) < 0.0095) * (y < -0.05) * (np.min(np.abs(z[:, None] - np.array(BT)), 1) < 0.0095) * (N[:, 1] < -0.2)
    return blend(c, lin("2A241E"), 0.8 * b)


coat.tint(coat_c, "cloth")
legs.tint(lambda P, N: np.where((P[:, 2] < 0.262)[:, None], lin("3A2E26"), lin("2B3038")), "cloth")
for h in (hl, hr):
    h.tint(
        lambda P, N: blend(np.repeat(lin("565048")[None], len(P), 0), lin("322D29"), 0.4 * sstep(0.3, -0.6, N[:, 2])), "leather"
    )
S1 = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph))
C1 = lambda t, k=1, ph=0: math.cos(2 * math.pi * (k * t + ph))


def fing(p, s, c=14, sp=0):
    for i, x in enumerate(FING):
        hrot(p, s, x + "1", c * (1 + 0.12 * i), sp * (1.5 - i))
        hrot(p, s, x + "2", c * 1.3)
        hrot(p, s, x + "3", c * 0.8)
    hrot(p, s, "thumb1", c * 0.3, sp)
    hrot(p, s, "thumb2", c * 0.5)


def eyes_(p, yaw=0, pitch=0, l=0, r_=0):
    """Both eyes, and how far each lid is shut (below 0: wide open)."""
    for s, k in (("l", l), ("r", r_)):
        p.r("eye_" + s, x=-pitch, z=yaw)
        p.r("lid_" + s, x=41 * k - pitch * 0.5)


def shut(t, a, w):
    return max(0, 1 - abs((t - a) / w)) ** 0.6


def alive(p, t):  # one slow blink in five seconds, the right lid a tenth of a second late; the look slides off and comes back
    g_ = loop_spline([(0, 0), (0.30, 0), (0.40, 5), (0.58, 6), (0.66, -1), (0.80, 0)], t)
    eyes_(p, g_, -0.8 * S1(t, 1, 0.3), shut(t, 0.30, 0.032) - 0.05, shut(t, 0.322, 0.032) - 0.05)
    H.mimic(p, 0.9 + 0.7 * S1(t, 1, 0.6), brow=0.15 * S1(t, 1, 0.2))
    return p


def base(t, live=True):  # she hardly breathes, and she sways like something hanging in water
    p = Pose(r)
    w = S1(t)
    p.move("hips", x=0.010 * w, z=-0.012).r("hips", y=-0.8 * w)
    p.r("spine", x=1 + 0.3 * S1(t, 2)).r("chest", y=1.0 * w).r("neck", x=6).r("head", x=1, y=1.2 * w)
    for s, m in (("l", 1), ("r", -1)):
        p.r("upperarm_" + s, y=m * 7, x=2).r("forearm_" + s, x=-10)
        fing(p, s)
        plant(p, s, x=-m * 0.012, yaw=m * 6)
    return alive(p, t) if live else p


def pressed(t, k):
    """The eyes reach the glass first, then the hand; the smile comes last and is a little too wide."""
    u = t * 5
    q = base(t, False)
    p = base(t, False)
    wide = ease(u / 0.35)
    sm = ease((u - 0.95) / 0.95)
    for w_ in (q, p):
        eyes_(w_, 0, -1.5 * wide, -0.05 - 0.13 * wide, -0.05 - 0.13 * wide)
        H.mimic(w_, 1.2 + 3.2 * ease((u - 0.5) / 0.9) - 1.2 * sm, 1.15 * sm, 0.55 * wide - 0.25 * sm, 0.5 * wide * (1 - sm))
    p.move("hips", x=0.0, y=-0.05, z=-0.014).r("chest", x=5).r("head", x=-4, y=-7)
    p.hand_to("r", (-0.150, -0.455, 1.360), (-0.6, 0.1, -0.9), (0.05, -0.12, 1), (0, -1, -0.10))
    fing(p, "r", 3, 5)
    for s, m in (("l", 1), ("r", -1)):
        plant(p, s, x=-m * 0.012, yaw=m * 6)
    return q.mix(p, k)


def walk(t):
    p = Pose(r)
    p.move("hips", x=0.012 * S1(t), y=0.02, z=-0.045 + 0.014 * C1(t, 2, 0.4)).r("hips", x=2, z=7 * C1(t))
    p.r("spine", x=2, z=-4 * C1(t)).r("chest", z=-6 * C1(t)).r("neck", x=4).r("head", x=-4, z=2 * C1(t))
    for s, m, ph in (("l", 1, t), ("r", -1, t + 0.5)):
        y, z_, pt, toe = stride(ph, 1.2 * 0.60, 0.60, 0.055, strike=14, off=50)
        plant(p, s, x=-m * 0.030, y=y, z=z_, pitch=pt, toe=toe, yaw=m * 5)
        a_ = -m * C1(t)
        p.r("upperarm_" + s, x=-12 * a_ * -1, y=m * 6).r("forearm_" + s, x=-13)
        fing(p, s, 18)
    eyes_(p, -2 * C1(t), 2, -0.10, -0.10)
    H.mimic(p, 1.6 + 0.8 * S1(t, 2), brow=0.2)
    return p


N = 150
r.action("stand", [base(i / N) for i in range(N + 1)])
r.action("press", [pressed(i / 150, ease(i / 52)) for i in range(61)])
N = 30
r.action("walk", [walk(i / N) for i in range(N + 1)])
r.rest()
FT = (0, -0.09, 1.555)
shots = [
    ("face34", (0.55, -0.72, 1.62), FT, "stand", 0, 70),
    ("smile", (0, -0.80, 1.60), FT, "press", 60, 70),
    ("stand", (0.9, -3.0, 1.35), (0, 0, 0.87), "stand", 0, 48),
    ("face", (0.12, -0.95, 1.60), FT, "stand", 0, 70),
    ("press", (0.5, -2.6, 1.5), (0, 0, 1.1), "press", 58, 48),
    ("glass", (0, -2.1, 1.6), (0, -0.1, 1.35), "press", 58, 40),
    ("walk", (3.0, -0.6, 1.0), (0, 0, 0.87), "walk", 3, 48),
    ("back", (-1.2, 2.9, 1.5), (0, 0, 0.87), "stand", 0, 48),
]
finish("echo", budget=24000, samples=32, look=(0, 0, 0.86), dist=3.2, clips=True, shots=shots, views=())
