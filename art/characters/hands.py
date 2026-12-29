"""Maren's two arms as she sees them: leather gloves, ribbed wool cuffs, parka sleeves up to the shoulder.
Origin = the eye, looking along -Y; her left arm is at +X. Measurements and photographs: art/refs/hands.md.
Each glove is sculpted closed round the thing it holds (left: torch, right: camera), so what is on screen is hardly bent at all."""

import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _handkit import *
import camera35, flashlight

FAST = os.environ.get("HANDS_FAST")
ONLY = os.environ.get("HANDS_SHOTS")
reset()
bpy.context.scene.render.fps = 30
LEA, LEA_D, LEA_W = lin("565048"), lin("322D29"), lin("857B6D")
THREAD = lin("D2C4A8")
SEAM = lin("3B342E")
KNIT, KNIT_D = lin("C4C1B8"), lin("75736D")
OLV, OLV_D, OLV_W = lin("6F6C58"), lin("413F33"), lin("928E76")


def K4(at, x=0, y=0, z=0):
    M = np.eye(4)
    M[:3, :3] = Rz(z) @ Ry(y) @ Rx(x)
    M[:3, 3] = at
    return M


def flip(M):
    return MIR @ M @ MIR


# ------------------------------------------------------------------ the three grips (all solved as a left hand)
def torch_place(roll=-46, slant=31, y0=0.038):
    r = A3(0, -1, 0)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    n = A3(-c, 0, -s)
    q = A3(s, 0, -c)
    a = math.radians(slant)
    return place(r * math.cos(a) + q * math.sin(a), n, A3(0, y0, flashlight.H) - n * flashlight.R0, (0.066, -0.003, 0.0125))


Ht = torch_place()
ts = into(Ht, flashlight.sdf)
g = dict(OPEN)
print("torch")
lim = dict(lo=(-4, 5, 10, 5), hi=(6, 95, 105, 70))
for f in FING:
    g = settle(g, f, ts, **lim)
inv = lambda M, p: np.linalg.inv(M)[:3, :3] @ (np.array(p, float) - M[:3, 3])
g = settle(
    g,
    "thumb",
    ts,
    (-45, -35, -40, 8, 12),
    (30, 45, 40, 55, 60),
    target=inv(Ht, (0.001, -0.024, flashlight.H + 0.0205)),
    start=(-8, 10, 0, 15, 15),
)
TOR = g
POINT = dict(TOR)
POINT["index"] = (3, 30, 22, 12)
POINT["thumb"] = tuple(TOR["thumb"])
cam_sdf = lambda P: camera35.sdf(P * A3(-1, 1, 1))
Hc = place((-0.16, -0.80, 0.56), (-0.97, 0.16, -0.06), (0.0718 + 0.0108, 0.0100, 0.0430), MCP["middle"])
cs = into(Hc, cam_sdf)
g = dict(OPEN)
B = camera35.BTN
print("camera")
for f in ("middle", "ring", "pinky"):
    g = settle(g, f, cs, **lim)
g = settle(
    g, "index", cs, (-6, -25, 10, 5), (14, 70, 95, 60), target=inv(Hc, (-B[0], B[1], B[2] + 0.0010)), start=(4, 15, 45, 25)
)
g = settle(
    g,
    "thumb",
    cs,
    (-50, -40, -50, -10, -10),
    (40, 50, 50, 50, 60),
    target=inv(Hc, (0.0420, 0.0262, 0.0520)),
    start=(-5, 0, 0, 10, 10),
)
CAM = g
PRESS = settle(
    g,
    "index",
    lambda P: np.full(len(P), 0.05),
    (-6, -25, 10, 5),
    (14, 70, 95, 60),
    target=inv(Hc, (-B[0], B[1], B[2] - 0.0022)),
    start=g["index"],
)
WC, WR = A3(0, -0.49, -0.363), 0.1788
t25 = math.radians(25)
AX, UPW = A3(0, math.cos(t25), math.sin(t25)), A3(0, -math.sin(t25), math.cos(t25))


def rim(P):
    q = P - WC
    h = q @ AX
    return np.hypot(np.linalg.norm(q - h[:, None] * AX, axis=1) - WR, h) - 0.0128


