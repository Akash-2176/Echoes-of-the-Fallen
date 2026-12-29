import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _kit import *; import _walkerhead as WH
# The Walker. A starved, frozen, almost human thing, 2.6 m when it stands up straight, which it never does.
# Sculpted upright with the arms away from the body, then hunched by the rig. Torn skin hangs on its own bones and always falls with gravity.
reset(); bpy.context.scene.render.fps = 30; bpy.context.scene.render.fps_base = 1   # clips are written for 30 frames a second
# ------------------------------------------------------------------ noise
_rs = np.random.RandomState(11); _LAT = _rs.rand(32, 32, 32).astype(F)
def noise(x, y, z, f=1., o=0.):
    """Value noise, about -1..1."""
    a = [np.asarray(q)*f+o+i*7.3 for i, q in enumerate((x, y, z))]; i0 = [np.floor(q).astype(int) for q in a]; t = [q-i for q, i in zip(a, i0)]; t = [q*q*(3-2*q) for q in t]; r = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): r = r+_LAT[(i0[0]+i) % 32, (i0[1]+j) % 32, (i0[2]+k) % 32]*(t[0] if i else 1-t[0])*(t[1] if j else 1-t[1])*(t[2] if k else 1-t[2])
    return r*2-1
# ------------------------------------------------------------------ joints (left = +X, front = -Y)
HU = .0                                                                   # neck stretched by this much
HIP = V((.092, .012, 1.385)); KNEE = V((.106, -.016, .752)); ANK = V((.110, .034, .108)); BALL = V((.118, -.165, .03)); TOE = V((.120, -.275, .022))
SH = V((.240, .022, 2.095)); ELB = V((.392, .034, 1.618)); WR = V((.538, -.040, 1.080)); HD = (WR-ELB).normalized()
f = Field((0, -.42, -.02), (.80, .27, 2.74), .0042)
def tr(sh, v): g, lo, hi = sh; v = np.array(v, float); return (lambda x, y, z: g(x-v[0], y-v[1], z-v[2])), lo+v, hi+v
# ------------------------------------------------------------------ trunk: deep rib barrel over nothing
f.add(limb([(0, .015, 1.36, .066, .046), (0, .012, 1.45, .104, .058), (0, .004, 1.53, .086, .052), (0, .004, 1.62, .064, .048), (0, .002, 1.69, .098, .084), (0, .002, 1.76, .138, .118),
            (0, .010, 1.87, .156, .134), (0, .024, 1.98, .146, .122), (0, .042, 2.08, .108, .086), (0, .058, 2.165, .052, .048)], n=5))
f.cut(ell((0, -.150, 1.610), (.120, .098, .100)), .035)                     # belly sucked up under the ribs
f.cut(limb([(.0, -.120, 1.780, .016), (.040, -.112, 1.725, .020), (.090, -.070, 1.668, .020)]), .020)
f.cut(ell((.112, .02, 1.600), (.032, .08, .055)), .030)
f.add(limb([(.050, -.056, 1.478, .012), (.092, -.044, 1.515, .015), (.122, -.004, 1.535, .016), (.108, .046, 1.525, .014), (.050, .064, 1.480, .016)]), .022)   # crest of the hip bone
f.cut(ell((.066, -.066, 1.440), (.036, .024, .040)), .025); f.cut(ell((.085, .080, 1.440), (.030, .026, .050)), .03)
RIB = .0400
def rib_phase(x, y, z): return (z-.34*(y-.03)-.10*np.abs(x)-1.70)/RIB
def rib_mask(x, y, z): s = z-.34*(y-.03)-.10*np.abs(x); return sstep(1.655, 1.70, s)*(1-sstep(2.02, 2.10, s))*sstep(.014, .045, np.abs(x))
f.disp(lambda x, y, z: (.0125*(.5+.5*np.cos(2*np.pi*rib_phase(x, y, z)))**1.2-.0035)*rib_mask(x, y, z), (0, -.17, 1.60), (.20, .18, 2.14))
f.cut(limb([(.004, -.108, 1.84, .004), (.004, -.084, 2.04, .004)]), .014)
f.add(limb([(.012, -.056, 2.108, .0135), (.090, -.062, 2.132, .0110), (.175, -.028, 2.156, .0120), (.236, .018, 2.150, .0190)]), .014)          # collar bone, standing free
f.cut(ell((.085, -.040, 2.172), (.055, .024, .022)), .020); f.cut(ell((.140, -.095, 2.090), (.060, .026, .026)), .026)
f.add(limb([(.026, .050, 2.250, .020), (.10, .064, 2.180, .022), (.205, .042, 2.150, .022)]), .030)                                              # what is left of the shoulder muscle
f.add(limb([(.040, -.030, 2.06, .022, .040), (.150, -.030, 2.090, .017, .030), (.226, .004, 2.095, .026, .034)], side=(0, 1, 0)), .024)          # chest strap to the arm
f.add(limb([(.060, .080, 2.05, .024, .045), (.150, .070, 2.080, .020, .036), (.224, .036, 2.095, .028, .034)], side=(0, 1, 0)), .024)
f.add(limb([(.110, .02, 2.10, .034, .030), (.20, .022, 2.115, .030, .026)], side=(0, 1, 0)), .030)
# shoulder blades like folded wings
B1, B2, B3, B4 = (.060, .112, 2.100), (.092, .158, 1.900), (.178, .098, 1.985), (.222, .052, 2.135)
f.add(limb([(*B1, .010), (.066, .146, 2.00, .010), (*B2, .0125)]), .012); f.add(limb([(*B2, .0125), (.142, .136, 1.93, .009), (*B3, .009), (.214, .060, 2.07, .010)]), .012)
f.add(limb([(*B1, .010), (.120, .130, 2.120, .0125), (.182, .098, 2.140, .013), (*B4, .017)]), .012)
f.add(ell((.112, .118, 2.010), (.055, .011, .085), (16, 0, 24)), .014)
f.cut(limb([(.022, .120, 1.52, .010), (.026, .140, 1.75, .012), (.030, .168, 1.92, .013), (.032, .155, 2.06, .010)]), .022)                      # gutter beside the spine
_sp = spline([(0, .058, 1.40), (0, .056, 1.60), (0, .092, 1.73), (0, .150, 1.88), (0, .152, 2.00), (0, .126, 2.11), (0, .082, 2.22), (0, .044, 2.32)], 14)
for i in range(21):                                                         # spine ridge
    z = 1.44+i*.0425; k = np.abs(_sp[:, 2]-z).argmin(); big = 1+.55*math.exp(-((z-2.10)/.09)**2); f.add(ell((0, _sp[k, 1]+.004*big, z), (.0085*big, .0200*big, .0125), (-18, 0, 0)), .009)
