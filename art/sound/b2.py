from lib import *

S0 = 0


def seg(x, a, b, i=0.004, o=0.03):
    return fade(x[int(a * SR) : int(b * SR)], i, o)


# car
idle = load(OUT + "car_engine.mp3")
x = gate(src("*/R04-16*", 5.4, 9.9), 10, prof=None, pc=3)
x = lp(hp(x, 60), 3800, 2)
x = eq(x, 130, 6)
save(
    "car_start",
    norm(
        fade(
            mix(
                4.4,
                (norm(x, -6, -19), 0, 0),
                (norm(idle[: int(3.0 * SR)], -6, -20) * np.linspace(0, 1, int(3.0 * SR))[:, None] ** 0.7, 1.4, -1),
            ),
            0.02,
            0.9,
        ),
        -5,
        -18,
    ),
    80,
)
x = src("*/G13.1-06*", 18.2, 20.9)
x = lp(hp(x, 45), 3500, 2)
x = eq(x, 110, 6)
i2 = idle[: int(2 * SR)]
w = warp(i2, np.r_[np.ones(int(1.5 * SR)), np.linspace(1, 0.25, int(0.75 * SR))])
w = w * np.r_[np.ones(int(1.45 * SR)), np.linspace(1, 0, len(w) - int(1.45 * SR))][:, None]
save("car_stop", norm(fade(mix(2.5, (norm(x, -6, -19), 0, 0), (norm(w, -6, -20), 0, -1)), 0.12, 0.25), -5, -19), 80)
d = gate(src("*/*Car_door_movement*"), 14, pc=20)
s = gate(src("*/G31-14*", 6.6, 9.0), 14, pc=20)
save("car_door", norm(mix(2.0, (seg(d, 4.85, 5.75), 0, 2), (seg(s, 0.45, 1.6, 0.004, 0.4), 0.78, 2)), -3, -17), 80)
x = mono(load(F("oga-some*/handbrake.wav")))
save("handbrake", norm(trim(lp(hp(x, 70), 9000, 2), -42), -4, -18), 64)
# tyres on snow: grains of the real snow steps, dense enough to be continuous
g = [mono(load(f)) for f in sorted(glob.glob("../sound-src/oga-42*/x/**/*.flac", recursive=True)) if "and_ice" not in f]
g = [norm(hp(q, 120), -6) for q in g]
L = 8.0
n = int(L * SR)
y = np.zeros(n)
for k in range(300):
    q = g[rng.integers(len(g))]
    a = int(rng.uniform(0.03, 0.22) * SR)
    b = int(rng.uniform(0.07, 0.2) * SR)
    z = rate(q[a : a + b], rng.uniform(0.62, 0.95))
    z = fade(z, 0.012, 0.03)[:, 0]
    p = rng.integers(n)
    idx = (p + np.arange(len(z))) % n
    y[idx] += z * 10 ** (rng.uniform(-14, 0) / 20)
y = np.tile(y, 3)[:, None]
y = lp(y, 2600, 2)
y = eq(y, 300, 4)
y = y[n : 2 * n]
y = y * (1 + 0.28 * np.sin(2 * np.pi * np.arange(n) / SR * 2.5) + 0.18 * np.sin(2 * np.pi * np.arange(n) / SR * 4.0 + 1))[:, None]
save("tyres_snow", norm(y, -6, -22), 64, L)
# fires
f = src("aporee_27776*/*.mp3", 17, 46)
f = hp(f, 70)
body = lp(src("oga-fire*/fire.wav", 2, 28), 500, 2)
f = gate(f, 12, pc=15, k=1.3)
L = 16.0
a = loop(f, L, 1.5, 0.3)
bd = loop(body, L, 1.5, 0.3)
y = mix(L, (level(a, -26), 0, 0), (level(bd, -35), 0, 0))
yy = np.tile(y, (3, 1))
yy = eq(lp(yy, 2600, 2), 330, 6)
yy = yy[len(y) : 2 * len(y)]
save("hut_stove", norm(yy, -5, -22), 72, L)
f = src("aporee_57170*/*.mp3", 231, 258)
f = gate(hp(f, 90), 14, pc=30, k=1.5)
a = loop(f, L, 1.5, 0.3)
bd = loop(eq(lp(hp(src("oga-some*/fire seamless.wav"), 60), 900, 2), 120, -4), 6.0, 1.0, 0.3)
bd = np.tile(bd, (3, 1))[: int(L * SR)]
k = int(0.8 * SR)
bd[-k:] *= np.linspace(1, 0, k)[:, None]
bd[:k] *= np.linspace(0, 1, k)[:, None]
bd[:k] += bd[k : 2 * k] * np.linspace(1, 0, k)[:, None] * 0.7
bd[-k:] += bd[-2 * k : -k] * np.linspace(0, 1, k)[:, None] * 0.7
a = norm(a, -3, -20)
y = mix(L, (a, 0, 0), (level(bd, -41), 0, 0))
save("brazier", norm(y, -4, -19), 80, L)
# lamps
b = src("*/G32-17*", 12.4, 16.9)
b = gate(b, 24, prof=None, pc=6, k=1.2) if 0 else b
b = lp(hp(b, 70), 1100, 4)
L = 3.0
h = loop(steady(b, 0.4, 0.9), L, 0.6, 0.4)
save("lamp_hum", level(h, -28), 64, L)
sw = mono(load(F("oga-sfx*/*switch on.wav")))
sw = sw[int(0.47 * SR) :]
ck = mono(load(F("oga-mech*/clank1.wav")))
bz = np.tile(h, (1, 1))
bz = np.tile(bz, (1, 1))[: int(1.6 * SR)]
env = np.r_[np.linspace(0, 1, int(0.12 * SR)), np.exp(-np.linspace(0, 7, int(1.48 * SR)))][: len(bz)]
save(
    "lamp_on",
    norm(
        fade(
            mix(
                1.9,
                (norm(rate(sw, 0.38), -3), 0, 0),
                (norm(rate(sw, 0.8), -3), 0.01, -8),
                (norm(lp(rate(ck, 0.42), 1500), -3), 0.03, -9),
                (norm(bz * env[:, None], -3), 0.09, -11),
            ),
            0.001,
            0.4,
        ),
        -3,
        -17,
    ),
    80,
)
# doors
do = mono(load(F("oga-door*/x/*/flac/*Open07.flac")))
dc = mono(load(F("oga-door*/x/*/flac/*Close06.flac")))
cr = gate(src("*/R26-05*", 0, 16), 16, pc=20)
save(
    "door_open",
    norm(
        fade(mix(2.3, (norm(do, -3), 0, 0), (norm(rate(seg(cr, 0.8, 2.3, 0.1, 0.35), 1.12), -3), 0.55, -9)), 0.001, 0.2), -4, -19
    ),
    72,
)
save(
    "door_close",
    norm(
        fade(
            mix(
                1.6,
                (norm(rate(seg(cr, 5.6, 7.0, 0.05, 0.2), 1.1), -3), 0, -14),
                (norm(rate(dc, 0.9), -3), 0.55, 0),
                (norm(eq(rate(dc, 0.55), 90, 4), -3), 0.56, -8),
            ),
            0.02,
            0.2,
        ),
        -3,
        -17,
    ),
    72,
)
print("ok")
