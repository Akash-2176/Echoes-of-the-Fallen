"""1.8 m boulder, waist to chest high"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _rock import *
reset(); rock('rock_b',(1.95,1.55,1.30),12,snow=.13,ratio=.95,flat=.46)
finish('rock_b',600,views=('front','back'),dist=5)