# ------------------------------------------------------------------ neck
WH.neck(f); NECK = f.copy(); NECK.D = f.D.copy()                                    # the head is sculpted finer, on its own grid, in _walkerhead.py
# ------------------------------------------------------------------ arm
lp = lambda a, b, t, r, q=None, o=(0, 0, 0): (*(a.lerp(b, t)+V(o)), r, q or r)
f.add(limb([lp(SH, ELB, -.03, .036, .042), lp(SH, ELB, .12, .031, .038), lp(SH, ELB, .30, .0215, .026), lp(SH, ELB, .52, .0220, .029, (0, -.004, 0)), lp(SH, ELB, .74, .0170, .021), lp(SH, ELB, .92, .0235, .021), lp(SH, ELB, 1., .031, .025)]), .024)
f.add(limb([lp(SH, ELB, .20, .0065, None, (0, .022, 0)), lp(SH, ELB, .60, .0075, None, (0, .022, 0)), lp(SH, ELB, .98, .0090, None, (.004, .024, 0))]), .010)
f.add(ell(ELB+V((.012, .026, .006)), (.013, .020, .024)), .010); f.add(ell(ELB+V((-.027, -.002, .012)), (.010, .013, .014)), .010)              # elbow points
f.add(limb([lp(ELB, WR, 0, .024, .022), lp(ELB, WR, .10, .026, .030), lp(ELB, WR, .24, .0225, .029), lp(ELB, WR, .45, .0125, .022), lp(ELB, WR, .75, .0095, .020), lp(ELB, WR, .95, .0135, .023), lp(ELB, WR, 1.0, .0135, .022)]), .018)
f.add(limb([lp(ELB, WR, .05, .0095, None, (.006, .018, 0)), lp(ELB, WR, .5, .0085, None, (.004, .021, 0)), lp(ELB, WR, .93, .0100, None, (.004, .020, 0))]), .007)   # the two forearm bones, a gutter between
f.add(limb([lp(ELB, WR, .20, .0090, None, (-.004, -.020, 0)), lp(ELB, WR, .6, .0080, None, (-.002, -.017, 0)), lp(ELB, WR, .97, .0090, None, (0, -.016, 0))]), .007)
f.add(ell(WR+V((.012, .020, .022)), (.0100, .0110, .0140)), .008)
hs, J, HF = hand(WR, HD+V((0, -.05, 0)), (0, -1, -.1), L=.350, palm=.138, width=.120, flen=(.55, .62, .57, .45), r=.0070, bony=1.5, curl=10, splay=(-10, -3, 5, 14), thick=.62, tipr=.50, thumb=(.60,))
f.add(hs[-3:], .010); f.add([q for i, q in enumerate(hs[:-3]) if i % 2], .006); f.add([q for i, q in enumerate(hs[:-3]) if not i % 2], .0032)
for x in FING: f.add(ell(J[x][0]-HF[2]*.006, (.0095, .0095, .0110)), .006)
# ------------------------------------------------------------------ leg and foot
f.add(limb([(*(HIP+V((.006, .0, .03))), .050, .056), (.106, .006, 1.25, .042, .052), (.110, -.004, 1.08, .031, .042), (.108, -.010, .92, .024, .032), (.106, -.012, .83, .0245, .030),
            (.106, -.014, .755, .036, .038), (.106, -.006, .68, .0245, .029), (.108, .006, .57, .0215, .031), (.109, .016, .43, .0165, .024), (.110, .026, .27, .0135, .018), (.110, .034, .14, .018, .023), (.110, .034, .10, .021, .026)]), .034)
f.add(limb([(.116, -.050, 1.30, .009), (.128, -.046, 1.10, .011), (.112, -.040, .90, .0095), (.106, -.046, .81, .0085)]), .012); f.add(limb([(.074, .050, 1.28, .010), (.084, .036, 1.02, .010), (.082, .030, .84, .0075), (.084, .020, .70, .0075)]), .012)   # thigh cords, hamstring
f.add(limb([(.136, .034, 1.10, .0085), (.134, .032, .84, .0075), (.130, .012, .70, .0080)]), .010)
f.add(ell((.148, .012, 1.385), (.018, .030, .042)), .022); f.add(ell((.105, -.056, .765), (.021, .012, .027)), .009)                               # hip knob, knee cap
f.add(ell((.139, -.010, .745), (.012, .022, .022)), .012); f.add(ell((.074, -.010, .742), (.012, .022, .022)), .012); f.add(ell((.106, -.046, .690), (.011, .009, .014)), .008)
f.add(limb([(.105, -.040, .69, .0085), (.106, -.030, .60, .0065), (.108, -.012, .42, .0060), (.108, .010, .20, .0062)]), .008)                      # shin blade
f.add(ell((.133, .036, .108), (.011, .013, .016)), .008); f.add(ell((.087, .030, .116), (.011, .013, .016)), .008)
f.add(limb([(.110, .044, .27, .007, .010), (.110, .062, .18, .0065, .010), (.110, .074, .11, .0080, .011), (.110, .082, .045, .020, .024)]), .014)
f.add(limb([(.110, .066, .034, .026, .031), (.110, .020, .052, .026, .040), (.113, -.06, .046, .033, .030), (.117, -.140, .029, .045, .022), (.118, -.172, .023, .046, .018)], n=4), .022)
f.cut(ell((.078, -.045, .004), (.026, .055, .018)), .014)
for i, (x, l, r_) in enumerate([(.084, .118, .0125), (.104, .130, .0098), (.121, .118, .0094), (.137, .102, .0090), (.152, .084, .0088)]):
    y0 = -.158+.010*i; f.add(limb([(x*.6+.0475, y0+.05, .040, r_*.75), (x*.6+.0475, y0, .028, r_*1.0), (x+.002*i, y0-l*.40, .034, r_*1.20), (x+.003*i, y0-l*.72, .022, r_*.80), (x+.003*i, y0-l, .010, r_*.62)], n=3), .007)
# ------------------------------------------------------------------ surface: skin dried into cords along the bones
def cords(a, b, n, amp, tw=1.2, rad=.11, t0=.06, t1=.94):
    a, b = V(a), V(b); d = np.array(b-a); L2 = float(d@d); e1 = np.array((1., 0, 0)); u = d/math.sqrt(L2); e1 = e1-u*(e1@u); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); r0 = np.array(a)
    def fn(x, y, z):
        px, py, pz = x-r0[0], y-r0[1], z-r0[2]; t = (px*d[0]+py*d[1]+pz*d[2])/L2; A = px*e1[0]+py*e1[1]+pz*e1[2]; B = px*e2[0]+py*e2[1]+pz*e2[2]; q = np.sqrt(A*A+B*B); th = np.arctan2(B, A)
        w = np.sin(th*n+tw*6*t+1.6*np.sin(t*9+n)); return -amp*(np.abs(w)**.7*np.sign(w))*sstep(t0, t0+.08, t)*(1-sstep(t1-.08, t1, t))*(1-sstep(rad*.7, rad, q))
    lo = np.minimum(np.array(a), np.array(b))-rad; hi = np.maximum(np.array(a), np.array(b))+rad; f.disp(fn, lo, hi)
cords(SH, ELB, 4, .0024, 1.6, .065); cords(ELB, WR, 5, .0020, 1.9, .055); cords(HIP, KNEE, 5, .0032, 1.3, .085, .12); cords(KNEE, ANK, 4, .0022, 1.2, .065, .10, .9)
f.disp(lambda x, y, z: np.maximum(-z, 0)*3, (0, -.4, -.03), (.25, .2, .012))
f.mirror()
def rough(x, y, z):                                                         # after mirroring, so that the two sides differ
    n1 = noise(x, y, z*.45, 26); n2 = noise(x, y, z*.6, 60, 3.1); trunk = sstep(1.30, 1.45, z)*(1-sstep(2.20, 2.32, z)); return (.0028*n1+.0012*n2)*(.35+.65*trunk)
