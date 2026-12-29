import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *; import _head as H
# A station worker who froze on his feet: head bowed, one arm held in against the cold, the other hand open, holding out what he carried.
reset(); mat('brow_hair', 'A9B0B6', 'matte'); mat('lash', '3A3230', 'matte')
SHL, EBL, WRL = V((.198, .020, 1.415)), V((.250, -.085, 1.155)), V((.150, -.345, 1.125)); HD = V((-.12, -1, .10)).normalized()
SHR, EBR, WRR = V((-.198, .025, 1.400)), V((-.270, -.020, 1.130)), V((-.060, -.205, 1.190))
# ---- coat
f = Field((-.42, -.42, .56), (.42, .32, 1.62), .005)
f.add(limb([(0, .015, .58, .215, .165), (0, .012, .78, .212, .162), (0, .008, .98, .200, .152), (0, .010, 1.15, .200, .150), (0, .018, 1.30, .205, .145), (0, .030, 1.41, .165, .115), (0, .030, 1.50, .095, .090)], n=5))
for a, b in ((SHL, EBL), (SHR, EBR)): f.add(limb([(*V((a.x*.35, .03, 1.45)), .070), (*a, .080), (*a.lerp(b, .5), .070), (*b, .064)], n=5), .05)
f.add(limb([(*EBL, .064), (*EBL.lerp(WRL, .5), .057), (*EBL.lerp(WRL, .93), .052)]), .02); f.add(limb([(*EBR, .064), (*EBR.lerp(WRR, .5), .057), (*EBR.lerp(WRR, .93), .052)]), .02)
def folds(x, y, z):
    """Stiff cloth: long folds below the belt, slack over it, creases inside the elbows, almost nothing on chest and shoulders."""
    b_ = lambda at, w: np.exp(-((z-at)/w)**2); a = np.arctan2(y-.01, x); arm = sstep(.17, .225, np.abs(x)+np.maximum(0, -y-.13)*1.2)
    low = .0085*np.sin(a*7+1.4*np.sin(a*2+1)+z*3)*sstep(1.02, .62, z); belt = .0065*np.sin((z+.30*np.abs(x)+.018*np.sin(a*5))*2*np.pi/.070+np.sin(x*13))*b_(1.10, .060)*(.4+.6*np.sin(a*3+z*8)); chest = .0035*np.sin((z*.8-x*.9)*2*np.pi/.17+.7)*b_(1.28, .09)
    e = np.exp(-(((y+.05)/.09)**2+((z-1.15)/.075)**2)); sl = .0085*np.sin((z*.7+y*1.0)*2*np.pi/.058+1.5*np.sin(x*31))*(.12+e)*(.5+.5*np.sin(x*23+z*17)); return -((low+belt+chest)*(1-arm)+sl*arm)
