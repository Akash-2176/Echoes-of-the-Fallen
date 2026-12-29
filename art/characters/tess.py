import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *; import _head as H
# Tess: about 35, 1.68 m, station parka with the fur hood up over a knitted hat, left arm in a sling, tired and glad to see you.
reset(); bpy.context.scene.render.fps = 30; bpy.context.scene.render.fps_base = 1   # clips are written for 30 frames a second
mat('brow_hair', '4A372C', 'matte'); mat('lash', '17100E', 'matte')
E0 = V((0, -.030, 1.572)); W_ = lambda x, y, z: V((x, y, z))+E0                       # E0 = middle of the eye line; W_: head space -> body space
SHR, EBR, WRR = V((-.172, .018, 1.352)), V((-.268, .038, 1.098)), V((-.318, -.022, .868)); HDR = (WRR-EBR).normalized()
SHL, EBL, WRL = V((.172, .018, 1.345)), V((.232, .012, 1.085)), V((.012, -.176, 1.128)); HDL = V((-.90, -.26, .06)).normalized()
HIP, KNEE, ANK, BALL, TOE = V((.088, .010, .885)), V((.098, -.006, .490)), V((.102, .024, .105)), V((.112, -.110, .035)), V((.116, -.190, .035))
VX = .0046; LO, HI_ = (-.46, -.34, .60), (.40, .27, 1.80)
# ------------------------------------------------------------------ parka
f = Field(LO, HI_, VX)
f.add(limb([(0, .012, .675, .196, .150), (0, .010, .80, .190, .148), (0, .008, .92, .178, .140), (0, .006, 1.04, .160, .126), (0, .008, 1.16, .168, .130), (0, .014, 1.27, .176, .128), (0, .024, 1.37, .138, .104), (0, .028, 1.45, .092, .088)], n=5))
for a, b in ((SHR, EBR), (SHL, EBL)): f.add(limb([(a.x*.40, .026, 1.405, .062), (*a, .070), (*a.lerp(b, .45), .063), (*b, .058)], n=5), .045)
f.add(limb([(*EBR, .058), (*EBR.lerp(WRR, .5), .052), (*EBR.lerp(WRR, .90), .047)]), .02); f.add(limb([(*EBL, .058), (*EBL.lerp(WRL, .5), .050), (*EBL.lerp(WRL, .92), .046)]), .02)
def folds(x, y, z):
    a = np.arctan2(y-.01, x); arm = sstep(.165, .215, np.abs(x)+.10*np.maximum(0, 1.25-z)*(x < 0)); t = z+.35*np.abs(x)+.05*np.sin(a*3+1)
    trunk = .0038*np.sin(a*8+z*6)*sstep(.98, .70, z)+.0050*np.sin(t*2*np.pi/.105)*sstep(.92, 1.02, z)*sstep(1.36, 1.26, z)*(.5+.5*np.sin(a*2+z*9)); sl = .0048*np.sin((z+y*.7+.25*x)*2*np.pi/.062)*sstep(1.33, 1.24, z)*(.55+.45*np.sin(z*23+x*15))
    return -(trunk*(1-arm)+sl*arm)
