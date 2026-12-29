import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _people import *
# Thomas Cole, 64, clock mender and chess player: long kind face, big nose, grey side parting, clipped moustache, brown shawl cardigan with leather elbows.
start(); K = dict(base='C99C84', rose='BC7463', lip='A56E62', bag='977476', cold='B99A8C', spot='9C6E58')
def make_head(E0):
    hd, p, bare = head(5200, skull=(.0735, .0885, .0750), mid=(.0615, .0600, .0860), jaw=[(.0600, .000, -.030, .0130), (.0555, -.012, -.074, .0115), (.0330, -.054, -.1060, .0110), (.010, -.0760, -.1160, .0115)], chin=((0, -.0800, -.1090), (.0165, .0125, .0125)),
        cheek=((.0400, -.0610, -.0300), (.0185, .0180, .0165)), hollow=.40, temple=.6, jowl=.45, brow=1.05, nose=((.0860, .0140, .0066), (.0940, .0000, .0064), (.1030, -.0150, .0070), (.1100, -.0300, .0080)), ball=(.1110, -.0350, .0098, .0082), wing=(.0118, .0074), mw=.0232, lu=.72, ll=.85, droop=0., smile=.0006, fold=1.05, lines=1., crow=.35, bags=1.0, hood=.9, up=.0046, lo=.0040, ear=1.14, flare=27, neck=.0505, cords=.6, adam=.8)
    skew(hd, lambda P: np.stack([.0012*np.exp(-((P[:, 2]+.03)/.016)**2)*(P[:, 1] < -.09), 0*P[:, 0], .0010*np.tanh(P[:, 0]/.02)*np.exp(-((P[:, 2]-.022)/.012)**2)*(P[:, 1] < -.05)], 1))
    hd.tint(lambda P, N: skin_c(P, N, p, K, .85, .7, 3, stubble=.22), 'skin')
    # hair: parted on his left, combed over; high corners at the temples; grey, darker below
    def line(x, y, z):   # > 0 inside the hair
        ax = np.abs(x); front = .066-.022*np.exp(-((ax-.0)/.018)**2)*0+.016*np.exp(-((ax-.043)/.012)**2)
        top = z-(front-1.05*np.maximum(y+.060, 0)); side = np.minimum(np.minimum(y+.038-.32*np.maximum(.03-z, 0), np.where(y < .012, z+.030, 1)), .02); behind = np.where(y > .012, z+.074-.25*np.maximum(.06-y, 0), 1)
        a = np.where(z > .035, np.minimum(top, y+.095), side); return np.minimum(a, behind)
    def thick(x, y, z):
        l = line(x, y, z); t = (.0030+.0055*sstep(-.05, .05, z)+.0035*sstep(.05, .10, z))*sstep(-.001, .016, l)-.004*sstep(.004, -.004, l); part = np.exp(-((x-.030)/.0032)**2)*(z > .05)*(y < .055)
        ear = ((np.abs(x) > .060) & (y > -.012) & (y < .030) & (z < .012)); topw = sstep(.045, .075, z); ph = (y*1.0+.25*x)*topw+(z*.75+.55*y)*(1-topw); g = np.sin(ph*2*np.pi/.0085+1.6*np.sin(x*70+y*40))*.0008+np.sin(ph*2*np.pi/.0032+2*np.sin(x*60))*.0004; back = .0007*np.sin(z*2*np.pi/.02+x*30)*(y > .08)
        return t-.0065*part*(t > 0)+g*(t > 0)+back*(t > 0)-.010*ear
    h = hair_shell(bare, thick, 'hair', 1000, line); G0, G1, G2 = lin('6A6663'), lin('A5A29E'), lin('55504D')
    def hc(P, N): x, y, z = P.T; tw = sstep(.045, .075, z); ph = (y+.25*x)*tw+(z*.75+.55*y)*(1-tw); n = np.sin(ph*2*np.pi/.011+x*40)*.5+.5*noise((x, y, z), 60, 3); c = blend(np.repeat(G0[None], len(P), 0), G1, .45+.45*n+.25*(1-tw)); return blend(c, G2, .55*sstep(.0, .06, y)*tw*(.5-.5*n)+.5*np.exp(-((x-.030)/.004)**2)*(z > .05)*(y < .055))
    h.tint(hc, 'matte'); T = tree(h.o); TH = tree(hd.o); r = np.random.RandomState(6); q = Tufts(); out = lambda c: c-V((0, .014, .03))
    for i in range(34):   # over the top, from the parting
        y = -.052+.115*i/33; j = r.uniform(-1, 1, 5); x0 = .028+.002*j[4]; w_ = lambda c: (-1, -.35 if c.y < -.03 and c.x > -.02 else .32, 0); P = comb(T, (x0-abs(j[1])*.012, y+.002*j[0], .13), w_, .064+.014*j[2], 5, .0002, .0012); q.add(P, .0044+.0010*j[3], G1*(.86+.22*j[3]), 3, .35, out, tip=G1*(.7+.25*j[0]))
    for sg in (1, -1):
        for i in range(13): j = r.uniform(-1, 1, 5); t = i/12; P = comb(T, (sg*.078, -.034+.052*t, .036+.012*j[0]), lambda c: (0, .75, -1), .032+.006*j[1], 4, .0000, .0004); q.add(P, .0042, G1*(.86+.2*j[2]), 3, .30, out, tip=G1*(.8+.2*j[3]), prof=lambda t: min(1, t*3+.05)*(1-t**3))   # above the ears
        for i in range(6): j = r.uniform(-1, 1, 5); P = comb(TH, (sg*(.066+.001*j[0]), -.030+.012*i/7, -.006-.014*r.rand()), lambda c: (0, .25, -1), .013, 3, .0004, .0006); q.add(P, .0022, G1*(.8+.3*j[2]), 3, .4, out)            # side whiskers
        for i in range(9): j = r.uniform(-1, 1, 5); P = comb(TH, (sg*(.030+.0045*i), -.070+.0035*i, .066+.004*j[0]+.013*(1 if 2 < i < 7 else 0)), lambda c: (-.8*sg*(sg < 0)-.2, .7, .5), .018, 3, .0004, .0025); q.add(P, .0016, G1*(.9+.2*j[1]), 3, .4, out)     # thin hairs at the hair line
    hq = soften(q.obj('locks'), h)
    m = Tufts()                                                                                             # clipped moustache
    for sg in (1, -1):
        for row in range(3):
            for i in range(9): j = r.uniform(-1, 1, 4); t = (i+.5+.35*j[0])/9; P = comb(TH, (sg*(.0015+.026*t), -.100, p.mz+.0112-.0026*row-.0060*t*t), lambda c: (sg*(.25+.9*t), 0, -1), .0082+.004*t, 3, .0010, .0020); m.add(P, .0025, lin('8F8A85')*(.9+.25*j[1]), 3, .6, tip=lin('B3AFA9'))
    ms = m.obj('moustache'); bl = brows(hd, '77716C', 'A8A39D', n=22, wd=.0016, L=.0125, worry=.0034, bush=.8); la = lashes(p, '4A3A34'); ey = eyes('6B7E86')
    for q_ in ey+bl+la+[hq, ms]: q_.data.transform(Matrix.Translation(E0))
    hd.shift(E0); h.shift(E0); return NS(hd=hd, p=p, hair=h, locks=hq, must=ms, brow=bl, lash=la, eye=ey)
