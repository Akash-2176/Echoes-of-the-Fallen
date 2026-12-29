from lib import *


def seg(x, a, b, i=0.004, o=0.03):
    return fade(x[int(a * SR) : int(b * SR)], i, o)


M = lambda p: mono(load(F(p)))
pick = set(sys.argv[1:])
W = lambda n: not pick or n in pick
if W("small"):
    save("paper", norm(fade(trim(hp(M("oga-various*/Paper Sound - 4.wav"), 120), -40), 0.01, 0.1), -5, -20), 72)
    save(
        "pickup",
        norm(
            mix(
                0.7,
                (norm(hp(M("oga-50*/handleSmallLeather.ogg"), 90), -3), 0, 0),
                (norm(hp(M("oga-50*/cloth4.ogg"), 110), -3), 0.1, -7),
            ),
            -5,
            -20,
        ),
        64,
    )
    save(
        "camera_raise",
        norm(
            fade(
                mix(
                    0.75,
                    (norm(hp(M("oga-50*/cloth1.ogg"), 130), -3), 0, 0),
                    (norm(hp(M("oga-50*/beltHandle1.ogg"), 150), -3), 0.18, -7),
                    (norm(hp(M("oga-mech*/lightclunk1.wav"), 200), -3), 0.45, -15),
                ),
                0.01,
                0.1,
            ),
            -6,
            -22,
        ),
        64,
    )
    save(
        "camera_lower",
        norm(
            fade(
                mix(
                    0.65,
                    (norm(rate(hp(M("oga-50*/cloth3.ogg"), 110), 0.92), -3), 0, 0),
                    (norm(hp(M("oga-50*/handleSmallLeather2.ogg"), 110), -3), 0.22, -5),
                ),
                0.01,
                0.12,
            ),
            -6,
            -23,
        ),
        64,
    )
    s = src("Camera*/shutter.wav", 1.0, 2.0)
    s = gate(s, 24, prof=(0, 0.12), k=2.5)
    s = hp(s, 110)
    one = seg(s, 0.165, 0.50, 0.004, 0.04)
    low = lp(rate(seg(s, 0.19, 0.29, 0.002, 0.03), 0.42), 900)
    save("shutter", norm(mix(0.42, (norm(one, -3), 0, 0), (norm(low, -3), 0.03, -5)), -2, -17), 96)
    r = M("oga-some*/handbrake.wav")
    r = hp(r, 900)
    cl = [(0.095, 0.118), (0.118, 0.14), (0.145, 0.168), (0.175, 0.2), (0.205, 0.24)]
    P = []
    t = 0.03
    for i in range(13):
        a, b = cl[i % 5]
        P.append(
            (norm(fade(rate(r[int(a * SR) : int(b * SR)], 1.45 + 0.03 * (i % 3)), 0.001, 0.008), -3), t, -6 + rng.uniform(-3, 0))
        )
        t += 0.036 if i < 9 else 0.043
    P += [
        (norm(hp(M("oga-mech*/lightclunk1.wav"), 180), -3), t + 0.02, -1),
        (norm(hp(M("oga-mech*/lightclunk2.wav"), 180), -3), t + 0.16, -5),
        (norm(eq(rate(r[int(0.25 * SR) : int(0.29 * SR)], 1.2), 1500, 3), -3), t + 0.16, -9),
    ]
    y = mix(1.0, *P)
    y = lp(y, 8500, 2)
    save("film_wind", norm(fade(y, 0.002, 0.1), -6, -22), 72)
    c = hp(M("oga-202*/Camera_02.wav"), 180)
    save(
        "camera_empty",
        norm(
            fade(
                mix(
                    0.22,
                    (norm(seg(c, 0.045, 0.075, 0.002, 0.015), -3), 0, 0),
                    (norm(trim(rate(hp(M("oga-mech*/lightclunk2.wav"), 200), 1.2), -14, 0.006), -3), 0.02, -2),
                ),
                0.001,
                0.06,
            ),
            -6,
            -22,
        ),
        64,
    )
if W("flash"):
    w = src("*/G32-14*", 4, 44)
    w = bp(w, 1095, 1150, 6)
    n = int(2.4 * SR)
    t = np.linspace(0, 1, n)
    r = 1.1 + 3.0 * (1 - np.exp(-3.2 * t)) / (1 - np.exp(-3.2))
    y = warp(w, r)
    y = y / np.sqrt(uniform_filter1d(y[:, 0] ** 2, 2400) + 1e-9)[:, None] * 0.1
    y2 = warp(w[SR * 8 :], r * 0.5)
    y2 = y2 / np.sqrt(uniform_filter1d(y2[:, 0] ** 2, 2400) + 1e-9)[:, None] * 0.05
    m = min(len(y), len(y2))
    y = (y[:m] + y2[:m]) * (0.25 + 0.75 * np.linspace(0, 1, m)[:, None])
    tick = hp(M("oga-sfx*/*switch off.wav"), 300)[int(0.44 * SR) : int(0.6 * SR)]
    save("flash_charge", norm(fade(mix(2.4, (norm(y, -14), 0.03, 0), (norm(tick, -14), 0, -2)), 0.002, 0.35), -16), 64)
