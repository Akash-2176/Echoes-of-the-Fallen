"""Dead cattails 1.3 m standing in the frozen bank."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _kit import *

reset()
rng = random.Random(4)
o = []
mat("straw", "8C7F66", "matte")
mat("cattail", "4F3B2C", "matte")
for i in range(7):
    a = i * 2.399
    r = 0.05 + 0.33 * math.sqrt((i + 0.5) / 7)
    p = Vector((r * math.cos(a) * 1.25, r * math.sin(a) * 0.75, -0.03))
    h = rng.uniform(0.85, 1.38)
    l = Vector((rng.uniform(-0.13, 0.20), rng.uniform(-0.08, 0.08), 0))
    t = p + l * h + Vector((0, 0, h))
    o.append(limb("st", [p, t], [0.0075, 0.005], "straw", 3))
    if i != 4:
        d = (t - p).normalized()
        o.append(
            limb("ct", [t - d * 0.20, t - d * 0.18, t - d * 0.05, t - d * 0.035], [0.006, 0.021, 0.021, 0.004], "cattail", 3)
        )
        o.append(ball("sc", 0.020, tuple(t - d * 0.028), "snow", (1.1, 1.1, 0.7), 0)) if i in (1, 6) else None
for i in range(11):  # long dry leaves, some snapped over
    a = i * 2.399 + 1
    r = 0.36 * math.sqrt((i + 0.5) / 11)
    p = Vector((r * math.cos(a) * 1.25, r * math.sin(a) * 0.8, -0.03))
    h = rng.uniform(0.5, 0.95)
    d = Vector((math.cos(a * 1.7), math.sin(a * 1.7) * 0.7, 0))
    w = Vector((-d.y, d.x, 0)) * 0.019
    m = p + d * h * 0.16 + Vector((0, 0, h * 0.75))
    e = m + (d * 0.42 * h + Vector((0, 0, -0.18 * h if i % 3 == 0 else 0.22 * h)))
    o.append(mesh("lf", [p - w, p + w, m - w * 0.8, m + w * 0.8, e], [(0, 1, 3, 2), (2, 3, 4)], "straw"))
g = [
    (
        0.60 * (1 + 0.15 * nz(math.cos(t), math.sin(t), 0, 2, 1)) * math.cos(t),
        0.42 * (1 + 0.15 * nz(math.cos(t), math.sin(t), 2, 2, 1)) * math.sin(t),
    )
    for t in (2 * math.pi * i / 10 for i in range(10))
]
o.append(snow_pad("foot", g, lambda x, y: -0.03, 0.17, 3, 0.3, 0.0, rings=((1, -0.1), (0.75, 0.5), (0.40, 1.0)), scale=2))
join(o, "reeds")
finish("reeds", 300, views=("front", "side"), dist=2.9)
