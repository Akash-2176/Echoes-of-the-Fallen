import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *
import _head as H

# Tess: about 35, 1.68 m, station parka with the fur hood up over a knitted hat, left arm in a sling, tired and glad to see you.
reset()
bpy.context.scene.render.fps = 30
bpy.context.scene.render.fps_base = 1  # clips are written for 30 frames a second
mat("brow_hair", "4A372C", "matte")
mat("lash", "17100E", "matte")
E0 = V((0, -0.030, 1.572))
W_ = lambda x, y, z: V((x, y, z)) + E0  # E0 = middle of the eye line; W_: head space -> body space
SHR, EBR, WRR = V((-0.172, 0.018, 1.352)), V((-0.268, 0.038, 1.098)), V((-0.318, -0.022, 0.868))
HDR = (WRR - EBR).normalized()
SHL, EBL, WRL = V((0.172, 0.018, 1.345)), V((0.232, 0.012, 1.085)), V((0.012, -0.176, 1.128))
HDL = V((-0.90, -0.26, 0.06)).normalized()
HIP, KNEE, ANK, BALL, TOE = (
    V((0.088, 0.010, 0.885)),
    V((0.098, -0.006, 0.490)),
    V((0.102, 0.024, 0.105)),
    V((0.112, -0.110, 0.035)),
    V((0.116, -0.190, 0.035)),
)
VX = 0.0046
LO, HI_ = (-0.46, -0.34, 0.60), (0.40, 0.27, 1.80)
# ------------------------------------------------------------------ parka
f = Field(LO, HI_, VX)
f.add(
    limb(
        [
            (0, 0.012, 0.675, 0.196, 0.150),
            (0, 0.010, 0.80, 0.190, 0.148),
            (0, 0.008, 0.92, 0.178, 0.140),
            (0, 0.006, 1.04, 0.160, 0.126),
            (0, 0.008, 1.16, 0.168, 0.130),
            (0, 0.014, 1.27, 0.176, 0.128),
            (0, 0.024, 1.37, 0.138, 0.104),
            (0, 0.028, 1.45, 0.092, 0.088),
        ],
        n=5,
    )
)
for a, b in ((SHR, EBR), (SHL, EBL)):
    f.add(limb([(a.x * 0.40, 0.026, 1.405, 0.062), (*a, 0.070), (*a.lerp(b, 0.45), 0.063), (*b, 0.058)], n=5), 0.045)
f.add(limb([(*EBR, 0.058), (*EBR.lerp(WRR, 0.5), 0.052), (*EBR.lerp(WRR, 0.90), 0.047)]), 0.02)
f.add(limb([(*EBL, 0.058), (*EBL.lerp(WRL, 0.5), 0.050), (*EBL.lerp(WRL, 0.92), 0.046)]), 0.02)


def folds(x, y, z):
    a = np.arctan2(y - 0.01, x)
    arm = sstep(0.165, 0.215, np.abs(x) + 0.10 * np.maximum(0, 1.25 - z) * (x < 0))
    t = z + 0.35 * np.abs(x) + 0.05 * np.sin(a * 3 + 1)
    trunk = 0.0038 * np.sin(a * 8 + z * 6) * sstep(0.98, 0.70, z) + 0.0050 * np.sin(t * 2 * np.pi / 0.105) * sstep(
        0.92, 1.02, z
    ) * sstep(1.36, 1.26, z) * (0.5 + 0.5 * np.sin(a * 2 + z * 9))
    sl = (
        0.0048
        * np.sin((z + y * 0.7 + 0.25 * x) * 2 * np.pi / 0.062)
        * sstep(1.33, 1.24, z)
        * (0.55 + 0.45 * np.sin(z * 23 + x * 15))
    )
    return -(trunk * (1 - arm) + sl * arm)


f.disp(folds, (-0.46, -0.34, 0.6), (0.40, 0.27, 1.40))
f.cut(rbox((0, 0, 0.60), (0.5, 0.5, 0.078), 0.002))
f.cut(ring((0, 0.008, 1.030), 0.165, 0.007, None, 1.0, 0.80), 0.022)
f.cut(ring((0, 0.012, 0.700), 0.196, 0.003, None, 1.0, 0.765), 0.008)
ye = lambda z: np.interp(z, (0.70, 0.92, 1.04, 1.16, 1.27, 1.37), (-0.139, -0.133, -0.121, -0.123, -0.115, -0.082))
f.add(rbox((-0.012, -0.112, 0.985), (0.024, 0.034, 0.315), 0.006), 0.008)  # storm flap down the front
f.cut(limb([(-0.040, float(ye(z)) - 0.012, z, 0.0030) for z in (0.69, 0.92, 1.04, 1.16, 1.27)]), 0.004)
for z in (0.76, 0.87, 0.98, 1.09):
    f.add(ell((-0.012, float(ye(z)) - 0.0265, z), (0.0085, 0.0055, 0.0085)), 0.001)  # snaps
for s in (1, -1):
    f.add(rbox((s * 0.108, -0.126, 0.800), (0.058, 0.024, 0.074), 0.012, (2, 0, s * 26)), 0.006)
    f.add(rbox((s * 0.110, -0.138, 0.866), (0.064, 0.021, 0.021), 0.008, (2, 0, s * 26)), 0.003)
