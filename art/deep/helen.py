import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _people import *

# Helen Marsh, 9 years, 1.32 m: an ordinary child. Short dark hair with a fringe, round cheeks, a plain long flannel nightgown with a small collar, felt slippers. Calm; she looks at you as a child looks at somebody she knows a little.
start()
K = dict(base="D6AC97", rose="CB7F70", lip="B56E66", bag="C49C90", cold="C9A79A", rim="9A6A60")
k_ = 0.905


def make_head(E0):
    hd, p, bare = head(
        4600,
        low=-0.180,
        split=(0.60, 0.24, 0.05, 0.11),
        skull=(0.0745, 0.0920, 0.0770),
        skz=0.042,
        mid=(0.0585, 0.0575, 0.0745),
        fore=(0.0595, 0.0480, 0.0490),
        forey=-0.0425,
        forez=0.044,
        jaw=[
            (0.0555, 0.000, -0.030, 0.0115),
            (0.0465, -0.014, -0.058, 0.0105),
            (0.0245, -0.050, -0.0835, 0.0095),
            (0.007, -0.0690, -0.0920, 0.0100),
        ],
        chin=((0, -0.0750, -0.0890), (0.0120, 0.0110, 0.0105)),
        cheek=((0.0385, -0.0595, -0.0330), (0.0185, 0.0175, 0.0170)),
        fat=0.86,
        brow=0.55,
        browz=0.0015,
        browy=0.0015,
        socket=0.80,
        nose=((0.0825, 0.0140, 0.0056), (0.0860, 0.0000, 0.0052), (0.0915, -0.0120, 0.0056), (0.0965, -0.0225, 0.0066)),
        ball=(0.0985, -0.0262, 0.0077, 0.0066),
        wing=(0.0088, 0.0052),
        nost=0.85,
        barrel=(0.0250, 0.0195, 0.0200),
        mz=-0.0562,
        mw=0.0188,
        lu=0.78,
        ll=0.90,
        fold=0,
        bags=0,
        up=0.0066,
        lo=0.0045,
        ear=0.82,
        flare=12,
        earx=0.0655,
        neck=0.0400,
        smile=0.0011,
        jawk=0.72,
    )
    skew(
        hd,
        lambda P: np.stack(
            [
                0.0004 * np.exp(-(((P[:, 2] + 0.03) / 0.016) ** 2)) * (P[:, 1] < -0.09),
                0 * P[:, 0],
                0.0005 * np.tanh(P[:, 0] / 0.02) * np.exp(-(((P[:, 2] - 0.022) / 0.012) ** 2)) * (P[:, 1] < -0.05),
            ],
            1,
        ),
    )
    hd.tint(lambda P, N: skin_c(P, N, p, K, 0.95), "skin")
    f = bare.copy()
    lo = np.array((-0.112, -0.136, -0.150))
    f = Field(lo, (0.112, 0.132, 0.136), 0.00135).sample(bare)
    f.D = np.minimum(f.D, 0.05)
    X, Y, Z = f.grid()
    f.D = f.D - (0.0062 + 0.0030 * sstep(0.03, 0.10, Z) - 0.0025 * sstep(-0.02, -0.09, Y) * sstep(0.09, 0.03, Z)).astype(F)
    keep = sstep(-0.075, -0.045, Z)
    f.D = np.where(Z < -0.045, np.maximum(f.D, (-0.045 - Z) * 1.0), f.D).astype(F)
    for sg in (1, -1):
        f.add(
            limb(
                [
                    (sg * 0.0690, 0.002, 0.030, 0.0120, 0.046),
                    (sg * 0.0725, 0.004, -0.020, 0.0112, 0.046),
                    (sg * 0.0705, -0.006, -0.060, 0.0105, 0.050),
                    (sg * 0.0630, -0.012, -0.094, 0.0060, 0.042),
                ],
                side=(1, 0, 0),
                n=4,
            ),
            0.010,
        )
        f.add(
            limb(
                [
                    (sg * 0.0540, 0.064, 0.020, 0.018, 0.032),
                    (sg * 0.0580, 0.066, -0.030, 0.015, 0.034),
                    (sg * 0.0550, 0.062, -0.068, 0.013, 0.034),
                    (sg * 0.0480, 0.052, -0.096, 0.006, 0.030),
                ],
                side=(sg * 0.75, 0.66, 0),
                n=4,
            ),
            0.010,
        )
    f.add(
        limb(
            [
                (0, 0.086, 0.020, 0.062, 0.022),
                (0, 0.092, -0.030, 0.064, 0.019),
                (0, 0.086, -0.068, 0.061, 0.015),
                (0, 0.072, -0.098, 0.054, 0.006),
            ],
            side=(1, 0, 0),
            n=4,
        ),
        0.012,
    )
    a = np.arctan2(X, 0.025 - Y)
    w = a * 23 + 0.9 * np.sin(a * 7 + 1) + 1.2 * np.sin(Z * 38 + a * 3)
    f.D = (f.D - (0.0021 * np.sin(w) + 0.0008 * np.sin(a * 61 + 2 * np.sin(Z * 50))) * sstep(0.128, 0.100, Z)).astype(F)
    hw = np.interp(Z, (-0.10, -0.05, 0.0, 0.034, 0.05), (0.0600, 0.0600, 0.0575, 0.0530, 0.0500))
    top = 0.0345 - 2.2 * np.abs(X) ** 2 + 0.0012 * np.sin(X * 420 + 1) + 0.0008 * np.sin(X * 910)
    f.D = smax(
        f.D, -smax(smax((np.abs(X) - hw).astype(F), (Z - top).astype(F), 0.008), (Y + 0.012).astype(F), 0.010), 0.003
    )  # open in front: a straight fringe, the sides hang past the cheek bones; f.cut(rbox((0, -.03, -.150), (.2, .2, .052), .002, (-6, 0, 0)))
    cl = lambda P: (P[:, 2] < -0.140)
    h = f.mesh("hair", 1500, trim=None).normals()
    G0, G1 = lin("2B1F19"), lin("5E4636")

    def hc(P, N):
        x, y, z = P.T
        a = np.arctan2(x, 0.025 - y)
        return blend(
            np.repeat(G0[None], len(P), 0),
            G1,
            0.30
            + 0.35 * np.sin(a * 29 + 1.5 * np.sin(z * 40))
            + 0.45 * np.exp(-(((z - 0.078) / 0.020) ** 2))
            - 0.4 * sstep(-0.02, -0.09, z),
        )

    h.tint(hc, "matte")
    T = tree(h.o)
    r = np.random.RandomState(4)
    q = Tufts()
    out = lambda c: c - V((0, 0.014, 0.0))
    for i in range(24):  # the fringe, cut at home and not quite straight
        j = r.uniform(-1, 1, 5)
        x = -0.052 + 0.104 * (i + 0.4 * j[0]) / 23
        q.add(
            comb(
                T,
                (x * 0.80, -0.10, 0.078 + 0.012 * j[1]),
                lambda c: (x * 2.2, 0.10, -1),
                0.049 + 0.012 * j[1] + 0.0040 * j[2] + 0.002 * (abs(x) / 0.052) ** 2,
                6,
                -0.0002,
                0.0002,
                free=0.72,
            ),
            0.0052,
            blend(G0[None], G1, np.array([0.45 + 0.35 * j[3]]))[0],
            3,
            0.30,
            out,
            prof=lambda t: min(1, t * 2.5 + 0.05) * (1 - t**4),
        )
    for i in range(36):  # the ends round the jaw and the neck
        j = r.uniform(-1, 1, 5)
        a = -2.42 + 4.84 * (i + 0.3 * j[0]) / 35
        d = V((math.sin(a + math.pi) * -1, math.cos(a), 0)) if 0 else V((math.sin(a), math.cos(a), 0))
        q.add(
            comb(
                T,
                (d.x * 0.11, 0.004 + d.y * 0.11, -0.040 + 0.014 * j[1]),
                lambda c: (-c.x * 2, -c.y * 1.2, -1),
                0.060 + 0.014 * j[1] + 0.005 * j[2],
                5,
                -0.0002,
                0.0002,
                free=0.72,
            ),
            0.0072,
            blend(G0[None], G1, np.array([0.25 + 0.25 * j[3]]))[0],
            3,
            0.30,
            out,
            prof=lambda t: min(1, t * 2.5 + 0.05) * (1 - t**4),
        )
    hq = soften(q.obj("locks"), h)
    bl = brows(hd, "3A2A21", "4A382D", n=20, wd=0.0009, L=0.0078, worry=0.0036, z0=0.0020, arch=0.0004, bush=0, seed=5)
    la = lashes(p, "241A17")
    ey = eyes("5A4433")
    S = Matrix.Translation(E0) @ Matrix.Scale(k_, 4)
    for q_ in ey + bl + la + [hq]:
        q_.data.transform(S)
    for s in (hd, h):
        s.P = (s.P * k_ + np.array(E0)).astype(F)
        s.o.data.transform(S)
        s.normals()
    return NS(hd=hd, p=p, hair=h, locks=hq, must=None, brow=bl, lash=la, eye=ey)


