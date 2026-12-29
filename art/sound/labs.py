"""Area 2, the Labs. Run from the sound-work folder: python -X utf8 labs.py [group ...]
Sources: ../sound-src (as for b1..b5) and ../agent-sound/usc (USC library, CC0; list in art/refs/sound.md)."""

from lib import *
import inst
from scipy.signal import find_peaks

ONLY = set(sys.argv[1:])
W = lambda n: not ONLY or n in ONLY
U = lambda p, a=None, b=None: src("../agent-sound/usc/" + p, a, b)
M = lambda p: mono(load(F(p)))


def seg(x, a, b, i=0.003, o=0.03):
    return fade(x[int(a * SR) : int(b * SR)], i, o)


def N(x, p=-3, r=None):
    return norm(x, p, r)


def hit(x, t, w=0.12, pre=0.006):
    """cut so that it starts on the strongest rise near t seconds"""
    a = max(0, int((t - w) * SR))
    e = uniform_filter1d(np.abs(x[a : int((t + w) * SR), 0]), 96)
    k = a + int(np.argmax(e))
    th = e.max() * 0.12
    j = k - a
    while j > 0 and e[j] > th:
        j -= 1
    return x[max(0, a + j - int(pre * SR)) :]


def tonal(x, L, tones, w=1.2, floor=None):
    """only the tones of a hum, no noise between them; circular, so it loops by itself. tones: list of (Hz, dB)"""
    n = int(round(L * SR))
    X = np.fft.rfft(x[:n, 0])
    f = np.fft.rfftfreq(n, 1 / SR)
    G = np.zeros(len(f))
    for t in tones:
        hz, g = t if isinstance(t, tuple) else (t, 0)
        G = np.maximum(G, 10 ** (g / 20) * np.exp(-0.5 * ((f - hz) / w) ** 2))
    if floor is not None:
        G = np.maximum(G, 10 ** (floor / 20))
    return np.fft.irfft(X * G, n)[:, None]


def mains(x, L, tones):
    """a mains hum rebuilt from the recording: its own tones, each at the wanted level, standing perfectly still over the loop"""
    n = int(round(L * SR))
    X = np.fft.rfft(x[:n, 0])
    Y = np.zeros_like(X)
    for hz, g in tones:
        k = int(round(hz * L))
        Y[k] = np.exp(1j * np.angle(X[k])) * 10 ** (g / 20) * n / 40
    return np.fft.irfft(Y, n)[:, None]


def end(x, th=-52):  # no silent tail
    m = np.abs(x).max(1)
    e = uniform_filter1d(m, 960)
    i = np.where(e > e.max() * 10 ** (th / 20))[0]
    return x[: min(len(x), i[-1] + int(0.06 * SR))]


def thump(f=60, d=0.09, n=0.4, sweep=25):
    t = np.arange(int(n * SR)) / SR
    return (np.sin(2 * np.pi * (f * t + sweep * d * (1 - np.exp(-t / d)))) * np.exp(-t / d) * np.minimum(1, t / 0.003))[:, None]


def ar(n, a, r):
    t = np.arange(int(n * SR)) / SR
    return (np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (n - t) / r)))[:, None]


_room = room


def room(x, *a, **k):
    return _room(fade(x, 0, 0.09), *a, **k)  # layers cut off by mix() must not click


_save = save


def save(name, x, kb=80, looped=None):
    _save(name, x if looped else fade(end(x), 0, 0.05), kb, looped)


E60 = src("GOLD_TAPE_32*/G32-17*", 12.4, 17.0)
SW = lambda: hit(M("oga-sfx*/*switch on.wav"), 0.5)
SO = lambda: trim(M("oga-sfx*/*switch off.wav"), -30)
CK = [(4.37, 0.35), (6.5, 0.35), (8.2, 0.3), (10.5, 0.45), (15.85, 0.4), (19.55, 0.4)]
CLIK = lambda i: fade(hit(U("*MECHClik*"), CK[i][0])[: int(CK[i][1] * SR)], 0.0005, 0.1)

if W("steps"):
    tile = gate(U("R10-05*", 0, 14), 16, pc=25, k=1.8)
    small = gate(U("R30-17*", 2.2, 12), 18, pc=25, k=1.8)
    grit = trim(M("oga-different-steps*/gravel.ogg"))
    pk = [1.57, 2.42, 3.26, 4.05, 4.8]
    lo = [1.1, 2.2, 4.3, 5.35, 6.45]
    for i in range(5):
        a = hp(hit(tile, pk[i]), 90)[: int(0.34 * SR)]
        b = hit(small, lo[i])[: int(0.3 * SR)]
        g = hp(grit, 1500)[int((0.05 + 0.13 * i) * SR) :][: int(0.16 * SR)]
        y = mix(
            0.42,
            (N(fade(a, 0.001, 0.12)), 0, 0),
            (N(fade(hp(a, 1200), 0.0005, 0.1)), 0, -5),
            (N(fade(b, 0.001, 0.12)), 0.001, -9),
            (N(fade(g, 0.01, 0.08)), 0.02, -13),
        )
        y = eq(eq(lp(y, 8500, 2), 1500, 3), 200, -2)
        save(f"step_tile_{i+1}", N(fade(trim(y, -40), 0.001, 0.12), -4, -19), 64)
    gl = gate(U("GLASBrk*", 0, 60), 20, pc=20)
    gc = gate(U("GLASCrsh*"), 16, pc=20)
    r = np.random.default_rng(11)
    P = []
    for x in (gl, gc):
        e = np.abs(uniform_filter1d(np.abs(x[:, 0]), 64))
        k, _ = find_peaks(e, height=e.max() * 0.05, distance=int(0.02 * SR))
        P += [(x, int(j)) for j in k if j + 4000 < len(x)]
    print("glass grains", len(P))
    for i in range(3):
        G = [(N(hit(small, lo[i])[: int(0.25 * SR)]), 0, -2)]
        for c, m, s, g0 in ((0.02, 13, 0.028, 0), (0.17, 17, 0.05, -3)):
            for _ in range(m):
                x, j = P[r.integers(len(P))]
                z = x[max(0, j - 90) : j + int(r.uniform(0.012, 0.06) * SR)]
                z = N(fade(hp(rate(z, r.uniform(0.62, 1.05)), 700), 0.0004, 0.01))
                G.append((z, max(0, c + r.normal(0, s)), g0 - r.uniform(2, 17)))
        G.append((N(fade(rate(M(f"oga-100-cc0-sfx-2/sfx100v2_glass_0{(2,3,6)[i]}.ogg"), 0.8), 0.001, 0.2)), 0.06, -16))
        y = lp(mix(0.75, *G), 8500, 2)
        save(f"glass_crunch_{i+1}", N(fade(y, 0.001, 0.2), -5, -20), 72)
