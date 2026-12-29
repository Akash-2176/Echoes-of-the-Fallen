from lib import *
import inst


def seg(x, a, b, i=0.004, o=0.03):
    return fade(x[int(a * SR) : int(b * SR)], i, o)


M = lambda p: mono(load(F(p)))
BANK = {}


def bank(pat, off):
    if pat not in BANK:
        BANK[pat] = [(inst.nm(f) + off, f) for f in glob.glob("../sound-src/" + pat)]
    return BANK[pat]


CACHE = {}


def note(kind, m, dur=None, a=0.0, r=0.5):
    pat, off = {
        "piano": ("VCSL/JHPiano*", 0),
        "cello": ("VSCO-2-CE/susvib*", 12),
        "bass": ("VSCO-2-CE/BKC*", 12),
        "vln": ("VSCO-2-CE/Vln*", 12),
        "vib": ("VCSL/Vibes*", 12),
        "bell": ("VCSL/chimes*", 12),
    }[kind]
    k, f = min(bank(pat, off), key=lambda q: (abs(q[0] - m), q[0]))
    if f not in CACHE:
        x = load(f)
        x = x - x.mean(0)
        x = trim(x, -40 if kind != "piano" else -30, 0.004)
        CACHE[f] = norm(x, -6)
    x = rate(CACHE[f], 2 ** ((m - k) / 12)) if m != k else CACHE[f]
    if dur:
        x = x[: int(dur * SR)]
    return fade(x, a, min(r, len(x) / SR * 0.6))


pick = set(sys.argv[1:])
W = lambda n: not pick or n in pick
if W("wind"):
    w = src("aporee_26500*/*.mp3", 141.0, 206, mono=False)
    w = hp(w, 85)
    w = np.stack([gate(w[:, [c]], 20, pc=6, k=1.3)[:, 0] for c in (0, 1)], 1)
    w = lp(w, 1500, 4)
    w = lp(w, 1100, 2)
    # real lulls: below a threshold the wind falls away to silence
    e = uniform_filter1d(np.sqrt(uniform_filter1d((w**2).mean(1), int(1.2 * SR))), int(0.8 * SR))
    q = np.percentile(e, 75)
    g = np.clip((e / q - 0.16) / 0.42, 0, 1) ** 1.3
    g = uniform_filter1d(g, int(1.5 * SR))
    w = w * g[:, None]
    L = 60.0
    y = loop(w, L, 3.0, 0.5)
    y = y / np.sqrt((y**2).mean(0))
    save("wind_far", norm(y, -8, -24), 80, L)

    def gust(a, b, i, o, cut):
        x = src("aporee_30717*/*.mp3", a, b, mono=False)
        x = hp(x, 70)
        x = np.stack([gate(x[:, [c]], 14, pc=8, k=1.3)[:, 0] for c in (0, 1)], 1)
        return fade(lp(x, cut, 2), i, o, 1.6)

    howl = lambda a, b, r, i, o: fade(rate(lp(gate(src("*/*Whistling_wind_good*", a, b), 14, pc=8), 1500, 2), r), i, o, 1.5)
    T = lambda x: np.stack([x[:, 0], np.r_[np.zeros(900), x[:-900, 0]]], 1)
    a = gust(139.6, 147.8, 2.2, 3.2, 1700)
    save(
        "wind_gust_1",
        norm(mix(8.2, (norm(a, -3, -18), 0, 0), (norm(T(howl(20, 27, 0.92, 2, 3)), -3, -18), 0.8, -7, -0.35)), -6, -20),
        80,
    )
    a = gust(212, 219.5, 2.4, 3.4, 1500)
    save(
        "wind_gust_2",
        norm(mix(7.5, (norm(a, -3, -18), 0, 0), (norm(T(howl(13, 19.5, 0.85, 2, 3)), -3, -18), 0.4, -5, 0.4)), -6, -20),
        80,
    )
    a = src("aporee_26500*/*.mp3", 151, 160, mono=False)
    a = fade(lp(hp(a, 90), 1800, 2), 2.2, 4, 1.5)
    save(
        "wind_gust_3",
        norm(mix(9, (norm(a, -3, -18), 0, 0), (norm(T(howl(29.5, 38, 1.05, 3, 4)), -3, -18), 0.3, -8, 0)), -6, -20),
        80,
    )
