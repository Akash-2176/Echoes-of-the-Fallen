import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _people import *

# Dr. Elias Vorne, 71: small and thin, a high bald forehead with white hair combed back over the ears, sharp nose, sunken cheeks, thin lips; grey cardigan, white shirt, dark tie.
start()
K = dict(base="CBA594", rose="BB7E70", lip="A0726A", bag="91757A", cold="BBA49A", spot="A27A66")


def make_head(E0):
    hd, p, bare = head(
        5200,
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
        hollow=1.0,
        temple=0.9,
        jowl=0.0,
        jawk=0.74,
        brow=1.0,
        browz=0.0005,
        nose=((0.0855, 0.0130, 0.0056), (0.0955, 0.0000, 0.0054), (0.1040, -0.0140, 0.0056), (0.1100, -0.0290, 0.0058)),
        ball=(0.1115, -0.0350, 0.0072, 0.0072),
        wing=(0.0098, 0.0060),
        mw=0.0235,
        lu=0.72,
        ll=0.80,
        droop=0.0010,
        fold=1.25,
        lines=1.1,
        crow=0.35,
        bags=1.25,
        hood=1.15,
        up=0.0044,
        lo=0.0042,
        ear=1.15,
        flare=24,
        neck=0.0455,
        cords=0.9,
        adam=1.2,
    )
    skew(
        hd,
        lambda P: np.stack(
            [
                -0.0010 * np.exp(-(((P[:, 2] + 0.03) / 0.016) ** 2)) * (P[:, 1] < -0.09),
                0 * P[:, 0],
                0.0014 * np.tanh(P[:, 0] / 0.02) * np.exp(-(((P[:, 2] - 0.022) / 0.012) ** 2)) * (P[:, 1] < -0.05),
            ],
            1,
        ),
    )
    hd.tint(lambda P, N: skin_c(P, N, p, K, 0.75, 1.0, 12, stubble=0.10, stub="A8A29C"), "skin")

    def line(x, y, z):  # bald to behind the crown; hair begins at the temples and goes round
        ax = np.abs(x)
        top = np.minimum(y - 0.012 + 0.6 * np.maximum(ax - 0.030, 0), 0.02)
        side = np.minimum(np.minimum(y + 0.022 - 0.30 * np.maximum(0.03 - z, 0), np.where(y < 0.012, z + 0.026, 1)), 0.02)
        a = np.where(z > 0.055 + 0 * x, np.maximum(top, np.minimum(y + 0.014, ax - 0.046)), side)
        return np.minimum(a, np.where(y > 0.012, z + 0.070 - 0.25 * np.maximum(0.06 - y, 0), 1))

    def thick(x, y, z):
        l = line(x, y, z)
        t = (0.0055 + 0.0030 * bend_(z, 0.01, 0.05) * (y > 0.0) + 0.0015 * sstep(0.05, 0.10, z)) * sstep(
            -0.002, 0.020, l
        ) - 0.004 * sstep(0.004, -0.004, l)
        ear = (np.abs(x) > 0.058) & (y > -0.012) & (y < 0.030) & (z < 0.012)
        ph = np.where(z > 0.07, x, z * 0.9 + 0.35 * y)
        g = (
            np.sin(ph * 2 * np.pi / 0.0095 + 1.8 * np.sin(x * 60 + y * 45)) * 0.0009
            + np.sin(ph * 2 * np.pi / 0.0036 + 2 * np.sin(y * 60)) * 0.0004
        )
        return t + g * (t > 0) - 0.010 * ear

    h = hair_shell(bare, thick, "hair", 950, line)
    G0, G1 = lin("A8A6A3"), lin("DEDCD8")

    def hc(P, N):
        x, y, z = P.T
        ph = np.where(z > 0.07, x, z * 0.9 + 0.35 * y)
        return blend(
            np.repeat(G0[None], len(P), 0),
            G1,
            0.60 + 0.30 * np.sin(ph * 2 * np.pi / 0.012 + x * 40) + 0.25 * noise((x, y, z), 60, 3),
        )

    h.tint(hc, "matte")
    T = tree(h.o)
    TH = tree(hd.o)
    r = np.random.RandomState(9)
    q = Tufts()
    out = lambda c: c - V((0, 0.014, 0.03))
    for i in range(22):  # a few long thin hairs over the bald top
        j = r.uniform(-1, 1, 5)
        x = -0.046 + 0.092 * i / 21
        q.add(
            comb(
                TH,
                (x + 0.002 * j[0], -0.040 + 0.012 * j[1] + 0.25 * abs(x), 0.13),
                lambda c: (0, 1, 0.0),
                0.078 + 0.012 * j[2],
                5,
                0.0008,
                0.0014,
            ),
            0.0020 + 0.0007 * j[3],
            G1 * (0.92 + 0.1 * j[4]),
            3,
            0.30,
            out,
            tip=G1 * 0.95,
        )
    for sg in (1, -1):
        for i in range(8):
            j = r.uniform(-1, 1, 5)
            t = i / 7
            q.add(
                comb(
                    T,
                    (sg * 0.078, -0.020 + 0.030 * t * 0 + 0.004 * j[0], 0.052 - 0.058 * t),
                    lambda c: (0, 1, -0.45),
                    0.058 + 0.010 * j[1],
                    5,
                    0.0000,
                    0.0010,
                ),
                0.0062,
                blend(G0[None], G1, np.array([0.75 + 0.25 * j[2]]))[0],
                3,
                0.30,
                out,
                prof=lambda t: min(1, t * 3 + 0.05) * (1 - t**3),
            )  # swept back over the ears
        for i in range(0):
            j = r.uniform(-1, 1, 5)
            q.add(
                comb(T, (sg * (0.010 + 0.011 * i), 0.10, -0.040), lambda c: (sg * 0.15, 0.1, -1), 0.034, 4, 0.0002, 0.0060),
                0.0042,
                G1 * (0.86 + 0.14 * j[2]),
                3,
                0.35,
                out,
            )  # a little too long in the neck
        for i in range(5):
            j = r.uniform(-1, 1, 5)
            q.add(
                comb(
                    TH,
                    (sg * 0.066, -0.022 + 0.012 * i / 4, -0.004 - 0.012 * r.rand()),
                    lambda c: (0, 0.25, -1),
                    0.014,
                    3,
                    0.0004,
                    0.0006,
                ),
                0.0024,
                G1 * (0.85 + 0.1 * j[2]),
                3,
                0.4,
                out,
            )
    hq = soften(q.obj("locks"), h)
    bl = brows(hd, "A9A5A0", "E2DFDA", n=22, wd=0.0014, L=0.0150, worry=0.0010, bush=1.3, seed=7)
    la = lashes(p, "6A5A52")
    ey = eyes("76858C")
    for q_ in ey + bl + la + [hq]:
        q_.data.transform(Matrix.Translation(E0))
    hd.shift(E0)
    h.shift(E0)
    return NS(hd=hd, p=p, hair=h, locks=hq, must=None, brow=bl, lash=la, eye=ey)


