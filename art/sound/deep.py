"""Areas 3, 4 and 5. Run from the sound-work folder: python -X utf8 deep.py [group ...]
Groups: wraith cells things ward lamps core still valves echo clock archivist fire white beds ending
Sources: ../sound-src and ../agent-sound/usc (as for labs.py), ../agent-sound/usc3 (USC library, CC0),
../agent-sound/inst (VCSL wine glasses, VSCO 2 CE horn and violas, CC0); list in art/refs/sound.md."""

from lib import *
import inst
from scipy.signal import find_peaks

ONLY = set(sys.argv[1:])
W = lambda n: not ONLY or n in ONLY
U = lambda p, a=None, b=None: src("../agent-sound/usc/" + p, a, b)
V = lambda p, a=None, b=None: src("../agent-sound/usc3/" + p, a, b)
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


def mains(x, L, tones):
    """a hum rebuilt from the recording: its own tones, each at the wanted level, no noise between them, standing still over the loop"""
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


def T(n):
    return np.arange(int(n * SR)) / SR


def thump(f=60, d=0.09, n=0.4, sweep=25):
    t = T(n)
    return (np.sin(2 * np.pi * (f * t + sweep * d * (1 - np.exp(-t / d)))) * np.exp(-t / d) * np.minimum(1, t / 0.003))[:, None]


def ar(n, a, r):
    t = T(n)
    return (np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (n - t) / r)))[:, None]


def curve(n, pts):
    t = T(n)
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])


def shape(x, *pts):
    return x * np.interp(np.arange(len(x)) / SR, [p[0] for p in pts], [p[1] for p in pts])[:, None]


_mix = mix


def mix(n, *parts):  # every layer ends softly, also where the length n cuts it off
    Q = []
    for p in parts:
        x = p[0][: max(1, int((n - p[1]) * SR))]
        Q.append((fade(x, 0, min(0.008, len(x) / SR / 2)), *p[1:]))
    return _mix(n, *Q)


def ring(L, parts, rv=None):
    """a loop without a seam: the parts are laid three times around and the middle turn is taken"""
    Q = [(p[0], p[1] + L * c, *p[2:]) for c in range(3) for p in parts]
    y = _mix(3 * L, *Q)
    if rv:
        y = room(y, *rv)
    a = int(round(L * SR))
    return y[a : 2 * a]


_room = room


def room(x, *a, **k):
    return _room(fade(x, 0, 0.09), *a, **k)  # layers cut off by mix() must not click


_save = save


def save(name, x, kb=80, looped=None):
    _save(name, x if looped else fade(end(x), 0, 0.05), kb, looped)


SW = lambda: hit(M("oga-sfx*/*switch on.wav"), 0.5)
SO = lambda: trim(M("oga-sfx*/*switch off.wav"), -30)
CK = [(4.37, 0.35), (6.5, 0.35), (8.2, 0.3), (10.5, 0.45), (15.85, 0.4), (19.55, 0.4)]
CLIK = lambda i: fade(hit(U("*MECHClik*"), CK[i][0])[: int(CK[i][1] * SR)], 0.0005, 0.1)
SLAM = lambda: trim(M("oga-100-cc0-metal*/metal_slam_01.ogg"), -30)
BUTTON = lambda i=2: trim(M(f"oga-metal-int*/x/*/metal_button_press{i}.wav"), -35)
m = lambda k: 440 * 2 ** ((k - 69) / 12)
_gl = {}


def GL(i):
    if i not in _gl:
        _gl[i] = load(sorted(glob.glob("../agent-sound/inst/VCSL/glass*"))[i - 1]).mean(1, keepdims=True)
    return _gl[i]


def glass(i, hz, d, s=1.0):  # one of the four rubbed wine glasses at the wanted pitch
    x = GL(i)
    f = np.argmax(np.abs(np.fft.rfft(x[SR : SR * 9, 0], SR * 8))) / 8
    y = rate(x[int(s * SR) :], hz / f)
    return N(y[: int(d * SR)])


E60 = src("GOLD_TAPE_32*/G32-17*", 12.4, 17.0)

if W("wraith"):
    man = lp(hp(gate(V("R15-52*"), 20, pc=15), 160), 3000, 2)
    wom = lp(hp(gate(V("R15-55*", 0.6, 10.9), 18, pc=12), 200), 3200, 2)
    IN = [
        (man, 1.65, 2.6),
        (man, 5.05, 5.95),
        (man, 8.3, 9.35),
        (wom, 0.55, 1.4),
        (wom, 2.95, 3.5),
        (wom, 4.3, 5.0),
        (wom, 6.95, 7.7),
        (wom, 8.6, 9.4),
    ]

    def breath(k, q, a=0.6):  # one breath in: it grows and stops
        x, s, e = IN[k % len(IN)]
        y = rate(x[int(s * SR) : int(e * SR)], q)
        n = len(y) / SR
        return N(shape(y, (0, 0), (n * a, 0.55), (n * 0.88, 1), (n, 0)), -6)

    # many people breathe in together, badly together; then nothing at all; then again, fewer
    r = np.random.default_rng(31)
    P = []
    for c, m, s, g in ((0.3, 13, 0.55, 0), (5.4, 8, 0.45, -3)):
        for j in range(m):
            P.append(
                (
                    lp(breath(int(r.integers(8)), r.uniform(0.36, 0.62)), r.uniform(900, 2300), 2),
                    max(0, c + r.normal(0.4, s)),
                    g - r.uniform(0, 9),
                )
            )
    y = ring(10.0, P, (0.8, -14, 1500))
    y = (
        eq(eq(y, 520, 5), 2600, -6)
        * curve(10, [(0, 0), (0.6, 0), (3.0, 1), (4.2, 0.5), (5.0, 0), (5.5, 0), (8.0, 0.8), (9.4, 0.4), (10, 0)])[:, None]
    )
    save("wraith_near", N(y, -8, -25), 64, 10.0)
    # a falling voice under a long breath out, three people at different heights
    mo = gate(V("R21-31*"), 18, pc=20)
    ex = [man[int(2.68 * SR) : int(3.65 * SR)], man[int(6.05 * SR) : int(7.25 * SR)], man[int(9.7 * SR) : int(11.0 * SR)]]

    def call(cut, qs, xi, L):
        P = []
        for j, q in enumerate(qs):
            v = warp(mo[int(cut * SR) :], curve(L, [(0, q * 1.04), (L * 0.3, q), (L, q * 0.8)]))
            v = v[: int(L * SR)]
            n = len(v) / SR
            P.append(
                (
                    N(shape(eq(lp(hp(v, 230), 2200, 2), 700, 7, 0.8), (0, 0), (n * 0.22, 1), (n * 0.55, 0.7), (n, 0)), -6),
                    0.05 + 0.09 * j,
                    0 - 3 * j,
                )
            )
        for j in range(2):
            b = rate(ex[(xi + j) % 3], 0.36 + 0.07 * j)
            n = len(b) / SR
            P.append((N(shape(lp(hp(b, 200), 2100, 2), (0, 0), (n * 0.25, 1), (n, 0)), -6), 0.0 + 0.12 * j, -8 - 4 * j))
        return mix(L + 0.5, *P)

    for i, (c, q, xi, L) in enumerate(((18.95, (0.95, 0.76, 1.16), 2, 3.0), (25.05, (0.86, 1.05, 0.7), 1, 3.3))):
        save(f"wraith_call_{i+1}", N(fade(room(call(c, q, xi, L), 1.4, -14, 1800, pre=0.03), 0.03, 0.8), -5, -20), 80)
    # paper catches, curls and is gone; a gasp that is cut off
    cr = hp(gate(V("R17-48*", 13.1, 14.4), 14, pc=10), 250)
    fi = gate(V("R09-73*", 1, 5.5), 12, pc=20)
    to = gate(V("R09-72*", 16.9, 18.6), 12, pc=10)
    ga = lp(hp(gate(V("G29-58*", 54.8, 55.8), 16, pc=10), 170), 4200, 2)
    g = hit(ga, 0.28, 0.2)
    y = mix(
        1.7,
        (N(fade(shape(lp(to, 2600, 2), (0, 0), (0.1, 1), (0.45, 0.8), (1.2, 0)), 0.01, 0.3)), 0, -3),
        (N(shape(lp(cr, 6000, 2)[: int(1.1 * SR)], (0, 1), (0.4, 0.9), (1.1, 0))), 0.02, -4),
        (N(shape(hp(fi, 500)[: int(1.4 * SR)], (0, 0.5), (0.2, 1), (1.4, 0))), 0.05, -3),
        (N(fade(rate(g, 0.8)[: int(0.42 * SR)], 0.004, 0.07)), 0.04, -2),
        (N(fade(rate(g, 0.6)[: int(0.5 * SR)], 0.01, 0.1)), 0.07, -7),
        (N(thump(90, 0.08)), 0.0, -10),
    )
    save("wraith_burn", N(fade(room(lp(y, 7000, 2), 0.7, -17, 2600), 0.002, 0.5), -3, -17), 80)
    cg = gate(V("R27-20*"), 14, pc=15)
    c1 = cg[int(3.55 * SR) : int(4.9 * SR)]
    c2 = cg[int(27.9 * SR) : int(29.0 * SR)]
    b = np.concatenate([breath(2, 1.15, 0.5)])
    P = [
        (breath(k, q, 0.4), t, g) for k, q, t, g in ((2, 1.7, 0, -4), (4, 1.05, 0.0, -3), (1, 1.5, 0.02, -3), (5, 1.3, 0.03, -5))
    ]
    P += [
        (N(shape(lp(rate(c1, 0.72), 1800, 2), (0, 0.2), (0.06, 1), (0.5, 0.6), (1.3, 0))), 0.5, -4),
        (N(shape(lp(rate(c2, 0.5), 1200, 2), (0, 0.2), (0.1, 1), (1.4, 0))), 0.52, -8),
        (N(thump(58, 0.16, 0.8)), 0.5, 0),
        (N(thump(112, 0.07, 0.4)), 0.5, -6),
        (N(fade(lp(rate(trim(M("oga-50*/bookClose.ogg")), 0.5), 700), 0.002, 0.2)), 0.5, -4),
    ]
    save("wraith_take", N(fade(room(mix(1.9, *P), 0.6, -15, 1500), 0.004, 0.5), -3, -15), 80)
