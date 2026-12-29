"""The Still: people who worked here, turned to dry plaster. ONLY=still_a | still_b | still_c builds one of them.
still_a  worker: safety helmet, bib overalls, tool belt, boots. still_b  nurse: winged cap, wide skirt with apron, eyes run shut. still_c  patient: gown, bandage round the eyes, bare feet, crooked.
Front -Y. Clips p0..p4 are single poses (the game changes them while she looks away); take (0.9 s, once) goes from p3 to p4: the crust of the face breaks into plates, the jaw drops, and somebody looks out.
p4 and the end of take are made for a viewer D = 0.75 m in front, eyes at 1.62 m."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _monsterkit import *
import _head as H

KIND_ = {"still_a": "a", "still_b": "b", "still_c": "c"}
NAME = os.environ.get("ONLY", "still_a")
K = KIND_[NAME]
A_, B_, C_ = K == "a", K == "b", K == "c"
start()
mat("brow_hair", "4A372C", "matte")
mat("lash", "17100E", "matte")
SEED = dict(a=1.0, b=4.3, c=7.9)[K]
D = 0.75
EYE_ = V((0, -D, 1.62))
mx = lambda v: V((-v[0], v[1], v[2]))
g_ = 1.0 if A_ else 0.90 if B_ else 0.92  # how broad
E0 = V((0, -0.034 if not C_ else -0.050, dict(a=1.612, b=1.598, c=1.606)[K]))
SH, EB, WR = V((0.174 * g_ + (0.004 if A_ else 0), 0.016, 1.392)), V((0.238 * g_, 0.046, 1.120)), V((0.226 * g_, -0.176, 0.992))
HD = (WR - EB).normalized()
HIP, KNEE, ANK, BALL, TOE = (
    V((0.090, 0.012, 0.905)),
    V((0.098, -0.004, 0.495)),
    V((0.102, 0.028, 0.105)),
    V((0.112, -0.106, 0.035)),
    V((0.116, -0.186, 0.035)),
)
bell = lambda z, at, w: np.exp(-(((z - at) / w) ** 2))
# ---------------------------------------------------------------- body: one hard piece
f = Field((0, -0.34, -0.02), (0.40, 0.30, 1.60), 0.0056)
q = g_
if A_:
    f.add(
        limb(
            [
                (0, 0.012, 0.84, 0.172, 0.128),
                (0, 0.010, 0.94, 0.172, 0.130),
                (0, 0.006, 1.06, 0.164, 0.124),
                (0, 0.006, 1.18, 0.172, 0.124),
                (0, 0.014, 1.30, 0.176, 0.122),
                (0, 0.026, 1.40, 0.128, 0.094),
                (0, 0.026, 1.47, 0.070, 0.068),
            ]
        )
    )
    f.add(
        limb(
            [
                (0.078, 0.012, 0.86, 0.092, 0.112),
                (0.092, 0.006, 0.70, 0.086, 0.098),
                (0.098, -0.004, 0.50, 0.070, 0.076),
                (0.100, 0.008, 0.38, 0.070, 0.078),
                (0.102, 0.016, 0.24, 0.068, 0.076),
                (0.102, 0.020, 0.16, 0.072, 0.080),
            ]
        ),
        0.03,
    )
if B_:
    f.add(
        limb(
            [
                (0, 0.012, 0.92, 0.158, 0.128),
                (0, 0.008, 1.02, 0.118, 0.096),
                (0, 0.006, 1.10, 0.112, 0.090),
                (0, -0.004, 1.20, 0.138, 0.108),
                (0, -0.004, 1.27, 0.144, 0.112),
                (0, 0.020, 1.38, 0.112, 0.080),
                (0, 0.026, 1.47, 0.052, 0.050),
            ]
        )
    )
    f.add(
        limb(
            [
                (0, 0.012, 0.98, 0.140, 0.116),
                (0, 0.012, 0.88, 0.186, 0.158),
                (0, 0.014, 0.74, 0.216, 0.190),
                (0, 0.016, 0.58, 0.240, 0.214),
                (0, 0.016, 0.34, 0.256, 0.228),
            ]
        ),
        0.03,
    )
if C_:
    f.add(
        limb(
            [
                (0, 0.010, 0.92, 0.140, 0.108),
                (0, 0.006, 1.06, 0.134, 0.100),
                (0, 0.004, 1.20, 0.146, 0.102),
                (0, 0.020, 1.32, 0.150, 0.100),
                (0, 0.030, 1.42, 0.104, 0.074),
                (0, 0.022, 1.48, 0.052, 0.052),
            ]
        )
    )
    f.add(
        limb(
            [
                (0, 0.012, 0.98, 0.140, 0.106),
                (0, 0.008, 0.80, 0.162, 0.126),
                (0, 0.008, 0.62, 0.172, 0.134),
                (0, 0.010, 0.36, 0.184, 0.146),
            ]
        ),
        0.03,
    )
up = 0.060 * g_ if not C_ else 0.049
lo = 0.050 * g_ if not C_ else 0.034
f.add(limb([(SH.x * 0.42, 0.026, 1.405, 0.060 * g_), (*SH, 0.062 * g_)]), 0.040)
a_ = f
f = Field((0.06, -0.34, 0.90), (0.40, 0.16, 1.52), 0.0050)  # the arms are pieces of their own, so nothing stretches under them
f.add(limb([(SH.x * 0.62, 0.022, 1.398, 0.052 * g_), (*SH, 0.067 * g_), (*SH.lerp(EB, 0.45), up * 0.98), (*EB, lo * 1.06)]), 0.02)
if A_ or B_:
    f.add(limb([(*EB, lo * 1.04), (*EB.lerp(WR, 0.45), lo * 0.96), (*EB.lerp(WR, 0.90), lo * 0.84)]), 0.014)
else:
    f.add(limb([(*EB, 0.036), (*EB.lerp(WR, 0.35), 0.037), (*WR, 0.026, 0.022)]), 0.014)
    f.add(
        limb([(*SH, 0.066), (*SH.lerp(EB, 0.40), 0.068), (*SH.lerp(EB, 0.74), 0.074)]), 0.010
    )  # bare forearm, a wide short sleeve
if B_:
    f.add(ell(SH + V((0.006, 0, -0.030)), (0.068, 0.072, 0.072)), 0.02)
    f.add(ring(EB.lerp(WR, 0.90), 0.040, 0.010, V((0, 0, 1)).rotation_difference(HD).to_matrix()), 0.004)  # puffed shoulder, cuff
af = f
f = a_
f.mirror()
cX = lambda z: np.interp(z, (WR.z, EB.z, SH.z), (WR.x, EB.x, SH.x))
cY = lambda z: np.interp(z, (WR.z, EB.z, SH.z), (WR.y, EB.y, SH.y))


def folds(x, y, z, arm=0.0):
    ax = np.abs(x)
    sg = np.sign(x) * 0.8
    a = np.arctan2(y - cY(z), ax - cX(z))
    t = np.arctan2(y, x)
    sl = (
        0.0085
        * (0.18 + bell(z, 1.115, 0.06) + 0.6 * bell(z, 1.26, 0.04))
        * (0.5 + 0.5 * np.cos(a + 1.2 + 3 * np.sin(z * 19)))
        * np.sin((z + 0.5 * y) * 2 * np.pi / 0.054 + 1.7 * np.sin(a + sg) + 1.3 * np.sin(z * 31))
        * (1 if not C_ else (z > 1.17) * 1.0)
    )
    if A_:
        low = 0.0085 * (0.25 + bell(z, 0.47, 0.09) + 0.9 * bell(z, 0.30, 0.05) + 0.6 * bell(z, 0.80, 0.05)) * np.sin(
            (z + 0.30 * y + 0.35 * ax + 0.02 * sg) * 2 * np.pi / 0.070 + 1.2 * np.sin(z * 37 + sg)
        ) * (z > 0.21) + 0.0060 * np.sin((z + 0.4 * ax + 0.02 * np.sin(t * 3)) * 2 * np.pi / 0.085 + sg) * bell(z, 1.09, 0.07)
    elif B_:
        low = 0.0105 * np.sin(t * 17 + 1.4 * np.sin(t * 3 + SEED) + z * 2) * sstep(1.00, 0.62, z) * (z > 0.42) + 0.0040 * np.sin(
            (z + 0.3 * ax) * 2 * np.pi / 0.06
        ) * bell(z, 1.12, 0.06)
    else:
        low = 0.0100 * np.sin(t * 9 + 1.6 * np.sin(t * 2 + SEED) + z * 3) * sstep(1.10, 0.60, z) * (z > 0.44) + 0.0060 * np.sin(
            (z - 0.8 * x) * 2 * np.pi / 0.12 + 1
        ) * bell(z, 1.12, 0.16)
    return -(sl * arm + low * (1 - arm))


af.disp(lambda x, y, z: folds(x, y, z, 1.0))
if not A_:  # a stiff skirt, hollow under the hem
    f.disp(folds)
    z = f.grid()[2]
    f.D = np.where(z < 0.70, np.maximum(f.D, -(f.D + (0.017 if B_ else 0.023) + 0.05 * np.maximum(0, z - 0.60))), f.D).astype(F)
    f.cut(rbox((0, 0, 0.20), (0.5, 0.5, 0.235 if B_ else 0.265), 0.002), 0.004)
if not A_:
    f.add(
        limb(
            [
                (0.080, 0.012, 0.60, 0.062, 0.070),
                (0.092, 0.000, 0.49, 0.050, 0.058),
                (0.096, 0.012, 0.37, 0.046, 0.056),
                (0.100, 0.024, 0.24, 0.038, 0.046),
                (0.102, 0.028, 0.12, 0.034, 0.042),
            ]
            if B_
            else [
                (0.080, 0.012, 0.66, 0.058, 0.066),
                (0.094, -0.004, 0.49, 0.046, 0.052),
                (0.097, 0.012, 0.37, 0.038, 0.050),
                (0.100, 0.024, 0.24, 0.030, 0.038),
                (0.102, 0.028, 0.12, 0.027, 0.034),
            ]
        ),
        0.012,
        True,
    )
if A_:
    f.add(limb([(0.102, 0.022, 0.19, 0.060, 0.070), (0.103, 0.026, 0.10, 0.056, 0.072)]), 0.010, True)
    f.add(
        limb(
            [
                (0.104, 0.056, 0.060, 0.052, 0.052),
                (0.108, -0.03, 0.064, 0.052, 0.054),
                (0.113, -0.128, 0.048, 0.056, 0.044),
                (0.113, -0.172, 0.043, 0.047, 0.036),
            ],
            n=4,
        ),
        0.02,
        True,
    )
    f.add(rbox((0.108, -0.050, 0.012), (0.058, 0.160, 0.012), 0.010), 0.004, True)
if B_:
    f.add(
        limb(
            [
                (0.103, 0.050, 0.050, 0.040, 0.042),
                (0.107, -0.03, 0.052, 0.040, 0.042),
                (0.112, -0.120, 0.036, 0.044, 0.030),
                (0.113, -0.160, 0.032, 0.034, 0.026),
            ],
            n=4,
        ),
        0.02,
        True,
    )
if C_:
    f.add(
        limb(
            [
                (0.102, 0.046, 0.034, 0.030, 0.032),
                (0.106, -0.020, 0.046, 0.033, 0.034),
                (0.112, -0.100, 0.026, 0.042, 0.020),
                (0.114, -0.130, 0.020, 0.044, 0.016),
            ],
            n=4,
        ),
        0.018,
        True,
    )
    f.add(
        limb([(0.102, 0.028, 0.150, 0.028, 0.035), (0.102, 0.030, 0.090, 0.029, 0.037), (0.103, 0.024, 0.045, 0.030, 0.040)]),
        0.012,
        True,
    )
    for i in range(5):
        x = 0.088 + 0.0165 * i
        f.add(
            limb(
                [
                    (x, -0.112 + 0.010 * i, 0.018, 0.0110 - 0.0012 * i),
                    (x + 0.002 * i, -0.166 + 0.016 * i + 0.010 * (i == 0), 0.013, 0.0105 - 0.0014 * i),
                ]
            ),
            0.005,
            True,
        )
if A_:
    f.disp(folds)


def yf(x, z, back=False):  # where the surface is
    c = f.D[int(round((x - f.lo[0]) / f.v)), :, int(round((z - f.lo[2]) / f.v))]
    i = np.nonzero(c < 0)[0]
    n = int(i[-1] if back else i[0])
    m = n + 1 if back else n - 1
    return float(f.ax[1][n] + (f.ax[1][m] - f.ax[1][n]) * c[n] / (c[n] - c[m]))


if A_:
    f.cut(ring((0, 0.008, 1.022), 0.168, 0.005, None, 1.0, 0.755), 0.010)
    for z0, z1, w in ((1.03, 1.255, 0.088),):
        f.add(
            limb([(0, yf(0, z) + 0.002 - 0.003, z, w, 0.010) for z in np.linspace(z0, z1, 6)], side=(1, 0, 0), n=3), 0.001
        )  # the bib
    f.add(rbox((0, yf(0, 1.16) - 0.006, 1.155), (0.056, 0.010, 0.046), 0.005, (3, 0, 0)), 0.002)
    f.cut(rbox((0, yf(0, 1.202) - 0.006, 1.197), (0.050, 0.008, 0.0035), 0.002), 0.002)
    for i, x in enumerate((-0.022, -0.006)):
        f.add(
            limb([(x, yf(x, 1.16) - 0.002, 1.17, 0.0050), (x * 1.05, yf(x, 1.19) - 0.006, 1.235 - 0.012 * i, 0.0046)]), 0.001
        )  # pencils
    for s in (1, -1):
        P = [
            (s * 0.070, yf(s * 0.070, 1.245) - 0.003, 1.245),
            (s * 0.078, yf(s * 0.078, 1.33) - 0.004, 1.33),
            (s * 0.076, yf(s * 0.076, 1.40) - 0.002, 1.405),
            (s * 0.066, 0.030, 1.462),
            (s * 0.050, yf(s * 0.050, 1.38, True) + 0.004, 1.38),
            (s * 0.020, yf(s * 0.020, 1.25, True) + 0.004, 1.25),
            (s * 0.004, yf(0, 1.12, True) + 0.004, 1.12),
        ]
        f.add(limb([(*p, 0.018, 0.0055) for p in P], side=(1, 0, 0), n=5), 0.002)
        f.add(rbox((s * 0.071, yf(s * 0.071, 1.252) - 0.003, 1.252), (0.021, 0.006, 0.014), 0.003), 0.001)
    f.add(ring((0, 0.008, 0.985), 0.176, 0.013, None, 1.0, 0.770), 0.003)
    f.add(ring((0, 0.008, 0.972), 0.176, 0.012, None, 1.0, 0.770), 0.003)  # tool belt
    f.add(rbox((0.192, -0.010, 0.905), (0.030, 0.062, 0.072), 0.012, (0, -4, 0)), 0.003)
    f.add(rbox((-0.190, 0.020, 0.915), (0.028, 0.050, 0.058), 0.010, (0, 4, 0)), 0.003)
    for y, L, r_ in ((-0.045, 0.060, 0.010), (-0.018, 0.085, 0.0075), (0.012, 0.050, 0.012), (0.036, 0.095, 0.007)):
        f.add(limb([(0.196, y, 0.955, r_), (0.200, y + 0.006, 0.965 + L, r_ * 0.9)]), 0.002)
    f.add(limb([(-0.212, 0.030, 0.960, 0.009), (-0.222, 0.034, 0.84, 0.009), (-0.224, 0.034, 0.68, 0.0085)]), 0.002)
    f.add(rbox((-0.225, 0.034, 0.665), (0.013, 0.050, 0.017), 0.005), 0.003)  # a hammer in its loop
if B_:
    f.add(limb([(0, 0.010, 1.085, 0.118, 0.094), (0, 0.010, 1.045, 0.122, 0.098)]), 0.002)
    f.add(
        limb(
            [(0, yf(0, z) - 0.001, z, 0.060 + 0.014 * (1.32 - z) / 0.2, 0.008) for z in np.linspace(1.10, 1.315, 5)],
            side=(1, 0, 0),
            n=3,
        ),
        0.002,
    )
    f.add(
        limb(
            [
                (0, yf(0, z) + 0.004, z, w, 0.014)
                for z, w in ((1.04, 0.086), (0.94, 0.118), (0.80, 0.150), (0.66, 0.168), (0.52, 0.176))
            ],
            side=(1, 0, 0),
            n=3,
        ),
        0.004,
    )  # apron
    for s in (1, -1):
        f.add(
            limb(
                [
                    (*p, 0.016, 0.0055)
                    for p in (
                        (s * 0.058, yf(s * 0.058, 1.30) - 0.002, 1.30),
                        (s * 0.068, yf(s * 0.068, 1.38) - 0.002, 1.385),
                        (s * 0.060, 0.028, 1.440),
                        (s * 0.040, yf(s * 0.040, 1.32, True) + 0.003, 1.32),
                        (s * 0.004, yf(0, 1.10, True) + 0.003, 1.10),
                    )
                ],
                side=(1, 0, 0),
                n=5,
            ),
            0.002,
        )
        f.add(
            limb(
                [
                    (s * 0.006, -0.046, 1.452, 0.016, 0.0055),
                    (s * 0.036, -0.040, 1.440, 0.021, 0.006),
                    (s * 0.056, 0.008, 1.462, 0.020, 0.006),
                    (s * 0.030, 0.066, 1.476, 0.017, 0.0055),
                ],
                side=(s * 0.5, -0.35, -0.8),
                n=4,
            ),
            0.002,
        )
        f.add(
            limb(
                [
                    (s * 0.010, 0.130, 1.06, 0.024, 0.010),
                    (s * 0.052, 0.150, 1.03, 0.030, 0.012),
                    (s * 0.034, 0.160, 0.90, 0.026, 0.008),
                    (s * 0.040, 0.186, 0.78, 0.022, 0.007),
                ],
                side=(1, 0, 0),
            ),
            0.004,
        )
    f.add(limb([(0.046, yf(0.046, 1.255) - 0.002, 1.262, 0.004), (0.046, yf(0.046, 1.235) - 0.004, 1.235, 0.004)]), 0.001)
    f.add(ell((0.046, yf(0.046, 1.222) - 0.004, 1.220), (0.0135, 0.0055, 0.0135)), 0.001)  # the watch she counted by
if C_:
    f.add(ring((0, 0.012, 1.442), 0.072, 0.009, (14, 0, 0), 1.05, 0.86), 0.006)
    f.cut(limb([(0.02, yf(0.02, z, True) + 0.002, z, 0.0035) for z in (0.55, 0.75, 0.95, 1.15, 1.35)]), 0.006)
    for z in (1.33, 1.12):
        f.add(
            limb(
                [
                    (0.022, yf(0.022, z, True) + 0.003, z, 0.006),
                    (0.040, yf(0.03, z, True) + 0.012, z - 0.02, 0.005),
                    (0.036, yf(0.03, z - 0.07, True) + 0.008, z - 0.075, 0.004),
                ]
            ),
            0.002,
        )
        f.add(ell((0.022, yf(0.022, z, True) + 0.004, z), (0.012, 0.007, 0.009)), 0.002)
    for u in (0.80, 0.86):
        f.add(
            ring(EB.lerp(WR, u), 0.031, 0.0042, V((0, 0, 1)).rotation_difference(HD).to_matrix()), 0.002
        )  # the band with her number
f.disp(
    lambda x, y, z: -0.0030 * rough(x, y, z, 1.0, SEED)
    - 0.0016 * rough(x, y, z, 2.3, SEED + 2)
    + 0.0062 * sstep(0.62, 0.80, rough(x * 0.5, y * 0.5, z * 0.42, 0.62, SEED + 5))
)
af.disp(
    lambda x, y, z: -0.0030 * rough(x, y, z, 1.0, SEED)
    - 0.0016 * rough(x, y, z, 2.3, SEED + 2)
    + 0.0062 * sstep(0.62, 0.80, rough(x * 0.5, y * 0.5, z * 0.42, 0.62, SEED + 5))
)  # clumps; places where the crust has fallen off
f.disp(lambda x, y, z: np.maximum(0.004 - z, 0) * 4)
body = f.mesh("body", [(lambda P: P[:, 2] < 0.24, 800 if A_ else 900), (lambda P: P[:, 2] > 0.94, 2500), (None, 1700)])
arm = af.mesh("arm_l", 950)
# ---------------------------------------------------------------- hands, a little too stiff
hs, J, FR = hand(
    WR,
    HD,
    (0, -0.5, 1),
    L=0.184 * (1 if A_ else 0.95),
    palm=0.098 * (1 if A_ else 0.95),
    width=0.086 if A_ else 0.074,
    flen=(0.40, 0.44, 0.41, 0.32),
    r=0.0100 if A_ else 0.0082 if B_ else 0.0078,
    bony=0.10 if A_ else 0.15 if B_ else 0.55,
    curl=9,
    splay=(5, 1, -3, -9),
    thick=1.05 if A_ else 0.9,
)
h = Field(WR + V((-0.13, -0.24, -0.20)), WR + V((0.13, 0.12, 0.13)), 0.0026)
h.add(hs[-3:], 0.010)
h.add([s for i, s in enumerate(hs[:-3]) if i % 2], 0.008)
h.add([s for i, s in enumerate(hs[:-3]) if not i % 2], 0.003)
e = WR - HD * 0.05
h.add(limb([(*WR, 0.027, 0.023), (*e, 0.030, 0.026)], side=(0, -0.5, 1), n=3), 0.010)
h.disp(lambda x, y, z: -0.0011 * rough(x, y, z, 2.6, SEED))
hl = h.mesh("hand_l", 900)
# ---------------------------------------------------------------- head: a crust in plates, and what is inside it
hd = H.face(2500 if A_ else 2350, A_, None)
NC = lambda x, y, z: -0.0011 * rough(x, y, z, 3.1, SEED) - 0.0005 * rough(x, y, z, 7.3, SEED + 3)
P = points(hd.o)
N = normals_of(hd.o)
d_ = np.array([NC(*p) for p in P]) * np.where((np.abs(P[:, 0]) < 0.03) & (P[:, 1] < -0.08), 0.5, 1.0)
P2 = P - N * d_[:, None]
if B_:
    run = (
        sstep(0.0105, 0.003, np.abs(np.abs(P[:, 0]) - 0.031 - 0.003 * np.sin(P[:, 2] * 160)))
        * sstep(-0.085, -0.075, P[:, 2])
        * sstep(0.004, -0.012, P[:, 2])
        * (P[:, 1] < -0.055)
    )
    P2 = P2 + N * (0.0030 * run)[:, None]  # the plaster ran out of her eyes
hd.o.data.vertices.foreach_set("co", P2.astype(F).ravel())
cull(hd.o, lambda c: c.z < -0.147 or (c.z > 0.055 and c.y > -0.02 and A_))
GR, DU, DK, HO = lin("86847E"), lin("B9B6AE"), lin("4C4A46"), lin("5E564B")


def plaster(P, N, soft=1.0):
    x, y, z = P.T
    n = rough(x, y, z, 1.4, SEED)
    c = np.repeat(GR[None], len(P), 0)
    c = blend(c, DU, 0.85 * sstep(0.15, 0.95, N[:, 2]) + 0.22 * sstep(0.1, 1.0, n))
    c = blend(c, DK, 0.60 * sstep(0.0, -0.85, N[:, 2]) + 0.30 * sstep(0.2, 1.1, -n))
    return c


def body_c(P, N):
    x, y, z = P.T
    c = plaster(P, N)
    hole = sstep(0.62, 0.78, rough(x * 0.5, y * 0.5, z * 0.42, 0.62, SEED + 5))
    cloth = lin("4C5866") if A_ else lin("6E7680") if B_ else lin("6C7268")
    c = blend(c, cloth, 0.78 * hole)  # where the crust is off, the cloth that was under it
    c = blend(c, HO, 0.45 * sstep(0.24, 0.02, z))
    streak = sstep(0.80, 1.0, np.sin(x * 90 + 2 * np.sin(z * 9)) * np.sin(y * 80 + 1.5 * np.sin(z * 7))) * (N[:, 2] < 0.4)
    return blend(c, DK, 0.35 * streak)


tintx(body, body_c)
tintx(arm, body_c)
tintx(hl, plaster)
hr = mirrored(hl.o, "hand_r")
arm_r = mirrored(arm.o, "arm_r")
hdT = tree(hd.o)
tintx(
    hd.o,
    lambda P, N: blend(
        plaster(P + 7, N),
        DK,
        0.55 * np.exp(-(((np.abs(P[:, 0]) - 0.031) / 0.017) ** 2 + ((P[:, 2] + 0.001) / 0.011) ** 2)) * (P[:, 1] < -0.05),
    ),
)
SN = ["jaw", "sh_chin", "sh_brow_l", "sh_brow_r", "sh_eye_l", "sh_eye_r", "sh_nose", "sh_cheek_l", "sh_cheek_r", "sh_lip", "head"]
SEEDS = np.array(
    [
        (0.030, 0.060),
        (-0.026, 0.052),
        (0.037, 0.004),
        (-0.036, -0.001),
        (0.003, -0.010),
        (0.047, -0.044),
        (-0.045, -0.040),
        (0.004, -0.054),
    ]
) + np.random.RandomState(int(SEED * 10)).uniform(-0.005, 0.005, (8, 2))


def cell(C):
    x, y, z = C.T
    j = 0.0030 * np.sin(z * 410 + x * 150) + 0.0022 * np.sin(z * 870 - x * 530)
    k = 0.0030 * np.sin(x * 390 + z * 120) + 0.0022 * np.sin(x * 910 + z * 330)
    ax = np.abs(x)
    mouth = np.where(
        ax < 0.0245, -0.0640 - 0.0012 * (ax / 0.02) ** 2, -0.0652 + 0.34 * (ax - 0.0245) + k * sstep(0.0245, 0.034, ax)
    )
    I = 2 + np.argmin(np.stack([np.hypot(x + j - a, z + k - b) for a, b in SEEDS], 1), 1)
    front = (y + j * 1.5 < -0.034) & (z + k < 0.083)
    I = np.where(front, I, 10)
    jw = (z < mouth) & (y + j < -0.006) & (z > -0.128 - 0.45 * (y + 0.08))
    I = np.where(jw, 0, I)
    I = np.where(jw & (np.hypot(x + 0.012 + j, z + 0.104 + k) < 0.021), 1, I)
    return I


base_pts = hd.o
plates = shards(hd.o, cell, SN, {"": 0.0062, "head": 0})
core = Field((-0.095, -0.115, -0.15), (0.095, 0.115, 0.125), 0.0020)
core.add(ell((0, 0.014, 0.038), (0.0640, 0.0820, 0.0660)))
core.add(ell((0, -0.026, -0.020), (0.0500, 0.0470, 0.0720)), 0.02)
core.cut(ell((0, -0.070, -0.074), (0.030, 0.042, 0.024)), 0.010)
core.add(ell((0, -0.040, 0.030), (0.050, 0.038, 0.034)), 0.02)
core.cut(ell((0.0310, -0.0900, 0.0005), (0.0150, 0.0135, 0.0110)), 0.008, both=True)
core.add(limb([(0, 0.022, -0.10, 0.042), (0, 0.030, -0.15, 0.044)]), 0.02)
for s_ in (1, -1):
    core.add(ell((0.0315 * s_, -0.0715, 0), (0.0138,) * 3), 0.004)
    al = H.almond(0.0315, 0.0046, 0.0036, 0.0128, -0.0010)
    core.cut(al if s_ > 0 else mir(al), 0.0008)  # a shrunken face in there, dark, with open eyes
core.disp(lambda x, y, z: -0.0008 * np.sin(z * 620 + 3 * np.sin(x * 90)) * (y < -0.03))
core = core.mesh(
    "core", [(lambda P: (P[:, 1] < -0.050) & (np.abs(P[:, 0]) < 0.050) & (np.abs(P[:, 2]) < 0.018), 520), (None, 520)]
).normals()
core.tint(
    lambda P, N: blend(
        np.repeat(lin("0E0C0B")[None], len(P), 0),
        lin("2A2420"),
        0.8 * np.exp(-(((np.abs(P[:, 0]) - 0.031) / 0.020) ** 2 + (P[:, 2] / 0.016) ** 2)) * (P[:, 1] < -0.05),
    ),
    "skin",
)
eyes = [H.eyeball(1, "7F8B90"), H.eyeball(-1, "7F8B90")]
[o.data.transform(Matrix.Translation((0, 0.0020, 0))) for o in eyes]
TE = []
for s, z0, n in ((1, -0.0600, 8), (-1, -0.0705, 8)):  # teeth, seen when the jaw breaks away
    vs, fs = [], []
    for i in range(n):
        a = (i - (n - 1) / 2) * 0.17
        c = V((0.0245 * math.sin(a) * 1.05, -0.0600 - 0.0245 * math.cos(a) + 0.003, z0))
        w = 0.0021
        t = V((math.cos(a), math.sin(a), 0))
        u = V((-t.y, t.x, 0))
        q0 = len(vs)
        L = 0.0085 - 0.0012 * (i % 2)
        vs += [
            tuple(c + t * w * gx + u * 0.0022 * gy - V((0, 0, s * L * k - s * 0.001)) * (1))
            for k in (0, 1)
            for gx, gy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        fs += [(q0 + a_, q0 + (a_ + 1) % 4, q0 + 4 + (a_ + 1) % 4, q0 + 4 + a_) for a_ in range(4)] + [
            (q0 + 4, q0 + 5, q0 + 6, q0 + 7),
            (q0 + 3, q0 + 2, q0 + 1, q0),
        ]
    o = outward(mesh("teeth", vs, fs, "walker", False))
    set_tint(o, np.repeat(lin("8F897A")[None], len(vs), 0), "matte", True)
    TE.append(o)
# what sits on the head
top = []
if A_:
    k = Field((-0.14, -0.20, -0.02), (0.14, 0.17, 0.17), 0.0036)
    k.add(ell((0, 0.008, 0.042), (0.0980, 0.1170, 0.1040)))
    k.cut(rbox((0, 0, -0.02), (0.3, 0.3, 0.058), 0.002), 0.002)
    k.cut(ell((0, 0.010, 0.030), (0.0900, 0.1090, 0.0920)), 0.002)
    k.add(ring((0, 0.008, 0.042), 0.1000, 0.0062, (-3, 0, 0), 1.0, 1.17), 0.004)
    k.add(
        limb(
            [(0, -0.100, 0.046, 0.062, 0.0062), (0, -0.126, 0.046, 0.050, 0.0050), (0, -0.138, 0.045, 0.034, 0.0045)],
            side=(1, 0, 0),
        ),
        0.006,
    )
    for x in (0, 0.030, -0.030):
        k.add(
            limb(
                [
                    (x, -0.088 + abs(x) * 0.6, 0.092, 0.0062),
                    (x, -0.050, 0.1300 - abs(x) * 0.30, 0.0068),
                    (x, 0.010, 0.1460 - abs(x) * 0.34, 0.0070),
                    (x, 0.070, 0.1290 - abs(x) * 0.30, 0.0068),
                    (x, 0.108 - abs(x) * 0.5, 0.085, 0.0060),
                ],
                n=4,
            ),
            0.004,
        )
    k.cut(ell((0.075, -0.055, 0.125), (0.030, 0.030, 0.022), (0, 40, 0)), 0.003)
    k.disp(lambda x, y, z: -0.0011 * rough(x, y, z, 2.2, SEED))
    k = k.mesh("helmet", 1100)
    tintx(k, lambda P, N: blend(plaster(P + 3, N), lin("A07A2C"), 0.75 * sstep(0.35, 0.7, rough(*(P * 0.8).T, 0.8, 2.2))))
    k.o.data.transform(Matrix.Translation((0, 0.006, 0.012)) @ Matrix.Rotation(math.radians(-9), 4, "X"))
    top.append((k.o, "head"))
if not A_:
    k = Field((-0.13, -0.14, -0.09), (0.13, 0.20, 0.19), 0.0036)
    k.add(ell((0, 0.016, 0.044), (0.0820, 0.1010, 0.0860)) if B_ else ell((0, 0.015, 0.042), (0.0752, 0.0940, 0.0785)))
    k.cut(ell((0, -0.092, -0.012), (0.0640, 0.070, 0.078)), 0.010)
    k.cut(rbox((0, -0.05, -0.10), (0.2, 0.10, 0.075), 0.01), 0.01)
    k.disp(
        lambda x, y, z: 0.0016 * B_ * np.sin(np.arctan2(x, 0.04 + np.abs(y - 0.02)) * 24 + z * 40)
        - 0.0010 * rough(x, y, z, 2.2, SEED)
    )
    k = k.mesh("hair", 420)
    tintx(k, lambda P, N: blend(plaster(P + 3, N), DK, np.full(len(P), 0.35)))
    top.append((k.o, "head"))
if B_:
    k = Field((-0.18, -0.12, -0.16), (0.18, 0.21, 0.22), 0.0038)
    k.add(
        limb(
            [(0, 0.066, 0.100, 0.070, 0.030), (0, 0.010, 0.128, 0.078, 0.034), (0, -0.036, 0.140, 0.082, 0.020)], side=(1, 0, 0)
        ),
        0.006,
    )
    k.add(
        limb(
            [
                (-0.092, -0.020, 0.088, 0.034, 0.0052),
                (-0.060, -0.052, 0.124, 0.040, 0.0055),
                (0, -0.066, 0.136, 0.044, 0.0055),
                (0.060, -0.052, 0.124, 0.040, 0.0055),
                (0.092, -0.020, 0.088, 0.034, 0.0052),
            ],
            side=(0, 0.20, 1),
            n=5,
        ),
        0.003,
    )
    k.add(
        limb(
            [
                (0, 0.040, 0.150, 0.070, 0.0085),
                (0, 0.098, 0.118, 0.086, 0.0085),
                (0, 0.134, 0.050, 0.098, 0.0085),
                (0, 0.146, -0.040, 0.110, 0.0085),
                (0, 0.160, -0.125, 0.122, 0.0080),
            ],
            side=(1, 0, 0),
            n=5,
        ),
        0.010,
    )  # the veil, down to the shoulders
    for s in (1, -1):
        k.add(
            limb(
                [
                    (s * 0.080, 0.020, 0.118, 0.030, 0.0080),
                    (s * 0.098, 0.070, 0.060, 0.042, 0.0085),
                    (s * 0.108, 0.100, -0.030, 0.046, 0.0085),
                    (s * 0.118, 0.116, -0.112, 0.044, 0.0080),
                ],
                side=(0, 1, 0.35),
                n=4,
            ),
            0.010,
        )
    k.disp(lambda x, y, z: -0.0036 * np.sin(x * 105 + 5 * z) * sstep(0.10, -0.02, z) * (y > 0.03) * (0.5 + 0.5 * np.sin(y * 40)))
    k.disp(lambda x, y, z: -0.0009 * rough(x, y, z, 2.4, SEED))
    k = k.mesh("cap", 1200)
    tintx(k, lambda P, N: blend(plaster(P + 3, N), DU, np.full(len(P), 0.35)))
    top.append((k.o, "head"))
if C_:
    BD = []

    def tight(z, tl, lift, w):
        """A loop round the head, taut: it follows the head where that bulges and bridges the hollows."""
        n = 72
        q = []
        for j in range(n):
            a = 2 * math.pi * j / n
            d = V((math.sin(a), -math.cos(a), 0))
            rr = []
            for dz in (-w * 0.8, 0, w * 0.8):
                zz = z + dz + math.tan(math.radians(tl)) * 0.075 * math.sin(a) + lift * (1 - math.cos(a)) * 0.5
                h_ = hdT.ray_cast(V((0, 0.010, zz)) + d * 0.3, -d)
                rr.append((V((h_[0].x, h_[0].y - 0.010, 0))).length if h_[0] else 0.03)
            q.append((zz, max(rr)))
        out = []
        for j in range(0, n + 1, 3):
            a = 2 * math.pi * j / n
            r_ = max(q[(j + i) % n][1] * math.cos(2 * math.pi * i / n) for i in range(-7, 8))
            d = V((math.sin(a), -math.cos(a), 0))
            out.append(V((0, 0.010, q[j % n][0])) + d * (r_ + 0.0022))
        return out

    for i, (z, tl, lift, r_) in enumerate(
        (
            (0.002, 3, -0.004, 0.0185),
            (0.020, -9, 0.006, 0.013),
            (-0.014, 10, 0.000, 0.0125),
            (0.034, 14, 0.014, 0.012),
            (0.040, -13, 0.020, 0.012),
        )
    ):
        vs = tight(z, tl, lift, r_)
        n = len(vs) - 1
        vs = [p + V((p.x, p.y - 0.010, 0)).normalized() * 0.0013 * i for p in vs]
        v = []
        fs = []
        for j, p in enumerate(vs):
            u = V((p.x, p.y - 0.010, 0)).normalized()
            w = r_ * (1 + 0.10 * math.sin(j * 1.7 + i))
            for a, b in ((-0.0010, -1), (0.0024, -0.92), (0.0036, 0), (0.0024, 0.92), (-0.0010, 1)):
                v.append(
                    tuple(p + u * (a - 0.0115 * max(0, b) * (i > 2) + 0.0008 * math.sin(j * 2.1 + b * 2 + i)) + V((0, 0, b * w)))
                )
        fs = [(j * 5 + m, (j + 1) * 5 + m, (j + 1) * 5 + m + 1, j * 5 + m + 1) for j in range(n) for m in range(4)]
        o = outward(mesh("band", v, fs, "walker", True), (0, 0.01, z))
        BD.append(o)
    k = Strands()
    k.add(
        [(0.060, 0.055, 0.004), (0.072, 0.078, -0.020), (0.070, 0.092, -0.070), (0.076, 0.088, -0.125)],
        0.010,
        0.20,
        4,
        tip=0.5,
        side=(0, 1, 0),
    )
    k.add([(0.052, 0.062, 0.002), (0.058, 0.092, -0.030), (0.052, 0.108, -0.085)], 0.009, 0.20, 4, tip=0.5, side=(1, 0, 0))
    o = k.mesh("ends")
    BD.append(o)
    o = join(BD, "bandage")
    tintx(
        o,
        lambda P, N: blend(
            blend(plaster(P + 3, N), DU, np.full(len(P), 0.30)),
            lin("4A3A30"),
            0.55 * np.exp(-(((np.abs(P[:, 0]) - 0.031) / 0.012) ** 2 + ((P[:, 2] + 0.004) / 0.014) ** 2)) * (P[:, 1] < 0),
        ),
    )
    band = o
for o in plates + [core.o] + eyes + TE + [t[0] for t in top] + ([band] if C_ else []):
    o.data.transform(Matrix.Translation(E0))
# ---------------------------------------------------------------- skeleton
r = Rig(NAME + "_rig")
r.bone("root", None, (0, 0, 0), (0, 0.3, 0), False).bone("hips", "root", (0, 0.010, 0.930), (0, 0.010, 1.03)).bone(
    "spine", "hips", (0, 0.010, 1.03), (0, 0.008, 1.17)
).bone("chest", "spine", (0, 0.008, 1.17), (0, 0.026, 1.41)).bone("neck", "chest", (0, 0.026, 1.41), (0, 0.004, 1.515)).bone(
    "head", "neck", (0, 0.004, 1.515), (0, 0.004, 1.72)
)
r.bone("jaw", "head", E0 + V((0, -0.004, -0.034)), E0 + V((0, -0.080, -0.104)))
for b, (x, z) in zip(SN[2:10], SEEDS):
    p = E0 + V((x, -0.078 + abs(x) * 0.55, z))
    r.bone(b, "head", p, p + V((0, -0.03, 0)), up=(0, 0, 1))
p = E0 + V((-0.012, -0.078, -0.104))
r.bone("sh_chin", "jaw", p, p + V((0, -0.03, 0)), up=(0, 0, 1))
NCH = 6
for s, m in (("l", 1), ("r", -1)):
    p = E0 + V((0.0315 * m, -0.0735, 0))
    r.bone("eye_" + s, "head", p, p + V((0, -0.03, 0)), up=(0, 0, 1))
CH = [
    E0 + V(v)
    for v in (
        (0.02, -0.02, 0.03),
        (-0.02, -0.02, 0.02),
        (0.0, -0.01, 0.05),
        (0.03, 0.0, 0.0),
        (-0.03, 0.0, 0.03),
        (0, 0.02, 0.02),
    )
]
for i, p in enumerate(CH):
    r.bone(f"chip{i}", "root", p, p + V((0, -0.03, 0)), up=(0, 0, 1))
if C_:
    p = E0 + V((0, -0.085, 0.004))
    r.bone("band", "head", p, p + V((0, -0.03, 0)), up=(0, 0, 1))
for s, m in (("l", V), ("r", mx)):
    r.bone("thigh_" + s, "hips", m(HIP), m(KNEE), up=(0, -1, 0)).bone(
        "shin_" + s, "thigh_" + s, m(KNEE), m(ANK), up=(0, -1, 0)
    ).bone("foot_" + s, "shin_" + s, m(ANK), m(BALL), up=(0, 0, 1)).bone("toe_" + s, "foot_" + s, m(BALL), m(TOE), up=(0, 0, 1))
    r.bone("clavicle_" + s, "chest", m((0.03, 0.02, 1.39)), m(SH)).bone(
        "upperarm_" + s, "clavicle_" + s, m(SH), m(EB), up=(0, -1, 0)
    ).bone("forearm_" + s, "upperarm_" + s, m(EB), m(WR), up=(0, -1, 0))
    hand_bones(r, J, WR, FR, s, "forearm_" + s, s == "r")
r.build()
r.heel = 0.070
r.HF = FR
r.elbow = V((0.3, 1, -0.55))
LEG = ["thigh_l", "shin_l", "foot_l", "toe_l", "thigh_r", "shin_r", "foot_r", "toe_r"]
BB = ["hips", "spine", "chest", "neck", "clavicle_l", "clavicle_r"]


def skirt(names, A, P):
    """Below the hips a skirt goes with both legs by where it lies; the calves inside it follow the shins."""
    if A_:
        return names, A
    x, y, z = P.T
    edge = np.interp(z, (0.40, 0.75, 1.0), (0.245, 0.215, 0.15) if B_ else (0.172, 0.160, 0.135))
    rr = np.hypot(x, (y - 0.012) * (1.12 if B_ else 1.28))
    out = sstep(0.80, 0.90, rr / edge) * (z > (0.435 if B_ else 0.468)) * (z < 1.02) if True else 0
    B = A * (1 - out)[:, None]
    hip = sstep(0.55, 1.0, z) * 0.55 + 0.25
    l = sstep(-0.10, 0.10, x)
    for b, w in (("hips", hip), ("thigh_l", (1 - hip) * l), ("thigh_r", (1 - hip) * (1 - l))):
        B[:, names.index(b)] += out * w
    return names, B


body.bind(
    r, BB + LEG, it=14, rad={"chest": 0.075, "spine": 0.07, "hips": 0.09, "clavicle_l": 0.02, "clavicle_r": 0.02}, post=skirt
)
arm.bind(r, ["clavicle_l", "upperarm_l", "forearm_l"], it=10)
hl.bind(r, ["forearm_l", "hand_l"] + [x + str(k) + "_l" for x in FING + ("thumb",) for k in (1, 2, 3)], it=8)
for a_, b_ in ((hl.o, hr), (arm.o, arm_r)):
    b_.vertex_groups.clear()
    W = {}
    for i, w in enumerate(bone_weights(a_)):
        for b, x in w.items():
            W.setdefault(b[:-2] + "_r", np.zeros(len(b_.data.vertices)))[i] = x
    groups(b_, W)
stick = lambda o, b: groups(o, {b: 1.0})


def neck_w(o):
    Q = points(o) - np.array(E0)
    k = sstep(-0.105, -0.140, Q[:, 2]) * sstep(-0.075, -0.045, Q[:, 1])
    o.vertex_groups.clear()
    groups(o, {"head": 1 - k, "neck": k})


for o in plates:
    if o.name.startswith("plate_head"):
        neck_w(o)
neck_w(core.o)
for o, b in list(zip(eyes, ("eye_l", "eye_r"))) + list(zip(TE, ("head", "jaw"))) + top:
    stick(o, b)
if C_:
    stick(band, "band")
chips = []
rnd = np.random.RandomState(int(SEED * 7))
for i, p in enumerate(CH):
    n = 5
    s = rnd.uniform(0.008, 0.017)
    a0 = rnd.uniform(0, 6)
    q = [
        p
        + V(
            (
                s * rnd.uniform(0.6, 1.2) * math.cos(a0 + 2 * math.pi * j / n),
                h_,
                s * rnd.uniform(0.6, 1.2) * math.sin(a0 + 2 * math.pi * j / n),
            )
        )
        for h_ in (-0.0028, 0.0028)
        for j in range(n)
    ]
    o = outward(
        mesh(
            f"chip{i}",
            q,
            [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))],
            "walker",
            False,
        )
    )
    tintx(o, np.repeat(GR[None], 2 * n, 0))
    stick(o, f"chip{i}")
    chips.append(o)
# ---------------------------------------------------------------- cracks
ck = Cracks([body.o, arm.o, arm_r], int(SEED * 3))
Zz = V((0, 0, 1))
for s in (1, -1):
    for a in np.linspace(0, 5.2, 5):
        e = V((EB.x * s, EB.y, EB.z)) + V((math.cos(a), math.sin(a), 0.1)) * 0.05
        ck.add(e, V((0, 0, 1)).cross(V((math.cos(a), math.sin(a), 0))), 0.10, 0.0020)  # round the elbows
    if A_ or C_:
        for a in np.linspace(0.4, 5.4, 4):
            ck.add(
                V((KNEE.x * s, KNEE.y, KNEE.z + 0.02 * math.sin(a * 3))) + V((math.cos(a), math.sin(a), 0)) * 0.07,
                V((-math.sin(a), math.cos(a), 0.2)),
                0.12,
                0.0022,
            )
    ck.add((SH.x * s * 0.9, -0.06, 1.42), (s * 0.3, 0, -1), 0.22, 0.0026)
    ck.add((s * 0.05, -0.08, 1.44), (s * 0.5, 0, -1), 0.20, 0.0024)
for a in np.linspace(0.2, 6.0, 6):
    ck.add((0.17 * math.cos(a), 0.13 * math.sin(a), 1.05), (-math.sin(a), math.cos(a), 0.15), 0.16, 0.0022)
ck.scatter(34, (0.08, 0.28), (0.0012, 0.0026), along=lambda p: (rnd.normal(0, 0.5), rnd.normal(0, 0.5), rnd.choice((-1, 1))))
cb = ck.mesh("cracks")
bpy.context.view_layer.update()
kp = [o for o in plates]
ch_ = Cracks(kp + [t[0] for t in top], int(SEED * 5))
Fp = lambda x, z: E0 + V((x, -0.10, z))
for x, z, dx, dz, L in (
    (-0.045, 0.075, 0.6, -1, 0.06),
    (0.050, 0.070, -0.5, -1, 0.05),
    (0.030, 0.012, 0.3, -1, 0.05),
    (-0.034, 0.010, -0.2, -1, 0.06),
    (0.010, -0.050, -0.2, -1, 0.04),
    (-0.030, -0.072, 0.4, -1, 0.05),
    (0.036, -0.080, -0.4, -1, 0.04),
    (0, 0.070, 0.1, -1, 0.05),
    (0.055, -0.020, 0.2, -1, 0.06),
    (-0.058, -0.030, 0, -1, 0.06),
):
    ch_.add(Fp(x, z), (dx, 0, dz), L, 0.0011, 0.0075, 0.5, 0.3, 0.0007)
if top:
    ch_.scatter(9, (0.06, 0.16), (0.0012, 0.0022), ok=lambda p: p[2] > E0.z + 0.06)
hl_ = Cracks([hl.o], 5)
hl_.scatter(8, (0.03, 0.07), (0.0007, 0.0012), step=0.007, off=0.0006)
hr_ = Cracks([hr], 9)
hr_.scatter(8, (0.03, 0.07), (0.0007, 0.0012), step=0.007, off=0.0006)
CR = [cb, ch_.mesh("cracks_head"), hl_.mesh("cracks_l"), hr_.mesh("cracks_r")]
for o in (
    [body.o, arm.o, arm_r, hl.o, hr, core.o] + plates + eyes + TE + [t[0] for t in top] + ([band] if C_ else []) + chips + CR
):
    r.attach(o)
FC = E0 + V((0, -0.085, -0.02))
e_ = marker("at_face", FC, parent=r.o)
e_.parent_type = "BONE"
e_.parent_bone = "head"
bpy.context.view_layer.update()
e_.matrix_world = Matrix.Translation(FC)
bpy.context.view_layer.update()


# ---------------------------------------------------------------- poses
def feet(p, l=(0, 0, 0, 0), r_=(0, 0, 0, 0)):
    """(x, y, z, pitch) for each foot."""
    for s, m, v in (("l", 1, l), ("r", -1, r_)):
        plant(p, s, x=v[0] * m, y=v[1], z=v[2], pitch=v[3], toe=0 if v[3] <= 0 else None, yaw=m * (5 if s == "l" else 9))


def face(p, jaw=0.0, open_=0.0, eye=0.0, look=(0, 0), sh=0.0):
    """open_: how far the plates have come off; eye: how far those before the eyes are gone."""
    p.r("jaw", x=jaw)
    for i, (b, (x, z)) in enumerate(zip(SN[2:10], SEEDS)):
        e = eye * 0.74 if "eye" in b else open_ * (0.22 if "brow" in b else 0.50)
        d = V((x * 1.1, 0, z * 0.8))
        d.y = -0.55 * (0.05)
        k = 0.9 if "nose" in b else 1.2 if "eye" in b else 1.0
        p.move(
            b,
            x=(d.x * 0.34 * e + 0.0004 * sh * math.sin(i * 3)) * k,
            y=-(0.010 + 0.010 * ("eye" in b)) * e,
            z=(d.z * 0.30 + (0.006 if "brow" in b else 0.013 if "eye" in b else -0.006)) * e * k + 0.0006 * sh * math.sin(i * 5),
        )
        s = 1 if x > 0 else -1
        p.r(
            b,
            x=(34 if "eye" in b else 9 * math.sin(i * 2.1)) * e * (1 if "eye" in b else 1),
            y=(9 * math.sin(i * 1.7 + 1) - (s * 16 if "eye" in b else 0)) * e,
            z=s * (26 if "cheek" in b or "brow" in b else 30 if "eye" in b else 6) * e,
        )
    p.move("sh_chin", x=-0.004 * open_, y=-0.008 * open_, z=-0.010 * open_).r("sh_chin", x=-16 * open_, y=12 * open_)
    for s in "lr":
        p.r("eye_" + s, x=look[1], z=look[0])
    if C_:
        p.move("band", y=-0.006 * open_, z=0.034 * open_).r("band", x=-13 * open_, y=7 * open_)
    return p


def grip(p, s, c=20, sp=0.0, th=None, w=0.0):
    fingers(p, s, c, sp, th, 1.2, 0.8, wave=lambda i: w * math.sin(i * 2.3 + (0 if s == "l" else 2)))


def chipsrest(p):
    return p


def p0():
    """Standing, the face in both hands."""
    p = Pose(r)
    b = dict(a=(5, 6, 6, 10, 12), b=(2, 3, 6, 12, 16), c=(9, 11, 9, 6, 6))[K]
    p.move("hips", y=0.02 if not C_ else 0.035, z=-0.012 - 0.02 * C_).r("hips", x=b[0]).r("spine", x=b[1]).r(
        "chest", x=b[2], y=2 * C_
    ).r("neck", x=b[3]).r("head", x=b[4], y=dict(a=0, b=-7, c=9)[K])
    feet(p, (0, 0.02, 0, 0), (-0.01, -0.02, 0, 0))
    H3, _ = p.X("head")
    w = lambda v: p.at("head", E0 + V(v))
    for s, m in (("l", 1), ("r", -1)):
        p.r("clavicle_" + s, z=-m * 8, y=-m * 6)
    for s, m in (("l", 1), ("r", -1)):
        p.hand_to(
            s,
            w((m * 0.058, -0.122 - 0.012 * (s == "r"), -0.120)),
            (m * 0.55, -0.5, -1),
            H3 @ V((-m * 0.24, 0.13, 1)),
            H3 @ V((-m * 0.16, 1, -0.10)),
        )
        grip(p, s, 9, -1.5, 14, 3)
    return face(p)


def p1():
    """One step has been made; the head is up."""
    p = Pose(r)
    p.move("hips", y=-0.07, z=-0.045).r("hips", x=3, z=-6, y=2 * C_).r("spine", x=2 + 4 * C_, z=3).r(
        "chest", x=2 + 5 * C_, z=5
    ).r("neck", x=1).r("head", x=-6 - 8 * C_, y=dict(a=3, b=-4, c=12)[K])
    feet(p, (0.01, -0.24, 0, 0), (0, 0.14, 0.0, -26))
    for s, m, t in (("l", 1, 1), ("r", -1, -1)):
        p.r("clavicle_" + s, z=-m * 2)
        p.hand_to(
            s,
            (m * (0.200 + 0.02 * A_), -0.20 - 0.05 * t * m, 1.06 + (0.13 if s == "r" else 0.0)),
            (m * 0.6, 1, -0.4),
            (-m * 0.10, -1, -0.15 + 0.7 * (s == "r")),
            (-m, 0.1, -0.55 * (s == "l") + 0.2),
        )
        grip(p, s, 20, 2, 12, 6)
    return face(p)


def p2():
    """The arms come up."""
    p = Pose(r)
    p.move("hips", y=-0.06, z=-0.030).r("hips", x=6, z=5).r("spine", x=4 + 4 * C_, z=-2).r("chest", x=4 + 4 * C_, z=-4).r(
        "neck", x=-2
    ).r("head", x=-10 - 6 * C_, y=dict(a=-5, b=6, c=-12)[K])
    feet(p, (0, 0.10, 0, -14), (0.01, -0.20, 0, 0))
    for s, m in (("l", 1), ("r", -1)):
        p.r("clavicle_" + s, z=-m * 8)
        p.hand_to(
            s,
            (m * (0.215 if s == "l" else 0.17), -0.42 - 0.05 * (s == "r"), 1.20 + 0.10 * (s == "r") - 0.10 * C_ * (s == "l")),
            (m * 1, 0.6, -0.5),
            (-m * 0.10, -1, 0.22),
            (-m * 0.45, -0.1, -1),
        )
        grip(p, s, 15, 4, 10, 6)
    return face(p, 2)


def p3():
    """Both arms out, the mouth open."""
    p = Pose(r)
    p.move("hips", y=-0.09, z=-0.035).r("hips", x=6, z=-3).r("spine", x=5 + 3 * C_).r("chest", x=5 + 3 * C_, z=3).r(
        "neck", x=-6
    ).r("head", x=-23 - 6 * C_, y=dict(a=4, b=-9, c=14)[K])
    feet(p, (0.01, -0.26, 0, 0), (0, 0.16, 0, -28))
    for s, m in (("l", 1), ("r", -1)):
        p.r("clavicle_" + s, z=-m * 14, y=-m * 4)
        p.hand_to(
            s,
            (m * (0.155 + 0.02 * A_), -0.50 + 0.05 * (s == "r"), 1.40 + 0.05 * (s == "l") - 0.05 * C_ * (s == "r")),
            (m * 1, 0.5, -0.8),
            (-m * 0.05, -1, 0.32),
            (-m * 0.55, -0.25, -1),
        )
        grip(p, s, 24, 6, 14, 7)
    return face(p, 15, 0.10, 0)


def p4(u=0.9, sh=0.0):
    """Face to face with her, the hands at her throat."""
    p = Pose(r)
    j = dict(a=0, b=-6, c=9)[K]
    p.r("hips", x=8, z=-2).r("spine", x=5).r("chest", x=5 + 0.5 * sh, z=2).r("neck", x=-4).r(
        "head", x=-25 + 0.7 * sh, y=j + 0.9 * sh * math.sin(u * 70)
    )
    p.T["hips"] = V((0, 0, 0))
    d = (EYE_ + V((0, 0.262, -0.030))) - p.at("head", FC)
    d.z = min(-0.02, max(-0.09, d.z))
    p.T["hips"] = d
    feet(p, (0.01, d.y - 0.12, 0, 0), (0, d.y + 0.24, 0, -30))
    for s, m in (("l", 1), ("r", -1)):
        p.r("clavicle_" + s, z=-m * 10, y=-m * 4)
        p.hand_to(
            s,
            EYE_ + V((m * 0.112, 0.190 + (0.02 if s == "l" else 0), -0.182 - (0.014 if s == "r" else 0))),
            (m * 1, 0.35, -0.75),
            (-m * 0.20, -1, 0.30),
            (-m * 0.85, -0.35, -0.30),
        )
        grip(p, s, 26, 4, 24, 5)
    return face(p, 30 + 1.5 * sh, 1.0, 1.0, (0, -3), sh)


def fall(p, u):
    for i, c in enumerate(CH):  # crumbs of the crust fall to the floor
        t = u - 0.24 - 0.055 * i
        b = f"chip{i}"
        if t <= 0:
            p.T[b] = p.at("head", c) - c
            continue
        h0 = p.at("head", E0 + V((0.05 * math.sin(i * 2.4), -0.095, -0.02 + 0.06 * math.cos(i * 1.9))))
        z = max(0.006, h0.z + 0.25 * t - 4.9 * t * t)
        q = V((h0.x + 0.35 * math.sin(i * 2.4) * t, h0.y - 0.20 * t, z))
        p.T[b] = q - c
        p.r(b, x=(500 + 90 * i) * t if z > 0.006 else 90, y=300 * t if z > 0.006 else 20 * i)
    return p


P3, P4 = p3(), p4()


def take(u):
    """A jolt, a grinding stop, then all at once: the plates burst, the jaw drops, the eyes find her."""
    a = keys([(0, 0), (0.10, 0.16), (0.20, 0.19), (0.46, 0.97), (0.9, 1)], u)
    sh = math.sin(u * 113) * ease((u - 0.38) / 0.1)
    p = P3.mix(p4(u, sh), a)
    rise = math.sin(math.pi * min(1, max(0, (u - 0.16) / 0.40)))
    [p.r("upperarm_" + s, x=-3 * rise) for s in "lr"]
    e = ease((u - 0.30) / 0.22)
    o = keys([(0, 0.10), (0.14, 0.22), (0.26, 0.26), (0.52, 0.92), (0.9, 1.0)], u)
    [p.Q.pop(b, None) for b in SN[:-1] + ["band"]]
    face(
        p,
        keys([(0, 15), (0.16, 11), (0.30, 13), (0.50, 33), (0.9, 30)], u) + 1.2 * sh,
        o,
        e,
        (9 * math.sin(u * 31) * (u < 0.52) * e, -3),
        sh,
    )
    return fall(p, u)


for n, fn in (("p0", p0), ("p1", p1), ("p2", p2), ("p3", p3)):
    q = fall(fn(), 0)
    r.action(n, [q, q])
q = take(0.9)
r.action("p4", [q, q])
r.action("take", [take(i / 30) for i in range(28)])
r.rest()
c_ = (0, 0, 0.90)
shots = [
    ("p0", (0.9, -3.0, 1.35), c_, "p0", 0, 50),
    ("p3", (1.6, -2.6, 1.4), c_, "p3", 0, 50),
    ("back", (-1.2, 2.9, 1.5), c_, "p1", 0, 50),
]
single(r, NAME)
finish(NAME, budget=20000, samples=32, look=c_, dist=3.3, clips=True, shots=shots, views=())