if os.environ.get('BUST'): make_head(V((0, 0, 1.2))); bust('thomas'); sys.exit()

E0 = V((0, -.030, 1.222)); h = make_head(E0); q = lambda x, y, z: (x, y-.045, z)
J = dict(hip=q(.088, .075, .535), knee=q(.128, -.345, .510), ank=q(.124, -.322, .085), ball=q(.140, -.452, .030), toe=q(.150, -.525, .030), sh=q(.176, .078, 1.000), eb=q(.260, .090, .722), wr=q(.172, -.128, .650), hd=(-.13, -.97, -.20), hw=(-1, .13, 0), c0=q(0, 0, 0), c1=q(0, 0, 0),
         spine=[q(0, .085, .54), q(0, .100, .69), q(0, .100, .84), q(0, .078, 1.050), q(0, .058, 1.145)])
trunk = [(*q(0, .080, .52), .170, .126), (*q(0, .088, .61), .158, .128), (*q(0, .094, .72), .148, .124), (*q(0, .096, .84), .152, .118), (*q(0, .092, .95), .168, .112), (*q(0, .086, 1.025), .122, .086), (*q(0, .080, 1.075), .076, .070)]
def cc(P, N):
    c = cloth_c('74634F', '463B30', '978670', .45, .35, 1)(P, N); z = P[:, 2]; ax = np.abs(P[:, 0]); d = np.linalg.norm(np.stack([ax, P[:, 1], z], 1)-np.array(V(J['eb']).lerp(V(J['wr']), .88)), axis=1); return blend(c, lin('4E4236'), .55*(d < .030)+.45*(z < .515))