if W("cells"):
    big = gate(U("R19-29*", 0.2, 5.0), 14, pc=8)
    ha = gate(U("G17-14*", 0.1, 16), 14, pc=20)
    ho = gate(U("R15-07*", 0, 34), 16, pc=25)
    b0 = hit(ha, 3.5)[: int(0.7 * SR)]
    kn = lambda q, g: mix(
        0.6,
        (N(fade(lp(rate(b0, q), 1500, 2), 0.0008, 0.35)), 0, -3),
        (N(thump(128 * q, 0.045, 0.3, 40)), 0, -3),
        (N(fade(rate(hit(ho, 12.9)[: int(0.12 * SR)], 0.9 * q), 0.0005, 0.06)), 0, -9 + g),
    )
    y = mix(1.0, (kn(1.0, 0), 0, -1), (kn(1.03, 0), 0.23, -3), (kn(0.98, 1), 0.47, 0))
    y = room(y, 0.5, -18, 2500)
    inn = lp(mix(0.8, (N(rate(b0, 0.62)), 0, 0), (N(thump(82, 0.09, 0.5)), 0, 2)), 420, 4)
    y = mix(2.6, (N(y), 0, 0), (N(room(inn, 1.4, -9, 500)), 1.15, -6))
    save("cell_knock", N(fade(y, 0.0008, 0.6), -3, -18), 80)
    scr = gate(U("R04-50*", 0.8, 7.2), 16, pc=10)
    jq = gate(U("DOORPrisn_Jail*", 4.85, 6.42), 18, pc=8)
    slam = SLAM()
    y = mix(
        1.1,
        (N(rate(SO(), 0.6)), 0, -9),
        (N(shape(lp(rate(seg(scr, 2.05, 2.6, 0.02, 0.02), 1.15), 3000, 2), (0, 0.3), (0.36, 1), (0.46, 0))), 0.05, -6),
        (N(shape(lp(rate(jq, 1.3), 1800)[: int(0.36 * SR)], (0, 0.2), (0.36, 1))), 0.05, -10),
        (N(rate(BUTTON(), 0.5)), 0.42, 0),
        (N(rate(slam, 0.85)), 0.42, -4),
        (N(thump(70, 0.06)), 0.42, -6),
        (N(rate(CLIK(3), 0.55)), 0.55, -14),
    )
    save("cell_bolt", N(fade(room(y, 0.5, -17, 2600), 0.001, 0.4), -3, -17), 72)
    sq = rate(jq, 0.62)
    y = mix(
        3.3,
        (N(rate(slam, 0.6)), 0, -1),
        (N(rate(big[int(0.2 * SR) : int(1.6 * SR)], 0.8)), 0.02, -6),
        (N(shape(lp(sq, 2400, 2)[: int(2.3 * SR)], (0, 0.3), (0.5, 1), (1.3, 0.5), (2.3, 0))), 0.22, -5),
        (N(shape(lp(rate(jq, 0.38), 340)[: int(2.6 * SR)], (0, 0.2), (0.8, 1), (2.6, 0))), 0.2, -8),
        (N(lp(rate(slam, 0.45), 700)), 2.5, -9),
        (N(thump(48, 0.1, 0.6)), 2.5, -12),
    )
    save("cell_open", N(fade(room(y, 0.8, -17, 2400), 0.001, 0.5), -3, -18), 80)
if W("things"):
    st = gate(V("R16-13*"), 14, pc=6, k=1.2)
    f1 = gate(V("R09-67*", 4, 9), 10, pc=15)

    def match(a, b, L, g):  # strike, flare, and the flame that stays
        s = st[int(a * SR) : int(b * SR)]
        fl = lp(hp(st[int((a + 0.16) * SR) : int((a + 0.65) * SR)], 150), 1500, 2)
        fl = np.tile(steady(fl, 0.1, 0.9), (4, 1))[: int(L * SR)]
        y = mix(
            L,
            (N(shape(lp(s, 7000, 2), (0, 0.7), (0.12, 1), (0.35, 0.5), (b - a, 0))), 0, 0),
            (N(shape(lp(fl, 900, 2), (0, 0), (0.12, 1), (0.45, 0.5), (L - 0.2, 0.25), (L, 0))), 0.05, -13),
        )
        return y

    ms = match(0.64, 1.2, 1.0, 0)
    save("match_strike", N(fade(ms, 0.004, 0.2), -4, -20), 72)
    w = N(shape(lp(hp(f1, 120), 700, 2)[: int(0.5 * SR)], (0, 0), (0.06, 1), (0.2, 0.4), (0.5, 0)))
    y = mix(1.25, (match(2.02, 2.6, 1.2, 0), 0, 0), (w, 0.62, -10), (N(rate(CLIK(1), 1.6)[: int(0.03 * SR)]), 0.66, -24))
    save("candle_light", N(fade(y, 0.004, 0.25), -4, -21), 72)
    y = mix(
        0.24,
        (N(rate(BUTTON(1), 1.15)[: int(0.16 * SR)]), 0, -2),
        (N(rate(SO(), 0.8)[: int(0.12 * SR)]), 0.004, -5),
        (N(thump(170, 0.014, 0.08)), 0, -9),
        (N(rate(CLIK(2), 1.2)[: int(0.05 * SR)]), 0.095, -11),
    )
    save("code_key", N(fade(y, 0.0005, 0.05), -5), 64)
    bz = gate(V("G20-36*", 4.85, 5.6), 16, pc=2, k=0.5)
    y = mix(
        0.75,
        (N(eq(lp(rate(bz, 0.72), 1500, 2)[: int(0.5 * SR)] * ar(0.5, 0.006, 0.012), 300, 4)), 0.012, 0),
        (N(rate(SO(), 0.9)), 0, -9),
        (N(rate(SO(), 0.8)), 0.51, -10),
    )
    save("code_wrong", N(fade(y, 0.001, 0.1), -5, -20), 64)
    lat = gate(V("DOORHdwr*"), 14, pc=10)
    sad = gate(U("R26-20*", 2.3, 11), 18, pc=20)
    lea = gate(U("R12-62*", 6, 40), 18, pc=25, k=2)
    wd = gate(V("G31-29*", 42, 54), 14, pc=25)
    rel = mains(E60, 1.0, [(120 * k, -1.5 * k) for k in range(1, 9)])
    y = mix(
        2.3,
        (N(rel[: int(0.26 * SR)] * ar(0.26, 0.004, 0.01)), 0.0, -14),
        (N(rate(SW(), 0.7)), 0.27, -2),
        (N(rate(lat, 0.8)), 0.28, -3),
        (N(thump(74, 0.06)), 0.28, -7),
        (N(shape(lp(rate(sad, 0.7), 1700, 2)[int(0.2 * SR) : int(1.5 * SR)], (0, 0.2), (0.4, 1), (1.3, 0))), 0.5, -7),
        (N(shape(rate(lea, 0.7)[int(1.8 * SR) : int(2.7 * SR)], (0, 0.2), (0.4, 1), (0.9, 0))), 0.7, -12),
        (N(fade(lp(rate(hit(wd, 0.6)[: int(0.6 * SR)], 0.6), 420), 0.002, 0.3)), 1.62, -9),
    )
    save("code_open", N(fade(room(y, 0.35, -18, 2200), 0.001, 0.35), -3, -18), 80)
    L = 4.0
    tk = N(fade(lp(rate(CLIK(1), 1.25)[: int(0.05 * SR)], 3000, 2), 0.0008, 0.03))
    tk2 = N(fade(lp(rate(CLIK(1), 1.05)[: int(0.05 * SR)], 2300, 2), 0.0008, 0.03))
    ek = V("MACHMed_EKG*")
    t = T(0.17)
    s = hit(ek, 1.58, 0.2)[int(0.04 * SR) :]
    f0 = float(np.argmax(np.abs(np.fft.rfft(s[:9600, 0], 96000))) * 0.5)
    tone = N(lp(rate(s, 784 / f0)[: len(t)], 1500, 2)) * ar(0.17, 0.012, 0.07)
    print("pump tone", f0)
    P = (
        [(tone, 0.05, -12), (tone, 2.05, -12)]
        + [(tk if j % 2 == 0 else tk2, 0.3 + 0.5 * j, -6 - 2 * (j % 2)) for j in range(8)]
        + [(N(thump(150, 0.012, 0.06)), 0.302 + 0.5 * j, -13) for j in range(8)]
    )
    save("pump_beep", N(ring(L, P, (0.25, -20, 2500)), -9), 56, L)
    mo = mains(E60, 2.0, [(60, -6), (120, 0), (180, -8), (240, -6), (360, -11)])
    y = mix(
        1.1,
        (tk, 0, -4),
        (N(rate(BUTTON(1), 0.8)), 0.2, 0),
        (N(rate(SO(), 0.7)), 0.205, -4),
        (N(warp(mo, np.linspace(1, 0.35, int(0.75 * SR))) * np.linspace(1, 0, int(0.75 * SR))[:, None] ** 1.5), 0.2, -13),
        (tone * 0.8, 0.0, -14),
    )
    save("pump_off", N(fade(y, 0.001, 0.2), -5, -22), 64)
