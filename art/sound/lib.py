import glob, os, json, sys
from a import *
from scipy.signal import butter, sosfiltfilt, stft, istft, resample_poly, fftconvolve
from scipy.ndimage import uniform_filter1d, minimum_filter1d, gaussian_filter

rng = np.random.default_rng(7)


def F(pat):
    g = sorted(glob.glob("../sound-src/" + pat, recursive=True))
    assert g, pat
    return g[0]


def src(pat, a=None, b=None, mono=True):
    x = load(F(pat), ss=a, t=None if b is None else b - (a or 0))
    x = x - x.mean(0)
    if mono:
        x = x.mean(1, keepdims=True)
    return x


def hp(x, f, o=4):
    return sosfiltfilt(butter(o // 2, f, "high", fs=SR, output="sos"), x, axis=0)


def lp(x, f, o=4):
    return sosfiltfilt(butter(o // 2, f, "low", fs=SR, output="sos"), x, axis=0)


def bp(x, a, b, o=4):
    return lp(hp(x, a, o), b, o)


def shelf(x, f, g):  # +g dB below f
    return x + lp(x, f, 2) * (10 ** (g / 20) - 1)


def eq(x, f, g, q=1.0):  # bell in frequency domain
    X = np.fft.rfft(x, axis=0)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    G = 10 ** (g / 20 * np.exp(-0.5 * (np.log2(np.maximum(fr, 1) / f) * q * 1.5) ** 2))
    return np.fft.irfft(X * G[:, None], len(x), axis=0)


def rate(x, r):
    n = int(len(x) / r)
    p = np.arange(n) * r
    if r > 1:
        x = lp(np.pad(x, ((0, 64), (0, 0))), min(23000, SR / 2 / r * 0.95), 8)
    i = np.arange(len(x))
    return np.stack([np.interp(p, i, x[:, c]) for c in range(x.shape[1])], 1) if r > 1 else cub(x, p)


def cub(x, p):  # 4 point hermite, x (n,c)
    y = np.pad(x, ((1, 3), (0, 0)))
    i = p.astype(int)
    f = (p - i)[:, None]
    a, b, c, d = y[i], y[i + 1], y[i + 2], y[i + 3]
    return b + 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))


def fade(x, i, o, p=1.0):
    x = x.copy()
    a = int(i * SR)
    b = int(o * SR)
    if a:
        a = min(a, len(x))
        x[:a] *= (np.sin(np.linspace(0, np.pi / 2, a)) ** (2 * p))[:, None]
    if b:
        b = min(b, len(x))
        x[-b:] *= (np.cos(np.linspace(0, np.pi / 2, b)) ** (2 * p))[:, None]
    return x


def gate(x, red=18, prof=None, pc=12, k=1.6, sm=2):
    """spectral noise reduction; prof=(a,b) seconds of noise only, else quiet percentile"""
    out = []
    for c in range(x.shape[1]):
        f, t, Z = stft(x[:, c], SR, nperseg=2048, noverlap=1536)
        P = np.abs(Z) ** 2
        if prof:
            N = P[:, (t >= prof[0]) & (t <= prof[1])].mean(1)
        else:
            N = np.percentile(uniform_filter1d(P, 5, axis=1), pc, axis=1) * 1.6
        N = uniform_filter1d(N, 3)[:, None]
        S = gaussian_filter(P, (1, sm))
        G = np.clip((S - k * N) / (S + 1e-20), 0, 1) ** 0.6
        G = np.maximum(G, 10 ** (-red / 20))
        _, y = istft(Z * G, SR, nperseg=2048, noverlap=1536)
        y = y[: len(x)]
        out.append(np.pad(y, (0, len(x) - len(y))))
    return np.stack(out, 1)


def mix(n, *parts):
    """parts: (x, at seconds, gain db[, pan -1..1]); returns n seconds; channels = max"""
    ch = max(2 if len(p) > 3 else p[0].shape[1] for p in parts)
    y = np.zeros((int(n * SR), ch))
    for p in parts:
        x, t, g = p[0], p[1], 10 ** (p[2] / 20)
        if len(p) > 3:
            a = (p[3] + 1) * np.pi / 4
            m = x if x.shape[1] == 2 else np.repeat(x, 2, 1)
            x = m * np.array([np.cos(a), np.sin(a)]) * np.sqrt(2)
        elif x.shape[1] < ch:
            x = np.repeat(x, ch, 1)
        i = int(t * SR)
        e = min(len(y), i + len(x))
        if e > i:
            y[i:e] += x[: e - i] * g
    return y


def mono(x):
    return x.mean(1, keepdims=True)


def norm(x, peak=-3, rms=None):
    """rms: target loudest-300ms RMS dB, held under peak by a soft limiter"""
    x = x - x.mean(0)
    if rms is not None:
        w = min(len(x), int(0.3 * SR))
        e = np.sqrt(uniform_filter1d((x**2).mean(1), w).max())
        x = x * 10 ** (rms / 20) / e
        c = 10 ** (peak / 20)
        m = np.abs(x).max(1)
        g = np.minimum(1, c / np.maximum(m, 1e-9))
        g = minimum_filter1d(g, int(0.006 * SR))
        g = uniform_filter1d(g, int(0.005 * SR))
        x = x * g[:, None]
        if np.abs(x).max() > c:
            x *= c / np.abs(x).max()
        return x
    return x * 10 ** (peak / 20) / np.abs(x).max()


def level(x, rms):
    return x * 10 ** (rms / 20) / np.sqrt((x**2).mean())


def trim(x, th=-45, pre=0.008, post=0.05):
    m = np.abs(x).max(1)
    e = uniform_filter1d(m, 96)
    i = np.where(e > e.max() * 10 ** (th / 20))[0]
    a = max(0, i[0] - int(pre * SR))
    b = min(len(x), i[-1] + int(post * SR))
    return x[a:b]


def loop(x, L, xf=1.0, search=0.05):
    """exactly periodic body of L seconds, cross faded over xf at its start with what follows its end"""
    n = int(round(L * SR))
    k = int(xf * SR)
    best = (-9, 0)
    m = x.mean(1)
    hi = min(int(search * SR) + 1, len(x) - n - k)
    assert hi > 0, ("too short", len(x) / SR, L, xf)
    for s in range(0, hi, 8):
        a = m[s : s + k]
        b = m[s + n : s + n + k]
        r = (a @ b) / np.sqrt((a @ a) * (b @ b) + 1e-12)
        if r > best[0]:
            best = (r, s)
    r, s = best
    r = max(r, 0)
    t = np.linspace(0, 1, k)[:, None]
    gi, go = np.sin(t * np.pi / 2), np.cos(t * np.pi / 2)
    nrm = np.sqrt(gi**2 + go**2 + 2 * r * gi * go)
    y = x[s : s + n].copy()
    y[:k] = (x[s : s + k] * gi + x[s + n : s + n + k] * go) / nrm
    return y


def steady(x, win=0.6, amt=0.8):  # even out slow level drift
    e = np.sqrt(uniform_filter1d((x**2).mean(1), int(win * SR), mode="nearest")) + 1e-9
    return x * ((np.median(e) / e) ** amt)[:, None]


def rev(x):
    return x[::-1].copy()


def room(x, t=1.0, wet=-12, lpf=4000, stereo=False, pre=0.01):
    n = int(t * 1.5 * SR)
    ch = 2 if stereo else x.shape[1]
    ir = rng.standard_normal((n, ch)) * (10 ** (-3 * np.arange(n) / SR / t))[:, None]
    ir = lp(ir, lpf)
    ir[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))[:, None]
    ir /= np.sqrt((ir**2).sum(0))
    y = np.zeros((len(x) + n + int(pre * SR), ch))
    xx = x if x.shape[1] == ch else np.repeat(x, ch, 1)
    y[: len(x)] = xx
    for c in range(ch):
        w = fftconvolve(xx[:, c], ir[:, c])
        y[int(pre * SR) : int(pre * SR) + len(w), c] += w * 10 ** (wet / 20)
    return y


def warp(x, rates):  # variable rate playback, rates curve sampled over output
    p = np.cumsum(rates)
    p = p[p < len(x) - 4]
    return cub(x, p)


OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "audio", "")
MARGIN = 0.1
LOOPS = {}