bend_ = lambda z, at, w: np.exp(-(((z - at) / w) ** 2))
if os.environ.get("BUST"):
    make_head(V((0, 0, 1.2)))
    bust("vorne")
    sys.exit()
E0 = V((0, -0.060, 1.128))
h = make_head(E0)
q = lambda x, y, z: (x, y - 0.045, z)
J = dict(
    hip=q(0.080, 0.075, 0.525),
    knee=q(0.098, -0.305, 0.488),
    ank=q(0.092, -0.268, 0.080),
    ball=q(0.106, -0.390, 0.028),
    toe=q(0.112, -0.458, 0.028),
    sh=q(0.158, 0.068, 0.915),
    eb=q(0.222, 0.092, 0.665),
    wr=q(0.118, -0.105, 0.622),
    hd=(-0.42, -0.88, -0.20),
    hw=(-0.90, 0.42, 0),
    c0=q(0, 0, 0),
    c1=q(0, 0, 0),
    spine=[q(0, 0.085, 0.53), q(0, 0.108, 0.66), q(0, 0.112, 0.78), q(0, 0.066, 0.965), q(0, 0.032, 1.052)],
)
trunk = [
    (*q(0, 0.084, 0.51), 0.148, 0.112),
    (*q(0, 0.092, 0.60), 0.138, 0.110),
    (*q(0, 0.100, 0.69), 0.130, 0.102),
    (*q(0, 0.104, 0.79), 0.134, 0.098),
    (*q(0, 0.092, 0.88), 0.146, 0.092),
    (*q(0, 0.074, 0.945), 0.104, 0.074),
    (*q(0, 0.064, 0.990), 0.068, 0.060),
]
bnd = lambda P: (np.abs(P[:, 0]) < 0.10) * (P[:, 1] < 0)


