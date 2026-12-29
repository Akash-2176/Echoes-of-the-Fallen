import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _handkit import *

# A 35 mm single-lens reflex of the late 1970s, no brand. Body 143 x 49 x 92 mm (Pentax K1000 / Nikon FM class).
# Origin: centre of the base plate. Lens towards -Y, up +Z, so the photographer's right hand is at -X.
W, D = 0.143, 0.049
FY = (math.radians(90), 0, 0)
LZ = 0.0405
BTN = V((-0.0490, -0.0085, 0.0800))
FINDER = V((0, 0.0335, 0.0800))
LENS = V((0, -0.0665, LZ))


def outline(w, d, g=0, r=0.0125):
    """Top view of the body: long box with cut corners."""
    w, d = w / 2 - g, d / 2 - g
    c = r - g * 0.4
    return [(w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c), (-w + c, -d), (w - c, -d)]


def hull(name, rows, m, bevel=0.0012, seg=2):
    """Solid through stacked four-corner sections [(z, x half width, y front, y back)...]."""
    v = [(sx * x, y, z) for z, x, y0, y1 in rows for sx, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))]
    n = len(rows)
    f = [(3, 2, 1, 0), tuple((n - 1) * 4 + k for k in range(4))]
    for j in range(n - 1):
        f += [(j * 4 + k, j * 4 + (k + 1) % 4, j * 4 + 4 + (k + 1) % 4, j * 4 + 4 + k) for k in range(4)]
    o = mesh(name, v, f, m)
    b = o.modifiers.new("b", "BEVEL")
    b.width = bevel
    b.segments = seg
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(22)
    o.data.shade_smooth()
    o["autosmooth"] = 35
    return o


def frame_(n, w, h, t, d, c, m):
    x, y, z = c
    return [box(n, (w, d, t), (x, y, z + s * (h - t) / 2), m) for s in (1, -1)] + [
        box(n, (t, d, h - 2 * t), (x + s * (w - t) / 2, y, z), m) for s in (1, -1)
    ]


def tick(size, L, deg, r, h, m):
    a = math.radians(deg)
    return box("tick", size, (L[0] + r * math.sin(a), L[1] - h, L[2] + r * math.cos(a)), m, (0, a, 0))


