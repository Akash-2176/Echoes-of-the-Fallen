"""13 m spruce, narrow crown, bare lower trunk with dead snags."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _tree import *

reset()
spruce("pine_b", 13, 2.65, 2.1, 14, 24, per=(7, 5), dead=5)
finish(
    "pine_b",
    1200,
    views=("side",),
    dist=27,
    shots=[("near", (1.8, -4.6, 1.65), (0, 0, 3.0), None, 1, 24), ("far", (10, -80, 1.7), (0, 0, 6.5), None, 1, 60)],
)
