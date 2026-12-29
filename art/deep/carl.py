import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _people import *
# Carl Reedish, 45, Subject 12: a big slow man, head shaved for the electrodes, broken nose, deep-set gentle eyes; pale ward pyjamas, a grey wool blanket he holds shut with his left hand.
start(); K = dict(base='C2A08E', rose='B67A6C', lip='9A6860', bag='8A7078', cold='B5A098', spot='A47C6C')
MARKS = [(.056, -.056, .050), (.030, -.066, .078), (.060, -.012, .065), (.033, .000, .104), (.056, .046, .068), (.024, .062, .094)]
def make_head(E0):
    hd, p, bare = head(5300, low=-.178, split=(.50, .20, .12, .18), skull=(.0775, .0930, .0770), skz=.041, mid=(.0650, .0605, .0830), fore=(.0600, .0455, .0430), jaw=[(.0640, .000, -.030, .0135), (.0570, -.014, -.073, .0135), (.0385, -.054, -.1040, .0130), (.012, -.0765, -.1165, .0135)], chin=((0, -.0815, -.1085), (.0225, .0130, .0135)),
        cheek=((.0430, -.0600, -.0290), (.0195, .0185, .0170)), hollow=0., fat=.95, temple=0., brow=1.15, browz=-.0015, browy=-.0012, socket=1.15, nose=((.0860, .0120, .0068), (.0925, .0010, .0076), (.0985, -.0120, .0080), (.1060, -.0260, .0086)), ball=(.1075, -.0310, .0108, .0084), wing=(.0135, .0078), mw=.0250, lu=.85, ll=1.05, droop=.0006, fold=.45, lines=.18, crow=0., bags=.6, hood=.8, up=.0042, lo=.0038, ear=1.06, flare=30, earx=.0730, neck=.0600, adam=.7, cleft=1.)
    skew(hd, lambda P: np.stack([.0030*np.exp(-((P[:, 2]+.006)/.010)**2)*(P[:, 1] < -.088)-.0012*np.exp(-((P[:, 2]+.032)/.010)**2)*(P[:, 1] < -.095), 0*P[:, 0], -.0010*np.tanh(P[:, 0]/.02)*np.exp(-((P[:, 2]-.020)/.012)**2)*(P[:, 1] < -.05)], 1))   # a nose that was broken once
    hd.tint(lambda P, N: skin_c(P, N, p, K, .8, .35, 8, stubble=.42, stub='6A6463', scalp=.36, scalpc='6E6562'), 'skin'); T = tree(hd.o); vs, fs, cs = [], [], []; sk, ri, mi = lin('B79A8B'), lin('9C6257'), lin('C2A093')
    for i, (x, y, z) in enumerate(MARKS):
        for sg in (1, -1):
            if i == 3 and sg < 0: continue
            loc, nn, _, _ = T.find_nearest(V((sg*x*1.1, y*1.1, z*1.1))); u = nn.orthogonal().normalized(); w = nn.cross(u); q0 = len(vs); vs.append(loc+nn*.0004); cs.append(mi)
            for r_, c_, h in ((.0034, mi, .0004), (.0050, ri, .0004), (.0066, sk, -.0004)):
                for k in range(10): a = 2*math.pi*k/10; q = loc+(u*math.cos(a)+w*math.sin(a))*r_; l2, n2, _, _ = T.find_nearest(q); vs.append(l2+n2*h); cs.append(c_)
            fs += [(q0, q0+1+k, q0+1+(k+1) % 10) for k in range(10)]+[(q0+1+j*10+k, q0+1+(j+1)*10+k, q0+1+(j+1)*10+(k+1) % 10, q0+1+j*10+(k+1) % 10) for j in range(2) for k in range(10)]
    mk = mesh('marks', vs, fs, 'nail', True); set_tint(mk, np.array(cs), 'skin'); bm = bmesh.new(); bm.from_mesh(mk.data); bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.dot(f.calc_center_median()-V((0, .014, .02))) < 0]; bm.to_mesh(mk.data); bm.free()
    bl = brows(hd, '5B4A3E', '7A6656', n=19, wd=.0015, L=.0115, worry=.0040, z0=-.0015, bush=.3, seed=5); la = lashes(p, '3A2C26'); ey = eyes('5F5648')
    for q_ in ey+bl+la+[mk]: q_.data.transform(Matrix.Translation(E0))
    hd.shift(E0); return NS(hd=hd, p=p, marks=mk, brow=bl, lash=la, eye=ey)
if os.environ.get('BUST'): make_head(V((0, 0, 1.2))); bust('carl'); sys.exit()