if os.environ.get("BUST"):
    make_head(V((0, 0, 1.2)))
    bust("helen")
    sys.exit()
E0 = V((0, -0.024, 1.209))
HIP, KNEE, ANK, BALL, TOE = (
    V((0.066, 0.010, 0.675)),
    V((0.070, -0.002, 0.365)),
    V((0.072, 0.018, 0.072)),
    V((0.080, -0.082, 0.024)),
    V((0.084, -0.135, 0.024)),
)
SH, EB, WR = V((0.104, 0.012, 1.008)), V((0.150, 0.026, 0.790)), V((0.172, -0.020, 0.606))
HD = V((0.03, -0.24, -0.97)).normalized()
bend = lambda z, at, w: np.exp(-(((z - at) / w) ** 2))
# ------------------------------------------------------------------ nightgown: yoke, gathers below it, wide to the ankles, sleeves with narrow cuffs
TR = [
    (0, 0.006, 0.02, 0.190, 0.154),
    (0, 0.006, 0.20, 0.180, 0.144),
    (0, 0.006, 0.42, 0.158, 0.126),
    (0, 0.006, 0.62, 0.134, 0.108),
    (0, 0.006, 0.80, 0.114, 0.094),
    (0, 0.006, 0.92, 0.102, 0.083),
    (0, 0.010, 0.995, 0.088, 0.068),
    (0, 0.013, 1.040, 0.064, 0.054),
    (0, 0.014, 1.075, 0.048, 0.046),
]
f = Field((-0.27, -0.24, 0.05), (0.27, 0.24, 1.13), 0.0040)
f.add(limb(TR, n=5))


