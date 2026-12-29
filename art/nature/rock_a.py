"""0.80 m knee-high stone"""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _rock import *

reset()
rock("rock_a", (0.92, 0.74, 0.62), 41, snow=0.085, ratio=0.95, flat=0.46)
finish("rock_a", 600, views=("front", "back"), dist=2.6)