for z0 in np.arange(0, 2.7, .3): f.disp(rough, (-.80, -.42, z0), (.80, .27, min(z0+.3-f.v, 2.72)))
f.disp(lambda x, y, z: .0045*sstep(WH.Z0, WH.Z0+.012, z)+np.maximum(z-WH.Z0-.026, 0)*4, (-.80, -.42, WH.Z0-.01), (.80, .27, 2.72))    # inside the head mesh the body goes on a little way, thinner
hand_m = lambda P: (np.abs(P[:, 0]) > .455) & (P[:, 2] < 1.13)
body = f.mesh('walker', [(hand_m, 4400), (lambda P: P[:, 2] < .14, 1100), (lambda P: (P[:, 2] > 2.09) & (np.abs(P[:, 0]) < .095), 800), (lambda P: (P[:, 2] > 1.38) & (np.abs(P[:, 0]) < .28), 4500), (None, 3300)]).normals()
hd = WH.head(NECK, rough)
# ------------------------------------------------------------------ skeleton
r = Rig('walker_rig')
r.bone('root', None, (0, 0, 0), (0, .3, 0), False)
r.bone('hips', 'root', (0, .012, 1.44), (0, .006, 1.56)).bone('spine1', 'hips', (0, .006, 1.56), (0, .010, 1.70)).bone('spine2', 'spine1', (0, .010, 1.70), (0, .030, 1.90)).bone('chest', 'spine2', (0, .030, 1.90), (0, .056, 2.14))
r.bone('neck1', 'chest', (0, .056, 2.14), (0, .032, 2.27)).bone('neck2', 'neck1', (0, .032, 2.27), (0, -.026, 2.375+HU)).bone('head', 'neck2', (0, -.026, 2.375+HU), (0, -.036, 2.62+HU))
for s, m in (('l', 1), ('r', -1)):
    q = lambda p: V((p[0]*m, p[1], p[2]))
    r.bone('clavicle_'+s, 'chest', q((.03, .02, 2.12)), q(SH)).bone('upperarm_'+s, 'clavicle_'+s, q(SH), q(ELB), up=(0, -1, 0)).bone('forearm_'+s, 'upperarm_'+s, q(ELB), q(WR), up=(0, -1, 0))
    hand_bones(r, J, WR, HF, s, 'forearm_'+s, m < 0)
    r.bone('thigh_'+s, 'hips', q(HIP), q(KNEE), up=(0, -1, 0)).bone('shin_'+s, 'thigh_'+s, q(KNEE), q(ANK), up=(0, -1, 0)).bone('foot_'+s, 'shin_'+s, q(ANK), q(BALL), up=(0, 0, 1)).bone('toe_'+s, 'foot_'+s, q(BALL), q(TOE), up=(0, 0, 1))
BODY = list(r.order)[1:]
WH.bones(r); r.bone('belly', 'spine1', (0, -.060, 1.620), (0, -.090, 1.620)).bone('breast', 'chest', (0, -.075, 1.985), (0, -.105, 1.985))
for s, m in (('l', 1), ('r', -1)): r.bone('rib_'+s, 'spine2', (m*.105, -.010, 1.810), (m*.135, -.020, 1.810)).bone('scap_'+s, 'chest', (m*.190, .075, 2.120), (m*.100, .130, 1.960))
# ------------------------------------------------------------------ torn skin: every strip hangs from its own bone
FL = []
def flap(parent, root, L, W, u, n=2, bulge=(0, 0), seed=0):
    """root: point just under the skin; u: direction of the strip's width; n strips side by side."""
    b = f'flap{len(FL)}'; R_ = V(root); r.bone(b, parent, R_, R_+V((0, 0, -L*.8)), up=(0, -1, 0)); FL.append((b, parent, R_, L, W, V(u).normalized(), n, bulge, seed+len(FL)*5+1))
def sided(parent, p, L, W, u, n=2, bulge=(0, 0), both=True, jit=.12):
    for s, m in (('l', 1), ('r', -1)):
        k = 1+(_rs.rand()-.5)*2*jit*2; flap(parent+('_'+s if parent in ('forearm', 'upperarm', 'clavicle', 'thigh', 'shin') else ''), (p[0]*m, p[1], p[2]+(_rs.rand()-.5)*.03), L*k, W*1.3*(1+(_rs.rand()-.5)*.3), (u[0]*m, u[1], u[2]), n, (bulge[0]*m, bulge[1]))
al = lambda a, b, t, o=(0, 0, 0): tuple(a.lerp(b, t)+V(o))
sided('upperarm', al(SH, ELB, .55, (.004, .020, 0)), .30, .055, (.2, .3, .95), 1, (.03, .03)); sided('upperarm', al(SH, ELB, .90, (.006, .022, 0)), .46, .085, (.35, .1, .9), 2, (.035, .035))
sided('forearm', al(ELB, WR, .22, (.004, .020, 0)), .44, .110, (.30, .1, .95), 2, (.03, .035)); sided('forearm', al(ELB, WR, .52, (.004, .018, 0)), .34, .100, (.27, .1, .95), 2, (.02, .03)); sided('forearm', al(ELB, WR, .80, (.0, .014, 0)), .21, .065, (.26, .1, .95), 1, (.02, .02))
sided('spine2', (.130, -.030, 1.775), .30, .085, (.35, .9, .1), 2, (.02, -.01)); sided('spine2', (.118, .075, 1.790), .36, .080, (.75, -.6, .1), 2, (.015, .03)); sided('spine2', (.050, -.108, 1.780), .17, .050, (.95, .2, -.2), 1, (0, -.015))
sided('hips', (.108, -.030, 1.510), .44, .090, (.5, .85, .1), 2, (.02, -.02)); sided('hips', (.116, .030, 1.505), .56, .100, (.2, -.95, .1), 2, (.03, .01)); sided('hips', (.055, .062, 1.470), .50, .100, (.95, -.3, 0), 2, (.0, .03)); sided('hips', (.040, -.046, 1.455), .40, .080, (.95, .2, 0), 2, (.0, -.02))
sided('chest', (.120, .142, 1.915), .30, .070, (.8, -.55, .1), 1, (.02, .02)); sided('thigh', al(HIP, KNEE, .88, (.024, .012, 0)), .20, .055, (.1, .9, .3), 1, (.015, .01)); sided('shin', al(KNEE, ANK, .30, (.010, .026, 0)), .20, .050, (.4, .8, .3), 1, (.01, .02))
flap('neck2', (.040, -.030, 2.300), .20, .036, (.6, .8, 0), 1, (.01, -.01)); flap('jaw', (-.042, -.080, 2.330), .15, .028, (.8, -.4, 0), 1, (-.005, -.01)); flap('jaw', (.014, -.134, 2.300), .085, .020, (.9, .3, 0), 1, (.0, -.01))
vs, fs, vw, vt = [], [], [], []
def ribbon(b, parent, R_, L, W, u, n, bulge, seed):
    rnd = np.random.RandomState(seed); out = V((0, 0, 1)).cross(u); rows, cols = 9, 4
    for i in range(n):
        w = W*(1. if n == 1 else rnd.uniform(.50, .72)); c0 = R_+u*(W*((i+.5)/n-.5) if n > 1 else 0); LL = L*(1 if i == 0 else rnd.uniform(.50, .85)); end = [rnd.uniform(.62, 1.) for _ in range(cols)]; end[rnd.randint(cols)] = 1.; ph = rnd.uniform(0, 6.28); tw = rnd.uniform(-.9, .9); base = len(vs)
        for side in (1, -1):
            for j in range(rows):
                t = j/(rows-1)
                for k in range(cols):
                    v = k/(cols-1)-.5; tt = t*(end[k]**(t**.5 if t > 0 else 0)); wd = w*(1-.45*tt+.16*math.sin(tt*9+ph))*(1 if t < .99 else .75)*(.38+.62*min(1, tt*3.5)); a = tw*tt; uu = (u*math.cos(a)+out*math.sin(a)); uu = V((uu.x, uu.y, uu.z*(1-min(1, tt*3))))
                    p = c0+V((0, 0, -LL*tt))+uu*(v*wd)+V((bulge[0], bulge[1], 0))*math.sin(min(1, tt*1.6)*1.57)*(1 if i == 0 else .6)+out*(.010*math.sin(v*5+tt*8+ph)*min(1, tt*3))
                    th = .0026*(1-tt*.6)*(0 if k in (0, cols-1) or j == rows-1 else 1); vs.append(tuple(p+out*th*side)); vt.append((tt, abs(v)*2)); e = float(sstep(.03, .30, tt)); vw.append((b, e, parent))
            for j in range(rows-1):
                for k in range(cols-1): a_ = base+(0 if side > 0 else rows*cols)+j*cols+k; q = (a_, a_+1, a_+cols+1, a_+cols); fs.append(q if side < 0 else tuple(reversed(q)))
