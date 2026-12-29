"""Head of the Walker: dried skin on a long skull, a mouth that can open far too wide, eyes deep behind lids that are nearly always shut.
Looked at: the "screaming woman" and the Guanajuato mummies (skin drawn to strings round an open jaw, small worn teeth), men who shout (cords of the neck, hollow under the cheek bone).
Sculpted with the mouth a finger wide open; the jaw bone closes it or drops it."""
from _kit import *
PIV = V((0, -.028, 2.432)); EYE = V((.0325, -.1125, 2.494)); ER = .0145; Z0 = 2.236    # jaw joint; left eye; height at which head and body meshes meet
CORNER = V((.0345, -.122, 2.377))
MOUTH = [(ell((0, -.0985, 2.3785), (.0325, .0510, .0190)), .004), (limb([(0, -.170, 2.3755, .0335, .0120), (0, -.130, 2.3760, .0325, .0120)], side=(1, 0, 0), n=2), .004),
         (limb([(0, -.072, 2.376, .0170), (0, -.040, 2.360, .0140), (0, -.016, 2.330, .0100), (0, .004, 2.29, .007)]), .008)]
def neck(f):
    """The part of the neck both meshes share."""
    f.add(limb([(0, .062, 2.13, .044, .042), (0, .040, 2.25, .027, .031), (0, -.004, 2.36, .027, .033), (0, -.034, 2.40, .034, .038)]), .022)
    f.add(limb([(.052, -.022, 2.415, .0100), (.040, -.034, 2.32, .0085), (.028, -.046, 2.20, .008), (.014, -.058, 2.112, .0085)]), .008)       # cords from the jaw to the collar bone
    f.add(limb([(.050, .018, 2.425, .010), (.036, .050, 2.32, .010), (.050, .072, 2.20, .012)]), .010)
    f.add(limb([(.010, -.054, 2.330, .009), (.009, -.036, 2.25, .0095), (.006, -.044, 2.13, .009)]), .010); f.add(ell((0, -.050, 2.292), (.010, .012, .012)), .010)