if W("ward"):
    bed = gate(V("R10-13*", 1, 9), 14, pc=12)
    mat = gate(V("G24-05*", 5, 36), 16, pc=15)
    for i, (a, b, q, m) in enumerate(((5.62, 6.6, 0.72, 8.3), (6.85, 7.75, 0.66, 14.4))):
        y = mix(
            1.8,
            (N(lp(rate(seg(bed, a, b, 0.01, 0.1), q), 4200, 2)), 0, 0),
            (N(fade(lp(rate(hit(mat, m)[: int(0.8 * SR)], 0.7), 1100, 2), 0.02, 0.4)), 0.05, -6),
        )
        save(f"bed_creak_{i+1}", N(fade(eq(y, 3000, -3), 0.006, 0.35), -5, -21), 72)
    cl = gate(V("R26-10*"), 16, pc=20)
    y = mix(
        1.25,
        (N(shape(rate(cl[int(29.6 * SR) : int(30.75 * SR)], 0.95), (0, 0.5), (0.4, 1), (1.1, 0.1))), 0, 0),
        (N(fade(lp(rate(cl[int(51.6 * SR) : int(52.1 * SR)], 0.75), 2200, 2), 0.02, 0.2)), 0.42, -3),
    )
    save("sheet_pull", N(fade(lp(y, 6000, 2), 0.01, 0.3), -5, -21), 72)
    pa = gate(V("R19-10*", 3, 7.5), 14, pc=15)
    pg = hp(M("oga-various*/Paper Sound - 2.wav"), 160)
    y = mix(
        0.8,
        (N(fade(lp(rate(trim(M("oga-50*/bookOpen.ogg")), 0.95), 5000, 2), 0.004, 0.15)), 0, -2),
        (N(fade(rate(trim(pg, -34), 1.0)[: int(0.5 * SR)], 0.01, 0.15)), 0.2, -3),
        (N(fade(rate(hit(pa, 3.15)[: int(0.3 * SR)], 0.85), 0.004, 0.12)), 0.1, -8),
    )
    save("file_open", N(fade(lp(y, 7500, 2), 0.004, 0.15), -6, -22), 64)
    ji = hp(gate(U("R09-42*", 0, 7), 18, pc=25), 900)
    k_ = lambda i: trim(hp(M(f"oga-202*/Key_Lock_Door_{i}.wav"), 300), -36)
    y = mix(
        1.1,
        (N(fade(ji[int(2.2 * SR) : int(3.1 * SR)], 0.004, 0.25)), 0, -3),
        (N(rate(k_(35), 0.9)), 0.02, -2),
        (N(rate(k_(13), 1.05)[: int(0.5 * SR)]), 0.22, -5),
        (N(rate(CLIK(3), 2.1)), 0.05, -10),
        (N(rate(CLIK(5), 2.4)), 0.31, -13),
    )
    save("keys_ring", N(fade(lp(y, 8500, 2), 0.001, 0.3), -6, -23), 64)
    kb = gate(V("R09-23*"), 16, pc=20)
    cre = gate(src("aporee_54310*/*.mp3", 46.8, 49.6), 14)
    pane = trim(M("oga-100-cc0-sfx-2/sfx100v2_glass_01.ogg"), -35)
    pn = lambda q: N(fade(lp(rate(pane, q), 3200, 2)[: int(0.16 * SR)], 0.001, 0.1))
    y = mix(
        2.1,
        (N(seg(kb, 1.05, 1.5)), 0, -4),
        (N(seg(kb, 1.6, 2.1)), 0.34, -1),
        (N(shape(lp(rate(cre, 1.35), 2600, 2)[int(0.3 * SR) : int(1.5 * SR)], (0, 0.1), (0.3, 1), (1.2, 0))), 0.5, -6),
        (
            N(fade(lp(rate(hit(wd2 := gate(V("G31-29*", 42, 54), 14, pc=25), 0.6)[: int(0.6 * SR)], 0.85), 2500, 2), 0.002, 0.3)),
            1.42,
            -3,
        ),
    )
    y = mix(
        2.1,
        (y, 0, 0),
        *[
            (pn(0.55 + 0.07 * (j % 3)), t, g)
            for j, (t, g) in enumerate(((0.36, -15), (0.4, -19), (0.45, -22), (1.43, -12), (1.475, -15), (1.53, -18), (1.6, -22)))
        ],
    )
    save("door_wood", N(fade(room(y, 0.4, -19, 2600), 0.001, 0.35), -4, -19), 80)
    # the television in the day room: the hum of its picture tube and somebody speaking behind three walls. The speech runs backwards and has no consonants left, so there is nothing to understand
    L = 8.0
    h = mains(E60, L, [(60, -3), (120, 0), (180, -6), (240, -9), (300, -11), (360, -16), (480, -22)])
    sp = []
    for f, a, b in (("R17-42*", 18.4, 21.8), ("R19-10*", 8.0, 9.7), ("R09-72*", 36.5, 41.5)):
        z = gate(V(f, a, b), 18, pc=20)
        sp.append(N(fade(rev(lp(hp(rate(z, 0.86), 180), 620, 4)), 0.1, 0.2), -6))
    P = [(sp[0], 0.5, -8), (sp[1], 5.0, -10)]
    v = ring(L, P, (0.5, -8, 600))
    save("tv_noise", level(h, -33) + N(v) * 10 ** (-19 / 20), 56, L)
if W("lamps"):
    # the ward's eighteen tubes, 0.12 s apart as in the picture: a relay, the tube's own click and its buzz cut off. Far away dull and in the hall, near dry and loud
    buz = np.tile(mains(E60, 2.0, [(120 * k, -0.9 * k) for k in range(1, 14)]), (2, 1))
    P = []
    r = np.random.default_rng(8)
    n = 18
    for j in range(n):
        u = j / (n - 1)
        q = 0.72 + 0.2 * r.uniform()
        c = mix(
            0.6,
            (N(rate(SW() if j % 3 else SO(), q)), 0, 0),
            (N(rate(CLIK((0, 2, 4, 3)[j % 4]), 1.3 + 0.3 * r.uniform())), 0.006, -7),
            (N(thump(88, 0.03, 0.2)), 0, -6),
        )
        c = lp(c, 900 * (9000 / 900) ** u, 2)
        c = room(c, 1.6 - 1.1 * u, -4 - 14 * u, 1500 + 1500 * u)
        P.append((N(c), j * 0.12 + r.uniform(-0.012, 0.012) + 0.02, -25 + 25 * u**1.15))
        b = lp(buz[: int(0.12 * SR)] * ar(0.12, 0.02, 0.004), 700 + 4000 * u, 2)
        P.append((N(b), max(0, j * 0.12 - 0.1), -36 + 22 * u))
    P.append((N(thump(46, 0.2, 0.9)), n * 0.12 - 0.1, -8))
    save("lamps_die", N(fade(mix(3.4, *P), 0.002, 0.6), -3, -17), 80)