f.disp(folds, (-.46, -.34, .6), (.40, .27, 1.40))
f.cut(rbox((0, 0, .60), (.5, .5, .078), .002)); f.cut(ring((0, .008, 1.030), .165, .007, None, 1., .80), .022); f.cut(ring((0, .012, .700), .196, .003, None, 1., .765), .008)
ye = lambda z: np.interp(z, (.70, .92, 1.04, 1.16, 1.27, 1.37), (-.139, -.133, -.121, -.123, -.115, -.082))
f.add(rbox((-.012, -.112, .985), (.024, .034, .315), .006), .008)                                         # storm flap down the front
f.cut(limb([(-.040, float(ye(z))-.012, z, .0030) for z in (.69, .92, 1.04, 1.16, 1.27)]), .004)
for z in (.76, .87, .98, 1.09): f.add(ell((-.012, float(ye(z))-.0265, z), (.0085, .0055, .0085)), .001)     # snaps
for s in (1, -1): f.add(rbox((s*.108, -.126, .800), (.058, .024, .074), .012, (2, 0, s*26)), .006); f.add(rbox((s*.110, -.138, .866), (.064, .021, .021), .008, (2, 0, s*26)), .003)
c_ = EBR.lerp(WRR, .84); f.cut(ring(c_, .051, .005, V((0, 0, 1)).rotation_difference(HDR).to_matrix()), .006)   # right cuff
for z_, R0, sy in ((1.262, .180, .735),): f.cut(ring((0, .014, z_), R0, .0030, (0, 0, 0), 1., sy), .005)             # yoke seam
BARE = f.copy(); BARE.D = f.D.copy()
# hood: a deep padded tunnel round the head, resting on the collar
HC = W_(0, .036, .010); f.add(ell(HC, (.131, .133, .152), (-6, 0, 0)), .03); f.add(ell(W_(0, .080, -.105), (.106, .068, .070)), .045); f.add(limb([W_(-.105, -.018, -.095)[:]+(.040,), W_(0, -.062, -.150)[:]+(.040,), W_(.105, -.018, -.095)[:]+(.040,)]), .035)
f.disp(lambda x, y, z: -.0030*np.sin((z*1.0+y*1.3)*2*np.pi/.055+np.abs(x)*20)*sstep(1.42, 1.50, z)*sstep(-.06, .02, y), (-.2, -.2, 1.40), (.2, .27, 1.79))
f.cut(ell(W_(0, .020, .006), (.108, .124, .134)), .010); f.cut(ell(W_(0, -.100, -.006), (.099, .095, .122)), .014); f.cut(limb([(0, -.012, 1.52, .070, .064), (0, .012, 1.43, .062, .058), (0, .018, 1.36, .055, .050)]), .012)
parka_field = f
# ------------------------------------------------------------------ sling: a sheet lying on the coat, cut out in the front view
S = f.copy(); S.D = f.D.copy()
def poly(P):
    P = np.array(P, float)
    def d(x, z):
        best = 1e9; ins = False
        for i in range(len(P)):
            a, b = P[i], P[(i+1) % len(P)]; e = b-a; wx, wz = x-a[0], z-a[1]; t = np.clip((wx*e[0]+wz*e[1])/(e@e), 0, 1); best = np.minimum(best, np.sqrt((wx-t*e[0])**2+(wz-t*e[1])**2))
            c = (a[1] <= z) & (b[1] > z) | (b[1] <= z) & (a[1] > z); xi = a[0]+(z-a[1])/((b[1]-a[1]) or 1e-9)*e[0]; ins = ins ^ (c & (x < xi))
        return np.where(ins, -best, best)
    return d
SL = poly([(.345, 1.135), (.345, 1.030), (.235, 1.000), (.020, 1.060), (.004, 1.085), (-.006, 1.180), (-.060, 1.300), (-.122, 1.420), (-.110, 1.480), (-.060, 1.480), (-.012, 1.330), (.050, 1.212), (.092, 1.270), (.076, 1.420), (.080, 1.480), (.128, 1.480), (.142, 1.400), (.160, 1.290), (.240, 1.165)])
X, Y, Z = S.grid(); G_ = f.D; S.D = blur3 = f.D.copy()
def blur(a, k):
    for ax in range(3):
        for _ in range(k): a = (np.roll(a, 1, ax)+a+np.roll(a, -1, ax))/3
    return a