if W("gate"):
    k = gate(src("*/R26-04*", 2.6, 12.4), 14, pc=4)
    mo = hp(M("oga-100-cc0-metal*/metal_open_01.ogg"), 80)
    sl = gate(src("*/G31-42*", 7.7, 9.6), 14, pc=15)
    iron = hp(M("oga-100-cc0-metal*/metal_slam_01.ogg"), 60)
    sq = gate(src("*/G27-02*", 5.5, 12), 16, pc=20)
    y = mix(
        7.6,
        (norm(rate(mo, 0.5), -3), 0, -2),
        (norm(rate(iron, 0.5), -3), 0.35, -8),
        (norm(fade(rate(seg(k, 0.7, 6.6, 0.4, 0.6), 1.0), 0.4, 0.6), -3, -15), 0.6, -1),
        (norm(rate(seg(sq, 1.2, 5.5, 0.3, 0.6), 0.62), -3), 1.2, -17),
        (norm(seg(k, 7.2, 9.2, 0.2, 0.4), -3, -14), 5.0, -3),
        (norm(rate(seg(sl, 0.2, 1.6, 0.005, 0.4), 0.8), -3), 6.35, -1),
    )
    y = shelf(y, 150, 4)
    save("gate_open", norm(fade(y, 0.002, 0.3), -3, -16), 80)
if W("gen"):
    s = src("*/*Large_industrial_gen*", 0, 54)
    s = hp(s, 45)
    d = hp(src("*/G40-14*", 2.2, 50), 35)
    p = lp(hp(src("aporee_54079*/*.mp3", 110, 130), 50), 2500, 2)
    L = 10.0
    ls = loop(steady(s[int(24 * SR) : int(50 * SR)], 1, 0.9), L, 1.5, 0.4)
    ld = loop(steady(d[int(20 * SR) : int(46 * SR)], 1, 0.9), L, 1.5, 0.4)
    lq = loop(steady(p, 1, 0.9), L, 1.5, 0.4)
    G = mix(L, (level(lp(ls, 4500, 2), -20), 0, 0), (level(ld, -20), 0, -2), (level(lq, -20), 0, -7))
    G = norm(G, -6, -18)
    save("generator", G, 88, L)
    c = hp(src("*/G13-01*", 15.8, 18.6), 60)
    c = lp(rate(c, 0.62), 2200, 2)
    up = s[int(5.4 * SR) : int(16 * SR)]
    up = rate(up[int(0 * SR) :], 1.25)
    g2 = np.tile(G, (1, 1))
    g2 = warp(np.tile(G, (2, 1)), np.r_[np.linspace(0.35, 1, int(2.6 * SR)) ** 0.8, np.ones(int(4 * SR))])
    g2 = g2[: int(5.2 * SR)] * np.linspace(0, 1, int(5.2 * SR))[:, None] ** 0.6
    kick = norm(rate(M("oga-mech*/clank1.wav"), 0.4), -3)
    y = mix(
        8.0,
        (kick, 0, -8),
        (norm(fade(c[: int(2.3 * SR)], 0.02, 0.3), -6, -20), 0.15, 0),
        (norm(seg(up, 0, 3.6, 0.1, 1.8), -5, -18), 1.9, 0),
        (norm(kick, -3), 2.1, -7),
        (norm(g2, -5, -17), 2.6, 0),
    )
    save("generator_start", norm(fade(y, 0.002, 0.9), -3, -16), 80)
if W("mech"):
    mi = hp(M("oga-metal-i*/x/*/metal_interaction1.wav"), 90)
    la = hp(M("oga-50*/metalLatch.ogg"), 90)
    so = M("oga-sfx*/*switch off.wav")[int(0.44 * SR) :]
    save(
        "fuse_in",
        norm(mix(0.9, (norm(mi, -3), 0, -7), (norm(rate(la, 0.7), -3), 0.3, -3), (norm(rate(so, 0.6), -3), 0.33, 0)), -3, -18),
        72,
    )
    v = gate(src("*/*Car_gear_shift*", 9.0, 11.0), 14, pc=15)
    v = trim(v, -30)
    sn = M("oga-sfx*/*switch on.wav")[int(0.48 * SR) :]
    save(
        "lever",
        norm(
            fade(
                mix(
                    1.3,
                    (norm(rate(v[: int(0.8 * SR)], 0.78), -3), 0, -2),
                    (norm(rate(sn, 0.5), -3), 0.42, 0),
                    (norm(rate(M("oga-mech*/clank1.wav")[int(0.15 * SR) :], 0.5), -3), 0.43, -9),
                ),
                0.002,
                0.3,
            ),
            -3,
            -17,
        ),
        72,
    )
    o = M("oga-old*/*.mp3")
    cb = gate(src("*/*Elevator_doors_or*", 12.4, 14.6), 14, pc=15)
    o = hp(o, 55)
    save(
        "lift_doors",
        norm(fade(mix(4.0, (norm(rate(o, 0.85), -3), 0.05, 0), (norm(rate(cb, 0.9), -3), 1.95, -5)), 0.05, 0.4), -4, -18),
        80,
    )
    e = src("*/G32-14*", 5, 50)
    e = hp(e, 50)
    e = eq(e, 1120, -14, 6)
    e = rate(e, 0.6)
    e = lp(e, 1700, 2)
    hum = lp(src("*/G40-14*", 22, 48), 220)
    hum = rate(hum, 0.8)
    L = 9.0
    y = mix(L, (level(loop(steady(e), L, 1.2, 0.4), -20), 0, 0), (level(loop(steady(hum), L, 1.2, 0.4), -20), 0, -3))
    save("lift_run", norm(y, -6, -21), 72, L)
print("ok")