for z_ in FL: ribbon(*z_)
strips = mesh('strips', vs, fs, 'walker', True)
rad = {'hips': .055, 'spine1': .045, 'spine2': .10, 'chest': .12, 'head': .07, 'neck1': .025, 'neck2': .02}
for s in 'lr': rad.update({'thigh_'+s: .038, 'shin_'+s: .025, 'upperarm_'+s: .026, 'forearm_'+s: .02, 'hand_'+s: .03, 'clavicle_'+s: .02, 'foot_'+s: .02})
def torso(D, P, names):                                                     # the side of the chest never follows the arm
    ax = np.abs(P[:, 0]); t = sstep(.012, -.006, ax-(.200+np.maximum(0, 2.085-P[:, 2])*.24))*(P[:, 2] > 1.5)
    for i, b in enumerate(names):
        if b[:4] in ('uppe', 'fore', 'hand') or b[:-3] in FING: D[:, i] += .25*t
    return D
def living(names, A, P):
    """After the plain binding: the neck follows the same rule as the head mesh; ribs, belly and shoulder blades get bones of their own."""
    x, y, z = P.T; ax = np.abs(x); m = sstep(.086, .070, np.hypot(x, y-.045))*sstep(2.140, 2.205, z); W = WH.neck_w(P); B = A*(1-m)[:, None]
    for b in W: B[:, names.index(b)] += W[b]*m
    g = lambda c, q: np.exp(-(((ax-c[0])/q[0])**2+((y-c[1])/q[1])**2+((z-c[2])/q[2])**2)); T_ = ['spine1', 'spine2', 'chest']
    for s, k in (('l', sstep(-.03, .03, x)), ('r', sstep(.03, -.03, x))): names, B = carve(names, B, 'rib_'+s, .85*g((.105, -.030, 1.820), (.085, .13, .130))*k, T_); names, B = carve(names, B, 'scap_'+s, .92*np.clip(1.5*g((.135, .125, 2.010), (.075, .055, .130)), 0, 1)*sstep(.052, .080, y)*sstep(.028, .055, ax)*k, T_+['clavicle_'+s])
    names, B = carve(names, B, 'belly', .85*g((0, -.060, 1.610), (.08, .06, .075)), T_); return carve(names, B, 'breast', .75*g((0, -.090, 1.985), (.08, .05, .08)), T_)
r.build(); body.bind(r, BODY, it=22, post=living, rad=rad, fn=torso, wide=(140, lambda P: sstep(.95, 1.15, P[:, 2]-.9*np.maximum(0, np.abs(P[:, 0])-.40))*(1-sstep(2.24, 2.36, P[:, 2])))); r.attach(body.o); WH.weigh(hd); r.attach(hd.o); FACE = [*WH.eyeballs(), *WH.teeth(), WH.strings()]; [r.attach(o) for o in FACE]
G = {}
for i, (b, e, par) in enumerate(vw):
    for n_, w_ in ((b, e), (par, 1-e)):
        if w_ > .001: (G.get(n_) or G.setdefault(n_, strips.vertex_groups.new(name=n_))).add([i], w_, 'REPLACE')
r.attach(strips)
# ------------------------------------------------------------------ colour: bog black, ash where skin lies on bone
DARK, BROWN, ASH, BONE, PIT = lin('16171A'), lin('2A2522'), lin('6E6C68'), lin('8E887C'), lin('050506')
def tone(P, N):
    ax = np.abs(P[:, 0]); x, y, z = P[:, 0], P[:, 1], P[:, 2]; hz = z-HU; Q = np.stack([ax, y, z], 1); g = lambda c, s_: np.exp(-((Q-np.array(c))**2).sum(1)/(s_*s_)); sg = lambda a, b: seg_dist(Q, a, b)
    n1 = noise(x, y, z*.5, 17); n2 = noise(x, y, z, 48, 1.7); mott = np.clip(.5+.55*n1+.35*n2, 0, 1)
    head = sstep(2.30, 2.44, hz-.55*(y+.09)); hd = np.linalg.norm(Q-np.array(WR+HD*.22), axis=1); hands = 1-sstep(.15, .46, hd)
    crest = rib_mask(x, y, z)*(.5-.5*np.cos(2*np.pi*rib_phase(x, y, z)))**2.2*(z < 2.12)*(ax < .20); shin = np.exp(-(sg(V((.105, -.046, .70)), V((.108, .0, .16)))/.020)**2)
    bone = np.maximum.reduce([.62*crest, .85*shin, 1.0*g((.105, -.060, .765), .036), 1.0*g(ELB+V((.012, .032, .006)), .030), .9*np.exp(-(sg(V((.02, -.060, 2.11)), V((.236, .010, 2.160)))/.016)**2), 1.0*np.exp(-(np.minimum(sg(V(B1), V(B2)), sg(V((.12, .140, 2.125)), V(B4)))/.017)**2),
        .9*(ax < .016)*(y > .06)*sstep(.3, .9, N[:, 1]), .8*np.exp(-(sg(V((.06, -.058, 1.485)), V((.122, .0, 1.548)))/.018)**2), .7*g((.150, .012, 1.39), .035), .7*(z < .13)*sstep(-.02, -.12, y)])
    a = np.clip(np.maximum.reduce([head*(.72+.28*mott), hands*(.62+.38*mott), bone*(.55+.45*mott)]), 0, 1)
    c = blend(DARK, BROWN, .75*np.clip(n1*.8+.25, 0, 1)); c = blend(c, ASH, a*.95); c = blend(c, BONE, .55*np.clip(a-.6, 0, 1)/.4*sstep(.1, .8, mott))
    return c
