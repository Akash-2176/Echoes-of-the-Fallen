import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _people import *
# Dr. Elias Vorne, 71: small and thin, a high bald forehead with white hair combed back over the ears, sharp nose, sunken cheeks, thin lips; grey cardigan, white shirt, dark tie.
start(); K = dict(base='CBA594', rose='BB7E70', lip='A0726A', bag='91757A', cold='BBA49A', spot='A27A66')
def make_head(E0):
    hd, p, bare = head(5200, skull=(.0715, .0890, .0790), skz=.043, mid=(.0580, .0590, .0860), fore=(.0555, .0460, .0480), forez=.046, jaw=[(.0570, .000, -.030, .0115), (.0500, -.012, -.068, .0095), (.0270, -.054, -.1020, .0088), (.008, -.0750, -.1130, .0095)], chin=((0, -.0815, -.1095), (.0120, .0115, .0120)),
        cheek=((.0400, -.0600, -.0270), (.0170, .0175, .0140)), hollow=1.0, temple=.9, jowl=0., jawk=.74, brow=1.0, browz=.0005, nose=((.0855, .0130, .0056), (.0955, .0000, .0054), (.1040, -.0140, .0056), (.1100, -.0290, .0058)), ball=(.1115, -.0350, .0072, .0072), wing=(.0098, .0060), mw=.0235, lu=.72, ll=.80, droop=.0010, fold=1.25, lines=1.1, crow=.35, bags=1.25, hood=1.15, up=.0044, lo=.0042, ear=1.15, flare=24, neck=.0455, cords=.9, adam=1.2)
    skew(hd, lambda P: np.stack([-.0010*np.exp(-((P[:, 2]+.03)/.016)**2)*(P[:, 1] < -.09), 0*P[:, 0], .0014*np.tanh(P[:, 0]/.02)*np.exp(-((P[:, 2]-.022)/.012)**2)*(P[:, 1] < -.05)], 1))
    hd.tint(lambda P, N: skin_c(P, N, p, K, .75, 1.0, 12, stubble=.10, stub='A8A29C'), 'skin')
    def line(x, y, z):   # bald to behind the crown; hair begins at the temples and goes round
        ax = np.abs(x); top = np.minimum(y-.012+.6*np.maximum(ax-.030, 0), .02); side = np.minimum(np.minimum(y+.022-.30*np.maximum(.03-z, 0), np.where(y < .012, z+.026, 1)), .02); a = np.where(z > .055+0*x, np.maximum(top, np.minimum(y+.014, ax-.046)), side); return np.minimum(a, np.where(y > .012, z+.070-.25*np.maximum(.06-y, 0), 1))
    def thick(x, y, z):
        l = line(x, y, z); t = (.0055+.0030*bend_(z, .01, .05)*(y > .0)+.0015*sstep(.05, .10, z))*sstep(-.002, .020, l)-.004*sstep(.004, -.004, l); ear = ((np.abs(x) > .058) & (y > -.012) & (y < .030) & (z < .012)); ph = np.where(z > .07, x, z*.9+.35*y); g = np.sin(ph*2*np.pi/.0095+1.8*np.sin(x*60+y*45))*.0009+np.sin(ph*2*np.pi/.0036+2*np.sin(y*60))*.0004; return t+g*(t > 0)-.010*ear
    h = hair_shell(bare, thick, 'hair', 950, line); G0, G1 = lin('A8A6A3'), lin('DEDCD8')
    def hc(P, N): x, y, z = P.T; ph = np.where(z > .07, x, z*.9+.35*y); return blend(np.repeat(G0[None], len(P), 0), G1, .60+.30*np.sin(ph*2*np.pi/.012+x*40)+.25*noise((x, y, z), 60, 3))
    h.tint(hc, 'matte'); T = tree(h.o); TH = tree(hd.o); r = np.random.RandomState(9); q = Tufts(); out = lambda c: c-V((0, .014, .03))
    for i in range(22):   # a few long thin hairs over the bald top
        j = r.uniform(-1, 1, 5); x = -.046+.092*i/21; q.add(comb(TH, (x+.002*j[0], -.040+.012*j[1]+.25*abs(x), .13), lambda c: (0, 1, .0), .078+.012*j[2], 5, .0008, .0014), .0020+.0007*j[3], G1*(.92+.1*j[4]), 3, .30, out, tip=G1*.95)
    for sg in (1, -1):
        for i in range(8): j = r.uniform(-1, 1, 5); t = i/7; q.add(comb(T, (sg*.078, -.020+.030*t*0+.004*j[0], .052-.058*t), lambda c: (0, 1, -.45), .058+.010*j[1], 5, .0000, .0010), .0062, blend(G0[None], G1, np.array([.75+.25*j[2]]))[0], 3, .30, out, prof=lambda t: min(1, t*3+.05)*(1-t**3))   # swept back over the ears
        for i in range(0): j = r.uniform(-1, 1, 5); q.add(comb(T, (sg*(.010+.011*i), .10, -.040), lambda c: (sg*.15, .1, -1), .034, 4, .0002, .0060), .0042, G1*(.86+.14*j[2]), 3, .35, out)                                                                            # a little too long in the neck
        for i in range(5): j = r.uniform(-1, 1, 5); q.add(comb(TH, (sg*.066, -.022+.012*i/4, -.004-.012*r.rand()), lambda c: (0, .25, -1), .014, 3, .0004, .0006), .0024, G1*(.85+.1*j[2]), 3, .4, out)
    hq = soften(q.obj('locks'), h); bl = brows(hd, 'A9A5A0', 'E2DFDA', n=22, wd=.0014, L=.0150, worry=.0010, bush=1.3, seed=7); la = lashes(p, '6A5A52'); ey = eyes('76858C')
    for q_ in ey+bl+la+[hq]: q_.data.transform(Matrix.Translation(E0))
    hd.shift(E0); h.shift(E0); return NS(hd=hd, p=p, hair=h, locks=hq, must=None, brow=bl, lash=la, eye=ey)
