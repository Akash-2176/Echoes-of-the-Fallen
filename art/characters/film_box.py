import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *
# Carton for one 135 film, 37 x 37 x 57 mm, standing. Invented design: cream, dark blue band, white 36. No brand, no yellow.
reset(); W, T = .037, .057; mat('card', 'E4DECC', 'matte'); mat('blue', '2B4A6B', 'matte'); mat('pale', 'B9C9D4', 'matte')
o = [box('b', (W, W, T), (0, 0, T/2), 'card', bevel=.0008), box('band', (W+.0003, W+.0003, .021), (0, 0, .0215), 'blue', bevel=.0006), box('line', (W+.0004, W+.0004, .0016), (0, 0, .0345), 'pale'), box('flap', (W-.003, .0006, .0005), (0, -.0060, T+.0001), 'mortar')]
def seg(c, on, x, w=.0068, h=.0115, t=.0017):
    P = {'a': (0, h/2, w, t), 'g': (0, 0, w, t), 'd': (0, -h/2, w, t), 'f': (-w/2+t/2, h/4, t, h/2), 'b': (w/2-t/2, h/4, t, h/2), 'e': (-w/2+t/2, -h/4, t, h/2), 'c': (w/2-t/2, -h/4, t, h/2)}
    q = []
    for k in on: a, b, sx, sz = P[k]; q.append(mesh('s', [(x+a+i*sx/2, 0, b+j*sz/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 'card'))
    return q
for r_ in range(2):
    n = join(seg(0, 'abgcd', -.0055)+seg(0, 'afgedc', .0050), 'n'); n.location = (0, -W/2-.0004, .0215) if r_ == 0 else (0, W/2+.0004, .0215); n.rotation_euler = (0, 0, math.pi*r_); o.append(n)
o += [box('reel', (.012, .0004, .010), (0, s*(W/2+.0002), .0460), 'blue', bevel=0) for s in (1, -1)]+[box('hole', (.004, .0005, .004), (0, s*(W/2+.0004), .0460), 'card') for s in (1, -1)]
join(o, 'film_box'); finish('film_box', budget=300, look=(0, 0, .028), dist=.22)
