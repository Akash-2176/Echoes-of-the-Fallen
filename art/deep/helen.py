import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _people import *
# Helen Marsh, 9 years, 1.32 m: an ordinary child. Short dark hair with a fringe, round cheeks, a plain long flannel nightgown with a small collar, felt slippers. Calm; she looks at you as a child looks at somebody she knows a little.
start(); K = dict(base='D6AC97', rose='CB7F70', lip='B56E66', bag='C49C90', cold='C9A79A', rim='9A6A60'); k_ = .905
def make_head(E0):
    hd, p, bare = head(4600, low=-.180, split=(.60, .24, .05, .11), skull=(.0745, .0920, .0770), skz=.042, mid=(.0585, .0575, .0745), fore=(.0595, .0480, .0490), forey=-.0425, forez=.044, jaw=[(.0555, .000, -.030, .0115), (.0465, -.014, -.058, .0105), (.0245, -.050, -.0835, .0095), (.007, -.0690, -.0920, .0100)], chin=((0, -.0750, -.0890), (.0120, .0110, .0105)),
        cheek=((.0385, -.0595, -.0330), (.0185, .0175, .0170)), fat=.86, brow=.55, browz=.0015, browy=.0015, socket=.80, nose=((.0825, .0140, .0056), (.0860, .0000, .0052), (.0915, -.0120, .0056), (.0965, -.0225, .0066)), ball=(.0985, -.0262, .0077, .0066), wing=(.0088, .0052), nost=.85, barrel=(.0250, .0195, .0200),
        mz=-.0562, mw=.0188, lu=.78, ll=.90, fold=0, bags=0, up=.0066, lo=.0045, ear=.82, flare=12, earx=.0655, neck=.0400, smile=.0011, jawk=.72)
    skew(hd, lambda P: np.stack([.0004*np.exp(-((P[:, 2]+.03)/.016)**2)*(P[:, 1] < -.09), 0*P[:, 0], .0005*np.tanh(P[:, 0]/.02)*np.exp(-((P[:, 2]-.022)/.012)**2)*(P[:, 1] < -.05)], 1))
    hd.tint(lambda P, N: skin_c(P, N, p, K, .95), 'skin')
    f = bare.copy(); lo = np.array((-.112, -.136, -.150)); f = Field(lo, (.112, .132, .136), .00135).sample(bare); f.D = np.minimum(f.D, .05)
    X, Y, Z = f.grid(); f.D = f.D-(.0062+.0030*sstep(.03, .10, Z)-.0025*sstep(-.02, -.09, Y)*sstep(.09, .03, Z)).astype(F); keep = sstep(-.075, -.045, Z); f.D = np.where(Z < -.045, np.maximum(f.D, (-.045-Z)*1.0), f.D).astype(F)
    for sg in (1, -1): f.add(limb([(sg*.0690, .002, .030, .0120, .046), (sg*.0725, .004, -.020, .0112, .046), (sg*.0705, -.006, -.060, .0105, .050), (sg*.0630, -.012, -.094, .0060, .042)], side=(1, 0, 0), n=4), .010); f.add(limb([(sg*.0540, .064, .020, .018, .032), (sg*.0580, .066, -.030, .015, .034), (sg*.0550, .062, -.068, .013, .034), (sg*.0480, .052, -.096, .006, .030)], side=(sg*.75, .66, 0), n=4), .010)
    f.add(limb([(0, .086, .020, .062, .022), (0, .092, -.030, .064, .019), (0, .086, -.068, .061, .015), (0, .072, -.098, .054, .006)], side=(1, 0, 0), n=4), .012)
    a = np.arctan2(X, .025-Y); w = a*23+.9*np.sin(a*7+1)+1.2*np.sin(Z*38+a*3); f.D = (f.D-(.0021*np.sin(w)+.0008*np.sin(a*61+2*np.sin(Z*50)))*sstep(.128, .100, Z)).astype(F)
    hw = np.interp(Z, (-.10, -.05, .0, .034, .05), (.0600, .0600, .0575, .0530, .0500)); top = .0345-2.2*np.abs(X)**2+.0012*np.sin(X*420+1)+.0008*np.sin(X*910); f.D = smax(f.D, -smax(smax((np.abs(X)-hw).astype(F), (Z-top).astype(F), .008), (Y+.012).astype(F), .010), .003)   # open in front: a straight fringe, the sides hang past the cheek bones; f.cut(rbox((0, -.03, -.150), (.2, .2, .052), .002, (-6, 0, 0)))
    cl = lambda P: (P[:, 2] < -.140); h = f.mesh('hair', 1500, trim=None).normals(); G0, G1 = lin('2B1F19'), lin('5E4636')
    def hc(P, N): x, y, z = P.T; a = np.arctan2(x, .025-y); return blend(np.repeat(G0[None], len(P), 0), G1, .30+.35*np.sin(a*29+1.5*np.sin(z*40))+.45*np.exp(-((z-.078)/.020)**2)-.4*sstep(-.02, -.09, z))
    h.tint(hc, 'matte'); T = tree(h.o); r = np.random.RandomState(4); q = Tufts(); out = lambda c: c-V((0, .014, .0))
    for i in range(24):   # the fringe, cut at home and not quite straight
        j = r.uniform(-1, 1, 5); x = -.052+.104*(i+.4*j[0])/23; q.add(comb(T, (x*.80, -.10, .078+.012*j[1]), lambda c: (x*2.2, .10, -1), .049+.012*j[1]+.0040*j[2]+.002*(abs(x)/.052)**2, 6, -.0002, .0002, free=.72), .0052, blend(G0[None], G1, np.array([.45+.35*j[3]]))[0], 3, .30, out, prof=lambda t: min(1, t*2.5+.05)*(1-t**4))
    for i in range(36):   # the ends round the jaw and the neck
        j = r.uniform(-1, 1, 5); a = -2.42+4.84*(i+.3*j[0])/35; d = V((math.sin(a+math.pi)*-1, math.cos(a), 0)) if 0 else V((math.sin(a), math.cos(a), 0)); q.add(comb(T, (d.x*.11, .004+d.y*.11, -.040+.014*j[1]), lambda c: (-c.x*2, -c.y*1.2, -1), .060+.014*j[1]+.005*j[2], 5, -.0002, .0002, free=.72), .0072, blend(G0[None], G1, np.array([.25+.25*j[3]]))[0], 3, .30, out, prof=lambda t: min(1, t*2.5+.05)*(1-t**4))
    hq = soften(q.obj('locks'), h); bl = brows(hd, '3A2A21', '4A382D', n=20, wd=.0009, L=.0078, worry=.0036, z0=.0020, arch=.0004, bush=0, seed=5); la = lashes(p, '241A17'); ey = eyes('5A4433')
    S = Matrix.Translation(E0)@Matrix.Scale(k_, 4)
    for q_ in ey+bl+la+[hq]: q_.data.transform(S)
    for s in (hd, h): s.P = (s.P*k_+np.array(E0)).astype(F); s.o.data.transform(S); s.normals()
    return NS(hd=hd, p=p, hair=h, locks=hq, must=None, brow=bl, lash=la, eye=ey)