c_ = EBR.lerp(WRR, 0.84)
f.cut(ring(c_, 0.051, 0.005, V((0, 0, 1)).rotation_difference(HDR).to_matrix()), 0.006)  # right cuff
for z_, R0, sy in ((1.262, 0.180, 0.735),):
    f.cut(ring((0, 0.014, z_), R0, 0.0030, (0, 0, 0), 1.0, sy), 0.005)  # yoke seam
BARE = f.copy()
BARE.D = f.D.copy()
# hood: a deep padded tunnel round the head, resting on the collar
HC = W_(0, 0.036, 0.010)
f.add(ell(HC, (0.131, 0.133, 0.152), (-6, 0, 0)), 0.03)
f.add(ell(W_(0, 0.080, -0.105), (0.106, 0.068, 0.070)), 0.045)
f.add(
    limb(
        [W_(-0.105, -0.018, -0.095)[:] + (0.040,), W_(0, -0.062, -0.150)[:] + (0.040,), W_(0.105, -0.018, -0.095)[:] + (0.040,)]
    ),
    0.035,
)
f.disp(
    lambda x, y, z: -0.0030
    * np.sin((z * 1.0 + y * 1.3) * 2 * np.pi / 0.055 + np.abs(x) * 20)
    * sstep(1.42, 1.50, z)
    * sstep(-0.06, 0.02, y),
    (-0.2, -0.2, 1.40),
    (0.2, 0.27, 1.79),
)
f.cut(ell(W_(0, 0.020, 0.006), (0.108, 0.124, 0.134)), 0.010)
f.cut(ell(W_(0, -0.100, -0.006), (0.099, 0.095, 0.122)), 0.014)
f.cut(limb([(0, -0.012, 1.52, 0.070, 0.064), (0, 0.012, 1.43, 0.062, 0.058), (0, 0.018, 1.36, 0.055, 0.050)]), 0.012)
parka_field = f
# ------------------------------------------------------------------ sling: a sheet lying on the coat, cut out in the front view
S = f.copy()
S.D = f.D.copy()


def poly(P):
    P = np.array(P, float)

    def d(x, z):
        best = 1e9
        ins = False
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            e = b - a
            wx, wz = x - a[0], z - a[1]
            t = np.clip((wx * e[0] + wz * e[1]) / (e @ e), 0, 1)
            best = np.minimum(best, np.sqrt((wx - t * e[0]) ** 2 + (wz - t * e[1]) ** 2))
            c = (a[1] <= z) & (b[1] > z) | (b[1] <= z) & (a[1] > z)
            xi = a[0] + (z - a[1]) / ((b[1] - a[1]) or 1e-9) * e[0]
            ins = ins ^ (c & (x < xi))
        return np.where(ins, -best, best)

    return d


SL = poly(
    [
        (0.345, 1.135),
        (0.345, 1.030),
        (0.235, 1.000),
        (0.020, 1.060),
        (0.004, 1.085),
        (-0.006, 1.180),
        (-0.060, 1.300),
        (-0.122, 1.420),
        (-0.110, 1.480),
        (-0.060, 1.480),
        (-0.012, 1.330),
        (0.050, 1.212),
        (0.092, 1.270),
        (0.076, 1.420),
        (0.080, 1.480),
        (0.128, 1.480),
        (0.142, 1.400),
        (0.160, 1.290),
        (0.240, 1.165),
    ]
)
X, Y, Z = S.grid()
G_ = f.D
S.D = blur3 = f.D.copy()


def blur(a, k):
    for ax in range(3):
        for _ in range(k):
            a = (np.roll(a, 1, ax) + a + np.roll(a, -1, ax)) / 3
    return a


