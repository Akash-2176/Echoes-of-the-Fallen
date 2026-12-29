import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _people import *

# Carl Reedish, 45, Subject 12: a big slow man, head shaved for the electrodes, broken nose, deep-set gentle eyes; pale ward pyjamas, a grey wool blanket he holds shut with his left hand.
start()
K = dict(base="C2A08E", rose="B67A6C", lip="9A6860", bag="8A7078", cold="B5A098", spot="A47C6C")
MARKS = [
    (0.056, -0.056, 0.050),
    (0.030, -0.066, 0.078),
    (0.060, -0.012, 0.065),
    (0.033, 0.000, 0.104),
    (0.056, 0.046, 0.068),
    (0.024, 0.062, 0.094),
]


def make_head(E0):
    hd, p, bare = head(
        5300,
        low=-0.178,
        split=(0.50, 0.20, 0.12, 0.18),
        skull=(0.0775, 0.0930, 0.0770),
        skz=0.041,
        mid=(0.0650, 0.0605, 0.0830),
        fore=(0.0600, 0.0455, 0.0430),
        jaw=[
            (0.0640, 0.000, -0.030, 0.0135),
            (0.0570, -0.014, -0.073, 0.0135),
            (0.0385, -0.054, -0.1040, 0.0130),
            (0.012, -0.0765, -0.1165, 0.0135),
        ],
        chin=((0, -0.0815, -0.1085), (0.0225, 0.0130, 0.0135)),
        cheek=((0.0430, -0.0600, -0.0290), (0.0195, 0.0185, 0.0170)),
        hollow=0.0,
        fat=0.95,
        temple=0.0,
        brow=1.15,
        browz=-0.0015,
        browy=-0.0012,
        socket=1.15,
        nose=((0.0860, 0.0120, 0.0068), (0.0925, 0.0010, 0.0076), (0.0985, -0.0120, 0.0080), (0.1060, -0.0260, 0.0086)),
        ball=(0.1075, -0.0310, 0.0108, 0.0084),
        wing=(0.0135, 0.0078),
        mw=0.0250,
        lu=0.85,
        ll=1.05,
        droop=0.0006,
        fold=0.45,
        lines=0.18,
        crow=0.0,
        bags=0.6,
        hood=0.8,
        up=0.0042,
        lo=0.0038,
        ear=1.06,
        flare=30,
        earx=0.0730,
        neck=0.0600,
        adam=0.7,
        cleft=1.0,
    )
    skew(
        hd,
        lambda P: np.stack(
            [
                0.0030 * np.exp(-(((P[:, 2] + 0.006) / 0.010) ** 2)) * (P[:, 1] < -0.088)
                - 0.0012 * np.exp(-(((P[:, 2] + 0.032) / 0.010) ** 2)) * (P[:, 1] < -0.095),
                0 * P[:, 0],
                -0.0010 * np.tanh(P[:, 0] / 0.02) * np.exp(-(((P[:, 2] - 0.020) / 0.012) ** 2)) * (P[:, 1] < -0.05),
            ],
            1,
        ),
    )  # a nose that was broken once
    hd.tint(lambda P, N: skin_c(P, N, p, K, 0.8, 0.35, 8, stubble=0.42, stub="6A6463", scalp=0.36, scalpc="6E6562"), "skin")
    T = tree(hd.o)
    vs, fs, cs = [], [], []
    sk, ri, mi = lin("B79A8B"), lin("9C6257"), lin("C2A093")
    for i, (x, y, z) in enumerate(MARKS):
        for sg in (1, -1):
            if i == 3 and sg < 0:
                continue
            loc, nn, _, _ = T.find_nearest(V((sg * x * 1.1, y * 1.1, z * 1.1)))
            u = nn.orthogonal().normalized()
            w = nn.cross(u)
            q0 = len(vs)
            vs.append(loc + nn * 0.0004)
            cs.append(mi)
            for r_, c_, h in ((0.0034, mi, 0.0004), (0.0050, ri, 0.0004), (0.0066, sk, -0.0004)):
                for k in range(10):
                    a = 2 * math.pi * k / 10
                    q = loc + (u * math.cos(a) + w * math.sin(a)) * r_
                    l2, n2, _, _ = T.find_nearest(q)
                    vs.append(l2 + n2 * h)
                    cs.append(c_)
            fs += [(q0, q0 + 1 + k, q0 + 1 + (k + 1) % 10) for k in range(10)] + [
                (
                    q0 + 1 + j * 10 + k,
                    q0 + 1 + (j + 1) * 10 + k,
                    q0 + 1 + (j + 1) * 10 + (k + 1) % 10,
                    q0 + 1 + j * 10 + (k + 1) % 10,
                )
                for j in range(2)
                for k in range(10)
            ]
    mk = mesh("marks", vs, fs, "nail", True)
    set_tint(mk, np.array(cs), "skin")
    bm = bmesh.new()
    bm.from_mesh(mk.data)
    bm.normal_update()
    [f.normal_flip() for f in bm.faces if f.normal.dot(f.calc_center_median() - V((0, 0.014, 0.02))) < 0]
    bm.to_mesh(mk.data)
    bm.free()
    bl = brows(hd, "5B4A3E", "7A6656", n=19, wd=0.0015, L=0.0115, worry=0.0040, z0=-0.0015, bush=0.3, seed=5)
    la = lashes(p, "3A2C26")
    ey = eyes("5F5648")
    for q_ in ey + bl + la + [mk]:
        q_.data.transform(Matrix.Translation(E0))
    hd.shift(E0)
    return NS(hd=hd, p=p, marks=mk, brow=bl, lash=la, eye=ey)


if os.environ.get("BUST"):
    make_head(V((0, 0, 1.2)))
    bust("carl")
    sys.exit()