def wheel_place(ang=56, slant=14, lift=0.62):
    a = math.radians(ang)
    er = A3(math.sin(a), 0, 0) + UPW * math.cos(a)
    w = A3(-math.cos(a), 0, 0) + UPW * math.sin(a)
    n = unit(-er * lift - AX * 0.78)
    d = np.cross(w, n)
    s = math.radians(slant)
    return place(d * math.cos(s) + w * math.sin(s), n, WC + er * WR - n * 0.0128, (0.070, -0.003, 0.0125))


Hw = wheel_place()
ws = into(Hw, rim)
g = dict(OPEN)
print("wheel")
for f in FING:
    g = settle(g, f, ws, **lim)
a = math.radians(27)
g = settle(
    g,
    "thumb",
    ws,
    (-45, -45, -40, -5, -5),
    (35, 45, 40, 45, 50),
    target=inv(Hw, WC + (A3(math.sin(a), 0, 0) + UPW * math.cos(a)) * (WR - 0.004) + AX * 0.0125),
    start=(5, -10, 0, 8, 8),
)
DRV = g
# ------------------------------------------------------------------ where things are held (real world coordinates; +X is her left)
POLE = A3(0.55, 0.25, -1)
S = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph))


def left(K, ang=TOR, pole=POLE, sho=SHO):
    H = K @ Ht
    b, w = arm(H, pole, sho)
    b.update(hand_frames(H, ang))
    b["bend"] = w
    return b


def right(K, ang=CAM, pole=POLE, sho=SHO):
    H = flip(K) @ Hc
    b, w = arm(H, pole, sho)
    b.update(hand_frames(H, ang))
    b["bend"] = w
    return b


T_REST = K4((0.248, -0.465, -0.192), 6, 0, -8)
C_REST = K4((-0.262, -0.480, -0.235), 10, -6, 17)
PT = A3(0.95, 0.30, -0.55)
bind = {"l": left(T_REST, TOR, PT), "r": right(C_REST)}
print("wrist bend at rest", {s: round(bind[s]["bend"]) for s in "lr"})
# ------------------------------------------------------------------ meshes
rig = Arms(bind)
parts = []