if W("tube"):
    # the iron ballast: 120 Hz and its row of harmonics, the edge of the sound between 500 and 1500 Hz
    lv = [0, -3, -3, -7, -4, -9, -7, -11, -9, -13, -12, -16, -15, -19, -18, -22, -22, -26]
    b = mains(E60, 4.0, [(120 * (k + 1), g - 3) for k, g in enumerate(lv)] + [(60, -14), (180, -20), (300, -19)])
    t = np.arange(len(b)) / SR
    b = (
        b
        * (
            1
            + 0.05 * np.sin(2 * np.pi * t * 0.5)
            + 0.035 * np.sin(2 * np.pi * t * 2.25 + 1)
            + 0.03 * np.sin(2 * np.pi * t * 7.5 + 2)
        )[:, None]
    )
    save("tube_buzz", level(b, -28), 56, 4.0)
    loud = eq(np.tile(b, (2, 1)), 900, 4, 0.7)
    for i, (T, c) in enumerate(
        (([0, 0.21, 0.62], (3, 4, 3)), ([0, 0.09, 0.47, 0.58, 1.02], (5, 3, 4, 3, 5)), ([0, 0.34], (4, 3)))
    ):
        P = []
        for k, t in enumerate(T):
            P.append((N(rate(CLIK(c[k]), 1.55 + 0.12 * ((k * 7 + i) % 4))), t, -2 - 3 * (k % 3)))
            d = 0.05 + 0.05 * ((k + i) % 3)
            if k < len(T) - 1:
                P.append((N(loud[int(0.4 * k * SR) :][: int(d * SR)] * ar(d, 0.002, 0.03)), t + 0.004, -11))
        e = T[-1]
        P.append((N(loud[: int(1.1 * SR)] * ar(1.1, 0.05, 0.95) ** 1.5), e + 0.004, -12))
        y = lp(mix(e + 1.15, *P), 9000, 2)
        save(f"tube_start_{i+1}", N(fade(y, 0.0005, 0.3), -6, -24), 64)
if W("power"):
    slam = trim(M("oga-100-cc0-metal*/metal_slam_01.ogg"), -30)
    jail = gate(U("DOORPrisn_Jail*", 6.3, 8.0), 16, pc=20)
    bang = hit(jail, 0.23)
    mb = trim(M("oga-metal-int*/x/*/metal_button_press2.wav"), -35)
    y = mix(
        1.5,
        (N(rate(SO(), 0.5)), 0, -9),
        (N(rate(SW(), 0.42)), 0.13, 0),
        (N(lp(rate(slam, 0.7), 2600, 2)), 0.132, -3),
        (N(rate(mb, 0.6)), 0.135, -6),
        (N(thump(58, 0.07)), 0.135, -5),
    )
    save("breaker_on", N(fade(room(y, 0.35, -19, 3500), 0.001, 0.4), -3, -16), 80)
    r = np.random.default_rng(3)
    P = [(N(rate(bang[: int(1.0 * SR)], 0.8)), 0.30, 0), (N(rate(slam, 0.6)), 0.30, -2), (N(thump(48, 0.12, 0.6)), 0.30, -3)]
    for k in range(7):
        P.append(
            (N(rate(SW() if k % 2 else SO(), r.uniform(0.45, 0.75))), 0.0 + 0.047 * k + r.uniform(0, 0.012), -5 - r.uniform(0, 5))
        )
    sp = hp(src("SSE_Library_ELECTRICITY/*Huge_hiss*", 2.85, 4.4), 300)
    P.append((N(fade(lp(sp[: int(0.2 * SR)], 6500, 2), 0.001, 0.12)), 0.36, -8))
    P.append((N(fade(lp(sp[int(0.3 * SR) : int(0.37 * SR)], 6000, 2), 0.001, 0.04)), 0.66, -15))
    hum = np.tile(tonal(E60, 4.0, [(120 * k, -1 * k) for k in range(1, 8)], 1.5), (1, 1))
    d = warp(hum, np.linspace(1, 0.3, int(1.1 * SR)))
    P.append((N(d * ar(len(d) / SR, 0.02, 1.0) ** 1.6), 0.34, -13))
    save("breaker_trip", N(fade(room(mix(2.0, *P), 0.5, -17, 3000), 0.001, 0.6), -3, -15), 80)
    hum = np.tile(
        mains(E60, 4.0, [(60, -6)] + [(120 * k, -1.5 * (k - 1) - (3 if k % 2 == 0 else 0)) for k in range(1, 12)]), (2, 1)
    )
    w = 1 - 0.72 * np.exp(-np.arange(int(3.4 * SR)) / SR / 0.75)
    g = warp(hum, w)
    g = g * (np.clip(np.arange(len(g)) / SR / 2.0, 0, 1) ** 1.5)[:, None]
    il = lp(gate(U("*Iron_lung_start*", 0.35, 4.0), 12, pc=10), 900, 2)
    il = il * np.clip(np.linspace(0, 1.6, len(il)), 0, 1)[:, None]
    far = lambda x, l=1900: room(lp(x, l, 2), 1.0, -6, 1600, pre=0.02)
    P = [(N(g), 0, -1), (N(il), 0, -8)] + [
        (N(far(rate(SW(), q))), t, v) for t, q, v in ((0.55, 0.8, -13), (1.35, 0.62, -9), (1.62, 0.7, -12), (2.3, 0.5, -7))
    ]
    y = mix(3.5, *P)
    save("power_up", N(fade(y, 0.05, 0.9), -4, -19), 80)
