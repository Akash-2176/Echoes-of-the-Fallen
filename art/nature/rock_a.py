"""0.80 m knee-high stone"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _rock import *
reset(); rock('rock_a',(.92,.74,.62),41,snow=.085,ratio=.95,flat=.46)
finish('rock_a',600,views=('front','back'),dist=2.6)