S.D = np.minimum(blur(np.minimum(BARE.D, 0.06), 5) - 0.0095, BARE.D - 0.0065)
wr = 0.0016 * np.sin((Z * 0.8 + X * 0.55) * 2 * np.pi / 0.034) * sstep(1.22, 1.10, Z)
m = np.broadcast_to(SL(X, Z), S.D.shape)
S.D = np.maximum(
    np.maximum(S.D + wr, -(f.D - 0.0010)),
    np.maximum(
        np.maximum(m, np.abs(X) - 0.150 + 0.040 * sstep(1.345, 1.390, Z) + 1.0 * np.maximum(Y - 0.010, 0) * (Z > 1.33)),
        Y - 0.022 - 0.105 * np.maximum(sstep(0.17, 0.25, X) * sstep(1.24, 1.16, Z), 1.15 * sstep(1.335, 1.365, Z)),
    ),
).astype(F)
S.D = np.maximum(S.D, np.where((Y > 0.040) & (Z > 1.30), 1.415 - Z, -1)).astype(F)  # the ends go under the hood
S.add(ell(EBL + V((0.030, 0.030, -0.045)), (0.022, 0.018, 0.016)), 0.012)  # knot of cloth at the elbow
sling = S.mesh("sling", 1750, keep=1).normals()
parka = f.mesh("parka", [(lambda P: P[:, 2] > 1.44, 1750), (None, 4000)]).normals()
# ------------------------------------------------------------------ trousers and boots
g = Field((0, -0.28, -0.02), (0.25, 0.20, 0.80), 0.0045)
g.add(
    limb(
        [
            (0.080, 0.012, 0.78, 0.092, 0.104),
            (0.090, 0.006, 0.62, 0.084, 0.090),
            (0.096, -0.004, 0.50, 0.074, 0.080),
            (0.099, 0.006, 0.40, 0.072, 0.080),
            (0.101, 0.014, 0.29, 0.068, 0.076),
        ]
    ),
    0.02,
)
g.disp(
    lambda x, y, z: -0.0050
    * np.sin((z + 0.25 * y + 0.02 * np.sin(x * 30)) * 2 * np.pi / 0.080)
    * sstep(0.24, 0.32, z)
    * (0.6 + 0.4 * np.sin(z * 31 + x * 20))
)
g.add(limb([(0.102, 0.018, 0.305, 0.069, 0.077), (0.102, 0.020, 0.19, 0.053, 0.062), (0.103, 0.024, 0.10, 0.050, 0.064)]), 0.008)
g.add(
    limb(
        [
            (0.103, 0.044, 0.056, 0.045, 0.044),
            (0.107, -0.03, 0.058, 0.046, 0.048),
            (0.112, -0.125, 0.042, 0.050, 0.036),
            (0.113, -0.165, 0.037, 0.042, 0.031),
        ],
        n=4,
    ),
    0.02,
)
for z in (0.205, 0.172, 0.140, 0.112):
    g.add(
        limb(
            [
                (0.074, -0.026 - (0.205 - z) * 0.35, z, 0.0042),
                (0.104, -0.046 - (0.205 - z) * 0.35, z - 0.004, 0.0042),
                (0.132, -0.024 - (0.205 - z) * 0.35, z, 0.0042),
            ]
        ),
        0.002,
    )  # laces
g.cut(ring((0.102, 0.018, 0.268), 0.069, 0.005, None, 1.0, 1.08), 0.004)
g.cut(ring((0.108, -0.055, 0.030), 0.052, 0.0022, None, 1.0, 2.6), 0.002)
g.disp(lambda x, y, z: np.maximum(0.004 - z, 0) * 4)
g.mirror()
legs = g.mesh("legs", [(lambda P: P[:, 2] < 0.30, 1100), (None, 700)]).normals()


# ------------------------------------------------------------------ gloved hands
def glove(w, d, wd, curl, name, n, cuff=1.0):
    hs, J, fr = hand(
        w,
        d,
        wd,
        L=0.178,
        palm=0.094,
        width=0.084,
        flen=(0.375, 0.415, 0.385, 0.300),
        r=0.0102,
        bony=0.06,
        curl=curl,
        splay=(-3, -1, 2, 6),
        thick=1.05,
    )
    h = Field(w + V((-0.17, -0.20, -0.22)), w + V((0.17, 0.14, 0.12)), 0.0024)
    h.add(hs[-3:], 0.012)
    h.add([q for i, q in enumerate(hs[:-3]) if i % 2], 0.010)
    h.add([q for i, q in enumerate(hs[:-3]) if not i % 2], 0.003)
    e = w - V(d).normalized() * 0.045
    h.add(limb([(*w, 0.031 * cuff, 0.026), (*(w + (e - w) * cuff**3), 0.039 * cuff**2, 0.036 * cuff**2)], side=wd, n=3), 0.012)
    return h.mesh(name, n).normals(), J, fr


mx = lambda v: V((-v[0], v[1], v[2]))
WM, DM = mx(WRR), mx(HDR)
hm, JR, FR = glove(WM, DM, (0, -1, -0.05), 11, "glove_r", 1100)  # built as a left hand, then mirrored
o = hm.o
o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
o.data.flip_normals()
hm.P[:, 0] *= -1
hm.N[:, 0] *= -1
hm.normals()
hl, JL, FL_ = glove(WRL, HDL, (-0.10, 0.10, 1), 17, "glove_l", 700, 0.80)
# ------------------------------------------------------------------ head
hd = H.face(5400, up=0.0055, bags=0.55)
hd.tint(H.skin_tint, "skin")
eyes = [H.eyeball(1, "56665C"), H.eyeball(-1, "56665C")]
bl = H.brows_lashes(up=0.0055, worry=0.0042, thick=0.88)
for q in bl[0::2]:
    q.data.transform(Matrix.Translation((0, -0.0042, -0.0010)))  # brows clear of the forehead


def cap(ribs=34, z0=0.040):
    """Knitted cap: thick turned-up ribbed brim, crown under the hood."""
    n = ribs * 2
    vs = []
    prof = [
        (0.0690, 0.0760, 0.012, 0),
        (0.0790, 0.0960, 0.001, 0.3),
        (0.0855, 0.1040, 0.004, 1),
        (0.0880, 0.1068, 0.014, 1),
        (0.0872, 0.1060, 0.026, 1),
        (0.0830, 0.1015, 0.033, 0.6),
        (0.0800, 0.0985, 0.031, 0.3),
        (0.0790, 0.0960, 0.050, 0.6),
        (0.0700, 0.0850, 0.070, 0.5),
        (0.0470, 0.0570, 0.085, 0.4),
        (0.0010, 0.0010, 0.091, 0),
    ]
    for j_, (rx, ry, h, k) in enumerate(prof):
        for i in range(n):
            a = 2 * math.pi * i / n
            q = 1 + (0.013 if i % 2 else -0.013) * k
            y = (ry + 0.0085 * (j_ < 8)) * math.sin(a) * q
            vs.append((rx * math.cos(a) * q, 0.013 + y, z0 + h - 0.30 * (y + 0.095) + 0.0012 * math.sin(a * 5)))
    o = mesh(
        "hat",
        vs,
        [
            (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            for j in range(len(prof) - 1)
            for i in range(n)
        ],
        "fabric_wool",
        True,
    )
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.045], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