def build():
    for n, h, k in (
        ("cam_satin", "A9AFB3", "metal"),
        ("cam_chrome", "C6CDD1", "metal"),
        ("cam_black", "34383D", "gloss"),
        ("cam_enamel", "2B2F34", "gloss"),
        ("cam_hide", "41454A", "leather"),
        ("cam_rubber", "32363A", "matte"),
        ("cam_ink", "DADAD2", "matte"),
        ("cam_red", "9A3A34", "matte"),
        ("lens_glass", "3D5A78", "gloss"),
        ("lens_coat", "5A4C78", "gloss"),
        ("lens_dark", "14171B", "matte"),
        ("finder_glass", "2E4450", "gloss"),
        ("memo_card", "A39C8A", "matte"),
        ("flash_lens", "D9E3EA", "gloss"),
        ("flash_rib", "AEBBC5", "gloss"),
        ("lamp_off", "7C2A22", "gloss"),
        ("strap_web", "6B6457", "cloth"),
        ("strap_hide", "6A4A38", "leather"),
    ):
        mat(n, h, k)
    S_, C_, B_, H_ = "cam_satin", "cam_chrome", "cam_black", "cam_hide"
    o = []
    L = (0, -0.0262, LZ)
    # body: satin base and top, textured leatherette between, a thin bright line at both joints
    o += [
        slab("base", outline(W, D), 0, 0.0105, S_, 0.0013),
        slab("wrap", outline(W + 0.0006, D + 0.0006), 0.0108, 0.0590, H_, 0.0008, 1),
        slab("line", outline(W, D, 0.0004), 0.0100, 0.0600, "cam_enamel", 0),
        slab("top", outline(W, D), 0.0594, 0.0740, S_, 0.0019),
    ]
    # mirror box: the raised front panel that carries the lens
    o += [
        hull(
            "front",
            [(0.0105, 0.0300, -0.0272, -0.0200), (0.0560, 0.0330, -0.0272, -0.0200), (0.0735, 0.0290, -0.0272, -0.0200)],
            S_,
            0.0015,
        )
    ]
    # prism housing: skirt, sloping cheeks, small flat roof
    o += [
        hull(
            "prism",
            [(0.0700, 0.0305, -0.0270, 0.0235), (0.0795, 0.0285, -0.0268, 0.0235), (0.0915, 0.0150, -0.0225, 0.0195)],
            S_,
            0.0016,
        ),
        hull("roof", [(0.0900, 0.0132, -0.0205, 0.0180), (0.0922, 0.0126, -0.0196, 0.0172)], "cam_enamel", 0.0006, 1),
        box("plate", (0.0350, 0.0012, 0.0078), (0, -0.0272, 0.0772), "cam_enamel", bevel=0.0004),
    ]
    # eyepiece with its rubber frame
    o += (
        [box("eyeb", (0.0290, 0.0080, 0.0200), (0, 0.0262, 0.0800), "cam_enamel", bevel=0.0022, seg=2)]
        + frame_("eyef", 0.0225, 0.0155, 0.0030, 0.0036, (0, 0.0312, 0.0800), "cam_rubber")
        + [box("eyeg", (0.0170, 0.0010, 0.0100), (0, 0.0302, 0.0800), "finder_glass")]
    )
    # hot shoe rails
    o += (
        [box("shoe", (0.0205, 0.0190, 0.0018), (0, 0.0005, 0.0930), C_, bevel=0.0004)]
        + [box("rail", (0.0030, 0.0190, 0.0014), (s * 0.0088, 0.0005, 0.0954), C_, bevel=0.0003) for s in (1, -1)]
        + [box("railw", (0.0011, 0.0190, 0.0026), (s * 0.0101, 0.0005, 0.0944), C_) for s in (1, -1)]
    )
    # right-hand end of the top plate: speed dial, release, wind lever with frame counter
    o += [
        lathe(
            "dial",
            [(0.0092, 0), (0.0092, 0.0052), (0.0084, 0.0060), (0.0050, 0.0060), (0.0046, 0.0064), (0, 0.0064)],
            40,
            B_,
            (-0.0330, 0.0040, 0.0740),
            teeth=(0, 1, 0.0006),
        )
    ] + [
        box(
            "dm",
            (0.0007, 0.0020, 0.0004),
            (-0.0330 + 0.0066 * math.sin(a), 0.0040 + 0.0066 * math.cos(a), 0.0801),
            "cam_ink",
            (0, 0, -a),
        )
        for a in np.linspace(0, 2 * math.pi, 12)[:-1]
    ]
    o += [
        lathe(
            "collar",
            [(0.0060, 0), (0.0060, 0.0024), (0.0052, 0.0036), (0.0040, 0.0038), (0.0038, 0.0030)],
            24,
            C_,
            (BTN[0], BTN[1], 0.0740),
        )
    ]
    o += [
        lathe(
            "wind",
            [
                (0.0102, 0),
                (0.0102, 0.0030),
                (0.0098, 0.0038),
                (0.0098, 0.0070),
                (0.0088, 0.0080),
                (0.0058, 0.0080),
                (0.0054, 0.0076),
                (0, 0.0076),
            ],
            30,
            S_,
            (-0.0590, 0.0080, 0.0740),
        ),
        box("countw", (0.0050, 0.0024, 0.0003), (-0.0590, 0.0068, 0.0817), "cam_ink"),
        box("countm", (0.0006, 0.0020, 0.0004), (-0.0590, 0.0068, 0.0819), "cam_red"),
    ]
    lv = [
        (-0.0610, -0.0020),
        (-0.0555, -0.0015),
        (-0.0500, 0.0040),
        (-0.0480, 0.0120),
        (-0.0520, 0.0205),
        (-0.0605, 0.0262),
        (-0.0700, 0.0285),
        (-0.0765, 0.0272),
        (-0.0775, 0.0245),
        (-0.0700, 0.0238),
        (-0.0650, 0.0205),
        (-0.0690, 0.0130),
        (-0.0695, 0.0060),
    ]
    o += [
        slab("lever", lv, 0.0783, 0.0808, S_, 0.0007, 1),
        box("levert", (0.0120, 0.0044, 0.0085), (-0.0716, 0.0266, 0.0785), "cam_enamel", (0, 0, math.radians(-14)), 0.0014, 2),
    ]
    # left-hand end: rewind knob with folding crank, film speed ring
    o += [
        lathe(
            "iso",
            [(0.0120, 0), (0.0120, 0.0040), (0.0108, 0.0050), (0.0098, 0.0050)],
            40,
            B_,
            (0.0515, 0.0010, 0.0740),
            teeth=(0, 1, 0.0006),
        ),
        lathe(
            "rew",
            [(0.0096, 0.0046), (0.0096, 0.0092), (0.0088, 0.0102), (0, 0.0102)],
            36,
            C_,
            (0.0515, 0.0010, 0.0740),
            teeth=(0, 1, 0.0005),
        ),
    ]
    o += [
        box("crank", (0.0170, 0.0050, 0.0014), (0.0515, 0.0010, 0.0849), S_, (0, 0, math.radians(35)), 0.0005),
        lathe("knob", [(0.0024, 0), (0.0026, 0.0040), (0.0018, 0.0052), (0, 0.0054)], 12, B_, (0.0573, 0.0051, 0.0854)),
    ]
    # strap lugs, split rings, worn strap hanging slack behind the body
    for s in (1, -1):
        o += [
            lathe(
                "lug",
                [(0.0036, 0), (0.0036, 0.0016), (0.0022, 0.0024), (0.0022, 0.0044), (0.0030, 0.0048), (0, 0.0050)],
                14,
                C_,
                (s * 0.0712, -0.0060, 0.0655),
                (0, s * math.pi / 2, 0),
            ),
            tube(
                "ring",
                [
                    (s * (0.0748 + 0.0030 * math.sin(t)), -0.0050 + 0.0036 * math.cos(t), 0.0628 - 0.0050 * math.sin(t * 1 + 1.2))
                    for t in np.linspace(0, 2 * math.pi, 13)[:-1]
                ],
                0.0006,
                C_,
                5,
                True,
            ),
        ]
    p = [
        (0.0765, -0.004, 0.0590),
        (0.0800, 0.004, 0.0470),
        (0.0790, 0.0170, 0.0360),
        (0.0690, 0.0315, 0.0265),
        (0.0500, 0.0385, 0.0170),
        (0.0260, 0.0410, 0.0105),
        (0, 0.0415, 0.0085),
        (-0.0260, 0.0405, 0.0105),
        (-0.0500, 0.0380, 0.0170),
        (-0.0680, 0.0310, 0.0265),
        (-0.0785, 0.0170, 0.0360),
        (-0.0800, 0.004, 0.0470),
        (-0.0765, -0.004, 0.0590),
    ]
    q = [V(a) for a in spline(p, 3)]
    mid = V((0, 0, 0.03))
    nr = [(V((a.x, a.y, 0))).normalized() + V((0, 0, 0.25)) for a in q]
    n = len(q)
    o += [
        ribbon("hideL", q[:8], nr[:8], 0.0095, 0.0020, "strap_hide"),
        ribbon("web", q[6 : n - 6], nr[6 : n - 6], 0.0135, 0.0014, "strap_web"),
        ribbon("hideR", q[n - 8 :], nr[n - 8 :], 0.0095, 0.0020, "strap_hide"),
    ] + [
        lathe(
            "riv",
            [(0.0022, 0), (0.0018, 0.0010), (0, 0.0012)],
            8,
            "brass",
            tuple(q[k] + nr[k].normalized() * 0.0010),
            nr[k].to_track_quat("Z", "Y").to_euler(),
        )
        for k in (6, n - 7)
    ]
    # self-timer lever, lens release, flash sync socket, meter window
    o += [
        lathe("st", [(0.0056, 0), (0.0056, 0.0022), (0.0042, 0.0034), (0, 0.0036)], 20, C_, (-0.0440, -0.0245, 0.0485), FY),
        slab(
            "stl",
            [(-0.0463, 0.0480), (-0.0417, 0.0480), (-0.0422, 0.0290), (-0.0430, 0.0272), (-0.0450, 0.0272), (-0.0458, 0.0290)],
            0,
            0.0024,
            B_,
            0.0007,
            1,
        ),
    ]
    o[-1].rotation_euler = FY
    o[-1].location = (0, -0.0272, 0)
    o += [
        lathe("rel", [(0.0040, 0), (0.0040, 0.0050), (0.0032, 0.0060), (0, 0.0060)], 16, C_, (0.0385, -0.0245, 0.0270), FY),
        lathe(
            "pc",
            [(0.0040, 0), (0.0040, 0.0020), (0.0026, 0.0024), (0.0024, 0.0008), (0, 0.0008)],
            16,
            C_,
            (0.0530, -0.0245, 0.0530),
            FY,
        ),
    ]
    # lens 50 mm: bayonet, aperture ring with click numbers, scale, rubber focus ring, filter rim, deep glass
    o += [
        lathe("mount", [(0.0325, 0), (0.0325, 0.0022), (0.0315, 0.0030), (0.0300, 0.0030)], 40, C_, L, FY),
        lathe(
            "apert",
            [(0.0296, 0.0025), (0.0306, 0.0036), (0.0306, 0.0088), (0.0296, 0.0096), (0.0290, 0.0096)],
            48,
            B_,
            L,
            FY,
            (1, 2, 0.0010),
        ),
    ]
    o += [
        lathe("band", [(0.0290, 0.0094), (0.0298, 0.0100), (0.0298, 0.0116), (0.0290, 0.0122)], 40, C_, L, FY),
        lathe("scale", [(0.0290, 0.0120), (0.0300, 0.0128), (0.0300, 0.0186), (0.0294, 0.0190)], 40, B_, L, FY),
    ]
    o += [
        lathe(
            "focus",
            [(0.0296, 0.0186), (0.0314, 0.0194), (0.0314, 0.0318), (0.0300, 0.0326)],
            56,
            "cam_rubber",
            L,
            FY,
            (1, 2, 0.0013),
        )
    ]
    o += [
        lathe(
            "rim",
            [
                (0.0300, 0.0322),
                (0.0306, 0.0330),
                (0.0306, 0.0398),
                (0.0298, 0.0404),
                (0.0284, 0.0404),
                (0.0280, 0.0392),
                (0.0240, 0.0350),
                (0.0208, 0.0330),
            ],
            44,
            B_,
            L,
            FY,
            a=30,
        ),
        lathe("inner", [(0.0212, 0.0332), (0.0200, 0.0326), (0.0196, 0.0300)], 32, "lens_dark", L, FY),
    ]
    o += [
        lathe(
            "lens",
            [(0.0200, 0.0302), (0.0170, 0.0326), (0.0120, 0.0346), (0.0060, 0.0356), (0, 0.0359)],
            28,
            "lens_glass",
            L,
            FY,
            a=70,
        ),
        lathe("coat", [(0.0105, 0.0353), (0.0090, 0.0357), (0.0070, 0.03585)], 24, "lens_coat", L, FY, a=70),
    ]
    for k in range(-4, 5):
        o += [
            tick((0.0007, 0.0020, 0.0003), L, k * 11, 0.0301, 0.0158, "cam_ink" if k else "cam_red"),
            tick((0.0007, 0.0016, 0.0003), L, k * 11 + 4, 0.0307, 0.0060, "cam_ink"),
        ]
    o += [tick((0.0012, 0.0014, 0.0004), L, 0, 0.0299, 0.0108, "cam_red")]
    # back door: hinge, seam, memo holder, thumb rest; base: tripod bush, battery cover
    o += (
        frame_("memo", 0.0360, 0.0250, 0.0014, 0.0012, (0.0140, 0.0250, 0.0360), C_)
        + [box("memoc", (0.0335, 0.0006, 0.0225), (0.0140, 0.0249, 0.0360), "memo_card")]
        + [box("ln", (0.022, 0.0004, 0.0008), (0.0120, 0.0253, 0.0410 - 0.005 * i), "ink") for i in range(3)]
    )
    o += [
        cyl("hinge", 0.0017, 0.0480, (0.0600, 0.0243, 0.0350), C_, n=10),
        box("seam", (0.0008, 0.0008, 0.0480), (-0.0610, 0.0245, 0.0350), "cam_enamel"),
        cyl("tripod", 0.0048, 0.0012, (0, 0, 0.0004), B_, n=14),
        cyl("batt", 0.0095, 0.0010, (0.030, 0, 0.0004), C_, n=18),
    ] + [box("thumb", (0.0012, 0.0014, 0.0170), (-0.0480 + 0.0024 * i, 0.0250, 0.0480), B_) for i in range(5)]
    # small electronic flash in the shoe
    z = 0.0955
    o += [
        box("foot", (0.0170, 0.0175, 0.0030), (0, 0.0005, z), B_, bevel=0.0006),
        lathe(
            "lock",
            [(0.0112, 0), (0.0112, 0.0036), (0.0100, 0.0042), (0, 0.0042)],
            28,
            B_,
            (0, 0.0005, z + 0.0016),
            teeth=(0, 1, 0.0008),
        ),
        hull(
            "fbody",
            [(z + 0.0056, 0.0285, -0.0165, 0.0145), (z + 0.0250, 0.0300, -0.0175, 0.0150), (z + 0.0560, 0.0300, -0.0195, 0.0135)],
            "cam_black",
            0.0030,
            3,
        ),
    ]
    o += [
        box("fbez", (0.0545, 0.0024, 0.0265), (0, -0.0186, z + 0.0410), "cam_enamel", (math.radians(-3.5), 0, 0), 0.0010),
        box("fwin", (0.0490, 0.0018, 0.0212), (0, -0.0196, z + 0.0410), "flash_lens", (math.radians(-3.5), 0, 0)),
    ] + [
        box("frib", (0.0007, 0.0010, 0.0208), (x, -0.0208, z + 0.0410), "flash_rib", (math.radians(-3.5), 0, 0))
        for x in np.linspace(-0.0210, 0.0210, 9)
    ]
    o += [
        lathe(
            "eye",
            [(0.0046, 0), (0.0046, 0.0014), (0.0034, 0.0016), (0.0032, 0.0004), (0, 0.0004)],
            16,
            "cam_enamel",
            (-0.0180, -0.0166, z + 0.0160),
            FY,
        ),
        box("fline", (0.0560, 0.0006, 0.0008), (0, 0.0150, z + 0.0268), "cam_enamel"),
    ]
    o += (
        [box("table", (0.0390, 0.0010, 0.0230), (0.0040, 0.0146, z + 0.0420), "cam_satin", (math.radians(3), 0, 0))]
        + [
            box("tl", (0.0350, 0.0005, 0.0007), (0.0040, 0.0153, z + 0.0335 + 0.0042 * i), "ink", (math.radians(3), 0, 0))
            for i in range(5)
        ]
        + [
            box("tc", (0.0007, 0.0005, 0.0205), (x, 0.0152, z + 0.0420), "ink", (math.radians(3), 0, 0))
            for x in (-0.0080, 0.0010, 0.0100)
        ]
    )
    o += [
        box("fsw", (0.0085, 0.0026, 0.0046), (0.0160, 0.0155, z + 0.0160), "cam_satin", bevel=0.0006),
        box("fsl", (0.0125, 0.0010, 0.0064), (0.0160, 0.0147, z + 0.0160), "cam_enamel"),
        lathe(
            "lamp",
            [(0.0028, 0), (0.0025, 0.0014), (0, 0.0020)],
            12,
            "lamp_off",
            (-0.0190, 0.0146, z + 0.0160),
            (-math.pi / 2, 0, 0),
        ),
    ]
    body = join(o, "camera35")
    btn = join(
        [lathe("sb", [(0.0036, 0), (0.0036, 0.0030), (0.0029, 0.0040), (0.0012, 0.0035), (0, 0.0034)], 18, C_)], "shutter_button"
    )
    btn.location = (BTN[0], BTN[1], BTN[2] - 0.0036)
    return body, btn


