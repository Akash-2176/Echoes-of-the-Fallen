"""3.5 m boulder, taller than a person"""

import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from _rock import *

reset()
rock("rock_c", (3.6, 2.8, 2.45), 28, snow=0.20, ratio=0.95, flat=0.46)
finish("rock_c", 600, views=("front", "back"), dist=9)