if W("core"):
    # one beat: two soft blows of something as big as a house. Sine for the chest, a little of its octave and twelfth so that small speakers know of it, no edge
    g = lp(load(F("VCSL/gong_2_mp.wav")).mean(1, keepdims=True), 260)[: int(1.4 * SR)]
    ho = gate(U("R28-55*"), 18, pc=25)
    wood = lp(rate(seg(hit(ho, 12.13), 0, 0.5), 0.5), 520)
    b = lambda f, v: mix(
        1.2,
        (N(thump(f, 0.2, 1.1, 14) * ar(1.1, 0.016, 0.3)), 0, v),
        (N(thump(f * 2.02, 0.13, 0.7, 14) * ar(0.7, 0.014, 0.2)), 0, v - 7),
        (N(thump(f * 3.03, 0.08, 0.5, 10) * ar(0.5, 0.012, 0.2)), 0, v - 9),
        (N(thump(f * 5.05, 0.06, 0.4, 10) * ar(0.4, 0.012, 0.2)), 0, v - 15),
        (N(fade(wood, 0.012, 0.2)), 0, v - 7),
    )
    y = mix(1.6, (b(47, 0), 0, 0), (b(41, -4), 0.34, 0), (N(fade(rate(g, 0.7), 0.03, 0.5)), 0.0, -15))
    save("core_beat", N(fade(y, 0.012, 0.35), -3, -13), 80)
    # the machine far away: only its tones. Pairs a fraction of a hertz apart, so it breathes; a slow turning in the lowest one
    L = 12.0
    q = rate(U("G45-17*", 2, 30), 0.5)
    hz = [(36.5, -7), (49, -3), (73, -1), (98, 0), (147, -3), (196, -7), (245, -6), (294, -9), (392, -13), (441, -16)]
    y = mains(q, L, hz + [(h + (1 / 6 if k % 2 else 1 / 12), v - 6) for k, (h, v) in enumerate(hz)])
    t = T(L)
    y = y * (0.86 + 0.14 * np.sin(2 * np.pi * t / 6))[:, None]
    save("core_idle", level(y, -27), 56, L)
    pull = mains(E60, 3.0, [(60, -4)] + [(120 * k, -1.6 * (k - 1)) for k in range(1, 10)])
    w = np.clip(np.interp(T(1.5), [0, 0.9, 1.5], [0.25, 1, 1.02]), 0.1, 2)
    z = warp(np.tile(pull, (2, 1)), w)
    sp = hp(src("SSE_Library_ELECTRICITY/*Huge_hiss*", 2.85, 4.4), 300)
    P = [
        (N(rate(SW(), 0.5)), 0, 0),
        (N(rate(SLAM(), 0.75)), 0, -5),
        (N(shape(z, (0, 0), (0.25, 0.6), (0.9, 1), (1.5, 0))), 0.03, -5),
        (N(fade(lp(sp[: int(0.09 * SR)], 5000, 2), 0.001, 0.05)), 0.02, -12),
        (N(fade(lp(sp[int(0.3 * SR) : int(0.36 * SR)], 5000, 2), 0.001, 0.04)), 0.3, -15),
    ] + [(N(rate(CLIK(k % 5), 0.7 + 0.1 * k)), 0.2 + 0.17 * k, -13 - 1.5 * k) for k in range(5)]
    save("conduit_on", N(fade(room(mix(1.8, *P), 0.6, -16, 2600), 0.001, 0.5), -3, -17), 80)
    # the main switch is torn out: iron, an arc, and everything that hummed sinks
    big = hit(gate(U("R19-29*", 0.2, 5.0), 14, pc=8), 0.22)
    hum = np.tile(mains(E60, 4.0, [(60, -3)] + [(120 * k, -1.4 * (k - 1)) for k in range(1, 10)]), (1, 1))
    d = warp(hum, curve(2.2, [(0, 1), (2.2, 0.22)]))
    gl = gate(V("CERMCrsh*"), 16, pc=10)
    y = mix(
        2.9,
        (N(rate(SW(), 0.36)), 0, -2),
        (N(rate(SLAM(), 0.5)), 0.05, 0),
        (N(rate(big[: int(1.2 * SR)], 0.7)), 0.05, -3),
        (N(thump(44, 0.18, 0.9)), 0.05, -1),
        (N(fade(lp(sp[: int(0.34 * SR)], 5500, 2), 0.002, 0.16)), 0.07, -6),
        (N(fade(lp(sp[int(0.5 * SR) : int(0.6 * SR)], 5000, 2), 0.001, 0.05)), 0.62, -14),
        (N(shape(d, (0, 1), (0.4, 0.8), (2.2, 0))), 0.05, -6),
        (N(lp(rate(hit(gl, 10.05)[: int(0.9 * SR)], 0.9), 5000, 2)), 0.2, -15),
        (N(rate(CLIK(3), 0.7)), 1.0, -19),
    )
    save("switch_break", N(fade(room(y, 0.9, -15, 2600), 0.001, 0.7), -3, -15), 88)
if W("horn"):
    # one long blast of a compressed air horn on an iron roof; its pitch gives way at the end
    fh = V("HORNAir_Fog*", 0.25, 3.35)
    tw = V("HORNAir_Two*", 0.2, 0.98)
    ds = gate(V("G37-08*", 7, 10.5), 12, pc=2, k=0.5)
    a = rate(fh, 1.42)
    b = warp(ds, curve(2.0, [(0, 0.6), (0.12, 0.66), (1.6, 0.66), (2.0, 0.55)]))
    e = curve(2.0, [(0, 0), (0.05, 1), (1.75, 0.9), (2.0, 0)])[:, None]
    y = mix(
        2.05,
        (N(steady(a[: int(2.0 * SR)], 0.2, 0.7) * e), 0, 0),
        (N(steady(b, 0.2, 0.7) * e[: len(b)]), 0, -5),
        (N(thump(70, 0.05)), 0.0, -14),
    )
    y = np.tanh(N(lp(y, 3600, 2), 0) * 1.4) / 1.4
    save("horn_wrong", N(fade(room(y, 2.2, -9, 2200), 0.004, 1.0), -3, -14), 88)
    br = gate(V("R27-47*", 0.3, 11.2), 10, pc=3)
    gi = gate(U("*GIRDERS*", 0, 20), 14, pc=8)
    r2 = gate(V("R18-08*", 2.2, 8), 12, pc=10)
    ch = lp(rate(gate(V("R27-41*", 0.3, 10), 12, pc=5), 0.55), 2600, 2)
    L = 5.6
    m = lp(rate(br[int(2.0 * SR) : int(9.5 * SR)], 1.3), 2600, 2)[: int(4.7 * SR)]
    z = lp(rate(r2, 0.95), 2200, 2)[: int(4.7 * SR)]
    y = mix(
        L,
        (N(rate(SW(), 0.45)), 0, -6),
        (N(rate(SLAM(), 0.6)), 0.1, -6),
        (N(shape(m, (0, 0), (0.5, 0.7), (4.4, 1), (4.6, 0))), 0.2, -6),
        (N(shape(z, (0, 0), (0.4, 1), (4.3, 0.8), (4.6, 0))), 0.2, -7),
        (N(shape(ch[: int(4.6 * SR)], (0, 0), (0.4, 1), (4.3, 1), (4.55, 0))), 0.25, -13),
        (N(shape(lp(rate(gi[int(7.6 * SR) : int(9.6 * SR)], 0.55), 900), (0, 0), (1.2, 1), (3.4, 0))), 0.9, -9),
        (N(rate(SLAM(), 0.42)), 4.75, 0),
        (N(thump(39, 0.22, 1.1)), 4.75, 0),
        (N(rate(hit(gate(U("R19-29*", 0.2, 5.0), 14, pc=8), 0.22)[: int(1.2 * SR)], 0.6)), 4.75, -3),
        (N(rate(SLAM(), 0.7)), 5.02, -10),
    )
    save("bridge_down", N(fade(room(y, 1.4, -14, 2200), 0.002, 0.9), -3, -15), 88)