def sdf(P):
    """Solid for the fingers to close on, points (n,3)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    b = lambda cx, cy, cz, hx, hy, hz, r=0.002: (lambda q: np.sqrt((np.maximum(q, 0) ** 2).sum(0)) + np.minimum(q.max(0), 0) - r)(
        np.stack([np.abs(x - cx) - hx + r, np.abs(y - cy) - hy + r, np.abs(z - cz) - hz + r])
    )
    body = np.maximum(b(0, 0, 0.037, 0.0718, 0.0248, 0.0370), (ax + np.abs(y) - (0.0715 + 0.0245 - 0.0125)) * 0.7071)
    lens = np.maximum(np.hypot(x, z - LZ) - 0.0316, np.abs(y + 0.046) - 0.0205)
    return np.minimum.reduce([body, b(0, -0.002, 0.083, 0.028, 0.026, 0.010), lens, b(0, -0.002, 0.125, 0.030, 0.0175, 0.028)])


if __name__ == "__main__":
    reset()
    body, btn = build()
    keep_parent(btn, body)
    marker("at_lens", LENS, parent=body)
    marker("at_finder", FINDER, parent=body)
    finish(
        "camera35",
        budget=12000,
        samples=48,
        ground=False,
        look=(0, 0, 0.078),
        dist=0.42,
        shots=[
            ("eye", (-0.10, 0.30, 0.24), (0, 0, 0.075), None, 1, 50),
            ("top", (-0.02, 0.10, 0.42), (0, 0, 0.07), None, 1, 50),
            ("close", (0.17, -0.24, 0.12), (0, 0, 0.07), None, 1, 50),
        ],
    )