bend_ = lambda z, at, w: np.exp(-((z-at)/w)**2)
if os.environ.get('BUST'): make_head(V((0, 0, 1.2))); bust('vorne'); sys.exit()
E0 = V((0, -.060, 1.128)); h = make_head(E0); q = lambda x, y, z: (x, y-.045, z)
J = dict(hip=q(.080, .075, .525), knee=q(.098, -.305, .488), ank=q(.092, -.268, .080), ball=q(.106, -.390, .028), toe=q(.112, -.458, .028), sh=q(.158, .068, .915), eb=q(.222, .092, .665), wr=q(.118, -.105, .622), hd=(-.42, -.88, -.20), hw=(-.90, .42, 0), c0=q(0, 0, 0), c1=q(0, 0, 0),
         spine=[q(0, .085, .53), q(0, .108, .66), q(0, .112, .78), q(0, .066, .965), q(0, .032, 1.052)])
trunk = [(*q(0, .084, .51), .148, .112), (*q(0, .092, .60), .138, .110), (*q(0, .100, .69), .130, .102), (*q(0, .104, .79), .134, .098), (*q(0, .092, .88), .146, .092), (*q(0, .074, .945), .104, .074), (*q(0, .064, .990), .068, .060)]
bnd = lambda P: (np.abs(P[:, 0]) < .10)*(P[:, 1] < 0)
def tie_c(P, N): c = np.repeat(lin('38343A')[None], len(P), 0); return blend(c, lin('5B4A4E'), .8*(np.sin((P[:, 2]+P[:, 0]*.8)*2*np.pi/.030) > .55))
c = NS(J=J, p=h.p, k=.92, leg=.84, shoe=.92, lace=True, trunk=trunk, belly=None, arm=.80, hem=.490, hr=0, hs=1., wz=.63, v=(.745, .930), vw=.044, shawl=False, pocket=(.092, .615), nb=5, patch=False, tie=True, ct=-14, ck=.002,
       hl=.178, hr_=.0076, bony=.75, spots=1.6, veins=.45, skin=K, button='4A4742', n_leg=1600, n_shoe=800, n_card=[(lambda P: (np.abs(P[:, 0]) < .13) & (P[:, 1] < .06) & (P[:, 2] > .70), 1150), (None, 2150)], n_shirt=680, splay=(0, 0, 0, 1), n_hand=950,
       card_c=cloth_c('5E636A', '3A3E45', '82868B', .45, .35, 11), leg_c=cloth_c('54504A', '33302D', '726D64', .4, .3, 12), sock_c=lambda P, N: np.repeat(lin('2E3036')[None], len(P), 0), shirt_c=cloth_c('CBC9C0', '95938C', 'DAD8D0', .3, .2, 14), tie_c=tie_c, patch_c=None,
       shoe_c=lambda P, N: blend(cloth_c('2A2320', '191513', '51453C', .3, .5, 16, 50)(P, N), lin('141210'), .95*(P[:, 2] < .0165)))
r = sitter('vorne', E0, c); put_head(r, h, E0)
# ------------------------------------------------------------------ movement
WR0, FR = V(J['wr']), r.HF
# in his lap the left hand lies on the right one
LAP = {'r': (V((-.098, -.180, .634)), V((.80, -.58, -.10)), V((.10, .02, -1))), 'l': (V((.090, -.188, .662)), V((-.84, -.50, -.10)), V((-.10, .04, -1)))}
def hands(p, l=None, r_=None):
    for s, o in (('l', l), ('r', r_)): w, d, n = o or LAP[s]; m = 1 if s == 'l' else -1; p.hand_to(s, w, V((r.elbow.x*m, r.elbow.y, r.elbow.z)), d, n)