if W("doors"):
    so = trim(M("oga-100-cc0-metal*/metal_open_01.ogg"), -35)
    sd = gate(U("G31-15*", 2.6, 5.2), 16, pc=15)
    jq = gate(U("DOORPrisn_Jail*", 4.85, 6.42), 18, pc=8)
    sq = rate(jq, 0.86)
    y = mix(
        2.6,
        (N(rate(so, 0.72)), 0, -2),
        (N(seg(hit(sd, 0.8), 0, 0.35)), 0.03, -5),
        (N(fade(sq[: int(1.75 * SR)], 0.12, 0.5)), 0.34, -6),
        (N(fade(lp(rate(jq, 0.5), 420)[: int(1.8 * SR)], 0.2, 0.6)), 0.32, -12),
        (N(lp(rate(trim(M("oga-100-cc0-metal*/metal_slam_01.ogg"), -30), 0.6), 900)), 2.02, -13),
    )
    save("door_steel", N(fade(room(y, 0.3, -20, 3500), 0.001, 0.3), -4, -19), 80)
    lk = gate(U("G31-39*", 4.3, 7.8), 18, pc=18)
    lk = hp(lk, 110)
    k26 = trim(M("oga-202*/Key_Lock_Door_26.wav"), -35)
    k26 = hp(k26, 150)
    a = lk[int(1.45 * SR) : int(3.2 * SR)]
    H = []
    e = uniform_filter1d(np.abs(a[:, 0]), 480)
    q, _ = find_peaks(e, height=e.max() * 0.3, distance=int(0.1 * SR))
    print("rattle", q / SR)
    for j, p in enumerate(q[:7]):
        H.append((N(rate(seg(k26, 0, 0.1), 0.8 + 0.1 * (j % 3))), max(0, p / SR - 0.012), -5 - 2 * (j % 3)))
    save("door_locked", N(fade(trim(mix(1.8, (N(eq(a, 180, -4)), 0, 0), *H), -38), 0.002, 0.2), -4, -19), 72)
    mb = trim(M("oga-metal-int*/x/*/metal_button_press2.wav"), -35)
    bz = tonal(E60, 4.0, [(120 * k, -1 * k) for k in range(1, 9)], 2)
    y = mix(
        1.1,
        (N(rate(SO(), 0.95)), 0, -8),
        (N(bz[: int(0.17 * SR)] * ar(0.17, 0.004, 0.02)), 0.015, -15),
        (N(rate(mb, 0.62)), 0.185, 0),
        (N(rate(SW(), 0.5)), 0.187, -4),
        (N(thump(66, 0.05)), 0.19, -6),
        (N(rate(CLIK(4), 0.6)), 0.33, -16),
    )
    save("door_unlock", N(fade(room(y, 0.35, -18, 3000), 0.001, 0.35), -3, -17), 72)
    pl = gate(U("G39-14*", 2.5, 13), 16, pc=20)
    mo = U("DOORElec*", 14.8, 20.5)
    mo = gate(hp(mo, 60), 14, pc=2, k=1.0)
    sl = gate(U("G31-45*", 6.1, 9.0), 12, pc=4)
    slam = trim(M("oga-100-cc0-metal*/metal_slam_01.ogg"), -30)
    m = lp(rate(mo[: int(3.4 * SR)], 0.82), 2100, 2)
    s2 = lp(rate(sl, 0.86), 1500, 2)
    y = mix(
        4.4,
        (N(rate(SO(), 0.6)), 0, -8),
        (N(rate(slam, 0.75)), 0.12, -5),
        (N(lp(rate(seg(hit(pl, 2.0), 0, 0.35), 0.55), 2200)), 0.42, -4),
        (N(lp(rate(seg(hit(pl, 4.9), 0, 0.3), 0.6), 2000)), 0.63, -8),
        (N(fade(m[: int(2.95 * SR)], 0.12, 0.25)), 0.62, -8),
        (N(fade(s2[: int(2.8 * SR)], 0.3, 0.4)), 0.8, -3),
        (N(rate(slam, 0.5)), 3.52, -2),
        (N(thump(50, 0.09)), 3.53, -6),
        (N(rate(SW(), 0.55)), 3.72, -10),
    )
    save("sealed_open", N(fade(room(y, 0.5, -19, 2500), 0.001, 0.4), -3, -17), 80)