def gf(x, y, z):
    a = np.arctan2(x, -y)
    dn = sstep(0.955, 0.60, z)
    g_ = sstep(0.968, 0.945, z)
    return -(
        (0.0030 + 0.0070 * dn)
        * g_
        * np.sin(a * 11 + 1.3 * np.sin(a * 3 + 0.8) + 1.1 * np.sin(z * 5 + a))
        * (0.65 + 0.35 * np.sin(a * 4 + z * 7))
        + 0.0030 * np.sin((z * 0.8 + x) * 2 * np.pi / 0.16 + 2 * np.sin(a * 2)) * dn
        - 0.0016 * (1 - g_)
    )


f.disp(gf)
for m in (lambda v: v, mx):
    A_, B_ = m(SH), m(EB)
    f.add(limb([(A_.x * 0.40, 0.014, 1.026, 0.038), (*A_, 0.0350), (*A_.lerp(B_, 0.08), 0.031)], n=4), 0.030)
f.cut(rbox((0, 0, 0.03), (0.4, 0.4, 0.062), 0.002))
f.cut(limb([(0, 0.006, 0.02, 0.166, 0.130), (0, 0.006, 0.16, 0.150, 0.114), (0, 0.006, 0.26, 0.08, 0.05)]), 0.006)


def yf(x, z):
    ix, iz = int(round((x - f.lo[0]) / f.v)), int(round((z - f.lo[2]) / f.v))
    q = f.D[ix, :, iz]
    n = int(np.argmax(q < 0))
    return float(f.lo[1] + (n - q[n] / min(q[n] - q[n - 1], -1e-6) * -1) * f.v)