E0 = V((0, -.030, 1.762))
HIP, KNEE, ANK, BALL, TOE = V((.100, .014, .985)), V((.110, -.004, .545)), V((.114, .026, .112)), V((.128, -.122, .035)), V((.134, -.205, .035))
SH, EBR, WRR = V((.206, .022, 1.500)), V((.262, .044, 1.200)), V((.288, -.022, .938)); HDR = V((.10, -.34, -.94)).normalized()      # right arm, written as a left one
EBL, WRL = V((.268, -.024, 1.222)), V((.082, -.216, 1.325)); HDL = V((-.84, -.12, .53)).normalized()                              # left arm: the hand holds the blanket shut
bend = lambda z, at, w: np.exp(-((z-at)/w)**2)
# ------------------------------------------------------------------ pyjama jacket (wide cotton), trousers, slippers
TR = [(0, .014, .86, .196, .150), (0, .012, .98, .192, .152), (0, .008, 1.10, .184, .150), (0, .006, 1.22, .184, .148), (0, .008, 1.34, .194, .146), (0, .018, 1.45, .196, .128), (0, .028, 1.535, .134, .096), (0, .030, 1.585, .086, .080)]
f = Field((-.42, -.36, .86), (.42, .32, 1.66), .0052); f.add(limb(TR, n=5)); f.add(ell((0, -.050, 1.09), (.150, .110, .130)), .06); BODY = f.copy(); BODY.D = f.D.copy()
SHr, Er, Wr = mx(SH), mx(EBR), mx(WRR); f.add(limb([(-.085, .032, 1.545, .060), (*SHr, .065), (*SHr.lerp(Er, .45), .062), (*Er, .058)], n=5), .045); f.add(limb([(*Er, .060), (*Er.lerp(Wr, .4), .057), (*Er.lerp(Wr, .90), .049)]), .014); f.add(limb([(.085, .032, 1.545, .060), (*SH, .065), (*SH.lerp(EBL, .5), .061), (*EBL, .055)], n=5), .045)
arL = Field((-.42, -.36, .86), (.42, .32, 1.66), .0052); arL.add(limb([(*EBL, .058), (*EBL.lerp(WRL, .5), .050), (*EBL.lerp(WRL, .88), .045), (*EBL.lerp(WRL, .985), .0405)]))
def jf(x, y, z):
    ax = np.abs(x); cx = np.interp(z, (Wr.z, Er.z, SHr.z), (Wr.x, Er.x, SHr.x)); arm = sstep(.085, .060, np.abs(x-cx))*(x < -.17)*(z < 1.47); an = np.arctan2(y, x); w = z+.40*ax+.02*np.sin(an*3+1)
    sl = .0078*(.2+bend(z, 1.20, .06)+.8*bend(z, .985, .045)+.4*bend(z, 1.38, .05))*np.sin((z-.8*y)*2*np.pi/.060+1.6*np.sin(an*2+z*12)+1.2*np.sin(z*31))
    tr = .0075*np.sin(an*8+2.0*np.sin(an*2)+z*5)*sstep(1.22, .95, z)+.0060*np.sin(w*2*np.pi/.105+np.sin(x*15))*bend(z, 1.20, .10)*(.5+.5*np.sin(an*3+z*9))+.0050*np.sin((z*.9-ax*1.1)*2*np.pi/.12)*bend(z, 1.40, .07); return -(sl*arm+tr*(1-arm))