if W("van"):
    br = gate(src("*/R15-55*", 2.5, 6.6), 16, pc=8)
    inh = rate(lp(br, 3500, 2)[int(0.2 * SR) : int(1.0 * SR)], 0.62)
    gong = note("bass", 28, 2.2, 0.0, 0.4)  # reversed bow = rising
    G = mono(load(F("VCSL/gong_p.wav"))[: int(2.0 * SR)])
    ghost = rev(lp(M("oga-ghost*/*"), 1400, 2))
    ghost = rate(ghost[int(1.6 * SR) :], 0.9)
    n = int(1.25 * SR)
    env = np.linspace(0, 1, n)[:, None] ** 2.6
    a = lp(rev(rate(G, 0.8))[-n:], 700) * env
    b = lp(ghost, 1300)[-n:]
    b = b * env[-len(b) :]
    c = lp(rev(rate(inh, 1))[:n], 1600)
    c = c * env[: len(c)]
    y = mix(1.9, (norm(a, -3), 0, 0), (norm(b, -3), n / SR - len(b) / SR, -4), (norm(c, -3), n / SR - len(c) / SR, -9))
    k = int(1.25 * SR)
    cut = np.r_[
        np.ones(k - int(0.09 * SR)),
        0.5 + 0.5 * np.cos(np.linspace(0, np.pi, int(0.09 * SR))),
        0 * np.exp(-np.arange(len(y) - k) / SR / 0.03),
    ][:, None]
    y = y * cut
    th = fade(lp(rate(hp(M("oga-50*/bookClose.ogg"), 40), 0.45), 260), 0.004, 0.25)
    y = mix(1.9, (y, 0, 0), (norm(th, -3), 1.24, -9))
    save("vanish", norm(fade(y, 0.05, 0.2), -4, -18), 72)
    ice = [trim(M(f"oga-ice*/LedasLuzta{i}.ogg"), -26) for i in ("33", "4", "5")]
    tr = M("oga-tree*/*.flac")
    wd = gate(src("*/R26-05*", 5.2, 7.2), 16, pc=20)
    sn = gate(src("*/R10-35*", 2.2, 3.6), 14, pc=8)
    y = mix(
        3.0,
        (norm(lp(rate(ice[0], 0.5), 5000, 2), -3), 0, -3),
        (norm(lp(rate(ice[1], 0.62), 4500, 2), -3), 0.42, -7),
        (norm(rate(tr[int(0.2 * SR) : int(1.6 * SR)], 0.6), -3), 0.25, -10),
        (norm(rate(wd, 0.6), -3), 0.5, -3),
        (norm(fade(rate(lp(sn, 2500, 2), 0.75), 0.1, 0.6), -3), 0.9, -4),
        (norm(fade(rate(M("oga-50*/bookPlace1.ogg"), 0.4), 0.003, 0.2), -3), 1.55, -2),
        (norm(lp(rate(ice[2], 0.7), 5000, 2), -3), 1.65, -13),
    )
    save("appear", norm(fade(trim(room(y, 0.5, -20, 2500), -24, 0.01), 0.004, 0.5), -4, -18), 72)