if W("still"):
    # plaster on concrete: the foot grinds a hand's breadth further and is set down. Short, dry, heavy
    sc = gate(U("R10-38*"), 16, pc=20)
    ro = gate(V("G43-05*", 22, 34), 12, pc=15)
    rk = V("ROCKCrsh*")
    wa = gate(V("R26-22*", 3, 64), 18, pc=20)
    ce = gate(V("CERMCrsh*"), 18, pc=12)
    drag = gate(U("R16-43*", 29, 46), 18, pc=15)
    kl = [1.95, 14.0, 29.5, 60.3]
    die = lambda x, d: x * np.exp(-np.arange(len(x)) / SR / d)[:, None]
    seat = lambda q, j: mix(
        0.45,
        (N(die(lp(rate(hit(wa, [0.85, 8.6, 16.2, 21.4][j], 0.5)[: int(0.3 * SR)], q * 0.55), 2400, 2), 0.045)), 0, 0),
        (N(die(lp(rate(hit(rk, 2.65)[: int(0.35 * SR)], 0.62 * q), 650), 0.05)), 0, -3),
        (N(thump(92 * q, 0.035, 0.25)), 0, -3),
    )
    for i, (a, q, n) in enumerate(((1.35, 0.66, 0.42), (6.65, 0.6, 0.36), (9.0, 0.7, 0.46), (10.95, 0.62, 0.4))):
        g = lp(rate(sc[int(a * SR) : int((a + 0.6) * SR)], q), 3200, 2)[: int(n * SR)]
        h = lp(rate(ro[int((1 + 1.7 * i) * SR) :][: int(0.6 * SR)], 0.5), 2600, 2)[: int(n * SR)]
        st = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(31 - 3 * i, 19, len(h))) / SR))
        st = uniform_filter1d(st, 240)[:, None]
        d = lp(rate(drag[int((1.3 + 3.2 * i) * SR) :][: int(0.5 * SR)], 0.55), 900, 2)[: int(n * SR)]
        e = lambda x: shape(x, (0, 0), (0.03, 0.7), (n * 0.8, 1), (n, 0.1))
        y = mix(
            n + 0.5, (N(e(g)), 0, -3), (N(e(h * st[: len(h)])), 0, -5), (N(e(d)), 0, -5), (seat(1 - 0.05 * i, i), n - 0.03, 1)
        )
        save(f"still_scrape_{i+1}", N(fade(room(eq(y, 300, 3), 0.25, -21, 2200), 0.004, 0.2), -4, -18), 72)
    pc = lambda x, t, q, l: N(fade(rate(hit(x, t)[: int(l * SR)], q), 0.0006, l * 0.5))
    r = np.random.default_rng(12)
    pk, _ = find_peaks(uniform_filter1d(np.abs(ce[:, 0]), 96), height=0.02, distance=int(0.04 * SR))
    pk = [p for p in pk if p + 6000 < len(ce)]
    P = [
        (pc(ce, 12.55, 0.72, 0.3), 0, -1),
        (pc(wa, 5.0, 0.6, 0.3), 0.002, -2),
        (N(thump(140, 0.03, 0.2)), 0, -8),
        (pc(ce, 1.6, 0.8, 0.25), 0.11, -7),
    ]
    for k in range(16):
        p = pk[int(r.integers(len(pk)))]
        z = ce[p - 60 : p + int(r.uniform(0.015, 0.06) * SR)]
        P.append(
            (N(fade(hp(rate(z, r.uniform(0.6, 0.95)), 500), 0.0004, 0.012)), 0.16 + abs(r.normal(0, 0.3)), -9 - r.uniform(0, 12))
        )
    save("still_crack", N(fade(room(lp(mix(1.3, *P), 7500, 2), 0.4, -20, 3000), 0.0008, 0.4), -3, -18), 72)
    g = lambda i, q, n: N(
        shape(
            lp(rate(sc[int([1.35, 6.65, 9.0][i] * SR) :][: int(0.5 * SR)], q), 3400, 2)[: int(n * SR)],
            (0, 0.2),
            (n * 0.85, 1),
            (n, 0),
        )
    )
    y = mix(
        1.6,
        (g(0, 0.9, 0.17), 0, -6),
        (seat(1.1, 1), 0.15, -6),
        (g(2, 1.0, 0.15), 0.2, -5),
        (seat(1.0, 2), 0.36, 0),
        (pc(ce, 4.0, 0.6, 0.5), 0.365, -5),
        (N(thump(56, 0.15, 0.8)), 0.36, 0),
        (N(thump(110, 0.07, 0.4)), 0.36, -5),
        (N(fade(lp(rate(hit(rk, 0.25)[: int(0.7 * SR)], 0.55), 900), 0.001, 0.5)), 0.36, -3),
        (pc(wa, 5.0, 0.45, 0.35), 0.52, -7),
        (
            N(
                note_bass := fade(
                    lp(rate(load(F("VSCO-2-CE/BKC*_C1*")).mean(1, keepdims=True)[int(0.3 * SR) : int(1.6 * SR)], 1.03), 500),
                    0.01,
                    0.9,
                )
            ),
            0.36,
            -7,
        ),
    )
    save("still_take", N(fade(room(y, 0.4, -18, 2000), 0.003, 0.5), -3, -14), 80)
if W("valves"):
    ck = gate(U("*Metallic_crank*", 8.6, 15.4), 14, pc=10)
    squ = gate(U("R16-30*", 2.6, 7.2), 14, pc=8)
    ir = mains(E60, 4.0, [(47, 0), (62, -3), (94, -5), (141, -9)])
    r = np.random.default_rng(4)
    L = 4.0
    P = [
        (N(shape(lp(rate(ck[int(0.2 * SR) : int(3.5 * SR)], 0.8), 2200, 2), (0, 0), (0.4, 1), (3.7, 1), (4.12, 0))), 0, -1),
        (level(ir, -26), 0, 0),
    ]
    for t, a, q, g in ((0.2, 1.2, 0.42, -5), (1.45, 2.2, 0.38, -3), (2.75, 3.1, 0.4, -6)):
        z = rate(squ[int(a * SR) : int((a + 0.42) * SR)], q)
        n = len(z) / SR
        P.append((N(lp(shape(z, (0, 0), (n * 0.35, 1), (n, 0)), 1900, 2)), t, g))
    save("valve_turn", N(eq(ring(L, P, (0.5, -18, 2000)), 240, 3), -5, -20), 72, L)
    y = mix(
        0.7,
        (N(rate(BUTTON(), 0.55)), 0, 0),
        (N(rate(SO(), 0.55)), 0.004, -4),
        (N(rate(CLIK(4), 0.62)), 0.004, -7),
        (N(thump(96, 0.05, 0.3)), 0, -5),
        (N(fade(lp(rate(SLAM(), 0.9), 1800, 2)[: int(0.4 * SR)], 0.001, 0.3)), 0, -10),
    )
    save("valve_notch", N(fade(room(y, 0.5, -18, 2400), 0.0008, 0.25), -4, -19), 64)
