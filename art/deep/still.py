"""The Still: people who worked here, turned to dry plaster. ONLY=still_a | still_b | still_c builds one of them.
still_a  worker: safety helmet, bib overalls, tool belt, boots. still_b  nurse: winged cap, wide skirt with apron, eyes run shut. still_c  patient: gown, bandage round the eyes, bare feet, crooked.
Front -Y. Clips p0..p4 are single poses (the game changes them while she looks away); take (0.9 s, once) goes from p3 to p4: the crust of the face breaks into plates, the jaw drops, and somebody looks out.
p4 and the end of take are made for a viewer D = 0.75 m in front, eyes at 1.62 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _monsterkit import *; import _head as H
KIND_ = {'still_a': 'a', 'still_b': 'b', 'still_c': 'c'}; NAME = os.environ.get('ONLY', 'still_a'); K = KIND_[NAME]; A_, B_, C_ = K == 'a', K == 'b', K == 'c'
start(); mat('brow_hair', '4A372C', 'matte'); mat('lash', '17100E', 'matte'); SEED = dict(a=1., b=4.3, c=7.9)[K]; D = .75; EYE_ = V((0, -D, 1.62)); mx = lambda v: V((-v[0], v[1], v[2]))
g_ = 1. if A_ else .90 if B_ else .92                                                                          # how broad
E0 = V((0, -.034 if not C_ else -.050, dict(a=1.612, b=1.598, c=1.606)[K])); SH, EB, WR = V((.174*g_+(.004 if A_ else 0), .016, 1.392)), V((.238*g_, .046, 1.120)), V((.226*g_, -.176, .992)); HD = (WR-EB).normalized()
HIP, KNEE, ANK, BALL, TOE = V((.090, .012, .905)), V((.098, -.004, .495)), V((.102, .028, .105)), V((.112, -.106, .035)), V((.116, -.186, .035))
bell = lambda z, at, w: np.exp(-((z-at)/w)**2)
# ---------------------------------------------------------------- body: one hard piece
f = Field((0, -.34, -.02), (.40, .30, 1.60), .0056); q = g_
if A_:
    f.add(limb([(0, .012, .84, .172, .128), (0, .010, .94, .172, .130), (0, .006, 1.06, .164, .124), (0, .006, 1.18, .172, .124), (0, .014, 1.30, .176, .122), (0, .026, 1.40, .128, .094), (0, .026, 1.47, .070, .068)]))
    f.add(limb([(.078, .012, .86, .092, .112), (.092, .006, .70, .086, .098), (.098, -.004, .50, .070, .076), (.100, .008, .38, .070, .078), (.102, .016, .24, .068, .076), (.102, .020, .16, .072, .080)]), .03)
if B_:
    f.add(limb([(0, .012, .92, .158, .128), (0, .008, 1.02, .118, .096), (0, .006, 1.10, .112, .090), (0, -.004, 1.20, .138, .108), (0, -.004, 1.27, .144, .112), (0, .020, 1.38, .112, .080), (0, .026, 1.47, .052, .050)]))
    f.add(limb([(0, .012, .98, .140, .116), (0, .012, .88, .186, .158), (0, .014, .74, .216, .190), (0, .016, .58, .240, .214), (0, .016, .34, .256, .228)]), .03)
if C_:
    f.add(limb([(0, .010, .92, .140, .108), (0, .006, 1.06, .134, .100), (0, .004, 1.20, .146, .102), (0, .020, 1.32, .150, .100), (0, .030, 1.42, .104, .074), (0, .022, 1.48, .052, .052)]))
    f.add(limb([(0, .012, .98, .140, .106), (0, .008, .80, .162, .126), (0, .008, .62, .172, .134), (0, .010, .36, .184, .146)]), .03)
up = .060*g_ if not C_ else .049; lo = .050*g_ if not C_ else .034
f.add(limb([(SH.x*.42, .026, 1.405, .060*g_), (*SH, .062*g_)]), .040); a_ = f; f = Field((.06, -.34, .90), (.40, .16, 1.52), .0050)                    # the arms are pieces of their own, so nothing stretches under them
f.add(limb([(SH.x*.62, .022, 1.398, .052*g_), (*SH, .067*g_), (*SH.lerp(EB, .45), up*.98), (*EB, lo*1.06)]), .02)
if A_ or B_: f.add(limb([(*EB, lo*1.04), (*EB.lerp(WR, .45), lo*.96), (*EB.lerp(WR, .90), lo*.84)]), .014)
else: f.add(limb([(*EB, .036), (*EB.lerp(WR, .35), .037), (*WR, .026, .022)]), .014); f.add(limb([(*SH, .066), (*SH.lerp(EB, .40), .068), (*SH.lerp(EB, .74), .074)]), .010)   # bare forearm, a wide short sleeve
if B_: f.add(ell(SH+V((.006, 0, -.030)), (.068, .072, .072)), .02); f.add(ring(EB.lerp(WR, .90), .040, .010, V((0, 0, 1)).rotation_difference(HD).to_matrix()), .004)            # puffed shoulder, cuff
af = f; f = a_; f.mirror()
cX = lambda z: np.interp(z, (WR.z, EB.z, SH.z), (WR.x, EB.x, SH.x)); cY = lambda z: np.interp(z, (WR.z, EB.z, SH.z), (WR.y, EB.y, SH.y))
def folds(x, y, z, arm=0.):
    ax = np.abs(x); sg = np.sign(x)*.8; a = np.arctan2(y-cY(z), ax-cX(z)); t = np.arctan2(y, x)
    sl = .0085*(.18+bell(z, 1.115, .06)+.6*bell(z, 1.26, .04))*(.5+.5*np.cos(a+1.2+3*np.sin(z*19)))*np.sin((z+.5*y)*2*np.pi/.054+1.7*np.sin(a+sg)+1.3*np.sin(z*31))*(1 if not C_ else (z > 1.17)*1.)
    if A_: low = .0085*(.25+bell(z, .47, .09)+.9*bell(z, .30, .05)+.6*bell(z, .80, .05))*np.sin((z+.30*y+.35*ax+.02*sg)*2*np.pi/.070+1.2*np.sin(z*37+sg))*(z > .21)+.0060*np.sin((z+.4*ax+.02*np.sin(t*3))*2*np.pi/.085+sg)*bell(z, 1.09, .07)
    elif B_: low = .0105*np.sin(t*17+1.4*np.sin(t*3+SEED)+z*2)*sstep(1.00, .62, z)*(z > .42)+.0040*np.sin((z+.3*ax)*2*np.pi/.06)*bell(z, 1.12, .06)
    else: low = .0100*np.sin(t*9+1.6*np.sin(t*2+SEED)+z*3)*sstep(1.10, .60, z)*(z > .44)+.0060*np.sin((z-.8*x)*2*np.pi/.12+1)*bell(z, 1.12, .16)
    return -(sl*arm+low*(1-arm))
af.disp(lambda x, y, z: folds(x, y, z, 1.))
if not A_:                                                                                                  # a stiff skirt, hollow under the hem
    f.disp(folds); z = f.grid()[2]; f.D = np.where(z < .70, np.maximum(f.D, -(f.D+(.017 if B_ else .023)+.05*np.maximum(0, z-.60))), f.D).astype(F); f.cut(rbox((0, 0, .20), (.5, .5, .235 if B_ else .265), .002), .004)
if not A_: f.add(limb([(.080, .012, .60, .062, .070), (.092, .000, .49, .050, .058), (.096, .012, .37, .046, .056), (.100, .024, .24, .038, .046), (.102, .028, .12, .034, .042)] if B_ else [(.080, .012, .66, .058, .066), (.094, -.004, .49, .046, .052), (.097, .012, .37, .038, .050), (.100, .024, .24, .030, .038), (.102, .028, .12, .027, .034)]), .012, True)
if A_: f.add(limb([(.102, .022, .19, .060, .070), (.103, .026, .10, .056, .072)]), .010, True); f.add(limb([(.104, .056, .060, .052, .052), (.108, -.03, .064, .052, .054), (.113, -.128, .048, .056, .044), (.113, -.172, .043, .047, .036)], n=4), .02, True); f.add(rbox((.108, -.050, .012), (.058, .160, .012), .010), .004, True)
if B_: f.add(limb([(.103, .050, .050, .040, .042), (.107, -.03, .052, .040, .042), (.112, -.120, .036, .044, .030), (.113, -.160, .032, .034, .026)], n=4), .02, True)
if C_:
    f.add(limb([(.102, .046, .034, .030, .032), (.106, -.020, .046, .033, .034), (.112, -.100, .026, .042, .020), (.114, -.130, .020, .044, .016)], n=4), .018, True); f.add(limb([(.102, .028, .150, .028, .035), (.102, .030, .090, .029, .037), (.103, .024, .045, .030, .040)]), .012, True)
    for i in range(5): x = .088+.0165*i; f.add(limb([(x, -.112+.010*i, .018, .0110-.0012*i), (x+.002*i, -.166+.016*i+.010*(i == 0), .013, .0105-.0014*i)]), .005, True)
if A_: f.disp(folds)
def yf(x, z, back=False):                                                                                   # where the surface is
    c = f.D[int(round((x-f.lo[0])/f.v)), :, int(round((z-f.lo[2])/f.v))]; i = np.nonzero(c < 0)[0]; n = int(i[-1] if back else i[0]); m = n+1 if back else n-1; return float(f.ax[1][n]+(f.ax[1][m]-f.ax[1][n])*c[n]/(c[n]-c[m]))
if A_:
    f.cut(ring((0, .008, 1.022), .168, .005, None, 1., .755), .010)
    for z0, z1, w in ((1.03, 1.255, .088),): f.add(limb([(0, yf(0, z)+.002-.003, z, w, .010) for z in np.linspace(z0, z1, 6)], side=(1, 0, 0), n=3), .001)     # the bib
    f.add(rbox((0, yf(0, 1.16)-.006, 1.155), (.056, .010, .046), .005, (3, 0, 0)), .002); f.cut(rbox((0, yf(0, 1.202)-.006, 1.197), (.050, .008, .0035), .002), .002)
    for i, x in enumerate((-.022, -.006)): f.add(limb([(x, yf(x, 1.16)-.002, 1.17, .0050), (x*1.05, yf(x, 1.19)-.006, 1.235-.012*i, .0046)]), .001)                    # pencils
    for s in (1, -1):
        P = [(s*.070, yf(s*.070, 1.245)-.003, 1.245), (s*.078, yf(s*.078, 1.33)-.004, 1.33), (s*.076, yf(s*.076, 1.40)-.002, 1.405), (s*.066, .030, 1.462), (s*.050, yf(s*.050, 1.38, True)+.004, 1.38), (s*.020, yf(s*.020, 1.25, True)+.004, 1.25), (s*.004, yf(0, 1.12, True)+.004, 1.12)]
        f.add(limb([(*p, .018, .0055) for p in P], side=(1, 0, 0), n=5), .002); f.add(rbox((s*.071, yf(s*.071, 1.252)-.003, 1.252), (.021, .006, .014), .003), .001)
    f.add(ring((0, .008, .985), .176, .013, None, 1., .770), .003); f.add(ring((0, .008, .972), .176, .012, None, 1., .770), .003)                               # tool belt
    f.add(rbox((.192, -.010, .905), (.030, .062, .072), .012, (0, -4, 0)), .003); f.add(rbox((-.190, .020, .915), (.028, .050, .058), .010, (0, 4, 0)), .003)
    for y, L, r_ in ((-.045, .060, .010), (-.018, .085, .0075), (.012, .050, .012), (.036, .095, .007)): f.add(limb([(.196, y, .955, r_), (.200, y+.006, .965+L, r_*.9)]), .002)
    f.add(limb([(-.212, .030, .960, .009), (-.222, .034, .84, .009), (-.224, .034, .68, .0085)]), .002); f.add(rbox((-.225, .034, .665), (.013, .050, .017), .005), .003)                    # a hammer in its loop
if B_:
    f.add(limb([(0, .010, 1.085, .118, .094), (0, .010, 1.045, .122, .098)]), .002); f.add(limb([(0, yf(0, z)-.001, z, .060+.014*(1.32-z)/.2, .008) for z in np.linspace(1.10, 1.315, 5)], side=(1, 0, 0), n=3), .002)
    f.add(limb([(0, yf(0, z)+.004, z, w, .014) for z, w in ((1.04, .086), (.94, .118), (.80, .150), (.66, .168), (.52, .176))], side=(1, 0, 0), n=3), .004)            # apron
    for s in (1, -1): f.add(limb([(*p, .016, .0055) for p in ((s*.058, yf(s*.058, 1.30)-.002, 1.30), (s*.068, yf(s*.068, 1.38)-.002, 1.385), (s*.060, .028, 1.440), (s*.040, yf(s*.040, 1.32, True)+.003, 1.32), (s*.004, yf(0, 1.10, True)+.003, 1.10))], side=(1, 0, 0), n=5), .002); f.add(limb([(s*.006, -.046, 1.452, .016, .0055), (s*.036, -.040, 1.440, .021, .006), (s*.056, .008, 1.462, .020, .006), (s*.030, .066, 1.476, .017, .0055)], side=(s*.5, -.35, -.8), n=4), .002); f.add(limb([(s*.010, .130, 1.06, .024, .010), (s*.052, .150, 1.03, .030, .012), (s*.034, .160, .90, .026, .008), (s*.040, .186, .78, .022, .007)], side=(1, 0, 0)), .004)
    f.add(limb([(.046, yf(.046, 1.255)-.002, 1.262, .004), (.046, yf(.046, 1.235)-.004, 1.235, .004)]), .001); f.add(ell((.046, yf(.046, 1.222)-.004, 1.220), (.0135, .0055, .0135)), .001)       # the watch she counted by
if C_:
    f.add(ring((0, .012, 1.442), .072, .009, (14, 0, 0), 1.05, .86), .006); f.cut(limb([(.02, yf(.02, z, True)+.002, z, .0035) for z in (.55, .75, .95, 1.15, 1.35)]), .006)
    for z in (1.33, 1.12): f.add(limb([(.022, yf(.022, z, True)+.003, z, .006), (.040, yf(.03, z, True)+.012, z-.02, .005), (.036, yf(.03, z-.07, True)+.008, z-.075, .004)]), .002); f.add(ell((.022, yf(.022, z, True)+.004, z), (.012, .007, .009)), .002)
    for u in (.80, .86): f.add(ring(EB.lerp(WR, u), .031, .0042, V((0, 0, 1)).rotation_difference(HD).to_matrix()), .002)                                                          # the band with her number
f.disp(lambda x, y, z: -.0030*rough(x, y, z, 1., SEED)-.0016*rough(x, y, z, 2.3, SEED+2)+.0062*sstep(.62, .80, rough(x*.5, y*.5, z*.42, .62, SEED+5))); af.disp(lambda x, y, z: -.0030*rough(x, y, z, 1., SEED)-.0016*rough(x, y, z, 2.3, SEED+2)+.0062*sstep(.62, .80, rough(x*.5, y*.5, z*.42, .62, SEED+5)))                      # clumps; places where the crust has fallen off
f.disp(lambda x, y, z: np.maximum(.004-z, 0)*4)
body = f.mesh('body', [(lambda P: P[:, 2] < .24, 800 if A_ else 900), (lambda P: P[:, 2] > .94, 2500), (None, 1700)]); arm = af.mesh('arm_l', 950)
# ---------------------------------------------------------------- hands, a little too stiff
hs, J, FR = hand(WR, HD, (0, -.5, 1), L=.184*(1 if A_ else .95), palm=.098*(1 if A_ else .95), width=.086 if A_ else .074, flen=(.40, .44, .41, .32), r=.0100 if A_ else .0082 if B_ else .0078, bony=.10 if A_ else .15 if B_ else .55, curl=9, splay=(5, 1, -3, -9), thick=1.05 if A_ else .9)
h = Field(WR+V((-.13, -.24, -.20)), WR+V((.13, .12, .13)), .0026); h.add(hs[-3:], .010); h.add([s for i, s in enumerate(hs[:-3]) if i % 2], .008); h.add([s for i, s in enumerate(hs[:-3]) if not i % 2], .003); e = WR-HD*.05; h.add(limb([(*WR, .027, .023), (*e, .030, .026)], side=(0, -.5, 1), n=3), .010)
h.disp(lambda x, y, z: -.0011*rough(x, y, z, 2.6, SEED)); hl = h.mesh('hand_l', 900)
# ---------------------------------------------------------------- head: a crust in plates, and what is inside it
hd = H.face(2500 if A_ else 2350, A_, None); NC = lambda x, y, z: -.0011*rough(x, y, z, 3.1, SEED)-.0005*rough(x, y, z, 7.3, SEED+3)
P = points(hd.o); N = normals_of(hd.o); d_ = np.array([NC(*p) for p in P])*np.where((np.abs(P[:, 0]) < .03) & (P[:, 1] < -.08), .5, 1.); P2 = P-N*d_[:, None]
if B_: run = sstep(.0105, .003, np.abs(np.abs(P[:, 0])-.031-.003*np.sin(P[:, 2]*160)))*sstep(-.085, -.075, P[:, 2])*sstep(.004, -.012, P[:, 2])*(P[:, 1] < -.055); P2 = P2+N*(.0030*run)[:, None]                       # the plaster ran out of her eyes
hd.o.data.vertices.foreach_set('co', P2.astype(F).ravel()); cull(hd.o, lambda c: c.z < -.147 or (c.z > .055 and c.y > -.02 and A_))
GR, DU, DK, HO = lin('86847E'), lin('B9B6AE'), lin('4C4A46'), lin('5E564B')
def plaster(P, N, soft=1.):
    x, y, z = P.T; n = rough(x, y, z, 1.4, SEED); c = np.repeat(GR[None], len(P), 0); c = blend(c, DU, .85*sstep(.15, .95, N[:, 2])+.22*sstep(.1, 1., n)); c = blend(c, DK, .60*sstep(.0, -.85, N[:, 2])+.30*sstep(.2, 1.1, -n)); return c
def body_c(P, N):
    x, y, z = P.T; c = plaster(P, N); hole = sstep(.62, .78, rough(x*.5, y*.5, z*.42, .62, SEED+5)); cloth = lin('4C5866') if A_ else lin('6E7680') if B_ else lin('6C7268'); c = blend(c, cloth, .78*hole)                  # where the crust is off, the cloth that was under it
    c = blend(c, HO, .45*sstep(.24, .02, z)); streak = sstep(.80, 1., np.sin(x*90+2*np.sin(z*9))*np.sin(y*80+1.5*np.sin(z*7)))*(N[:, 2] < .4); return blend(c, DK, .35*streak)
tintx(body, body_c); tintx(arm, body_c); tintx(hl, plaster); hr = mirrored(hl.o, 'hand_r'); arm_r = mirrored(arm.o, 'arm_r')
hdT = tree(hd.o); tintx(hd.o, lambda P, N: blend(plaster(P+7, N), DK, .55*np.exp(-(((np.abs(P[:, 0])-.031)/.017)**2+((P[:, 2]+.001)/.011)**2))*(P[:, 1] < -.05)))
SN = ['jaw', 'sh_chin', 'sh_brow_l', 'sh_brow_r', 'sh_eye_l', 'sh_eye_r', 'sh_nose', 'sh_cheek_l', 'sh_cheek_r', 'sh_lip', 'head']; SEEDS = np.array([(.030, .060), (-.026, .052), (.037, .004), (-.036, -.001), (.003, -.010), (.047, -.044), (-.045, -.040), (.004, -.054)])+np.random.RandomState(int(SEED*10)).uniform(-.005, .005, (8, 2))
def cell(C):
    x, y, z = C.T; j = .0030*np.sin(z*410+x*150)+.0022*np.sin(z*870-x*530); k = .0030*np.sin(x*390+z*120)+.0022*np.sin(x*910+z*330); ax = np.abs(x); mouth = np.where(ax < .0245, -.0640-.0012*(ax/.02)**2, -.0652+.34*(ax-.0245)+k*sstep(.0245, .034, ax))
    I = 2+np.argmin(np.stack([np.hypot(x+j-a, z+k-b) for a, b in SEEDS], 1), 1); front = (y+j*1.5 < -.034) & (z+k < .083); I = np.where(front, I, 10); jw = (z < mouth) & (y+j < -.006) & (z > -.128-.45*(y+.08)); I = np.where(jw, 0, I); I = np.where(jw & (np.hypot(x+.012+j, z+.104+k) < .021), 1, I); return I
base_pts = hd.o; plates = shards(hd.o, cell, SN, {'': .0062, 'head': 0})
core = Field((-.095, -.115, -.15), (.095, .115, .125), .0020); core.add(ell((0, .014, .038), (.0640, .0820, .0660))); core.add(ell((0, -.026, -.020), (.0500, .0470, .0720)), .02); core.cut(ell((0, -.070, -.074), (.030, .042, .024)), .010); core.add(ell((0, -.040, .030), (.050, .038, .034)), .02); core.cut(ell((.0310, -.0900, .0005), (.0150, .0135, .0110)), .008, both=True); core.add(limb([(0, .022, -.10, .042), (0, .030, -.15, .044)]), .02)
for s_ in (1, -1): core.add(ell((.0315*s_, -.0715, 0), (.0138,)*3), .004); al = H.almond(.0315, .0046, .0036, .0128, -.0010); core.cut(al if s_ > 0 else mir(al), .0008)                                      # a shrunken face in there, dark, with open eyes
core.disp(lambda x, y, z: -.0008*np.sin(z*620+3*np.sin(x*90))*(y < -.03))
core = core.mesh('core', [(lambda P: (P[:, 1] < -.050) & (np.abs(P[:, 0]) < .050) & (np.abs(P[:, 2]) < .018), 520), (None, 520)]).normals(); core.tint(lambda P, N: blend(np.repeat(lin('0E0C0B')[None], len(P), 0), lin('2A2420'), .8*np.exp(-(((np.abs(P[:, 0])-.031)/.020)**2+(P[:, 2]/.016)**2))*(P[:, 1] < -.05)), 'skin')
eyes = [H.eyeball(1, '7F8B90'), H.eyeball(-1, '7F8B90')]; [o.data.transform(Matrix.Translation((0, .0020, 0))) for o in eyes]; TE = []
for s, z0, n in ((1, -.0600, 8), (-1, -.0705, 8)):                                                            # teeth, seen when the jaw breaks away
    vs, fs = [], []
    for i in range(n): a = (i-(n-1)/2)*.17; c = V((.0245*math.sin(a)*1.05, -.0600-.0245*math.cos(a)+.003, z0)); w = .0021; t = V((math.cos(a), math.sin(a), 0)); u = V((-t.y, t.x, 0)); q0 = len(vs); L = .0085-.0012*(i % 2); vs += [tuple(c+t*w*gx+u*.0022*gy-V((0, 0, s*L*k-s*.001))*(1)) for k in (0, 1) for gx, gy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs += [(q0+a_, q0+(a_+1) % 4, q0+4+(a_+1) % 4, q0+4+a_) for a_ in range(4)]+[(q0+4, q0+5, q0+6, q0+7), (q0+3, q0+2, q0+1, q0)]
    o = outward(mesh('teeth', vs, fs, 'walker', False)); set_tint(o, np.repeat(lin('8F897A')[None], len(vs), 0), 'matte', True); TE.append(o)
# what sits on the head
top = []
if A_:
    k = Field((-.14, -.20, -.02), (.14, .17, .17), .0036); k.add(ell((0, .008, .042), (.0980, .1170, .1040))); k.cut(rbox((0, 0, -.02), (.3, .3, .058), .002), .002); k.cut(ell((0, .010, .030), (.0900, .1090, .0920)), .002); k.add(ring((0, .008, .042), .1000, .0062, (-3, 0, 0), 1., 1.17), .004); k.add(limb([(0, -.100, .046, .062, .0062), (0, -.126, .046, .050, .0050), (0, -.138, .045, .034, .0045)], side=(1, 0, 0)), .006)
    for x in (0, .030, -.030): k.add(limb([(x, -.088+abs(x)*.6, .092, .0062), (x, -.050, .1300-abs(x)*.30, .0068), (x, .010, .1460-abs(x)*.34, .0070), (x, .070, .1290-abs(x)*.30, .0068), (x, .108-abs(x)*.5, .085, .0060)], n=4), .004)
    k.cut(ell((.075, -.055, .125), (.030, .030, .022), (0, 40, 0)), .003); k.disp(lambda x, y, z: -.0011*rough(x, y, z, 2.2, SEED)); k = k.mesh('helmet', 1100); tintx(k, lambda P, N: blend(plaster(P+3, N), lin('A07A2C'), .75*sstep(.35, .7, rough(*(P*.8).T, .8, 2.2)))); k.o.data.transform(Matrix.Translation((0, .006, .012))@Matrix.Rotation(math.radians(-9), 4, 'X')); top.append((k.o, 'head'))
if not A_:
    k = Field((-.13, -.14, -.09), (.13, .20, .19), .0036); k.add(ell((0, .016, .044), (.0820, .1010, .0860)) if B_ else ell((0, .015, .042), (.0752, .0940, .0785))); k.cut(ell((0, -.092, -.012), (.0640, .070, .078)), .010); k.cut(rbox((0, -.05, -.10), (.2, .10, .075), .01), .01); k.disp(lambda x, y, z: .0016*B_*np.sin(np.arctan2(x, .04+np.abs(y-.02))*24+z*40)-.0010*rough(x, y, z, 2.2, SEED)); k = k.mesh('hair', 420); tintx(k, lambda P, N: blend(plaster(P+3, N), DK, np.full(len(P), .35))); top.append((k.o, 'head'))
if B_:
    k = Field((-.18, -.12, -.16), (.18, .21, .22), .0038); k.add(limb([(0, .066, .100, .070, .030), (0, .010, .128, .078, .034), (0, -.036, .140, .082, .020)], side=(1, 0, 0)), .006); k.add(limb([(-.092, -.020, .088, .034, .0052), (-.060, -.052, .124, .040, .0055), (0, -.066, .136, .044, .0055), (.060, -.052, .124, .040, .0055), (.092, -.020, .088, .034, .0052)], side=(0, .20, 1), n=5), .003)
    k.add(limb([(0, .040, .150, .070, .0085), (0, .098, .118, .086, .0085), (0, .134, .050, .098, .0085), (0, .146, -.040, .110, .0085), (0, .160, -.125, .122, .0080)], side=(1, 0, 0), n=5), .010)       # the veil, down to the shoulders
    for s in (1, -1): k.add(limb([(s*.080, .020, .118, .030, .0080), (s*.098, .070, .060, .042, .0085), (s*.108, .100, -.030, .046, .0085), (s*.118, .116, -.112, .044, .0080)], side=(0, 1, .35), n=4), .010)
    k.disp(lambda x, y, z: -.0036*np.sin(x*105+5*z)*sstep(.10, -.02, z)*(y > .03)*(.5+.5*np.sin(y*40)))
    k.disp(lambda x, y, z: -.0009*rough(x, y, z, 2.4, SEED)); k = k.mesh('cap', 1200); tintx(k, lambda P, N: blend(plaster(P+3, N), DU, np.full(len(P), .35))); top.append((k.o, 'head'))
if C_:
    BD = []
    def tight(z, tl, lift, w):
        """A loop round the head, taut: it follows the head where that bulges and bridges the hollows."""
        n = 72; q = []
        for j in range(n):
            a = 2*math.pi*j/n; d = V((math.sin(a), -math.cos(a), 0)); rr = []
            for dz in (-w*.8, 0, w*.8): zz = z+dz+math.tan(math.radians(tl))*.075*math.sin(a)+lift*(1-math.cos(a))*.5; h_ = hdT.ray_cast(V((0, .010, zz))+d*.3, -d); rr.append((V((h_[0].x, h_[0].y-.010, 0))).length if h_[0] else .03)
            q.append((zz, max(rr)))
        out = []
        for j in range(0, n+1, 3): a = 2*math.pi*j/n; r_ = max(q[(j+i) % n][1]*math.cos(2*math.pi*i/n) for i in range(-7, 8)); d = V((math.sin(a), -math.cos(a), 0)); out.append(V((0, .010, q[j % n][0]))+d*(r_+.0022))
        return out
    for i, (z, tl, lift, r_) in enumerate(((.002, 3, -.004, .0185), (.020, -9, .006, .013), (-.014, 10, .000, .0125), (.034, 14, .014, .012), (.040, -13, .020, .012))):
        vs = tight(z, tl, lift, r_); n = len(vs)-1; vs = [p+V((p.x, p.y-.010, 0)).normalized()*.0013*i for p in vs]
        v = []; fs = []
        for j, p in enumerate(vs):
            u = V((p.x, p.y-.010, 0)).normalized(); w = r_*(1+.10*math.sin(j*1.7+i))
            for (a, b) in ((-.0010, -1), (.0024, -.92), (.0036, 0), (.0024, .92), (-.0010, 1)): v.append(tuple(p+u*(a-.0115*max(0, b)*(i > 2)+.0008*math.sin(j*2.1+b*2+i))+V((0, 0, b*w))))
        fs = [(j*5+m, (j+1)*5+m, (j+1)*5+m+1, j*5+m+1) for j in range(n) for m in range(4)]; o = outward(mesh('band', v, fs, 'walker', True), (0, .01, z)); BD.append(o)
    k = Strands(); k.add([(.060, .055, .004), (.072, .078, -.020), (.070, .092, -.070), (.076, .088, -.125)], .010, .20, 4, tip=.5, side=(0, 1, 0)); k.add([(.052, .062, .002), (.058, .092, -.030), (.052, .108, -.085)], .009, .20, 4, tip=.5, side=(1, 0, 0)); o = k.mesh('ends'); BD.append(o); o = join(BD, 'bandage'); tintx(o, lambda P, N: blend(blend(plaster(P+3, N), DU, np.full(len(P), .30)), lin('4A3A30'), .55*np.exp(-(((np.abs(P[:, 0])-.031)/.012)**2+((P[:, 2]+.004)/.014)**2))*(P[:, 1] < 0))); band = o
for o in plates+[core.o]+eyes+TE+[t[0] for t in top]+([band] if C_ else []): o.data.transform(Matrix.Translation(E0))
# ---------------------------------------------------------------- skeleton
r = Rig(NAME+'_rig'); r.bone('root', None, (0, 0, 0), (0, .3, 0), False).bone('hips', 'root', (0, .010, .930), (0, .010, 1.03)).bone('spine', 'hips', (0, .010, 1.03), (0, .008, 1.17)).bone('chest', 'spine', (0, .008, 1.17), (0, .026, 1.41)).bone('neck', 'chest', (0, .026, 1.41), (0, .004, 1.515)).bone('head', 'neck', (0, .004, 1.515), (0, .004, 1.72))
r.bone('jaw', 'head', E0+V((0, -.004, -.034)), E0+V((0, -.080, -.104)))
for b, (x, z) in zip(SN[2:10], SEEDS): p = E0+V((x, -.078+abs(x)*.55, z)); r.bone(b, 'head', p, p+V((0, -.03, 0)), up=(0, 0, 1))
p = E0+V((-.012, -.078, -.104)); r.bone('sh_chin', 'jaw', p, p+V((0, -.03, 0)), up=(0, 0, 1)); NCH = 6
for s, m in (('l', 1), ('r', -1)): p = E0+V((.0315*m, -.0735, 0)); r.bone('eye_'+s, 'head', p, p+V((0, -.03, 0)), up=(0, 0, 1))
CH = [E0+V(v) for v in ((.02, -.02, .03), (-.02, -.02, .02), (.0, -.01, .05), (.03, .0, .0), (-.03, .0, .03), (0, .02, .02))]
for i, p in enumerate(CH): r.bone(f'chip{i}', 'root', p, p+V((0, -.03, 0)), up=(0, 0, 1))
if C_: p = E0+V((0, -.085, .004)); r.bone('band', 'head', p, p+V((0, -.03, 0)), up=(0, 0, 1))
for s, m in (('l', V), ('r', mx)):
    r.bone('thigh_'+s, 'hips', m(HIP), m(KNEE), up=(0, -1, 0)).bone('shin_'+s, 'thigh_'+s, m(KNEE), m(ANK), up=(0, -1, 0)).bone('foot_'+s, 'shin_'+s, m(ANK), m(BALL), up=(0, 0, 1)).bone('toe_'+s, 'foot_'+s, m(BALL), m(TOE), up=(0, 0, 1))
    r.bone('clavicle_'+s, 'chest', m((.03, .02, 1.39)), m(SH)).bone('upperarm_'+s, 'clavicle_'+s, m(SH), m(EB), up=(0, -1, 0)).bone('forearm_'+s, 'upperarm_'+s, m(EB), m(WR), up=(0, -1, 0)); hand_bones(r, J, WR, FR, s, 'forearm_'+s, s == 'r')
r.build(); r.heel = .070; r.HF = FR; r.elbow = V((.3, 1, -.55))
LEG = ['thigh_l', 'shin_l', 'foot_l', 'toe_l', 'thigh_r', 'shin_r', 'foot_r', 'toe_r']; BB = ['hips', 'spine', 'chest', 'neck', 'clavicle_l', 'clavicle_r']
def skirt(names, A, P):
    """Below the hips a skirt goes with both legs by where it lies; the calves inside it follow the shins."""
    if A_: return names, A
    x, y, z = P.T; edge = np.interp(z, (.40, .75, 1.0), (.245, .215, .15) if B_ else (.172, .160, .135)); rr = np.hypot(x, (y-.012)*(1.12 if B_ else 1.28)); out = sstep(.80, .90, rr/edge)*(z > (.435 if B_ else .468))*(z < 1.02) if True else 0; B = A*(1-out)[:, None]; hip = sstep(.55, 1.0, z)*.55+.25; l = sstep(-.10, .10, x)
    for b, w in (('hips', hip), ('thigh_l', (1-hip)*l), ('thigh_r', (1-hip)*(1-l))): B[:, names.index(b)] += out*w
    return names, B
body.bind(r, BB+LEG, it=14, rad={'chest': .075, 'spine': .07, 'hips': .09, 'clavicle_l': .02, 'clavicle_r': .02}, post=skirt)
arm.bind(r, ['clavicle_l', 'upperarm_l', 'forearm_l'], it=10)
hl.bind(r, ['forearm_l', 'hand_l']+[x+str(k)+'_l' for x in FING+('thumb',) for k in (1, 2, 3)], it=8)
for a_, b_ in ((hl.o, hr), (arm.o, arm_r)):
    b_.vertex_groups.clear(); W = {}
    for i, w in enumerate(bone_weights(a_)):
        for b, x in w.items(): W.setdefault(b[:-2]+'_r', np.zeros(len(b_.data.vertices)))[i] = x
    groups(b_, W)
stick = lambda o, b: groups(o, {b: 1.})
def neck_w(o):
    Q = points(o)-np.array(E0); k = sstep(-.105, -.140, Q[:, 2])*sstep(-.075, -.045, Q[:, 1]); o.vertex_groups.clear(); groups(o, {'head': 1-k, 'neck': k})
for o in plates:
    if o.name.startswith('plate_head'): neck_w(o)
neck_w(core.o)
for o, b in list(zip(eyes, ('eye_l', 'eye_r')))+list(zip(TE, ('head', 'jaw')))+top: stick(o, b)
if C_: stick(band, 'band')
chips = []; rnd = np.random.RandomState(int(SEED*7))
for i, p in enumerate(CH):
    n = 5; s = rnd.uniform(.008, .017); a0 = rnd.uniform(0, 6); q = [p+V((s*rnd.uniform(.6, 1.2)*math.cos(a0+2*math.pi*j/n), h_, s*rnd.uniform(.6, 1.2)*math.sin(a0+2*math.pi*j/n))) for h_ in (-.0028, .0028) for j in range(n)]; o = outward(mesh(f'chip{i}', q, [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)]+[tuple(range(n)), tuple(range(n, 2*n))], 'walker', False)); tintx(o, np.repeat(GR[None], 2*n, 0)); stick(o, f'chip{i}'); chips.append(o)
# ---------------------------------------------------------------- cracks
ck = Cracks([body.o, arm.o, arm_r], int(SEED*3)); Zz = V((0, 0, 1))
for s in (1, -1):
    for a in np.linspace(0, 5.2, 5): e = V((EB.x*s, EB.y, EB.z))+V((math.cos(a), math.sin(a), .1))*.05; ck.add(e, V((0, 0, 1)).cross(V((math.cos(a), math.sin(a), 0))), .10, .0020)   # round the elbows
    if A_ or C_:
        for a in np.linspace(.4, 5.4, 4): ck.add(V((KNEE.x*s, KNEE.y, KNEE.z+.02*math.sin(a*3)))+V((math.cos(a), math.sin(a), 0))*.07, V((-math.sin(a), math.cos(a), .2)), .12, .0022)
    ck.add((SH.x*s*.9, -.06, 1.42), (s*.3, 0, -1), .22, .0026); ck.add((s*.05, -.08, 1.44), (s*.5, 0, -1), .20, .0024)
for a in np.linspace(.2, 6.0, 6): ck.add((.17*math.cos(a), .13*math.sin(a), 1.05), (-math.sin(a), math.cos(a), .15), .16, .0022)
ck.scatter(34, (.08, .28), (.0012, .0026), along=lambda p: (rnd.normal(0, .5), rnd.normal(0, .5), rnd.choice((-1, 1)))); cb = ck.mesh('cracks')
bpy.context.view_layer.update(); kp = [o for o in plates]; ch_ = Cracks(kp+[t[0] for t in top], int(SEED*5)); Fp = lambda x, z: E0+V((x, -.10, z))
for x, z, dx, dz, L in ((-.045, .075, .6, -1, .06), (.050, .070, -.5, -1, .05), (.030, .012, .3, -1, .05), (-.034, .010, -.2, -1, .06), (.010, -.050, -.2, -1, .04), (-.030, -.072, .4, -1, .05), (.036, -.080, -.4, -1, .04), (0, .070, .1, -1, .05), (.055, -.020, .2, -1, .06), (-.058, -.030, 0, -1, .06)): ch_.add(Fp(x, z), (dx, 0, dz), L, .0011, .0075, .5, .3, .0007)
if top: ch_.scatter(9, (.06, .16), (.0012, .0022), ok=lambda p: p[2] > E0.z+.06)
hl_ = Cracks([hl.o], 5); hl_.scatter(8, (.03, .07), (.0007, .0012), step=.007, off=.0006); hr_ = Cracks([hr], 9); hr_.scatter(8, (.03, .07), (.0007, .0012), step=.007, off=.0006)
CR = [cb, ch_.mesh('cracks_head'), hl_.mesh('cracks_l'), hr_.mesh('cracks_r')]
for o in [body.o, arm.o, arm_r, hl.o, hr, core.o]+plates+eyes+TE+[t[0] for t in top]+([band] if C_ else [])+chips+CR: r.attach(o)
FC = E0+V((0, -.085, -.02)); e_ = marker('at_face', FC, parent=r.o); e_.parent_type = 'BONE'; e_.parent_bone = 'head'; bpy.context.view_layer.update(); e_.matrix_world = Matrix.Translation(FC); bpy.context.view_layer.update()
# ---------------------------------------------------------------- poses
def feet(p, l=(0, 0, 0, 0), r_=(0, 0, 0, 0)):
    """(x, y, z, pitch) for each foot."""
    for s, m, v in (('l', 1, l), ('r', -1, r_)): plant(p, s, x=v[0]*m, y=v[1], z=v[2], pitch=v[3], toe=0 if v[3] <= 0 else None, yaw=m*(5 if s == 'l' else 9))
def face(p, jaw=0., open_=0., eye=0., look=(0, 0), sh=0.):
    """open_: how far the plates have come off; eye: how far those before the eyes are gone."""
    p.r('jaw', x=jaw)
    for i, (b, (x, z)) in enumerate(zip(SN[2:10], SEEDS)):
        e = eye*.74 if 'eye' in b else open_*(.22 if 'brow' in b else .50); d = V((x*1.1, 0, z*.8)); d.y = -.55*(.05); k = .9 if 'nose' in b else 1.2 if 'eye' in b else 1.
        p.move(b, x=(d.x*.34*e+.0004*sh*math.sin(i*3))*k, y=-(.010+.010*('eye' in b))*e, z=(d.z*.30+(.006 if 'brow' in b else .013 if 'eye' in b else -.006))*e*k+.0006*sh*math.sin(i*5)); s = 1 if x > 0 else -1; p.r(b, x=(34 if 'eye' in b else 9*math.sin(i*2.1))*e*(1 if 'eye' in b else 1), y=(9*math.sin(i*1.7+1)-(s*16 if 'eye' in b else 0))*e, z=s*(26 if 'cheek' in b or 'brow' in b else 30 if 'eye' in b else 6)*e)
    p.move('sh_chin', x=-.004*open_, y=-.008*open_, z=-.010*open_).r('sh_chin', x=-16*open_, y=12*open_)
    for s in 'lr': p.r('eye_'+s, x=look[1], z=look[0])
    if C_: p.move('band', y=-.006*open_, z=.034*open_).r('band', x=-13*open_, y=7*open_)
    return p
def grip(p, s, c=20, sp=0., th=None, w=0.): fingers(p, s, c, sp, th, 1.2, .8, wave=lambda i: w*math.sin(i*2.3+(0 if s == 'l' else 2)))
def chipsrest(p): return p
def p0():
    """Standing, the face in both hands."""
    p = Pose(r); b = dict(a=(5, 6, 6, 10, 12), b=(2, 3, 6, 12, 16), c=(9, 11, 9, 6, 6))[K]; p.move('hips', y=.02 if not C_ else .035, z=-.012-.02*C_).r('hips', x=b[0]).r('spine', x=b[1]).r('chest', x=b[2], y=2*C_).r('neck', x=b[3]).r('head', x=b[4], y=dict(a=0, b=-7, c=9)[K]); feet(p, (0, .02, 0, 0), (-.01, -.02, 0, 0)); H3, _ = p.X('head'); w = lambda v: p.at('head', E0+V(v))
    for s, m in (('l', 1), ('r', -1)): p.r('clavicle_'+s, z=-m*8, y=-m*6)
    for s, m in (('l', 1), ('r', -1)): p.hand_to(s, w((m*.058, -.122-.012*(s == 'r'), -.120)), (m*.55, -.5, -1), H3@V((-m*.24, .13, 1)), H3@V((-m*.16, 1, -.10))); grip(p, s, 9, -1.5, 14, 3)
    return face(p)
def p1():
    """One step has been made; the head is up."""
    p = Pose(r); p.move('hips', y=-.07, z=-.045).r('hips', x=3, z=-6, y=2*C_).r('spine', x=2+4*C_, z=3).r('chest', x=2+5*C_, z=5).r('neck', x=1).r('head', x=-6-8*C_, y=dict(a=3, b=-4, c=12)[K]); feet(p, (.01, -.24, 0, 0), (0, .14, .0, -26))
    for s, m, t in (('l', 1, 1), ('r', -1, -1)): p.r('clavicle_'+s, z=-m*2); p.hand_to(s, (m*(.200+.02*A_), -.20-.05*t*m, 1.06+(.13 if s == 'r' else .0)), (m*.6, 1, -.4), (-m*.10, -1, -.15+.7*(s == 'r')), (-m, .1, -.55*(s == 'l')+.2)); grip(p, s, 20, 2, 12, 6)
    return face(p)
def p2():
    """The arms come up."""
    p = Pose(r); p.move('hips', y=-.06, z=-.030).r('hips', x=6, z=5).r('spine', x=4+4*C_, z=-2).r('chest', x=4+4*C_, z=-4).r('neck', x=-2).r('head', x=-10-6*C_, y=dict(a=-5, b=6, c=-12)[K]); feet(p, (0, .10, 0, -14), (.01, -.20, 0, 0))
    for s, m in (('l', 1), ('r', -1)): p.r('clavicle_'+s, z=-m*8); p.hand_to(s, (m*(.215 if s == 'l' else .17), -.42-.05*(s == 'r'), 1.20+.10*(s == 'r')-.10*C_*(s == 'l')), (m*1, .6, -.5), (-m*.10, -1, .22), (-m*.45, -.1, -1)); grip(p, s, 15, 4, 10, 6)
    return face(p, 2)
def p3():
    """Both arms out, the mouth open."""
    p = Pose(r); p.move('hips', y=-.09, z=-.035).r('hips', x=6, z=-3).r('spine', x=5+3*C_).r('chest', x=5+3*C_, z=3).r('neck', x=-6).r('head', x=-23-6*C_, y=dict(a=4, b=-9, c=14)[K]); feet(p, (.01, -.26, 0, 0), (0, .16, 0, -28))
    for s, m in (('l', 1), ('r', -1)): p.r('clavicle_'+s, z=-m*14, y=-m*4); p.hand_to(s, (m*(.155+.02*A_), -.50+.05*(s == 'r'), 1.40+.05*(s == 'l')-.05*C_*(s == 'r')), (m*1, .5, -.8), (-m*.05, -1, .32), (-m*.55, -.25, -1)); grip(p, s, 24, 6, 14, 7)
    return face(p, 15, .10, 0)
def p4(u=.9, sh=0.):
    """Face to face with her, the hands at her throat."""
    p = Pose(r); j = dict(a=0, b=-6, c=9)[K]; p.r('hips', x=8, z=-2).r('spine', x=5).r('chest', x=5+.5*sh, z=2).r('neck', x=-4).r('head', x=-25+.7*sh, y=j+.9*sh*math.sin(u*70)); p.T['hips'] = V((0, 0, 0)); d = (EYE_+V((0, .262, -.030)))-p.at('head', FC); d.z = min(-.02, max(-.09, d.z)); p.T['hips'] = d; feet(p, (.01, d.y-.12, 0, 0), (0, d.y+.24, 0, -30))
    for s, m in (('l', 1), ('r', -1)): p.r('clavicle_'+s, z=-m*10, y=-m*4); p.hand_to(s, EYE_+V((m*.112, .190+(.02 if s == 'l' else 0), -.182-(.014 if s == 'r' else 0))), (m*1, .35, -.75), (-m*.20, -1, .30), (-m*.85, -.35, -.30)); grip(p, s, 26, 4, 24, 5)
    return face(p, 30+1.5*sh, 1., 1., (0, -3), sh)
def fall(p, u):
    for i, c in enumerate(CH):                                                                                 # crumbs of the crust fall to the floor
        t = u-.24-.055*i; b = f'chip{i}'
        if t <= 0: p.T[b] = p.at('head', c)-c; continue
        h0 = p.at('head', E0+V((.05*math.sin(i*2.4), -.095, -.02+.06*math.cos(i*1.9)))); z = max(.006, h0.z+.25*t-4.9*t*t); q = V((h0.x+.35*math.sin(i*2.4)*t, h0.y-.20*t, z)); p.T[b] = q-c; p.r(b, x=(500+90*i)*t if z > .006 else 90, y=300*t if z > .006 else 20*i)
    return p
P3, P4 = p3(), p4()
def take(u):
    """A jolt, a grinding stop, then all at once: the plates burst, the jaw drops, the eyes find her."""
    a = keys([(0, 0), (.10, .16), (.20, .19), (.46, .97), (.9, 1)], u); sh = math.sin(u*113)*ease((u-.38)/.1); p = P3.mix(p4(u, sh), a); rise = math.sin(math.pi*min(1, max(0, (u-.16)/.40))); [p.r('upperarm_'+s, x=-3*rise) for s in 'lr']; e = ease((u-.30)/.22); o = keys([(0, .10), (.14, .22), (.26, .26), (.52, .92), (.9, 1.)], u); [p.Q.pop(b, None) for b in SN[:-1]+['band']]; face(p, keys([(0, 15), (.16, 11), (.30, 13), (.50, 33), (.9, 30)], u)+1.2*sh, o, e, (9*math.sin(u*31)*(u < .52)*e, -3), sh); return fall(p, u)
for n, fn in (('p0', p0), ('p1', p1), ('p2', p2), ('p3', p3)): q = fall(fn(), 0); r.action(n, [q, q])
q = take(.9); r.action('p4', [q, q]); r.action('take', [take(i/30) for i in range(28)]); r.rest()
c_ = (0, 0, .90); shots = [('p0', (.9, -3.0, 1.35), c_, 'p0', 0, 50), ('p3', (1.6, -2.6, 1.4), c_, 'p3', 0, 50), ('back', (-1.2, 2.9, 1.5), c_, 'p1', 0, 50)]
single(r, NAME); finish(NAME, budget=20000, samples=32, look=c_, dist=3.3, clips=True, shots=shots, views=())