f.disp(jf); f.cut(rbox((0, 0, .84), (.6, .6, .055), .002)); f.add(ring((0, .0, .905), .001, .001), 0)
def yf(D, x, z): ix, iz = int(round((x-D.lo[0])/D.v)), int(round((z-D.lo[2])/D.v)); q = D.D[ix, :, iz]; n = int(np.argmax(q < 0)); return float(D.lo[1]+(n-q[n]/min(q[n]-q[n-1], -1e-6)*-1)*D.v) if n else 0.
X, Y, Z = f.grid(); hv = np.interp(Z, (1.440, 1.445, 1.560, 1.60), (.004, .012, .078, .098)); f.D = smax(f.D, -np.broadcast_to(np.maximum(np.maximum(np.abs(X)-hv, 1.440-Z), Y-.02), f.D.shape).astype(F), .004); f.cut(limb([(0, .012, 1.50, .062), (0, .020, 1.58, .068), (0, .012, 1.68, .065)]), .01)
ZS = np.linspace(.90, 1.445, 8); YS = np.convolve(np.pad([yf(f, 0, z) for z in ZS], 1, 'edge'), (.25, .5, .25), 'valid'); ye = lambda z: float(np.interp(z, ZS, YS))
f.add(limb([(-.004, ye(z)-.0008, z, .019, .0052) for z in ZS], side=(1, 0, 0), n=3), .0015); f.cut(limb([(.016, ye(z)-.004, z, .0020) for z in ZS]), .002)
for sg in (1, -1): f.add(limb([(sg*.004, ye(1.44)-.004, 1.442, .010, .0050), (sg*.042, yf(f, sg*.045, 1.49)-.004, 1.492, .026, .0055), (sg*.078, -.040, 1.560, .026, .0060), (sg*.080, .024, 1.598, .022, .0060), (sg*.048, .086, 1.606, .021, .0060), (0, .102, 1.606, .021, .0060)], side=(sg*.75, -.3, -.6), n=5), .002)
py = yf(f, -.115, 1.09); f.add(rbox((-.115, py+.006, 1.055), (.056, .012, .066), .006, (2, 0, -24)), .003); f.cut(limb([(-.170, py+.018, 1.117, .0022), (-.115, py-.006, 1.117, .0022), (-.060, py-.018, 1.117, .0022)]), .003)          # the pocket with his number
jack = f.mesh('jacket', [(lambda P: (np.abs(P[:, 0]) < .16) & (P[:, 1] < .02) & (P[:, 2] > .88), 1300), (None, 1900)]).normals(); arL.disp(lambda x, y, z: -.0052*sstep(.125, .19, x)*np.sin((x*1.0+z*.6)*2*np.pi/.045+1.5*np.sin(z*40))); sleL = arL.mesh('sleeve_l', 330).normals()
# trousers
g = Field((-.001, -.34, .02), (.30, .26, 1.10), .0054); g.add(limb([(.070, .014, 1.05, .112, .140), (.092, .014, .93, .108, .124), (.102, .008, .80, .096, .104), (.108, -.002, .66, .086, .092), (.111, -.002, .545, .080, .086), (.113, .012, .40, .078, .086), (.115, .022, .24, .074, .084), (.115, .024, .115, .072, .084)], n=4), .0)
def tf(x, y, z): a = np.arctan2(y, x-.110); return -((.0085*(.22+bend(z, .53, .10)+.95*bend(z, .165, .055)+.6*bend(z, .90, .06))*np.sin((z+.30*y+.3*x)*2*np.pi/.085+1.2*np.sin(z*29))*(.45+.55*np.cos(a+1.4+3*np.sin(z*11)))+.0050*np.sin(a*5+z*6)*bend(z, .36, .16)))
g.disp(tf); g.cut(rbox((0, 0, .02), (.6, .6, .065), .002)); g.cut(ring((.115, .024, .118), .083, .0022, None, .9, 1.02), .003); g.mirror(); trou = g.mesh('trousers', 1650).normals()
h = Field((0, -.30, -.012), (.24, .16, .19), .0038); h.add(limb([(ANK.x, .062, .040, .036, .034), (ANK.x+.002, .020, .052, .042, .044), (.122, -.060, .050, .049, .042), (.128, -.130, .040, .054, .031), (.130, -.180, .034, .049, .026), (.130, -.212, .030, .034, .021)], side=(1, 0, 0), n=4)); h.cut(limb([(ANK.x, .034, .092, .034, .042), (ANK.x, .030, .15, .040, .050)]), .006)
h.disp(lambda x, y, z: np.maximum(.005-z, 0)*4-.0012*np.sin(y*2*np.pi/.012)*(z > .06)*(y < -.02)); h.cut(ring((.124, -.050, .0165), .052, .0018, None, 1., 3.0), .002); h.add(ring((ANK.x, .016, .083), .040, .0050, (12, 0, 0), 1., 1.32), .004); an = limb([(ANK.x, .026, .055, .034, .042), (ANK.x, .028, .13, .036, .040), (ANK.x, .026, .20, .046, .050)]); h.mirror(); slip = h.mesh('slippers', 900).normals()
ak = Field((0, -.10, .02), (.24, .14, .26), .0045); ak.add(an); ak.mirror(); ank = ak.mesh('ankles', 220).normals()
# skin in the open collar
t = Field((-.12, -.16, 1.40), (.12, .10, 1.66), .0042); t.add(limb([(0, .014, 1.40, .130, .100), (0, .020, 1.47, .108, .092), (0, .024, 1.54, .074, .074), (0, .018, 1.60, .058, .058)])); [t.cut(limb([(sg*.006, -.098, 1.462, .004), (sg*.050, -.074, 1.512, .004), (sg*.085, -.040, 1.530, .004)]), .012) or t.add(limb([(sg*.012, -.092, 1.482, .010), (sg*.055, -.062, 1.528, .009), (sg*.095, -.020, 1.545, .010)]), .012) for sg in (1, -1)]; t.cut(rbox((0, .15, 1.5), (.2, .13, .3), .001)); chest = t.mesh('throat', 300).normals()
# ------------------------------------------------------------------ hands
hr, JR, FRr, nr = bare_hand(WRR, HDR, (-.25, -.90, .30), 'hand_r', right=True, L=.205, r=.0104, bony=.25, curl=11, sleeve=.040, splay=(0, 0, 0, 1), wrist=.0290, tri=1000, skin=K, spots=.2, veins=.2, width=.092)
hl, JL, FRl, nl = bare_hand(WRL, HDL, (.50, .02, .86), 'hand_l', L=.205, r=.0104, bony=.25, curl=11, sleeve=.028, splay=(2, 0, -2, -5), wrist=.0290, tri=950, skin=K, spots=.2, veins=.2, width=.092)
# ------------------------------------------------------------------ blanket: a sheet that hugs shoulders, back and the raised arm, gathered in the left fist
B = Field((-.42, -.36, .90), (.42, .32, 1.66), .0052); bd = np.minimum(np.minimum(f.D, arL.D), .08)
def blur(a, k):
    for ax in range(3):
        for _ in range(k): a = (np.roll(a, 1, ax)+a+np.roll(a, -1, ax))/3
    return a
