"""Distant spruce, hundreds of copies."""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _tree import *

reset()
far_spruce("pine_far", 13, 2.5, 1.5, 5)
finish("pine_far", 150, views=("side",), dist=27, shots=[("far", (10, -80, 1.7), (0, 0, 6.5), None, 1, 60)])