c = NS(J=J, p=h.p, k=1., leg=1., shoe=1.0, lace=False, trunk=trunk, belly=(q(0, .010, .680), (.108, .098, .100)), arm=1., hem=.500, hr=0, hs=1., wz=.64, v=(.800, 1.020), vw=.052, shawl=True, pocket=(.112, .628), nb=4, patch=True, tie=False, splay=(0, 0, 0, 1), ct=-12, ck=.004,
       hl=.190, hr_=.0084, bony=.45, spots=.8, veins=.25, skin=K, button='3A2A20', n_leg=1400, n_shoe=760, n_card=[(lambda P: (np.abs(P[:, 0]) < .13) & (P[:, 1] < .06) & (P[:, 2] > .76), 1100), (None, 1940)], n_shirt=520, n_hand=950,
       card_c=cc, leg_c=cloth_c('4A4A4C', '2C2D30', '6A6866', .4, .3, 2), sock_c=lambda P, N: np.repeat(lin('5A5148')[None], len(P), 0), shirt_c=cloth_c('A9B4BC', '7E8890', 'C3CACD', .3, .3, 4), patch_c=cloth_c('4A3324', '2E1F16', '6E5038', .3, .6, 5, 60),
       shoe_c=lambda P, N: blend(cloth_c('4E3A2B', '2C2018', '7A614B', .3, .6, 6, 50)(P, N), lin('1F1B18'), .95*(P[:, 2] < .0165)))
r = sitter('thomas', E0, c); put_head(r, h, E0)
# ------------------------------------------------------------------ movement
WR0, HD0, FR = V(J['wr']), V(J['hd']).normalized(), r.HF; PL = {'l': (WR0, FR[0], FR[2]), 'r': (mx(WR0), mx(FR[0]), mx(FR[2]))}
def hands(p, l=None, r_=None):
    for s, o in (('l', l), ('r', r_)): w, d, n = o or PL[s]; pole = V((r.elbow.x*(1 if s == 'l' else -1), r.elbow.y, r.elbow.z)); p.hand_to(s, w, pole, d, n)
def base(t, up=0., lean=0., n=2):
    """up 0: he looks down at the board; 1: he looks at somebody who stands in front of him."""
    p = Pose(r); b = S1(t, n); w = S1(t, 1, .15); p.r('hips', x=.3*b).r('spine', x=3+lean*.5+.5*b-1.5*up, y=.5*w).r('chest', x=4+lean*.5-1.1*b-3*up, y=.4*w); [p.r('clavicle_'+s, y=-m*(1.1*b+.6)) for s, m in (('l', 1), ('r', -1))]
    p.r('neck', x=11-20*up+.5*b, y=.4*w).r('head', x=13-29*up+.3*b, y=1.6*w-1.5*up, z=1.5*w*(1-up)); return p
def fin(p): return half(p, r.HALF)
def sit(t):   # looks over the board; once he lifts his eyes to the empty chair and back; the thumb of the clock mender rubs the finger
    p = base(t); g = loop_spline([(0, 0), (.22, -4), (.40, 5), (.50, 0), (.74, 0), (.92, 2)], t); k = max(0, S1(t, 1, -.37))**3; p.r('head', x=-5*k, z=g*.8); eyes_(p, g*1.6, -13+15*k, shut(t, (.17, .47, .79), .022)); mimic(p, .3+.3*S1(t, 2, .1), .25+.25*k, .15*k, .35+.25*k, .15*max(0, S1(t, 1, .1))); hands(p); fingers(p, 'l', 1+1.2*S1(t, 2)); fingers(p, 'r', 3); hrot(p, 'r', 'thumb1', 10+5*S1(t, 5)*max(0, S1(t, 1, .3)), -6); hrot(p, 'r', 'index1', 6+4*S1(t, 5, .2)*max(0, S1(t, 1, .3))); return fin(p)
def seen(t, sm=.75, look=0.):   # head up, he knows her
    p = base(t, 1.); eyes_(p, look, 5+.8*S1(t, 1, .3), shut(t, (.30, .74), .028)); mimic(p, .5+.3*S1(t, 2), sm, .30+.12*S1(t, 1, .2), .55); hands(p); fingers(p, 'l', 1+1.2*S1(t, 2)); fingers(p, 'r', 4); return p
def look_up(u):
    e = ease((u-.08)/.95); g = ease(u/.30); a = sit(0.); b = fin(seen(0.)); q_ = a.mix(b, e); l = max(shut(u/1.2, (.11,), .10), 0)
    eyes_0 = -13+(5+13+10*(1-e))*g; [q_.Q.pop(k+s, None) for k in ('eye_', 'lid_') for s in 'lr']; eyes_(q_, 0, eyes_0, l); mm = ease((u-.35)/.75); mimic(q_, .3+1.6*math.sin(math.pi*min(1, u/1.0))**2*(u < 1.0)+.2*mm, .25+.50*mm, .55*g-.25*mm, .35+.20*mm); return fin(q_)