def head(body, rough):
    f = Field((0, -.190, Z0-.012), (.092, .110, 2.655), .00185); f.sample(body); A = f.add; C = f.cut
    A(ell((0, -.030, 2.520), (.0755, .112, .108)), .030); A(ell((0, -.086, 2.452), (.0500, .060, .070)), .034)
    # lower jaw: a thin bow of bone, skin sunk behind it
    A(limb([(.0570, -.026, 2.430, .0100), (.0530, -.044, 2.362, .0115), (.0360, -.094, 2.322, .0115), (.0130, -.138, 2.308, .0125)]), .014); A(ell((0, -.143, 2.309), (.0190, .0140, .0140)), .012); A(ell((0, -.092, 2.336), (.0360, .046, .0165)), .016)
    # skin of the lips, drawn back
    A(limb([(0, -.1535, 2.4060, .0060), (.0180, -.1470, 2.4060, .0060), (.0330, -.1270, 2.4010, .0056), (.0400, -.1050, 2.3950, .0060)]), .012)
    A(limb([(0, -.1510, 2.3440, .0060), (.0180, -.1440, 2.3450, .0060), (.0330, -.1235, 2.3530, .0056), (.0400, -.1020, 2.3640, .0060)]), .012); A(limb([(0, -.147, 2.326, .0115), (.022, -.131, 2.330, .0105), (.034, -.106, 2.338, .010)]), .012)
    A(limb([(.0530, -.072, 2.455, .0070, .030), (.0462, -.080, 2.415, .0072, .036), (.0448, -.080, 2.375, .0078, .037), (.0460, -.070, 2.340, .007, .030)], side=(1, 0, 0)), .014)            # cheek: one thin sheet
    C(ell((.0650, -.076, 2.405), (.0160, .034, .036), (0, 8, 22)), .012)
    # cheek bone, brow, nose
    A(limb([(.0280, -.1340, 2.4560, .0085), (.0500, -.1150, 2.4640, .0105), (.0625, -.0720, 2.4710, .0088), (.0660, -.0250, 2.4680, .0072)]), .010)
    A(limb([(.0060, -.1440, 2.5210, .0085), (.0320, -.1400, 2.5310, .0100), (.0580, -.1060, 2.5210, .0090), (.0660, -.0820, 2.5000, .0070)]), .012)
    A(limb([(0, -.1400, 2.5200, .0065), (0, -.1500, 2.4880, .0060), (0, -.1555, 2.4680, .0058), (0, -.1515, 2.4560, .0045)]), .013); A(limb([(.0090, -.1470, 2.4560, .0040), (.0125, -.1420, 2.4420, .0036)]), .006)
    C(ell((.0060, -.1520, 2.4450), (.0052, .0130, .0125), (10, 0, 10)), .0030); C(limb([(0, -.170, 2.432, .0014), (0, -.164, 2.418, .0014)]), .004)
    C(ell((.0820, -.084, 2.520), (.0150, .036, .036)), .018)                                                     # temple
    C(ell((.0330, -.1510, 2.4930), (.0220, .0350, .0200), (0, -14, 0)), .010)                                    # socket
    A(ell(EYE, (.0180,)*3), .0045)
    C(limb([(.0180, -.1330, 2.5080, .0009), (.0330, -.1355, 2.5100, .0011), (.0470, -.1270, 2.5055, .0009)]), .0030); C(limb([(.0190, -.1330, 2.4810, .0009), (.0330, -.1345, 2.4775, .0011), (.0470, -.1260, 2.4805, .0009)]), .0030)
    def slit(x, y, z):
        u = (x-EYE.x)/.0148; c = np.maximum(1-u*u, 0); zc = z-EYE.z-.0010*u; return np.maximum(np.maximum(np.maximum(zc-.0030*c**.6, -.0030*c**.6-zc)*.9, (np.abs(u)-1)*.009), y-(EYE.y-.004))
    C((slit, np.array([.015, -.17, 2.484]), np.array([.050, EYE.y, 2.504])), .0006); C(ell(EYE, (.0152,)*3), .0004)
    # the mouth: a cavity that is already there, open to the front, and the way down the throat
    A(ell((0, -.040, 2.385), (.046, .046, .046)), .014)
    for sh, k in MOUTH: C(sh, k)
    # skin shrunk to fine folds: up the forehead, round the mouth, beside the eyes
    d = lambda x, y, z: np.sqrt((x/1.15)**2+(z-2.376)**2)
    f.disp(lambda x, y, z: .0011*np.sin(np.arctan2(z-2.376, x)*17+2.2*np.sin(d(x, y, z)*120))*sstep(.026, .034, d(x, y, z))*(1-sstep(.044, .070, d(x, y, z)))*sstep(-.085, -.115, y))
    f.disp(lambda x, y, z: .0017*np.sin(z*330+14*x+30*y*y+3*np.sin(x*60))*sstep(0, .05, z-2.530)*(1-sstep(0, .05, z-2.585))*sstep(-.05, -.09, y))
    f.disp(lambda x, y, z: .0010*np.sin((z-2.494)*520+4*np.sin(x*150))*sstep(.050, .058, x)*(1-sstep(.066, .074, x))*sstep(-.070, -.085, y)*(1-sstep(2.515, 2.53, z))*sstep(2.470, 2.480, z))
    f.disp(lambda x, y, z: .0012*np.sin(y*190+z*60+3*np.sin(z*70))*sstep(2.330, 2.342, z)*(1-sstep(2.42, 2.45, z))*sstep(-.105, -.080, y)*(1-sstep(-.045, -.030, y))*(x > .02))
    f.mirror(); f.disp(rough); f.disp(lambda x, y, z: .0010*np.sin(x*133+z*47+3*np.sin(z*61))*np.sin(z*121-y*77)*sstep(2.29, 2.33, z))
    lips = lambda P: (P[:, 1] < -.098) & (np.abs(P[:, 0]) < .050) & (P[:, 2] > 2.330) & (P[:, 2] < 2.418); eyes = lambda P: (P[:, 1] < -.100) & (P[:, 2] > 2.470) & (P[:, 2] < 2.518) & (np.abs(P[:, 0]) < .056)
    return f.mesh('head', [(lambda P: P[:, 2] < Z0+.004, 10**6), (lips, 2200), (eyes, 1600), (lambda P: P[:, 1] < -.05, 2700), (lambda P: P[:, 2] > 2.36, 760), (None, 560)], trim=lambda P: P[:, 2] < Z0).normals()
def neck_w(P):
    """Weights of the neck chain, the same function for both meshes: {bone: 0..1}, sums to 1."""
    x, y, z = P.T; q = z-.9*(np.minimum(y, .02)+.03)*sstep(2.30, 2.36, z); k = z-.3*(y-.03); a = sstep(2.10, 2.185, k); b = sstep(2.225, 2.310, k); c = sstep(2.335, 2.410, q); return {'chest': 1-a, 'neck1': a*(1-b), 'neck2': b*(1-c), 'head': c}