if W("echo"):
    wd = gate(V("G31-29*", 42, 54), 14, pc=25)
    kb = gate(V("R09-23*"), 16, pc=20)
    cre = gate(src("aporee_54309*/*.mp3", 20, 60), 12)
    gg = lp(load(F("VCSL/gong_p.wav")).mean(1, keepdims=True), 900)
    g = glass
    lat = gate(V("DOORHdwr*"), 14, pc=10)
    near = mix(
        0.9,
        (N(rate(lat, 0.85)), 0, -2),
        (N(seg(kb, 1.05, 1.5)), 0.02, -8),
        (N(lp(rate(hit(wd, 0.6)[: int(0.6 * SR)], 0.8), 2200, 2)), 0.3, -1),
        (N(thump(66, 0.07)), 0.3, -5),
    )
    # the same door is heard a second time, from the other end of the corridor
    y = mix(3.0, (N(near), 0, 0), (N(room(lp(near, 750, 2), 1.8, 2, 600)), 0.62, -11))
    save("echo_door", N(fade(room(y, 0.35, -19, 2200), 0.001, 0.7), -4, -18), 80)
    # the world turns over: a swell that runs once around the head and falls onto its feet. Two ears half a turn apart
    n = 2.1
    t = T(n)
    sw = N(rev(rate(gg[: int(2.2 * SR)], 0.8)[: int(n * SR)]))
    cb = lp(load(F("VSCO-2-CE/BKC*_D1*")).mean(1, keepdims=True), 600)
    gl4 = lp(rate(GL(1)[int(3 * SR) :], 0.5), 900)
    low = warp(np.tile(cb[int(0.4 * SR) : int(4 * SR)], (1, 1)), curve(n, [(0, 1.3), (n, 0.62)]))
    hi = warp(gl4, curve(n, [(0, 0.75), (n, 1.6)]))
    gr = lp(rate(cre[int(2 * SR) : int(5 * SR)], 0.45), 420)
    e = (t / n)[:, None] ** 1.7
    b = sum(
        (
            N(x[: len(t)] * e[: len(x)]) * 10 ** (g / 20)
            if len(x) >= len(t)
            else N(np.pad(x, ((0, len(t) - len(x)), (0, 0))) * e) * 10 ** (g / 20)
        )
        for x, g in ((hp(sw, 60), 0), (hp(low, 50), -3), (hi, -4), (gr, -6))
    )
    a = 2 * np.pi * np.cumsum(np.linspace(0.15, 1.05, len(t))) / SR + np.pi / 4
    pan = np.stack([0.5 + 0.5 * np.sin(a), 0.5 - 0.5 * np.sin(a)], 1) ** 0.6
    b = b * pan
    b[-int(0.05 * SR) :] *= np.cos(np.linspace(0, np.pi / 2, int(0.05 * SR)))[:, None]
    d = mix(
        1.4,
        (N(thump(43, 0.2, 1.2)), 0, 0, 0),
        (N(thump(92, 0.08, 0.5)), 0, -7, 0),
        (N(fade(lp(rate(trim(M("oga-50*/bookClose.ogg")), 0.42), 500), 0.002, 0.3)), 0, -4, 0.1),
        (N(lp(rate(SLAM(), 0.4), 420)), 0.01, -9, -0.3),
    )
    y = mix(3.7, (N(b), 0, -3), (N(room(d, 1.1, -13, 1200, True)), n - 0.02, 0))
    save("echo_turn", N(fade(y, 0.05, 0.7), -3, -16), 112)
    # a wrong thing is gone: a soft breath of glass, open fifth and octave, that lets go
    P = [
        (shape(g(1, m(62), 3.4), (0, 0), (0.5, 1), (1.6, 0.6), (3.4, 0)), 0.05, 0, -0.4),
        (shape(g(2, m(69), 3.2), (0, 0), (0.7, 1), (1.6, 0.5), (3.2, 0)), 0.15, -3, 0.45),
        (shape(g(3, m(74), 2.8), (0, 0), (0.8, 1), (2.8, 0)), 0.35, -8, -0.1),
        (N(rate(fade(lp(rev(M("oga-ghost*/*")), 700), 0.3, 0.2)[int(1.2 * SR) : int(2.6 * SR)], 1.0)), 0.0, -15, 0.2),
    ]
    save("echo_right", N(fade(room(mix(3.7, *P), 1.8, -12, 2200, True), 0.05, 1.2), -7, -22), 96)
    # back to the start: the door falls shut, the same glasses a semitone apart and sinking
    P = [(N(rate(near, 0.72)), 0, -1, 0), (N(thump(50, 0.16, 0.9)), 0.4, -3, 0)]
    for i, k, p, v in ((1, 50, -0.6, -4), (2, 51, 0.6, -5), (1, 44, 0, -3), (1, 62, 0.5, -5), (2, 63, -0.5, -6)):
        x = g(i, m(k), 3.2, 2.0 + i)
        x = warp(np.pad(x, ((0, SR), (0, 0))), curve(2.8, [(0, 1), (2.8, 0.89)]))
        P.append((N(shape(x, (0, 0), (0.12, 1), (1.2, 0.6), (2.8, 0))), 0.38, v, p))
    save("echo_wrong", N(fade(room(mix(3.4, *P), 1.6, -13, 1600, True), 0.002, 1.0), -4, -18), 96)
if W("clock"):
    # pocket watch, five beats a second, and the tall clock, one a second. Single good beats from the recordings, laid out exactly
    wa = gate(V("R28-23*", 1, 20), 20, pc=30)
    e = uniform_filter1d(np.abs(wa[:, 0]), 96)
    pk, _ = find_peaks(e, height=e.max() * 0.35, distance=int(0.15 * SR))
    print("watch", len(pk), np.median(np.diff(pk)) / SR)
    one = lambda x, p, l: N(fade(x[max(0, p - int(0.004 * SR)) :][: int(l * SR)], 0.0008, l * 0.6))
    r = np.random.default_rng(2)
    P = [
        (
            lp(hp(one(wa, int(pk[(j * 3 + (j % 2)) % len(pk)]), 0.09), 700), 7500, 2),
            0.05 + 0.2 * j + r.normal(0, 0.0012),
            -2 - (2.5 if j % 2 else 0) - r.uniform(0, 0.8),
        )
        for j in range(20)
    ]
    save("watch_tick", N(ring(4.0, P), -9), 56, 4.0)
    tc = gate(V("R20-16*", 1.2, 38), 20, pc=30, k=2)
    e = uniform_filter1d(np.abs(tc[:, 0]), 240)
    pk, _ = find_peaks(e, height=e.max() * 0.4, distance=int(0.2 * SR))
    print("tall", len(pk), np.median(np.diff(pk)) / SR)
    ho = gate(U("R28-55*"), 18, pc=25)
    bx = N(lp(rate(seg(hit(ho, 9.17), 0, 0.25), 0.8), 420))
    P = []
    for j in range(4):
        x = tc[max(0, pk[10 + j] - int(0.02 * SR)) :][: int(0.2 * SR)]
        P += [
            (N(fade(lp(hp(rate(x, 0.52 if j % 2 else 0.6), 130), 3200, 2), 0.004, 0.2)), 0.19 + j, 0 - (2 if j % 2 else 0)),
            (bx, 0.225 + j, -6 - (2 if j % 2 else 0)),
            (N(rate(CLIK(1), 0.8 if j % 2 else 0.95)[: int(0.05 * SR)]), 0.226 + j, -10),
        ]
    save("clock_tall_tick", N(ring(4.0, P, (0.35, -20, 1800)), -6), 64, 4.0)
