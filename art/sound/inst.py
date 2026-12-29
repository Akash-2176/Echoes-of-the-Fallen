import re, glob, os
from a import *

N = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def nm(f):
    m = re.search(r"_([A-G])(s?)(-?\d)(?=_|\.)", os.path.basename(f))
    return N[m[1]] + (m[2] == "s") + 12 * (int(m[3]) + 1) if m else None


def f0off(x, mid):
    m = x.mean(1)
    i = np.argmax(np.abs(m))
    s = m[i + 4800 : i + 4800 + 96000]
    if len(s) < 48000:
        s = m[i : i + 96000]
    S = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 18))
    fr = 48000 / (1 << 18)
    best = []
    for o in range(-1, 3):
        f = 440 * 2 ** ((mid + 12 * o - 69) / 12)
        sc = 0
        for h in range(1, 7):
            a = int(f * h / fr * 0.985)
            b = int(f * h / fr * 1.015) + 2
            sc += np.log(S[a:b].max() / (np.median(S[a // 2 : b * 2]) + 1e-9) + 1) / h**0.3
        # odd partial presence
        a = int(f / fr * 0.985)
        b = int(f / fr * 1.015) + 2
        best.append((round(sc, 1), o, round(db(S[a:b].max() / S.max()))))
    return best


if __name__ == "__main__":
    for g in (
        "VCSL/JHPiano*_C4*",
        "VCSL/JHPiano*_D2*",
        "VCSL/JHPiano*_As3*",
        "VSCO-2-CE/susvib_C1*",
        "VSCO-2-CE/susvib_A2*",
        "VSCO-2-CE/susvib_D2*",
        "VSCO-2-CE/BKC*_D1*",
        "VSCO-2-CE/BKC*E0*",
        "VSCO-2-CE/Vln*_A3*",
        "VCSL/Vibes_bowed_A4*",
        "VCSL/Vibes_bowed_D4*",
        "VCSL/chimes_D3*",
        "VCSL/gong_p*",
    ):
        for f in glob.glob("../sound-src/" + g)[:1]:
            x = load(f)
            m = nm(f)
            S = np.abs(np.fft.rfft(x.mean(1)[:192000]))
            pk = np.argsort(S)[-1] * 48000 / min(len(x), 192000)
            print(
                os.path.basename(f),
                len(x) / SR,
                x.shape[1],
                "pk",
                round(db(np.abs(x).max())),
                m,
                f0off(x, m) if m else "",
                "peakHz",
                round(pk, 1),
                "midi of peak",
                round(69 + 12 * np.log2(pk / 440), 1),
            )