E0 = V((0, -0.030, 1.762))
HIP, KNEE, ANK, BALL, TOE = (
    V((0.100, 0.014, 0.985)),
    V((0.110, -0.004, 0.545)),
    V((0.114, 0.026, 0.112)),
    V((0.128, -0.122, 0.035)),
    V((0.134, -0.205, 0.035)),
)
SH, EBR, WRR = V((0.206, 0.022, 1.500)), V((0.262, 0.044, 1.200)), V((0.288, -0.022, 0.938))
HDR = V((0.10, -0.34, -0.94)).normalized()  # right arm, written as a left one
EBL, WRL = V((0.268, -0.024, 1.222)), V((0.082, -0.216, 1.325))
HDL = V((-0.84, -0.12, 0.53)).normalized()  # left arm: the hand holds the blanket shut
bend = lambda z, at, w: np.exp(-(((z - at) / w) ** 2))
# ------------------------------------------------------------------ pyjama jacket (wide cotton), trousers, slippers
TR = [
    (0, 0.014, 0.86, 0.196, 0.150),
    (0, 0.012, 0.98, 0.192, 0.152),
    (0, 0.008, 1.10, 0.184, 0.150),
    (0, 0.006, 1.22, 0.184, 0.148),
    (0, 0.008, 1.34, 0.194, 0.146),
    (0, 0.018, 1.45, 0.196, 0.128),
    (0, 0.028, 1.535, 0.134, 0.096),
    (0, 0.030, 1.585, 0.086, 0.080),
]
f = Field((-0.42, -0.36, 0.86), (0.42, 0.32, 1.66), 0.0052)
f.add(limb(TR, n=5))
f.add(ell((0, -0.050, 1.09), (0.150, 0.110, 0.130)), 0.06)
BODY = f.copy()
BODY.D = f.D.copy()
SHr, Er, Wr = mx(SH), mx(EBR), mx(WRR)
f.add(limb([(-0.085, 0.032, 1.545, 0.060), (*SHr, 0.065), (*SHr.lerp(Er, 0.45), 0.062), (*Er, 0.058)], n=5), 0.045)
f.add(limb([(*Er, 0.060), (*Er.lerp(Wr, 0.4), 0.057), (*Er.lerp(Wr, 0.90), 0.049)]), 0.014)
f.add(limb([(0.085, 0.032, 1.545, 0.060), (*SH, 0.065), (*SH.lerp(EBL, 0.5), 0.061), (*EBL, 0.055)], n=5), 0.045)
arL = Field((-0.42, -0.36, 0.86), (0.42, 0.32, 1.66), 0.0052)
arL.add(limb([(*EBL, 0.058), (*EBL.lerp(WRL, 0.5), 0.050), (*EBL.lerp(WRL, 0.88), 0.045), (*EBL.lerp(WRL, 0.985), 0.0405)]))


def jf(x, y, z):
    ax = np.abs(x)
    cx = np.interp(z, (Wr.z, Er.z, SHr.z), (Wr.x, Er.x, SHr.x))
    arm = sstep(0.085, 0.060, np.abs(x - cx)) * (x < -0.17) * (z < 1.47)
    an = np.arctan2(y, x)
    w = z + 0.40 * ax + 0.02 * np.sin(an * 3 + 1)
    sl = (
        0.0078
        * (0.2 + bend(z, 1.20, 0.06) + 0.8 * bend(z, 0.985, 0.045) + 0.4 * bend(z, 1.38, 0.05))
        * np.sin((z - 0.8 * y) * 2 * np.pi / 0.060 + 1.6 * np.sin(an * 2 + z * 12) + 1.2 * np.sin(z * 31))
    )
    tr = (
        0.0075 * np.sin(an * 8 + 2.0 * np.sin(an * 2) + z * 5) * sstep(1.22, 0.95, z)
        + 0.0060 * np.sin(w * 2 * np.pi / 0.105 + np.sin(x * 15)) * bend(z, 1.20, 0.10) * (0.5 + 0.5 * np.sin(an * 3 + z * 9))
        + 0.0050 * np.sin((z * 0.9 - ax * 1.1) * 2 * np.pi / 0.12) * bend(z, 1.40, 0.07)
    )
    return -(sl * arm + tr * (1 - arm))


f.disp(jf)
f.cut(rbox((0, 0, 0.84), (0.6, 0.6, 0.055), 0.002))
f.add(ring((0, 0.0, 0.905), 0.001, 0.001), 0)


def yf(D, x, z):
    ix, iz = int(round((x - D.lo[0]) / D.v)), int(round((z - D.lo[2]) / D.v))
    q = D.D[ix, :, iz]
    n = int(np.argmax(q < 0))
    return float(D.lo[1] + (n - q[n] / min(q[n] - q[n - 1], -1e-6) * -1) * D.v) if n else 0.0


X, Y, Z = f.grid()
hv = np.interp(Z, (1.440, 1.445, 1.560, 1.60), (0.004, 0.012, 0.078, 0.098))
f.D = smax(f.D, -np.broadcast_to(np.maximum(np.maximum(np.abs(X) - hv, 1.440 - Z), Y - 0.02), f.D.shape).astype(F), 0.004)
f.cut(limb([(0, 0.012, 1.50, 0.062), (0, 0.020, 1.58, 0.068), (0, 0.012, 1.68, 0.065)]), 0.01)
ZS = np.linspace(0.90, 1.445, 8)
YS = np.convolve(np.pad([yf(f, 0, z) for z in ZS], 1, "edge"), (0.25, 0.5, 0.25), "valid")
ye = lambda z: float(np.interp(z, ZS, YS))
f.add(limb([(-0.004, ye(z) - 0.0008, z, 0.019, 0.0052) for z in ZS], side=(1, 0, 0), n=3), 0.0015)
f.cut(limb([(0.016, ye(z) - 0.004, z, 0.0020) for z in ZS]), 0.002)
for sg in (1, -1):
    f.add(
        limb(
            [
                (sg * 0.004, ye(1.44) - 0.004, 1.442, 0.010, 0.0050),
                (sg * 0.042, yf(f, sg * 0.045, 1.49) - 0.004, 1.492, 0.026, 0.0055),
                (sg * 0.078, -0.040, 1.560, 0.026, 0.0060),
                (sg * 0.080, 0.024, 1.598, 0.022, 0.0060),
                (sg * 0.048, 0.086, 1.606, 0.021, 0.0060),
                (0, 0.102, 1.606, 0.021, 0.0060),
            ],
            side=(sg * 0.75, -0.3, -0.6),
            n=5,
        ),
        0.002,
    )