hull = Field((-.42, -.36, .90), (.42, .32, 1.66), .0052); hull.add(limb([(0, .040, .92, .262, .150), (0, .036, 1.10, .268, .150), (0, .034, 1.30, .262, .142), (0, .036, 1.46, .205, .122), (0, .046, 1.56, .118, .086), (0, .050, 1.60, .094, .076)], n=4)); off = [int(round((f.lo[2]*0+.90-.86)/.0052))]
E_ = Field((-.42, -.36, .90), (.42, .32, 1.66), .0052).sample(NS(lo=f.lo, v=f.v, n=f.n, D=np.minimum(bd, .3).astype(F))); WL_ = (V((.50, .02, .86))-HDL*V((.50, .02, .86)).dot(HDL)).normalized(); NL_ = HDL.cross(WL_); GP = WRL+HDL*.100+NL_*.030           # GP: where the hand gathers it
D = blur(np.minimum(E_.D-.004, hull.D+.02*0), 7); X, Y, Z = B.grid(); an = np.arctan2(X-GP.x, Z-GP.z); rr = np.sqrt((X-GP.x)**2+(Z-GP.z)**2); fr = sstep(.02, -.05, Y); ab = np.arctan2(X, Y+.05)
wr = fr*.0105*np.sin(an*9+1.2*np.sin(rr*22))*sstep(.03, .12, rr)*sstep(.36, .16, rr)+(1-fr)*(.0100*np.sin(ab*9+1.5*np.sin(ab*2.3)+Z*2)*sstep(1.42, 1.05, Z)+.0065*np.sin((Z*1.0+.55*np.abs(X))*2*np.pi/.10+ab)*bend(Z, 1.38, .09)); D = D-.009-wr
D = np.minimum(D, np.broadcast_to(limb([(GP.x+.018, GP.y+.050, GP.z+.030, .026), (GP.x+.004, GP.y+.026, GP.z-.028, .026), (GP.x-.004, GP.y+.046, GP.z-.080, .030)])[0](X, Y, Z), D.shape)) if 0 else D
lo_ = 1.030+.018*np.sin(X*21)+.55*np.maximum(-.16-X, 0)*(X < -.16)+.30*sstep(-.02, -.22, Y)*0       # hem
hemR = lo_+(1.215-lo_)*sstep(-.075, -.200, X)                                         # the right arm is free from the elbow down
front = np.where(X < GP.x, GP.z-.085-.60*(GP.x-X)+.75*np.maximum(-X-.17, 0), np.where(X < .055, 1.10+3.5*np.maximum(.055-X, 0), 1.075+.05*np.sin(X*30)))     # lower edge in front: from the fist up over the right shoulder; the left half hangs
neck = GP.z+.030+np.interp(np.abs(X-GP.x*.6), (0, .012, .075, .11, .2), (-.02, .0, .150, .30, .6)); m = np.maximum(np.where(Y < -.035, np.maximum(front-Z, Z-neck), hemR-Z), Z-1.612); body = np.maximum(D, -(D+.0125))
m = np.where(Y < -.035, m, np.maximum(hemR-Z, Z-1.612)); B.D = np.maximum(body, np.clip(m, -.2, .2)*.8).astype(F); B.cut(limb([(0, .010, 1.56, .074, .066), (0, .012, 1.66, .080, .076)]), .008)
B.cut(limb([(*EBL.lerp(WRL, .84), .054), (*WRL, .052), (*(WRL+HDL*.06), .062)]), .010)
g_ = lambda k, y, r_: (*(GP+WL_*k+V((0, y, 0))), r_); B.add(limb([(.078, -.092, 1.560, .020), (.056, -.150, 1.490, .024), g_(.062, .012, .020), g_(.030, 0, .0165), g_(-.030, 0, .0165), g_(-.070, .014, .023), (GP.x-.030, GP.y+.050, GP.z-.115, .030), (GP.x+.030, GP.y+.050, GP.z-.170, .024)], n=5), .022); blan = B.mesh('blanket', 2700).normals()
num = text('number', '12', .040, (-.115, py-.0085, 1.052), 'ink', (math.pi/2+.04, 0, -.42), .0006); bm = bmesh.new(); bm.from_mesh(num.data); bmesh.ops.delete(bm, geom=[q for q in bm.faces if abs(q.normal.z) < .5], context='FACES'); bm.to_mesh(num.data); bm.free(); num.data.transform(num.matrix_world); num.matrix_world = Matrix.Identity(4)
bt = [cyl('button', .0078, .0040, (-.004, ye(z)-.0078, z), 'nail', (math.pi/2, 0, 0), 9) for z in (.97, 1.085, 1.20, 1.315)]; but = join(bt, 'buttons'); set_tint(but, np.repeat(lin('C9C3B4')[None], len(but.data.vertices), 0), 'matte')
hd = make_head(E0)
# ------------------------------------------------------------------ bones
r = Rig('carl_rig'); r.bone('root', None, (0, 0, 0), (0, .3, 0), False); S = [V(q) for q in ((0, .014, 1.030), (0, .012, 1.150), (0, .012, 1.300), (0, .032, 1.555), (0, .010, 1.685))]
r.bone('hips', 'root', S[0], S[1]).bone('spine', 'hips', S[1], S[2]).bone('chest', 'spine', S[2], S[3]).bone('neck', 'chest', S[3], S[4]).bone('head', 'neck', S[4], S[4]+V((0, 0, .21))); face_bones(r, E0, 1., hd.p.mw, hd.p.mz)
for s, m in (('l', V), ('r', mx)):
    r.bone('thigh_'+s, 'hips', m(HIP), m(KNEE), up=(0, -1, 0)).bone('hipj_'+s, 'hips', m(HIP), m(HIP+V((0, 0, -.05))), up=(0, -1, 0)).bone('shin_'+s, 'thigh_'+s, m(KNEE), m(ANK), up=(0, -1, 0)).bone('knee_'+s, 'thigh_'+s, m(KNEE), m(KNEE+V((0, 0, -.05))), up=(0, -1, 0)).bone('foot_'+s, 'shin_'+s, m(ANK), m(BALL), up=(0, 0, 1)).bone('toe_'+s, 'foot_'+s, m(BALL), m(TOE), up=(0, 0, 1))
    eb, wr = (EBL, WRL) if s == 'l' else (EBR, WRR); r.bone('clavicle_'+s, 'chest', m((.035, .024, 1.535)), m(SH)).bone('upperarm_'+s, 'clavicle_'+s, m(SH), m(eb), up=(0, -1, 0)).bone('elbow_'+s, 'upperarm_'+s, m(eb), m(eb+V((0, 0, -.04))), up=(0, -1, 0)).bone('forearm_'+s, 'upperarm_'+s, m(eb), m(wr), up=(0, -1, 0)); hand_bones(r, JL if s == 'l' else JR, wr, FRl if s == 'l' else FRr, s, 'forearm_'+s, s == 'r')