G_ = lambda P, c, r: np.exp(-(((np.abs(P[:, 0])-c[0])/r[0])**2+((P[:, 1]-c[1])/r[1])**2+((P[:, 2]-c[2])/r[2])**2))
def weigh(sk):
    P = sk.P.astype(float); x, y, z = P.T; ax = np.abs(x); N = neck_w(P); names = list(N); W = np.stack([N[b] for b in names], 1)
    al = np.degrees(np.arctan2(-(z-PIV.z), -(y-PIV.y))); front = sstep(-.095, -.120, y); be = 13-10*front; a0 = 26-2.5*front; j = sstep(-1, 1, (al-a0)/be)*(1-sstep(88, 118, al)); names, W = carve(names, W, 'jaw', j, ['head']); names, W = carve(names, W, 'jaw', .55*j*sstep(-.045, -.075, y), ['neck2']); W = sk.smooth(W, 26)
    le = np.sqrt((ax-EYE.x)**2+(y-EYE.y)**2+(z-EYE.z)**2); lid = sstep(.0212, .0192, le)*(y < EYE.y+.001); up = z > EYE.z
    for s, m in (('l', x > 0), ('r', x < 0)):
        for nm, c, r, k in (('cheek_', (.0480, -.088, 2.412), (.016, .030, .026), .75), ('corner_', CORNER, (.013, .020, .016), .90), ('brow_', (.034, -.138, 2.530), (.024, .022, .014), .85)): names, W = carve(names, W, nm+s, k*G_(P, c, r)*m)
        names, W = carve(names, W, 'lidu_'+s, lid*up*m); names, W = carve(names, W, 'lidd_'+s, lid*~up*m); names, W = carve(names, W, 'cord_'+s, .8*G_(P, (.038, -.036, 2.305), (.014, .022, .055))*m)
    names, W = carve(names, W, 'lip_up', .85*G_(P, (0, -.155, 2.402), (.026, .024, .013))*(z > 2.378)); names, W = carve(names, W, 'lip_lo', .85*G_(P, (0, -.153, 2.350), (.026, .024, .013))*(z < 2.374)); names, W = carve(names, W, 'throat', .7*G_(P, (0, -.055, 2.290), (.016, .022, .030)))
    sk.set_w(names, W/W.sum(1, keepdims=True)); return sk
def bones(r):
    r.bone('jaw', 'head', PIV, (0, -.140, 2.330)).bone('lip_lo', 'jaw', (0, -.150, 2.350), (0, -.165, 2.350)).bone('lip_up', 'head', (0, -.152, 2.402), (0, -.167, 2.402)).bone('throat', 'neck2', (0, -.045, 2.290), (0, -.060, 2.290))
    for s, m in (('l', 1), ('r', -1)):
        q = lambda p: V((p[0]*m, p[1], p[2])); e = q(EYE)
        r.bone('corner_'+s, 'head', q(CORNER), q(CORNER)+V((0, -.02, 0))).bone('cheek_'+s, 'head', q((.048, -.088, 2.412)), q((.048, -.108, 2.412))).bone('brow_'+s, 'head', q((.034, -.138, 2.530)), q((.034, -.158, 2.530)))
        r.bone('eye_'+s, 'head', e, e+V((0, -.02, 0))).bone('lidu_'+s, 'head', e, e+V((0, -.019, .005))).bone('lidd_'+s, 'head', e, e+V((0, -.019, -.005))).bone('cord_'+s, 'neck2', q((.038, -.036, 2.305)), q((.038, -.056, 2.305)))
def gvert(o, table):
    for b, w in table.items():
        g = o.vertex_groups.new(name=b)
        for i, q in enumerate(w):
            if q > .001: g.add([i], float(q), 'REPLACE')