py = yf(f, -0.115, 1.09)
f.add(rbox((-0.115, py + 0.006, 1.055), (0.056, 0.012, 0.066), 0.006, (2, 0, -24)), 0.003)
f.cut(
    limb([(-0.170, py + 0.018, 1.117, 0.0022), (-0.115, py - 0.006, 1.117, 0.0022), (-0.060, py - 0.018, 1.117, 0.0022)]), 0.003
)  # the pocket with his number
jack = f.mesh(
    "jacket", [(lambda P: (np.abs(P[:, 0]) < 0.16) & (P[:, 1] < 0.02) & (P[:, 2] > 0.88), 1300), (None, 1900)]
).normals()
arL.disp(lambda x, y, z: -0.0052 * sstep(0.125, 0.19, x) * np.sin((x * 1.0 + z * 0.6) * 2 * np.pi / 0.045 + 1.5 * np.sin(z * 40)))
sleL = arL.mesh("sleeve_l", 330).normals()
# trousers
g = Field((-0.001, -0.34, 0.02), (0.30, 0.26, 1.10), 0.0054)
g.add(
    limb(
        [
            (0.070, 0.014, 1.05, 0.112, 0.140),
            (0.092, 0.014, 0.93, 0.108, 0.124),
            (0.102, 0.008, 0.80, 0.096, 0.104),
            (0.108, -0.002, 0.66, 0.086, 0.092),
            (0.111, -0.002, 0.545, 0.080, 0.086),
            (0.113, 0.012, 0.40, 0.078, 0.086),
            (0.115, 0.022, 0.24, 0.074, 0.084),
            (0.115, 0.024, 0.115, 0.072, 0.084),
        ],
        n=4,
    ),
    0.0,
)


def tf(x, y, z):
    a = np.arctan2(y, x - 0.110)
    return -(
        (
            0.0085
            * (0.22 + bend(z, 0.53, 0.10) + 0.95 * bend(z, 0.165, 0.055) + 0.6 * bend(z, 0.90, 0.06))
            * np.sin((z + 0.30 * y + 0.3 * x) * 2 * np.pi / 0.085 + 1.2 * np.sin(z * 29))
            * (0.45 + 0.55 * np.cos(a + 1.4 + 3 * np.sin(z * 11)))
            + 0.0050 * np.sin(a * 5 + z * 6) * bend(z, 0.36, 0.16)
        )
    )


g.disp(tf)
g.cut(rbox((0, 0, 0.02), (0.6, 0.6, 0.065), 0.002))
g.cut(ring((0.115, 0.024, 0.118), 0.083, 0.0022, None, 0.9, 1.02), 0.003)
g.mirror()
trou = g.mesh("trousers", 1650).normals()
h = Field((0, -0.30, -0.012), (0.24, 0.16, 0.19), 0.0038)
h.add(
    limb(
        [
            (ANK.x, 0.062, 0.040, 0.036, 0.034),
            (ANK.x + 0.002, 0.020, 0.052, 0.042, 0.044),
            (0.122, -0.060, 0.050, 0.049, 0.042),
            (0.128, -0.130, 0.040, 0.054, 0.031),
            (0.130, -0.180, 0.034, 0.049, 0.026),
            (0.130, -0.212, 0.030, 0.034, 0.021),
        ],
        side=(1, 0, 0),
        n=4,
    )
)
h.cut(limb([(ANK.x, 0.034, 0.092, 0.034, 0.042), (ANK.x, 0.030, 0.15, 0.040, 0.050)]), 0.006)
h.disp(lambda x, y, z: np.maximum(0.005 - z, 0) * 4 - 0.0012 * np.sin(y * 2 * np.pi / 0.012) * (z > 0.06) * (y < -0.02))
h.cut(ring((0.124, -0.050, 0.0165), 0.052, 0.0018, None, 1.0, 3.0), 0.002)
h.add(ring((ANK.x, 0.016, 0.083), 0.040, 0.0050, (12, 0, 0), 1.0, 1.32), 0.004)
an = limb([(ANK.x, 0.026, 0.055, 0.034, 0.042), (ANK.x, 0.028, 0.13, 0.036, 0.040), (ANK.x, 0.026, 0.20, 0.046, 0.050)])
h.mirror()
slip = h.mesh("slippers", 900).normals()
ak = Field((0, -0.10, 0.02), (0.24, 0.14, 0.26), 0.0045)
ak.add(an)
ak.mirror()
ank = ak.mesh("ankles", 220).normals()
# skin in the open collar
t = Field((-0.12, -0.16, 1.40), (0.12, 0.10, 1.66), 0.0042)
t.add(
    limb(
        [
            (0, 0.014, 1.40, 0.130, 0.100),
            (0, 0.020, 1.47, 0.108, 0.092),
            (0, 0.024, 1.54, 0.074, 0.074),
            (0, 0.018, 1.60, 0.058, 0.058),
        ]
    )
)
[
    t.cut(
        limb([(sg * 0.006, -0.098, 1.462, 0.004), (sg * 0.050, -0.074, 1.512, 0.004), (sg * 0.085, -0.040, 1.530, 0.004)]), 0.012
    )
    or t.add(
        limb([(sg * 0.012, -0.092, 1.482, 0.010), (sg * 0.055, -0.062, 1.528, 0.009), (sg * 0.095, -0.020, 1.545, 0.010)]), 0.012
    )
    for sg in (1, -1)
]
t.cut(rbox((0, 0.15, 1.5), (0.2, 0.13, 0.3), 0.001))
chest = t.mesh("throat", 300).normals()
# ------------------------------------------------------------------ hands
hr, JR, FRr, nr = bare_hand(
    WRR,
    HDR,
    (-0.25, -0.90, 0.30),
    "hand_r",
    right=True,
    L=0.205,
    r=0.0104,
    bony=0.25,
    curl=11,
    sleeve=0.040,
    splay=(0, 0, 0, 1),
    wrist=0.0290,
    tri=1000,
    skin=K,
    spots=0.2,
    veins=0.2,
    width=0.092,
)
hl, JL, FRl, nl = bare_hand(
    WRL,
    HDL,
    (0.50, 0.02, 0.86),
    "hand_l",
    L=0.205,
    r=0.0104,
    bony=0.25,
    curl=11,
    sleeve=0.028,
    splay=(2, 0, -2, -5),
    wrist=0.0290,
    tri=950,
    skin=K,
    spots=0.2,
    veins=0.2,
    width=0.092,
)
# ------------------------------------------------------------------ blanket: a sheet that hugs shoulders, back and the raised arm, gathered in the left fist
B = Field((-0.42, -0.36, 0.90), (0.42, 0.32, 1.66), 0.0052)
bd = np.minimum(np.minimum(f.D, arL.D), 0.08)


def blur(a, k):
    for ax in range(3):
        for _ in range(k):
            a = (np.roll(a, 1, ax) + a + np.roll(a, -1, ax)) / 3
    return a