S.D = np.minimum(blur(np.minimum(BARE.D, .06), 5)-.0095, BARE.D-.0065); wr = .0016*np.sin((Z*.8+X*.55)*2*np.pi/.034)*sstep(1.22, 1.10, Z); m = np.broadcast_to(SL(X, Z), S.D.shape)
S.D = np.maximum(np.maximum(S.D+wr, -(f.D-.0010)), np.maximum(np.maximum(m, np.abs(X)-.150+.040*sstep(1.345, 1.390, Z)+1.0*np.maximum(Y-.010, 0)*(Z > 1.33)), Y-.022-.105*np.maximum(sstep(.17, .25, X)*sstep(1.24, 1.16, Z), 1.15*sstep(1.335, 1.365, Z)))).astype(F)
S.D = np.maximum(S.D, np.where((Y > .040) & (Z > 1.30), 1.415-Z, -1)).astype(F)                        # the ends go under the hood
S.add(ell(EBL+V((.030, .030, -.045)), (.022, .018, .016)), .012)                                            # knot of cloth at the elbow
sling = S.mesh('sling', 1750, keep=1).normals()
parka = f.mesh('parka', [(lambda P: P[:, 2] > 1.44, 1750), (None, 4000)]).normals()
# ------------------------------------------------------------------ trousers and boots
g = Field((0, -.28, -.02), (.25, .20, .80), .0045)
g.add(limb([(.080, .012, .78, .092, .104), (.090, .006, .62, .084, .090), (.096, -.004, .50, .074, .080), (.099, .006, .40, .072, .080), (.101, .014, .29, .068, .076)]), .02)
g.disp(lambda x, y, z: -.0050*np.sin((z+.25*y+.02*np.sin(x*30))*2*np.pi/.080)*sstep(.24, .32, z)*(.6+.4*np.sin(z*31+x*20)))
g.add(limb([(.102, .018, .305, .069, .077), (.102, .020, .19, .053, .062), (.103, .024, .10, .050, .064)]), .008); g.add(limb([(.103, .044, .056, .045, .044), (.107, -.03, .058, .046, .048), (.112, -.125, .042, .050, .036), (.113, -.165, .037, .042, .031)], n=4), .02)
for z in (.205, .172, .140, .112): g.add(limb([(.074, -.026-(.205-z)*.35, z, .0042), (.104, -.046-(.205-z)*.35, z-.004, .0042), (.132, -.024-(.205-z)*.35, z, .0042)]), .002)   # laces
g.cut(ring((.102, .018, .268), .069, .005, None, 1., 1.08), .004); g.cut(ring((.108, -.055, .030), .052, .0022, None, 1., 2.6), .002); g.disp(lambda x, y, z: np.maximum(.004-z, 0)*4); g.mirror(); legs = g.mesh('legs', [(lambda P: P[:, 2] < .30, 1100), (None, 700)]).normals()
# ------------------------------------------------------------------ gloved hands
def glove(w, d, wd, curl, name, n, cuff=1.):
    hs, J, fr = hand(w, d, wd, L=.178, palm=.094, width=.084, flen=(.375, .415, .385, .300), r=.0102, bony=.06, curl=curl, splay=(-3, -1, 2, 6), thick=1.05)
    h = Field(w+V((-.17, -.20, -.22)), w+V((.17, .14, .12)), .0024); h.add(hs[-3:], .012); h.add([q for i, q in enumerate(hs[:-3]) if i % 2], .010); h.add([q for i, q in enumerate(hs[:-3]) if not i % 2], .003)
    e = w-V(d).normalized()*.045; h.add(limb([(*w, .031*cuff, .026), (*(w+(e-w)*cuff**3), .039*cuff**2, .036*cuff**2)], side=wd, n=3), .012); return h.mesh(name, n).normals(), J, fr
mx = lambda v: V((-v[0], v[1], v[2])); WM, DM = mx(WRR), mx(HDR); hm, JR, FR = glove(WM, DM, (0, -1, -.05), 11, 'glove_r', 1100)      # built as a left hand, then mirrored
o = hm.o; o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); o.data.flip_normals(); hm.P[:, 0] *= -1; hm.N[:, 0] *= -1; hm.normals()
hl, JL, FL_ = glove(WRL, HDL, (-.10, .10, 1), 17, 'glove_l', 700, .80)
# ------------------------------------------------------------------ head
hd = H.face(5400, up=.0055, bags=.55); hd.tint(H.skin_tint, 'skin'); eyes = [H.eyeball(1, '56665C'), H.eyeball(-1, '56665C')]; bl = H.brows_lashes(up=.0055, worry=.0042, thick=.88)
for q in bl[0::2]: q.data.transform(Matrix.Translation((0, -.0042, -.0010)))                                  # brows clear of the forehead
def cap(ribs=34, z0=.040):
    """Knitted cap: thick turned-up ribbed brim, crown under the hood."""
    n = ribs*2; vs = []; prof = [(.0690, .0760, .012, 0), (.0790, .0960, .001, .3), (.0855, .1040, .004, 1), (.0880, .1068, .014, 1), (.0872, .1060, .026, 1), (.0830, .1015, .033, .6), (.0800, .0985, .031, .3), (.0790, .0960, .050, .6), (.0700, .0850, .070, .5), (.0470, .0570, .085, .4), (.0010, .0010, .091, 0)]
    for j_, (rx, ry, h, k) in enumerate(prof):
        for i in range(n): a = 2*math.pi*i/n; q = 1+(.013 if i % 2 else -.013)*k; y = (ry+.0085*(j_ < 8))*math.sin(a)*q; vs.append((rx*math.cos(a)*q, .013+y, z0+h-.30*(y+.095)+.0012*math.sin(a*5)))
    o = mesh('hat', vs, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)], 'fabric_wool', True); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > .045], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
