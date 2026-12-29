import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _handkit import *

H = 0.0270  # height of the axis when it lies on the ground
R0 = 0.0168
FY = (math.radians(90), 0, 0)  # barrel radius; local Z -> -Y (front)


def grip_mesh(r, y0, y1, n, m, depth=0.0007):
    """Diamond knurling: two families of cut spirals leave rows of small pyramids."""
    v = []
    f = []
    k = m * 2 + 1
    for j in range(k):
        y = y0 + (y1 - y0) * j / (k - 1)
        for i in range(n):
            a = 2 * math.pi * (i + (j % 2) * 0.5) / n
            q = r + (depth if 0 < j < k - 1 else -0.0002) * (1 if j % 2 else 0)
            v.append((q * math.cos(a), y, H + q * math.sin(a)))
    for j in range(k - 1):
        for i in range(n):
            a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n
            f += [(a, b, c), (b, d, c)] if j % 2 == 0 else [(a, d, c), (a, b, d)]
    o = mesh("grip", v, f, "torch_grip")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def build():
    """1980s machined aluminium torch lying along Y, lens towards -Y. Origin on the ground below its middle."""
    mat("torch_alu", "8E969D", "metal")
    mat("torch_grip", "6F777E", "metal")
    mat("torch_dark", "4A5057", "metal")
    mat("torch_rubber", "3A3E43", "matte")
    mat("reflector", "D5DCE0", "metal")
    n = 28
    tail = [
        (0, -0.108),
        (0.0120, -0.1070),
        (0.0160, -0.1045),
        (0.0174, -0.1005),
        (0.0174, -0.0945),
        (0.0166, -0.0935),
        (0.0166, -0.0925),
        (0.0174, -0.0915),
        (0.0174, -0.0840),
        (0.0168, -0.0830),
    ]
    front = [
        (R0, 0.0180),
        (0.0174, 0.0195),
        (0.0174, 0.0380),
        (0.0166, 0.0390),
        (0.0166, 0.0405),
        (0.0188, 0.0430),
        (0.0215, 0.0500),
        (0.0240, 0.0575),
        (0.0252, 0.0640),
        (0.0252, 0.0680),
        (0.0244, 0.0690),
        (0.0244, 0.0702),
        (0.0256, 0.0712),
    ]
    bez = [
        (0.0256, 0.0712),
        (0.0256, 0.0880),
        (0.0246, 0.0895),
        (0.0246, 0.0905),
        (0.0258, 0.0915),
        (0.0258, 0.1000),
        (0.0248, 0.1012),
        (0.0226, 0.1012),
        (0.0220, 0.0985),
    ]
    o = [
        lathe("tail", tail, n, "torch_alu", (0, 0, H), FY, a=30),
        grip_mesh(R0 - 0.0002, -0.0180, 0.0830, 24, 13),
        lathe("front", front, n, "torch_alu", (0, 0, H), FY, a=30),
        lathe("bezel", bez, 28, "torch_alu", (0, 0, H), FY, a=30),
        lathe(
            "knurl",
            [(0.0250, 0.0760), (0.0263, 0.0766), (0.0263, 0.0826), (0.0250, 0.0832)],
            28,
            "torch_grip",
            (0, 0, H),
            FY,
            a=25,
        ),
    ]
    o += [
        lathe(
            "ref",
            [(0.0220, 0.0985), (0.0196, 0.0900), (0.0150, 0.0815), (0.0085, 0.0760), (0.0040, 0.0745)],
            26,
            "reflector",
            (0, 0, H),
            FY,
            a=60,
        ),
        ball("bulb", 0.0036, (0, -0.0795, H), "glow_white", sub=1),
        lathe("base", [(0.0045, 0.0740), (0.0040, 0.0775), (0, 0.0775)], 10, "torch_dark", (0, 0, H), FY),
    ]
    o += [
        lathe("swr", [(0.0098, 0.0150), (0.0098, 0.0176), (0.0084, 0.0184), (0.0080, 0.0174)], 20, "torch_dark", (0, -0.0285, H)),
        lathe("sw", [(0.0080, 0.0165), (0.0080, 0.0186), (0.0062, 0.0200), (0, 0.0204)], 18, "torch_rubber", (0, -0.0285, H)),
    ]  # rubber push switch on top
    o += [
        tube(
            "ring",
            [(0, 0.1085 + 0.0055 * math.cos(t), H - 0.0010 + 0.0055 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]],
            0.0008,
            "torch_dark",
            5,
            True,
        )
    ]  # lanyard ring in the tail cap
    return join(o, "flashlight")


def sdf(P):
    """Solid for the fingers, points (n,3) in the torch's own space."""
    r = np.hypot(P[:, 0], P[:, 2] - H)
    y = -P[:, 1]
    R = np.interp(y, [0.0, 0.0410, 0.0575, 0.064], [0.0172, 0.0172, 0.0240, 0.0256])
    return np.maximum(r - R, np.abs(P[:, 1]) - 0.108)


if __name__ == "__main__":
    reset()
    b = build()
    gl = join([lathe("g", [(0.0222, 0.0990), (0.0120, 0.0998), (0, 0.1000)], 24, "glass", (0, 0, H), FY)], "flashlight_glass")
    keep_parent(gl, b)
    marker("at_light", (0, -0.104, H), parent=b)
    finish(
        "flashlight",
        budget=4000,
        ground=False,
        look=(0, 0, 0.03),
        dist=0.42,
        views=("front", "back", "side"),
        shots=[("close", (0.12, -0.20, 0.11), (0, -0.03, 0.03), None, 1, 50)],
    )