if W("walk"):
    d = gate(src("*/R10-35*", 0, 20), 12, pc=8)
    e = uniform_filter1d(bp(d, 200, 4000)[:, 0] ** 2, int(0.25 * SR))
    P = []
    t = 0
    pk = [2.35, 3.2, 4.2, 5.0]
    thud = M("oga-50*/bookPlace2.ogg")
    for i, t in enumerate(pk, 1):
        a = int((t - 0.45) * SR)
        c = a + int(np.argmax(e[a : a + int(0.9 * SR)]))
        s = d[max(0, c - int(0.13 * SR)) : c + int(0.5 * SR)]
        s = rate(fade(s, 0.05, 0.28), 0.66)
        s = lp(s, 3600, 2)
        s = eq(s, 150, 5)
        sq = rate(fade(gate(src("*/R10-35*", t + 3, t + 3.6), 12, pc=8), 0.05, 0.2), 0.5)
        y = mix(
            1.15,
            (norm(s, -3, -15), 0, 0),
            (norm(eq(lp(rate(thud, 0.36 + 0.02 * i), 320), 70, 6), -3), 0.1, -5),
            (norm(lp(sq, 1500), -3), 0.3, -11),
        )
        save(f"walker_step_{i}", norm(fade(y, 0.03, 0.3), -3, -15), 72)
    h = gate(src("*/R15-47*"), 18, pc=6)
    h = lp(hp(h, 120), 2600, 2)
    a = rate(h[int(0.7 * SR) : int(2.55 * SR)], 0.52)
    b = rate(h[int(2.7 * SR) : int(4.7 * SR)], 0.45)
    hb = gate(src("*/R14-04*", 14, 18), 14, pc=10)
    L = 13.0
    click = rate(gate(src("*/R26-05*", 10.2, 12.2), 14, pc=15), 0.6)
    y = mix(
        L,
        (norm(fade(rev(a), 0.8, 0.25, 1.4), -6), 0.4, -3),
        (norm(fade(b, 0.35, 1.4, 1.4), -6), 4.3, 0),
        (norm(fade(lp(rate(hb[: int(1.6 * SR)], 0.5), 900), 0.6, 1.2), -6), 4.5, -9),
        (norm(fade(rev(rate(h[int(4.9 * SR) : int(5.9 * SR)], 0.6)), 0.3, 0.05), -6), 9.6, -6),
        (norm(fade(click[: int(1.5 * SR)], 0.1, 0.4), -6), 8.9, -15),
    )
    y = eq(y, 420, 4, 1.6)
    y[: int(0.3 * SR)] = fade(y[: int(0.3 * SR)], 0.3, 0)
    save("walker_breath", norm(y, -6, -22), 64, L)
    y = mix(
        6.0,
        (norm(note("bass", 26, 6, 2.4, 2.6), -6), 0, 0, -0.5),
        (norm(note("bass", 27, 6, 3.0, 2.4), -6), 0, -4, 0.5),
        (norm(fade(lp(rate(gate(src("aporee_54310*/*.mp3", 46.8, 49.6), 14), 0.45), 900), 1, 1.5), -6), 0.6, -7, 0.3),
        (norm(fade(lp(load(F("VCSL/gong_scrape_mf.wav")), 1600)[: int(5 * SR)], 2.2, 2.2), -6), 0.5, -13),
    )
    save("walker_near", norm(fade(y, 1.2, 2.2), -6, -18), 96)
if W("scream"):
    s = gate(src("*/R28-48*", 2.8, 4.0), 16, pc=5)
    s2 = gate(src("*/R28-48*", 4.4, 6.0), 16, pc=5)
    el = gate(src("*/G12-18*", 2.0, 4.6), 14, pc=5)
    be = gate(src("*/R19-13*", 3.0, 6.0), 14, pc=5)
    mr = M("oga-cc0-deep*/*.wav")
    br = gate(src("*/R21-30*", 35.5, 39.6), 16, pc=10)
    T = lambda x, r0, r1: warp(x, np.linspace(r0, r1, int(len(x) / min(r0, r1))))
    y = mix(
        3.4,
        (norm(fade(T(s, 0.62, 0.4), 0.03, 0.5), -4), 0.0, -2),
        (norm(fade(T(s2, 0.7, 0.45), 0.05, 0.9), -4), 0.35, -3),
        (norm(fade(T(br, 0.55, 0.38)[: int(2.8 * SR)], 0.08, 1), -4), 0.2, -7),
        (norm(fade(rate(el, 0.6), 0.04, 1.1), -4), 0.05, -4),
        (norm(fade(rate(be, 0.7), 0.02, 1.2), -4), 0.1, -5),
        (norm(fade(rate(mr, 0.8)[: int(3 * SR)], 0.01, 1.2), -4), 0, -3),
    )
    y = lp(hp(y, 60), 4600, 2)
    y = eq(y, 3000, -5)
    y = np.tanh(y * 1.3) / 1.3
    y = room(y, 0.9, -13, 2600)
    save("walker_scream", norm(fade(trim(shelf(y, 160, 5), -18, 0.03, 1.2), 0.02, 1.2), -3, -14), 96)
    ice = [M(f"oga-ice*/LedasLuzta{i}.ogg") for i in ("", "2", "33", "4")]
    cutS = fade(lp(rate(s, 0.5)[: int(0.28 * SR)], 2500), 0.005, 0.05)
    wc = [M(f"oga-100-cc0-metal*/wood_cracking_0{i}.ogg") for i in (1, 2, 3, 4)]
    P = [
        (norm(cutS, -4), 0, -6),
        (norm(rate(ice[2], 0.7), -3), 0.16, 0),
        (norm(rate(ice[0], 0.55), -3), 0.2, -4),
        (norm(rate(ice[3], 0.8), -3), 0.5, -9),
        (norm(rate(ice[1], 0.9), -3), 0.95, -15),
    ]
    for k in range(10):
        P.append((norm(lp(rate(wc[k % 4], 0.5 + 0.05 * (k % 5)), 6000, 2), -3), 0.3 + 1.3 * (k / 10) ** 1.4, -11 - k * 1.2))
    save("walker_freeze", norm(fade(room(lp(mix(2.2, *P), 7000, 2), 0.8, -15, 4500), 0.002, 0.7), -3, -17), 80)
    y = mix(
        3.6,
        (norm(eq(lp(rate(M("oga-50*/bookPlace2.ogg"), 0.28), 300), 55, 6), -3), 0, 0),
        (norm(fade(rate(lp(mr, 900), 0.55)[: int(2.6 * SR)], 0.004, 1.6), -3), 0, -6, -0.3),
        (norm(fade(lp(rev(rate(h0 := gate(src("*/R15-54*", 7.0, 8.0), 14, pc=8), 0.7)), 2200), 0.02, 0.02), -3), 0.05, -6),
        (norm(fade(lp(load(F("VCSL/gong_2_mp.wav")), 700)[: int(3.4 * SR)], 0.003, 2.6), -3), 0.02, -5),
        (norm(note("bass", 25, 3.4, 0.02, 2.4), -3), 0, -6, 0.3),
        (norm(note("bass", 26, 3.4, 0.02, 2.4), -3), 0, -7, -0.4),
    )
    save("caught", norm(fade(y, 0.001, 1.6), -2.5, -15), 112)