r.build(); r.heel = .062; r.HALF = [(a+s, b+s) for a, b in (('elbow_', 'forearm_'), ('knee_', 'shin_'), ('hipj_', 'thigh_')) for s in 'lr']; HF = {'l': FRl, 'r': FRr}; pole_ = lambda a, b, c: (b-(a+(c-a)*((b-a).dot(c-a)/(c-a).length_squared))).normalized(); PO = {'l': pole_(SH, EBL, WRL), 'r': pole_(SH, EBR, WRR)}
LEGH = [('hipj_l', 'hips', 'thigh_l'), ('hipj_r', 'hips', 'thigh_r')]; KN = [('knee_l', 'thigh_l', 'shin_l'), ('knee_r', 'thigh_r', 'shin_r')]
def jp(n, A, P):
    global JA; JA = (list(n), A.copy())
    lap = sstep(1.02, .90, P[:, 2])*(P[:, 1] < .06)*(np.abs(P[:, 0]) < .24)*.85; L = sstep(-.03, .03, P[:, 0]); n, A = carve(n, A, 'thigh_l', lap*L, ['hips', 'spine']); n, A = carve(n, A, 'thigh_r', lap*(1-L), ['hips', 'spine']); return halves(n, A, LEGH+[('elbow_r', 'upperarm_r', 'forearm_r')])
jack.bind(r, ['hips', 'spine', 'chest', 'neck', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'forearm_r'], it=22, rad=dict(chest=.08, spine=.08, hips=.10, neck=-.02, forearm_r=-.02), post=jp); r.attach(jack.o); sleL.bind(r, ['upperarm_l', 'forearm_l'], it=8); r.attach(sleL.o)
trou.bind(r, ['hips', 'thigh_l', 'shin_l', 'thigh_r', 'shin_r'], it=30, rad=dict(hips=.055), post=lambda n, A, P: halves(n, A, LEGH+KN)); r.attach(trou.o)
slip.bind(r, ['foot_l', 'toe_l', 'foot_r', 'toe_r'], it=10); r.attach(slip.o); ank.bind(r, ['shin_l', 'foot_l', 'shin_r', 'foot_r'], it=5); r.attach(ank.o); chest.bind(r, ['chest', 'neck'], it=6); r.attach(chest.o)
def bp(n, A, P):
    ix = [jack.kd.find(q)[1] for q in P]; A = blan.smooth(JA[1][ix], 14); n = list(JA[0])
    d = np.linalg.norm(P-np.array(GP+V((.01, .02, 0))), axis=1); n, A = carve(n, A, 'hand_l', sstep(.115, .050, d)); d2 = seg_dist(P, EBL, WRL); return carve(n, A, 'forearm_l', .6*sstep(.12, .075, d2)*(P[:, 1] < .0)*(P[:, 0] > .02), ['chest', 'spine', 'hips', 'upperarm_l'])