if W("small"):
    k = lambda i: trim(hp(M(f"oga-202*/Key_Lock_Door_{i}.wav"), 250), -36)
    y = mix(
        0.75, (N(rate(k(35), 0.8)), 0, -6), (N(rate(k(13), 0.85)[: int(0.6 * SR)]), 0.07, -1), (N(rate(CLIK(3), 1.9)), 0.02, -10)
    )
    save("key_take_1", N(fade(lp(y, 7500, 2), 0.001, 0.2), -6, -23), 64)
    a = k(42)
    cl = hit(a, 1.02, 0.15)
    y = mix(
        1.15,
        (N(a[: int(0.62 * SR)]), 0, -5),
        (N(rate(cl[: int(0.4 * SR)], 0.8)), 0.62, 0),
        (N(rate(trim(M("oga-metal-int*/x/*/metal_button_press1.wav"), -35), 0.9)), 0.625, -9),
    )
    save("key_turn", N(fade(y, 0.001, 0.2), -4, -20), 64)
    pg = [hp(M(f"oga-various*/Paper Sound - {i}.wav"), 160) for i in (2, 1)]
    bf = [trim(M(f"oga-50*/bookFlip{i}.ogg"), -34) for i in (2, 3)]
    for i in (0, 1):
        save(
            f"book_page_{i+1}",
            N(
                fade(
                    lp(mix(0.62, (N(rate(trim(pg[i], -34), 0.86)), 0, 0), (N(rate(bf[i], 0.8)), 0.1, -8)), 7500, 2), 0.015, 0.12
                ),
                -6,
                -23,
            ),
            64,
        )
    tr = gate(U("R19-49*", 4, 9), 18, prof=(3.6, 4.8), k=1.4)
    c = hit(tr, 2.73)
    t2 = gate(U("R19-49*", 73, 77.5), 16, pc=30)
    c2 = hit(t2, 1.72)
    save(
        "tape_click",
        N(
            fade(
                mix(
                    0.5,
                    (N(lp(c[: int(0.28 * SR)], 7000, 2)), 0, 0),
                    (N(rate(SO(), 0.7)), 0.004, -7),
                    (N(rate(c2[: int(0.2 * SR)], 0.8)), 0.0, -10),
                ),
                0.0005,
                0.12,
            ),
            -4,
            -19,
        ),
        64,
    )
    tp = U("R19-49*", 30, 36.4)
    tones = [(58.8 * q, -1.2 * q) for q in range(1, 9)] + [(372.1, -7), (191.8, -6)]
    t = tonal(tp, 6.0, tones, 0.8)
    nz = lp(hp(gate(U("R19-49*", 20, 29), 14, pc=30), 300), 1500, 2)
    nz = loop(nz, 6.0, 1.0)
    tm = np.arange(int(6 * SR)) / SR
    sw = (0.72 + 0.28 * np.sin(2 * np.pi * tm / 2.0) ** 2)[:, None]
    P = [(level(t, -26) * sw, 0, 0), (level(nz, -50), 0, 0)]
    ml = gate(U("*MECHLock*", 1, 7), 20, pc=30)
    s_ = N(fade(lp(rate(seg(hit(ml, 2.95), 0, 0.08), 0.7), 2600), 0.001, 0.04))
    for j in range(3):
        P += [(s_, 0.4 + 2 * j, -31), (s_, 0.62 + 2 * j, -36)]
    save("tape_run", level(mix(6.0, *P), -28), 56, 6.0)