if W("archivist"):
    dw = gate(U("R16-38*", 0, 49), 16, pc=20)
    wo = gate(V("R22-37*", 6.8, 13.2), 14, pc=10)
    cab = gate(V("DOORMetl*"), 14, pc=10)
    pr = gate(V("R17-42*", 4.4, 7.4), 12, pc=10)
    cr = gate(V("R18-58*", 0.5, 12), 14, pc=15)
    mr = M("oga-cc0-deep*/*.wav")
    th = lambda: trim(M("oga-50*/bookPlace2.ogg"))
    fly = gate(src("*/R26-05*", 10.2, 12.2), 14, pc=15)
    leaf = lambda a, q, n: N(shape(rate(hp(pr, 300)[int(a * SR) :], q)[: int(n * SR)], (0, 0), (n * 0.3, 1), (n, 0)))
    # the leg of a cupboard three metres high: it comes down, everything in the drawers slides and knocks, some sheets follow
    for i, (a, b, q) in enumerate(((8.22, 0.95, 1.0), (3.02, 2.15, 0.93), (8.22, 3.02, 0.88))):
        y = mix(
            1.5,
            (N(lp(rate(th(), 0.33 * q), 420)), 0.0, -1),
            (N(thump(44 * q, 0.13, 0.8)), 0.02, 0),
            (N(thump(97 * q, 0.05, 0.3)), 0.02, -6),
            (N(fade(lp(rate(hit(dw, a, 0.3)[: int(0.6 * SR)], 0.62 * q), 2800, 2), 0.002, 0.4)), 0.03, 1),
            (N(fade(lp(rate(hit(cab, (2.7, 4.8, 13.5)[i], 0.3)[: int(0.5 * SR)], 0.7 * q), 1800, 2), 0.002, 0.4)), 0.17, -7),
            (N(rate(hit(dw, b, 0.2)[: int(0.25 * SR)], 0.8 * q)), 0.3, -9),
            (leaf(0.3 + 0.7 * i, 0.9, 0.7), 0.25, -14),
        )
        save(f"archivist_step_{i+1}", N(fade(room(y, 0.5, -18, 1600), 0.002, 0.4), -3, -15), 80)
    # all drawers fly open, one after the other and faster, under a voice like a building
    n = 2.0
    v = eq(hp(lp(rate(mr, 0.62), 1700, 2), 70), 420, 6, 0.8)[: int(n * SR)]
    v2 = lp(warp(gate(U("CREADrgn*", 2, 8), 12, pc=10), curve(n, [(0, 0.5), (0.4, 0.62), (n, 0.36)])), 1500, 2)
    cs = lp(load(F("VSCO-2-CE/susvib_C1*")).mean(1, keepdims=True), 900)
    r = np.random.default_rng(17)
    P = [
        (N(np.tanh(2.2 * N(shape(v, (0, 0), (0.12, 1), (1.2, 0.9), (n, 0))))), 0, -4),
        (N(shape(v2, (0, 0), (0.15, 1), (1.1, 0.8), (n, 0))), 0.02, -6),
        (N(shape(rate(cs[int(0.3 * SR) :], 0.84)[: int(n * SR)], (0, 0), (0.2, 1), (n, 0))), 0, -10),
        (leaf(0.2, 1.0, 1.7), 0.25, -7),
        (N(thump(41, 0.25, 1.2)), 0.0, -5),
    ]
    at = 0.02
    for k in range(9):
        a = (1.0, 3.05, 8.22, 35.0, 2.15, 1.0, 8.22, 3.05, 35.0)[k]
        P.append(
            (
                N(fade(lp(rate(hit(dw, a, 0.2)[: int(0.4 * SR)], r.uniform(0.6, 0.95)), 3800, 2), 0.001, 0.25)),
                at,
                1 - r.uniform(0, 4),
            )
        )
        P.append((N(thump(r.uniform(60, 95), 0.05, 0.3)), at, -9))
        at += 0.2 * 0.87**k
    save("archivist_roar", N(fade(room(mix(2.3, *P), 0.9, -15, 1800), 0.004, 0.6), -3, -13), 88)
    for i, (a, c) in enumerate(((0.5, 1.7), (1.6, 6.2))):
        y = mix(
            1.0,
            (leaf(a, 0.92 - 0.08 * i, 0.85), 0, -1),
            (N(shape(lp(cr[int(c * SR) : int((c + 0.7) * SR)], 5000, 2), (0, 0.2), (0.25, 1), (0.7, 0))), 0.1, -3),
            (N(fade(lp(rate(trim(M(f"oga-50*/bookFlip{2+i}.ogg")), 0.7), 3500, 2), 0.004, 0.2)), 0.25, -4),
        )
        save(f"archivist_paper_{i+1}", N(fade(lp(y, 6000, 2), 0.02, 0.25), -6, -22), 64)
    # the arms come together like drawers being pushed shut, and it is dark and tight inside
    P = [
        (leaf(0.4, 1.3, 0.35), 0, -9),
        (N(shape(rate(wo[int(1.5 * SR) : int(3.2 * SR)], 1.9)[: int(0.42 * SR)], (0, 0.1), (0.4, 1))), 0.0, -5),
        (N(fade(lp(rate(hit(dw, 8.22, 0.3)[: int(0.6 * SR)], 0.55), 1700, 2), 0.001, 0.4)), 0.42, 0),
        (N(rate(SLAM(), 0.42)), 0.42, -3),
        (N(thump(40, 0.26, 1.2)), 0.42, 0),
        (N(thump(86, 0.09, 0.5)), 0.42, -6),
        (N(lp(rate(hit(dw, 35.0, 0.3)[: int(0.4 * SR)], 0.6), 800)), 0.6, -5),
        (N(lp(rate(hit(dw, 3.05, 0.3)[: int(0.4 * SR)], 0.55), 600)), 0.76, -9),
        (N(shape(lp(rate(cs[int(0.3 * SR) :], 0.84), 380)[: int(1.3 * SR)], (0, 1), (1.3, 0))), 0.42, -7),
    ]
    save("archivist_take", N(fade(room(mix(2.0, *P), 0.5, -17, 900), 0.004, 0.6), -2.6, -13), 88)
if W("fire"):
    # paper and shelves burning: a deep draught and dry cracks, the band where fire turns into hiss is taken down
    L = 12.0
    a = steady(gate(V("R30-09*", 45, 72), 6, pc=2, k=0.5), 0.8, 0.8)
    b = gate(V("R09-73*", 0.8, 5.8), 16, pc=30, k=2)
    c = gate(V("FIREB*"), 10, pc=10)
    lo = lp(a, 520, 2)
    br = loop(lo[: int(14 * SR)], L, 1.5, 0.3)
    br = br * (0.75 + 0.25 * np.sin(2 * np.pi * T(L) / 4 + 1))[:, None]
    e = uniform_filter1d(np.abs(hp(b, 900)[:, 0]), 64)
    pk, _ = find_peaks(e, height=e.max() * 0.12, distance=int(0.02 * SR))
    r = np.random.default_rng(9)
    P = [(N(br), 0, -6)]
    print("cracks", len(pk))
    for k in range(95):
        p = int(pk[r.integers(len(pk))])
        q = r.uniform(0.55, 1.05)
        z = b[max(0, p - 70) : p + int(r.uniform(0.02, 0.07) * SR)]
        P.append((N(fade(lp(rate(z, q), 6500, 2), 0.0004, 0.015)), float(r.uniform(0, L)), -1 - 19 * r.uniform() ** 0.6))
    for k in range(5):
        P.append((N(thump(r.uniform(70, 130), 0.04, 0.25)), float(r.uniform(0, L)), -10 - r.uniform(0, 6)))
    save("fire_archive", N(ring(L, P, (0.4, -20, 2000)), -5, -20), 72, L)
if W("white"):
    # hardly a wind at all: far, low, from both sides differently, and often nothing
    w = src("aporee_26500*/*.mp3", 60, 100, mono=False)
    w = hp(w, 95)
    w = np.stack([gate(w[:, [c]], 18, pc=6, k=1.3)[:, 0] for c in (0, 1)], 1)
    w = lp(w, 800, 4)
    L = 24.0
    w = loop(w, L, 3.0, 0.5)
    w = w / np.sqrt((w**2).mean(0))
    t = T(L)
    f = lambda ph: np.clip(0.5 + 0.5 * np.sin(2 * np.pi * t / L + ph) + 0.35 * np.sin(4 * np.pi * t / L + 2.1 * ph), 0, 1) ** 1.6
    w = w * np.stack([f(0), f(0.9)], 1)
    hw = lp(gate(V("G55-12*", 3, 33), 16, pc=8), 600)
    P = []
    for s, at, p, g in ((4, 3.0, -0.8, -8), (17, 14.0, 0.85, -9)):
        x = rate(hw[int(s * SR) : int((s + 5) * SR)], 0.72)
        n = len(x) / SR
        P.append((N(shape(x, (0, 0), (n * 0.45, 1), (n, 0)), -3, -18), at, g, p))
    y = ring(L, [(w * 10 ** (-24 / 20), 0, 0)] + P)
    save("white_wind", N(y, -12, -29), 80, L)
BK = {}
CA = {}


def note(kind, k, dur, a, r, skip=0.0):
    pat, off = {
        "piano": ("../sound-src/VCSL/JHPiano*", 0),
        "cello": ("../sound-src/VSCO-2-CE/susvib*", 12),
        "bass": ("../sound-src/VSCO-2-CE/BKC*", 12),
        "vln": ("../sound-src/VSCO-2-CE/Vln*", 12),
        "vib": ("../sound-src/VCSL/Vibes*", 12),
        "viola": ("../agent-sound/inst/VSCO-2-CE/Viola*", 12),
        "horn": ("../agent-sound/inst/VSCO-2-CE/MOHorn*", 12),
    }[kind]
    if pat not in BK:
        BK[pat] = [(inst.nm(f) + off, f) for f in glob.glob(pat)]
    q, f = min(BK[pat], key=lambda z: (abs(z[0] - k), z[0]))
    if f not in CA:
        x = load(f)
        x = x - x.mean(0)
        CA[f] = norm(trim(x, -40 if kind != "piano" else -30, 0.004), -6)
    x = rate(CA[f], 2 ** ((k - q) / 12)) if k != q else CA[f]
    x = x[int(skip * SR) : int((skip + dur) * SR)]
    return fade(x, a, min(r, len(x) / SR * 0.6))