blan.bind(r, ['hips', 'spine', 'chest', 'neck', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r'], it=34, rad=dict(chest=.09, spine=.09, hips=.10, neck=.0, clavicle_l=.03, clavicle_r=.03), post=bp); r.attach(blan.o)
def like(o, sk):
    v0 = sk.o.data.vertices; kd = KDTree(len(v0)); [kd.insert(v.co, i) for i, v in enumerate(v0)]; kd.balance(); nm = {q.index: q.name for q in sk.o.vertex_groups}; c0 = {}
    for v in o.data.vertices:
        for q in v0[kd.find(v.co)[1]].groups: (o.vertex_groups.get(nm[q.group]) or o.vertex_groups.new(name=nm[q.group])).add([v.index], q.weight, 'REPLACE')
    r.attach(o)
like(but, jack); like(num, jack); bind_hand(r, hl, nl, 'l'); bind_hand(r, hr, nr, 'r'); face_weights(hd.hd, E0, hd.p); r.attach(hd.hd.o)
for o, b in zip(hd.eye+hd.lash, ('eye_l', 'eye_r', 'lid_l', 'lid_r')): stick(r, o, b)
for o in hd.brow: ride(r, o, hd.hd)
stick(r, hd.marks, 'head')
# ------------------------------------------------------------------ colours
pj = cloth_c('8FA0A6', '66757C', 'B4BDBD', .45, .4, 3, 14)
def pc(P, N): c = pj(P, N); x = np.arctan2(P[:, 0], -P[:, 1]+.02); return c
jack.tint(pc, 'cloth'); sleL.tint(pc, 'cloth'); trou.tint(lambda P, N: blend(pj(P, N), lin('6E6A5E'), .35*np.exp(-((P[:, 2]-.10)/.05)**2)+.18*np.exp(-((P[:, 2]-.55)/.06)**2)*(P[:, 1] < 0)), 'cloth')
wool = cloth_c('6B6760', '464440', '8B867B', .5, .4, 7, 18); blan.tint(lambda P, N: blend(wool(P, N), lin('3E4148'), .75*np.exp(-((P[:, 2]-1.105)/.016)**2)*(P[:, 1] > -.03)*(P[:, 0] > -.17)+.75*np.exp(-((P[:, 2]-1.065)/.006)**2)*(P[:, 1] > -.03)*(P[:, 0] > -.17)), 'knit')
slip.tint(lambda P, N: blend(cloth_c('5A5750', '3A3834', '787368', .4, .4, 8, 40)(P, N), lin('2A2826'), .9*(P[:, 2] < .0165)), 'cloth'); ank.tint(lambda P, N: np.repeat(lin(K['base'])[None], len(P), 0), 'skin'); chest.tint(lambda P, N: blend(np.repeat(lin(K['base'])[None], len(P), 0), lin(K['rose']), .20+.12*noise(P.T, 60, 2)), 'skin')
# ------------------------------------------------------------------ movement
def fing(p, s, *a, **k): r.HF = HF[s]; fingers(p, s, *a, **k)
def fist(p):   # the wool lies in the palm, four fingers round it, the thumb over them
    r.HF = HF['l']
    for i, x in enumerate(FING): hrot(p, 'l', x+'1', 50+4*i, 0); hrot(p, 'l', x+'2', 72-2*i); hrot(p, 'l', x+'3', 44)
    hrot(p, 'l', 'thumb1', 34, -34, -10); hrot(p, 'l', 'thumb2', 30, -22); hrot(p, 'l', 'thumb3', 34, -18); return p
def reach(p, s, w, d, n, pole=None): r.HF = HF[s]; q = PO[s]; r.elbow = q; p.hand_to(s, w, pole or V((q.x*(1 if s == 'l' else -1), q.y, q.z)), d, n); return p
fin = lambda p: half(p, r.HALF)
def breathe(p, b): [p.r('clavicle_'+s, y=-m*(1.2*b+.5)) for s, m in (('l', 1), ('r', -1))]; p.r('spine', x=.5*b).r('chest', x=-1.3*b).r('neck', x=.5*b).r('head', x=.3*b); p.r('forearm_l', x=-.6*b); return p
def base(t, n=2, amp=1.):
    b = S1(t, n); w = S1(t, 1, .1)*amp; p = Pose(r); p.move('hips', x=-.020+.006*w, y=.006, z=-.016-.002*b).r('hips', y=-1.8-.6*w, z=-2, x=1); p.r('spine', x=4, y=1.2).r('chest', x=5, y=1.2+.4*w, z=1+.8*w).r('neck', x=8, y=-.5).r('head', x=-7, y=1.0-1.0*w, z=1.5*w); breathe(p, b)
    p.r('upperarm_r', x=3+1.0*w, y=-3).r('forearm_r', x=-9-1.0*b).r('hand_r', x=-3); fing(p, 'r', 11+1.5*b); fist(p); plant(p, 'r', x=-.012, y=.010, yaw=-9); plant(p, 'l', x=.034, y=-.045, yaw=13); return p
def idle(t):   # tired and unsure: the eyes go to the lamp, to the floor, back
    p = base(t); g = loop_spline([(0, 0), (.22, 0), (.30, 9), (.46, 8), (.53, 0), (.66, -3), (.80, -4), (.90, 0)], t); d = loop_spline([(0, 0), (.24, 0), (.34, -1), (.52, 0), (.62, -11), (.80, -10), (.90, 0)], t); p.r('head', z=g*.6, x=-d*.5); eyes_(p, g, d, shut(t, (.26, .57, .60, .88), .026), .05); mimic(p, .9+.4*S1(t, 2, .1), -.10, .10+.15*S1(t, 1, .4), .85+.10*S1(t, 1, .2), .25*max(0, S1(t, 1, .55))); return fin(p)
def talk(t):
    p = base(t, 1); j, v = speech(t, .92, .05); n = S1(t, 2, .1); p.r('head', x=2.0*n+1.0*S1(t, 5), y=1.8*S1(t, 1, .2), z=2.4*S1(t, 3, .3)); eyes_(p, 2.5*S1(t, 1, .4)+1.0*(1 if S1(t, 3, .1) > 0 else -1), -1+2.0*S1(t, 2, .3), shut(t, (.17, .52, .83), .030), .04)
    mimic(p, .6+6.0*j, .05+.22*v, .15+.45*max(0, S1(t, 2, .15)), .85-.25*S1(t, 1, .1), max(0, -v)*.8, one=.12); k = max(0, S1(t, 1, -.08))**.8; p.r('upperarm_r', x=-12*k, y=-5*k).r('forearm_r', x=-46*k-4*k*S1(t, 4)).r('hand_r', x=-8*k); fing(p, 'r', -7*k, 1.5*k); return fin(p)
def walk(t):
    """Heavy: he sways over the leg that carries him, the feet hardly leave the floor, the head hangs."""
    p = Pose(r); L = 1.15*.62; p.move('hips', x=.026*S1(t, 1, -.02), y=.018, z=-.044+.015*C1(t, 2, .42)).r('hips', x=4, y=-3.6*S1(t, 1, .02), z=7*C1(t)); p.r('spine', x=4, y=1.8*S1(t, 1, .02), z=-4*C1(t)).r('chest', x=6+1.2*C1(t, 2, .1), y=2.2*S1(t), z=-6*C1(t)).r('neck', x=9, z=1.5*C1(t)).r('head', x=-8-1.6*C1(t, 2, -.1), y=-1.6*S1(t), z=2*C1(t))
    for s, m, ph in (('l', 1, t), ('r', -1, t+.5)): y, z_, pt, toe = stride(ph, L, .62, .040, strike=13, off=44); plant(p, s, x=m*.004, y=y, z=z_, pitch=pt, toe=toe, yaw=m*9)
    a = C1(t); p.r('clavicle_r', z=2*a).r('upperarm_r', x=-13*a+2, y=-5).r('forearm_r', x=-14-7*a).r('hand_r', x=-4); p.r('upperarm_l', x=1.5*C1(t, 2, .2)); fing(p, 'r', 14); fist(p); eyes_(p, 2*S1(t), -7, shut(t, (.62,), .08), .06); mimic(p, 2.2+1.0*C1(t, 2, .2), -.12, .05, .7); return fin(p)
RL = Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0)))                                                        # lying: his head at +X, his face up, his left side to the front (-Y)
BZ = .72
def legs_to(p, s, x, y, z, knee, yaw=0, pitch=0, toe=0):
    """Foot s with the ankle at a point of the room."""
    p.ik('thigh_'+s, 'shin_'+s, V((x, y, z)), V(knee), (0, -1, 0), end=r.tail['shin_'+s]); p.world('foot_'+s, rot((0, 0, 1), yaw)@rot((1, 0, 0), pitch)); p.r('toe_'+s, x=toe); return p