hat = cap(); knit = lin('8E8F92'); set_tint(hat, np.array([knit*(.62+.38*min(1, max(0, (math.hypot(v.co.x/.0880, (v.co.y-.013)/.1068)-.90)/.10))) for v in hat.data.vertices]), 'knit')
rnd = np.random.RandomState(3); locks = []
for sg in (1, -1):                                                                                          # hair from under the hat, tucked into the hood
    for (x0, y0, x1, y1, z1, x2, y2, z2, w) in ((.030, -.083, .049, -.081, .012, .060, -.066, -.045, .0062), (.041, -.076, .059, -.069, .004, .068, -.050, -.070, .0085), (.052, -.067, .067, -.055, -.004, .072, -.037, -.095, .0100), (.060, -.056, .073, -.041, -.010, .076, -.024, -.112, .0110), (.066, -.042, .078, -.026, -.010, .078, -.010, -.118, .0120), (.036, -.080, .046, -.084, .020, .053, -.078, -.018, .0030)):
        if sg < 0 and w < .007: z2 -= .018; x2 += .002
        j = rnd.uniform(-1, 1, 4)*.003; locks.append(H.strip('lock', [(sg*x0, y0, .056), (sg*x1, y1+j[0], z1+.012), (sg*((x1+x2)/2+.004+j[1]), (y1+y2)/2, (z1+z2)/2), (sg*x2, y2+j[2], z2)], [w*.8, w, w*.85, .0006], 'brow_hair', 6, .34))
hair = join(locks, 'hair'); C = np.array([(v.co.x, v.co.y, v.co.z) for v in hair.data.vertices]); set_tint(hair, blend(np.repeat(lin('3A2920')[None], len(C), 0), lin('6A4E3B'), .45+.55*np.sin(C[:, 0]*900+C[:, 1]*700)), 'matte')
# drawstrings of the hood
cords_ = []
for sg in (1, -1):
    x_ = sg*.036; cords_.append(H.strip('cord', [(x_, -.128, 1.425), (x_+sg*.004, -.137, 1.385), (x_+sg*.003, -.126, 1.335), (x_+sg*.006, -.134, 1.285)], [.0026]*4, 'brow_hair', 5, 1.)); cords_.append(H.strip('cord', [(x_+sg*.006, -.133, 1.300), (x_+sg*.006, -.1335, 1.290), (x_+sg*.006, -.134, 1.272), (x_+sg*.006, -.134, 1.266)], [.0030, .0065, .0065, .0030], 'brow_hair', 6, 1.))
cord = join(cords_, 'cord'); set_tint(cord, np.repeat(lin('9A958A')[None], len(cord.data.vertices), 0), 'cloth')
# neck warmer
k = Field((-.13, -.14, 1.33), (.13, .14, 1.52), .0032); k.add(limb([(0, .022, 1.35, .072, .066), (0, .014, 1.42, .070, .066), (0, .004, 1.468, .066, .066)], n=4)); k.disp(lambda x, y, z: -.0036*np.sin((z+.10*x+.02*np.sin(x*40))*2*np.pi/.024)); k.cut(ell((0, .000, 1.500), (.056, .056, .036)), .008); warm = k.mesh('warmer', 420).normals()
# ------------------------------------------------------------------ fur ruff: clumps of guard hair standing round the opening
vs, fs, fc = [], [], []; NT = 140
for row, (dn, L0, wd, lay) in enumerate(((.000, .056, .0060, .15), (.006, .072, .0062, .55), (.010, .066, .0064, 1.0))):
    for i in range(NT):
        a = 2*math.pi*(i+.5*(row % 2)+rnd.uniform(-.25, .25))/NT; ca, sa = math.cos(a), math.sin(a); yo = -.060+.020*(sa < 0)*sa*sa-.012*max(sa, 0)
        b = W_((.101+dn)*ca, yo+.010*row, -.004+(.118+dn)*sa); out = V((ca, 0, sa)); fw = V((0, -1, 0)); sd = V((-sa, 0, ca)); L = L0*rnd.uniform(.75, 1.2)*(1 if sa > -.5 else .80)
        d0 = (out*(.45+.55*lay)+fw*(1.05-.75*lay)+sd*(rnd.uniform(-.14, .14)+.26*math.sin(a*17+row*2))).normalized(); d1 = (d0+out*.25+V((0, 0, -.42))+sd*rnd.uniform(-.25, .25)).normalized(); p1 = b+d0*L*.5; p2 = p1+d1*L*.5; nn = d0.cross(sd).normalized(); w = wd*rnd.uniform(.8, 1.2); q = len(vs); sh_ = rnd.uniform(.8, 1.15)
        for c, wq, t in ((b-d0*.010, w*.9, 0), (p1, w*.62, .5)):
            for e, h in ((-1, -.2), (0, .55), (1, -.2)): vs.append(tuple(c+sd*e*wq+nn*h*wq)); fc.append((t, sh_))
        vs.append(tuple(p2)); fc.append((1, sh_))
        for e in range(3): e2 = (e+1) % 3; fs += [(q+e, q+e2, q+3+e2, q+3+e), (q+3+e, q+3+e2, q+6)]