if W("mold"):
    lea = gate(U("R12-62*", 6, 40), 18, pc=25, k=2)
    sad = gate(U("R26-20*", 2.3, 11), 18, pc=20)
    bon = gate(U("R27-09*"), 20, pc=30)
    nut = gate(U("R21-39*", 38, 58), 20, pc=30)
    nu2 = gate(U("R21-39*", 80, 86), 16, pc=10)
    pl = gate(U("G39-14*", 2.5, 13), 18, pc=20)
    par = gate(U("CREAAvian*"), 16, pc=8)
    bat = gate(U("G12-35-*", 3, 11), 18, pc=12)
    gul = U("CREAMnstr*", 28, 36)
    fri = gate(U("METLFric*", 0, 12), 16, pc=20)
    drag = gate(U("R16-43*", 29, 46), 18, pc=15)
    scr = gate(U("R04-50*", 0.8, 7.2), 16, pc=10)
    squ = gate(U("R16-30*", 2.6, 7.2), 14, pc=8)
    # breathing: one breath in, one longer out, then nothing. Slowed to half, wet lips from a rubber plunger.
    hb = lp(hp(gate(U("*heavy_br*", 0.5, 4.2), 20, pc=20), 140), 2400, 2)
    i1 = rate(hb[int(0.36 * SR) : int(1.12 * SR)], 0.55)
    o1 = rate(hb[int(2.04 * SR) : int(2.98 * SR)], 0.42)
    o1 = lp(o1, 1300, 2)
    wet = lambda t, q: N(fade(lp(rate(seg(hit(pl, t), 0, 0.16), q), 1700, 2), 0.004, 0.06))
    y = mix(
        8,
        (N(fade(i1, 0.4, 0.25, 1.3), -6), 0.5, -4),
        (N(fade(o1, 0.35, 1.0, 1.2), -6), 2.55, 0),
        (wet(2.0, 0.7), 2.32, -15),
        (wet(4.9, 0.6), 2.44, -20),
        (wet(6.8, 0.8), 4.1, -19),
        (N(fade(rate(lp(seg(sad, 0.4, 1.6), 1200), 0.6), 0.4, 0.7)), 4.7, -20),
    )
    save("mold_breath", N(eq(y, 350, 3), -8, -26), 64, 8.0)
    # furniture over tiles: the leg sticks and slips, stops dead
    S_ = [(4.95, 2.55, 0.88), (9.4, 1.5, 0.62), (12.9, 2.75, 0.92), (0.9, 3.0, 0.78)]
    ends = [7.58, 11.2, 15.7, 3.4]
    for i, ((_, _, n), z) in enumerate(zip(S_, ends)):
        d = drag[int((z - n - 0.02) * SR) : int((z + 0.22) * SR)]
        m = len(d) / SR
        q = rate(seg(scr, [1.0, 2.05, 3.2, 5.3][i], [2.0, 2.95, 4.4, 6.3][i], 0.05, 0.1), 0.78)[: int(n * SR)]
        t = rate(squ[int([0.9, 1.7, 2.4, 0.5][i] * SR) :][: int(n * 1.0 * SR)], 0.62)[: int(n * SR)]
        st = np.clip(0.55 + 0.75 * np.sin(2 * np.pi * np.cumsum(np.linspace(17 + 3 * i, 9 + 2 * i, len(t))) / SR), 0.12, 1)[
            :, None
        ]
        y = mix(
            m + 0.05, (N(fade(d, 0.02, 0.12)), 0, 0), (N(fade(q, 0.03, 0.05)), 0.0, -5), (N(fade(t * st, 0.05, 0.03)), 0.0, -7)
        )
        y = eq(lp(y, 6500, 2), 420, 3)
        save(f"mold_scrape_{i+1}", N(fade(y, 0.012, 0.12), -4, -18), 72)
    r = np.random.default_rng(5)
    C = [(bon, 1.80), (bon, 2.75), (bon, 4.03), (bon, 2.12), (nut, 2.27), (nut, 4.45), (nut, 5.7), (nut, 7.6), (nut, 4.95)]
    tick = lambda j, q, l=0.03: N(fade(hp(rate(seg(hit(C[j % 9][0], C[j % 9][1], 0.08, 0.001), 0, l), q), 350), 0.0004, l * 0.5))
    P = [
        (N(fade(rate(seg(lea, 1.3, 2.1), 1.05), 0.01, 0.12)), 0, 0),
        (N(fade(rate(seg(lea, 2.75, 3.1), 0.8), 0.005, 0.1)), 0.22, -3),
        (N(fade(lp(rate(seg(hit(pl, 4.9), 0, 0.3), 0.7), 3000), 0.002, 0.1)), 0.05, -7),
        (N(fade(lp(rate(seg(hit(pl, 8.0), 0, 0.2), 0.9), 3500), 0.002, 0.08)), 0.36, -9),
        (N(rate(seg(hit(bon, 2.12), 0, 0.2), 0.72)), 0.12, -3),
    ]
    P += [
        (tick(j, r.uniform(0.7, 1.0)), t, -6 - r.uniform(0, 6))
        for j, t in enumerate((0.02, 0.16, 0.21, 0.31, 0.35, 0.44, 0.47, 0.53, 0.58))
    ]
    save("mold_open", N(fade(lp(mix(0.75, *P), 8000, 2), 0.002, 0.12), -3, -16), 72)
    n = lambda d: np.arange(int(d * SR)) / SR

    def shr(a, d, r0, seed, cry):
        g = np.random.default_rng(seed)
        w = np.interp(n(d), [0, 0.12, 0.45 * d, d], r0) * (1 + 0.018 * np.sin(2 * np.pi * 23 * n(d)))
        x = warp(par[int(a * SR) :], w)
        rough = 0.62 + 0.38 * uniform_filter1d(
            np.sign(np.sin(2 * np.pi * np.cumsum(38 + 16 * np.sin(2 * np.pi * 1.7 * n(len(x) / SR))) / SR)), 60
        )
        x = x * rough[:, None]
        b = warp(rate(bat, 1.0)[int(cry * SR) :], w * 0.9)
        f = fri[int((0.75 if seed < 2 else 3.3) * SR) :][: len(x)]
        return mix(
            d,
            (N(x), 0, 0),
            (N(hp(b[: len(x)], 900)), 0, -4),
            (N(hp(lp(f, 7000, 2), 1800)), 0, -13),
            (N(rate(gul[int(1.5 * SR) :], 1.35)[: len(x)]), 0, -9),
        )

    s1 = shr(3.12, 1.15, [0.8, 1.5, 1.62, 1.0], 1, 1.9)
    s2 = shr(5.15, 0.95, [1.15, 1.75, 1.4, 0.75], 2, 4.0)
    fin = lambda x: eq(lp(hp(x, 650), 7200, 2), 3300, -5)
    save("mold_shriek_1", N(fade(fin(s1), 0.012, 0.3), -3, -16), 80)
    save("mold_shriek_2", N(fade(fin(s2), 0.006, 0.35), -3, -16), 80)
    for i in range(5):
        r = np.random.default_rng(20 + i)
        T = np.cumsum(r.uniform(0.022, 0.06, [5, 4, 6, 3, 5][i]))
        T -= T[0]
        y = mix(
            0.36,
            *[
                (tick(int(r.integers(9)), r.uniform(1.0, 1.45), 0.026), t, -r.uniform(0, 8) - (0 if k == 0 else 2))
                for k, t in enumerate(T)
            ],
            (N(lp(thump(210, 0.012, 0.06), 900)), 0, -14),
        )
        save(f"mold_crawl_{i+1}", N(fade(trim(lp(y, 8500, 2), -38, 0.002), 0.0005, 0.03), -5), 64)
    P = [
        (N(fade(rate(seg(sad, 0.3, 1.7), 1.15), 0.08, 0.4)), 0, -1),
        (N(fade(rate(seg(lea, 1.3, 1.9), 0.75), 0.02, 0.3)), 0.05, -6),
        (N(lp(rate(seg(hit(pl, 3.4), 0, 0.3), 0.6), 1500)), 0.62, -8),
        (N(thump(82, 0.05)), 0.8, -9),
    ] + [(tick(j, 0.72), t, -9 - j) for j, t in enumerate((0.04, 0.1, 0.19, 0.33, 0.52, 0.79))]
    save("mold_settle", N(fade(lp(mix(1.15, *P), 6000, 2), 0.01, 0.25), -5, -20), 72)
    b1 = warp(s1, np.interp(n(1.6), [0, 1.6], [0.86, 0.55]))
    b2 = warp(s2, np.interp(n(1.6), [0, 1.6], [0.7, 0.42]))
    g = (
        lambda x, s: x
        * np.clip(np.interp(n(len(x) / SR), np.arange(0, 2.2, 0.055), np.random.default_rng(s).uniform(0.05, 1, 40)), 0, 1)[
            :, None
        ]
    )
    P = [
        (N(fade(g(b1, 1), 0.004, 0.5)), 0, -1),
        (N(fade(g(b2, 2), 0.05, 0.7)), 0.75, -5),
        (N(fade(seg(nu2, 1.4, 4.0), 0.02, 1.2)), 0.05, -5),
        (N(fade(rate(seg(lea, 1.3, 2.6), 0.8), 0.02, 0.6)), 0.1, -4),
        (N(fade(rate(seg(lea, 20, 21.6), 0.9), 0.02, 0.8)), 1.0, -6),
        (N(rate(seg(hit(bon, 5.0), 0, 0.3), 0.7)), 0.0, -3),
        (N(rate(seg(hit(bon, 2.12), 0, 0.3), 0.6)), 1.5, -7),
    ]
    save("mold_burn", N(fade(eq(lp(hp(mix(2.6, *P), 160), 6200, 2), 3200, -4), 0.002, 0.7), -3, -16), 80)