def lying(t, wake=0.):
    b = S1(t, 2); p = Pose(r); h0 = r.head['hips']; p.q('hips', RL); p.T['hips'] = V((.075, 0, BZ+.158))-h0; p.r('spine', x=-1).r('chest', x=-3, y=.0).r('neck', x=-9, z=2).r('head', x=2+8*wake, y=3, z=9-9*wake+.6*S1(t, 1, .2)); breathe(p, 1.25*b)
    for s, m in (('l', 1), ('r', -1)): p.r('thigh_'+s, y=-m*2, z=m*9, x=1-2*m).r('shin_'+s, x=3+1.5*m).r('foot_'+s, x=33, z=m*7); p.r('toe_'+s, x=6)
    p.r('upperarm_r', y=9, x=9).r('forearm_r', x=-13, z=10).r('hand_r', x=4, y=-25, z=4); fing(p, 'r', 9+1.0*b); fist(p); return p
def lie(t):   # asleep: the eyes move behind the lids, the mouth stands a little open
    p = lying(t); eyes_(p, 4*S1(t, 3, .2)*max(0, S1(t, 1)), 0, 0, 1.0+.03*S1(t, 3, .2)*max(0, S1(t, 1))); mimic(p, 2.6+.6*S1(t, 2, .15), -.15, -.10+.12*max(0, S1(t, 1, .1))**2, .35+.25*max(0, S1(t, 1, .1))**2); return fin(p)
def edge(t=0.):   # on the edge of the bed, feet on the floor
    b = S1(t, 2); p = Pose(r); h0 = r.head['hips']; p.T['hips'] = V((.02, -.285, BZ+.125))-h0; p.r('hips', x=4).r('spine', x=10).r('chest', x=9, z=1).r('neck', x=8).r('head', x=-12, z=0); breathe(p, b)
    for s, m in (('l', 1), ('r', -1)): legs_to(p, s, .02+m*.150, -.655-.03*m, .112, (m*.12, -1, .6), m*10)
    reach(p, 'r', V((-.300, -.265, BZ+.065)), V((-.50, -.80, -.25)), V((-.12, .15, -1)), V((-.5, .8, .3))); fing(p, 'r', 0, 3); fist(p); return p
def wake(u):
    """3 s: the eyes open and search, the head lifts, the right hand finds the edge behind him and pushes, the legs swing over the side, he sits and breathes."""
    A = lying(0.); C = edge(0.); lift = ease((u-.55)/.75); k = ease((u-.95)/1.25); q_ = Pose(r); p = A.mix(C, k); hz = keys([(0, 0.), (.95, 0.), (1.55, .055), (2.2, 0.), (3., 0.)], u); p.T['hips'] = V(p.T['hips'])+V((0, 0, hz)); cu = math.sin(math.pi*min(1, max(0, (u-.60)/1.25)))
    p.r('spine', x=15*cu).r('chest', x=13*cu, z=5*cu).r('neck', x=13*lift*(1-k)).r('head', x=9*lift*(1-k)+5*math.sin(math.pi*min(1, max(0, (u-1.9)/1.0))))
    push = ease((u-.70)/.35)*(1-ease((u-1.75)/.5)); PB = V((-.02+.10, .275, BZ+.055)); a = p.X('forearm_r'); w0 = p.at('hand_r', r.head['hand_r']); p2 = Pose(r, p); reach(p2, 'r', w0.lerp(PB, .85), V((.75, .55, -.30)), V((.1, .1, -1)), V((.2, .9, .3))); r.HF = HF['r']; p = p.mix(p2, push); fing(p, 'r', 2, 3)
    for s, m in (('l', 1), ('r', -1)):
        lg = ease((u-(.95 if m > 0 else 1.12))/1.05); up = math.sin(math.pi*lg); la = A.X('shin_'+s); a0 = A.at('shin_'+s, r.tail['shin_'+s]); a1 = V((.02+m*.150, -.655-.03*m, .112)); an = a0.lerp(a1, lg)+V((.10*up, -.20*up, .20*up)); Af = A.X('foot_'+s)[0].to_quaternion(); Cf = C.X('foot_'+s)[0].to_quaternion(); p.ik('thigh_'+s, 'shin_'+s, an, V((-.2*(1-lg)+m*.12, -.4-.6*lg, .9-.3*lg)), (0, -1, 0), end=r.tail['shin_'+s]); p.world('foot_'+s, Af.slerp(Cf, lg).to_matrix())
    op = ease((u-.10)/.45); op2 = ease((u-.10)/.30)*.45*(u < .55)+.55*op if u < .55 else 1.; sh = max(shut(u/3, (.23,), .035), shut(u/3, (.265,), .03)*.8, shut(u/3, (.62,), .035), shut(u/3, (.86,), .035)); ey = keys([(0, 0.), (.35, 0.), (.60, 10.), (1.0, -8.), (1.5, 4.), (2.2, -6.), (2.7, 0.), (3.0, 0.)], u); pi = keys([(0, 0.), (.4, 0.), (.7, 4.), (1.2, -8.), (2.0, -14.), (2.6, 2.), (3.0, 2.)], u)
    eyes_(p, ey, pi, sh, 1-op2*.96); ef = math.sin(math.pi*min(1, max(0, (u-.75)/1.1))); mimic(p, 2.6*(1-op)+1.2+3.4*ef+2.4*max(0, math.sin(math.pi*min(1, max(0, (u-2.1)/.9)))), -.15-.35*ef, -.10+.75*op*(1-ease((u-.8)/.6))+.15*k, .35+.5*op, .3*ef*0); return fin(p)