ruff = mesh('ruff', vs, fs, 'fabric_wool', True); bm = bmesh.new(); bm.from_mesh(ruff.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ruff.data); bm.free()
FC = np.array(fc); F0_, F1_, F2_ = lin('4A3D33'), lin('8B7A68'), lin('CFC7BC'); C = blend(np.repeat(F0_[None], len(FC), 0), F1_, FC[:, 0]*2); C = blend(C, F2_, (FC[:, 0]-.5)*2*.85)*FC[:, 1:2]; set_tint(ruff, np.clip(C, 0, 1), 'cloth')
for q in [hat, hair]+eyes+bl: q.data.transform(Matrix.Translation(E0))
hd.shift(E0)
# ------------------------------------------------------------------ skeleton
r = Rig('tess_rig'); r.bone('root', None, (0, 0, 0), (0, .3, 0), False)
r.bone('hips', 'root', (0, .010, .930), (0, .010, 1.03)).bone('spine', 'hips', (0, .010, 1.03), (0, .010, 1.17)).bone('chest', 'spine', (0, .010, 1.17), (0, .028, 1.40)).bone('neck', 'chest', (0, .028, 1.40), (0, .008, 1.495)).bone('head', 'neck', (0, .008, 1.495), (0, .008, 1.69))
H.face_bones(r, E0); r.bone('arm_l', 'chest', SHL, EBL).bone('hand_l', 'arm_l', WRL, WRL+HDL*.09)
for s, m in (('l', 1), ('r', -1)):
    q = lambda p: V((p[0]*m, p[1], p[2]))
    r.bone('thigh_'+s, 'hips', q(HIP), q(KNEE), up=(0, -1, 0)).bone('shin_'+s, 'thigh_'+s, q(KNEE), q(ANK), up=(0, -1, 0)).bone('foot_'+s, 'shin_'+s, q(ANK), q(BALL), up=(0, 0, 1)).bone('toe_'+s, 'foot_'+s, q(BALL), q(TOE), up=(0, 0, 1))
r.bone('clavicle_r', 'chest', (-.03, .02, 1.385), SHR).bone('upperarm_r', 'clavicle_r', SHR, EBR, up=(0, -1, 0)).bone('forearm_r', 'upperarm_r', EBR, WRR, up=(0, -1, 0)); hand_bones(r, JR, WM, FR, 'r', 'forearm_r', True)
r.build(); r.heel = .070; r.HF = FR; r.elbow = V((.3, 1, 0))
def weigh(sk, table, it=12):
    """table: {bone: fn(P)->0..}; normalised, smoothed along the surface."""
    A = np.stack([np.clip(fn(sk.P), 0, None)*np.ones(len(sk.P)) for fn in table.values()], 1); A = A/np.maximum(A.sum(1, keepdims=True), 1e-9); sk.set_w(list(table), sk.smooth(A, it)); r.attach(sk.o)
def coat_w(P):
    x, y, z = P.T; hood = sstep(1.415, 1.485, z); D = {b: seg_dist(P, r.head[b], r.tail[b]) for b in ('upperarm_r', 'forearm_r')}; edge = -(.158+np.maximum(0, 1.33-z)*.20); arm = sstep(.012, -.012, x-edge)*sstep(1.42, 1.34, z)*(z > .80)
    arm = np.maximum(arm, sstep(-.09, -.19, x)*sstep(1.25, 1.33, z)*sstep(1.44, 1.38, z)); fa = sstep(EBR.z+.045, EBR.z-.045, z); leg = sstep(.93, .70, z)*.75; lft = sstep(-.05, .05, x)
    T = {'head': hood, 'upperarm_r': (1-hood)*arm*(1-fa), 'forearm_r': (1-hood)*arm*fa}; b = (1-hood)*(1-arm); c = sstep(1.12, 1.26, z); h = sstep(1.12, .99, z); T.update({'chest': b*c, 'spine': b*(1-c)*(1-h), 'hips': b*(1-c)*h*(1-leg), 'thigh_l': b*(1-c)*h*leg*lft, 'thigh_r': b*(1-c)*h*leg*(1-lft)})
    al = (1-hood)*sstep(.150, .215, x)*sstep(1.40, 1.30, z)*(z > .98); fr = sstep(-.118, -.150, y)*(z > 1.05)*(z < 1.22)*(x > -.04)*(x < .24); al = np.maximum(np.maximum(al, fr), (SL(x, z) < .012)*(y < -.02)*sstep(1.38, 1.20, z))
    for b_ in list(T): T[b_] = T[b_]*(1-al)
    T['arm_l'] = al; return T
