import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *
import _head as H

# A station worker who froze on his feet: head bowed, one arm held in against the cold, the other hand open, holding out what he carried.
reset()
mat("brow_hair", "A9B0B6", "matte")
mat("lash", "3A3230", "matte")
SHL, EBL, WRL = V((0.198, 0.020, 1.415)), V((0.250, -0.085, 1.155)), V((0.150, -0.345, 1.125))
HD = V((-0.12, -1, 0.10)).normalized()
SHR, EBR, WRR = V((-0.198, 0.025, 1.400)), V((-0.270, -0.020, 1.130)), V((-0.060, -0.205, 1.190))
# ---- coat
f = Field((-0.42, -0.42, 0.56), (0.42, 0.32, 1.62), 0.005)
f.add(
    limb(
        [
            (0, 0.015, 0.58, 0.215, 0.165),
            (0, 0.012, 0.78, 0.212, 0.162),
            (0, 0.008, 0.98, 0.200, 0.152),
            (0, 0.010, 1.15, 0.200, 0.150),
            (0, 0.018, 1.30, 0.205, 0.145),
            (0, 0.030, 1.41, 0.165, 0.115),
            (0, 0.030, 1.50, 0.095, 0.090),
        ],
        n=5,
    )
)
for a, b in ((SHL, EBL), (SHR, EBR)):
    f.add(limb([(*V((a.x * 0.35, 0.03, 1.45)), 0.070), (*a, 0.080), (*a.lerp(b, 0.5), 0.070), (*b, 0.064)], n=5), 0.05)
f.add(limb([(*EBL, 0.064), (*EBL.lerp(WRL, 0.5), 0.057), (*EBL.lerp(WRL, 0.93), 0.052)]), 0.02)
f.add(limb([(*EBR, 0.064), (*EBR.lerp(WRR, 0.5), 0.057), (*EBR.lerp(WRR, 0.93), 0.052)]), 0.02)


def folds(x, y, z):
    """Stiff cloth: long folds below the belt, slack over it, creases inside the elbows, almost nothing on chest and shoulders."""
    b_ = lambda at, w: np.exp(-(((z - at) / w) ** 2))
    a = np.arctan2(y - 0.01, x)
    arm = sstep(0.17, 0.225, np.abs(x) + np.maximum(0, -y - 0.13) * 1.2)
    low = 0.0085 * np.sin(a * 7 + 1.4 * np.sin(a * 2 + 1) + z * 3) * sstep(1.02, 0.62, z)
    belt = (
        0.0065
        * np.sin((z + 0.30 * np.abs(x) + 0.018 * np.sin(a * 5)) * 2 * np.pi / 0.070 + np.sin(x * 13))
        * b_(1.10, 0.060)
        * (0.4 + 0.6 * np.sin(a * 3 + z * 8))
    )
    chest = 0.0035 * np.sin((z * 0.8 - x * 0.9) * 2 * np.pi / 0.17 + 0.7) * b_(1.28, 0.09)
    e = np.exp(-(((y + 0.05) / 0.09) ** 2 + ((z - 1.15) / 0.075) ** 2))
    sl = (
        0.0085
        * np.sin((z * 0.7 + y * 1.0) * 2 * np.pi / 0.058 + 1.5 * np.sin(x * 31))
        * (0.12 + e)
        * (0.5 + 0.5 * np.sin(x * 23 + z * 17))
    )
    return -((low + belt + chest) * (1 - arm) + sl * arm)


f.disp(folds)
f.cut(rbox((0, 0, 0.50), (0.5, 0.5, 0.115), 0.002))
f.cut(
    limb([(0, -0.165, 0.62, 0.004), (0, -0.160, 0.95, 0.004), (0, -0.165, 1.2, 0.004), (0, -0.13, 1.42, 0.004)]), 0.006
)  # front edge
f.cut(ring((0, 0.010, 1.035), 0.200, 0.010, None, 1.0, 0.765), 0.022)  # belt line
for s in (1, -1):
    f.add(rbox((s * 0.105, -0.140, 0.86), (0.060, 0.024, 0.075), 0.012, (4, 0, s * 24)), 0.006)
    f.add(rbox((s * 0.106, -0.150, 0.925), (0.066, 0.022, 0.020), 0.008, (4, 0, s * 24)), 0.003)
    f.add(rbox((s * 0.088, -0.125, 1.27), (0.045, 0.020, 0.012), 0.006, (8, 0, s * 22)), 0.003)