if W("heart"):
    h = src("*/*Human_heartbeat_CS*", 0.3, 29.5)
    e = np.sqrt(uniform_filter1d(lp(hp(h, 40), 180)[:, 0] ** 2, 2400))
    e -= e.mean()
    ac = np.correlate(e[::480], e[::480], "full")[len(e[::480]) - 1 :]
    lag = 40 + np.argmax(ac[40:200])
    T = lag * 0.01
    print("beat", T)
    n8 = 8 * T
    m = h
    m = lp(hp(gate(m, 20, pc=20, k=2), 32), 420, 2)
    m = eq(m, 60, 5)
    r = n8 / 8.0
    m = rate(m, r) if abs(r - 1) > 1e-4 else m  # exactly 1 beat per second
    e = np.sqrt(uniform_filter1d(m[:, 0] ** 2, 1200))
    s = int(np.argmin(e[:SR]))
    y = loop(m[max(0, s - 1200) :], 8.0, 0.08, 0.06)
    save("heartbeat", norm(y, -5, -18), 64, 8.0)
if W("theme"):
    # D minor, 46 bpm, mostly silence. (beat, midi, gain)
    b = 60 / 46
    P = []
    pn = lambda t, m, g, l=9: P.append(
        (norm(lp(note("piano", m, l, 0, min(4, l * 0.6)), 4200, 2), -8), t * b + 0.3 + rng.uniform(-0.02, 0.02), g, (m - 62) / 40)
    )
    for t, m, g in [
        (0, 38, -7),
        (0.02, 57, -12),
        (2, 65, -6),
        (3, 64, -9),
        (4, 57, -10),
        (5.5, 62, -7),
        (8, 36, -8),
        (8.03, 55, -13),
        (10, 64, -7),
        (11, 62, -9),
        (12, 57, -9),
        (16, 34, -7),
        (16.02, 53, -12),
        (18, 62, -6),
        (19, 69, -8),
        (20, 67, -9),
        (21.5, 65, -7),
        (24, 31, -8),
        (24.03, 50, -12),
        (26, 58, -9),
        (27, 62, -8),
        (28, 64, -9),
        (32, 38, -7),
        (32.02, 57, -13),
        (34, 65, -6),
        (35, 64, -8),
        (36, 69, -6),
        (37.5, 74, -9),
        (40, 34, -8),
        (40.03, 53, -12),
        (42, 72, -9),
        (43, 69, -8),
        (44, 65, -8),
        (47, 33, -8),
        (47.03, 52, -12),
        (49, 61, -9),
        (50, 64, -10),
        (54, 38, -9),
        (55, 65, -10),
        (56.5, 64, -13),
    ]:
        pn(t, m, g)
    ce = lambda t, m, g, l, p=0.3: P.append((norm(lp(note("cello", m, l, 2.0, 2.8), 1900, 2), -8), t * b + 0.1, g - 7, p))
    for t, m, g, l in [
        (16, 46, -10, 8),
        (20, 43, -12, 6),
        (24, 43, -10, 8),
        (28, 45, -12, 6),
        (32, 50, -9, 8),
        (32.4, 57, -15, 8),
        (36, 53, -10, 7.5),
        (40, 46, -10, 8),
        (44, 48, -12, 6),
        (47, 45, -10, 8.5),
        (54, 38, -11, 8.5),
    ]:
        ce(t, m, g, l, 0.35 if m < 50 else -0.2)
    for t, m, g, p in [(6, 81, -24, 0.8), (22, 74, -22, -0.8), (38, 81, -23, 0.7), (52, 74, -23, -0.7), (57, 81, -24, 0.6)]:
        P.append((norm(note("vib", m, 9, 1.5, 4), -8), t * b, g, p))
    for t, m, g in [(0, 74, -19), (32, 74, -19), (58, 62, -15)]:
        P.append((norm(lp(note("bell", m, 10, 0, 5), 3500, 2), -8), t * b + 0.3, g, -0.4))
    y = room(mix(84, *P), 2.8, -12, 2800, True)[: int(86 * SR)]
    y = hp(y, 35)
    save("theme", norm(fade(y, 0.01, 5), -5, -19), 112)
