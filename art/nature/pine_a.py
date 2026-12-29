"""9 m young spruce, boughs nearly to the snow."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _tree import *

reset()
spruce("pine_a", 9, 2.05, 0.80, 14, 11, per=(7, 5), dead=0)
finish(
    "pine_a",
    1200,
    views=("side",),
    dist=19,
    shots=[("near", (1.6, -4.2, 1.65), (0, 0, 2.4), None, 1, 24), ("far", (10, -60, 1.7), (0, 0, 4.5), None, 1, 60)],
)