hull = Field((-0.42, -0.36, 0.90), (0.42, 0.32, 1.66), 0.0052)
hull.add(
    limb(
        [
            (0, 0.040, 0.92, 0.262, 0.150),
            (0, 0.036, 1.10, 0.268, 0.150),
            (0, 0.034, 1.30, 0.262, 0.142),
            (0, 0.036, 1.46, 0.205, 0.122),
            (0, 0.046, 1.56, 0.118, 0.086),
            (0, 0.050, 1.60, 0.094, 0.076),
        ],
        n=4,
    )
)
off = [int(round((f.lo[2] * 0 + 0.90 - 0.86) / 0.0052))]
E_ = Field((-0.42, -0.36, 0.90), (0.42, 0.32, 1.66), 0.0052).sample(NS(lo=f.lo, v=f.v, n=f.n, D=np.minimum(bd, 0.3).astype(F)))
WL_ = (V((0.50, 0.02, 0.86)) - HDL * V((0.50, 0.02, 0.86)).dot(HDL)).normalized()
NL_ = HDL.cross(WL_)
GP = WRL + HDL * 0.100 + NL_ * 0.030  # GP: where the hand gathers it
D = blur(np.minimum(E_.D - 0.004, hull.D + 0.02 * 0), 7)
X, Y, Z = B.grid()
an = np.arctan2(X - GP.x, Z - GP.z)
rr = np.sqrt((X - GP.x) ** 2 + (Z - GP.z) ** 2)
fr = sstep(0.02, -0.05, Y)
ab = np.arctan2(X, Y + 0.05)
wr = fr * 0.0105 * np.sin(an * 9 + 1.2 * np.sin(rr * 22)) * sstep(0.03, 0.12, rr) * sstep(0.36, 0.16, rr) + (1 - fr) * (
    0.0100 * np.sin(ab * 9 + 1.5 * np.sin(ab * 2.3) + Z * 2) * sstep(1.42, 1.05, Z)
    + 0.0065 * np.sin((Z * 1.0 + 0.55 * np.abs(X)) * 2 * np.pi / 0.10 + ab) * bend(Z, 1.38, 0.09)
)
D = D - 0.009 - wr
D = (
    np.minimum(
        D,
        np.broadcast_to(
            limb(
                [
                    (GP.x + 0.018, GP.y + 0.050, GP.z + 0.030, 0.026),
                    (GP.x + 0.004, GP.y + 0.026, GP.z - 0.028, 0.026),
                    (GP.x - 0.004, GP.y + 0.046, GP.z - 0.080, 0.030),
                ]
            )[0](X, Y, Z),
            D.shape,
        ),
    )
    if 0
    else D
)
lo_ = 1.030 + 0.018 * np.sin(X * 21) + 0.55 * np.maximum(-0.16 - X, 0) * (X < -0.16) + 0.30 * sstep(-0.02, -0.22, Y) * 0  # hem
hemR = lo_ + (1.215 - lo_) * sstep(-0.075, -0.200, X)  # the right arm is free from the elbow down
front = np.where(
    X < GP.x,
    GP.z - 0.085 - 0.60 * (GP.x - X) + 0.75 * np.maximum(-X - 0.17, 0),
    np.where(X < 0.055, 1.10 + 3.5 * np.maximum(0.055 - X, 0), 1.075 + 0.05 * np.sin(X * 30)),
)  # lower edge in front: from the fist up over the right shoulder; the left half hangs
neck = GP.z + 0.030 + np.interp(np.abs(X - GP.x * 0.6), (0, 0.012, 0.075, 0.11, 0.2), (-0.02, 0.0, 0.150, 0.30, 0.6))
m = np.maximum(np.where(Y < -0.035, np.maximum(front - Z, Z - neck), hemR - Z), Z - 1.612)
body = np.maximum(D, -(D + 0.0125))
m = np.where(Y < -0.035, m, np.maximum(hemR - Z, Z - 1.612))
B.D = np.maximum(body, np.clip(m, -0.2, 0.2) * 0.8).astype(F)
B.cut(limb([(0, 0.010, 1.56, 0.074, 0.066), (0, 0.012, 1.66, 0.080, 0.076)]), 0.008)
B.cut(limb([(*EBL.lerp(WRL, 0.84), 0.054), (*WRL, 0.052), (*(WRL + HDL * 0.06), 0.062)]), 0.010)
g_ = lambda k, y, r_: (*(GP + WL_ * k + V((0, y, 0))), r_)
B.add(
    limb(
        [
            (0.078, -0.092, 1.560, 0.020),
            (0.056, -0.150, 1.490, 0.024),
            g_(0.062, 0.012, 0.020),
            g_(0.030, 0, 0.0165),
            g_(-0.030, 0, 0.0165),
            g_(-0.070, 0.014, 0.023),
            (GP.x - 0.030, GP.y + 0.050, GP.z - 0.115, 0.030),
            (GP.x + 0.030, GP.y + 0.050, GP.z - 0.170, 0.024),
        ],
        n=5,
    ),
    0.022,
)
blan = B.mesh("blanket", 2700).normals()
num = text("number", "12", 0.040, (-0.115, py - 0.0085, 1.052), "ink", (math.pi / 2 + 0.04, 0, -0.42), 0.0006)
bm = bmesh.new()
bm.from_mesh(num.data)
bmesh.ops.delete(bm, geom=[q for q in bm.faces if abs(q.normal.z) < 0.5], context="FACES")
bm.to_mesh(num.data)
bm.free()
num.data.transform(num.matrix_world)
num.matrix_world = Matrix.Identity(4)
bt = [
    cyl("button", 0.0078, 0.0040, (-0.004, ye(z) - 0.0078, z), "nail", (math.pi / 2, 0, 0), 9) for z in (0.97, 1.085, 1.20, 1.315)
]
but = join(bt, "buttons")
set_tint(but, np.repeat(lin("C9C3B4")[None], len(but.data.vertices), 0), "matte")
hd = make_head(E0)
# ------------------------------------------------------------------ bones
r = Rig("carl_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False)
S = [V(q) for q in ((0, 0.014, 1.030), (0, 0.012, 1.150), (0, 0.012, 1.300), (0, 0.032, 1.555), (0, 0.010, 1.685))]
r.bone("hips", "root", S[0], S[1]).bone("spine", "hips", S[1], S[2]).bone("chest", "spine", S[2], S[3]).bone(
    "neck", "chest", S[3], S[4]
).bone("head", "neck", S[4], S[4] + V((0, 0, 0.21)))
face_bones(r, E0, 1.0, hd.p.mw, hd.p.mz)
for s, m in (("l", V), ("r", mx)):
    r.bone("thigh_" + s, "hips", m(HIP), m(KNEE), up=(0, -1, 0)).bone(
        "hipj_" + s, "hips", m(HIP), m(HIP + V((0, 0, -0.05))), up=(0, -1, 0)
    ).bone("shin_" + s, "thigh_" + s, m(KNEE), m(ANK), up=(0, -1, 0)).bone(
        "knee_" + s, "thigh_" + s, m(KNEE), m(KNEE + V((0, 0, -0.05))), up=(0, -1, 0)
    ).bone(
        "foot_" + s, "shin_" + s, m(ANK), m(BALL), up=(0, 0, 1)
    ).bone(
        "toe_" + s, "foot_" + s, m(BALL), m(TOE), up=(0, 0, 1)
    )
    eb, wr = (EBL, WRL) if s == "l" else (EBR, WRR)
    r.bone("clavicle_" + s, "chest", m((0.035, 0.024, 1.535)), m(SH)).bone(
        "upperarm_" + s, "clavicle_" + s, m(SH), m(eb), up=(0, -1, 0)
    ).bone("elbow_" + s, "upperarm_" + s, m(eb), m(eb + V((0, 0, -0.04))), up=(0, -1, 0)).bone(
        "forearm_" + s, "upperarm_" + s, m(eb), m(wr), up=(0, -1, 0)
    )
    hand_bones(r, JL if s == "l" else JR, wr, FRl if s == "l" else FRr, s, "forearm_" + s, s == "r")
r.build()
r.heel = 0.062
r.HALF = [(a + s, b + s) for a, b in (("elbow_", "forearm_"), ("knee_", "shin_"), ("hipj_", "thigh_")) for s in "lr"]
HF = {"l": FRl, "r": FRr}
pole_ = lambda a, b, c: (b - (a + (c - a) * ((b - a).dot(c - a) / (c - a).length_squared))).normalized()
PO = {"l": pole_(SH, EBL, WRL), "r": pole_(SH, EBR, WRR)}
LEGH = [("hipj_l", "hips", "thigh_l"), ("hipj_r", "hips", "thigh_r")]
KN = [("knee_l", "thigh_l", "shin_l"), ("knee_r", "thigh_r", "shin_r")]


def jp(n, A, P):
    global JA
    JA = (list(n), A.copy())
    lap = sstep(1.02, 0.90, P[:, 2]) * (P[:, 1] < 0.06) * (np.abs(P[:, 0]) < 0.24) * 0.85
    L = sstep(-0.03, 0.03, P[:, 0])
    n, A = carve(n, A, "thigh_l", lap * L, ["hips", "spine"])
    n, A = carve(n, A, "thigh_r", lap * (1 - L), ["hips", "spine"])
    return halves(n, A, LEGH + [("elbow_r", "upperarm_r", "forearm_r")])


jack.bind(
    r,
    ["hips", "spine", "chest", "neck", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "forearm_r"],
    it=22,
    rad=dict(chest=0.08, spine=0.08, hips=0.10, neck=-0.02, forearm_r=-0.02),
    post=jp,
)
r.attach(jack.o)
sleL.bind(r, ["upperarm_l", "forearm_l"], it=8)
r.attach(sleL.o)
trou.bind(
    r,
    ["hips", "thigh_l", "shin_l", "thigh_r", "shin_r"],
    it=30,
    rad=dict(hips=0.055),
    post=lambda n, A, P: halves(n, A, LEGH + KN),
)
r.attach(trou.o)
slip.bind(r, ["foot_l", "toe_l", "foot_r", "toe_r"], it=10)
r.attach(slip.o)
ank.bind(r, ["shin_l", "foot_l", "shin_r", "foot_r"], it=5)
r.attach(ank.o)
chest.bind(r, ["chest", "neck"], it=6)
r.attach(chest.o)


def bp(n, A, P):
    ix = [jack.kd.find(q)[1] for q in P]
    A = blan.smooth(JA[1][ix], 14)
    n = list(JA[0])
    d = np.linalg.norm(P - np.array(GP + V((0.01, 0.02, 0))), axis=1)
    n, A = carve(n, A, "hand_l", sstep(0.115, 0.050, d))
    d2 = seg_dist(P, EBL, WRL)
    return carve(
        n,
        A,
        "forearm_l",
        0.6 * sstep(0.12, 0.075, d2) * (P[:, 1] < 0.0) * (P[:, 0] > 0.02),
        ["chest", "spine", "hips", "upperarm_l"],
    )


blan.bind(
    r,
    ["hips", "spine", "chest", "neck", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"],
    it=34,
    rad=dict(chest=0.09, spine=0.09, hips=0.10, neck=0.0, clavicle_l=0.03, clavicle_r=0.03),
    post=bp,
)
r.attach(blan.o)


def like(o, sk):
    v0 = sk.o.data.vertices
    kd = KDTree(len(v0))
    [kd.insert(v.co, i) for i, v in enumerate(v0)]
    kd.balance()
    nm = {q.index: q.name for q in sk.o.vertex_groups}
    c0 = {}
    for v in o.data.vertices:
        for q in v0[kd.find(v.co)[1]].groups:
            (o.vertex_groups.get(nm[q.group]) or o.vertex_groups.new(name=nm[q.group])).add([v.index], q.weight, "REPLACE")
    r.attach(o)


like(but, jack)
like(num, jack)
bind_hand(r, hl, nl, "l")
bind_hand(r, hr, nr, "r")
face_weights(hd.hd, E0, hd.p)
r.attach(hd.hd.o)
for o, b in zip(hd.eye + hd.lash, ("eye_l", "eye_r", "lid_l", "lid_r")):
    stick(r, o, b)
for o in hd.brow:
    ride(r, o, hd.hd)
stick(r, hd.marks, "head")
# ------------------------------------------------------------------ colours
pj = cloth_c("8FA0A6", "66757C", "B4BDBD", 0.45, 0.4, 3, 14)


def pc(P, N):
    c = pj(P, N)
    x = np.arctan2(P[:, 0], -P[:, 1] + 0.02)
    return c


jack.tint(pc, "cloth")
sleL.tint(pc, "cloth")
trou.tint(
    lambda P, N: blend(
        pj(P, N),
        lin("6E6A5E"),
        0.35 * np.exp(-(((P[:, 2] - 0.10) / 0.05) ** 2)) + 0.18 * np.exp(-(((P[:, 2] - 0.55) / 0.06) ** 2)) * (P[:, 1] < 0),
    ),
    "cloth",
)
wool = cloth_c("6B6760", "464440", "8B867B", 0.5, 0.4, 7, 18)
blan.tint(
    lambda P, N: blend(
        wool(P, N),
        lin("3E4148"),
        0.75 * np.exp(-(((P[:, 2] - 1.105) / 0.016) ** 2)) * (P[:, 1] > -0.03) * (P[:, 0] > -0.17)
        + 0.75 * np.exp(-(((P[:, 2] - 1.065) / 0.006) ** 2)) * (P[:, 1] > -0.03) * (P[:, 0] > -0.17),
    ),
    "knit",
)
slip.tint(
    lambda P, N: blend(cloth_c("5A5750", "3A3834", "787368", 0.4, 0.4, 8, 40)(P, N), lin("2A2826"), 0.9 * (P[:, 2] < 0.0165)),
    "cloth",
)
ank.tint(lambda P, N: np.repeat(lin(K["base"])[None], len(P), 0), "skin")
chest.tint(
    lambda P, N: blend(np.repeat(lin(K["base"])[None], len(P), 0), lin(K["rose"]), 0.20 + 0.12 * noise(P.T, 60, 2)), "skin"
)


# ------------------------------------------------------------------ movement
def fing(p, s, *a, **k):
    r.HF = HF[s]
    fingers(p, s, *a, **k)


def fist(p):  # the wool lies in the palm, four fingers round it, the thumb over them
    r.HF = HF["l"]
    for i, x in enumerate(FING):
        hrot(p, "l", x + "1", 50 + 4 * i, 0)
        hrot(p, "l", x + "2", 72 - 2 * i)
        hrot(p, "l", x + "3", 44)
    hrot(p, "l", "thumb1", 34, -34, -10)
    hrot(p, "l", "thumb2", 30, -22)
    hrot(p, "l", "thumb3", 34, -18)
    return p


def reach(p, s, w, d, n, pole=None):
    r.HF = HF[s]
    q = PO[s]
    r.elbow = q
    p.hand_to(s, w, pole or V((q.x * (1 if s == "l" else -1), q.y, q.z)), d, n)
    return p


fin = lambda p: half(p, r.HALF)


def breathe(p, b):
    [p.r("clavicle_" + s, y=-m * (1.2 * b + 0.5)) for s, m in (("l", 1), ("r", -1))]
    p.r("spine", x=0.5 * b).r("chest", x=-1.3 * b).r("neck", x=0.5 * b).r("head", x=0.3 * b)
    p.r("forearm_l", x=-0.6 * b)
    return p


def base(t, n=2, amp=1.0):
    b = S1(t, n)
    w = S1(t, 1, 0.1) * amp
    p = Pose(r)
    p.move("hips", x=-0.020 + 0.006 * w, y=0.006, z=-0.016 - 0.002 * b).r("hips", y=-1.8 - 0.6 * w, z=-2, x=1)
    p.r("spine", x=4, y=1.2).r("chest", x=5, y=1.2 + 0.4 * w, z=1 + 0.8 * w).r("neck", x=8, y=-0.5).r(
        "head", x=-7, y=1.0 - 1.0 * w, z=1.5 * w
    )
    breathe(p, b)
    p.r("upperarm_r", x=3 + 1.0 * w, y=-3).r("forearm_r", x=-9 - 1.0 * b).r("hand_r", x=-3)
    fing(p, "r", 11 + 1.5 * b)
    fist(p)
    plant(p, "r", x=-0.012, y=0.010, yaw=-9)
    plant(p, "l", x=0.034, y=-0.045, yaw=13)
    return p


def idle(t):  # tired and unsure: the eyes go to the lamp, to the floor, back
    p = base(t)
    g = loop_spline([(0, 0), (0.22, 0), (0.30, 9), (0.46, 8), (0.53, 0), (0.66, -3), (0.80, -4), (0.90, 0)], t)
    d = loop_spline([(0, 0), (0.24, 0), (0.34, -1), (0.52, 0), (0.62, -11), (0.80, -10), (0.90, 0)], t)
    p.r("head", z=g * 0.6, x=-d * 0.5)
    eyes_(p, g, d, shut(t, (0.26, 0.57, 0.60, 0.88), 0.026), 0.05)
    mimic(
        p,
        0.9 + 0.4 * S1(t, 2, 0.1),
        -0.10,
        0.10 + 0.15 * S1(t, 1, 0.4),
        0.85 + 0.10 * S1(t, 1, 0.2),
        0.25 * max(0, S1(t, 1, 0.55)),
    )
    return fin(p)


def talk(t):
    p = base(t, 1)
    j, v = speech(t, 0.92, 0.05)
    n = S1(t, 2, 0.1)
    p.r("head", x=2.0 * n + 1.0 * S1(t, 5), y=1.8 * S1(t, 1, 0.2), z=2.4 * S1(t, 3, 0.3))
    eyes_(
        p,
        2.5 * S1(t, 1, 0.4) + 1.0 * (1 if S1(t, 3, 0.1) > 0 else -1),
        -1 + 2.0 * S1(t, 2, 0.3),
        shut(t, (0.17, 0.52, 0.83), 0.030),
        0.04,
    )
    mimic(
        p,
        0.6 + 6.0 * j,
        0.05 + 0.22 * v,
        0.15 + 0.45 * max(0, S1(t, 2, 0.15)),
        0.85 - 0.25 * S1(t, 1, 0.1),
        max(0, -v) * 0.8,
        one=0.12,
    )
    k = max(0, S1(t, 1, -0.08)) ** 0.8
    p.r("upperarm_r", x=-12 * k, y=-5 * k).r("forearm_r", x=-46 * k - 4 * k * S1(t, 4)).r("hand_r", x=-8 * k)
    fing(p, "r", -7 * k, 1.5 * k)
    return fin(p)


def walk(t):
    """Heavy: he sways over the leg that carries him, the feet hardly leave the floor, the head hangs."""
    p = Pose(r)
    L = 1.15 * 0.62
    p.move("hips", x=0.026 * S1(t, 1, -0.02), y=0.018, z=-0.044 + 0.015 * C1(t, 2, 0.42)).r(
        "hips", x=4, y=-3.6 * S1(t, 1, 0.02), z=7 * C1(t)
    )
    p.r("spine", x=4, y=1.8 * S1(t, 1, 0.02), z=-4 * C1(t)).r("chest", x=6 + 1.2 * C1(t, 2, 0.1), y=2.2 * S1(t), z=-6 * C1(t)).r(
        "neck", x=9, z=1.5 * C1(t)
    ).r("head", x=-8 - 1.6 * C1(t, 2, -0.1), y=-1.6 * S1(t), z=2 * C1(t))
    for s, m, ph in (("l", 1, t), ("r", -1, t + 0.5)):
        y, z_, pt, toe = stride(ph, L, 0.62, 0.040, strike=13, off=44)
        plant(p, s, x=m * 0.004, y=y, z=z_, pitch=pt, toe=toe, yaw=m * 9)
    a = C1(t)
    p.r("clavicle_r", z=2 * a).r("upperarm_r", x=-13 * a + 2, y=-5).r("forearm_r", x=-14 - 7 * a).r("hand_r", x=-4)
    p.r("upperarm_l", x=1.5 * C1(t, 2, 0.2))
    fing(p, "r", 14)
    fist(p)
    eyes_(p, 2 * S1(t), -7, shut(t, (0.62,), 0.08), 0.06)
    mimic(p, 2.2 + 1.0 * C1(t, 2, 0.2), -0.12, 0.05, 0.7)
    return fin(p)


RL = Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0)))  # lying: his head at +X, his face up, his left side to the front (-Y)
BZ = 0.72