f.disp(folds)
f.cut(rbox((0, 0, .50), (.5, .5, .115), .002)); f.cut(limb([(0, -.165, .62, .004), (0, -.160, .95, .004), (0, -.165, 1.2, .004), (0, -.13, 1.42, .004)]), .006)       # front edge
f.cut(ring((0, .010, 1.035), .200, .010, None, 1., .765), .022)                                                                    # belt line
for s in (1, -1): f.add(rbox((s*.105, -.140, .86), (.060, .024, .075), .012, (4, 0, s*24)), .006); f.add(rbox((s*.106, -.150, .925), (.066, .022, .020), .008, (4, 0, s*24)), .003); f.add(rbox((s*.088, -.125, 1.27), (.045, .020, .012), .006, (8, 0, s*22)), .003)
f.add(ring((0, .020, 1.505), .088, .024, (12, 0, 0), 1.05, .95), .02)                                                              # collar turned up
f.add(ell((0, .125, 1.475), (.150, .070, .095), (-14, 0, 0)), .03); f.cut(ell((0, .075, 1.545), (.105, .060, .060)), .02)            # hood lying on the back
coat = f.mesh('coat', 3000).normals()
# ---- legs and boots
g = Field((0, -.30, -.02), (.30, .24, .72), .0045)
g.add(limb([(.095, .010, .74, .100, .105), (.100, .004, .60, .088, .092), (.102, -.008, .50, .080, .084), (.104, .004, .40, .078, .084), (.106, .015, .28, .072, .080)]), .02)
g.disp(lambda x, y, z: -.0050*np.sin((z+.25*y+.02*np.sin(x*30))*2*np.pi/.085)*sstep(.24, .32, z))
g.add(limb([(.106, .020, .30, .072, .080), (.106, .024, .18, .056, .066), (.107, .028, .09, .054, .070)]), .008); g.add(limb([(.107, .055, .058, .050, .048), (.110, -.03, .062, .050, .052), (.114, -.14, .045, .055, .038), (.114, -.185, .040, .046, .032)], n=4), .02)
g.disp(lambda x, y, z: np.maximum(.004-z, 0)*4); g.cut(ring((.106, .022, .262), .073, .005, None, 1., 1.08), .004); g.mirror(); legs = g.mesh('legs', 850).normals()
# ---- the open hand, palm up, and the arm held in
def hnd(w, d, wd, curl, name, n, arm):
    hs, J, fr = hand(w, d, wd, L=.200, palm=.106, width=.094, flen=(.375, .415, .385, .300), r=.0112, bony=.10, curl=curl, splay=(-6, -1.5, 3, 9), thick=1.05)
    h = Field(w+V((-.17, -.24, -.12)), w+V((.17, .12, .14)), .0024); h.add(hs[-3:], .012); h.add([q for i, q in enumerate(hs[:-3]) if i % 2], .010); h.add([q for i, q in enumerate(hs[:-3]) if not i % 2], .004)
    e = w-arm*.045; h.add(limb([(*w, .034, .028), (*e, .038, .035)], side=wd, n=3), .012); return h.mesh(name, n).normals(), J, fr
hl, J, (d, w, n) = hnd(WRL, HD, (1, 0, 0), 9, 'hand', 1150, (WRL-EBL).normalized()); hr, _, _ = hnd(WRR, (1, -.12, .10), (0, 0, 1), 24, 'hand2', 800, (WRR-EBR).normalized())
PALM = WRL+d*.088+n*.0225
# ---- head, bowed
MX = Matrix.Translation((0, -.055, 1.665))@Matrix.Rotation(math.radians(15), 4, 'X')@Matrix.Rotation(math.radians(5), 4, 'Y')@Matrix.Scale(1.04, 4)
hd = H.face(2700, True, None); hd.tint(H.frost_tint, 'skin'); br = H.brows_lashes(None, worry=.0020, thick=1.7, colours=('A9B0B6', '6A6462')); [bpy.data.objects.remove(q) for q in br[0::2]]; br = br[1::2]; bd, BC = H.beard(hd); set_tint(bd, BC, 'matte'); br.append(bd)
hat, n_, k_ = H.hat(20, 5, .008, .028, -.30); hat.data.transform(Matrix.Translation((0, -.0035, 0))@Matrix.Diagonal((1.03, 1.06, 1, 1))); set_tint(hat, np.array([lin('4A5560')*(.75 if i % 2 else 1.0) for i in range(len(hat.data.vertices))]), 'knit')
cull(hd.o, lambda c: c.z > .052-.30*(c.y+.095)*(.5+.5*min(1, max(0, (c.y+.095)/.10))) or c.z < -.140)
for o in [hd.o, hat]+br: o.data.transform(MX)
CO, C2, HM = lin('46564E'), lin('333F3A'), lin('5E6B62')
frost = lambda P, N, c: blend(c, lin('BCCADB'), np.clip(.10+.85*sstep(.05, .75, N[:, 2])+.50*sstep(.2, .9, -N[:, 1])*sstep(-.4, .8, np.sin(P[:, 0]*23+P[:, 2]*31)+np.sin(P[:, 2]*57-P[:, 0]*19)*.6)+.8*sstep(.62, .50, P[:, 2]), 0, .9))
coat.tint(lambda P, N: frost(P, N, blend(CO, C2, .5*sstep(.0, -.6, N[:, 2])+.35*(np.abs(P[:, 2]-1.035) < .012))), 'cloth')
legs.tint(lambda P, N: frost(P, N, np.where((P[:, 2] < .262)[:, None], lin('3A2E27'), lin('2C323B'))), 'cloth')
for h in (hl, hr): h.tint(lambda P, N: blend(lin('5A4334'), lin('BCCADB'), .16+.25*sstep(.4, 1, N[:, 2])), 'leather')
# ---- snow: the whole figure lifted a few centimetres; what sticks out above the original is the snow lying on it
U = Field((-.44, -.44, -.02), (.44, .36, 1.92), .0075)
def put(src, k=.0):
    P = U.grid(); ix = [np.clip(np.rint((a.ravel()-src.lo[i])/src.v).astype(int), 0, src.n[i]-1) for i, a in enumerate(P)]; ins = [((a.ravel() >= src.lo[i]) & (a.ravel() <= src.lo[i]+(src.n[i]-1)*src.v)) for i, a in enumerate(P)]
    D = src.D[np.ix_(*ix)]; m = ins[0][:, None, None] & ins[1][None, :, None] & ins[2][None, None, :]; U.D = np.minimum(U.D, np.where(m, D, .5).astype(F))