Tp = coat_w(parka.P); weigh(parka, {b: (lambda P, b=b: Tp[b]) for b in Tp}, 26)
def sling_w(P): t = sstep(1.20, 1.38, P[:, 2]); return {'arm_l': 1-t, 'chest': t}
Ts = sling_w(sling.P); weigh(sling, {b: (lambda P, b=b: Ts[b]) for b in Ts}, 6)
legs.bind(r, ['thigh_l', 'shin_l', 'foot_l', 'toe_l', 'thigh_r', 'shin_r', 'foot_r', 'toe_r'], it=16); r.attach(legs.o)
hm.bind(r, ['forearm_r', 'hand_r']+[x+str(k)+'_r' for x in FING+('thumb',) for k in (1, 2, 3)], it=10); r.attach(hm.o); hl.rigid('hand_l'); r.attach(hl.o); weigh(warm, {'neck': lambda P: sstep(1.36, 1.42, P[:, 2]), 'chest': lambda P: sstep(1.42, 1.36, P[:, 2])}, 4)
H.face_weights(hd, E0); r.attach(hd.o)
cull(hd.o, lambda c: c.z-E0.z < -.140 or c.z-E0.z > .075 or c.y-E0.y > .055)                             # what the hat and hood hide
def stick(o, bone): g_ = o.vertex_groups.new(name=bone); g_.add(list(range(len(o.data.vertices))), 1., 'REPLACE'); r.attach(o)
for o, b in zip(eyes, ('eye_l', 'eye_r')): stick(o, b)
for o, b in zip(bl, ('brow_l', 'lid_l', 'brow_r', 'lid_r')): stick(o, b)
for o in (hat, hair, ruff): stick(o, 'head')
stick(cord, 'chest')
# ------------------------------------------------------------------ colours
CL, CD, FUR, SNOW = lin('455A5E'), lin('2E3E43'), lin('6B5C4E'), lin('C3CEDA')
def dust(P, N, c, k=.55): n = np.sin(P[:, 0]*61+P[:, 1]*37)*np.sin(P[:, 1]*53-P[:, 0]*29+P[:, 2]*41); return blend(c, SNOW, k*sstep(.45, .95, N[:, 2]+.18*n))
def coat_c(P, N):
    x, y, z = P.T; c = blend(np.repeat(CL[None], len(P), 0), CD, .45*(np.abs(z-1.030) < .010)+.55*sstep(.735, .715, z)+.30*sstep(.2, -.7, N[:, 2])+.22*(np.abs(x+.012) < .024)*(y < -.08)*(z < 1.3)); L = P-np.array(E0); inside = (np.sqrt((L[:, 0]/.115)**2+((L[:, 1]-.020)/.131)**2+((L[:, 2]-.006)/.141)**2) < 1)*(z > 1.45)
    w = P-np.array(EBR.lerp(WRR, .84)); c = blend(c, CD, .6*((w@np.array(HDR)) > 0)*(x < -.24)*(z < .95)); c = blend(c, FUR*.55, .9*inside); return dust(P, N, c, .55*(1-inside.astype(float)).mean())