hat = cap()
knit = lin("8E8F92")
set_tint(
    hat,
    np.array(
        [
            knit * (0.62 + 0.38 * min(1, max(0, (math.hypot(v.co.x / 0.0880, (v.co.y - 0.013) / 0.1068) - 0.90) / 0.10)))
            for v in hat.data.vertices
        ]
    ),
    "knit",
)
rnd = np.random.RandomState(3)
locks = []
for sg in (1, -1):  # hair from under the hat, tucked into the hood
    for x0, y0, x1, y1, z1, x2, y2, z2, w in (
        (0.030, -0.083, 0.049, -0.081, 0.012, 0.060, -0.066, -0.045, 0.0062),
        (0.041, -0.076, 0.059, -0.069, 0.004, 0.068, -0.050, -0.070, 0.0085),
        (0.052, -0.067, 0.067, -0.055, -0.004, 0.072, -0.037, -0.095, 0.0100),
        (0.060, -0.056, 0.073, -0.041, -0.010, 0.076, -0.024, -0.112, 0.0110),
        (0.066, -0.042, 0.078, -0.026, -0.010, 0.078, -0.010, -0.118, 0.0120),
        (0.036, -0.080, 0.046, -0.084, 0.020, 0.053, -0.078, -0.018, 0.0030),
    ):
        if sg < 0 and w < 0.007:
            z2 -= 0.018
            x2 += 0.002
        j = rnd.uniform(-1, 1, 4) * 0.003
        locks.append(
            H.strip(
                "lock",
                [
                    (sg * x0, y0, 0.056),
                    (sg * x1, y1 + j[0], z1 + 0.012),
                    (sg * ((x1 + x2) / 2 + 0.004 + j[1]), (y1 + y2) / 2, (z1 + z2) / 2),
                    (sg * x2, y2 + j[2], z2),
                ],
                [w * 0.8, w, w * 0.85, 0.0006],
                "brow_hair",
                6,
                0.34,
            )
        )
hair = join(locks, "hair")
C = np.array([(v.co.x, v.co.y, v.co.z) for v in hair.data.vertices])
set_tint(
    hair,
    blend(np.repeat(lin("3A2920")[None], len(C), 0), lin("6A4E3B"), 0.45 + 0.55 * np.sin(C[:, 0] * 900 + C[:, 1] * 700)),
    "matte",
)
# drawstrings of the hood
cords_ = []
for sg in (1, -1):
    x_ = sg * 0.036
    cords_.append(
        H.strip(
            "cord",
            [
                (x_, -0.128, 1.425),
                (x_ + sg * 0.004, -0.137, 1.385),
                (x_ + sg * 0.003, -0.126, 1.335),
                (x_ + sg * 0.006, -0.134, 1.285),
            ],
            [0.0026] * 4,
            "brow_hair",
            5,
            1.0,
        )
    )
    cords_.append(
        H.strip(
            "cord",
            [
                (x_ + sg * 0.006, -0.133, 1.300),
                (x_ + sg * 0.006, -0.1335, 1.290),
                (x_ + sg * 0.006, -0.134, 1.272),
                (x_ + sg * 0.006, -0.134, 1.266),
            ],
            [0.0030, 0.0065, 0.0065, 0.0030],
            "brow_hair",
            6,
            1.0,
        )
    )