if os.environ.get('BUST'): make_head(V((0, 0, 1.2))); bust('helen'); sys.exit()
E0 = V((0, -.024, 1.209)); HIP, KNEE, ANK, BALL, TOE = V((.066, .010, .675)), V((.070, -.002, .365)), V((.072, .018, .072)), V((.080, -.082, .024)), V((.084, -.135, .024))
SH, EB, WR = V((.104, .012, 1.008)), V((.150, .026, .790)), V((.172, -.020, .606)); HD = V((.03, -.24, -.97)).normalized(); bend = lambda z, at, w: np.exp(-((z-at)/w)**2)
# ------------------------------------------------------------------ nightgown: yoke, gathers below it, wide to the ankles, sleeves with narrow cuffs
TR = [(0, .006, .02, .190, .154), (0, .006, .20, .180, .144), (0, .006, .42, .158, .126), (0, .006, .62, .134, .108), (0, .006, .80, .114, .094), (0, .006, .92, .102, .083), (0, .010, .995, .088, .068), (0, .013, 1.040, .064, .054), (0, .014, 1.075, .048, .046)]
f = Field((-.27, -.24, .05), (.27, .24, 1.13), .0040); f.add(limb(TR, n=5))
def gf(x, y, z):
    a = np.arctan2(x, -y); dn = sstep(.955, .60, z); g_ = sstep(.968, .945, z); return -((.0030+.0070*dn)*g_*np.sin(a*11+1.3*np.sin(a*3+.8)+1.1*np.sin(z*5+a))*(.65+.35*np.sin(a*4+z*7))+.0030*np.sin((z*.8+x)*2*np.pi/.16+2*np.sin(a*2))*dn-.0016*(1-g_))
