import numpy as np, subprocess, sys, os, json

SR = 48000


def load(p, sr=SR, ch=None, ss=None, t=None):
    if ch is None:
        r = (
            subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", p],
                capture_output=True,
                text=True,
            )
            .stdout.strip()
            .strip(",")
        )
        ch = min(2, int(r or 1))
    c = (
        ["ffmpeg", "-v", "error"]
        + (["-ss", str(ss)] if ss is not None else [])
        + (["-t", str(t)] if t else [])
        + ["-i", p, "-map", "0:a:0", "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"]
    )
    x = np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
    return x


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-9))


def rmsdb(x):
    return db(np.sqrt(np.mean(x**2)))


def bands(m, sr=SR):
    f = np.fft.rfftfreq(8192, 1 / sr)
    w = np.hanning(8192)
    n = max(1, (len(m) - 8192) // 4096)
    if len(m) < 8192:
        m = np.pad(m, (0, 8192 - len(m)))
        n = 1
    P = np.mean(
        [
            np.abs(np.fft.rfft(m[i * 4096 : i * 4096 + 8192] * w)) ** 2
            for i in np.linspace(0, max(0, (len(m) - 8192) // 4096), min(n, 200)).astype(int)
        ],
        0,
    )
    T = P.sum()
    return [
        round(100 * P[(f >= a) & (f < b)].sum() / T) for a, b in ((0, 80), (80, 250), (250, 1000), (1000, 4000), (4000, 24000))
    ]