body.tint(tone, 'wetskin'); hd.tint(lambda P, N: WH.colour(P, N, tone(P, N), np.clip(.5+.6*noise(P[:, 0], P[:, 1], P[:, 2]*.6, 34)+.45*noise(P[:, 0], P[:, 1], P[:, 2], 90, 1.7), 0, 1)), 'wetskin')
T_ = np.array(vt); P_ = np.array(vs); nn = noise(P_[:, 0], P_[:, 1], P_[:, 2], 30)
set_tint(strips, blend(blend(np.repeat(DARK[None], len(P_), 0), BROWN, .6+.5*nn), ASH, np.clip(.75*sstep(.35, 1, T_[:, 0])*(.45+.6*nn)+.35*(T_[:, 1] > .9), 0, .8)), 'wetskin')
e = marker('at_eye', (0, -.16, 2.49+HU), parent=r.o); e.parent_type = 'BONE'; e.parent_bone = 'head'; bpy.context.view_layer.update(); e.matrix_world = Matrix.Translation((0, -.16, 2.49+HU)); bpy.context.view_layer.update()
# ------------------------------------------------------------------ animation
r.heel = .080; r.HF = HF; r.elbow = V((.15, 1, 0)); SD = (('l', 1), ('r', -1))
S = lambda t, k=1, ph=0: math.sin(2*math.pi*(k*t+ph)); C = lambda t, k=1, ph=0: math.cos(2*math.pi*(k*t+ph))
def fingers(p, s, curl=12, spread=0, thumb=10, hook=1., tw=0, wave=None):
    """wave(i) adds degrees to finger i, so that they never move as one."""
    for i, x in enumerate(FING): a = wave(i) if wave else 0; hrot(p, s, x+'1', curl*(1+.10*i)*(1-tw*(i % 2))+a*.6, spread*(1.5-i)); hrot(p, s, x+'2', curl*1.15*hook*(1+.06*i)+a); hrot(p, s, x+'3', curl*.75*hook+a*.8)
    a = wave(4)*.5 if wave else 0; hrot(p, s, 'thumb1', thumb*.4, -thumb*.3); hrot(p, s, 'thumb2', thumb*.6+a, -thumb*.8); hrot(p, s, 'thumb3', thumb*.5+a, -thumb*.8); return p
def spine(p, lean, twist=0, side=0, neck=24, hp=0, hy=0, hr=0):
    """Bend the back forward by `lean` degrees in all and push the neck out in front of it. hp/hy/hr: how the face points (down, left, tilt)."""
    p.r('hips', x=lean*.10).r('spine1', x=lean*.18, y=side*.35, z=twist*.3).r('spine2', x=lean*.34, y=side*.35, z=twist*.3).r('chest', x=lean*.38, y=side*.30, z=twist*.4)
    p.r('neck1', x=neck, z=-twist*.4).r('neck2', x=-neck*.35, y=hr*.45, z=-twist*.3); p.world('head', eul(x=hp, y=hr, z=hy)); return p
def arm(p, s, swing=0, out=2, elbow=14, twist=10, wrist=6, drop=0, fwd=0):
    """Hang the arm from the shoulder in world space. swing>0 forward, out = away from the body."""
    m = 1 if s == 'l' else -1; p.r('clavicle_'+s, y=m*drop, z=-m*fwd); b = p.rig.tail['upperarm_'+s]-p.rig.head['upperarm_'+s]; a0 = math.degrees(math.atan2(abs(b.x), -b.z))
    p.world('upperarm_'+s, eul(x=-swing) @ eul(y=m*(a0-out)) @ eul(z=-m*twist*.5)); p.r('forearm_'+s, x=-elbow, y=m*3).r('forearm_'+s, z=-m*twist*.5).r('hand_'+s, x=-wrist); return p
def hang(p, t, blow=0, amp=2.5, k=1, side=0):
    """Strips fall straight down in the world; blow>0 streams them backwards."""
    for i, (b, *_z) in enumerate(FL):
        q = (i*.37) % 1; L_ = _z[2]; p.world(b, eul(x=blow*(.75+.5*q)+amp*S(t, k, q*.35-.10)*(1.3-L_), y=side+amp*.7*S(t, k, q*.35+.2), z=0))
    return p
def breath(p, b, k=1.):
    """b = -1 empty .. 1 full: the ribs swing out and up, the belly is sucked under them, the blades slide."""
    b *= k; p.move('breast', y=-.0065*b, z=.0060*b).move('belly', y=.0100*b)
    for s, m in SD: p.move('rib_'+s, x=m*.0105*b, y=-.0050*b, z=.0050*b); p.r('scap_'+s, z=m*2.2*b, x=1.5*b).move('scap_'+s, z=.0040*b)
    return p
def blade(p, s, f, k=1.):
    """The shoulder blade follows the arm: f = -1 drawn back .. 1 pulled round the ribs."""
    m = 1 if s == 'l' else -1; o = p.T.get('scap_'+s, V((0, 0, 0))); p.r('scap_'+s, z=m*9*f*k, y=-m*7*f*k); p.T['scap_'+s] = o+V((m*.012*f, -.010*f, .010*f))*k; return p
def jolt(t, at, w, period=1.):
    """A nervous twitch at time `at`: jumps at once, swings out within w."""
    u = (t-at) % period; return 0. if u > w else min(1, u/(w*.10))*math.exp(-4.2*u/w)*math.cos(u/w*13)
FP = V((0, -.150, 2.420))                                                    # between nose and upper lip: what the viewer looks at
def head_at(p, target, bone='hips'):
    """Shift the hips so that the face is exactly at a world point. Call before the feet are planted."""
    d = V(target)-p.at('head', FP); p.T[bone] = p.T.get(bone, V((0, 0, 0)))+p.X(p.rig.parent[bone])[0].inverted()@d; return p
def turn(p, y=0, x=0):
    """Correct the neck, head keeps its aim."""
    H = p.X('head')[0]; p.r('neck1', x=x, y=y); p.world('head', H); return p