def legs_to(p, s, x, y, z, knee, yaw=0, pitch=0, toe=0):
    """Foot s with the ankle at a point of the room."""
    p.ik("thigh_" + s, "shin_" + s, V((x, y, z)), V(knee), (0, -1, 0), end=r.tail["shin_" + s])
    p.world("foot_" + s, rot((0, 0, 1), yaw) @ rot((1, 0, 0), pitch))
    p.r("toe_" + s, x=toe)
    return p


def lying(t, wake=0.0):
    b = S1(t, 2)
    p = Pose(r)
    h0 = r.head["hips"]
    p.q("hips", RL)
    p.T["hips"] = V((0.075, 0, BZ + 0.158)) - h0
    p.r("spine", x=-1).r("chest", x=-3, y=0.0).r("neck", x=-9, z=2).r(
        "head", x=2 + 8 * wake, y=3, z=9 - 9 * wake + 0.6 * S1(t, 1, 0.2)
    )
    breathe(p, 1.25 * b)
    for s, m in (("l", 1), ("r", -1)):
        p.r("thigh_" + s, y=-m * 2, z=m * 9, x=1 - 2 * m).r("shin_" + s, x=3 + 1.5 * m).r("foot_" + s, x=33, z=m * 7)
        p.r("toe_" + s, x=6)
    p.r("upperarm_r", y=9, x=9).r("forearm_r", x=-13, z=10).r("hand_r", x=4, y=-25, z=4)
    fing(p, "r", 9 + 1.0 * b)
    fist(p)
    return p