f.cut(limb([(0, 0.012, 1.050, 0.0375), (0, 0.006, 1.10, 0.0420), (0, 0.0, 1.15, 0.046)]), 0.006)
f.cut(rbox((0, 0, 1.13), (0.2, 0.2, 0.058), 0.002, (-14, 0, 0)), 0.004)
ZS = np.linspace(0.86, 1.035, 6)
YS = [yf(0, z) for z in ZS]
ye = lambda z: float(np.interp(z, ZS, YS))
f.add(limb([(0.002, ye(z) - 0.0004, z, 0.0115, 0.0034) for z in ZS], side=(1, 0, 0), n=3), 0.001)
f.cut(limb([(0.0145, ye(z) - 0.0028, z, 0.0014) for z in ZS]), 0.0015)
core = f.copy()
gown = f.mesh("gown", [(lambda P: (P[:, 2] > 0.86), 1150), (None, 2050)]).normals()
# sleeves: set in at the shoulder, a little full, gathered into a narrow band above the hand
g = Field((-0.001, -0.12, 0.56), (0.26, 0.14, 1.08), 0.0034)
g.add(
    limb(
        [
            (*SH.lerp(EB, 0.02), 0.0425),
            (*SH.lerp(EB, 0.30), 0.0410),
            (*SH.lerp(EB, 0.70), 0.0385),
            (*EB, 0.0385),
            (*EB.lerp(WR, 0.45), 0.0400),
            (*EB.lerp(WR, 0.80), 0.0350),
            (*EB.lerp(WR, 0.90), 0.0265),
        ],
        n=5,
    )
)


def sf(x, y, z):
    cx = np.interp(z, (WR.z, EB.z, SH.z), (WR.x, EB.x, SH.x))
    cy = np.interp(z, (WR.z, EB.z, SH.z), (WR.y, EB.y, SH.y))
    a = np.arctan2(y - cy, x - cx)
    return -(
        (0.0010 + 0.0034 * bend(z, 0.790, 0.055) + 0.0030 * bend(z, 0.668, 0.030))
        * np.sin((z - 0.7 * (y - cy)) * 2 * np.pi / 0.046 + 1.6 * np.sin(a * 2 + z * 14))
        + 0.0022 * np.sin(a * 7 + z * 9) * (bend(z, 0.650, 0.035) + 0.6 * bend(z, 1.0, 0.04))
    )