fin = lambda p: half(p, r.HALF)
def base(t, n=2, up=0.):
    p = Pose(r); b = S1(t, n); w = S1(t, 1, .15); tr = .22*math.sin(t*2*math.pi*31)*max(0, S1(t, 1, .6))**2; p.r('hips', x=.3*b).r('spine', x=2+.5*b, y=.4*w).r('chest', x=5-1.1*b-2*up, y=.3*w); [p.r('clavicle_'+s, y=-m*(1.2*b+.4)) for s, m in (('l', 1), ('r', -1))]; p.r('neck', x=8-9*up+.5*b, y=1.0).r('head', x=3-11*up+.3*b+tr, y=2.5+1.2*w, z=1.2*w); return p
def sit(t):   # he waits: looks at his hands, then ahead, as if he were listening; one finger beats a slow time on the other hand
    p = base(t); g = loop_spline([(0, 0), (.20, 0), (.34, 3), (.50, 6), (.62, 5), (.74, 0), (.90, -2)], t); d = loop_spline([(0, -9), (.20, -9), (.30, 3), (.60, 4), (.70, -8), (.90, -10)], t); p.r('head', x=-.55*(d+9), z=g*.7); eyes_(p, g*.9, d*.8, shut(t, (.25, .28, .66, .93), .020), .06); mimic(p, .3+.3*S1(t, 2, .1), -.05+.20*max(0, S1(t, 1, -.25)), .02*d+.15, .30, .45*max(0, S1(t, 1, .1))**2)
    hands(p); tap = max(0, S1(t, 5))**4*max(0, S1(t, 1, -.2)); fingers(p, 'l', 7, 0, 1., (-9*tap, 0, 0, 0)); fingers(p, 'r', 9); return fin(p)
def talk(t):
    p = base(t, 1, .55); j, v = speech(t, .85, .02); n = S1(t, 2, .15); p.r('head', x=1.6*n+.9*S1(t, 5), y=1.2*S1(t, 1, .2), z=2.8*S1(t, 2, .3)); eyes_(p, 2.0*S1(t, 1, .4)+.9*(1 if S1(t, 3, .1) > 0 else -1), 3+1.5*S1(t, 2, .3), shut(t, (.14, .49, .78), .026), .05)
    mimic(p, .3+5.2*j, .10+.18*v, .20+.50*max(0, S1(t, 2, .2)), .30-.25*S1(t, 1), max(0, -v)*.8, one=.10); k = ease(max(0, S1(t, 1, -.06))*1.5); w0, d0, n0 = LAP['l']; w1, d1, n1 = V((.120, -.290, .765)), V((-.35, -.90, .30)), V((-.86, .22, -.30)); hands(p, (w0.lerp(w1, k)+V((0, 0, .010*k*S1(t, 4))), d0.lerp(d1, k), n0.lerp(n1, k))); fingers(p, 'l', 7+4*k, 1.2*k, 1-.5*k); fingers(p, 'r', 9); return fin(p)
air = base(0., 1); hands(air, (V((.20, -.33, .82)), V((.1, -1, .1)), V((-1, 0, -.1))), (V((-.20, -.33, .82)), V((-.1, -1, .1)), V((1, 0, -.1)))); fingers(air, 'l', -4, 1); fingers(air, 'r', -4, 1); airy(r, fin(air))
N = 180; r.action('sit', [sit(i/N) for i in range(N+1)]); N = 120; r.action('talk', [talk(i/N) for i in range(N+1)]); r.rest()
FT = (0, -.13, 1.105); shots = [('sit', (1.1, -2.2, 1.25), (0, -.10, .60), 'sit', 0, 45), ('side', (2.5, -.15, .95), (0, -.10, .60), 'sit', 70, 45), ('back', (-1.3, 2.1, 1.3), (0, 0, .62), 'sit', 0, 45), ('two', (.1, -1.6, 1.45), (0, -.05, .90), 'talk', 36, 40), ('face', (.10, -.95, 1.12), FT, 'sit', 80, 75), ('face34', (.62, -.74, 1.12), FT, 'talk', 34, 75), ('hands', (.05, -.90, 1.15), (0, -.22, .62), 'sit', 0, 55), ('faceside', (.95, -.15, 1.10), FT, 'sit', 80, 75)]
if os.environ.get('SHOTS'): shots = [q for q in shots if q[0] in os.environ['SHOTS'].split(',')]
finish('vorne', budget=18500, samples=32, look=(0, -.1, .65), dist=2.4, clips=True, shots=shots, views=())