def eyeballs():
    """Clouded, dry, with a small pupil that still finds you."""
    out = []; n = 14; ring_ = [(.0013, .10), (.0024, .30), (.0044, .46), (.0053, .20), (.0070, .07), (.0110, .05), (.0140, .03)]
    for sg, s in ((1, 'l'), (-1, 'r')):
        vs = [(0, -ER*1.02, 0)]; c = [lin('050506')]; fs = []
        for q, k in ring_:
            for i in range(n): a = 2*math.pi*i/n; vs.append((q*math.cos(a), -math.sqrt(max(ER*ER-q*q, 0)), q*math.sin(a))); c.append(np.array((.95, .93, .86))*k*(1+.18*math.sin(a*5+sg)*(q > .003)))
        for i in range(n): fs.append((0, 1+i, 1+(i+1) % n))
        for k in range(len(ring_)-1):
            for i in range(n): a, b = 1+k*n+i, 1+k*n+(i+1) % n; fs.append((a, a+n, b+n, b))
        o = mesh('eye', vs, fs, 'ink', True); _out(o); o.data.transform(Matrix.Translation((EYE.x*sg, EYE.y, EYE.z))@Matrix.Rotation(math.radians(sg*4), 4, 'Z')); set_tint(o, np.array(c), 'wetskin', True); gvert(o, {'eye_'+s: np.ones(len(vs))}); out.append(o)
    return out