f.disp(gf)
for m in (lambda v: v, mx): A_, B_ = m(SH), m(EB); f.add(limb([(A_.x*.40, .014, 1.026, .038), (*A_, .0350), (*A_.lerp(B_, .08), .031)], n=4), .030)
f.cut(rbox((0, 0, .03), (.4, .4, .062), .002)); f.cut(limb([(0, .006, .02, .166, .130), (0, .006, .16, .150, .114), (0, .006, .26, .08, .05)]), .006)
def yf(x, z): ix, iz = int(round((x-f.lo[0])/f.v)), int(round((z-f.lo[2])/f.v)); q = f.D[ix, :, iz]; n = int(np.argmax(q < 0)); return float(f.lo[1]+(n-q[n]/min(q[n]-q[n-1], -1e-6)*-1)*f.v)
f.cut(limb([(0, .012, 1.050, .0375), (0, .006, 1.10, .0420), (0, .0, 1.15, .046)]), .006); f.cut(rbox((0, 0, 1.13), (.2, .2, .058), .002, (-14, 0, 0)), .004)
ZS = np.linspace(.86, 1.035, 6); YS = [yf(0, z) for z in ZS]; ye = lambda z: float(np.interp(z, ZS, YS)); f.add(limb([(.002, ye(z)-.0004, z, .0115, .0034) for z in ZS], side=(1, 0, 0), n=3), .001); f.cut(limb([(.0145, ye(z)-.0028, z, .0014) for z in ZS]), .0015)
core = f.copy(); gown = f.mesh('gown', [(lambda P: (P[:, 2] > .86), 1150), (None, 2050)]).normals()
# sleeves: set in at the shoulder, a little full, gathered into a narrow band above the hand
g = Field((-.001, -.12, .56), (.26, .14, 1.08), .0034); g.add(limb([(*SH.lerp(EB, .02), .0425), (*SH.lerp(EB, .30), .0410), (*SH.lerp(EB, .70), .0385), (*EB, .0385), (*EB.lerp(WR, .45), .0400), (*EB.lerp(WR, .80), .0350), (*EB.lerp(WR, .90), .0265)], n=5))
def sf(x, y, z):
    cx = np.interp(z, (WR.z, EB.z, SH.z), (WR.x, EB.x, SH.x)); cy = np.interp(z, (WR.z, EB.z, SH.z), (WR.y, EB.y, SH.y)); a = np.arctan2(y-cy, x-cx)
    return -((.0010+.0034*bend(z, .790, .055)+.0030*bend(z, .668, .030))*np.sin((z-.7*(y-cy))*2*np.pi/.046+1.6*np.sin(a*2+z*14))+.0022*np.sin(a*7+z*9)*(bend(z, .650, .035)+.6*bend(z, 1.0, .04)))
