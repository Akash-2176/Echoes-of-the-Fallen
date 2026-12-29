"""Human head, hat and hair for tess and frozen_man. Local space: z = 0 on the eye line, y = 0 through the ears, face towards -Y."""

from _kit import *

EYE = V((0.0315, -0.0735, 0))
ER = 0.0122


def almond(x0=0.0315, up=0.0050, lo=0.0040, half=0.0142, tilt=0.0008):
    """Opening between the lids: distance to an eye-shaped slot, front only."""

    def f(x, y, z):
        u = (x - x0) / half
        c = np.maximum(1 - u * u, 0)
        zu = up * c**0.62 * (1 - 0.10 * u) + tilt * u
        zl = -lo * c**0.72 * (1 + 0.12 * u) + tilt * u
        d = np.maximum(np.maximum(z - zu, zl - z) * 0.85, (np.abs(u) - 1) * half * 0.6)
        return np.maximum(d, y - (EYE.y - 0.0035))

    return f, np.array([x0 - half, -0.12, -0.012]), np.array([x0 + half, EYE.y, 0.012])


def face(tri, male=False, up=0.0050, bags=1.0):
    f = Field((0, -0.128, -0.150), (0.092, 0.112, 0.128), 0.00125)
    A = lambda *a, k=0.012: f.add(a[0], k)
    m = 1 if male else 0
    A(ell((0, 0.014, 0.040), (0.0735, 0.0920, 0.0760)))
    A(ell((0, -0.030, -0.022), (0.0635 if male else 0.0580, 0.0600, 0.0830)), k=0.03)
    A(ell((0, -0.044, 0.040), (0.0560, 0.0455, 0.0440)), k=0.03)
    A(
        limb(
            [
                (0.0600, 0.000, -0.030, 0.0130),
                (0.0585, -0.016, -0.073, 0.0125),
                (0.0370, -0.058, -0.1035, 0.0120),
                (0.010, -0.0785, -0.1150, 0.0125),
            ]
            if male
            else [
                (0.0570, 0.000, -0.030, 0.0120),
                (0.0490, -0.014, -0.066, 0.0110),
                (0.0265, -0.054, -0.0945, 0.0095),
                (0.007, -0.0735, -0.1060, 0.0100),
            ]
        ),
        k=0.026,
    )
    A(
        ell((0, -0.0830, -0.1075), (0.0195, 0.0125, 0.0125)) if male else ell((0, -0.0790, -0.1000), (0.0125, 0.0125, 0.0115)),
        k=0.018,
    )  # chin
    A(ell((0.0400, -0.0620, -0.0290), (0.0190, 0.0185, 0.0170)), k=0.022)  # cheek bone
    A(ell((0, -0.0735, -0.0620), (0.0310, 0.0215, 0.0240) if male else (0.0270, 0.0205, 0.0235)), k=0.020)  # mouth barrel
    A(
        limb(
            [
                (0.004, -0.0865, 0.0165, 0.0060),
                (0.024, -0.0880, 0.0205, 0.0062 + 0.001 * m),
                (0.042, -0.0775, 0.0170, 0.0062),
                (0.055, -0.0560, 0.0060, 0.0070),
            ]
        ),
        k=0.018,
    )  # brow
    f.cut(ell((0.0305, -0.0960, 0.0005), (0.0165, 0.0125, 0.0120), (0, 0, 14)), 0.012)  # socket
    f.cut(ell((0.0150, -0.0935, -0.0040), (0.0050, 0.0080, 0.0110)), 0.010)  # inner corner
    A(
        limb(
            [
                (0, -0.0855, 0.0140, 0.0062),
                (0, -0.0915, 0.0000, 0.0058),
                (0, -0.0985, -0.0140, 0.0064),
                (0, -0.1070, -0.0280, 0.0075),
            ]
        ),
        k=0.012,
    )
    A(ell((0, -0.0870, -0.0260), (0.0080, 0.0140, 0.0150)), k=0.010)  # nose, and what joins it to the face
    A(ell((0, -0.1085, -0.0325), (0.0085, 0.0085, 0.0072)), k=0.006)
    A(ell((0.0100, -0.0975, -0.0362), (0.0063, 0.0088, 0.0062), (0, 0, 14)), k=0.0055)
    A(ell((0, -0.1015, -0.0400), (0.0032, 0.0080, 0.0030)), k=0.004)
    f.cut(ell((0.0055, -0.1025, -0.0412), (0.0030, 0.0050, 0.0030), (0, 0, 15)), 0.0022)
    A(ell(EYE, (0.0142,) * 3), k=0.0055)  # lids over the ball
    if bags:
        f.add(
            limb(
                [
                    (0.0180, -0.0862, -0.0072, (0.0018 if male else 0.0012) * bags),
                    (0.0310, -0.0885 - 0.0003 * (m - 1), -0.0112, (0.0026 if male else 0.0019) * bags),
                    (0.0430, -0.0820, -0.0078, (0.0018 if male else 0.0012) * bags),
                ]
            ),
            0.008 - 0.002 * m,
        )  # tired bags
    f.cut(
        limb([(0.0190, -0.0900, 0.0070, 0.0009), (0.0310, -0.0915, 0.0100, 0.0011), (0.0440, -0.0830, 0.0068, 0.0010)]), 0.0022
    )  # lid crease
    f.cut(
        limb(
            [
                (0.0170, -0.0885, -0.0110, 0.0008),
                (0.0300, -0.0905, -0.0158, 0.0010 if male else 0.0007),
                (0.0410, -0.0840, -0.0135, 0.0008 if male else 0.0005),
            ]
        ),
        0.0060 - 0.002 * m,
    )  # below the bags
    if up:
        f.cut(almond(up=up), 0.0008)
    else:
        f.cut(
            limb([(0.0180, -0.0900, -0.0028, 0.0007), (0.0315, -0.0905, -0.0058, 0.0008), (0.0450, -0.0835, -0.0030, 0.0007)]),
            0.0012,
        )  # closed
    f.cut(
        limb([(0.0165, -0.0960, -0.0345, 0.0010), (0.0225, -0.0905, -0.0450, 0.0012), (0.0270, -0.0835, -0.0590, 0.0010)]), 0.0060
    )  # fold beside the mouth
    f.cut(ell((0, -0.1010, -0.0495), (0.0030, 0.0050, 0.0060)), 0.004)  # philtrum
    # lips
    A(
        limb(
            [
                (0.0225, -0.0838, -0.0640, 0.0018),
                (0.0140, -0.0915, -0.0606, 0.0036),
                (0.0055, -0.0965, -0.0580, 0.0044),
                (0, -0.0968, -0.0590, 0.0042),
            ]
        ),
        k=0.0035,
    )
    A(limb([(0.0210, -0.0840, -0.0655, 0.0018), (0.0120, -0.0910, -0.0685, 0.0044), (0, -0.0945, -0.0697, 0.0054)]), k=0.0035)
    f.cut(ell((0, -0.0955, -0.0835), (0.0150, 0.0070, 0.0055)), 0.008)
    f.cut(
        limb(
            [
                (0.0236, -0.0850, -0.0654, 0.0009, 0.0009),
                (0.0140, -0.0935, -0.0640, 0.0007, 0.0040),
                (0.0050, -0.0970, -0.0632, 0.0006, 0.0060),
                (0, -0.0970, -0.0638, 0.0006, 0.0060),
            ],
            side=(0, 0, 1),
        ),
        0.0012,
    )
    A(limb([(0, 0.024, -0.100, 0.0500, 0.050), (0, 0.030, -0.155, 0.050, 0.050)]), k=0.03)  # neck
    if male:  # moustache and short beard mass
        A(limb([(0.026, -0.086, -0.066, 0.0050), (0.013, -0.0965, -0.0530, 0.0062), (0, -0.1000, -0.0500, 0.0060)]), k=0.004)
        A(
            limb([(0.0560, -0.022, -0.074, 0.0075), (0.0360, -0.0600, -0.1010, 0.0085), (0.010, -0.0800, -0.1130, 0.0095)]),
            k=0.012,
        )  # the clumps of the beard are laid on this by beard()
    f.mirror()
    front = lambda P: (P[:, 1] < -0.068) & (np.abs(P[:, 0]) < 0.050) & (P[:, 2] > -0.085) & (P[:, 2] < 0.024)
    s = f.mesh(
        "head",
        [(front, int(tri * 0.74)), (lambda P: (P[:, 1] < 0.0) & (P[:, 2] < 0.035), int(tri * 0.20)), (None, int(tri * 0.06))],
    ).normals()
    return s