def _out(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y for f in bm.faces)*1. > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
def teeth():
    """Long worn pegs with the gums gone, a few missing."""
    rnd = np.random.RandomState(5); out = []
    for upper in (1, 0):
        vs, fs, c, n = [], [], [], 6; X, Yb = (.0285, .0390) if upper else (.0262, .0365)
        for i, a in enumerate(np.linspace(-72, 72, 13 if upper else 12)):
            if (upper and i in (3, 11)) or (not upper and i in (8,)): continue
            a = math.radians(a+rnd.uniform(-2, 2)); b = V((X*math.sin(a), -.1080-Yb*math.cos(a), 2.3965 if upper else 2.3545)); o_ = V((math.sin(a), -math.cos(a), 0)); t = V((math.cos(a), math.sin(a), 0)); L = rnd.uniform(.0120, .0165)*(1.12 if abs(abs(a)-.62) < .14 else 1)*(1 if upper else .88); d = V((rnd.uniform(-.14, .14), rnd.uniform(-.10, .10), -1 if upper else 1)).normalized(); w = rnd.uniform(.0030, .0038); base = len(vs); dk = rnd.uniform(.7, 1.1)
            for k, (h, sx, sy, sh) in enumerate(((-.25, .72, .9, .10), (.10, .82, 1.0, .35), (.55, 1.05, .82, .85), (.93, .95, .50, 1.), (1.0, .70, .32, .72))):
                for q in range(n): g = 2*math.pi*(q+.5)/n; vs.append(tuple(b+d*(L*h)+t*(w*sx*math.cos(g))+o_*(w*.85*sy*math.sin(g)))); c.append(lin('A89A7C')*sh*dk*(1.5))
            for k in range(4):
                for q in range(n): a_, b_ = base+k*n+q, base+k*n+(q+1) % n; fs.append((a_, b_, b_+n, a_+n))
            fs.append(tuple(base+4*n+q for q in range(n)))
        o = mesh('teeth', vs, fs, 'ink', True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        set_tint(o, np.array(c), 'wetskin', True); gvert(o, {'head' if upper else 'jaw': np.ones(len(vs))}); out.append(o)
    return out
def strings():
    """Skin that still spans the mouth; it is drawn out thin when the jaw drops."""
    vs, fs, up, c = [], [], [], []; n = 6; R = 9
    for x0, x1, r, yb in ((-.0275, -.0215, .0024, .010), (-.0170, -.0185, .0016, .002), (-.0065, -.0030, .0026, .000), (.0040, .0105, .0015, .000), (.0200, .0165, .0027, .004), (.0290, .0270, .0018, .012)):
        a, b = V((x0, -.1555+yb+x0*x0*9, 2.4005)), V((x1, -.1540+yb+x1*x1*9, 2.3500)); q = len(vs)
        for k in range(R):
            t = k/(R-1); e = (2*t-1)**2; m = a.lerp(b, t)+V((0, -.0030*(1-e)*math.sin(x0*400), 0)); rx = r*(.42+2.3*e**2); ry = r*(.40+.55*e)
            for i in range(n): g = 2*math.pi*i/n; vs.append((m.x+rx*math.cos(g), m.y+ry*math.sin(g), m.z)); up.append(1-float(sstep(.04, .96, t))); c.append(lin('6E665C')*(.55+.75*e))
        for k in range(R-1):
            for i in range(n): a_, b_ = q+k*n+i, q+k*n+(i+1) % n; fs.append((a_, b_, b_+n, a_+n))
    o = mesh('strings', vs, fs, 'walker', True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); set_tint(o, np.array(c), 'wetskin'); up = np.array(up); gvert(o, {'head': up, 'jaw': 1-up}); return o
def colour(P, N, c, mott):
    """Paint the face over the body colour c: pale dry skin on the bone, dark in every hollow."""
    ax = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; g = lambda q, r: G_(P, q, r); face = sstep(2.285, 2.345, z-.35*(y+.09))
    PALE, UMBER, PIT, RAW = lin('8F8A82'), lin('322C29'), lin('050506'), lin('2B1614'); s = blend(np.repeat(UMBER[None], len(P), 0), PALE, .25+.75*mott); c = blend(c, s, face)
    bone = np.maximum.reduce([g((.052, -.112, 2.466), (.020, .03, .010)), g((.030, -.142, 2.532), (.026, .02, .010)), g((0, -.158, 2.475), (.007, .02, .026)), .8*g((0, -.150, 2.308), (.024, .02, .012)), .7*g((.044, -.070, 2.336), (.012, .04, .012)), .6*sstep(2.56, 2.62, z)]); c = blend(c, lin('B4ADA0'), .60*bone)
    hol = np.maximum.reduce([.75*g((.060, -.078, 2.404), (.014, .032, .032)), .92*g((.033, -.132, 2.494), (.021, .016, .018)), .5*g((.074, -.084, 2.52), (.012, .03, .03)), .9*g((.0060, -.150, 2.445), (.0062, .02, .0125)), .6*g((0, -.13, 2.327), (.03, .02, .007))]); c = blend(c, lin('17120F'), hol)
    r = np.sqrt((ax/.0375)**2+((z-2.376)/.0205)**2); lip = np.exp(-((r-1.12)/.30)**2)*(y < -.095); c = blend(c, RAW, .78*lip)
    deep = np.minimum.reduce([sh[0](P[:, 0], y, z) for sh, _ in MOUTH]); c = blend(c, blend(np.repeat(PIT[None], len(P), 0), RAW, .8*sstep(-.095, -.150, y)), sstep(.0085, .0055, deep)*(y > -.152))
    le = np.sqrt((ax-EYE.x)**2+(y-EYE.y)**2+(z-EYE.z)**2); lid = sstep(.0205, .0190, le)*(y < EYE.y); c = blend(c, lin('5A4C44'), .7*lid); return np.where(((le < .0168) & (y < -.10))[:, None], PIT, c)
# ------------------------------------------------------------------ performance
def face(p, jaw=.17, side=0, snarl=0, lid=0, blink=0, eye=(0, 0), brow=0, strain=0, gulp=0, pull=0, skew=0):
    """jaw 0 shut .. 1 far too wide; snarl lifts the lips off the teeth; lid 0 a slit .. 1 staring; eye = (left, down) degrees; brow + up; strain: cords of the neck; pull: cheeks drawn back; skew: one side of the mouth hangs lower."""
    j = max(-.04, jaw); p.r('jaw', x=-5.5+36*j, y=3.0*skew, z=2.5*side).move('jaw', x=.004*side, y=.006*j*j, z=-.044*max(0, j)**1.6)
    p.move('lip_up', z=.0100*snarl+.0050*max(0, j-.3), y=.0020*snarl).move('lip_lo', z=-.0070*snarl-.0030*j, y=.002*snarl).move('throat', y=-.0050*strain, z=.0140*gulp-.006*j)
    for s, m in (('l', 1), ('r', -1)):
        k = m*skew; p.move('corner_'+s, x=m*(.0060*pull-.0085*max(0, j-.25)), y=.0090*pull+.0060*j, z=-.024*max(0, j)**1.2+.0050*pull+.004*k-.0+.0040*snarl)
        p.move('cheek_'+s, x=-m*(.0090*max(0, j)+.003*pull), y=.0030*j+.004*pull, z=-.010*j+.0050*snarl+.0040*pull); p.move('brow_'+s, z=.0080*brow+.0015*k, y=-.0015*abs(brow), x=-m*.0030*max(0, -brow))
        p.r('eye_'+s, x=eye[1], z=eye[0]); p.r('lidu_'+s, x=-24*lid+13*blink+.45*eye[1]).r('lidd_'+s, x=13*lid-11*blink); p.move('cord_'+s, x=m*.0085*strain, y=-.0100*strain)
    return p