cord = join(cords_, "cord")
set_tint(cord, np.repeat(lin("9A958A")[None], len(cord.data.vertices), 0), "cloth")
# neck warmer
k = Field((-0.13, -0.14, 1.33), (0.13, 0.14, 1.52), 0.0032)
k.add(limb([(0, 0.022, 1.35, 0.072, 0.066), (0, 0.014, 1.42, 0.070, 0.066), (0, 0.004, 1.468, 0.066, 0.066)], n=4))
k.disp(lambda x, y, z: -0.0036 * np.sin((z + 0.10 * x + 0.02 * np.sin(x * 40)) * 2 * np.pi / 0.024))
k.cut(ell((0, 0.000, 1.500), (0.056, 0.056, 0.036)), 0.008)
warm = k.mesh("warmer", 420).normals()
# ------------------------------------------------------------------ fur ruff: clumps of guard hair standing round the opening
vs, fs, fc = [], [], []
NT = 140
for row, (dn, L0, wd, lay) in enumerate(
    ((0.000, 0.056, 0.0060, 0.15), (0.006, 0.072, 0.0062, 0.55), (0.010, 0.066, 0.0064, 1.0))
):
    for i in range(NT):
        a = 2 * math.pi * (i + 0.5 * (row % 2) + rnd.uniform(-0.25, 0.25)) / NT
        ca, sa = math.cos(a), math.sin(a)
        yo = -0.060 + 0.020 * (sa < 0) * sa * sa - 0.012 * max(sa, 0)
        b = W_((0.101 + dn) * ca, yo + 0.010 * row, -0.004 + (0.118 + dn) * sa)
        out = V((ca, 0, sa))
        fw = V((0, -1, 0))
        sd = V((-sa, 0, ca))
        L = L0 * rnd.uniform(0.75, 1.2) * (1 if sa > -0.5 else 0.80)
        d0 = (
            out * (0.45 + 0.55 * lay)
            + fw * (1.05 - 0.75 * lay)
            + sd * (rnd.uniform(-0.14, 0.14) + 0.26 * math.sin(a * 17 + row * 2))
        ).normalized()
        d1 = (d0 + out * 0.25 + V((0, 0, -0.42)) + sd * rnd.uniform(-0.25, 0.25)).normalized()
        p1 = b + d0 * L * 0.5
        p2 = p1 + d1 * L * 0.5
        nn = d0.cross(sd).normalized()
        w = wd * rnd.uniform(0.8, 1.2)
        q = len(vs)
        sh_ = rnd.uniform(0.8, 1.15)
        for c, wq, t in ((b - d0 * 0.010, w * 0.9, 0), (p1, w * 0.62, 0.5)):
            for e, h in ((-1, -0.2), (0, 0.55), (1, -0.2)):
                vs.append(tuple(c + sd * e * wq + nn * h * wq))
                fc.append((t, sh_))
        vs.append(tuple(p2))
        fc.append((1, sh_))
        for e in range(3):
            e2 = (e + 1) % 3
            fs += [(q + e, q + e2, q + 3 + e2, q + 3 + e), (q + 3 + e, q + 3 + e2, q + 6)]
ruff = mesh("ruff", vs, fs, "fabric_wool", True)
bm = bmesh.new()
bm.from_mesh(ruff.data)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(ruff.data)
bm.free()
FC = np.array(fc)
F0_, F1_, F2_ = lin("4A3D33"), lin("8B7A68"), lin("CFC7BC")
C = blend(np.repeat(F0_[None], len(FC), 0), F1_, FC[:, 0] * 2)
C = blend(C, F2_, (FC[:, 0] - 0.5) * 2 * 0.85) * FC[:, 1:2]
set_tint(ruff, np.clip(C, 0, 1), "cloth")
for q in [hat, hair] + eyes + bl:
    q.data.transform(Matrix.Translation(E0))