if W("beds"):
    # wards: rubbed glasses in the range of voices, swelling and leaving at different times. D and A stay; E flat and B flat lean on them. No tune
    L = 24.0
    ah = lambda x: eq(eq(lp(x, 2600, 2), 650, 5, 1.3), 1150, 4, 1.5)
    P = []
    r = np.random.default_rng(6)
    for t, k, d, v, p, i in (
        (0, 50, 10, -8, -0.5, 1),
        (8, 50, 10, -9, 0.4, 2),
        (16, 50, 10, -8, -0.2, 1),
        (2, 57, 9, -4, 0.6, 2),
        (11, 57, 9, -3, -0.6, 1),
        (19, 57, 8, -4, 0.3, 2),
        (5, 63, 7, -7, 0.8, 3),
        (17.5, 58, 6, -6, -0.8, 3),
        (13, 63, 6.5, -7, 0.7, 3),
        (0.5, 62, 8.5, -1, -0.7, 1),
        (7, 62, 8.5, 0, -0.3, 4),
        (14.5, 62, 8.5, -1, 0.5, 2),
        (20.5, 62, 7, -2, 0.8, 4),
        (3.5, 69, 7, -7, 0.2, 4),
        (10, 69, 7, -6, -0.8, 2),
        (18, 70, 6, -10, 0.1, 4),
    ):
        x = glass(i, m(k) * 2 ** (r.normal(0, 0.05) / 12), d, 1 + r.uniform(0, 2))
        n = len(x) / SR
        P.append((ah(N(shape(x, (0, 0), (n * 0.45, 1), (n * 0.7, 0.8), (n, 0)))), t, v, p))
        y = glass(i, m(k) * 2 ** (0.11 / 12), d, 2.2)
        n = len(y) / SR
        P.append((ah(N(shape(y, (0, 0), (n * 0.5, 1), (n, 0)))), t + 0.25, v - 5, -p))
    save("bed_wards", N(ring(L, P, (2.6, -9, 2600, True)), -6, -21), 96, L)
    # core: ten beats of the machine, 1.6 s each as in core_beat, and low strings that press between them
    L = 16.0
    P = []
    for b in range(10):
        f = (47, 47, 47, 50, 47, 47, 45, 47, 50, 42)[b]
        v = (-1, -5, -3, -6, -2, -5, -3, -6, -4, -1)[b]
        P += [
            (N(thump(f, 0.2, 1.1, 16) * ar(1.1, 0.01, 0.3)), b * 1.6, v, 0),
            (N(thump(f * 2, 0.13, 0.7, 16) * ar(0.7, 0.01, 0.2)), b * 1.6, v - 5, 0.1),
            (N(thump(f * 4, 0.05, 0.4, 12) * ar(0.4, 0.008, 0.2)), b * 1.6, v - 15, -0.1),
            (N(thump(f * 0.92, 0.17, 0.9, 12) * ar(0.9, 0.012, 0.3)), b * 1.6 + 0.34, v - 6, 0),
        ]
    for t, k, d, v, p in (
        (0, 26, 7, -5, -0.4),
        (5.5, 26, 7, -6, 0.4),
        (11, 27, 6.4, -6, -0.3),
        (3, 38, 6, -9, 0.6),
        (8.4, 39, 5.4, -10, -0.6),
        (12.8, 44, 4.4, -11, 0.6),
    ):
        P.append((N(lp(note("bass" if k < 36 else "cello", k, d, 2.2, 2.6), 520 if k < 36 else 900, 2)), t, v, p))
    for t, v, p in ((3.2, -15, -0.7), (11.2, -13, 0.7)):
        P.append(
            (
                N(fade(lp(rate(load(F("VCSL/gong_scrape_mf.wav")).mean(1, keepdims=True), 0.6), 800)[: int(4.5 * SR)], 2.2, 2.2)),
                t,
                v,
                p,
            )
        )
    save("bed_core", N(ring(L, P, (1.2, -18, 1400, True)), -5, -19), 96, L)
    # echo: the first two lines of the title theme at two thirds of the speed, the bottom taken away, the piano worn and never quite in tune
    L = 28.0
    b = 2.0
    P = []

    def worn(k, v):
        x = lp(hp(note("piano", k, 8, 0, 4.5), 260), 2400, 2)
        t = np.arange(len(x)) / SR
        return N(
            warp(
                np.pad(x, ((0, SR), (0, 0))), 1 + 0.0045 * np.sin(2 * np.pi * 0.43 * t + k) + 0.002 * np.sin(2 * np.pi * 1.7 * t)
            )[: len(x)],
            -8,
        )

    for t, k, v in (
        (0.5, 57, -12),
        (1.5, 65, -6),
        (2.5, 64, -9),
        (3.5, 57, -10),
        (5, 62, -7),
        (7.5, 55, -13),
        (8.5, 64, -7),
        (9.5, 62, -9),
        (10.5, 57, -9),
    ):
        P.append((worn(k, v), t * b, v, (k - 60) / 14))
        P.append((worn(k + 12, v), t * b + 0.03, v - 11, -(k - 60) / 14))
    for t, k, d, v, p in ((0, 69, 9, -20, 0.8), (9, 74, 9, -22, -0.8), (19, 68, 8, -22, 0.7)):
        x = glass(2, m(k), d)
        n = len(x) / SR
        P.append((shape(x, (0, 0), (n * 0.5, 1), (n, 0)), t, v, p))
    for t, k, d, v, p in ((1, 50, 9, -18, -0.4), (12, 48, 9, -19, 0.4), (21, 46, 8, -19, -0.3)):
        P.append((N(hp(lp(note("viola", k, d, 2.8, 3.2), 1500, 2), 160), -8), t, v, p))
    save("bed_echo", N(ring(L, P, (2.4, -9, 2400, True)), -7, -22), 96, L)
if W("ending"):
    # the title theme in the major, after everything: F sharp instead of F. 50 bpm, slow air between the lines, strings and one horn far behind the piano
    b = 1.2
    P = []
    r = np.random.default_rng(50)
    pn = lambda t, k, v, l=9: P.append(
        (N(lp(note("piano", k, l, 0, min(4.5, l * 0.6)), 4000, 2), -8), t * b + 0.3 + r.uniform(-0.018, 0.018), v, (k - 62) / 40)
    )
    for t, k, v in (
        (0, 38, -9),
        (0.03, 57, -13),
        (2, 66, -6),
        (3, 64, -9),
        (4, 57, -10),
        (5.5, 62, -7),
        (8, 43, -9),
        (8.03, 59, -13),
        (10, 64, -7),
        (11, 62, -9),
        (12, 59, -10),
        (16, 35, -9),
        (16.03, 54, -13),
        (18, 62, -7),
        (19, 69, -8),
        (20, 66, -9),
        (21.5, 64, -8),
        (24, 33, -9),
        (24.03, 52, -13),
        (26, 61, -9),
        (27, 64, -9),
        (28, 69, -9),
        (32, 38, -8),
        (32.03, 57, -12),
        (34, 66, -5),
        (35, 64, -8),
        (36, 69, -6),
        (37.5, 74, -8),
        (40, 43, -8),
        (40.03, 62, -12),
        (42, 71, -7),
        (43, 69, -9),
        (44, 66, -9),
        (46, 40, -10),
        (46.03, 55, -13),
        (47, 64, -9),
        (48, 45, -10),
        (49.5, 61, -10),
        (52, 38, -9),
        (52.03, 57, -13),
        (53.5, 66, -9),
        (55, 64, -12),
        (57, 74, -14),
    ):
        pn(t, k, v)
    st = lambda kind, t, k, l, v, p, c=1900: P.append((N(lp(note(kind, k, l * b, 1.8, 2.8), c, 2), -8), t * b, v, p))
    for t, k, l, v in (
        (8, 43, 8.5, -17),
        (16, 47, 8.5, -16),
        (24, 45, 8.5, -17),
        (32, 38, 8.5, -13),
        (32, 50, 8.5, -15),
        (40, 43, 6.5, -13),
        (46, 40, 3.5, -15),
        (48.5, 45, 4.2, -15),
        (52, 38, 8, -14),
    ):
        st("cello", t, k, l, v, 0.4, 1700)
    for t, k, l, v, p in (
        (16, 62, 8.5, -20, -0.5),
        (24, 57, 8.5, -19, -0.5),
        (24, 64, 8, -21, 0.2),
        (32, 57, 8.5, -17, -0.5),
        (32, 66, 8.5, -19, -0.2),
        (40, 59, 6.5, -16, -0.5),
        (40, 62, 6.5, -18, -0.2),
        (46, 55, 3.6, -18, -0.5),
        (48.5, 57, 4, -18, -0.5),
        (52, 57, 8, -17, -0.5),
        (52, 66, 7.5, -20, -0.2),
    ):
        st("viola", t, k, l, v, p)
    for t, k, l, v in ((33, 50, 7, -19), (40.5, 55, 6, -19), (52.5, 50, 6.5, -20)):
        st("horn", t, k, l, v, -0.1, 1100)
    for t, k, v, p in ((6, 81, -25, 0.8), (22, 74, -23, -0.8), (36, 78, -24, 0.7), (44, 81, -25, -0.7), (54, 81, -24, 0.6)):
        P.append((N(note("vib", k, 9, 1.5, 4), -8), t * b, v, p))
    y = hp(room(mix(80, *P), 2.6, -11, 2800, True)[: int(81 * SR)], 35)
    save("ending", N(fade(y, 0.01, 6), -5, -19), 112)