def idle(t):
    """8 seconds: it listens. Four slow breaths, the jaw works on nothing, twice something makes it twitch, once it looks round."""
    b = S(t, 4); w = S(t, 1, -.05); p = Pose(r); tilt = loop_spline([(0, 0), (.28, 0), (.33, 1), (.56, 1), (.62, 0)], t); look = loop_spline([(0, 0), (.62, 0), (.665, 1), (.80, 1), (.86, -.45), (.93, -.35)], t); j1, j2 = jolt(t, .445, .055), jolt(t, .90, .05)
    p.move('hips', x=.072+.012*w, y=.230, z=-.058-.005*b).r('hips', y=6+.8*w, z=-9)
    spine(p, 66+1.6*b, twist=13+2*w+5*look, side=-13-1.2*w, neck=22+2*b-3*look, hp=6-3*tilt-4*look+4*j2, hy=-4+4*w-9*tilt+34*look+7*j1, hr=14+13*tilt-20*look+11*j1-7*j2)
    plant(p, 'l', x=.012, y=.045, yaw=9); plant(p, 'r', x=-.105, y=-.135, z=0, pitch=-13, toe=0, yaw=-34, knee=(-.32, -1, 0)); breath(p, b, .9)
    arm(p, 'l', 3+1.2*w, 5, 9+1.5*b+2*j1, 14, 4, drop=9+1.2*b, fwd=10); arm(p, 'r', 13-1.2*w, 11, 38+2*b-5*j2, 22, 20, drop=-9+1.2*b, fwd=4)
    tap = lambda i: 9*max(0, S(t, 6, -.05*i))*float(sstep(.10, .16, t)*(1-sstep(.36, .44, t))); fingers(p, 'l', 19+2.5*S(t, 1, .3), 2, 14, 1.25, wave=lambda i: 2.5*S(t, 2, .13*i)+8*j1); tw = max(0, S(t, 1, .16))**10; fingers(p, 'r', 25-10*tw, 3+3*tw, 16, 1.5, .3*tw, wave=tap)
    chew = loop_spline([(0, .10), (.05, .24), (.10, .07), (.15, .27), (.20, .10), (.28, .14), (.34, .42), (.43, .34), (.455, .02), (.52, .12), (.62, .16), (.68, .36), (.78, .28), (.83, .05), (.92, .16)], t)
    WH.face(p, jaw=chew+.03*b, side=S(t, 3, .1)*.8, skew=.25+.3*tilt, snarl=.12+.35*max(0, look)+.5*max(0, j1), lid=.05+.45*max(0, look)+.3*tilt, blink=.9*max(0, S(t, 2, .2))**14, eye=(5*w+20*look-6*tilt, 3*S(t, 2)), brow=.3*look-.3*tilt, strain=.25+.35*abs(look)+.8*abs(j1), gulp=max(0, S(t, 2, .35))**6); return hang(p, t, 0, 2.2)
def walk(T):
    # three pairs of steps, so that head, jaw and fingers do not repeat with every step. t = phase of the left foot (0 = left heel lands). The right leg is the bad one: it lands late and the body drops on it.
    t = (T*3) % 1; p = Pose(r); tr_ = t+.47; drop = loop_spline([(0, -.085), (.10, -.122), (.27, -.066), (.42, -.074), (.53, -.115), (.62, -.172), (.80, -.092), (.93, -.076)], t); hit = loop_spline([(0, 0), (.55, 0), (.66, 1), (.82, 0)], t)
    seek = loop_spline([(0, 0), (.16, 1), (.36, .75), (.52, -.55), (.74, -1), (.90, -.35)], T); sniff = loop_spline([(0, 0), (.30, 0), (.40, 1), (.55, .2), (.85, .5)], T); p.move('hips', x=.044*S(t, 1, -.02), y=.175+.012*C(t, 2, .1), z=drop).r('hips', x=1.5*C(t, 2), y=-4*S(t, 1, .02)-5*hit, z=8*C(t, 1, .03))
    spine(p, 62+2.5*C(t, 2, -.08)+4*hit, twist=-13*C(t, 1, -.03)+3*seek, side=5*S(t)+5*hit, neck=22+4*C(t, 2, -.14)-4*sniff, hp=5+2.5*C(t, 2, -.14)+4*hit-7*sniff, hy=2.5*C(t, 1, -.08)+24*seek, hr=9-2.5*S(t, 1, -.05)+8*hit-9*seek); breath(p, C(t, 1, .1), .8)
    for s, m, ph, lf in (('l', 1, t, .075), ('r', -1, tr_, .045)):
        y, z, pt, toe = stride(ph, 1.6*.60, .60, lf, strike=13 if s == 'l' else 5, off=40 if s == 'l' else 34); plant(p, s, x=-m*.045, y=y, z=z, pitch=pt, toe=toe, yaw=m*6)
        sw = -C(ph, 1, -.07); arm(p, s, 6+15*sw, 3, 14+8*S(ph, 1, .55), 26, 6+7*S(ph, 1, .42), drop=m*4, fwd=6+7*sw); blade(p, s, .7*sw); fingers(p, s, 18+5*S(ph, 1, .3), 2, 12, 1.3, wave=lambda i: 9*S(T, 2 if m > 0 else 1, .11*i+.2*m)+4*S(ph, 1, .08*i))
    jaw = .20+.13*C(t, 1, .30)+.16*hit+loop_spline([(0, .05), (.28, .10), (.40, -.16), (.55, .14), (.80, .02)], T)
    WH.face(p, jaw=jaw, side=.9*S(t, 1, .2), skew=.4+.3*S(T, 1, .1), snarl=.15+.6*max(0, sniff), lid=.10+.25*abs(seek), blink=.9*max(0, S(T, 1, .55))**30, eye=(16*seek+3*S(T, 5), -3+4*S(T, 2)), brow=.35*seek, strain=.35+.35*hit, gulp=max(0, S(T, 1, .05))**8); return hang(p, t, 7, 7, 2)
def bite(t, k):
    """Jaw while it runs: hangs open in the air, snaps shut just after a foot has landed. k: how wide this time."""
    return loop_spline([(0, .50*k+.12), (.14, .10), (.24, .03), (.42, .34*k), (.70, .92*k), (.88, .85*k)], t)
def run0(T):
    # two pairs of steps, four bites, none like the last
    t = (T*2) % 1; p = Pose(r); drop = loop_spline([(0, -.16), (.09, -.235), (.22, -.15), (.36, -.085), (.5, -.16), (.59, -.235), (.72, -.15), (.86, -.085)], t)
    p.move('hips', x=.014*S(t), y=.12, z=drop).r('hips', x=17, y=-3*S(t), z=13*C(t, 1, .02)); spine(p, 58+4*C(t, 2, -.1), twist=-27*C(t, 1, -.01), side=2*S(t), neck=8, hp=3+3*C(t, 2, -.1), hy=2*C(T), hr=5+6*S(T, 1, .1)); breath(p, C(t, 2, .15), 1.5)
    for s, m, ph in (('l', 1, t), ('r', -1, t+.5)):
        ph %= 1; st = .25; Lg = 3.335*st; y0 = -.54
        if ph < st: u = ph/st; y, z, pt, toe = y0+Lg*u, 0, (-5-47*u**1.8), 0.
        else:
            u = (ph-st)/(1-st); y = keys([(0, y0+Lg), (.10, .52)], u) if u < .10 else loop_spline([(0, y0+Lg), (.10, .52), (.28, .20), (.48, -.46), (.68, -.88), (.84, -.83), (1.02, y0)], u, 1.6)
            z = keys([(0, 0), (.24, .52), (.50, .46), (.74, .24), (1, 0)], u); pt = keys([(0, -52), (.20, -84), (.46, -40), (.72, 10), (1, -5)], u); toe = pt*.7 if pt < 0 else pt
            if u > .9: toe = 0.
        plant(p, s, x=-m*.030, y=y, z=z, pitch=pt, toe=toe, yaw=m*3)
        a = .5-.5*C(ph, 1, -.03); f_ = a*a*(3-2*a)*.4+a*.6                       # 1 = this hand reaches forward
        p.r('clavicle_'+s, z=-m*(20*f_-8), y=-m*6-m*7*f_); blade(p, s, 2*f_-1, 1.5); la = lambda p0, p1: tuple(i+(j-i)*f_ for i, j in zip(p0, p1))
        w = la((m*.38, .12, 1.02), (m*.25, -1.46, 1.22)); w = (w[0], w[1], w[2]-.20*math.sin(math.pi*f_)); claw = C(ph, 1, -.10)                                       # opens while it reaches, rakes shut as it pulls back
        p.hand_to(s, w, (m*.45, .75, .10), la((m*.15, .10, -1), (-m*.08, -.88, .42)), la((-m*.2, 1, .15), (0, -.42, -.9))); fingers(p, s, 22+13*claw, 6-5*claw, 6+8*claw, 1.6+.35*claw, wave=lambda i: 9*S(ph, 1, .30-.06*i)+3*S(T, 5, .2*i))
    return p, t