hd.shift(E0)
# ------------------------------------------------------------------ skeleton
r = Rig("tess_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False)
r.bone("hips", "root", (0, 0.010, 0.930), (0, 0.010, 1.03)).bone("spine", "hips", (0, 0.010, 1.03), (0, 0.010, 1.17)).bone(
    "chest", "spine", (0, 0.010, 1.17), (0, 0.028, 1.40)
).bone("neck", "chest", (0, 0.028, 1.40), (0, 0.008, 1.495)).bone("head", "neck", (0, 0.008, 1.495), (0, 0.008, 1.69))
H.face_bones(r, E0)
r.bone("arm_l", "chest", SHL, EBL).bone("hand_l", "arm_l", WRL, WRL + HDL * 0.09)
for s, m in (("l", 1), ("r", -1)):
    q = lambda p: V((p[0] * m, p[1], p[2]))
    r.bone("thigh_" + s, "hips", q(HIP), q(KNEE), up=(0, -1, 0)).bone(
        "shin_" + s, "thigh_" + s, q(KNEE), q(ANK), up=(0, -1, 0)
    ).bone("foot_" + s, "shin_" + s, q(ANK), q(BALL), up=(0, 0, 1)).bone("toe_" + s, "foot_" + s, q(BALL), q(TOE), up=(0, 0, 1))
r.bone("clavicle_r", "chest", (-0.03, 0.02, 1.385), SHR).bone("upperarm_r", "clavicle_r", SHR, EBR, up=(0, -1, 0)).bone(
    "forearm_r", "upperarm_r", EBR, WRR, up=(0, -1, 0)
)
hand_bones(r, JR, WM, FR, "r", "forearm_r", True)
r.build()
r.heel = 0.070
r.HF = FR
r.elbow = V((0.3, 1, 0))


def weigh(sk, table, it=12):
    """table: {bone: fn(P)->0..}; normalised, smoothed along the surface."""
    A = np.stack([np.clip(fn(sk.P), 0, None) * np.ones(len(sk.P)) for fn in table.values()], 1)
    A = A / np.maximum(A.sum(1, keepdims=True), 1e-9)
    sk.set_w(list(table), sk.smooth(A, it))
    r.attach(sk.o)


def coat_w(P):
    x, y, z = P.T
    hood = sstep(1.415, 1.485, z)
    D = {b: seg_dist(P, r.head[b], r.tail[b]) for b in ("upperarm_r", "forearm_r")}
    edge = -(0.158 + np.maximum(0, 1.33 - z) * 0.20)
    arm = sstep(0.012, -0.012, x - edge) * sstep(1.42, 1.34, z) * (z > 0.80)
    arm = np.maximum(arm, sstep(-0.09, -0.19, x) * sstep(1.25, 1.33, z) * sstep(1.44, 1.38, z))
    fa = sstep(EBR.z + 0.045, EBR.z - 0.045, z)
    leg = sstep(0.93, 0.70, z) * 0.75
    lft = sstep(-0.05, 0.05, x)
    T = {"head": hood, "upperarm_r": (1 - hood) * arm * (1 - fa), "forearm_r": (1 - hood) * arm * fa}
    b = (1 - hood) * (1 - arm)
    c = sstep(1.12, 1.26, z)
    h = sstep(1.12, 0.99, z)
    T.update(
        {
            "chest": b * c,
            "spine": b * (1 - c) * (1 - h),
            "hips": b * (1 - c) * h * (1 - leg),
            "thigh_l": b * (1 - c) * h * leg * lft,
            "thigh_r": b * (1 - c) * h * leg * (1 - lft),
        }
    )
    al = (1 - hood) * sstep(0.150, 0.215, x) * sstep(1.40, 1.30, z) * (z > 0.98)
    fr = sstep(-0.118, -0.150, y) * (z > 1.05) * (z < 1.22) * (x > -0.04) * (x < 0.24)
    al = np.maximum(np.maximum(al, fr), (SL(x, z) < 0.012) * (y < -0.02) * sstep(1.38, 1.20, z))
    for b_ in list(T):
        T[b_] = T[b_] * (1 - al)
    T["arm_l"] = al
    return T


Tp = coat_w(parka.P)
weigh(parka, {b: (lambda P, b=b: Tp[b]) for b in Tp}, 26)


def sling_w(P):
    t = sstep(1.20, 1.38, P[:, 2])
    return {"arm_l": 1 - t, "chest": t}


Ts = sling_w(sling.P)
weigh(sling, {b: (lambda P, b=b: Ts[b]) for b in Ts}, 6)
legs.bind(r, ["thigh_l", "shin_l", "foot_l", "toe_l", "thigh_r", "shin_r", "foot_r", "toe_r"], it=16)
r.attach(legs.o)
hm.bind(r, ["forearm_r", "hand_r"] + [x + str(k) + "_r" for x in FING + ("thumb",) for k in (1, 2, 3)], it=10)
r.attach(hm.o)
hl.rigid("hand_l")
r.attach(hl.o)
weigh(warm, {"neck": lambda P: sstep(1.36, 1.42, P[:, 2]), "chest": lambda P: sstep(1.42, 1.36, P[:, 2])}, 4)
H.face_weights(hd, E0)
r.attach(hd.o)
cull(hd.o, lambda c: c.z - E0.z < -0.140 or c.z - E0.z > 0.075 or c.y - E0.y > 0.055)  # what the hat and hood hide


def stick(o, bone):
    g_ = o.vertex_groups.new(name=bone)
    g_.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    r.attach(o)


for o, b in zip(eyes, ("eye_l", "eye_r")):
    stick(o, b)
for o, b in zip(bl, ("brow_l", "lid_l", "brow_r", "lid_r")):
    stick(o, b)
for o in (hat, hair, ruff):
    stick(o, "head")
stick(cord, "chest")
# ------------------------------------------------------------------ colours
CL, CD, FUR, SNOW = lin("455A5E"), lin("2E3E43"), lin("6B5C4E"), lin("C3CEDA")


def dust(P, N, c, k=0.55):
    n = np.sin(P[:, 0] * 61 + P[:, 1] * 37) * np.sin(P[:, 1] * 53 - P[:, 0] * 29 + P[:, 2] * 41)
    return blend(c, SNOW, k * sstep(0.45, 0.95, N[:, 2] + 0.18 * n))


def coat_c(P, N):
    x, y, z = P.T
    c = blend(
        np.repeat(CL[None], len(P), 0),
        CD,
        0.45 * (np.abs(z - 1.030) < 0.010)
        + 0.55 * sstep(0.735, 0.715, z)
        + 0.30 * sstep(0.2, -0.7, N[:, 2])
        + 0.22 * (np.abs(x + 0.012) < 0.024) * (y < -0.08) * (z < 1.3),
    )
    L = P - np.array(E0)
    inside = (np.sqrt((L[:, 0] / 0.115) ** 2 + ((L[:, 1] - 0.020) / 0.131) ** 2 + ((L[:, 2] - 0.006) / 0.141) ** 2) < 1) * (
        z > 1.45
    )
    w = P - np.array(EBR.lerp(WRR, 0.84))
    c = blend(c, CD, 0.6 * ((w @ np.array(HDR)) > 0) * (x < -0.24) * (z < 0.95))
    c = blend(c, FUR * 0.55, 0.9 * inside)
    return dust(P, N, c, 0.55 * (1 - inside.astype(float)).mean())


parka.tint(coat_c, "cloth")
sling.tint(
    lambda P, N: dust(
        P,
        N,
        blend(
            np.repeat(lin("B9B4A8")[None], len(P), 0),
            lin("8F897E"),
            0.5 * sstep(0.1, -0.7, N[:, 2]) + 0.25 * np.clip(np.sin(P[:, 0] * 47 + P[:, 2] * 31), 0, 1),
        ),
        0.15,
    ),
    "cloth",
)


def leg_c(P, N):
    z = P[:, 2]
    c = np.where((z < 0.262)[:, None], lin("4A3A2E"), lin("2B3038"))
    c = np.where((z < 0.062)[:, None], lin("1E2022"), c)
    return blend(dust(P, N, c, 0.5), SNOW, 0.55 * sstep(0.10, 0.02, z) * (0.5 + 0.5 * np.sin(P[:, 0] * 90 + P[:, 1] * 60)))


legs.tint(leg_c, "cloth")
warm.tint(
    lambda P, N: blend(np.repeat(lin("5D5364")[None], len(P), 0), lin("3E3846"), 0.5 + 0.5 * np.sin(P[:, 2] * 2 * np.pi / 0.024)),
    "knit",
)
for h in (hm, hl):
    h.tint(
        lambda P, N: blend(np.repeat(lin("54402F")[None], len(P), 0), lin("33271E"), 0.4 * sstep(0.3, -0.6, N[:, 2])), "leather"
    )
# ------------------------------------------------------------------ animation
S1 = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph))
C1 = lambda t, k=1, ph=0: math.cos(2 * math.pi * (k * t + ph))