def build_arm(sd, ang, solid, seed):
    mir = sd == "r"
    bf = bind[sd]
    H = bf["hand"]
    back = np.linalg.inv(H[:3, :3]) @ (-bf["twist"][:3, 0])
    fld = sculpt(ang, back, solid, vox=0.0011 if FAST else 0.0008)
    sk = fld.mesh("glove", 5750)
    Wd = weights(sk, fld)
    W = top4(Wd[sk.idx])
    P, N = sk.P.astype(float), sk.N.astype(float)
    o = sk.o
    J = fld.J
    # colour: rubbed pale on knuckles and tips, dark in the creases, a little uneven all over
    worn = np.zeros(len(P))
    dark = np.zeros(len(P))
    for f in FING:
        q, tip = J[f]
        for k, (r, am) in enumerate(((0.010, 0.8), (0.0085, 0.7), (0.007, 0.35))):
            c = q[k][0] - q[k][1][:, 2] * RAD[f][k]
            worn += am * np.exp(-((np.linalg.norm(P - c, axis=1) / r) ** 2))
        worn += 0.55 * np.exp(-((np.linalg.norm(P - tip, axis=1) / 0.009) ** 2))
        for k in (1, 2):
            c = q[k][0] + (q[k - 1][1][:, 2] + q[k][1][:, 2]) * 0.5 * RAD[f][k]
            dark += 0.6 * np.exp(-((np.linalg.norm(P - c, axis=1) / 0.0055) ** 2))
    mott = 0.5 + 0.5 * np.sin(P[:, 0] * 150 + 2 * np.sin(P[:, 1] * 90)) * np.sin(P[:, 1] * 130 + P[:, 2] * 170 + 1)
    C = blend(LEA * 0.94, LEA * 1.08, mott)
    C = blend(C, LEA_W, np.clip(worn, 0, 1) * 0.75)
    C = blend(C, LEA_D, np.clip(dark + 0.5 * sstep(-0.012, -0.030, P @ np.array([1, 0, 0])), 0, 0.8))
    rs = np.random.RandomState(seed)
    tide = np.zeros(len(P))
    grease = np.zeros(len(P))
    scuff = np.zeros(
        len(P)
    )  # a winter of use: salt lines where wet leather dried, grease where she grips, scuffs over the knuckles
    for _ in range(5):
        c = P[rs.randint(len(P))]
        r_ = rs.uniform(0.010, 0.021)
        d = np.linalg.norm((P - c) * (1 + 0.35 * np.sin(P[:, [1, 2, 0]] * 140 + rs.uniform(0, 6))), axis=1)
        tide += 0.55 * np.exp(-(((d - r_) / 0.0011) ** 2)) * (0.35 + 0.65 * (np.sin(P @ rs.uniform(-1, 1, 3) * 260) > -0.3))
        grease += 0.10 * (d < r_)
    for f in ("thumb", "index", "middle"):
        if f in J:
            grease += 0.55 * np.exp(-((np.linalg.norm(P - J[f][1], axis=1) / 0.013) ** 2))
    q_ = P @ np.linalg.qr(rs.normal(size=(3, 3)))[0]
    scuff = (
        np.clip(np.sin(q_[:, 0] * 820 + 3 * np.sin(q_[:, 1] * 160)) * np.sin(q_[:, 1] * 210 + q_[:, 2] * 330) - 0.72, 0, 1)
        * 3.2
        * np.clip(worn * 1.3 + 0.15, 0, 1)
    )
    C = blend(C, LEA_D * 0.8, np.clip(grease, 0, 0.75))
    C = blend(C, lin("9D968A"), np.clip(tide * 0.55 + scuff * 0.6, 0, 0.6))
    set_tint(o, C[sk.idx], "leather")
    names = BONES
    groups(o, names, W, sd)
    put(o, H, mir, N[sk.idx])
    out = [(o, "glove")]
    b = seams(fld, SEAM, THREAD)
    hb = glove_hem(fld, back, SEAM * 0.9, THREAD)
    n0 = len(b.v)
    b.v += hb.v
    b.f += [tuple(i + n0 for i in f) for f in hb.f]
    b.c += hb.c
    so = raw("stitch", b.v, b.f, b.c, "leather")
    idx = [sk.kd.find(tuple(v))[1] for v in b.v]
    groups(so, names, top4(Wd[idx]), sd)
    put(so, H, mir)
    out.append((so, "stitch"))
    path = Path(bf)
    cu, W = cuff(path, H, KNIT_D, KNIT)
    groups(cu, ABN, W, sd)
    put(cu, None, mir)
    out.append((cu, "cuff"))
    sl, W, grid = sleeve(path, seed, (OLV, OLV_D, OLV_W))
    groups(sl, ABN, W, sd)
    put(sl, None, mir)
    out.append((sl, "sleeve"))
    st, W, (p, n, w) = strap(path, grid, OLV * 1.06, OLV_W, OLV_D)
    groups(st, ABN, W, sd)
    put(st, None, mir)
    out.append((st, "strap"))
    pm = p * A3(-1, 1, 1) if mir else p
    nm = n * A3(-1, 1, 1) if mir else n
    sb = stud(pm, nm)
    groups(sb, ABN, np.tile(w, (len(sb.data.vertices), 1)), sd)
    out.append((sb, "stud"))
    for q, nme in out:
        q.name = f"{nme}_{sd}"
        rig.attach(q)
        parts.append(q)
        print(f"  {q.name}: {tris(q)}")


build_arm("l", TOR, ts, 3)
build_arm("r", CAM, cs, 8)


# ------------------------------------------------------------------ clips
def lerpK(A, B_, t):
    return np.array(
        Matrix.Translation(V(A[:3, 3]).lerp(V(B_[:3, 3]), t))
        @ Matrix(A.tolist()).to_quaternion().slerp(Matrix(B_.tolist()).to_quaternion(), t).to_matrix().to_4x4()
    )