def save(name, x, kb=80, looped=None):
    x = np.nan_to_num(x)
    if looped:
        L = looped
        k = int(MARGIN * SR)
        n = int(round(L * SR))
        assert len(x) == n, (name, len(x), n)
        m = np.convolve(np.abs(np.r_[x, x[:4800]]).max(1), np.ones(4800), "valid")[:n]
        x = np.roll(x, -((int(np.argmin(m)) + 2400) % n), 0)
        x = np.concatenate([x[-k:], x, x[:k]])
        LOOPS[name] = L
    else:
        x = fade(x, 0.002, 0.012)
    assert np.abs(x).max() <= 1, (name, np.abs(x).max())
    c = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "f32le",
        "-ar",
        str(SR),
        "-ac",
        str(x.shape[1]),
        "-i",
        "-",
        "-map_metadata",
        "-1",
        "-c:a",
        "libmp3lame",
        "-b:a",
        f"{kb}k",
        "-joint_stereo",
        "1",
        OUT + name + ".mp3",
    ]
    subprocess.run(c, input=x.astype(np.float32).tobytes(), check=True)
    print(f"{name:16s} {len(x)/SR:5.2f}s ch{x.shape[1]} pk{db(np.abs(x).max()):5.1f} rms{rmsdb(x):6.1f}")