if W("machines"):
    ck = gate(U("*Metallic_crank*", 8.6, 15.4), 14, pc=10)
    squ = gate(U("R16-30*", 2.6, 7.2), 14, pc=8)
    wq = gate(U("R16-29*", 6.9, 9.2), 18, pc=25)
    y = [(N(lp(rate(ck[int(0.2 * SR) : int(2.75 * SR)], 0.92), 3200, 2)), 0, 0)]
    for t, a, q, g in ((0.12, 1.2, 0.55, -8), (0.98, 2.2, 0.5, -7), (1.78, 3.1, 0.47, -9)):
        z = rate(squ[int(a * SR) : int((a + 0.36) * SR)], q)
        y.append((N(lp(fade(z * ar(len(z) / SR, 0.12, 0.3), 0.03, 0.1), 2600, 2)), t, g))
    y.append((N(fade(rate(seg(wq, 0.15, 0.6), 0.6), 0.01, 0.2)), 0.55, -13))
    save("wheel_turn", N(fade(mix(2.75, *y), 0.003, 0.3), -4, -18), 80)
    ha = gate(U("G45-30*", 2.3, 5.6), 14, prof=(0, 0.15), k=1.5)
    air = gate(U("AIRBrst_Steam*", 12, 15), 16, pc=10)
    e = uniform_filter1d(np.abs(air[:, 0]), 960)
    on = int(np.argmax(e > e.max() * 0.3))
    puff = lp(hp(air[on : on + int(1.2 * SR)], 350), 3000, 2)
    puff = puff * np.exp(-np.arange(len(puff)) / SR / 0.28)[:, None]
    slam = trim(M("oga-100-cc0-metal*/metal_slam_01.ogg"), -30)
    y = mix(
        3.0,
        (N(rate(slam, 0.62)), 0, -3),
        (N(fade(puff, 0.004, 0.3)), 0.05, -8),
        (N(rate(hit(ha, 0.3)[: int(2.4 * SR)], 0.88)), 0.42, 0),
        (N(thump(46, 0.14, 0.7)), 0.44, -6),
    )
    save("hatch_open", N(fade(room(y, 0.6, -17, 2600), 0.001, 0.6), -3, -16), 80)
    # gas into a closed steel chamber: the hiss gets denser and higher as the pressure rises; two hollow chamber tones, no bubbling anywhere
    gas = gate(U("AIRBrst_Steam*", 20.7, 26), 10, pc=2, k=1)
    e = uniform_filter1d(np.abs(gas[:, 0]), 960)
    on = int(np.argmax(e > e.max() * 0.3))
    L = 3.05
    g = steady(gas[on : on + int(L * SR)], 0.15, 0.9)
    t = np.arange(len(g)) / SR
    u = (t / L)[:, None]
    f_, t_, Z = stft(g[:, 0], SR, nperseg=2048, noverlap=1536)
    T_ = np.clip(t_ / L, 0, 1)[None, :]
    f_ = np.maximum(f_, 20)[:, None]
    c0 = 420 * (1650 / 420) ** (T_**0.8)
    H = (
        np.exp(-0.5 * (np.log2(f_ / c0) / 0.55) ** 2)
        + 0.5 * np.exp(-0.5 * (np.log2(f_ / (c0 * 2.3)) / 0.4) ** 2)
        + 0.10 * np.exp(-0.5 * (np.log2(f_ / 3000) / 0.8) ** 2)
    )
    _, g2 = istft(Z * H, SR, nperseg=2048, noverlap=1536)
    g2 = np.pad(g2, (0, len(g)))[: len(g), None]
    # three valves open one after the other, then the flow dies as the chamber fills
    V = (0, 0.42, 0.95)
    fl = sum(
        q * np.clip((t - v) / 0.035, 0, 1) * (1 + 0.7 * np.exp(-np.maximum(t - v, 0) / 0.12))
        for v, q in zip(V, (0.4, 0.25, 0.35))
    ) * np.interp(t, [0, 1.6, 2.6, L], [1, 1, 0.55, 0.22])
    ph = lambda f0, f1: np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / L) / SR)[:, None]
    body = steady(g2, 0.2, 0.9)
    body = (N(body) + 0.11 * (ph(212, 262) + 0.6 * ph(331, 409) + 0.4 * ph(140, 150))) * fl[:, None]
    mb = trim(M("oga-metal-int*/x/*/metal_button_press2.wav"), -35)
    y = [(N(body), 0.10, -3), (N(thump(44, 0.2, 0.8)), 0.10, -11), (N(rate(slam, 0.7)), 3.12, -2), (N(rate(SW(), 0.5)), 3.13, -5)]
    for v, q, gv in zip(V, (0.6, 0.7, 0.65), (-2, -6, -4)):
        y += [(N(rate(mb, q)), 0.02 + v, gv), (N(rate(SO(), q)), 0.03 + v, gv - 4)]
    save("purge", N(fade(room(mix(3.9, *y), 0.45, -15, 2200), 0.001, 0.4), -3, -18), 80)
    ch = rate(U("G45-25*", 10, 28), 0.62)
    hz = [
        (37.25, -8),
        (61.5, -6),
        (74.5, -3),
        (92.125, -3),
        (122.875, 0),
        (148.875, -1),
        (184.25, -3),
        (245.75, -4),
        (307.125, -8),
        (368.5, -9),
        (491.375, -14),
    ]
    # each tone has a weaker neighbour a quarter hertz away, so the hum slowly breathes
    c = mains(ch, 8.0, hz + [(h + (0.25 if k % 2 else 0.125), g - 7) for k, (h, g) in enumerate(hz)])
    save("cell_hum", level(c, -27), 56, 8.0)
    th = gate(U("R28-55*"), 18, pc=25)
    pane = trim(M("oga-100-cc0-sfx-2/sfx100v2_glass_01.ogg"), -35)
    tap = lambda q, g: mix(
        0.4,
        (N(lp(rate(seg(hit(th, 9.17), 0, 0.25), q), 900)), 0, 0),
        (N(fade(lp(rate(pane, 0.36 * q), 1900, 2)[: int(0.3 * SR)], 0.001, 0.2)), 0.001, g),
    )
    save("glass_tap_1", N(fade(mix(0.95, (tap(1.5, -5), 0, 0), (tap(1.56, -5), 0.24, -3)), 0.0005, 0.25), -5, -21), 64)
    pm = mix(
        0.8,
        (N(lp(rate(seg(hit(th, 12.13), 0, 0.5), 0.8), 700)), 0, 0),
        (N(fade(lp(rate(pane, 0.22), 1100, 2)[: int(0.6 * SR)], 0.002, 0.4)), 0.002, -8),
        (N(fade(lp(gate(U("G39-14*", 2.5, 13), 18, pc=20)[int(1.9 * SR) : int(2.2 * SR)], 1800, 2), 0.05, 0.15)), 0.12, -19),
    )
    save("glass_tap_2", N(fade(pm, 0.0005, 0.3), -4, -19), 64)