def lie(t):  # asleep: the eyes move behind the lids, the mouth stands a little open
    p = lying(t)
    eyes_(p, 4 * S1(t, 3, 0.2) * max(0, S1(t, 1)), 0, 0, 1.0 + 0.03 * S1(t, 3, 0.2) * max(0, S1(t, 1)))
    mimic(
        p, 2.6 + 0.6 * S1(t, 2, 0.15), -0.15, -0.10 + 0.12 * max(0, S1(t, 1, 0.1)) ** 2, 0.35 + 0.25 * max(0, S1(t, 1, 0.1)) ** 2
    )
    return fin(p)


def edge(t=0.0):  # on the edge of the bed, feet on the floor
    b = S1(t, 2)
    p = Pose(r)
    h0 = r.head["hips"]
    p.T["hips"] = V((0.02, -0.285, BZ + 0.125)) - h0
    p.r("hips", x=4).r("spine", x=10).r("chest", x=9, z=1).r("neck", x=8).r("head", x=-12, z=0)
    breathe(p, b)
    for s, m in (("l", 1), ("r", -1)):
        legs_to(p, s, 0.02 + m * 0.150, -0.655 - 0.03 * m, 0.112, (m * 0.12, -1, 0.6), m * 10)
    reach(p, "r", V((-0.300, -0.265, BZ + 0.065)), V((-0.50, -0.80, -0.25)), V((-0.12, 0.15, -1)), V((-0.5, 0.8, 0.3)))
    fing(p, "r", 0, 3)
    fist(p)
    return p