g.disp(sf); g.add(limb([(*EB.lerp(WR, .90), .0255), (*EB.lerp(WR, .985), .0250)], n=2), .003); g.mirror(); slv = g.mesh('sleeves', 1500, keep=2).normals()
c = Field((-.11, -.11, .97), (.11, .11, 1.11), .0024); c.sample(core); X, Y, Z = c.grid(); c.D = np.minimum(c.D, .05); core2 = c.copy(); c.inflate(.0036); a = np.arctan2(X, .012-Y); rr = np.sqrt(X*X+((Y-.012)*1.05)**2); w_ = .068-.012*sstep(.0, .035, Y)+.006*np.exp(-((a-.62)/.35)**2)+.006*np.exp(-((a+.62)/.35)**2)
c.D = smax(c.D, (rr-w_).astype(F), .0020); c.D = np.maximum(c.D, (.0010+.55*np.maximum(1.040-Z, 0)-np.abs(X))*(Y < 0)-.05*(Y >= 0)).astype(F); c.D = np.maximum(c.D, -(core2.D+.0030)).astype(F); c.add(limb([(math.sin(q)*.0400, .010-math.cos(q)*.0400, 1.052+.014*(1-math.cos(q))/2, .0040) for q in np.linspace(-3.0, 3.0, 15)]), .003); coll = c.mesh('collar', 700, keep=2).normals()   # a small round collar that lies on the yoke
bt = [cyl('button', .0055, .0030, (.002, ye(z)-.0052, z), 'nail', (math.pi/2, 0, 0), 8) for z in (.885, .935, .985)]; but = join(bt, 'buttons'); set_tint(but, np.repeat(lin('DED9CE')[None], len(but.data.vertices), 0), 'matte')
# ankles and slippers
h = Field((0, -.20, -.012), (.16, .12, .15), .0030); h.add(limb([(ANK.x, .044, .030, .025, .026), (ANK.x+.001, .012, .038, .028, .034), (.077, -.045, .036, .033, .031), (.081, -.092, .029, .036, .023), (.083, -.122, .026, .033, .019), (.083, -.144, .023, .022, .015)], side=(1, 0, 0), n=4)); h.cut(limb([(ANK.x, .022, .066, .023, .030), (ANK.x, .020, .11, .028, .036)]), .005); h.disp(lambda x, y, z: np.maximum(.004-z, 0)*4); h.add(ring((ANK.x, .012, .058), .0275, .0038, (10, 0, 0), 1., 1.30), .003); h.mirror(); slip = h.mesh('slippers', 640).normals()
k2 = Field((0, -.08, .02), (.16, .10, .40), .0036); k2.add(limb([(ANK.x, .016, .035, .023, .030), (ANK.x, .018, .085, .0235, .027), (ANK.x, .022, .16, .029, .034), (ANK.x, .020, .24, .036, .041), (.070, .004, .36, .036, .038)])); k2.mirror(); shin = k2.mesh('shins', 260).normals()
hk = dict(L=.142, r=.0069, bony=.02, curl=12, sleeve=.024, splay=(-1, 0, 2, 5), wrist=.0195, tri=800, skin=dict(K, rose='CF8A7A'), nailc='DDB2A3', thick=1.05, vox=.0017)
hl, JL, FR, nl = bare_hand(WR, HD, (-.10, -.96, .24), 'hand_l', **hk); hr, _, _, nr = bare_hand(WR, HD, (-.10, -.96, .24), 'hand_r', right=True, **hk); hd = make_head(E0)
# ------------------------------------------------------------------ bones
r = Rig('helen_rig'); r.bone('root', None, (0, 0, 0), (0, .3, 0), False); S = [V(q) for q in ((0, .008, .700), (0, .008, .790), (0, .008, .890), (0, .018, 1.066), (0, .010, 1.139))]
r.bone('hips', 'root', S[0], S[1]).bone('spine', 'hips', S[1], S[2]).bone('chest', 'spine', S[2], S[3]).bone('neck', 'chest', S[3], S[4]).bone('head', 'neck', S[4], S[4]+V((0, 0, .17))).bone('skirt', 'hips', (0, .006, .66), (0, .006, .10)); face_bones(r, E0, k_, hd.p.mw, hd.p.mz)
for s, m in (('l', V), ('r', mx)):
    r.bone('thigh_'+s, 'hips', m(HIP), m(KNEE), up=(0, -1, 0)).bone('shin_'+s, 'thigh_'+s, m(KNEE), m(ANK), up=(0, -1, 0)).bone('foot_'+s, 'shin_'+s, m(ANK), m(BALL), up=(0, 0, 1)).bone('toe_'+s, 'foot_'+s, m(BALL), m(TOE), up=(0, 0, 1))
    r.bone('clavicle_'+s, 'chest', m((.022, .014, 1.052)), m(SH)).bone('upperarm_'+s, 'clavicle_'+s, m(SH), m(EB), up=(0, -1, 0)).bone('elbow_'+s, 'upperarm_'+s, m(EB), m(EB+V((0, 0, -.03))), up=(0, -1, 0)).bone('forearm_'+s, 'upperarm_'+s, m(EB), m(WR), up=(0, -1, 0)); hand_bones(r, JL, WR, FR, s, 'forearm_'+s, s == 'r')