def tie_c(P, N):
    c = np.repeat(lin("38343A")[None], len(P), 0)
    return blend(c, lin("5B4A4E"), 0.8 * (np.sin((P[:, 2] + P[:, 0] * 0.8) * 2 * np.pi / 0.030) > 0.55))


c = NS(
    J=J,
    p=h.p,
    k=0.92,
    leg=0.84,
    shoe=0.92,
    lace=True,
    trunk=trunk,
    belly=None,
    arm=0.80,
    hem=0.490,
    hr=0,
    hs=1.0,
    wz=0.63,
    v=(0.745, 0.930),
    vw=0.044,
    shawl=False,
    pocket=(0.092, 0.615),
    nb=5,
    patch=False,
    tie=True,
    ct=-14,
    ck=0.002,
    hl=0.178,
    hr_=0.0076,
    bony=0.75,
    spots=1.6,
    veins=0.45,
    skin=K,
    button="4A4742",
    n_leg=1600,
    n_shoe=800,
    n_card=[(lambda P: (np.abs(P[:, 0]) < 0.13) & (P[:, 1] < 0.06) & (P[:, 2] > 0.70), 1150), (None, 2150)],
    n_shirt=680,
    splay=(0, 0, 0, 1),
    n_hand=950,
    card_c=cloth_c("5E636A", "3A3E45", "82868B", 0.45, 0.35, 11),
    leg_c=cloth_c("54504A", "33302D", "726D64", 0.4, 0.3, 12),
    sock_c=lambda P, N: np.repeat(lin("2E3036")[None], len(P), 0),
    shirt_c=cloth_c("CBC9C0", "95938C", "DAD8D0", 0.3, 0.2, 14),
    tie_c=tie_c,
    patch_c=None,
    shoe_c=lambda P, N: blend(
        cloth_c("2A2320", "191513", "51453C", 0.3, 0.5, 16, 50)(P, N), lin("141210"), 0.95 * (P[:, 2] < 0.0165)
    ),
)
r = sitter("vorne", E0, c)
put_head(r, h, E0)
# ------------------------------------------------------------------ movement
WR0, FR = V(J["wr"]), r.HF
# in his lap the left hand lies on the right one
LAP = {
    "r": (V((-0.098, -0.180, 0.634)), V((0.80, -0.58, -0.10)), V((0.10, 0.02, -1))),
    "l": (V((0.090, -0.188, 0.662)), V((-0.84, -0.50, -0.10)), V((-0.10, 0.04, -1))),
}


def hands(p, l=None, r_=None):
    for s, o in (("l", l), ("r", r_)):
        w, d, n = o or LAP[s]
        m = 1 if s == "l" else -1
        p.hand_to(s, w, V((r.elbow.x * m, r.elbow.y, r.elbow.z)), d, n)


fin = lambda p: half(p, r.HALF)


def base(t, n=2, up=0.0):
    p = Pose(r)
    b = S1(t, n)
    w = S1(t, 1, 0.15)
    tr = 0.22 * math.sin(t * 2 * math.pi * 31) * max(0, S1(t, 1, 0.6)) ** 2
    p.r("hips", x=0.3 * b).r("spine", x=2 + 0.5 * b, y=0.4 * w).r("chest", x=5 - 1.1 * b - 2 * up, y=0.3 * w)
    [p.r("clavicle_" + s, y=-m * (1.2 * b + 0.4)) for s, m in (("l", 1), ("r", -1))]
    p.r("neck", x=8 - 9 * up + 0.5 * b, y=1.0).r("head", x=3 - 11 * up + 0.3 * b + tr, y=2.5 + 1.2 * w, z=1.2 * w)
    return p