parka.tint(coat_c, 'cloth'); sling.tint(lambda P, N: dust(P, N, blend(np.repeat(lin('B9B4A8')[None], len(P), 0), lin('8F897E'), .5*sstep(.1, -.7, N[:, 2])+.25*np.clip(np.sin(P[:, 0]*47+P[:, 2]*31), 0, 1)), .15), 'cloth')
def leg_c(P, N): z = P[:, 2]; c = np.where((z < .262)[:, None], lin('4A3A2E'), lin('2B3038')); c = np.where((z < .062)[:, None], lin('1E2022'), c); return blend(dust(P, N, c, .5), SNOW, .55*sstep(.10, .02, z)*(.5+.5*np.sin(P[:, 0]*90+P[:, 1]*60)))
legs.tint(leg_c, 'cloth'); warm.tint(lambda P, N: blend(np.repeat(lin('5D5364')[None], len(P), 0), lin('3E3846'), .5+.5*np.sin(P[:, 2]*2*np.pi/.024)), 'knit')
for h in (hm, hl): h.tint(lambda P, N: blend(np.repeat(lin('54402F')[None], len(P), 0), lin('33271E'), .4*sstep(.3, -.6, N[:, 2])), 'leather')
# ------------------------------------------------------------------ animation
S1 = lambda t, k=1, ph=0: math.sin(2*math.pi*(k*t+ph)); C1 = lambda t, k=1, ph=0: math.cos(2*math.pi*(k*t+ph))
def blink(p, k):
    for s in 'lr': p.r('lid_'+s, x=39*k)
def look(p, yaw=0, pitch=0):
    for s in 'lr': p.r('eye_'+s, x=-pitch, z=yaw)
    if pitch: [p.r('lid_'+s, x=-pitch*.5) for s in 'lr']
def lids(t, at, w): return max([max(0, 1-abs((t-a)/w))**.6 for a in at]+[0])
def fing(p, c=16, sp=0):
    for i, x in enumerate(FING): hrot(p, 'r', x+'1', c*(1+.12*i), sp*(1.5-i)); hrot(p, 'r', x+'2', c*1.3); hrot(p, 'r', x+'3', c*.8)
    hrot(p, 'r', 'thumb1', c*.3); hrot(p, 'r', 'thumb2', c*.5); hrot(p, 'r', 'thumb3', c*.5)
def base(t, br=2, amp=1.):
    """Cold: shoulders up, weight on the right leg, breathing, small shivers."""
    b = S1(t, br); w = S1(t, 1, .1)*amp; sh = .35*math.sin(t*2*math.pi*23)*max(0, S1(t, 1, .55))**3; p = Pose(r)
    p.move('hips', x=-.018+.004*w, y=.004, z=-.010-.002*b).r('hips', y=-2.2-.5*w, z=3); p.r('spine', x=3+.4*b, y=1.6, z=-1).r('chest', x=2-1.1*b, y=1.8+.3*w+sh, z=-2+.6*w); p.r('neck', x=5+.6*b, y=-.6).r('head', x=-6+.4*b, y=1.5-.8*w+sh, z=1.5*w)
    p.r('arm_l', x=-.8*b, y=.4*w); p.r('clavicle_r', y=3+1.0*b); p.r('upperarm_r', x=4+.6*w, y=-7).r('forearm_r', x=-17-1.0*b); p.r('hand_r', x=-5); fing(p, 19+1.5*b); plant(p, 'r', x=.004, y=.006, yaw=-7); plant(p, 'l', x=.030, y=-.050, yaw=12); return p
def idle(t):   # looks to one side and back, the brows go with the eyes; now and then she presses the lips together against the cold
    p = base(t); k_ = max(0, S1(t, 1, -.52))**4; H.mimic(p, .7+.5*S1(t, 2, .1)-.6*k_, -.12+.10*S1(t, 1, .3), loop_spline([(0, 0), (.28, 0), (.34, .55), (.50, .35), (.60, 0), (.85, -.15)], t), .55+.15*S1(t, 1, .2), .8*k_); g_ = loop_spline([(0, 0), (.28, 0), (.33, 7), (.52, 7), (.57, 0), (.85, 0)], t); look(p, g_, 0); p.r('head', z=g_*.45); blink(p, lids(t, (.30, .56, .90), .030)); return p
def talk(t):
    p = base(t); e = .62+.38*S1(t, 1, .1); j = max(0, .5+.5*S1(t, 11)*.7+.3*S1(t, 17, .2))*e; v = S1(t, 7, .1); H.mimic(p, .5+6.4*j, .30+.35*S1(t, 1, .15)+.25*v, .30*S1(t, 2, .2)+.45*max(0, S1(t, 3, .3)), .45-.35*S1(t, 1, .1), max(0, -v)*.8*e); n = S1(t, 2, .1)
    p.r('head', x=1.8*n+1.2*S1(t, 5), y=1.6*S1(t, 1, .2), z=2.6*S1(t, 3, .3)).r('neck', x=1.0*n); k = max(0, S1(t, 1, -.12))**.8; p.r('upperarm_r', x=-9*k, y=3*k).r('forearm_r', x=-34*k-3*k*S1(t, 4)).r('hand_r', x=-6*k, z=8*k); fing(p, 19-9*k, 2*k); look(p, 2.5*S1(t, 1, .4)+1.2*(1 if S1(t, 3, .1) > 0 else -1), .8*S1(t, 2, .3)); blink(p, lids(t, (.22, .71), .038)); return p