f.add(ring((0, 0.020, 1.505), 0.088, 0.024, (12, 0, 0), 1.05, 0.95), 0.02)  # collar turned up
f.add(ell((0, 0.125, 1.475), (0.150, 0.070, 0.095), (-14, 0, 0)), 0.03)
f.cut(ell((0, 0.075, 1.545), (0.105, 0.060, 0.060)), 0.02)  # hood lying on the back
coat = f.mesh("coat", 3000).normals()
# ---- legs and boots
g = Field((0, -0.30, -0.02), (0.30, 0.24, 0.72), 0.0045)
g.add(
    limb(
        [
            (0.095, 0.010, 0.74, 0.100, 0.105),
            (0.100, 0.004, 0.60, 0.088, 0.092),
            (0.102, -0.008, 0.50, 0.080, 0.084),
            (0.104, 0.004, 0.40, 0.078, 0.084),
            (0.106, 0.015, 0.28, 0.072, 0.080),
        ]
    ),
    0.02,
)
g.disp(lambda x, y, z: -0.0050 * np.sin((z + 0.25 * y + 0.02 * np.sin(x * 30)) * 2 * np.pi / 0.085) * sstep(0.24, 0.32, z))
g.add(limb([(0.106, 0.020, 0.30, 0.072, 0.080), (0.106, 0.024, 0.18, 0.056, 0.066), (0.107, 0.028, 0.09, 0.054, 0.070)]), 0.008)
g.add(
    limb(
        [
            (0.107, 0.055, 0.058, 0.050, 0.048),
            (0.110, -0.03, 0.062, 0.050, 0.052),
            (0.114, -0.14, 0.045, 0.055, 0.038),
            (0.114, -0.185, 0.040, 0.046, 0.032),
        ],
        n=4,
    ),
    0.02,
)
g.disp(lambda x, y, z: np.maximum(0.004 - z, 0) * 4)
g.cut(ring((0.106, 0.022, 0.262), 0.073, 0.005, None, 1.0, 1.08), 0.004)
g.mirror()
legs = g.mesh("legs", 850).normals()


# ---- the open hand, palm up, and the arm held in
def hnd(w, d, wd, curl, name, n, arm):
    hs, J, fr = hand(
        w,
        d,
        wd,
        L=0.200,
        palm=0.106,
        width=0.094,
        flen=(0.375, 0.415, 0.385, 0.300),
        r=0.0112,
        bony=0.10,
        curl=curl,
        splay=(-6, -1.5, 3, 9),
        thick=1.05,
    )
    h = Field(w + V((-0.17, -0.24, -0.12)), w + V((0.17, 0.12, 0.14)), 0.0024)
    h.add(hs[-3:], 0.012)
    h.add([q for i, q in enumerate(hs[:-3]) if i % 2], 0.010)
    h.add([q for i, q in enumerate(hs[:-3]) if not i % 2], 0.004)
    e = w - arm * 0.045
    h.add(limb([(*w, 0.034, 0.028), (*e, 0.038, 0.035)], side=wd, n=3), 0.012)
    return h.mesh(name, n).normals(), J, fr


hl, J, (d, w, n) = hnd(WRL, HD, (1, 0, 0), 9, "hand", 1150, (WRL - EBL).normalized())
hr, _, _ = hnd(WRR, (1, -0.12, 0.10), (0, 0, 1), 24, "hand2", 800, (WRR - EBR).normalized())
PALM = WRL + d * 0.088 + n * 0.0225
# ---- head, bowed
MX = (
    Matrix.Translation((0, -0.055, 1.665))
    @ Matrix.Rotation(math.radians(15), 4, "X")
    @ Matrix.Rotation(math.radians(5), 4, "Y")
    @ Matrix.Scale(1.04, 4)
)
hd = H.face(2700, True, None)
hd.tint(H.frost_tint, "skin")
br = H.brows_lashes(None, worry=0.0020, thick=1.7, colours=("A9B0B6", "6A6462"))
[bpy.data.objects.remove(q) for q in br[0::2]]
br = br[1::2]
bd, BC = H.beard(hd)
set_tint(bd, BC, "matte")
br.append(bd)
hat, n_, k_ = H.hat(20, 5, 0.008, 0.028, -0.30)
hat.data.transform(Matrix.Translation((0, -0.0035, 0)) @ Matrix.Diagonal((1.03, 1.06, 1, 1)))
set_tint(hat, np.array([lin("4A5560") * (0.75 if i % 2 else 1.0) for i in range(len(hat.data.vertices))]), "knit")
cull(hd.o, lambda c: c.z > 0.052 - 0.30 * (c.y + 0.095) * (0.5 + 0.5 * min(1, max(0, (c.y + 0.095) / 0.10))) or c.z < -0.140)
for o in [hd.o, hat] + br:
    o.data.transform(MX)
CO, C2, HM = lin("46564E"), lin("333F3A"), lin("5E6B62")
frost = lambda P, N, c: blend(
    c,
    lin("BCCADB"),
    np.clip(
        0.10
        + 0.85 * sstep(0.05, 0.75, N[:, 2])
        + 0.50
        * sstep(0.2, 0.9, -N[:, 1])
        * sstep(-0.4, 0.8, np.sin(P[:, 0] * 23 + P[:, 2] * 31) + np.sin(P[:, 2] * 57 - P[:, 0] * 19) * 0.6)
        + 0.8 * sstep(0.62, 0.50, P[:, 2]),
        0,
        0.9,
    ),
)
coat.tint(
    lambda P, N: frost(P, N, blend(CO, C2, 0.5 * sstep(0.0, -0.6, N[:, 2]) + 0.35 * (np.abs(P[:, 2] - 1.035) < 0.012))), "cloth"
)
legs.tint(lambda P, N: frost(P, N, np.where((P[:, 2] < 0.262)[:, None], lin("3A2E27"), lin("2C323B"))), "cloth")
for h in (hl, hr):
    h.tint(lambda P, N: blend(lin("5A4334"), lin("BCCADB"), 0.16 + 0.25 * sstep(0.4, 1, N[:, 2])), "leather")
