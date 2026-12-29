# Brick infill that hides the hut's back doorway. Origin = guard_hut's `at_wall` (floor centre of the doorway).
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

start(0.5, 3)
g = G()
W, D, H = 1.3, 0.35, 2.3
mat("brick_a", "74443A", "matte")
mat("brick_b", "633830", "matte")
mat("brick_c", "825046", "matte")
mat("brick_d", "53312C", "matte")
B = ["brick", "brick_a", "brick_b", "brick_c", "brick", "brick_a", "brick_d"]
rows = 22
ch = H / rows
J = 0.011
r = 0.016
g.box((W - 2 * r, D - 2 * r, H - 0.012), (0, 0, H / 2 - 0.006), "mortar", cut=0.5)
for k in range(rows):
    z = (k + 0.5) * ch
    L = W / 4.5
    x = -W / 2
    cuts = []
    while x < W / 2 - 0.02:
        l = L * (0.5 if (k % 2 and x < -W / 2 + 0.01) else 1)
        e = min(W / 2, x + l)
        cuts.append((x, e))
        x = e
    for a, b in cuts:
        m = random.choice(B)
        c = (a + b) / 2
        w = b - a - J
        out = random.uniform(-0.006, 0.006)
        ends = ("" if a < -W / 2 + 0.01 else "-x") + ("" if b > W / 2 - 0.01 else "+x")
        # visible (room) side: real bricks standing proud of the mortar
        g.box((w, 0.06, ch - J), (c, -D / 2 + 0.03 + out, z), m, rot=(0, random.uniform(-0.006, 0.006), 0), skip="+y")
        # outer side: flat brick faces
        y = D / 2 - 0.004
        g.quad(
            (c + w / 2, y, z - (ch - J) / 2),
            (c - w / 2, y, z - (ch - J) / 2),
            (c - w / 2, y, z + (ch - J) / 2),
            (c + w / 2, y, z + (ch - J) / 2),
            random.choice(B),
        )
    if k % 2:  # headers returning along both ends
        for s in (-1, 1):
            x = s * (W / 2 - 0.002)
            q = [
                (x, -0.10, z - (ch - J) / 2),
                (x, 0.165, z - (ch - J) / 2),
                (x, 0.165, z + (ch - J) / 2),
                (x, -0.10, z + (ch - J) / 2),
            ]
            g.quad(*(q if s > 0 else q[::-1]), random.choice(B))
g.count()
g.obj("false_wall")
col("col_wall", (W, D, H), (0, 0, H / 2))
finish("false_wall", 1500, samples=64)