def eyeball(sg, iris="5C6A5A"):
    """Rings around the view axis: pupil, iris, limbus, white."""
    n = 14
    vs = [(0, -ER * 1.03, 0)]
    fs = []
    mats = []
    A = [(0.0024, 0), (0.0056, 1), (0.0063, 2), (0.0098, 3), (0.0121, 3)]
    for q, _ in A:
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append((q * math.cos(a), -math.sqrt(max(ER * ER - q * q, 0)), q * math.sin(a)))
    for i in range(n):
        fs.append((0, 1 + i, 1 + (i + 1) % n))
        mats.append(0)
    for k in range(1, len(A)):
        for i in range(n):
            a, b = 1 + (k - 1) * n + i, 1 + (k - 1) * n + (i + 1) % n
            fs.append((a, a + n, b + n, b))
            mats.append(A[k][1])
    o = mesh("eye", vs, fs, "ink", True)
    me = o.data
    me.materials.clear()
    for nm, h in (("pupil", "08090A"), ("iris" + iris, iris), ("limbus", "2B312E"), ("sclera", "C9C5BF")):
        me.materials.append(mat(nm, h, "gloss"))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum((f_.normal.y for f_ in bm.faces)) > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("material_index", mats)
    me.transform(Matrix.Translation((EYE.x * sg, EYE.y, 0)) @ Matrix.Rotation(math.radians(sg * 3), 4, "Z"))
    return o


