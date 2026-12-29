from lib import *
import inst

# ---------- steps
g = [f for f in sorted(glob.glob("../sound-src/oga-42*/x/**/*.flac", recursive=True)) if "gravel_and" not in f]


def snr(f):
    m = load(f).mean(1)
    m = bp(m[:, None], 250, 6000)[:, 0]
    e = np.sqrt(uniform_filter1d(m**2, 960))
    return db(e.max() / np.percentile(e, 8))


g = sorted(g, key=snr, reverse=True)[:6]
print([os.path.basename(f)[-6:-5] for f in g], [round(snr(f)) for f in g])
for i, f in enumerate(g, 1):
    x = mono(load(f))
    x = gate(hp(np.pad(x, ((9600, 9600), (0, 0)), mode="reflect"), 90), 14)[9600:-9600]
    x = x + hp(x, 1400, 2) * 1.3
    x = lp(x, 9500, 2)
    sw = lp(hp(src("oga-walking*/SnowWalk" + ("2" if i % 2 else "") + ".ogg"), 500), 9000, 2)
    sw = rate(sw, [0.92, 1.06, 0.98, 1.12, 0.88, 1.02][i - 1])
    x = mix(len(x) / SR, (norm(x, -6), 0, 0), (norm(fade(sw[: int(0.33 * SR)], 0.01, 0.15), -6), 0.0, -11))
    save(f"step_snow_{i}", norm(fade(trim(x, -32), 0.012, 0.09), -4, -19), 64)
w = src("oga-steps*/*.wav")
w = hp(w, 45)
m = np.abs(w[:, 0])
e = uniform_filter1d(m, 480)
pk = []
th = e.max() * 0.25
j = 0
while j < len(e):
    if e[j] > th:
        k = j + int(np.argmax(e[j : j + 4800]))
        pk.append(k)
        j = k + int(0.35 * SR)
    else:
        j += 100
print("wood hits", [round(k / SR, 2) for k in pk])
for i in range(5):
    k = pk[i]
    b = w[max(0, k - int(0.04 * SR)) : k + int(0.38 * SR)]
    b = fade(b, 0.004, 0.15)
    t = hp(src(f"oga-50*/footstep0{[0,2,4,6,8][i]}.ogg"), 120)
    t = lp(trim(t, -30), 3800, 2)
    ip = int(np.argmax(np.abs(b[:, 0])))
    it = int(np.argmax(np.abs(t[:, 0])))
    at = max(0, (ip - it) / SR)
    y = mix(0.45, (norm(b, -6), 0, 0), (norm(t, -6), at, -5))
    save(f"step_wood_{i+1}", norm(fade(y, 0.003, 0.12), -4, -18), 64)
for i, n in enumerate(("L1", "R1", "L2", "R2", "L3"), 1):
    x = hp(src(f"oga-fant*/x/*/flac/Fantozzi-Stone{n}.flac"), 70)
    x = lp(x, 8000, 2)
    x = eq(x, 3000, -3)
    x = eq(x, 160, 5)
    y = room(x, 0.35, -20, 3500)
    save(f"step_concrete_{i}", norm(fade(trim(y, -40), 0.002, 0.12), -4, -19), 64)
b = gate(src("*/R15-54*", 1.6, 8.0), 16, pc=8)
save("step_run_breath_1", norm(fade(trim(lp(hp(b[int(1.05 * SR) : int(2.05 * SR)], 180), 6500), -30), 0.05, 0.15), -6, -24), 64)
save("step_run_breath_2", norm(fade(trim(lp(hp(b[int(2.35 * SR) : int(3.3 * SR)], 180), 6500), -30), 0.05, 0.15), -6, -24), 64)
# ---------- trees
tc = lambda a, b: gate(src("aporee_54309*/*.mp3", a, b), 16, k=1.8)
x = tc(19.5, 23.6)
save("trees_creak_1", norm(fade(hp(x[int(0.8 * SR) : int(3.6 * SR)], 60), 0.15, 0.5), -4, -20), 64)
x = tc(227.2, 232.6)
save("trees_creak_2", norm(fade(hp(x[int(0.6 * SR) : int(4.8 * SR)], 60), 0.15, 0.6), -4, -20), 64)
x = mix(
    4.0,
    (fade(gate(src("aporee_54310*/*.mp3", 46.8, 49.6), 14), 0.2, 0.5), 0, 0),
    (fade(gate(src("aporee_54310*/*.mp3", 52.8, 55.0), 14), 0.2, 0.4), 2.0, -3),
)
save("trees_creak_3", norm(fade(hp(x, 50), 0.1, 0.5), -4, -20), 64)
# ---------- car : one recording, a large car from inside
C = "*/*Large_car_interior_start*"


def eng(a, b, L):
    x = src(C, a, b)
    x = hp(x, 38)
    x = steady(x, 0.8, 0.9)
    return loop(x, L, 1.2, 0.25)


lo = eng(26, 40, 9.0)
lo = lp(lo, 3200, 2)
save("car_engine", norm(lo, -6, -20), 80, 9.0)
hi = eng(86, 101, 9.0)
hi = lp(hi, 4500, 2)
save("car_engine_high", norm(hi, -6, -19), 80, 9.0)
st = src("*/G13.1-06*", 34, 40.5)
s0 = src(C, 2.9, 8.5)
print("done")