r.build(); r.heel = .044; r.HF = FR; r.HALF = [('elbow_'+s, 'forearm_'+s) for s in 'lr']; r.elbow = (EB-(SH+(WR-SH)*((EB-SH).dot(WR-SH)/(WR-SH).length_squared))).normalized()
gown.bind(r, ['hips', 'spine', 'chest', 'neck', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'skirt'], it=18, rad=dict(chest=.055, spine=.06, hips=.09, neck=-.015, skirt=.12, upperarm_l=-.02, upperarm_r=-.02), post=lambda n, A, P: carve(n, A, 'hips', sstep(.90, .84, P[:, 2]), ['upperarm_l', 'upperarm_r'])); r.attach(gown.o)
slv.bind(r, ['clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'forearm_l', 'forearm_r'], it=12, rad=dict(clavicle_l=-.02, clavicle_r=-.02), post=lambda n, A, P: halves(n, A, [('elbow_'+s, 'upperarm_'+s, 'forearm_'+s) for s in 'lr'])); r.attach(slv.o)
def like(o, sk, only=None):
    v0 = sk.o.data.vertices; kd = KDTree(len(v0)); [kd.insert(v.co, i) for i, v in enumerate(v0)]; kd.balance(); nm = {q.index: q.name for q in sk.o.vertex_groups}
    for v in o.data.vertices:
        W_ = {nm[q.group]: q.weight for q in v0[kd.find(v.co)[1]].groups if only is None or nm[q.group] in only} or {'chest': 1.}; t = sum(W_.values())
        for a, w in W_.items(): (o.vertex_groups.get(a) or o.vertex_groups.new(name=a)).add([v.index], w/t, 'REPLACE')
    r.attach(o)
like(coll.o, gown, ('chest', 'neck')); like(but, gown); slip.bind(r, ['foot_l', 'toe_l', 'foot_r', 'toe_r'], it=6); r.attach(slip.o); shin.bind(r, ['shin_l', 'foot_l', 'shin_r', 'foot_r'], it=5); r.attach(shin.o); bind_hand(r, hl, nl, 'l'); bind_hand(r, hr, nr, 'r')
face_weights(hd.hd, E0, hd.p, k_); r.attach(hd.hd.o)
for o, b in zip(hd.eye+hd.lash, ('eye_l', 'eye_r', 'lid_l', 'lid_r')): stick(r, o, b)
for o in hd.brow: ride(r, o, hd.hd)
for o in (hd.hair.o, hd.locks): stick(r, o, 'head')
# ------------------------------------------------------------------ colours: washed many times, a little grey at the hem
gc = cloth_c('C9C6BF', '9C9B9B', 'DAD7CF', .35, .3, 3, 14); gown.tint(lambda P, N: blend(blend(gc(P, N), lin('8E877B'), .38*sstep(.20, .09, P[:, 2])*(.6+.4*np.sin(P[:, 0]*50+P[:, 1]*30))), lin('8FA0AE'), .55*np.exp(-((P[:, 2]-.9635)/.004)**2)*(np.abs(P[:, 0]) < .105)), 'cloth'); slv.tint(gc, 'cloth'); coll.tint(cloth_c('AEBBC6', '8493A0', 'C4CDD3', .3, .3, 5, 40), 'cloth')
slip.tint(lambda P, N: blend(cloth_c('6E6470', '4A434D', '8D838D', .4, .4, 8, 60)(P, N), lin('35302F'), .9*(P[:, 2] < .010)), 'knit'); shin.tint(lambda P, N: np.repeat(lin(K['base'])[None], len(P), 0), 'skin')
# ------------------------------------------------------------------ movement
fin = lambda p: half(p, r.HALF)
def base(t, n=2):
    b = S1(t, n); w = S1(t, 1, .1); p = Pose(r); p.move('hips', x=-.012+.005*w, z=-.006-.001*b).r('hips', y=-1.6-.5*w, z=1.0*w); p.r('spine', x=1, y=.9).r('chest', x=1.5-1.0*b, y=1.1+.3*w).r('neck', x=5+.4*b, y=-.3).r('head', x=-4+.2*b, y=1.8-.8*w, z=.8*w); p.r('skirt', x=.5*S1(t, 1, .32), y=.9*S1(t, 1, -.08)+.8)
    for s, m in (('l', 1), ('r', -1)): p.r('clavicle_'+s, y=-m*.9*b).r('upperarm_'+s, x=2+.6*S1(t, 1, .2*m), y=m*1.5).r('forearm_'+s, x=-9-.8*b).r('hand_'+s, x=-2); fingers(p, s, 7+1.2*S1(t, 2, .1*m), 0)
    plant(p, 'r', x=.002, y=.004, yaw=-8); plant(p, 'l', x=.016, y=-.022, yaw=11); return p
def idle(t):   # she waits, looks at you, once at something beside you, and back; the left hand plays with the cloth
    p = base(t); g = loop_spline([(0, 0), (.34, 0), (.42, 8), (.58, 8), (.66, 0), (.86, -1)], t); p.r('head', z=g*.55, y=.2*g); eyes_(p, g*.9, 2+.6*S1(t, 1, .3), shut(t, (.16, .39, .67, .90), .020)); mimic(p, .1+.1*S1(t, 2, .1), .45+.20*S1(t, 1, .2), .16+.12*max(0, S1(t, 1, -.28)), .12, .15*max(0, S1(t, 1, .5)), k_)
    q = max(0, S1(t, 1, -.02))**2; fingers(p, 'l', 7+15*q+5*q*S1(t, 6), 0); return fin(p)
def wave(u):
    """1.4 s: the right hand comes up beside the shoulder, waves twice out of the elbow and sinks again; she smiles. Ends where idle begins."""
    t = u/5; e = ease(u/.38)*(1-ease((u-.98)/.42)); p = base(t if u < .7 else 1+(u-1.4)/5); b0 = Pose(r, p); w = math.sin((u-.34)*2*math.pi/.34)*ease((u-.26)/.12)*(1-ease((u-.96)/.14))
    p2 = Pose(r, p); p2.r('chest', y=-1.0).r('head', y=3.0, z=-2); r.HF = FR; p2.hand_to('r', V((-.200+.026*w, -.150, 1.040)), V((-.55, .25, -.80)), V((.20*w-.06, -.10, 1)), V((0, -1, .08))); fingers(p2, 'r', 1, 3.5); p = b0.mix(p2, e)
    eyes_(p, 0, 2, shut(u/1.4, (.20,), .07)); g = keys([(0, 0.), (.40, 1.), (1.0, 1.), (1.4, 0.)], u); a = idle(0) if 0 else None; mimic(p, .1+.1*S1(t, 2, .1)*(1-g)+.4*g, .45+.20*S1(t, 1, .2)*(1-g)+1.15*g, .16+.45*g, .12, .15*0, k_); return fin(p)
air = base(0.); [air.r('upperarm_'+s, y=m*-10) for s, m in (('l', 1), ('r', -1))]; airy(r, fin(air))
N = 150; r.action('idle', [idle(i/N) for i in range(N+1)]); r.action('wave', [wave(i/30) for i in range(43)]); r.rest()
FT = (0, -.09, 1.185); shots = [('front', (.5, -2.4, 1.15), (0, 0, .66), 'idle', 0, 45), ('side', (2.4, -.2, 1.1), (0, 0, .66), 'idle', 0, 45), ('back', (-1.0, 2.2, 1.2), (0, 0, .66), 'idle', 0, 45), ('eye', (0, -1.2, 1.62), (0, 0, 1.0), 'idle', 0, 45), ('face', (.05, -.85, 1.20), FT, 'idle', 0, 75), ('face34', (.56, -.66, 1.20), FT, 'idle', 75, 75), ('faceside', (.90, -.10, 1.18), FT, 'idle', 0, 75), ('wave', (.2, -1.7, 1.15), (0, 0, .95), 'wave', 15, 45), ('wavehand', (-.1, -.9, 1.12), (-.16, -.15, 1.08), 'wave', 19, 60), ('smile', (.05, -.85, 1.20), FT, 'wave', 24, 75), ('hem', (.5, -1.2, .55), (0, 0, .20), 'idle', 0, 45)]
if os.environ.get('SHOTS'): shots = [q for q in shots if q[0] in os.environ['SHOTS'].split(',')]
finish('helen', budget=18500, samples=32, look=(0, 0, .66), dist=2.4, clips=True, shots=shots, views=())