def jig(K, at=(0, 0, 0), x=0, y=0, z=0):
    M = K4(at, x, y, z)
    return np.block([[M[:3, :3] @ K[:3, :3], (K[:3, 3] + M[:3, 3])[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])


def wig(ang, t, am=1.0):
    """Small live movements: fingers settle and shift their hold one after the other."""
    o = dict(ang)
    for i, f in enumerate(FING):
        a, b, c, d = ang[f]
        w = am * (S(t, 1, 0.13 * i) + 0.6 * S(t, 2, 0.21 * i + 0.1))
        o[f] = (a, b - 1.2 * max(0, w), c - 1.6 * max(0, w), d - 1.0 * max(0, w))
    a = ang["thumb"]
    o["thumb"] = (a[0] + 0.8 * am * S(t, 1, 0.4), a[1], a[2], a[3] + 1.4 * am * S(t, 2, 0.7), a[4])
    return o


def rest(t):
    lift = max(0, S(t, 1, 0.30)) ** 4
    ci = dict(wig(CAM, t))
    a = ci["index"]
    ci["index"] = (a[0], a[1] - 3 * lift, a[2] - 5 * lift, a[3] - 3 * lift)
    return {
        "l": left(
            jig(T_REST, (0.0012 * S(t, 2, 0.1), 0, 0.0034 * S(t, 1, -0.12)), 0.9 * S(t, 1, 0.1), 0, 0.8 * S(t, 2, 0.3)),
            wig(TOR, t),
            PT,
        ),
        "r": right(jig(C_REST, (0.0012 * S(t, 1, 0.3), 0, 0.0036 * S(t)), 0.8 * S(t, 1, -0.12), 0.5 * S(t, 1, 0.2), 0), ci),
    }


T_LOW, C_LOW = K4((0.20, -0.40, -0.36), 10, 8, -6), K4((-0.22, -0.40, -0.42), 24, -12, 20)
C_EYE = K4(A3(0, -0.052, 0.002) - np.array(camera35.FINDER))
T_EYE = K4((0.030, -0.185, -0.128), -4, 0, 6)
S_EYE = SHO + A3(0, 0.12, -0.22)  # with the camera at her eye the shoulders give way (never on screen)


def least(at):
    best = None
    for x in range(-30, 31, 10):
        for z in range(-40, 61, 10):
            for y in range(-60, 61, 20):
                K = K4(at, x, y, z)
                H = K @ Ht
                w = arm(H, easy_pole(H, S_EYE), S_EYE)[1] + 0.5 * abs(x) + 0.4 * abs(z) + 0.2 * abs(y)
                if best is None or w < best[0]:
                    best = (w, K, (x, y, z))
    print("  torch under the lens turned", best[2])
    return best[1]


T_EYE = least((0.020, -0.185, -0.128))
PE = easy_pole(flip(C_EYE) @ Hc, S_EYE)
PL = easy_pole(T_EYE @ Ht, S_EYE)


def up(u):
    k = ease(u**0.8)
    a = ease(min(1, u * 1.15) ** 0.8)
    arc = math.sin(math.pi * k)
    Kc = jig(lerpK(C_LOW, C_EYE, k), (-0.030 * arc, -0.045 * arc, 0))
    return {
        "l": left(
            jig(lerpK(T_LOW, T_EYE, a), (0.03 * math.sin(math.pi * a), -0.03 * math.sin(math.pi * a), 0)),
            TOR,
            PT * (1 - a) + PL * a,
            SHO + (S_EYE - SHO) * a,
        ),
        "r": right(Kc, CAM, POLE * (1 - k) + PE * k, SHO + (S_EYE - SHO) * k),
    }


def hold(t, press=0, kick=0):
    d = (0.0010 * S(t, 1, 0.25), 0.004 * kick, 0.0014 * S(t) + 0.0035 * kick)
    e = (-0.35 * S(t, 1, 0.1) - 1.6 * kick, 0.25 * S(t, 2, 0.4), 0.2 * S(t, 1, 0.6))
    return {"l": left(jig(T_EYE, d, *e), TOR, PL, S_EYE), "r": right(jig(C_EYE, d, *e), mix(CAM, PRESS, press), PE, S_EYE)}


def on_wheel(t, ph):
    H = wheel_place(56 + 1.0 * S(t, 1, ph))
    a = mix(DRV, OPEN, 0.035 + 0.035 * S(t, 2, ph))
    a = dict(a)
    b, w = arm(H, A3(0.75, 0.35, -1))
    b.update(hand_frames(H, a))
    b["bend"] = w
    return b


def drive(t):
    return {"l": on_wheel(t, 0), "r": on_wheel(t, 0.5)}


T_OUT = K4((0.085, -0.585, -0.150), -14, 0, 8)
S_OUT = SHO + A3(-0.02, -0.10, 0.01)


def reach(u):
    k = ease(u / 0.34) if u < 0.5 else 1 - ease((u - 0.54) / 0.40)
    push = math.exp(-(((u - 0.43) / 0.05) ** 2))
    q = rest(0)
    M = jig(lerpK(T_REST, T_OUT, k), (0, -0.022 * push, 0.026 * math.sin(math.pi * k)))
    q["l"] = left(M, mix(TOR, POINT, ease(k * 1.3)), PT, SHO + (S_OUT - SHO) * k)
    return q


T_RUN, C_RUN = K4((0.190, -0.375, -0.272), -2, 6, -8), K4((-0.212, -0.375, -0.312), 16, -8, 16)


def run(t):
    o = {}
    b = S(t, 2, 0.15)
    for s, K, m in (("l", T_RUN, 1), ("r", C_RUN, -1)):
        a = m * S(t)
        M = jig(K, (-0.022 * m * (a + 0.3), -0.062 * a, 0.052 * a + 0.010 * b), -13 * a, 0, -5 * a * m)
        o[s] = (left if s == "l" else right)(
            M, wig(TOR if s == "l" else CAM, t, 0.6), A3(0.55, 0.55, -1), SHO + A3(0, -0.020 * a, 0.006 * b)
        )
    return o


N = 120
rig.clip("rest", [rest(i / N) for i in range(N + 1)])
rig.clip("raise_camera", [up(i / 13.5) for i in range(14)] + [up(1)])
N = 90
rig.clip("hold_camera", [hold(i / N) for i in range(N + 1)])
rig.clip(
    "press_shutter",
    [hold(0, *v) for v in ((0, 0), (0.6, 0), (1, 0), (1, 0.9), (1, 0.55), (0.8, 0.25), (0.45, 0.08), (0.15, 0), (0, 0), (0, 0))],
)
N = 90
rig.clip("drive", [drive(i / N) for i in range(N + 1)])
rig.clip("reach_out", [reach(i / 18) for i in range(19)])
rig.clip("run", [run(i / 18) for i in range(19)])
for nme, p in (
    ("rest", rest(0)),
    ("raised", up(1)),
    ("drive", drive(0)),
    ("reach", reach(0.43)),
    ("run", run(0.25)),
    ("run2", run(0.75)),
):
    print(
        f"  {nme}: wrist bend left {p['l']['bend']:.0f} right {p['r']['bend']:.0f}, forearm roll left {p['l']['roll']:.0f} right {p['r']['roll']:.0f}"
    )
rig.set()


def grip(name, s, K):
    e = link(bpy.data.objects.new(name, None))
    e.empty_display_size = 0.03
    e.parent = rig.o
    e.parent_type = "BONE"
    e.parent_bone = "hand_" + s
    bpy.context.view_layer.update()
    e.matrix_world = Matrix(K.tolist())
    bpy.context.view_layer.update()


grip("grip_r", "r", C_REST)
grip("grip_l", "l", T_REST)


# ------------------------------------------------------------------ pictures with the real camera, torch and car
def pictures(name, objs, *_):
    cam, co = stage()
    pv = f"{ROOT}/art/previews/hands_"
    pr = []

    def props_on(bs, e):
        for b in bs:
            b.parent = bpy.data.objects[e]
            b.matrix_parent_inverse = Matrix.Identity(4)
            pr.append(b)

    b1, b2 = camera35.build()
    fl = flashlight.build()
    common._paint([b1, b2, fl], False, 1, False)
    keep_parent(b2, b1)
    props_on([b1], "grip_r")
    props_on([fl], "grip_l")
    pr.append(b2)
    want = lambda n: not ONLY or any(n.startswith(w) for w in ONLY.split(","))
    F0, F1 = (0, 0, 0), (0, -1, 0)
    for lab, clip_, fr, pos, tgt, lens in (
        ("rest", "rest", 0, F0, F1, 0),
        ("raise4", "raise_camera", 4, F0, F1, 0),
        ("raise8", "raise_camera", 8, F0, F1, 0),
        ("raise14", "raise_camera", 14, F0, F1, 0),
        ("reach", "reach_out", 8, F0, F1, 0),
        ("run5", "run", 5, F0, F1, 0),
        ("run13", "run", 13, F0, F1, 0),
        ("gripl", "rest", 0, (0.02, -0.06, 0.02), (0.20, -0.40, -0.21), 45),
        ("griplo", "rest", 0, (-0.10, -0.62, -0.12), (0.20, -0.38, -0.22), 45),
        ("griplb", "rest", 0, (0.55, -0.45, -0.02), (0.21, -0.38, -0.23), 45),
        ("gripr", "rest", 0, (0.02, -0.10, 0.06), (-0.25, -0.42, -0.21), 45),
        ("griprf", "rest", 0, (-0.40, -0.95, -0.06), (-0.25, -0.40, -0.21), 45),
        ("griprs", "rest", 0, (-0.72, -0.34, -0.02), (-0.27, -0.39, -0.22), 45),
        ("holdf", "hold_camera", 0, (-0.45, -0.75, 0.12), (0, -0.12, -0.06), 45),
    ):
        if not want(lab):
            continue
        rig.set(clip_, fr)
        snap(cam, co, pv + lab + ".png", pos, tgt, 0 if lens else 64, lens or 50)
    for o in pr:
        o.hide_render = True
    if want("drive"):
        bpy.ops.import_scene.gltf(filepath=f"{ROOT}/public/models/car.glb")
        new = [o for o in bpy.context.selected_objects]
        bpy.context.view_layer.update()
        e = bpy.data.objects["at_eye"].matrix_world.translation.copy()
        for o in new:
            if o.name.startswith(("col_", "glass")):
                o.hide_render = True
            if o.parent is None:
                o.location = o.location - e
        l = bpy.data.lights.new("in", "POINT")
        l.energy = 4
        lo = link(bpy.data.objects.new("in", l))
        lo.location = (-0.2, 0.0, 0.05)
        rig.set("drive", 0)
        snap(cam, co, pv + "drive.png", F0, F1, 64)
        snap(cam, co, pv + "drive_down.png", F0, (0, -1, -0.62), 64)
        snap(cam, co, pv + "drive_close.png", (0.05, -0.05, 0.02), (0.13, -0.50, -0.26), lens=42)
        snap(cam, co, pv + "drive_side.png", (0.62, -0.30, -0.05), (0.05, -0.42, -0.28), lens=38)


common.render = pictures
finish("hands", budget=26000, samples=16 if FAST else 64, ground=False, clips=True, views=())
# ------------------------------------------------------------------ arm_l and arm_r belong to the game: their constant channels are taken out of the file again
import json, struct

P_ = f"{ROOT}/public/models/hands.glb"
b_ = open(P_, "rb").read()
n_ = struct.unpack("<I", b_[12:16])[0]
j_ = json.loads(b_[20 : 20 + n_])
own = {i for i, q in enumerate(j_["nodes"]) if q.get("name") in ("root", "arm_l", "arm_r", "hands_rig")}
for a_ in j_["animations"]:
    a_["channels"] = [c for c in a_["channels"] if c["target"].get("node") not in own and c["target"]["path"] != "scale"]
t_ = json.dumps(j_, separators=(",", ":")).encode()
t_ += b" " * (-len(t_) % 4)
rest_ = b_[20 + n_ :]
open(P_, "wb").write(
    b"glTF" + struct.pack("<II", 2, 20 + len(t_) + len(rest_)) + struct.pack("<I", len(t_)) + b"JSON" + t_ + rest_
)
from _slim import slim

slim(P_, 0.00025, 0.00004)  # these are looked at from 40 cm: much finer than the figures