def wake(u):
    """3 s: the eyes open and search, the head lifts, the right hand finds the edge behind him and pushes, the legs swing over the side, he sits and breathes."""
    A = lying(0.0)
    C = edge(0.0)
    lift = ease((u - 0.55) / 0.75)
    k = ease((u - 0.95) / 1.25)
    q_ = Pose(r)
    p = A.mix(C, k)
    hz = keys([(0, 0.0), (0.95, 0.0), (1.55, 0.055), (2.2, 0.0), (3.0, 0.0)], u)
    p.T["hips"] = V(p.T["hips"]) + V((0, 0, hz))
    cu = math.sin(math.pi * min(1, max(0, (u - 0.60) / 1.25)))
    p.r("spine", x=15 * cu).r("chest", x=13 * cu, z=5 * cu).r("neck", x=13 * lift * (1 - k)).r(
        "head", x=9 * lift * (1 - k) + 5 * math.sin(math.pi * min(1, max(0, (u - 1.9) / 1.0)))
    )
    push = ease((u - 0.70) / 0.35) * (1 - ease((u - 1.75) / 0.5))
    PB = V((-0.02 + 0.10, 0.275, BZ + 0.055))
    a = p.X("forearm_r")
    w0 = p.at("hand_r", r.head["hand_r"])
    p2 = Pose(r, p)
    reach(p2, "r", w0.lerp(PB, 0.85), V((0.75, 0.55, -0.30)), V((0.1, 0.1, -1)), V((0.2, 0.9, 0.3)))
    r.HF = HF["r"]
    p = p.mix(p2, push)
    fing(p, "r", 2, 3)
    for s, m in (("l", 1), ("r", -1)):
        lg = ease((u - (0.95 if m > 0 else 1.12)) / 1.05)
        up = math.sin(math.pi * lg)
        la = A.X("shin_" + s)
        a0 = A.at("shin_" + s, r.tail["shin_" + s])
        a1 = V((0.02 + m * 0.150, -0.655 - 0.03 * m, 0.112))
        an = a0.lerp(a1, lg) + V((0.10 * up, -0.20 * up, 0.20 * up))
        Af = A.X("foot_" + s)[0].to_quaternion()
        Cf = C.X("foot_" + s)[0].to_quaternion()
        p.ik(
            "thigh_" + s,
            "shin_" + s,
            an,
            V((-0.2 * (1 - lg) + m * 0.12, -0.4 - 0.6 * lg, 0.9 - 0.3 * lg)),
            (0, -1, 0),
            end=r.tail["shin_" + s],
        )
        p.world("foot_" + s, Af.slerp(Cf, lg).to_matrix())
    op = ease((u - 0.10) / 0.45)
    op2 = ease((u - 0.10) / 0.30) * 0.45 * (u < 0.55) + 0.55 * op if u < 0.55 else 1.0
    sh = max(
        shut(u / 3, (0.23,), 0.035), shut(u / 3, (0.265,), 0.03) * 0.8, shut(u / 3, (0.62,), 0.035), shut(u / 3, (0.86,), 0.035)
    )
    ey = keys([(0, 0.0), (0.35, 0.0), (0.60, 10.0), (1.0, -8.0), (1.5, 4.0), (2.2, -6.0), (2.7, 0.0), (3.0, 0.0)], u)
    pi = keys([(0, 0.0), (0.4, 0.0), (0.7, 4.0), (1.2, -8.0), (2.0, -14.0), (2.6, 2.0), (3.0, 2.0)], u)
    eyes_(p, ey, pi, sh, 1 - op2 * 0.96)
    ef = math.sin(math.pi * min(1, max(0, (u - 0.75) / 1.1)))
    mimic(
        p,
        2.6 * (1 - op) + 1.2 + 3.4 * ef + 2.4 * max(0, math.sin(math.pi * min(1, max(0, (u - 2.1) / 0.9)))),
        -0.15 - 0.35 * ef,
        -0.10 + 0.75 * op * (1 - ease((u - 0.8) / 0.6)) + 0.15 * k,
        0.35 + 0.5 * op,
        0.3 * ef * 0,
    )
    return fin(p)