if W("music"):
    L = 28.0
    tot = 36
    P = []
    for t in range(0, 40, 7):
        P += [(norm(note("bass", 26, 11, 3, 4), -8), t, 0, -0.55), (norm(note("bass", 26.35, 11, 3.5, 4), -8), t + 3.2, -3, 0.6)]
    for t in range(1, 40, 9):
        P += [
            (norm(lp(note("cello", 38, 8.5, 2.5, 3), 900), -8), t, -9, 0.7),
            (norm(lp(note("cello", 39, 8.5, 3, 3), 800), -8), t + 4, -13, -0.75),
        ]
    for t, m, pn in ((3, 81, -0.9), (12, 74, 0.9), (20, 82.0, 0.8), (31, 81, -0.9)):
        P.append((norm(rev(note("vib", m, 9, 0.5, 3)), -8), t, -25, pn))
    tg = gate(src("aporee_54310*/*.mp3", 100, 140, mono=False).mean(1, keepdims=True), 12)
    P += [
        (norm(fade(lp(rate(tg[: int(16 * SR)], 0.5), 350), 3, 4), -8), 2, -6, -0.3),
        (norm(fade(lp(rate(tg[int(17 * SR) : int(33 * SR)], 0.5), 350), 3, 4), -8), 17, -7, 0.4),
    ]
    y = mix(44, *P)[int(4 * SR) :]
    y = hp(lp(y, 2600, 2), 32)
    save("tension", norm(loop(y, L, 4.0, 0.3), -7, -21), 96, L)
    R = lambda x, t, w, l: room(x, t, w, l, True)
    y = mix(
        5.0,
        *[
            (norm(note("cello", m, 4.6, 0.7, 2.4), -8), t, g, p)
            for m, t, g, p in ((50, 0, 0, -0.5), (57, 0.1, -2, 0.4), (66 - 12, 0.2, -5, 0.1))
        ],
        *[
            (norm(note("vln", m, 4.4, 1.0, 2.4), -8), t, g, p)
            for m, t, g, p in ((62, 0.2, -7, 0.6), (66, 0.3, -9, -0.6), (69, 0.5, -12, 0.2))
        ],
        (norm(note("piano", 62, 5, 0, 2), -8), 0.35, -6, 0.1),
        (norm(note("piano", 69, 5, 0, 2), -8), 0.75, -10, 0.3),
    )
    save("relief", norm(fade(R(lp(y, 3200, 2), 2.2, -10, 2600), 0.2, 2.2), -6, -20), 112)
    y = mix(
        4.0,
        (norm(note("piano", 38, 4, 0, 2.5), -8), 0, 0, -0.3),
        (norm(note("piano", 63, 4, 0, 2.5), -8), 0.02, -9, 0.35),
        (norm(note("piano", 62, 4, 0, 2.5), -8), 0.0, -9, -0.1),
        (norm(note("vib", 81, 4, 0.6, 2.4), -8), 0.1, -14, 0.8),
        (norm(note("vib", 80, 4, 0.9, 2.4), -8), 0.2, -16, -0.8),
        (norm(note("bass", 26, 4, 0.05, 2.6), -8), 0, -3),
    )
    save("sting_soft", norm(fade(R(lp(y, 3500, 2), 2.0, -11, 2600), 0.001, 2.4), -5, -19), 112)
print("ok")