def seated(t):   # in the machine's chair: upright, the right hand on the knee, he looks up at the ring once
    b = S1(t, 2); p = Pose(r); h0 = r.head['hips']; p.T['hips'] = V((0, .085, .48+.105))-h0; p.r('hips', x=-2).r('spine', x=3).r('chest', x=5, y=.5*S1(t)).r('neck', x=7).r('head', x=-7, z=1.5*S1(t, 1, .1)); breathe(p, b); up = max(0, S1(t, 1, -.45))**2; p.r('neck', x=-6*up).r('head', x=-9*up)
    for s, m in (('l', 1), ('r', -1)): legs_to(p, s, m*.150, -.350-.02*m, .112, (m*.10, -1, .6), m*9)
    kn = p.at('thigh_r', r.head['thigh_r'].lerp(r.tail['thigh_r'], .62)); reach(p, 'r', kn+V((-.012, .030, .150)), V((.10, -.96, -.26)), V((.10, -.24, -1)), V((-.9, .5, -.1))); fing(p, 'r', 2+2*S1(t, 2, .2)+6*up); fist(p); eyes_(p, 2*S1(t, 1, .3), 9*up-2, shut(t, (.20, .46, .90), .026), .04); mimic(p, .8+.6*S1(t, 2, .1)+1.0*up, -.10+.1*S1(t, 1, .7), .15+.45*up, .85, .3*max(0, S1(t, 1, .1))); return fin(p)
air = base(0.); air.r('upperarm_r', y=-0, x=0).r('forearm_r', x=-5); airy(r, fin(air))
N = 150; r.action('lie', [lie(i/N) for i in range(N+1)]); r.action('wake', [wake(i/30) for i in range(91)]); r.action('idle', [idle(i/N) for i in range(N+1)]); N = 39; r.action('walk', [walk(i/N) for i in range(N+1)]); N = 120; r.action('talk', [talk(i/N) for i in range(N+1)]); N = 150; r.action('seated', [seated(i/N) for i in range(N+1)]); r.rest()
FT = (0, -.10, 1.745); shots = [('front', (.7, -3.1, 1.45), (0, 0, .95), 'idle', 0, 45), ('side', (3.2, -.3, 1.4), (0, 0, .95), 'idle', 0, 45), ('back', (-1.3, 3.0, 1.6), (0, 0, .95), 'idle', 0, 45), ('right', (-2.2, -2.2, 1.5), (0, 0, .95), 'idle', 0, 45), ('face', (.10, -.95, 1.72), FT, 'idle', 0, 75), ('face34', (.62, -.74, 1.72), FT, 'talk', 24, 75), ('chest', (-.35, -1.15, 1.50), (0, -.05, 1.35), 'idle', 0, 50), ('hand', (.05, -.80, 1.42), (.02, -.2, 1.36), 'idle', 0, 60),
     ('seated', (1.2, -2.2, 1.2), (0, -.1, .75), 'seated', 0, 42), ('seatside', (-2.6, -.2, 1.0), (0, -.1, .75), 'seated', 0, 42), ('lie', (.9, -2.3, 1.7), (.0, 0, .75), 'lie', 0, 35), ('lieface', (.55, -.75, 1.45), (.80, 0, .85), 'lie', 0, 50)]+[(f'k{i}', (1.6, -2.7, 1.5), (.1, -.15, .85), 'wake', i, 36) for i in (12, 24, 33, 42, 50, 58, 68, 90)]+[(f'w{i}', (3.2, -.5, 1.1), (0, 0, .95), 'walk', i, 45) for i in (0, 7, 14, 20)]
if os.environ.get('SHOTS'): shots = [q for q in shots if q[0] in os.environ['SHOTS'].split(',')]
finish('carl', budget=18500, samples=32, look=(0, 0, .95), dist=3.4, clips=True, shots=shots, views=())