_r = [run0(i/46)[0] for i in range(46)]; _H = [p.at('head', FP) for p in _r]; HM = sum(_H, V((0, 0, 0)))/46
def run(T):
    p, t = run0(T); goal = lambda h: HM+(h-HM)*.22
    for _ in range(3):                                                       # the neck takes up what the body throws about: the head stays on its prey
        h = p.at('head', FP); d = goal(h)-h if _ == 0 else goal_-h
        if _ == 0: goal_ = h+d
        turn(p, y=math.degrees(max(-.2, min(.2, d.x/.36))), x=math.degrees(max(-.2, min(.2, -d.z/.36))))
    n = int(T*2) % 2; a, b = ((1.0, .62), (.80, 1.12))[n]; q = (t+.93) % 1; j = bite((q*2) % 1, a if q < .5 else b); near = 1-j
    WH.face(p, jaw=j, side=.8*S(T, 1, .3)+.5*S(t, 2), skew=.45*S(T, 1, .15)+.2, snarl=.45+.55*max(0, near-.45), lid=.75+.15*S(T, 3), eye=(-2*C(T), 1.5*S(T, 2)), brow=-.5+.6*j, strain=.55+.45*j+.10*S(T, 9), gulp=.5*max(0, S(T, 2, .3)), pull=.7-.9*j); return hang(p, t, 48, 13, 2)
def ready_run(k=0.):
    """Low, wound up, arms drawn back: the last moment before it runs."""
    c = Pose(r); c.move('hips', x=.02, y=.10, z=-.235+.01*k).r('hips', x=10, z=-6); spine(c, 60, 4, -3, 6, 0, 0, 6); plant(c, 'l', x=-.02, y=-.24, yaw=5); plant(c, 'r', x=.0, y=.20, pitch=-24, toe=0, yaw=-10)
    for s, m in SD: arm(c, s, -26 if s == 'l' else 16, 14, 40, 40, -10, fwd=-6); blade(c, s, -.8); fingers(c, s, 30, 4, 14, 1.5)
    return c
def reach(u):
    """1.6 s. Written for a viewer 1.5 to 1.75 m in front, eye 1.65 m up, who looks at a point 2.05 m above its feet: the face travels along that line of sight.
    0 winds up, .24 lunges, .52 has her: face at arm's length, .80 the jaw gives way and goes on opening, then it only comes closer, trembling, while the hands close at both sides."""
    EY = -1.5; line = lambda s: V((0, EY+s, 1.65+.267*s)); k0 = ease(u/.24); k = ease((u-.22)/.28); g = ease((u-.46)/1.1); drop = ease((u-.74)/.17); shiver = max(0, min(1, (u-.40)/.35))*(1+.8*drop)
    s1, s2, s3 = math.sin(u*71), math.sin(u*103+1), math.sin(u*47+2); a = idle(0)
    c = Pose(r); c.move('hips', x=.03, y=.27, z=-.22).r('hips', z=-12); spine(c, 50, 10, -6, 6, -4, 0, -10)
    for s, m in SD: arm(c, s, -14, 16, 62, 44, -16, fwd=-8); blade(c, s, -1); fingers(c, s, 34, 3, 16, 1.3)
    WH.face(c, jaw=.30, snarl=.8, lid=.6, brow=-.7, strain=.7, pull=.6)
    tilt = 16*(1-ease((u-.50)/.22))-15*ease((u-.50)/.22)+22*ease((u-.98)/.45)
    e = Pose(r); e.move('hips', y=-.45, z=-.24).r('hips', x=8, z=8*(1-g)); spine(e, 50, 6-8*g, 0, 6+4*drop, hp=7-15*drop+5*g+.5*shiver*s1, hy=3-5*g+.8*shiver*s2, hr=tilt+.8*shiver*s3)
    for b, z_, y_ in (('neck1', .012, -.014), ('neck2', .014, -.016), ('head', .012, -.010)): e.move(b, z=z_*(k+drop), y=y_*(k+drop))
    s_ = keys([(0, .74), (.50, .56), (.80, .48), (1.0, .39), (1.6, .310)], u); head_at(e, line(s_)+V((.010*math.sin(u*5)+.0016*shiver*s2, 0, .0022*shiver*s1-.012*drop)))
    breath(e, math.sin(u*9), 1.3); e.r('clavicle_l', z=-20, y=-10-8*g).r('clavicle_r', z=22, y=10+8*g); blade(e, 'l', 1, 1.4); blade(e, 'r', 1, 1.4)
    w = 1-g; e.hand_to('l', (.265+.20*w+.0025*shiver*s1, -1.02-.05*g, 1.800-.02*w), (.8, .35, -.25), (-.30-.10*g, -.88, .06+.35*w), (-.88, -.18, -.12)); e.hand_to('r', (-.255-.20*w+.0025*shiver*s3, -1.04-.05*g, 1.610-.06*w), (-.8, .35, -.45), (.30+.10*g, -.90, .10+.35*w), (.88, -.15, .10))
    fingers(e, 'l', 3+20*g, 13-7*g, -8+14*g, 2.4-.8*g, wave=lambda i: 5*math.sin(u*13+i*1.7)*shiver+1.5*s2*shiver); fingers(e, 'r', 5+22*g, 13-7*g, -8+14*g, 2.3-.8*g, wave=lambda i: 5*math.sin(u*11+i*1.3+2)*shiver+1.5*s1*shiver)
    jaw = keys([(0, .30), (.24, .30), (.36, .72), (.50, .50), (.58, .46), (.70, .60), (.755, .58), (.85, 1.02), (1.05, .97), (1.60, 1.10)], u); WH.face(e, jaw=jaw+.022*shiver*s1, side=.6*math.sin(u*7)+.25*shiver*s2, skew=.5*math.sin(u*4.1)+.2*shiver*s3, snarl=.65+.35*drop+.12*shiver*s2, lid=.55+.45*drop, blink=.8*max(0, 1-abs(u-.60)/.05), eye=(2.5*math.sin(u*17), 2+1.5*math.sin(u*23)), brow=-.6+1.2*drop+.12*shiver*s3, strain=.7+.3*drop+.25*shiver*s1, gulp=.7*max(0, math.sin(u*8)), pull=.6-.9*drop)
    p = a.mix(c, k0) if u < .22 else c.mix(e, k); plant(p, 'l', x=.012-.025*k, y=.045-.98*k, z=.16*math.sin(math.pi*k), pitch=6*k0*(1-k), yaw=9-4*k); plant(p, 'r', x=-.105+.120*k0, y=-.135+.235*k0-.12*k, pitch=-13*(1-k0)-50*k, toe=0, yaw=-34+23*k0); return hang(p, u, 6*k0*(1-k)+40*k*(1-ease((u-.5)/.4)), 4+3*k, 3)