UP = V((-.140, -.400, .850)), V((.10, -.98, .14)), V((.12, .16, 1))   # wrist, fingers, palm (the right hand, open to her)
def talk(t):
    p = base(t, 1., 1.5*S1(t, 1, .1)); j, v = speech(t); n = S1(t, 3, .1); p.r('head', x=1.8*n+1.0*S1(t, 5), y=1.4*S1(t, 1, .2), z=2.6*S1(t, 2, .3)); eyes_(p, 2.2*S1(t, 1, .4)+1.0*(1 if S1(t, 3, .1) > 0 else -1), 5+1.5*S1(t, 2, .3), shut(t, (.20, .55, .88), .030))
    mimic(p, .4+6.0*j, .45+.20*v+.15*S1(t, 1, .1), .30+.35*max(0, S1(t, 2, .2)), .60-.20*S1(t, 1), max(0, -v)*.7); k = max(0, S1(t, 1, -.10))**.8; w0, d0, n0 = PL['r']; hands(p, None, (w0+V((.010*k, -.030*k, .085*k+.008*k*S1(t, 4))), d0.lerp(V((.35, -.90, .25)), k), n0.lerp(V((.75, .10, -.35)), k))); fingers(p, 'l', 1); fingers(p, 'r', 3+9*k, 1.5*k); return fin(p)
def offer(u):
    """The hand leaves the knee, comes back towards him, turns and goes out to her, palm up; the fingers open last. 1.4 s, then he waits."""
    a = seen(0.); w0, d0, n0 = PL['r']; k = ease((u-.05)/1.10); t1 = keys([(0, 0.), (.40, 1.), (1.15, 2.), (1.4, 2.)], u); M = V((-.205, -.150, .815)); way = spline([w0[:], M[:], UP[0][:]], 20); i = t1*20; i0 = min(int(i), 39); w = V(way[i0]).lerp(V(way[i0+1]), i-i0); tw = ease((u-.22)/.75)
    p = base(0., 1., 9*k); Fa = frame(d0, n0).to_quaternion(); Fm = frame(V((.25, -.90, .30)), V((1, .10, .1))).to_quaternion(); Fb = frame(UP[1], UP[2]).to_quaternion(); Q = (Fa.slerp(Fm, min(1, tw*2)) if tw < .5 else Fm.slerp(Fb, tw*2-1)).to_matrix(); p.r('neck', x=-3*k).r('head', x=-4*k, y=3*k, z=-1.5*k)
    hands(p, None, (w, Q.col[0], Q.col[1])); op = ease((u-.70)/.55); fingers(p, 'l', 1); fingers(p, 'r', 4+16*ease(u/.45)*(1-op)-5*op, 1.0*op, 1+.6*op, (0, 1*op, 2*op, 4*op)); hrot(p, 'r', 'thumb1', 7, -14*op, 10*op); dn = math.sin(math.pi*min(1, max(0, (u-.15)/.85)))**2; eyes_(p, -3*dn, 5-20*dn+3*k, shut(u/1.4, (.13, .80), .06)); mimic(p, .5+1.0*k, .75+.25*k, .30+.25*k, .55+.35*k); return fin(p)
air = base(0., 1.); hands(air, (V((.215, -.36, .86)), V((.1, -1, .1)), V((-1, 0, -.1))), (V((-.215, -.36, .86)), V((-.1, -1, .1)), V((1, 0, -.1)))); fingers(air, 'l', -4, 1); fingers(air, 'r', -4, 1); airy(r, fin(air))
N = 150; r.action('sit', [sit(i/N) for i in range(N+1)]); N = 120; r.action('talk', [talk(i/N) for i in range(N+1)]); r.action('look_up', [look_up(i/30) for i in range(37)]); r.action('hand', [offer(i/30) for i in range(43)]); r.rest()
FT = (0, -.10, 1.20); shots = [('sit', (1.1, -2.2, 1.25), (0, -.10, .68), 'sit', 0, 45), ('side', (2.5, -.15, .95), (0, -.10, .68), 'sit', 0, 45), ('back', (-1.3, 2.1, 1.3), (0, 0, .72), 'sit', 0, 45), ('two', (0, -1.6, 1.62), (0, -.05, .98), 'look_up', 36, 40), ('face', (.10, -.85, 1.42), FT, 'look_up', 36, 75), ('face34', (.55, -.68, 1.28), FT, 'talk', 26, 75), ('hands', (.05, -.90, 1.15), (0, -.22, .66), 'sit', 0, 55), ('offer', (.10, -1.25, 1.50), (-.05, -.15, .98), 'hand', 42, 45), ('palm', (0, -1.05, 1.62), (-.13, -.42, .86), 'hand', 42, 75), ('palmside', (-1.1, -.55, 1.05), (-.13, -.38, .86), 'hand', 42, 65)]
if os.environ.get('SHOTS'): shots = [q for q in shots if q[0] in os.environ['SHOTS'].split(',')]
finish('thomas', budget=18500, samples=32, look=(0, -.1, .7), dist=2.4, clips=True, shots=shots, views=())