def seated(t):  # in the machine's chair: upright, the right hand on the knee, he looks up at the ring once
    b = S1(t, 2)
    p = Pose(r)
    h0 = r.head["hips"]
    p.T["hips"] = V((0, 0.085, 0.48 + 0.105)) - h0
    p.r("hips", x=-2).r("spine", x=3).r("chest", x=5, y=0.5 * S1(t)).r("neck", x=7).r("head", x=-7, z=1.5 * S1(t, 1, 0.1))
    breathe(p, b)
    up = max(0, S1(t, 1, -0.45)) ** 2
    p.r("neck", x=-6 * up).r("head", x=-9 * up)
    for s, m in (("l", 1), ("r", -1)):
        legs_to(p, s, m * 0.150, -0.350 - 0.02 * m, 0.112, (m * 0.10, -1, 0.6), m * 9)
    kn = p.at("thigh_r", r.head["thigh_r"].lerp(r.tail["thigh_r"], 0.62))
    reach(p, "r", kn + V((-0.012, 0.030, 0.150)), V((0.10, -0.96, -0.26)), V((0.10, -0.24, -1)), V((-0.9, 0.5, -0.1)))
    fing(p, "r", 2 + 2 * S1(t, 2, 0.2) + 6 * up)
    fist(p)
    eyes_(p, 2 * S1(t, 1, 0.3), 9 * up - 2, shut(t, (0.20, 0.46, 0.90), 0.026), 0.04)
    mimic(
        p, 0.8 + 0.6 * S1(t, 2, 0.1) + 1.0 * up, -0.10 + 0.1 * S1(t, 1, 0.7), 0.15 + 0.45 * up, 0.85, 0.3 * max(0, S1(t, 1, 0.1))
    )
    return fin(p)


air = base(0.0)
air.r("upperarm_r", y=-0, x=0).r("forearm_r", x=-5)
airy(r, fin(air))
N = 150
r.action("lie", [lie(i / N) for i in range(N + 1)])
r.action("wake", [wake(i / 30) for i in range(91)])
r.action("idle", [idle(i / N) for i in range(N + 1)])
N = 39
r.action("walk", [walk(i / N) for i in range(N + 1)])
N = 120
r.action("talk", [talk(i / N) for i in range(N + 1)])
N = 150
r.action("seated", [seated(i / N) for i in range(N + 1)])
r.rest()
FT = (0, -0.10, 1.745)
shots = (
    [
        ("front", (0.7, -3.1, 1.45), (0, 0, 0.95), "idle", 0, 45),
        ("side", (3.2, -0.3, 1.4), (0, 0, 0.95), "idle", 0, 45),
        ("back", (-1.3, 3.0, 1.6), (0, 0, 0.95), "idle", 0, 45),
        ("right", (-2.2, -2.2, 1.5), (0, 0, 0.95), "idle", 0, 45),
        ("face", (0.10, -0.95, 1.72), FT, "idle", 0, 75),
        ("face34", (0.62, -0.74, 1.72), FT, "talk", 24, 75),
        ("chest", (-0.35, -1.15, 1.50), (0, -0.05, 1.35), "idle", 0, 50),
        ("hand", (0.05, -0.80, 1.42), (0.02, -0.2, 1.36), "idle", 0, 60),
        ("seated", (1.2, -2.2, 1.2), (0, -0.1, 0.75), "seated", 0, 42),
        ("seatside", (-2.6, -0.2, 1.0), (0, -0.1, 0.75), "seated", 0, 42),
        ("lie", (0.9, -2.3, 1.7), (0.0, 0, 0.75), "lie", 0, 35),
        ("lieface", (0.55, -0.75, 1.45), (0.80, 0, 0.85), "lie", 0, 50),
    ]
    + [(f"k{i}", (1.6, -2.7, 1.5), (0.1, -0.15, 0.85), "wake", i, 36) for i in (12, 24, 33, 42, 50, 58, 68, 90)]
    + [(f"w{i}", (3.2, -0.5, 1.1), (0, 0, 0.95), "walk", i, 45) for i in (0, 7, 14, 20)]
)
if os.environ.get("SHOTS"):
    shots = [q for q in shots if q[0] in os.environ["SHOTS"].split(",")]
finish("carl", budget=18500, samples=32, look=(0, 0, 0.95), dist=3.4, clips=True, shots=shots, views=())