def sit(t):  # he waits: looks at his hands, then ahead, as if he were listening; one finger beats a slow time on the other hand
    p = base(t)
    g = loop_spline([(0, 0), (0.20, 0), (0.34, 3), (0.50, 6), (0.62, 5), (0.74, 0), (0.90, -2)], t)
    d = loop_spline([(0, -9), (0.20, -9), (0.30, 3), (0.60, 4), (0.70, -8), (0.90, -10)], t)
    p.r("head", x=-0.55 * (d + 9), z=g * 0.7)
    eyes_(p, g * 0.9, d * 0.8, shut(t, (0.25, 0.28, 0.66, 0.93), 0.020), 0.06)
    mimic(
        p,
        0.3 + 0.3 * S1(t, 2, 0.1),
        -0.05 + 0.20 * max(0, S1(t, 1, -0.25)),
        0.02 * d + 0.15,
        0.30,
        0.45 * max(0, S1(t, 1, 0.1)) ** 2,
    )
    hands(p)
    tap = max(0, S1(t, 5)) ** 4 * max(0, S1(t, 1, -0.2))
    fingers(p, "l", 7, 0, 1.0, (-9 * tap, 0, 0, 0))
    fingers(p, "r", 9)
    return fin(p)


def talk(t):
    p = base(t, 1, 0.55)
    j, v = speech(t, 0.85, 0.02)
    n = S1(t, 2, 0.15)
    p.r("head", x=1.6 * n + 0.9 * S1(t, 5), y=1.2 * S1(t, 1, 0.2), z=2.8 * S1(t, 2, 0.3))
    eyes_(
        p,
        2.0 * S1(t, 1, 0.4) + 0.9 * (1 if S1(t, 3, 0.1) > 0 else -1),
        3 + 1.5 * S1(t, 2, 0.3),
        shut(t, (0.14, 0.49, 0.78), 0.026),
        0.05,
    )
    mimic(
        p, 0.3 + 5.2 * j, 0.10 + 0.18 * v, 0.20 + 0.50 * max(0, S1(t, 2, 0.2)), 0.30 - 0.25 * S1(t, 1), max(0, -v) * 0.8, one=0.10
    )
    k = ease(max(0, S1(t, 1, -0.06)) * 1.5)
    w0, d0, n0 = LAP["l"]
    w1, d1, n1 = V((0.120, -0.290, 0.765)), V((-0.35, -0.90, 0.30)), V((-0.86, 0.22, -0.30))
    hands(p, (w0.lerp(w1, k) + V((0, 0, 0.010 * k * S1(t, 4))), d0.lerp(d1, k), n0.lerp(n1, k)))
    fingers(p, "l", 7 + 4 * k, 1.2 * k, 1 - 0.5 * k)
    fingers(p, "r", 9)
    return fin(p)


air = base(0.0, 1)
hands(
    air,
    (V((0.20, -0.33, 0.82)), V((0.1, -1, 0.1)), V((-1, 0, -0.1))),
    (V((-0.20, -0.33, 0.82)), V((-0.1, -1, 0.1)), V((1, 0, -0.1))),
)
fingers(air, "l", -4, 1)
fingers(air, "r", -4, 1)
airy(r, fin(air))
N = 180
r.action("sit", [sit(i / N) for i in range(N + 1)])
N = 120
r.action("talk", [talk(i / N) for i in range(N + 1)])
r.rest()
FT = (0, -0.13, 1.105)
shots = [
    ("sit", (1.1, -2.2, 1.25), (0, -0.10, 0.60), "sit", 0, 45),
    ("side", (2.5, -0.15, 0.95), (0, -0.10, 0.60), "sit", 70, 45),
    ("back", (-1.3, 2.1, 1.3), (0, 0, 0.62), "sit", 0, 45),
    ("two", (0.1, -1.6, 1.45), (0, -0.05, 0.90), "talk", 36, 40),
    ("face", (0.10, -0.95, 1.12), FT, "sit", 80, 75),
    ("face34", (0.62, -0.74, 1.12), FT, "talk", 34, 75),
    ("hands", (0.05, -0.90, 1.15), (0, -0.22, 0.62), "sit", 0, 55),
    ("faceside", (0.95, -0.15, 1.10), FT, "sit", 80, 75),
]
if os.environ.get("SHOTS"):
    shots = [q for q in shots if q[0] in os.environ["SHOTS"].split(",")]
finish("vorne", budget=18500, samples=32, look=(0, -0.1, 0.65), dist=2.4, clips=True, shots=shots, views=())