def blink(p, k):
    for s in "lr":
        p.r("lid_" + s, x=39 * k)


def look(p, yaw=0, pitch=0):
    for s in "lr":
        p.r("eye_" + s, x=-pitch, z=yaw)
    if pitch:
        [p.r("lid_" + s, x=-pitch * 0.5) for s in "lr"]


def lids(t, at, w):
    return max([max(0, 1 - abs((t - a) / w)) ** 0.6 for a in at] + [0])


def fing(p, c=16, sp=0):
    for i, x in enumerate(FING):
        hrot(p, "r", x + "1", c * (1 + 0.12 * i), sp * (1.5 - i))
        hrot(p, "r", x + "2", c * 1.3)
        hrot(p, "r", x + "3", c * 0.8)
    hrot(p, "r", "thumb1", c * 0.3)
    hrot(p, "r", "thumb2", c * 0.5)
    hrot(p, "r", "thumb3", c * 0.5)


def base(t, br=2, amp=1.0):
    """Cold: shoulders up, weight on the right leg, breathing, small shivers."""
    b = S1(t, br)
    w = S1(t, 1, 0.1) * amp
    sh = 0.35 * math.sin(t * 2 * math.pi * 23) * max(0, S1(t, 1, 0.55)) ** 3
    p = Pose(r)
    p.move("hips", x=-0.018 + 0.004 * w, y=0.004, z=-0.010 - 0.002 * b).r("hips", y=-2.2 - 0.5 * w, z=3)
    p.r("spine", x=3 + 0.4 * b, y=1.6, z=-1).r("chest", x=2 - 1.1 * b, y=1.8 + 0.3 * w + sh, z=-2 + 0.6 * w)
    p.r("neck", x=5 + 0.6 * b, y=-0.6).r("head", x=-6 + 0.4 * b, y=1.5 - 0.8 * w + sh, z=1.5 * w)
    p.r("arm_l", x=-0.8 * b, y=0.4 * w)
    p.r("clavicle_r", y=3 + 1.0 * b)
    p.r("upperarm_r", x=4 + 0.6 * w, y=-7).r("forearm_r", x=-17 - 1.0 * b)
    p.r("hand_r", x=-5)
    fing(p, 19 + 1.5 * b)
    plant(p, "r", x=0.004, y=0.006, yaw=-7)
    plant(p, "l", x=0.030, y=-0.050, yaw=12)
    return p


def idle(
    t,
):  # looks to one side and back, the brows go with the eyes; now and then she presses the lips together against the cold
    p = base(t)
    k_ = max(0, S1(t, 1, -0.52)) ** 4
    H.mimic(
        p,
        0.7 + 0.5 * S1(t, 2, 0.1) - 0.6 * k_,
        -0.12 + 0.10 * S1(t, 1, 0.3),
        loop_spline([(0, 0), (0.28, 0), (0.34, 0.55), (0.50, 0.35), (0.60, 0), (0.85, -0.15)], t),
        0.55 + 0.15 * S1(t, 1, 0.2),
        0.8 * k_,
    )
    g_ = loop_spline([(0, 0), (0.28, 0), (0.33, 7), (0.52, 7), (0.57, 0), (0.85, 0)], t)
    look(p, g_, 0)
    p.r("head", z=g_ * 0.45)
    blink(p, lids(t, (0.30, 0.56, 0.90), 0.030))
    return p


