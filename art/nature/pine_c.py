"""17 m old spruce, high crown, slight lean."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _tree import *

reset()
spruce("pine_c", 17, 3.15, 3.4, 15, 37, trunk=0.019, lean=0.02, per=(7, 5), dead=6, far=0.40)
finish(
    "pine_c",
    1200,
    views=("side",),
    dist=35,
    shots=[("near", (2.0, -4.9, 1.65), (0, 0, 3.6), None, 1, 24), ("far", (10, -90, 1.7), (0, 0, 8.5), None, 1, 60)],
)