if W("far"):
    far = lambda x, l, t=1.3, w=-5: room(lp(x, l, 2), t, w, l * 0.7, pre=0.025)
    g = lambda a, p: trim(M(f"oga-100-cc0-{a}/{p}.ogg"), -36)
    me = "metal-and-wood-sfx"
    t1 = N(CLIK(1))
    t2 = N(CLIK(4))
    y = mix(
        2.2,
        (rate(t1, 0.62), 0, 0),
        (rate(t1, 0.66), 0.31, -5),
        (rate(t2, 0.6), 0.44, -9),
        (rate(t1, 0.6), 1.18, -7),
        (rate(t1, 0.64), 1.34, -12),
    )
    save("settle_1", N(fade(far(y, 2600), 0.001, 1), -8, -28), 64)
    y = mix(
        1.0,
        (N(rate(g(me, "metal_sheet_05"), 0.42)), 0, 0),
        (N(thump(74, 0.06)), 0, -4),
        (N(rate(g(me, "metal_sheet_02"), 0.5)), 0.09, -9),
    )
    save("settle_2", N(fade(far(y, 1500), 0.001, 1), -7, -26), 64)
    f = N(rate(g(me, "tools_04"), 0.8))
    b = N(rate(CLIK(3), 0.9))
    y = mix(
        1.7,
        (f, 0, 0),
        (b, 0.27, -5),
        (rate(b, 1.05), 0.45, -9),
        (rate(b, 1.1), 0.57, -13),
        (rate(b, 1.12), 0.65, -17),
        (N(fade(rate(g(me, "metal_hit_03"), 0.8), 0.03, 0.2)), 0.72, -16),
    )
    save("settle_3", N(fade(far(y, 2300), 0.001, 1), -8, -27), 64)
    gi = gate(U("*GIRDERS*", 0, 20), 16, pc=8)
    z = fade(lp(rate(gi[int(8.0 * SR) : int(9.5 * SR)], 0.6), 900, 4), 0.5, 1.0)
    save("settle_4", N(fade(far(z, 800, 1.8), 0.3, 1.2), -8, -28), 64)
    y = mix(
        1.2, (N(lp(rate(g(me, "metal_slam_01"), 0.5), 700)), 0, 0), (N(thump(52, 0.12, 0.6)), 0, -3), (rate(t2, 0.55), 0.52, -14)
    )
    save("settle_5", N(fade(far(eq(hp(y, 55), 190, 7), 1100, 1.8, -4), 0.001, 1.2), -7, -26), 64)
