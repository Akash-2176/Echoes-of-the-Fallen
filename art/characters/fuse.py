import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *

# Paper-tube cartridge fuse with brass caps: the twin of the two that are left in art/buildings/fusebox.py (tube 34 mm, caps 39 mm, 124 mm long). Lies along X, origin in the middle.
reset()
A = (0, math.pi / 2, 0)
mat("label_green", "3F6A50", "matte")
o = [cyl("tube", 0.0170, 0.070, (0, 0, 0), "paper", A, 14), cyl("band", 0.0173, 0.014, (0, 0, 0), "label_green", A, 14)]
for s in (1, -1):
    o += [cyl("cap", 0.0195, 0.030, (s * 0.047, 0, 0), "brass", A, 14, bevel=0.0015)]
join(o, "fuse")
finish(
    "fuse", budget=400, look=(0, 0, 0.0), dist=0.24, ground=False, shots=[("close", (0.03, -0.16, 0.09), (0, 0, 0), None, 1, 50)]
)