def talk(t):
    p = base(t)
    e = 0.62 + 0.38 * S1(t, 1, 0.1)
    j = max(0, 0.5 + 0.5 * S1(t, 11) * 0.7 + 0.3 * S1(t, 17, 0.2)) * e
    v = S1(t, 7, 0.1)
    H.mimic(
        p,
        0.5 + 6.4 * j,
        0.30 + 0.35 * S1(t, 1, 0.15) + 0.25 * v,
        0.30 * S1(t, 2, 0.2) + 0.45 * max(0, S1(t, 3, 0.3)),
        0.45 - 0.35 * S1(t, 1, 0.1),
        max(0, -v) * 0.8 * e,
    )
    n = S1(t, 2, 0.1)
    p.r("head", x=1.8 * n + 1.2 * S1(t, 5), y=1.6 * S1(t, 1, 0.2), z=2.6 * S1(t, 3, 0.3)).r("neck", x=1.0 * n)
    k = max(0, S1(t, 1, -0.12)) ** 0.8
    p.r("upperarm_r", x=-9 * k, y=3 * k).r("forearm_r", x=-34 * k - 3 * k * S1(t, 4)).r("hand_r", x=-6 * k, z=8 * k)
    fing(p, 19 - 9 * k, 2 * k)
    look(p, 2.5 * S1(t, 1, 0.4) + 1.2 * (1 if S1(t, 3, 0.1) > 0 else -1), 0.8 * S1(t, 2, 0.3))
    blink(p, lids(t, (0.22, 0.71), 0.038))
    return p


def follow(t):
    p = Pose(r)
    z = -0.056 + 0.016 * C1(t, 2, 0.40)
    p.move("hips", x=0.012 * S1(t, 1, -0.02), y=0.034, z=z).r("hips", x=4, y=-2.6 * S1(t, 1, 0.03), z=9 * C1(t))
    p.r("spine", x=3, z=-5 * C1(t)).r("chest", x=3 + 1.2 * C1(t, 2), y=1.5 * S1(t), z=-7.5 * C1(t)).r("neck", x=4, z=2 * C1(t)).r(
        "head", x=-9 - 1.0 * C1(t, 2, -0.1), z=1.5 * C1(t)
    )
    for s, m, ph in (("l", 1, t), ("r", -1, t + 0.5)):
        y, z_, pt, toe = stride(ph, 1.32 * 0.58, 0.58, 0.065, strike=17, off=58)
        plant(p, s, x=-m * 0.030, y=y, z=z_, pitch=pt, toe=toe, yaw=m * 5)
    a = C1(t)
    p.r("arm_l", x=1.5 * C1(t, 2, 0.15)).r("clavicle_r", z=3 * a)
    p.r("upperarm_r", x=-19 * a + 1, y=-6).r("forearm_r", x=-21 - 9 * a).r("hand_r", x=-4)
    fing(p, 33)
    H.mimic(p, 2.2 + 1.3 * C1(t, 1, 0.2), -0.15, -0.1, 0.5)
    look(p, 2.5 * S1(t), 2)
    blink(p, lids(t, (0.4,), 0.10))
    return p


def look_up(u):
    """seconds: 0 idle, up by 0.7, held to 2.3, back at 3.0"""
    k = ease(u / 0.7) * (1 - ease((u - 2.3) / 0.7))
    ke = ease(u / 0.25) * (1 - ease((u - 2.3) / 0.3))
    p = base(u / 3, 1, 0.5)
    p.r("chest", x=-4 * k).r("neck", x=-9 * k).r("head", x=-17 * k, z=-5 * k)
    look(p, -2 * ke, 13 * ke - 4 * k)
    H.mimic(p, 0.7 + 3.6 * k * (0.8 + 0.2 * math.sin(u * 5)), -0.2 * k, 0.15 + 0.75 * ke, 0.55 + 0.25 * k)
    blink(p, max(0, 1 - abs(u - 0.12) / 0.10) + max(0, 1 - abs(u - 2.4) / 0.10))
    return p


N = 120
r.action("idle", [idle(i / N) for i in range(N + 1)])
N = 90
r.action("talk", [talk(i / N) for i in range(N + 1)])
N = 26
r.action("follow", [follow(i / N) for i in range(N + 1)])
r.action("look_up", [look_up(i / 30) for i in range(91)])
r.rest()
FT = (0, -0.09, 1.555)
shots = [
    ("idle", (1.0, -3.0, 1.35), (0, 0, 0.87), "idle", 0, 48),
    ("idleside", (3.1, -0.3, 1.3), (0, 0, 0.87), "idle", 0, 48),
    ("idleback", (-1.2, 2.9, 1.5), (0, 0, 0.87), "idle", 0, 48),
    ("two", (0, -1.55, 1.62), (0, 0, 1.42), "idle", 0, 35),
    ("face", (0.10, -0.95, 1.60), FT, "idle", 0, 70),
    ("face34", (0.62, -0.74, 1.58), FT, "idle", 45, 70),
    ("faceside", (1.0, -0.12, 1.56), FT, "idle", 0, 70),
    ("blink", (0, -0.80, 1.58), FT, "idle", 36, 80),
    ("talk", (-0.35, -0.85, 1.58), FT, "talk", 25, 70),
    ("talkbody", (-0.6, -1.9, 1.45), (0, 0, 1.2), "talk", 33, 40),
    ("up", (0.5, -1.3, 1.5), (0, 0, 1.45), "look_up", 40, 50),
    ("sling", (0.7, -1.1, 1.4), (0.06, 0, 1.18), "idle", 0, 50),
] + [(f"w{i}", (3.1, -0.6, 1.0), (0, 0, 0.85), "follow", i, 48) for i in (0, 4, 8, 13)]
if os.environ.get("DRAFT"):
    shots = [q for q in shots if q[0] in os.environ["DRAFT"].split(",")]
finish("tess", budget=24000, samples=32, look=(0, 0, 0.86), dist=3.2, clips=True, shots=shots)