def follow(t):
    p = Pose(r); z = -.056+.016*C1(t, 2, .40); p.move('hips', x=.012*S1(t, 1, -.02), y=.034, z=z).r('hips', x=4, y=-2.6*S1(t, 1, .03), z=9*C1(t)); p.r('spine', x=3, z=-5*C1(t)).r('chest', x=3+1.2*C1(t, 2), y=1.5*S1(t), z=-7.5*C1(t)).r('neck', x=4, z=2*C1(t)).r('head', x=-9-1.0*C1(t, 2, -.1), z=1.5*C1(t))
    for s, m, ph in (('l', 1, t), ('r', -1, t+.5)): y, z_, pt, toe = stride(ph, 1.32*.58, .58, .065, strike=17, off=58); plant(p, s, x=-m*.030, y=y, z=z_, pitch=pt, toe=toe, yaw=m*5)
    a = C1(t); p.r('arm_l', x=1.5*C1(t, 2, .15)).r('clavicle_r', z=3*a); p.r('upperarm_r', x=-19*a+1, y=-6).r('forearm_r', x=-21-9*a).r('hand_r', x=-4); fing(p, 33); H.mimic(p, 2.2+1.3*C1(t, 1, .2), -.15, -.1, .5); look(p, 2.5*S1(t), 2); blink(p, lids(t, (.4,), .10)); return p
def look_up(u):
    """seconds: 0 idle, up by 0.7, held to 2.3, back at 3.0"""
    k = ease(u/.7)*(1-ease((u-2.3)/.7)); ke = ease(u/.25)*(1-ease((u-2.3)/.3)); p = base(u/3, 1, .5) ; p.r('chest', x=-4*k).r('neck', x=-9*k).r('head', x=-17*k, z=-5*k); look(p, -2*ke, 13*ke-4*k); H.mimic(p, .7+3.6*k*(.8+.2*math.sin(u*5)), -.2*k, .15+.75*ke, .55+.25*k); blink(p, max(0, 1-abs(u-.12)/.10)+max(0, 1-abs(u-2.4)/.10)); return p
N = 120; r.action('idle', [idle(i/N) for i in range(N+1)])
N = 90; r.action('talk', [talk(i/N) for i in range(N+1)])
N = 26; r.action('follow', [follow(i/N) for i in range(N+1)])
r.action('look_up', [look_up(i/30) for i in range(91)]); r.rest()
FT = (0, -.09, 1.555); shots = [('idle', (1.0, -3.0, 1.35), (0, 0, .87), 'idle', 0, 48), ('idleside', (3.1, -.3, 1.3), (0, 0, .87), 'idle', 0, 48), ('idleback', (-1.2, 2.9, 1.5), (0, 0, .87), 'idle', 0, 48), ('two', (0, -1.55, 1.62), (0, 0, 1.42), 'idle', 0, 35), ('face', (.10, -.95, 1.60), FT, 'idle', 0, 70), ('face34', (.62, -.74, 1.58), FT, 'idle', 45, 70), ('faceside', (1.0, -.12, 1.56), FT, 'idle', 0, 70), ('blink', (0, -.80, 1.58), FT, 'idle', 36, 80),
     ('talk', (-.35, -.85, 1.58), FT, 'talk', 25, 70), ('talkbody', (-.6, -1.9, 1.45), (0, 0, 1.2), 'talk', 33, 40), ('up', (.5, -1.3, 1.5), (0, 0, 1.45), 'look_up', 40, 50), ('sling', (.7, -1.1, 1.4), (.06, 0, 1.18), 'idle', 0, 50)]+[(f'w{i}', (3.1, -.6, 1.0), (0, 0, .85), 'follow', i, 48) for i in (0, 4, 8, 13)]
if os.environ.get('DRAFT'): shots = [q for q in shots if q[0] in os.environ['DRAFT'].split(',')]
finish('tess', budget=24000, samples=32, look=(0, 0, .86), dist=3.2, clips=True, shots=shots)