if W("lift"):
    lr = mono(load(OUT + "lift_run.mp3"))[int(1.0 * SR) :]
    w = warp(lr, np.interp(np.arange(int(1.5 * SR)) / SR, [0, 0.25, 1.25, 1.5], [1, 0.95, 0.38, 0.3]))
    w = w * np.interp(np.arange(len(w)) / SR, [0, 1.1, 1.35], [1, 0.75, 0])[:, None]
    big = gate(U("R19-29*", 0.2, 3.0), 14, pc=10)
    jolt = hit(big, 0.22)
    slam = trim(M("oga-100-cc0-metal*/metal_slam_01.ogg"), -30)
    sp = gate(U("G39-10*", 17.3, 22), 14, pc=8)
    cab = rate(hit(sp, 0.3)[: int(1.4 * SR)], 0.62)
    y = mix(
        2.9,
        (N(w, -6, -20), 0, 0),
        (N(rate(slam, 0.55)), 1.22, 0),
        (N(thump(52, 0.10, 0.6)), 1.22, -7),
        (N(fade(lp(rate(jolt[: int(1.0 * SR)], 0.8), 1500, 2), 0.002, 0.6)), 1.23, -7),
        (N(fade(lp(cab, 1800, 2), 0.004, 1.0)), 1.27, -9),
        (N(rate(slam, 0.7)), 1.52, -11),
        (N(rate(SO(), 0.5)), 1.78, -13),
    )
    save("lift_arrive", N(fade(y, 0.03, 0.7), -3, -17), 80)
if W("chase"):
    BK = {}
    CA = {}

    def note(kind, m, dur, a, r, skip=0.0):
        pat, off = {"cello": ("VSCO-2-CE/susvib*", 12), "bass": ("VSCO-2-CE/BKC*", 12), "vln": ("VSCO-2-CE/Vln*", 12)}[kind]
        if pat not in BK:
            BK[pat] = [(inst.nm(f) + off, f) for f in glob.glob("../sound-src/" + pat)]
        k, f = min(BK[pat], key=lambda q: (abs(q[0] - m), q[0]))
        if f not in CA:
            x = load(f)
            x = x - x.mean(0)
            CA[f] = norm(trim(x, -40, 0.004), -6)
        x = rate(CA[f], 2 ** ((m - k) / 12)) if m != k else CA[f]
        x = x[int(skip * SR) : int((skip + dur) * SR)]
        return fade(x, a, min(r, len(x) / SR * 0.6))

    L = 16.0
    B = 0.25
    P = []
    dr = gate(U("R28-55*"), 18, pc=25)
    drum = N(lp(rate(seg(hit(dr, 12.13), 0, 0.5), 0.55), 240))
    # a limping pulse (3+3+2), root E, the third bar leans a semitone up, the fourth falls to the tritone
    bars = [28, 28, 29, 28, 28, 31, 29, 34]
    for b, m in enumerate(bars):
        for k, s in enumerate((0, 3, 6)):
            t = (b * 8 + s) * B
            P += [
                (N(lp(note("bass", m, 0.62, 0.012, 0.4, 0.35 + 0.1 * k), 700, 2)), t, (-4, -8, -6)[k], (-0.25, 0.3, 0.05)[k]),
                (
                    N(lp(note("cello", m + 12, 0.42, 0.01, 0.3, 0.4 + 0.1 * k), 2000, 2)),
                    t + 0.006,
                    (-8, -11, -9)[k],
                    (0.45, -0.5, 0.35)[k],
                ),
            ]
        P += [(drum, b * 8 * B, -5, 0), (drum, (b * 8 + 6) * B, -10, 0.1)]
        if b % 2:
            P.append((drum, (b * 8 + 7) * B, -13, -0.1))
    for t, m, d, g, p in (
        (0, 40, 6.5, -13, 0.7),
        (1.6, 41, 6, -16, -0.7),
        (6, 40, 6, -13, -0.6),
        (8, 46, 5.5, -15, 0.65),
        (11.2, 47, 4.8, -14, -0.7),
        (12.6, 46, 3.6, -15, 0.7),
    ):
        P.append((N(lp(note("cello", m, d, 1.6, 2.0), 1100, 2)), t, g, p))
    for t, m, g, p in ((4, 28, -10, -0.5), (12, 29, -10, 0.5)):
        P.append((N(lp(note("bass", m, 5, 1.8, 2.4), 420, 2)), t, g, p))
    Q = [(x, t + L * c, g, p) for c in range(3) for x, t, g, p in P]
    y = room(mix(3 * L, *Q), 1.4, -17, 1600, True)[int(L * SR) : int(2 * L * SR)]
    y = hp(np.tile(y, (3, 1)), 34)[int(L * SR) : int(2 * L * SR)]
    save("chase_low", N(y, -5, -19), 96, L)
print(json.dumps(LOOPS))
