"""Makes a finished glb smaller without changing what is seen: drops movement channels that never leave the rest pose, keeps only the
keys a straight line cannot replace, and stores rotations, bone weights and colours in 16 bits. Plain glTF 2.0, no extension needed."""

import json, struct
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _keep(t, v, tol):
    """Indices of the keys needed so that linear interpolation stays within tol (Douglas-Peucker)."""
    n = len(t)
    k = np.zeros(n, bool)
    k[0] = k[-1] = True
    st = [(0, n - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2:
            continue
        u = ((t[a + 1 : b] - t[a]) / (t[b] - t[a]))[:, None]
        e = np.abs(v[a] * (1 - u) + v[b] * u - v[a + 1 : b]).max(1)
        i = int(e.argmax())
        if e[i] > tol:
            i += a + 1
            k[i] = True
            st += [(a, i), (i, b)]
    return np.nonzero(k)[0]


def slim(path, tol_r=0.0009, tol_t=0.00025):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20 : 20 + n])
    bin_ = b[28 + n :]
    size0 = len(b)

    def get(i):
        a = j["accessors"][i]
        bv = j["bufferViews"][a["bufferView"]]
        o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        c = NC[a["type"]]
        d = CT[a["componentType"]]
        assert not bv.get("byteStride") or bv["byteStride"] == c * np.dtype(d).itemsize
        return np.frombuffer(bin_, d, a["count"] * c, o).reshape(-1, c)

    out = bytearray()
    BV = []
    AC = []
    memo = {}

    def put(x, typ, norm=False, target=None, mm=False):
        key = (x.tobytes(), x.dtype.str, typ, norm, target)
        if key in memo:
            return memo[key]
        while len(out) % 4:
            out.append(0)
        BV.append({"buffer": 0, "byteOffset": len(out), "byteLength": x.nbytes, **({"target": target} if target else {})})
        out.extend(x.tobytes())
        a = {
            "bufferView": len(BV) - 1,
            "componentType": {np.dtype(v): k for k, v in CT.items()}[x.dtype],
            "count": len(x),
            "type": typ,
        }
        if norm:
            a["normalized"] = True
        if mm:
            a["min"] = x.min(0).tolist()
            a["max"] = x.max(0).tolist()
        AC.append(a)
        memo[key] = len(AC) - 1
        return memo[key]

    for m in j.get("meshes", []):
        for p in m["primitives"]:
            for k, i in list(p["attributes"].items()):
                x = get(i)
                typ = j["accessors"][i]["type"]
                if k.startswith("COLOR") and x.dtype == np.float32:
                    c = np.ones((len(x), 4), np.float32)
                    c[:, : x.shape[1]] = x
                    p["attributes"][k] = put(np.rint(np.clip(c, 0, 1) * 65535).astype(np.uint16), "VEC4", True, 34962)
                elif k.startswith("WEIGHTS") and x.dtype == np.float32:
                    w = np.rint(x / np.maximum(x.sum(1, keepdims=True), 1e-9) * 65535).astype(np.int64)
                    w[np.arange(len(w)), w.argmax(1)] += 65535 - w.sum(1)
                    p["attributes"][k] = put(w.astype(np.uint16), "VEC4", True, 34962)
                else:
                    p["attributes"][k] = put(x, typ, bool(j["accessors"][i].get("normalized")), 34962, k == "POSITION")
            x = get(p["indices"])
            p["indices"] = put(x.astype(np.uint16) if x.max() < 65535 else x, "SCALAR", False, 34963)
    for s in j.get("skins", []):
        s["inverseBindMatrices"] = put(get(s["inverseBindMatrices"]), "MAT4")
    rest = {"translation": (0, 0, 0), "rotation": (0, 0, 0, 1), "scale": (1, 1, 1)}
    nk = [0, 0]
    for a in j.get("animations", []):
        S = []
        C = []
        for c in a["channels"]:
            q = a["samplers"][c["sampler"]]
            t = get(q["input"])[:, 0]
            v = get(q["output"]).astype(np.float64)
            path_ = c["target"]["path"]
            r = np.array(j["nodes"][c["target"]["node"]].get(path_, rest[path_]))
            nk[0] += len(t)
            if v.shape[1] == 4:
                for i in range(1, len(v)):
                    if v[i] @ v[i - 1] < 0:
                        v[i] = -v[i]
                e = 1 - np.abs(v @ r).min()
                still = e < 1e-8
            else:
                still = np.abs(v - r).max() < 1e-5
            if still:
                continue
            k = _keep(t, v, tol_r if path_ == "rotation" else tol_t)
            nk[1] += len(k)
            if path_ == "rotation":
                o = put(np.rint(np.clip(v[k], -1, 1) * 32767).astype(np.int16), "VEC4", True)
            else:
                o = put(v[k].astype(np.float32), "VEC3")
            S.append({"input": put(t[k].astype(np.float32)[:, None], "SCALAR", mm=True), "interpolation": "LINEAR", "output": o})
            C.append({"sampler": len(S) - 1, "target": c["target"]})
        # the length of the clip must stay what it was: one still bone keeps the last key
        T = max(float(get(q["input"])[-1, 0]) for q in a["samplers"])
        if C and max(AC[s["input"]]["max"][0] for s in S) < T - 1e-6:
            raise RuntimeError("clip got shorter: " + a["name"])
        if not C:
            c = a["channels"][0]
            q = a["samplers"][c["sampler"]]
            v = get(q["output"])[[0, -1]]
            S = [
                {
                    "input": put(np.array([[0.0], [T]], np.float32), "SCALAR", mm=True),
                    "interpolation": "LINEAR",
                    "output": put(v.copy(), "VEC%d" % v.shape[1]),
                }
            ]
            C = [{"sampler": 0, "target": c["target"]}]
        a["samplers"] = S
        a["channels"] = C
    while len(out) % 4:
        out.append(0)
    j["accessors"] = AC
    j["bufferViews"] = BV
    j["buffers"] = [{"byteLength": len(out)}]
    t_ = json.dumps(j, separators=(",", ":")).encode()
    t_ += b" " * (-len(t_) % 4)
    r = (
        b"glTF"
        + struct.pack("<II", 2, 28 + len(t_) + len(out))
        + struct.pack("<I", len(t_))
        + b"JSON"
        + t_
        + struct.pack("<I", len(out))
        + b"BIN\0"
        + bytes(out)
    )
    open(path, "wb").write(r)
    print(
        f'MODEL slim {path.split("/")[-1]}: {size0//1024} -> {len(r)//1024} KB, keys {nk[0]} -> {nk[1]}, joints at most {max([len(s["joints"]) for s in j.get("skins", [])] or [0])}'
    )