put(f); put(g); hx = MX.to_3x3().normalized()
B = U.copy(); B.D = np.minimum(U.D, .06)
def blur(a, k):
    for ax in range(3):
        for _ in range(k): a = (np.roll(a, 1, ax)+a+np.roll(a, -1, ax))/3
    return a
s = B.copy(); s.D = blur(B.D, 3); up = [int(round(h/.0075)) for h in (.030, .052, .075)]; b0 = s.D; out = np.full_like(b0, .06)
for h, t in zip(up, (-.002, .004, .011)): out = np.minimum(out, np.roll(b0, h, 2)+t)
s.D = blur(smax(out, -(B.D-.0035), .004), 1)+.002
X, Y, Z = s.grid(); s.D = np.maximum(s.D, np.maximum(-(Z-.55), -1)*((np.abs(X)+Y*0) < 9)*1.); s.cut(rbox((.165, -.40, 1.14), (.12, .16, .10), .02), .02); s.cut(ell(MX@V((0, -.115, -.045)), (.075, .060, .085), hx), .012); s.cut(ell((-.03, -.25, 1.2), (.10, .08, .07)), .02)
s.add(ell((.02, .02, .02), (.40, .36, .16)), .0); s.add(limb([(.10, -.03, .02, .16), (.10, .00, .26, .115)]), .06); s.add(limb([(-.10, -.01, .02, .17), (-.10, .02, .34, .110)]), .06); s.add(ell((-.05, .13, .30), (.17, .12, .25)), .07)
s.disp(lambda x, y, z: -.006*np.sin(x*21+y*13)*np.sin(y*19-x*8)*(z < .5)); s.disp(lambda x, y, z: np.maximum(-z, 0)*4)
s.D = blur(s.D, 1); s.add(ell(MX@V((.003, .026, .064)), (.0800, .0960, .0800), hx), .0)                       # what lies on the crown of the hat runs out on the wool
snow = s.mesh('snow', 2200, 'snow', keep=1).normals()
o = join([coat.o, legs.o, hl.o, hr.o, hd.o, hat, snow.o]+br, 'frozen_man') if False else None
sf = 1.85/max(v.co.z for v in snow.o.data.vertices)
cull(snow.o, lambda c: 1.33 < c.z < 1.50 and abs(c.x) < .07 and c.y < -.06)
for q in [coat.o, legs.o, hl.o, hr.o, hd.o, hat, snow.o]+br: q.data.transform(Matrix.Diagonal((1, 1, sf, 1)))
PALM.z *= sf
z = max((q.matrix_world@v.co).z for q in [snow.o] for v in q.data.vertices); print('DBG top', z, 'palm', PALM)
marker('at_fuse', PALM+V((0, 0, .001)), (0, 0, math.radians(8))); col('body', (.62, .56, 1.85), (0, 0, .925))
finish('frozen_man', budget=15000, look=(0, -.02, .95), dist=3.4, shots=[('near', (.45, -1.65, 1.60), (.02, 0, 1.30), None, 1, 34), ('face', (.10, -.80, 1.55), (0, -.10, 1.62), None, 1, 55), ('hand', (.05, -.85, 1.50), (.16, -.38, 1.12), None, 1, 50)])