def strip(name, pts, rs, m, n=5, flat=0.5):
    """Tapered closed tube, elliptical (flat = thickness ratio), points outwards along -Y."""
    P = spline([(*p, q) for p, q in zip(pts, rs)], 3)
    vs = []
    fs = []
    K_ = len(P)
    for j in range(K_):
        c = V(P[j][:3])
        t = V(P[min(j + 1, K_ - 1)][:3]) - V(P[max(j - 1, 0)][:3])
        t.normalize()
        u = V((0, -1, 0))
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        q = max(P[j][3], 0.0002)
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append(tuple(c + w * q * math.cos(a) + u * q * flat * math.sin(a)))
    for j in range(K_ - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    fs += [tuple(range(n)), tuple((K_ - 1) * n + i for i in range(n))]
    o = mesh(name, vs, fs, m, True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def brows_lashes(up=0.0050, hair="brow_hair", worry=0.0030, thick=1.0, colours=("4A372C", "17100E")):
    o = []
    for sg in (1, -1):
        o.append(
            strip(
                "brow",
                [
                    (sg * 0.0135, -0.0935, 0.0165 + worry * 0.6),
                    (sg * 0.0240, -0.0950, 0.0212 + worry * 0.2),
                    (sg * 0.0370, -0.0890, 0.0222 - worry * 0.3),
                    (sg * 0.0475, -0.0765, 0.0160 - worry * 0.7),
                ],
                [0.0024 * thick, 0.0030 * thick, 0.0024 * thick, 0.0006],
                hair,
                5,
                0.55,
            )
        )
        pts = []
        for u in np.linspace(-0.97, 1.03, 6):
            c = max(1 - u * u, 0)
            x = EYE.x + u * 0.0142
            z = up * c**0.62 * (1 - 0.10 * u) + 0.0008 * u + 0.0004 if up else -0.0028 - 0.0030 * c
            y = EYE.y - math.sqrt(max(0.0144**2 - (x - EYE.x) ** 2 - z * z, 1e-9)) - 0.0002
            pts.append((sg * x, y, z))
        o.append(strip("lash", pts, [0.0005, 0.0008, 0.0010, 0.0011, 0.0012, 0.0005], "lash", 4, 1.0))
        for q, h, a in zip(o[-2:], colours, (0.30, 0)):
            n = len(q.data.vertices)
            set_tint(q, lin(h)[None] * (1 + a * np.sin(np.arange(n) * 2.4 + np.arange(n) // 5))[:, None], "matte")
    return o


def hat(ribs=24, rows=5, slouch=0.012, z0=0.034, tilt=-0.42):
    """Knitted cap: turned-up ribbed brim, soft crown leaning back."""
    n = ribs * 2
    vs = []
    prof = [
        (0.0790, 0.0975, 0),
        (0.0860, 0.1045, 0.001),
        (0.0885, 0.1070, 0.012),
        (0.0880, 0.1065, 0.026),
        (0.0850, 0.1035, 0.031),
        (0.0815, 0.1000, 0.0305),
    ]
    c = V((0, 0.013, 0))
    for rx, ry, h in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            k = 1 + (0.012 if i % 2 else -0.012) * (1 if h < 0.0305 else 0.4)
            y = ry * math.sin(a) * k
            vs.append(
                (rx * math.cos(a) * k, c.y + y, z0 + h + tilt * (y + 0.095) * (0.5 + 0.5 * min(1, max(0, (y + 0.095) / 0.10))))
            )
    top = [(1 - math.cos(math.pi / 2 * (1 - j / rows)), j / rows) for j in range(1, rows)]
    for j in range(1, rows):
        t = j / rows
        q = math.cos(math.pi / 2 * t) ** 0.72
        h = 0.031 + 0.066 * math.sin(math.pi / 2 * t)
        for i in range(n):
            a = 2 * math.pi * i / n
            k = 1 + (0.007 if i % 2 else -0.007) * (1 - t) + 0.012 * t * math.sin(a * 3 + 0.7)
            y = 0.1000 * math.sin(a) * q * k
            vs.append(
                (
                    0.0820 * math.cos(a) * q * k + 0.004 * t,
                    c.y + y + slouch * t * t * 1.5,
                    z0 + h + tilt * (y + 0.095) * (0.5 + 0.5 * min(1, max(0, (y + 0.095) / 0.10))) * (1 - t),
                )
            )
    R_ = len(prof) + rows - 1
    vs.append((0.004, c.y + slouch * 1.5, z0 + 0.0985 + tilt * 0.02))
    fs = [
        (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(R_ - 1) for i in range(n)
    ] + [((R_ - 1) * n + i, (R_ - 1) * n + (i + 1) % n, len(vs) - 1) for i in range(n)]
    o = mesh("hat", vs, fs, "fabric_wool", True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o, n, len(prof)


def hair(tri):
    """Shoulder length hair, flat locks from under the cap."""
    f = Field((-0.115, -0.118, -0.215), (0.115, 0.125, 0.06), 0.0019)
    rnd = np.random.RandomState(4)
    for sg in (1, -1):
        f.add(
            limb(
                [
                    (sg * 0.066, 0.020, 0.030, 0.020, 0.050),
                    (sg * 0.071, 0.022, -0.040, 0.019, 0.050),
                    (sg * 0.066, 0.024, -0.105, 0.018, 0.046),
                    (sg * 0.058, 0.020, -0.165, 0.016, 0.040),
                ],
                side=(1, 0, 0),
                n=3,
            ),
            0.004,
        )  # mass behind the cheek
        L_ = [
            (-0.046, 0.067, 0.010, 0.000),
            (-0.034, 0.072, 0.011, 0.002),
            (-0.018, 0.076, 0.012, -0.004),
            (0.004, 0.078, 0.013, 0.003),
            (0.030, 0.076, 0.013, -0.002),
            (0.056, 0.068, 0.013, 0.002),
        ]
        for i, (y, x, w, dx) in enumerate(L_):
            j = rnd.uniform(-1, 1, 6)
            e = -0.150 - 0.020 * j[0] - 0.012 * (i > 1)
            x *= sg
            f.add(
                limb(
                    [
                        (x, y, 0.040, 0.0045, w),
                        (x + sg * 0.004, y + 0.002 * j[1], -0.015, 0.0058, w),
                        (x + sg * (0.002 + dx), y - 0.004 + 0.004 * j[2], -0.070, 0.0060, w * 1.0),
                        (x - sg * 0.008 + 0.004 * j[3], y - 0.010 + 0.004 * j[4], -0.118, 0.0055, w * 0.85),
                        (x - sg * 0.012 + 0.005 * j[5], y - 0.020, e, 0.0018, 0.0030),
                    ],
                    side=(1, 0, 0),
                    n=3,
                ),
                0.0022,
            )
    f.add(
        limb(
            [
                (0, 0.088, 0.02, 0.060, 0.020),
                (0, 0.094, -0.05, 0.058, 0.020),
                (0, 0.088, -0.12, 0.052, 0.018),
                (0, 0.080, -0.180, 0.040, 0.012),
            ],
            side=(1, 0, 0),
            n=3,
        ),
        0.004,
    )
    for x0, x1, x2, y1, z2 in (
        (0.034, 0.041, 0.0530, -0.0900, -0.034),
        (0.046, 0.0545, 0.0610, -0.0755, -0.052),
        (-0.038, -0.047, -0.0575, -0.0850, -0.044),
        (-0.050, -0.0580, -0.0635, -0.0700, -0.066),
        (-0.022, -0.030, -0.0420, -0.0955, -0.004),
    ):
        f.add(
            limb(
                [
                    (x0, -0.080, 0.050, 0.0052, 0.0026),
                    (x1, y1, 0.020, 0.0042, 0.0026),
                    ((x1 + x2) / 2 + 0.002 * np.sign(x1), y1 + 0.006, (0.020 + z2) / 2, 0.0034, 0.0024),
                    (x2, y1 + 0.014, z2, 0.0008, 0.0008),
                ],
                side=(1, 0, 0),
                n=4,
            ),
            0.001,
        )
    return f.mesh("hair", tri).normals()


SK = dict(base=lin("CDA08A"), rose=lin("BE7568"), lip=lin("A0625A"), bag=lin("9C7C80"), dark=lin("4A2C28"), cold=lin("B9A3A0"))


def skin_tint(P, N, k=SK, rose=1.0):
    ax = np.abs(P[:, 0])
    g = lambda x, y, z, r: np.exp(-(((ax - x) / r[0]) ** 2 + ((P[:, 1] - y) / r[1]) ** 2 + ((P[:, 2] - z) / r[2]) ** 2))
    c = np.repeat(k["base"][None], len(P), 0)
    c = blend(c, k["cold"], 0.55 * sstep(-0.06, -0.115, P[:, 2]) + 0.3 * sstep(0.02, 0.05, P[:, 2]))
    c = blend(
        c,
        k["rose"],
        rose
        * (
            0.75 * g(0.040, -0.075, -0.030, (0.020, 0.03, 0.016))
            + 0.9 * g(0, -0.110, -0.033, (0.013, 0.014, 0.012))
            + 0.30 * g(0, -0.085, -0.105, (0.018, 0.02, 0.014))
        ),
    )
    c = blend(
        c,
        k["bag"],
        0.75 * g(0.031, -0.088, -0.0115, (0.017, 0.012, 0.0055))
        + 0.45 * g(0.031, -0.088, 0.0080, (0.018, 0.014, 0.0055))
        + 0.5 * g(0.0165, -0.085, -0.001, (0.004, 0.012, 0.006)),
    )
    zc = -0.0636 - 0.0012 * (ax / 0.02) ** 2
    up = P[:, 2] > zc
    w = np.clip(1 - (ax / 0.0238) ** 2, 0, 1)
    lipz = np.where(up, (P[:, 2] - zc) / (0.0085 * w**0.6 + 0.0004), (zc - P[:, 2]) / (0.0112 * w**0.6 + 0.0004))
    lp = (P[:, 1] < -0.080) * (ax < 0.0236) * sstep(1.12, 0.80, lipz)
    c = blend(c, k["lip"], 0.92 * lp)
    inner = (
        (P[:, 1] > -0.0915 + 0.42 * np.clip(ax - 0.004, 0, 1))
        * (np.abs(P[:, 2] - zc) < 0.0035)
        * (ax < 0.023)
        * (P[:, 1] < -0.05)
    )
    c = blend(c, k["dark"], 0.85 * inner)
    nost = g(0.0055, -0.103, -0.0408, (0.0026, 0.0045, 0.0022))
    c = blend(c, k["dark"], 0.8 * nost)
    lid = np.sqrt((ax - EYE.x) ** 2 + (P[:, 1] - EYE.y) ** 2 + P[:, 2] ** 2)
    c = blend(c, lin("8E5F58"), 0.8 * (lid < 0.0137) * (P[:, 1] < -0.07))
    return c


def frost_tint(P, N):
    k = dict(SK, base=lin("B9AEAC"), rose=lin("AE8F93"), lip=lin("7E6F7E"), bag=lin("8C8391"), cold=lin("AEB2BE"))
    c = skin_tint(P, N, k, 0.7)
    ax = np.abs(P[:, 0])
    beard = (
        sstep(-0.046, -0.056, P[:, 2] - 0.5 * np.maximum(ax - 0.030, 0) * 1.6)
        * sstep(0.020, 0.028, ax + np.abs(P[:, 2] + 0.0655) * 3.0)
        * (P[:, 1] < 0.012)
        * (P[:, 2] > -0.128)
    )
    c = blend(c, lin("453932"), 0.93 * beard)
    ice = sstep(0.1, 0.9, np.sin(P[:, 0] * 310 + P[:, 1] * 90) * np.sin(P[:, 2] * 270 + P[:, 0] * 120) + 0.5 * N[:, 2])
    return blend(
        c,
        lin("D3DEEA"),
        0.10 * beard * ice
        + 0.45 * (1 - beard) * sstep(0.25, 0.95, N[:, 2])
        + 0.12
        + 0.30
        * sstep(0.35, 1.0, np.sin(P[:, 0] * 190 + P[:, 2] * 70) * np.sin(P[:, 2] * 160 - P[:, 1] * 120))
        * (P[:, 1] < -0.04)
        * (1 - beard),
    )


# ---- a small living face for tess and the figure in the cell: jaw, lids, brows, corners of the mouth
def face_bones(r, E0):
    W = lambda x, y, z: V((x, y, z)) + E0
    r.bone("jaw", "head", W(0, 0.000, -0.030), W(0, -0.080, -0.100))
    for s, m in (("l", 1), ("r", -1)):
        e = W(EYE.x * m, EYE.y, 0)
        r.bone("eye_" + s, "head", e, e + V((0, -0.03, 0)), up=(0, 0, 1)).bone(
            "lid_" + s, "head", e, e + V((0, -0.028, 0.006)), up=(0, 0, 1)
        )
        b = W(0.018 * m, -0.088, 0.019)
        r.bone("brow_" + s, "head", b, b + V((0.028 * m, 0.010, 0)), up=(0, 0, 1))
        c = W(0.0225 * m, -0.080, -0.065)
        r.bone("corner_" + s, "head", c, c + V((0.010 * m, 0.012, 0)), up=(0, 0, 1))


def face_weights(hd, E0, neck=True):
    """hd already stands in body space. The first rows are the ones tess always had; brows and corners take their share from head and jaw."""
    Q = hd.P - np.array(E0)
    x, y, z = Q.T
    ax = np.abs(x)
    L = x > 0
    th = sstep(0.018, 0.034, ax)
    nk = sstep(-0.105, -0.130, z) * sstep(-0.070, -0.040, y) * neck
    jw = (
        (sstep(-0.0618, -0.0658, z) * (1 - th) + sstep(-0.050, -0.085, z) * th)
        * sstep(0.012, -0.040, y)
        * sstep(-0.128, -0.108, z)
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
    bw = 0.9 * np.exp(-(((ax - 0.030) / 0.0185) ** 4 + ((z - 0.0205) / 0.0095) ** 2)) * (y < -0.050) * free
    cw = 0.85 * np.exp(-(((ax - 0.0225) / 0.0095) ** 2 + ((z + 0.065) / 0.0105) ** 2)) * (y < -0.055) * free
    A = np.stack([jw * free * (1 - cw), nk * free, lw * L, lw * ~L, bw * L, bw * ~L, cw * L, cw * ~L], 1)
    A = np.concatenate([np.clip(1 - A.sum(1, keepdims=True), 0, 1), A], 1)
    A /= A.sum(1, keepdims=True)
    hd.set_w(["head", "jaw", "neck", "lid_l", "lid_r", "brow_l", "brow_r", "corner_l", "corner_r"], hd.smooth(A, 1))


def mimic(p, jaw=0, smile=0, brow=0, worry=0, pout=0):
    """jaw in degrees; smile, brow (up), worry (inner ends up) and pout from -1 to 1."""
    p.r("jaw", x=jaw)
    for s, m in (("l", 1), ("r", -1)):
        p.move(
            "corner_" + s,
            x=m * (0.0026 * smile - 0.0030 * pout),
            y=0.0014 * smile - 0.0012 * pout,
            z=0.0024 * smile - 0.00046 * jaw,
        )
        p.move("brow_" + s, x=-m * 0.0010 * max(0, worry), z=0.0040 * brow + 0.0010 * worry)
        p.r("brow_" + s, y=m * 9 * worry)
    return p


# ---- hair with a centre part, combed over the skull and hanging on the coat
_COMB = [
    [
        (0, -0.0715, 0.0765),
        (0.030, -0.0690, 0.0640),
        (0.0600, -0.0480, 0.0300),
        (0.0700, -0.0380, -0.018),
        (0.0690, -0.0420, -0.075),
        (0.0600, -0.0540, -0.120),
        (0.0520, -0.0600, -0.165),
    ],
    [
        (0, -0.0450, 0.1050),
        (0.036, -0.0340, 0.0960),
        (0.0690, -0.0180, 0.0500),
        (0.0785, -0.0080, -0.010),
        (0.0800, -0.0140, -0.070),
        (0.0780, -0.0260, -0.115),
        (0.0760, -0.0360, -0.152),
    ],
    [
        (0, -0.0100, 0.1200),
        (0.040, 0.0000, 0.1080),
        (0.0730, 0.0120, 0.0600),
        (0.0810, 0.0200, 0.000),
        (0.0830, 0.0220, -0.060),
        (0.0840, 0.0220, -0.100),
        (0.0880, 0.0200, -0.135),
    ],
    [
        (0, 0.0300, 0.1200),
        (0.030, 0.0500, 0.1040),
        (0.0540, 0.0740, 0.0600),
        (0.0620, 0.0840, 0.000),
        (0.0620, 0.0860, -0.060),
        (0.0620, 0.0940, -0.105),
        (0.0640, 0.1060, -0.142),
    ],
    [
        (0, 0.0600, 0.1120),
        (-0.002, 0.0900, 0.0880),
        (-0.003, 0.1060, 0.0500),
        (-0.003, 0.1100, 0.000),
        (-0.003, 0.1040, -0.060),
        (-0.003, 0.1060, -0.105),
        (-0.003, 0.1180, -0.145),
    ],
]


def parted_hair(hd, coat, E0, seed=5, cols=30, rows=17, nlocks=64, dark="2A1D17", light="6A4E3B", grey=0.15):
    """Two combed sheets (outside and lining) and loose locks on them. Returns the object and the points of the hair line, for the shadow on the skin."""
    from mathutils.bvhtree import BVHTree

    tree = lambda o: BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons])
    TH, TC_ = tree(hd.o), tree(coat.o)
    rnd = np.random.RandomState(seed)
    G = np.array(_COMB)

    def path(u, n):
        a = u * 4
        i = min(int(a), 3)
        f = a - i
        f = f * f * (3 - 2 * f) * 0.4 + f * 0.6
        return np.array(spline([tuple(q) for q in G[i] * (1 - f) + G[i + 1] * f], (n - 1) // 6 + 1))[
            np.linspace(0, ((n - 1) // 6 + 1) * 6, n).round().astype(int)
        ]

    def lay(p, off, t):
        q = V(p) + E0
        loc, nn, _, d = TH.find_nearest(q)
        sd = (q - loc).dot(nn)
        if t < 0.38 or sd < off:
            k = 1 if sd < off else sstep(0.38, 0.22, t)
            q = q.lerp(loc + nn * off, float(k))
        loc, nn, _, d = TC_.find_nearest(q)
        if d < 0.05 and (q - loc).dot(nn) < off:
            q = loc + nn * off
        return q

    vs, fs, cs = [], [], []
    D, Lt, Gy = lin(dark), lin(light), lin("8B8A8C")
    line = []

    def colour(k, t):
        c = D + (Lt - D) * k
        c = c + (Gy - c) * grey * (0.5 + 0.5 * math.sin(k * 37))
        return c * (0.72 + 0.28 * float(sstep(0, 0.08, t)))

    for sg in (1, -1):
        jit = rnd.uniform(-1, 1, (cols, 4))
        O, I = [], []
        for c in range(cols):
            u = c / (cols - 1)
            P = path(u, rows)
            P[-1, 2] += 0.011 * jit[c, 0]
            P[-2, 2] += 0.004 * jit[c, 0]
            for j in range(rows):
                t = j / (rows - 1)
                rid = (0.0016 * (1 if c % 2 else -1) + 0.0010 * jit[c, 1]) * float(sstep(0, 0.2, t)) * (0 < c < cols - 1)
                q = lay(
                    ((P[j][0] if j or u > 0.8 else 0.0007) * sg, P[j][1], P[j][2]),
                    0.0012 + 0.0058 * float(sstep(0, 0.22, t)) + rid,
                    t,
                )
                O.append(len(vs))
                vs.append(tuple(q))
                cs.append(colour(float(np.clip(0.42 + 0.36 * jit[c, 2] + 0.12 * math.sin(t * 9 + c), 0, 1)), t))
                if c == 0 and t < 0.5:
                    line.append(tuple(q))
        J0 = int(rows * 0.36)
        for c in range(cols):
            for j in range(J0, rows):
                q = V(vs[O[c * rows + j]])
                o = V((0, 0.015, 0)) + E0
                dd = V((q.x - o.x, q.y - o.y, 0)).normalized() * (0.0075 if j < rows - 1 else 0.001)
                I.append(len(vs))
                vs.append(tuple(q - dd))
                cs.append(D * 0.35)
        m = rows - J0
        F1 = [
            (O[c * rows + j], O[(c + 1) * rows + j], O[(c + 1) * rows + j + 1], O[c * rows + j + 1])
            for c in range(cols - 1)
            for j in range(rows - 1)
        ]
        F2 = [
            (I[c * m + j], I[c * m + j + 1], I[(c + 1) * m + j + 1], I[(c + 1) * m + j])
            for c in range(cols - 1)
            for j in range(m - 1)
        ]
        F2 += [
            (O[c * rows + rows - 1], O[(c + 1) * rows + rows - 1], I[(c + 1) * m + m - 1], I[c * m + m - 1])
            for c in range(cols - 1)
        ] + [(O[J0 + j], O[J0 + j + 1], I[j + 1], I[j]) for j in range(m - 1)]
        fs += [f_ if sg < 0 else f_[::-1] for f_ in F1 + F2]

    def lock(P, w, k, flat=0.30, n=4, t0=0.0):
        q0 = len(vs)
        K_ = len(P)
        for j in range(K_):
            c = P[j]
            d = (P[min(j + 1, K_ - 1)] - P[max(j - 1, 0)]).normalized()
            o = c - E0
            nn = V((o.x, o.y - 0.014, max(0, o.z - 0.02))).normalized()
            nn = (nn - d * nn.dot(d)).normalized()
            sd = d.cross(nn)
            t = j / (K_ - 1)
            q = w * float(sstep(-0.02, 0.22, t)) * (1 - t**2.2) * (1 - 0.25 * t) + 0.0003
            for i in range(n):
                a = 2 * math.pi * i / n
                vs.append(tuple(c + sd * q * math.cos(a) + nn * q * flat * math.sin(a)))
                cs.append(colour(min(1, max(0, k + (0.10 if i == 1 else -0.06))), t0 + t))
        fs.extend(
            [
                (q0 + j * n + i, q0 + j * n + (i + 1) % n, q0 + (j + 1) * n + (i + 1) % n, q0 + (j + 1) * n + i)
                for j in range(K_ - 1)
                for i in range(n)
            ]
            + [tuple(range(q0, q0 + n))[::-1], tuple(range(q0 + (K_ - 1) * n, q0 + K_ * n))]
        )

    for i in range(nlocks):
        sg = 1 if i % 2 else -1
        u = min(0.97, max(0.0, (i + 0.5) / nlocks + rnd.uniform(-0.02, 0.02)))
        a = rnd.uniform(0.0, 0.42)
        P = path(u, 19)
        j = rnd.uniform(-1, 1, 6)
        Q = []
        for n_ in range(int(a * 18), 19, 2 if i % 3 else 1):
            t = n_ / 18
            b = P[n_]
            h = float(sstep(0.45, 1, t))
            Q.append(
                lay(
                    (
                        sg * max(0.001, b[0] + 0.004 * j[0] * h + 0.002 * math.sin(t * 7 + j[1] * 3) * h),
                        b[1] + 0.005 * j[2] * h,
                        b[2] - (0.018 * h * j[3] if t > 0.8 else 0),
                    ),
                    0.0040 + (0.0050 + 0.0020 * abs(j[4])) * float(sstep(a, a + 0.22, t)),
                    t,
                )
            )
        lock(Q, 0.0042 + 0.0036 * rnd.rand(), 0.42 + 0.30 * j[5], t0=a)
    for sg, z1, x1 in ((1, -0.060, 0.0530), (-1, -0.090, 0.0560)):  # wet strands that stick to the face
        Q = [
            lay((sg * x, y, z), 0.0030, 0.5)
            for x, y, z in spline(
                [
                    (0.022, -0.078, 0.068),
                    (0.045, -0.072, 0.046),
                    (x1 + 0.003, -0.068, 0.012),
                    (x1 + 0.004, -0.072, z1 * 0.5),
                    (x1, -0.066, z1),
                ],
                3,
            )
        ]
        lock([Q[0]] + [(Q[i - 1] + Q[i] * 2 + Q[i + 1]) / 4 for i in range(1, len(Q) - 1)] + [Q[-1]], 0.0019, 0.35, 0.5, 3)
    o = mesh("hair", vs, fs, "brow_hair", True)
    set_tint(o, np.array(cs), "matte")
    return o, np.array(line)


def beard(hd, seed=11):
    """Clumps of a full beard and moustache frozen stiff, dark at the root, white with ice at the end, and thin icicles. Head space; returns one object and its colours."""
    from mathutils.bvhtree import BVHTree

    T = BVHTree.FromPolygons([tuple(v.co) for v in hd.o.data.vertices], [tuple(q.vertices) for q in hd.o.data.polygons])
    rnd = np.random.RandomState(seed)
    vs, fs, cs = [], [], []
    DK, IC, MID = lin("43362F"), lin("DCE6EE"), lin("8D8783")

    def clump(p, d, L, w, ice, flat=0.55, n=5, drop=0.35):
        loc, nn, _, _ = T.find_nearest(V(p))
        d = (V(d) + nn * 0.30).normalized()
        q0 = len(vs)
        c = loc - nn * 0.0030
        for j, (t, k) in enumerate(((0, 0.85), (0.35, 1.0), (0.72, 0.70), (1.0, 0.06))):
            q = c + d * L * t + V((0, 0, -drop * L * t * t)) + nn * 0.0045 * math.sin(math.pi * min(1, t * 1.1))
            u = d.cross(nn).normalized()
            a0 = rnd.uniform(0, 1)
            for i in range(n):
                a = 2 * math.pi * (i + a0 * 0.3) / n
                vs.append(tuple(q + u * w * k * math.cos(a) + nn * w * k * flat * math.sin(a)))
                m = min(1, max(0, (t - 0.55 + ice) * 1.5))
                c_ = DK + (MID - DK) * min(1, m * 1.6)
                cs.append((c_ + (IC - c_) * max(0, m * 1.5 - 0.40)) * rnd.uniform(0.88, 1.08))
        fs.extend(
            [
                (q0 + j * n + i, q0 + j * n + (i + 1) % n, q0 + (j + 1) * n + (i + 1) % n, q0 + (j + 1) * n + i)
                for j in range(3)
                for i in range(n)
            ]
        )
        fs.append(tuple(q0 + 3 * n + i for i in range(n)))

    for sg in (1, -1):
        for row, (z0, zc, y0, L, nr) in enumerate(
            (
                (-0.050, -0.074, -0.093, 0.030, 8),
                (-0.062, -0.086, -0.090, 0.034, 9),
                (-0.078, -0.099, -0.086, 0.038, 9),
                (-0.092, -0.112, -0.080, 0.042, 8),
                (-0.100, -0.120, -0.066, 0.036, 5),
            )
        ):  # from the ear down to the chin, upper rows over the lower
            for i in range(nr):
                t = (i + 0.35 + rnd.uniform(-0.25, 0.25)) / nr
                x = 0.064 * t if row > 1 else (0.027 if row == 0 else 0.019) + 0.040 * t
                x = max(0.002, x)
                y = y0 + 0.080 * (x / 0.064) ** 2.2
                z = (zc if row > 1 else z0) + 0.030 * (x / 0.064) ** 2 + rnd.uniform(-0.003, 0.003)
                clump(
                    (sg * x, y, z),
                    (sg * (0.10 + 0.5 * x / 0.064) + rnd.uniform(-0.15, 0.15), -0.28 + 0.35 * x / 0.064, -1),
                    L * rnd.uniform(0.8, 1.2) * (1.20 - 0.50 * x / 0.064),
                    0.0088 * rnd.uniform(0.8, 1.15),
                    rnd.uniform(0.02, 0.34),
                    0.42,
                    4,
                )
        for i in range(7):
            t = (i + 0.5) / 7
            clump(
                (sg * (0.002 + 0.026 * t), -0.102 + 0.018 * t * t, -0.0510 - 0.010 * t * t),
                (sg * (0.35 + 0.9 * t), -0.10, -1 + 0.25 * t),
                0.0150 + 0.008 * t,
                0.0043,
                0.30 + 0.15 * rnd.rand(),
                0.7,
            )  # moustache, white with frozen breath
        for i in range(5):
            t = i / 4
            clump(
                (sg * (0.0135 + 0.034 * t), -0.0935 + 0.017 * t * t, 0.0185 + 0.004 * math.sin(t * 3) - 0.002),
                (sg * 1, 0.15, 0.12 - 0.35 * t),
                0.012,
                0.0030,
                0.35,
                0.7,
                4,
                0.1,
            )  # brows
        for i in range(5):
            t = i / 4
            clump(
                (sg * (0.0665 - 0.004 * t), 0.002 - 0.012 * t, -0.012 - 0.052 * t),
                (sg * 0.1, -0.25, -1),
                0.026,
                0.0080,
                -0.10 + 0.1 * rnd.rand(),
                0.4,
                4,
            )  # side whiskers, up into the hat
    for x, y, z, L in (
        (0.004, -0.099, -0.060, 0.022),
        (-0.010, -0.097, -0.061, 0.017),
        (0.017, -0.093, -0.063, 0.013),
        (-0.004, -0.090, -0.118, 0.030),
        (0.013, -0.088, -0.114, 0.021),
        (-0.018, -0.084, -0.112, 0.025),
    ):
        clump((x, y, z), (0, -0.12, -1), L, 0.0024, 1.2, 1.0, 5, 0)  # icicles
    o = mesh("beard", vs, fs, "brow_hair", True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o, np.clip(np.array(cs), 0, 1)