g.disp(sf)
g.add(limb([(*EB.lerp(WR, 0.90), 0.0255), (*EB.lerp(WR, 0.985), 0.0250)], n=2), 0.003)
g.mirror()
slv = g.mesh("sleeves", 1500, keep=2).normals()
c = Field((-0.11, -0.11, 0.97), (0.11, 0.11, 1.11), 0.0024)
c.sample(core)
X, Y, Z = c.grid()
c.D = np.minimum(c.D, 0.05)
core2 = c.copy()
c.inflate(0.0036)
a = np.arctan2(X, 0.012 - Y)
rr = np.sqrt(X * X + ((Y - 0.012) * 1.05) ** 2)
w_ = (
    0.068
    - 0.012 * sstep(0.0, 0.035, Y)
    + 0.006 * np.exp(-(((a - 0.62) / 0.35) ** 2))
    + 0.006 * np.exp(-(((a + 0.62) / 0.35) ** 2))
)
c.D = smax(c.D, (rr - w_).astype(F), 0.0020)
c.D = np.maximum(c.D, (0.0010 + 0.55 * np.maximum(1.040 - Z, 0) - np.abs(X)) * (Y < 0) - 0.05 * (Y >= 0)).astype(F)
c.D = np.maximum(c.D, -(core2.D + 0.0030)).astype(F)
c.add(
    limb(
        [
            (math.sin(q) * 0.0400, 0.010 - math.cos(q) * 0.0400, 1.052 + 0.014 * (1 - math.cos(q)) / 2, 0.0040)
            for q in np.linspace(-3.0, 3.0, 15)
        ]
    ),
    0.003,
)
coll = c.mesh("collar", 700, keep=2).normals()  # a small round collar that lies on the yoke
bt = [cyl("button", 0.0055, 0.0030, (0.002, ye(z) - 0.0052, z), "nail", (math.pi / 2, 0, 0), 8) for z in (0.885, 0.935, 0.985)]
but = join(bt, "buttons")
set_tint(but, np.repeat(lin("DED9CE")[None], len(but.data.vertices), 0), "matte")
# ankles and slippers
h = Field((0, -0.20, -0.012), (0.16, 0.12, 0.15), 0.0030)
h.add(
    limb(
        [
            (ANK.x, 0.044, 0.030, 0.025, 0.026),
            (ANK.x + 0.001, 0.012, 0.038, 0.028, 0.034),
            (0.077, -0.045, 0.036, 0.033, 0.031),
            (0.081, -0.092, 0.029, 0.036, 0.023),
            (0.083, -0.122, 0.026, 0.033, 0.019),
            (0.083, -0.144, 0.023, 0.022, 0.015),
        ],
        side=(1, 0, 0),
        n=4,
    )
)
h.cut(limb([(ANK.x, 0.022, 0.066, 0.023, 0.030), (ANK.x, 0.020, 0.11, 0.028, 0.036)]), 0.005)
h.disp(lambda x, y, z: np.maximum(0.004 - z, 0) * 4)
h.add(ring((ANK.x, 0.012, 0.058), 0.0275, 0.0038, (10, 0, 0), 1.0, 1.30), 0.003)
h.mirror()
slip = h.mesh("slippers", 640).normals()
k2 = Field((0, -0.08, 0.02), (0.16, 0.10, 0.40), 0.0036)
k2.add(
    limb(
        [
            (ANK.x, 0.016, 0.035, 0.023, 0.030),
            (ANK.x, 0.018, 0.085, 0.0235, 0.027),
            (ANK.x, 0.022, 0.16, 0.029, 0.034),
            (ANK.x, 0.020, 0.24, 0.036, 0.041),
            (0.070, 0.004, 0.36, 0.036, 0.038),
        ]
    )
)
k2.mirror()
shin = k2.mesh("shins", 260).normals()
hk = dict(
    L=0.142,
    r=0.0069,
    bony=0.02,
    curl=12,
    sleeve=0.024,
    splay=(-1, 0, 2, 5),
    wrist=0.0195,
    tri=800,
    skin=dict(K, rose="CF8A7A"),
    nailc="DDB2A3",
    thick=1.05,
    vox=0.0017,
)
hl, JL, FR, nl = bare_hand(WR, HD, (-0.10, -0.96, 0.24), "hand_l", **hk)
hr, _, _, nr = bare_hand(WR, HD, (-0.10, -0.96, 0.24), "hand_r", right=True, **hk)
hd = make_head(E0)
# ------------------------------------------------------------------ bones
r = Rig("helen_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False)
S = [V(q) for q in ((0, 0.008, 0.700), (0, 0.008, 0.790), (0, 0.008, 0.890), (0, 0.018, 1.066), (0, 0.010, 1.139))]
r.bone("hips", "root", S[0], S[1]).bone("spine", "hips", S[1], S[2]).bone("chest", "spine", S[2], S[3]).bone(
    "neck", "chest", S[3], S[4]
).bone("head", "neck", S[4], S[4] + V((0, 0, 0.17))).bone("skirt", "hips", (0, 0.006, 0.66), (0, 0.006, 0.10))
face_bones(r, E0, k_, hd.p.mw, hd.p.mz)
for s, m in (("l", V), ("r", mx)):
    r.bone("thigh_" + s, "hips", m(HIP), m(KNEE), up=(0, -1, 0)).bone(
        "shin_" + s, "thigh_" + s, m(KNEE), m(ANK), up=(0, -1, 0)
    ).bone("foot_" + s, "shin_" + s, m(ANK), m(BALL), up=(0, 0, 1)).bone("toe_" + s, "foot_" + s, m(BALL), m(TOE), up=(0, 0, 1))
    r.bone("clavicle_" + s, "chest", m((0.022, 0.014, 1.052)), m(SH)).bone(
        "upperarm_" + s, "clavicle_" + s, m(SH), m(EB), up=(0, -1, 0)
    ).bone("elbow_" + s, "upperarm_" + s, m(EB), m(EB + V((0, 0, -0.03))), up=(0, -1, 0)).bone(
        "forearm_" + s, "upperarm_" + s, m(EB), m(WR), up=(0, -1, 0)
    )
    hand_bones(r, JL, WR, FR, s, "forearm_" + s, s == "r")
r.build()
r.heel = 0.044
r.HF = FR
r.HALF = [("elbow_" + s, "forearm_" + s) for s in "lr"]
r.elbow = (EB - (SH + (WR - SH) * ((EB - SH).dot(WR - SH) / (WR - SH).length_squared))).normalized()
gown.bind(
    r,
    ["hips", "spine", "chest", "neck", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "skirt"],
    it=18,
    rad=dict(chest=0.055, spine=0.06, hips=0.09, neck=-0.015, skirt=0.12, upperarm_l=-0.02, upperarm_r=-0.02),
    post=lambda n, A, P: carve(n, A, "hips", sstep(0.90, 0.84, P[:, 2]), ["upperarm_l", "upperarm_r"]),
)
r.attach(gown.o)
slv.bind(
    r,
    ["clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "forearm_l", "forearm_r"],
    it=12,
    rad=dict(clavicle_l=-0.02, clavicle_r=-0.02),
    post=lambda n, A, P: halves(n, A, [("elbow_" + s, "upperarm_" + s, "forearm_" + s) for s in "lr"]),
)
r.attach(slv.o)


def like(o, sk, only=None):
    v0 = sk.o.data.vertices
    kd = KDTree(len(v0))
    [kd.insert(v.co, i) for i, v in enumerate(v0)]
    kd.balance()
    nm = {q.index: q.name for q in sk.o.vertex_groups}
    for v in o.data.vertices:
        W_ = {nm[q.group]: q.weight for q in v0[kd.find(v.co)[1]].groups if only is None or nm[q.group] in only} or {"chest": 1.0}
        t = sum(W_.values())
        for a, w in W_.items():
            (o.vertex_groups.get(a) or o.vertex_groups.new(name=a)).add([v.index], w / t, "REPLACE")
    r.attach(o)


like(coll.o, gown, ("chest", "neck"))
like(but, gown)
slip.bind(r, ["foot_l", "toe_l", "foot_r", "toe_r"], it=6)
r.attach(slip.o)
shin.bind(r, ["shin_l", "foot_l", "shin_r", "foot_r"], it=5)
r.attach(shin.o)
bind_hand(r, hl, nl, "l")
bind_hand(r, hr, nr, "r")
face_weights(hd.hd, E0, hd.p, k_)
r.attach(hd.hd.o)
for o, b in zip(hd.eye + hd.lash, ("eye_l", "eye_r", "lid_l", "lid_r")):
    stick(r, o, b)
for o in hd.brow:
    ride(r, o, hd.hd)
for o in (hd.hair.o, hd.locks):
    stick(r, o, "head")
# ------------------------------------------------------------------ colours: washed many times, a little grey at the hem
gc = cloth_c("C9C6BF", "9C9B9B", "DAD7CF", 0.35, 0.3, 3, 14)
gown.tint(
    lambda P, N: blend(
        blend(gc(P, N), lin("8E877B"), 0.38 * sstep(0.20, 0.09, P[:, 2]) * (0.6 + 0.4 * np.sin(P[:, 0] * 50 + P[:, 1] * 30))),
        lin("8FA0AE"),
        0.55 * np.exp(-(((P[:, 2] - 0.9635) / 0.004) ** 2)) * (np.abs(P[:, 0]) < 0.105),
    ),
    "cloth",
)
slv.tint(gc, "cloth")
coll.tint(cloth_c("AEBBC6", "8493A0", "C4CDD3", 0.3, 0.3, 5, 40), "cloth")
slip.tint(
    lambda P, N: blend(cloth_c("6E6470", "4A434D", "8D838D", 0.4, 0.4, 8, 60)(P, N), lin("35302F"), 0.9 * (P[:, 2] < 0.010)),
    "knit",
)
shin.tint(lambda P, N: np.repeat(lin(K["base"])[None], len(P), 0), "skin")
# ------------------------------------------------------------------ movement
fin = lambda p: half(p, r.HALF)


def base(t, n=2):
    b = S1(t, n)
    w = S1(t, 1, 0.1)
    p = Pose(r)
    p.move("hips", x=-0.012 + 0.005 * w, z=-0.006 - 0.001 * b).r("hips", y=-1.6 - 0.5 * w, z=1.0 * w)
    p.r("spine", x=1, y=0.9).r("chest", x=1.5 - 1.0 * b, y=1.1 + 0.3 * w).r("neck", x=5 + 0.4 * b, y=-0.3).r(
        "head", x=-4 + 0.2 * b, y=1.8 - 0.8 * w, z=0.8 * w
    )
    p.r("skirt", x=0.5 * S1(t, 1, 0.32), y=0.9 * S1(t, 1, -0.08) + 0.8)
    for s, m in (("l", 1), ("r", -1)):
        p.r("clavicle_" + s, y=-m * 0.9 * b).r("upperarm_" + s, x=2 + 0.6 * S1(t, 1, 0.2 * m), y=m * 1.5).r(
            "forearm_" + s, x=-9 - 0.8 * b
        ).r("hand_" + s, x=-2)
        fingers(p, s, 7 + 1.2 * S1(t, 2, 0.1 * m), 0)
    plant(p, "r", x=0.002, y=0.004, yaw=-8)
    plant(p, "l", x=0.016, y=-0.022, yaw=11)
    return p


def idle(t):  # she waits, looks at you, once at something beside you, and back; the left hand plays with the cloth
    p = base(t)
    g = loop_spline([(0, 0), (0.34, 0), (0.42, 8), (0.58, 8), (0.66, 0), (0.86, -1)], t)
    p.r("head", z=g * 0.55, y=0.2 * g)
    eyes_(p, g * 0.9, 2 + 0.6 * S1(t, 1, 0.3), shut(t, (0.16, 0.39, 0.67, 0.90), 0.020))
    mimic(
        p,
        0.1 + 0.1 * S1(t, 2, 0.1),
        0.45 + 0.20 * S1(t, 1, 0.2),
        0.16 + 0.12 * max(0, S1(t, 1, -0.28)),
        0.12,
        0.15 * max(0, S1(t, 1, 0.5)),
        k_,
    )
    q = max(0, S1(t, 1, -0.02)) ** 2
    fingers(p, "l", 7 + 15 * q + 5 * q * S1(t, 6), 0)
    return fin(p)


def wave(u):
    """1.4 s: the right hand comes up beside the shoulder, waves twice out of the elbow and sinks again; she smiles. Ends where idle begins."""
    t = u / 5
    e = ease(u / 0.38) * (1 - ease((u - 0.98) / 0.42))
    p = base(t if u < 0.7 else 1 + (u - 1.4) / 5)
    b0 = Pose(r, p)
    w = math.sin((u - 0.34) * 2 * math.pi / 0.34) * ease((u - 0.26) / 0.12) * (1 - ease((u - 0.96) / 0.14))
    p2 = Pose(r, p)
    p2.r("chest", y=-1.0).r("head", y=3.0, z=-2)
    r.HF = FR
    p2.hand_to(
        "r", V((-0.200 + 0.026 * w, -0.150, 1.040)), V((-0.55, 0.25, -0.80)), V((0.20 * w - 0.06, -0.10, 1)), V((0, -1, 0.08))
    )
    fingers(p2, "r", 1, 3.5)
    p = b0.mix(p2, e)
    eyes_(p, 0, 2, shut(u / 1.4, (0.20,), 0.07))
    g = keys([(0, 0.0), (0.40, 1.0), (1.0, 1.0), (1.4, 0.0)], u)
    a = idle(0) if 0 else None
    mimic(
        p,
        0.1 + 0.1 * S1(t, 2, 0.1) * (1 - g) + 0.4 * g,
        0.45 + 0.20 * S1(t, 1, 0.2) * (1 - g) + 1.15 * g,
        0.16 + 0.45 * g,
        0.12,
        0.15 * 0,
        k_,
    )
    return fin(p)


air = base(0.0)
[air.r("upperarm_" + s, y=m * -10) for s, m in (("l", 1), ("r", -1))]
airy(r, fin(air))
N = 150
r.action("idle", [idle(i / N) for i in range(N + 1)])
r.action("wave", [wave(i / 30) for i in range(43)])
r.rest()
FT = (0, -0.09, 1.185)
shots = [
    ("front", (0.5, -2.4, 1.15), (0, 0, 0.66), "idle", 0, 45),
    ("side", (2.4, -0.2, 1.1), (0, 0, 0.66), "idle", 0, 45),
    ("back", (-1.0, 2.2, 1.2), (0, 0, 0.66), "idle", 0, 45),
    ("eye", (0, -1.2, 1.62), (0, 0, 1.0), "idle", 0, 45),
    ("face", (0.05, -0.85, 1.20), FT, "idle", 0, 75),
    ("face34", (0.56, -0.66, 1.20), FT, "idle", 75, 75),
    ("faceside", (0.90, -0.10, 1.18), FT, "idle", 0, 75),
    ("wave", (0.2, -1.7, 1.15), (0, 0, 0.95), "wave", 15, 45),
    ("wavehand", (-0.1, -0.9, 1.12), (-0.16, -0.15, 1.08), "wave", 19, 60),
    ("smile", (0.05, -0.85, 1.20), FT, "wave", 24, 75),
    ("hem", (0.5, -1.2, 0.55), (0, 0, 0.20), "idle", 0, 45),
]
if os.environ.get("SHOTS"):
    shots = [q for q in shots if q[0] in os.environ["SHOTS"].split(",")]
finish("helen", budget=18500, samples=32, look=(0, 0, 0.66), dist=2.4, clips=True, shots=shots, views=())
