import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *
# Hand written page torn from a ruled pad, 148 x 210 mm, folded once, one corner lifting. Lies flat, read from -Y.
reset(); W, H = .148, .210; nx, ny = 4, 10; rnd = np.random.RandomState(3); vs = []; fs = []
def z(x, y): return .0012+.0050*math.exp(-abs(y)/.020)*1+.016*max(0, (x/W+.5)*.8+(y/H+.5)*.8-1.12)**1.6*4
for j in range(ny+1):
    for i in range(nx+1): x = -W/2+W*i/nx; y = -H/2+H*j/ny; vs.append((x, y+(rnd.uniform(-.0022, .0012) if j == ny else 0), z(x, y)))
for j in range(ny):
    for i in range(nx): a = j*(nx+1)+i; fs.append((a, a+1, a+nx+2, a+nx+1))
o = [mesh('p', vs, fs, 'paper', True)]; o.append(mesh('q', [(a, b, c-.0004) for a, b, c in vs], [tuple(reversed(f)) for f in fs], 'paper', True))
def stroke(x0, x1, y, m, w=.0011): 
    n = 1; v = []
    for k in range(n+1): x = x0+(x1-x0)*k/n; v += [(x, y-w/2, z(x, y-w/2)+.0011), (x, y+w/2, z(x, y+w/2)+.0011)]
    return mesh('i', v, [(2*k, 2*k+2, 2*k+3, 2*k+1) for k in range(n)], m)
y = .074
for a, b in ((0, .046), (0, .108), (0, .098), (0, .064), (0, .104), (0, .090), (0, .036)):
    x = -.058+a
    while x < -.058+b: w = rnd.uniform(.009, .024); o.append(stroke(x, min(x+w, .058), y+rnd.uniform(-.0008, .0008), 'ink', .0021)); x += w+.0045
    y -= .0185
o.append(stroke(.012, .052, -.074, 'ink', .0026)); join(o, 'note'); finish('note', budget=300, look=(0, 0, 0), dist=.42, views=('front', 'top'))