def scream(u):
    """0.9 s, once: the head snaps round to her, the jaw falls open, the neck comes out, the whole body shakes, then it gathers itself to run."""
    a = idle(0); T1 = ease(u/.10); op = ease((u-.12)/.16); end = ease((u-.68)/.22); sh = float(sstep(.14, .26, u)*(1-sstep(.62, .80, u))); s1, s2, s3 = math.sin(u*88), math.sin(u*121+1), math.sin(u*63+2)
    e = Pose(r); e.move('hips', x=.02+.004*sh*s1, y=.14-.05*op, z=-.10+.05*op+.005*sh*s2).r('hips', x=4, z=-4+1.2*sh*s3); spine(e, 50-20*op+1.5*sh*s1, 2*sh*s2, 0, 4-14*op, hp=6*(1-op)-15*op+2.4*sh*s1, hy=3.0*sh*s2, hr=-8*(1-op)+7*op+3.0*sh*s3)
    for b, z_, y_ in (('neck1', .020, -.010), ('neck2', .024, -.016), ('head', .020, -.012)): e.move(b, z=z_*op, y=y_*op)
    breath(e, -1+2*op*(1-.5*sh)+.25*sh*s2, 1.6)
    for s, m in SD: arm(e, s, -20*op+4*sh*(s1 if m > 0 else s2), 10+16*op, 26+18*op, 50, -14, drop=-m*0, fwd=-10*op); blade(e, s, -1*op, 1.4); fingers(e, s, 26-18*op, 4+9*op, 4, 1.4+.9*op, wave=lambda i: 6*sh*math.sin(u*70+i*2+m))
    WH.face(e, jaw=.06+1.0*op+.05*sh*s1, side=.5*sh*s2, skew=.35+.3*sh*s3, snarl=.35+.65*op, lid=.4*T1+.6*op, eye=(0, 0), brow=-.5+1.4*op, strain=.3+.7*op+.35*sh*s1, gulp=.8*sh*max(0, s3), pull=.5-.8*op)
    q = ready_run(math.sin(u*20)); WH.face(q, jaw=.34, snarl=.85, lid=.75, brow=-.6, strain=.8, pull=.5, skew=.2); p = a.mix(e, T1) if u < .10 else e.mix(q, end); f_ = ease(u/.2)
    plant(p, 'l', x=.012-.03*f_, y=.045-.285*ease((u-.02)/.2), z=.07*math.sin(math.pi*max(0, min(1, (u-.02)/.2))), yaw=9-4*f_); plant(p, 'r', x=-.105*(1-end), y=-.135+.335*end, z=.05*math.sin(math.pi*end), pitch=-13-11*end, toe=0, yaw=-34+24*end, knee=(-.32*(1-end), -1, 0)); return hang(p, u, -8*op*(1-end)+16*end, 3+9*sh, 5)
def frozen():
    """Stopped by the flash in mid step, in the middle of a scream, one hand flung up."""
    p = Pose(r); p.move('hips', x=.03, y=.10, z=-.13).r('hips', z=6, y=-2); spine(p, 46, -22, -6, 14, -8, 5, 20); plant(p, 'l', x=-.03, y=-.36, yaw=6); plant(p, 'r', x=.03, y=.36, pitch=-32, toe=0, yaw=-8); breath(p, 1, 1.2)
    arm(p, 'l', -16, 10, 40, 34, -10, drop=6, fwd=-4); blade(p, 'l', -.8); fingers(p, 'l', 14, 8, 0, 1.8, wave=lambda i: (6, -4, 9, 2, 0)[i]); p.r('clavicle_r', z=14, y=10); blade(p, 'r', 1); p.hand_to('r', (-.30, -.86, 1.90), (-.75, .1, -.65), (.22, -.30, .93), (.10, -.95, -.20)); fingers(p, 'r', 5, 13, -10, 2.4, wave=lambda i: (0, 7, -3, 10, 4)[i])
    WH.face(p, jaw=.62, side=.7, skew=.7, snarl=.7, lid=.9, blink=0, eye=(9, 5), brow=.5, strain=.9, pull=.1); return hang(p, 0, -10, 6)
# The game moves it at 1.9 m/s walking (0.8 m a step) and 4.35 m/s running (1.7 m a step) and plays the clips at normal speed there.
N = 75; r.action('walk', [walk(i/N) for i in range(N+1)])
N = 46; r.action('run', [run(i/N) for i in range(N+1)])
N = 240; r.action('idle', [idle(i/N) for i in range(N+1)])
r.action('reach', [reach(i/30) for i in range(49)]); r.action('scream', [scream(i/30) for i in range(28)]); r.action('frozen', [frozen()]*31)
r.rest()
def sh(cl, fr, tag='', side=False): return (f'{cl}{tag}{fr}', (4.6, -1.2, 1.5) if side else (1.7, -4.6, 1.45), (0, -.1, 1.20), cl, fr, 48)
near = lambda cl, fr: (f'{cl}_face{fr}', (.45, -2.3, 1.72), (0, -.78, 1.74), cl, fr, 85); caught = lambda fr: (f'reach_seen{fr}', (0, -1.5, 1.62), (0, 0, 2.05), 'reach', fr, 25)      # what she sees when it has her
shots = [sh('walk', 6, '_', True), sh('walk', 19, '_', True), sh('run', 4, '_', True), sh('run', 14, '_', True), sh('run', 2), sh('idle', 0), sh('idle', 175), ('idleback', (1.9, 4.4, 1.7), (0, 0, 1.2), 'idle', 0, 48), sh('scream', 12), sh('frozen', 0), near('run', 1), near('run', 5), near('run', 11), near('run', 27), near('scream', 14), near('frozen', 0),
         ('idle_face0', (.35, -1.75, 1.95), (.02, -.62, 1.92), 'idle', 0, 80), ('idle_face80', (.35, -1.75, 1.95), (.02, -.62, 1.92), 'idle', 80, 80), ('idle_face215', (.35, -1.75, 1.95), (.02, -.62, 1.92), 'idle', 215, 80), caught(8), caught(17), caught(26), caught(48), ('hand', (1.0, -1.6, .95), (.25, -.45, .90), 'idle', 0, 50), ('backup', (.5, 1.6, 2.4), (0, -.1, 1.85), 'idle', 0, 45)]
if os.environ.get('DRAFT'): shots = [q for q in shots if q[0] in os.environ['DRAFT'].split(',')]
finish('walker', budget=30000, samples=32, look=(0, 0, 1.32), dist=5.0, clips=True, shots=shots, views=())