# ---- snow: the whole figure lifted a few centimetres; what sticks out above the original is the snow lying on it
U = Field((-0.44, -0.44, -0.02), (0.44, 0.36, 1.92), 0.0075)


def put(src, k=0.0):
    P = U.grid()
    ix = [np.clip(np.rint((a.ravel() - src.lo[i]) / src.v).astype(int), 0, src.n[i] - 1) for i, a in enumerate(P)]
    ins = [((a.ravel() >= src.lo[i]) & (a.ravel() <= src.lo[i] + (src.n[i] - 1) * src.v)) for i, a in enumerate(P)]
    D = src.D[np.ix_(*ix)]
    m = ins[0][:, None, None] & ins[1][None, :, None] & ins[2][None, None, :]
    U.D = np.minimum(U.D, np.where(m, D, 0.5).astype(F))


put(f)
put(g)
hx = MX.to_3x3().normalized()
B = U.copy()
B.D = np.minimum(U.D, 0.06)


def blur(a, k):
    for ax in range(3):
        for _ in range(k):
            a = (np.roll(a, 1, ax) + a + np.roll(a, -1, ax)) / 3
    return a


s = B.copy()
s.D = blur(B.D, 3)
up = [int(round(h / 0.0075)) for h in (0.030, 0.052, 0.075)]
b0 = s.D
out = np.full_like(b0, 0.06)
for h, t in zip(up, (-0.002, 0.004, 0.011)):
    out = np.minimum(out, np.roll(b0, h, 2) + t)
s.D = blur(smax(out, -(B.D - 0.0035), 0.004), 1) + 0.002
X, Y, Z = s.grid()
s.D = np.maximum(s.D, np.maximum(-(Z - 0.55), -1) * ((np.abs(X) + Y * 0) < 9) * 1.0)
s.cut(rbox((0.165, -0.40, 1.14), (0.12, 0.16, 0.10), 0.02), 0.02)
s.cut(ell(MX @ V((0, -0.115, -0.045)), (0.075, 0.060, 0.085), hx), 0.012)
s.cut(ell((-0.03, -0.25, 1.2), (0.10, 0.08, 0.07)), 0.02)
s.add(ell((0.02, 0.02, 0.02), (0.40, 0.36, 0.16)), 0.0)
s.add(limb([(0.10, -0.03, 0.02, 0.16), (0.10, 0.00, 0.26, 0.115)]), 0.06)
s.add(limb([(-0.10, -0.01, 0.02, 0.17), (-0.10, 0.02, 0.34, 0.110)]), 0.06)
s.add(ell((-0.05, 0.13, 0.30), (0.17, 0.12, 0.25)), 0.07)
s.disp(lambda x, y, z: -0.006 * np.sin(x * 21 + y * 13) * np.sin(y * 19 - x * 8) * (z < 0.5))
s.disp(lambda x, y, z: np.maximum(-z, 0) * 4)
s.D = blur(s.D, 1)
s.add(
    ell(MX @ V((0.003, 0.026, 0.064)), (0.0800, 0.0960, 0.0800), hx), 0.0
)  # what lies on the crown of the hat runs out on the wool
snow = s.mesh("snow", 2200, "snow", keep=1).normals()
o = join([coat.o, legs.o, hl.o, hr.o, hd.o, hat, snow.o] + br, "frozen_man") if False else None
sf = 1.85 / max(v.co.z for v in snow.o.data.vertices)
cull(snow.o, lambda c: 1.33 < c.z < 1.50 and abs(c.x) < 0.07 and c.y < -0.06)
for q in [coat.o, legs.o, hl.o, hr.o, hd.o, hat, snow.o] + br:
    q.data.transform(Matrix.Diagonal((1, 1, sf, 1)))
PALM.z *= sf
z = max((q.matrix_world @ v.co).z for q in [snow.o] for v in q.data.vertices)
print("DBG top", z, "palm", PALM)
marker("at_fuse", PALM + V((0, 0, 0.001)), (0, 0, math.radians(8)))
col("body", (0.62, 0.56, 1.85), (0, 0, 0.925))
finish(
    "frozen_man",
    budget=15000,
    look=(0, -0.02, 0.95),
    dist=3.4,
    shots=[
        ("near", (0.45, -1.65, 1.60), (0.02, 0, 1.30), None, 1, 34),
        ("face", (0.10, -0.80, 1.55), (0, -0.10, 1.62), None, 1, 55),
        ("hand", (0.05, -0.85, 1.50), (0.16, -0.38, 1.12), None, 1, 50),
    ],
)
