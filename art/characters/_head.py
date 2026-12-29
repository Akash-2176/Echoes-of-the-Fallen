"""Human head, hat and hair for tess and frozen_man. Local space: z = 0 on the eye line, y = 0 through the ears, face towards -Y."""
from _kit import *
EYE = V((.0315, -.0735, 0)); ER = .0122
def almond(x0=.0315, up=.0050, lo=.0040, half=.0142, tilt=.0008):
    """Opening between the lids: distance to an eye-shaped slot, front only."""
    def f(x, y, z):
        u = (x-x0)/half; c = np.maximum(1-u*u, 0); zu = up*c**.62*(1-.10*u)+tilt*u; zl = -lo*c**.72*(1+.12*u)+tilt*u
        d = np.maximum(np.maximum(z-zu, zl-z)*.85, (np.abs(u)-1)*half*.6); return np.maximum(d, y-(EYE.y-.0035))
    return f, np.array([x0-half, -.12, -.012]), np.array([x0+half, EYE.y, .012])
def face(tri, male=False, up=.0050, bags=1.):
    f = Field((0, -.128, -.150), (.092, .112, .128), .00125); A = lambda *a, k=.012: f.add(a[0], k); m = 1 if male else 0
    A(ell((0, .014, .040), (.0735, .0920, .0760))); A(ell((0, -.030, -.022), (.0635 if male else .0580, .0600, .0830)), k=.03); A(ell((0, -.044, .040), (.0560, .0455, .0440)), k=.03)
    A(limb([(.0600, .000, -.030, .0130), (.0585, -.016, -.073, .0125), (.0370, -.058, -.1035, .0120), (.010, -.0785, -.1150, .0125)] if male else [(.0570, .000, -.030, .0120), (.0490, -.014, -.066, .0110), (.0265, -.054, -.0945, .0095), (.007, -.0735, -.1060, .0100)]), k=.026)
    A(ell((0, -.0830, -.1075), (.0195, .0125, .0125)) if male else ell((0, -.0790, -.1000), (.0125, .0125, .0115)), k=.018)                                             # chin
    A(ell((.0400, -.0620, -.0290), (.0190, .0185, .0170)), k=.022)                                          # cheek bone
    A(ell((0, -.0735, -.0620), (.0310, .0215, .0240) if male else (.0270, .0205, .0235)), k=.020)                                              # mouth barrel
    A(limb([(.004, -.0865, .0165, .0060), (.024, -.0880, .0205, .0062+.001*m), (.042, -.0775, .0170, .0062), (.055, -.0560, .0060, .0070)]), k=.018)   # brow
    f.cut(ell((.0305, -.0960, .0005), (.0165, .0125, .0120), (0, 0, 14)), .012)                             # socket
    f.cut(ell((.0150, -.0935, -.0040), (.0050, .0080, .0110)), .010)                                        # inner corner
    A(limb([(0, -.0855, .0140, .0062), (0, -.0915, .0000, .0058), (0, -.0985, -.0140, .0064), (0, -.1070, -.0280, .0075)]), k=.012); A(ell((0, -.0870, -.0260), (.0080, .0140, .0150)), k=.010)  # nose, and what joins it to the face
    A(ell((0, -.1085, -.0325), (.0085, .0085, .0072)), k=.006); A(ell((.0100, -.0975, -.0362), (.0063, .0088, .0062), (0, 0, 14)), k=.0055); A(ell((0, -.1015, -.0400), (.0032, .0080, .0030)), k=.004)
    f.cut(ell((.0055, -.1025, -.0412), (.0030, .0050, .0030), (0, 0, 15)), .0022)
    A(ell(EYE, (.0142,)*3), k=.0055)                                                                        # lids over the ball
    if bags: f.add(limb([(.0180, -.0862, -.0072, (.0018 if male else .0012)*bags), (.0310, -.0885-.0003*(m-1), -.0112, (.0026 if male else .0019)*bags), (.0430, -.0820, -.0078, (.0018 if male else .0012)*bags)]), .008-.002*m)        # tired bags
    f.cut(limb([(.0190, -.0900, .0070, .0009), (.0310, -.0915, .0100, .0011), (.0440, -.0830, .0068, .0010)]), .0022)          # lid crease
    f.cut(limb([(.0170, -.0885, -.0110, .0008), (.0300, -.0905, -.0158, .0010 if male else .0007), (.0410, -.0840, -.0135, .0008 if male else .0005)]), .0060-.002*m)       # below the bags
    if up: f.cut(almond(up=up), .0008)
    else: f.cut(limb([(.0180, -.0900, -.0028, .0007), (.0315, -.0905, -.0058, .0008), (.0450, -.0835, -.0030, .0007)]), .0012)   # closed
    f.cut(limb([(.0165, -.0960, -.0345, .0010), (.0225, -.0905, -.0450, .0012), (.0270, -.0835, -.0590, .0010)]), .0060)       # fold beside the mouth
    f.cut(ell((0, -.1010, -.0495), (.0030, .0050, .0060)), .004)                                                                # philtrum
    # lips
    A(limb([(.0225, -.0838, -.0640, .0018), (.0140, -.0915, -.0606, .0036), (.0055, -.0965, -.0580, .0044), (0, -.0968, -.0590, .0042)]), k=.0035)
    A(limb([(.0210, -.0840, -.0655, .0018), (.0120, -.0910, -.0685, .0044), (0, -.0945, -.0697, .0054)]), k=.0035)
    f.cut(ell((0, -.0955, -.0835), (.0150, .0070, .0055)), .008)
    f.cut(limb([(.0236, -.0850, -.0654, .0009, .0009), (.0140, -.0935, -.0640, .0007, .0040), (.0050, -.0970, -.0632, .0006, .0060), (0, -.0970, -.0638, .0006, .0060)], side=(0, 0, 1)), .0012)
    A(limb([(0, .024, -.100, .0500, .050), (0, .030, -.155, .050, .050)]), k=.03)                             # neck
    if male:                                                                                                 # moustache and short beard mass
        A(limb([(.026, -.086, -.066, .0050), (.013, -.0965, -.0530, .0062), (0, -.1000, -.0500, .0060)]), k=.004)
        A(limb([(.0560, -.022, -.074, .0075), (.0360, -.0600, -.1010, .0085), (.010, -.0800, -.1130, .0095)]), k=.012)   # the clumps of the beard are laid on this by beard()
    f.mirror()
    front = lambda P: (P[:, 1] < -.068) & (np.abs(P[:, 0]) < .050) & (P[:, 2] > -.085) & (P[:, 2] < .024)
    s = f.mesh('head', [(front, int(tri*.74)), (lambda P: (P[:, 1] < .0) & (P[:, 2] < .035), int(tri*.20)), (None, int(tri*.06))]).normals(); return s
def eyeball(sg, iris='5C6A5A'):
    """Rings around the view axis: pupil, iris, limbus, white."""
    n = 14; vs = [(0, -ER*1.03, 0)]; fs = []; mats = []; A = [(.0024, 0), (.0056, 1), (.0063, 2), (.0098, 3), (.0121, 3)]
    for q, _ in A:
        for i in range(n): a = 2*math.pi*i/n; vs.append((q*math.cos(a), -math.sqrt(max(ER*ER-q*q, 0)), q*math.sin(a)))
    for i in range(n): fs.append((0, 1+i, 1+(i+1) % n)); mats.append(0)
    for k in range(1, len(A)):
        for i in range(n): a, b = 1+(k-1)*n+i, 1+(k-1)*n+(i+1) % n; fs.append((a, a+n, b+n, b)); mats.append(A[k][1])
    o = mesh('eye', vs, fs, 'ink', True); me = o.data; me.materials.clear()
    for nm, h in (('pupil', '08090A'), ('iris'+iris, iris), ('limbus', '2B312E'), ('sclera', 'C9C5BF')): me.materials.append(mat(nm, h, 'gloss'))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum((f_.normal.y for f_ in bm.faces)) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set('material_index', mats); me.transform(Matrix.Translation((EYE.x*sg, EYE.y, 0))@Matrix.Rotation(math.radians(sg*3), 4, 'Z')); return o
def strip(name, pts, rs, m, n=5, flat=.5):
    """Tapered closed tube, elliptical (flat = thickness ratio), points outwards along -Y."""
    P = spline([(*p, q) for p, q in zip(pts, rs)], 3); vs = []; fs = []; K_ = len(P)
    for j in range(K_):
        c = V(P[j][:3]); t = V(P[min(j+1, K_-1)][:3])-V(P[max(j-1, 0)][:3]); t.normalize(); u = V((0, -1, 0)); u = (u-t*u.dot(t)).normalized(); w = t.cross(u); q = max(P[j][3], .0002)
        for i in range(n): a = 2*math.pi*i/n; vs.append(tuple(c+w*q*math.cos(a)+u*q*flat*math.sin(a)))
    for j in range(K_-1):
        for i in range(n): a, b = j*n+i, j*n+(i+1) % n; fs.append((a, b, b+n, a+n))
    fs += [tuple(range(n)), tuple((K_-1)*n+i for i in range(n))]; o = mesh(name, vs, fs, m, True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def brows_lashes(up=.0050, hair='brow_hair', worry=.0030, thick=1., colours=('4A372C', '17100E')):
    o = []
    for sg in (1, -1):
        o.append(strip('brow', [(sg*.0135, -.0935, .0165+worry*.6), (sg*.0240, -.0950, .0212+worry*.2), (sg*.0370, -.0890, .0222-worry*.3), (sg*.0475, -.0765, .0160-worry*.7)], [.0024*thick, .0030*thick, .0024*thick, .0006], hair, 5, .55))
        pts = []
        for u in np.linspace(-.97, 1.03, 6):
            c = max(1-u*u, 0); x = EYE.x+u*.0142; z = up*c**.62*(1-.10*u)+.0008*u+.0004 if up else -.0028-.0030*c; y = EYE.y-math.sqrt(max(.0144**2-(x-EYE.x)**2-z*z, 1e-9))-.0002; pts.append((sg*x, y, z))
        o.append(strip('lash', pts, [.0005, .0008, .0010, .0011, .0012, .0005], 'lash', 4, 1.))
        for q, h, a in zip(o[-2:], colours, (.30, 0)): n = len(q.data.vertices); set_tint(q, lin(h)[None]*(1+a*np.sin(np.arange(n)*2.4+np.arange(n)//5))[:, None], 'matte')
    return o
def hat(ribs=24, rows=5, slouch=.012, z0=.034, tilt=-.42):
    """Knitted cap: turned-up ribbed brim, soft crown leaning back."""
    n = ribs*2; vs = []; prof = [(.0790, .0975, 0), (.0860, .1045, .001), (.0885, .1070, .012), (.0880, .1065, .026), (.0850, .1035, .031), (.0815, .1000, .0305)]
    c = V((0, .013, 0))
    for (rx, ry, h) in prof:
        for i in range(n):
            a = 2*math.pi*i/n; k = 1+(.012 if i % 2 else -.012)*(1 if h < .0305 else .4); y = ry*math.sin(a)*k; vs.append((rx*math.cos(a)*k, c.y+y, z0+h+tilt*(y+.095)*(.5+.5*min(1, max(0, (y+.095)/.10)))))
    top = [(1-math.cos(math.pi/2*(1-j/rows)), j/rows) for j in range(1, rows)]
    for j in range(1, rows):
        t = j/rows; q = math.cos(math.pi/2*t)**.72; h = .031+.066*math.sin(math.pi/2*t)
        for i in range(n):
            a = 2*math.pi*i/n; k = 1+(.007 if i % 2 else -.007)*(1-t)+.012*t*math.sin(a*3+.7); y = .1000*math.sin(a)*q*k; vs.append((.0820*math.cos(a)*q*k+.004*t, c.y+y+slouch*t*t*1.5, z0+h+tilt*(y+.095)*(.5+.5*min(1, max(0, (y+.095)/.10)))*(1-t)))
    R_ = len(prof)+rows-1; vs.append((.004, c.y+slouch*1.5, z0+.0985+tilt*.02)); fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(R_-1) for i in range(n)]+[((R_-1)*n+i, (R_-1)*n+(i+1) % n, len(vs)-1) for i in range(n)]
    o = mesh('hat', vs, fs, 'fabric_wool', True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o, n, len(prof)
def hair(tri):
    """Shoulder length hair, flat locks from under the cap."""
    f = Field((-.115, -.118, -.215), (.115, .125, .06), .0019); rnd = np.random.RandomState(4)
    for sg in (1, -1):
        f.add(limb([(sg*.066, .020, .030, .020, .050), (sg*.071, .022, -.040, .019, .050), (sg*.066, .024, -.105, .018, .046), (sg*.058, .020, -.165, .016, .040)], side=(1, 0, 0), n=3), .004)   # mass behind the cheek
        L_ = [(-.046, .067, .010, .000), (-.034, .072, .011, .002), (-.018, .076, .012, -.004), (.004, .078, .013, .003), (.030, .076, .013, -.002), (.056, .068, .013, .002)]
        for i, (y, x, w, dx) in enumerate(L_):
            j = rnd.uniform(-1, 1, 6); e = -.150-.020*j[0]-.012*(i > 1); x *= sg
            f.add(limb([(x, y, .040, .0045, w), (x+sg*.004, y+.002*j[1], -.015, .0058, w), (x+sg*(.002+dx), y-.004+.004*j[2], -.070, .0060, w*1.0), (x-sg*.008+.004*j[3], y-.010+.004*j[4], -.118, .0055, w*.85), (x-sg*.012+.005*j[5], y-.020, e, .0018, .0030)], side=(1, 0, 0), n=3), .0022)
    f.add(limb([(0, .088, .02, .060, .020), (0, .094, -.05, .058, .020), (0, .088, -.12, .052, .018), (0, .080, -.180, .040, .012)], side=(1, 0, 0), n=3), .004)
    for x0, x1, x2, y1, z2 in ((.034, .041, .0530, -.0900, -.034), (.046, .0545, .0610, -.0755, -.052), (-.038, -.047, -.0575, -.0850, -.044), (-.050, -.0580, -.0635, -.0700, -.066), (-.022, -.030, -.0420, -.0955, -.004)):
        f.add(limb([(x0, -.080, .050, .0052, .0026), (x1, y1, .020, .0042, .0026), ((x1+x2)/2+.002*np.sign(x1), y1+.006, (.020+z2)/2, .0034, .0024), (x2, y1+.014, z2, .0008, .0008)], side=(1, 0, 0), n=4), .001)
    return f.mesh('hair', tri).normals()
SK = dict(base=lin('CDA08A'), rose=lin('BE7568'), lip=lin('A0625A'), bag=lin('9C7C80'), dark=lin('4A2C28'), cold=lin('B9A3A0'))
def skin_tint(P, N, k=SK, rose=1.):
    ax = np.abs(P[:, 0]); g = lambda x, y, z, r: np.exp(-(((ax-x)/r[0])**2+((P[:, 1]-y)/r[1])**2+((P[:, 2]-z)/r[2])**2))
    c = np.repeat(k['base'][None], len(P), 0); c = blend(c, k['cold'], .55*sstep(-.06, -.115, P[:, 2])+.3*sstep(.02, .05, P[:, 2]))
    c = blend(c, k['rose'], rose*(.75*g(.040, -.075, -.030, (.020, .03, .016))+.9*g(0, -.110, -.033, (.013, .014, .012))+.30*g(0, -.085, -.105, (.018, .02, .014))))
    c = blend(c, k['bag'], .75*g(.031, -.088, -.0115, (.017, .012, .0055))+.45*g(.031, -.088, .0080, (.018, .014, .0055))+.5*g(.0165, -.085, -.001, (.004, .012, .006)))
    zc = -.0636-.0012*(ax/.02)**2; up = P[:, 2] > zc; w = np.clip(1-(ax/.0238)**2, 0, 1)
    lipz = np.where(up, (P[:, 2]-zc)/(.0085*w**.6+.0004), (zc-P[:, 2])/(.0112*w**.6+.0004)); lp = (P[:, 1] < -.080)*(ax < .0236)*sstep(1.12, .80, lipz)
    c = blend(c, k['lip'], .92*lp); inner = (P[:, 1] > -.0915+.42*np.clip(ax-.004, 0, 1))*(np.abs(P[:, 2]-zc) < .0035)*(ax < .023)*(P[:, 1] < -.05); c = blend(c, k['dark'], .85*inner)
    nost = g(.0055, -.103, -.0408, (.0026, .0045, .0022)); c = blend(c, k['dark'], .8*nost)
    lid = np.sqrt((ax-EYE.x)**2+(P[:, 1]-EYE.y)**2+P[:, 2]**2); c = blend(c, lin('8E5F58'), .8*(lid < .0137)*(P[:, 1] < -.07)); return c

def frost_tint(P, N):
    k = dict(SK, base=lin('B9AEAC'), rose=lin('AE8F93'), lip=lin('7E6F7E'), bag=lin('8C8391'), cold=lin('AEB2BE')); c = skin_tint(P, N, k, .7); ax = np.abs(P[:, 0])
    beard = sstep(-.046, -.056, P[:, 2]-.5*np.maximum(ax-.030, 0)*1.6)*sstep(.020, .028, ax+np.abs(P[:, 2]+.0655)*3.0)*(P[:, 1] < .012)*(P[:, 2] > -.128); c = blend(c, lin('453932'), .93*beard)
    ice = sstep(.1, .9, np.sin(P[:, 0]*310+P[:, 1]*90)*np.sin(P[:, 2]*270+P[:, 0]*120)+.5*N[:, 2]); return blend(c, lin('D3DEEA'), .10*beard*ice+.45*(1-beard)*sstep(.25, .95, N[:, 2])+.12+.30*sstep(.35, 1., np.sin(P[:, 0]*190+P[:, 2]*70)*np.sin(P[:, 2]*160-P[:, 1]*120))*(P[:, 1] < -.04)*(1-beard))

# ---- a small living face for tess and the figure in the cell: jaw, lids, brows, corners of the mouth
def face_bones(r, E0):
    W = lambda x, y, z: V((x, y, z))+E0; r.bone('jaw', 'head', W(0, .000, -.030), W(0, -.080, -.100))
    for s, m in (('l', 1), ('r', -1)):
        e = W(EYE.x*m, EYE.y, 0); r.bone('eye_'+s, 'head', e, e+V((0, -.03, 0)), up=(0, 0, 1)).bone('lid_'+s, 'head', e, e+V((0, -.028, .006)), up=(0, 0, 1))
        b = W(.018*m, -.088, .019); r.bone('brow_'+s, 'head', b, b+V((.028*m, .010, 0)), up=(0, 0, 1)); c = W(.0225*m, -.080, -.065); r.bone('corner_'+s, 'head', c, c+V((.010*m, .012, 0)), up=(0, 0, 1))
def face_weights(hd, E0, neck=True):
    """hd already stands in body space. The first rows are the ones tess always had; brows and corners take their share from head and jaw."""
    Q = hd.P-np.array(E0); x, y, z = Q.T; ax = np.abs(x); L = x > 0; th = sstep(.018, .034, ax); nk = sstep(-.105, -.130, z)*sstep(-.070, -.040, y)*neck
    jw = (sstep(-.0618, -.0658, z)*(1-th)+sstep(-.050, -.085, z)*th)*sstep(.012, -.040, y)*sstep(-.128, -.108, z)
    ld = np.sqrt((ax-EYE.x)**2+(y-EYE.y)**2+z**2); lw = sstep(.0172, .0146, ld)*sstep(.0112, .0072, z)*(z > 0)*(y < EYE.y+.002)*sstep(.0168, .0140, np.abs(ax-EYE.x)); free = 1-lw
    bw = .9*np.exp(-(((ax-.030)/.0185)**4+((z-.0205)/.0095)**2))*(y < -.050)*free; cw = .85*np.exp(-(((ax-.0225)/.0095)**2+((z+.065)/.0105)**2))*(y < -.055)*free
    A = np.stack([jw*free*(1-cw), nk*free, lw*L, lw*~L, bw*L, bw*~L, cw*L, cw*~L], 1); A = np.concatenate([np.clip(1-A.sum(1, keepdims=True), 0, 1), A], 1); A /= A.sum(1, keepdims=True)
    hd.set_w(['head', 'jaw', 'neck', 'lid_l', 'lid_r', 'brow_l', 'brow_r', 'corner_l', 'corner_r'], hd.smooth(A, 1))
def mimic(p, jaw=0, smile=0, brow=0, worry=0, pout=0):
    """jaw in degrees; smile, brow (up), worry (inner ends up) and pout from -1 to 1."""
    p.r('jaw', x=jaw)
    for s, m in (('l', 1), ('r', -1)):
        p.move('corner_'+s, x=m*(.0026*smile-.0030*pout), y=.0014*smile-.0012*pout, z=.0024*smile-.00046*jaw); p.move('brow_'+s, x=-m*.0010*max(0, worry), z=.0040*brow+.0010*worry); p.r('brow_'+s, y=m*9*worry)
    return p

# ---- hair with a centre part, combed over the skull and hanging on the coat
_COMB = [[(0, -.0715, .0765), (.030, -.0690, .0640), (.0600, -.0480, .0300), (.0700, -.0380, -.018), (.0690, -.0420, -.075), (.0600, -.0540, -.120), (.0520, -.0600, -.165)],
         [(0, -.0450, .1050), (.036, -.0340, .0960), (.0690, -.0180, .0500), (.0785, -.0080, -.010), (.0800, -.0140, -.070), (.0780, -.0260, -.115), (.0760, -.0360, -.152)],
         [(0, -.0100, .1200), (.040, .0000, .1080), (.0730, .0120, .0600), (.0810, .0200, .000), (.0830, .0220, -.060), (.0840, .0220, -.100), (.0880, .0200, -.135)],
         [(0, .0300, .1200), (.030, .0500, .1040), (.0540, .0740, .0600), (.0620, .0840, .000), (.0620, .0860, -.060), (.0620, .0940, -.105), (.0640, .1060, -.142)],
         [(0, .0600, .1120), (-.002, .0900, .0880), (-.003, .1060, .0500), (-.003, .1100, .000), (-.003, .1040, -.060), (-.003, .1060, -.105), (-.003, .1180, -.145)]]
def parted_hair(hd, coat, E0, seed=5, cols=30, rows=17, nlocks=64, dark='2A1D17', light='6A4E3B', grey=.15):
    """Two combed sheets (outside and lining) and loose locks on them. Returns the object and the points of the hair line, for the shadow on the skin."""
    from mathutils.bvhtree import BVHTree
    tree = lambda o: BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]); TH, TC_ = tree(hd.o), tree(coat.o); rnd = np.random.RandomState(seed); G = np.array(_COMB)
    def path(u, n):
        a = u*4; i = min(int(a), 3); f = a-i; f = f*f*(3-2*f)*.4+f*.6; return np.array(spline([tuple(q) for q in G[i]*(1-f)+G[i+1]*f], (n-1)//6+1))[np.linspace(0, ((n-1)//6+1)*6, n).round().astype(int)]
    def lay(p, off, t):
        q = V(p)+E0; loc, nn, _, d = TH.find_nearest(q); sd = (q-loc).dot(nn)
        if t < .38 or sd < off: k = 1 if sd < off else sstep(.38, .22, t); q = q.lerp(loc+nn*off, float(k))
        loc, nn, _, d = TC_.find_nearest(q)
        if d < .05 and (q-loc).dot(nn) < off: q = loc+nn*off
        return q
    vs, fs, cs = [], [], []; D, Lt, Gy = lin(dark), lin(light), lin('8B8A8C'); line = []
    def colour(k, t): c = D+(Lt-D)*k; c = c+(Gy-c)*grey*(.5+.5*math.sin(k*37)); return c*(.72+.28*float(sstep(0, .08, t)))
    for sg in (1, -1):
        jit = rnd.uniform(-1, 1, (cols, 4)); O, I = [], []
        for c in range(cols):
            u = c/(cols-1); P = path(u, rows); P[-1, 2] += .011*jit[c, 0]; P[-2, 2] += .004*jit[c, 0]
            for j in range(rows):
                t = j/(rows-1); rid = (.0016*(1 if c % 2 else -1)+.0010*jit[c, 1])*float(sstep(0, .2, t))*(0 < c < cols-1); q = lay(((P[j][0] if j or u > .8 else .0007)*sg, P[j][1], P[j][2]), .0012+.0058*float(sstep(0, .22, t))+rid, t); O.append(len(vs)); vs.append(tuple(q)); cs.append(colour(float(np.clip(.42+.36*jit[c, 2]+.12*math.sin(t*9+c), 0, 1)), t))
                if c == 0 and t < .5: line.append(tuple(q))
        J0 = int(rows*.36)
        for c in range(cols):
            for j in range(J0, rows): q = V(vs[O[c*rows+j]]); o = V((0, .015, 0))+E0; dd = V((q.x-o.x, q.y-o.y, 0)).normalized()*(.0075 if j < rows-1 else .001); I.append(len(vs)); vs.append(tuple(q-dd)); cs.append(D*.35)
        m = rows-J0; F1 = [(O[c*rows+j], O[(c+1)*rows+j], O[(c+1)*rows+j+1], O[c*rows+j+1]) for c in range(cols-1) for j in range(rows-1)]; F2 = [(I[c*m+j], I[c*m+j+1], I[(c+1)*m+j+1], I[(c+1)*m+j]) for c in range(cols-1) for j in range(m-1)]
        F2 += [(O[c*rows+rows-1], O[(c+1)*rows+rows-1], I[(c+1)*m+m-1], I[c*m+m-1]) for c in range(cols-1)]+[(O[J0+j], O[J0+j+1], I[j+1], I[j]) for j in range(m-1)]; fs += [f_ if sg < 0 else f_[::-1] for f_ in F1+F2]
    def lock(P, w, k, flat=.30, n=4, t0=0.):
        q0 = len(vs); K_ = len(P)
        for j in range(K_):
            c = P[j]; d = (P[min(j+1, K_-1)]-P[max(j-1, 0)]).normalized(); o = c-E0; nn = V((o.x, o.y-.014, max(0, o.z-.02))).normalized(); nn = (nn-d*nn.dot(d)).normalized(); sd = d.cross(nn); t = j/(K_-1); q = w*float(sstep(-.02, .22, t))*(1-t**2.2)*(1-.25*t)+.0003
            for i in range(n): a = 2*math.pi*i/n; vs.append(tuple(c+sd*q*math.cos(a)+nn*q*flat*math.sin(a))); cs.append(colour(min(1, max(0, k+(.10 if i == 1 else -.06))), t0+t))
        fs.extend([(q0+j*n+i, q0+j*n+(i+1) % n, q0+(j+1)*n+(i+1) % n, q0+(j+1)*n+i) for j in range(K_-1) for i in range(n)]+[tuple(range(q0, q0+n))[::-1], tuple(range(q0+(K_-1)*n, q0+K_*n))])
    for i in range(nlocks):
        sg = 1 if i % 2 else -1; u = min(.97, max(.0, (i+.5)/nlocks+rnd.uniform(-.02, .02))); a = rnd.uniform(.0, .42); P = path(u, 19); j = rnd.uniform(-1, 1, 6); Q = []
        for n_ in range(int(a*18), 19, 2 if i % 3 else 1): t = n_/18; b = P[n_]; h = float(sstep(.45, 1, t)); Q.append(lay((sg*max(.001, b[0]+.004*j[0]*h+.002*math.sin(t*7+j[1]*3)*h), b[1]+.005*j[2]*h, b[2]-(.018*h*j[3] if t > .8 else 0)), .0040+(.0050+.0020*abs(j[4]))*float(sstep(a, a+.22, t)), t))
        lock(Q, .0042+.0036*rnd.rand(), .42+.30*j[5], t0=a)
    for sg, z1, x1 in ((1, -.060, .0530), (-1, -.090, .0560)):                              # wet strands that stick to the face
        Q = [lay((sg*x, y, z), .0030, .5) for x, y, z in spline([(.022, -.078, .068), (.045, -.072, .046), (x1+.003, -.068, .012), (x1+.004, -.072, z1*.5), (x1, -.066, z1)], 3)]; lock([Q[0]]+[(Q[i-1]+Q[i]*2+Q[i+1])/4 for i in range(1, len(Q)-1)]+[Q[-1]], .0019, .35, .5, 3)
    o = mesh('hair', vs, fs, 'brow_hair', True); set_tint(o, np.array(cs), 'matte'); return o, np.array(line)

def beard(hd, seed=11):
    """Clumps of a full beard and moustache frozen stiff, dark at the root, white with ice at the end, and thin icicles. Head space; returns one object and its colours."""
    from mathutils.bvhtree import BVHTree
    T = BVHTree.FromPolygons([tuple(v.co) for v in hd.o.data.vertices], [tuple(q.vertices) for q in hd.o.data.polygons]); rnd = np.random.RandomState(seed); vs, fs, cs = [], [], []; DK, IC, MID = lin('43362F'), lin('DCE6EE'), lin('8D8783')
    def clump(p, d, L, w, ice, flat=.55, n=5, drop=.35):
        loc, nn, _, _ = T.find_nearest(V(p)); d = (V(d)+nn*.30).normalized(); q0 = len(vs); c = loc-nn*.0030
        for j, (t, k) in enumerate(((0, .85), (.35, 1.), (.72, .70), (1., .06))):
            q = c+d*L*t+V((0, 0, -drop*L*t*t))+nn*.0045*math.sin(math.pi*min(1, t*1.1)); u = d.cross(nn).normalized(); a0 = rnd.uniform(0, 1)
            for i in range(n): a = 2*math.pi*(i+a0*.3)/n; vs.append(tuple(q+u*w*k*math.cos(a)+nn*w*k*flat*math.sin(a))); m = min(1, max(0, (t-.55+ice)*1.5)); c_ = DK+(MID-DK)*min(1, m*1.6); cs.append((c_+(IC-c_)*max(0, m*1.5-.40))*rnd.uniform(.88, 1.08))
        fs.extend([(q0+j*n+i, q0+j*n+(i+1) % n, q0+(j+1)*n+(i+1) % n, q0+(j+1)*n+i) for j in range(3) for i in range(n)]); fs.append(tuple(q0+3*n+i for i in range(n)))
    for sg in (1, -1):
        for row, (z0, zc, y0, L, nr) in enumerate(((-.050, -.074, -.093, .030, 8), (-.062, -.086, -.090, .034, 9), (-.078, -.099, -.086, .038, 9), (-.092, -.112, -.080, .042, 8), (-.100, -.120, -.066, .036, 5))):   # from the ear down to the chin, upper rows over the lower
            for i in range(nr):
                t = (i+.35+rnd.uniform(-.25, .25))/nr; x = .064*t if row > 1 else (.027 if row == 0 else .019)+.040*t; x = max(.002, x); y = y0+.080*(x/.064)**2.2; z = (zc if row > 1 else z0)+.030*(x/.064)**2+rnd.uniform(-.003, .003)
                clump((sg*x, y, z), (sg*(.10+.5*x/.064)+rnd.uniform(-.15, .15), -.28+.35*x/.064, -1), L*rnd.uniform(.8, 1.2)*(1.20-.50*x/.064), .0088*rnd.uniform(.8, 1.15), rnd.uniform(.02, .34), .42, 4)
        for i in range(7): t = (i+.5)/7; clump((sg*(.002+.026*t), -.102+.018*t*t, -.0510-.010*t*t), (sg*(.35+.9*t), -.10, -1+.25*t), .0150+.008*t, .0043, .30+.15*rnd.rand(), .7)          # moustache, white with frozen breath
        for i in range(5): t = i/4; clump((sg*(.0135+.034*t), -.0935+.017*t*t, .0185+.004*math.sin(t*3)-.002), (sg*1, .15, .12-.35*t), .012, .0030, .35, .7, 4, .1)                          # brows
        for i in range(5): t = i/4; clump((sg*(.0665-.004*t), .002-.012*t, -.012-.052*t), (sg*.1, -.25, -1), .026, .0080, -.10+.1*rnd.rand(), .4, 4)          # side whiskers, up into the hat
    for x, y, z, L in ((.004, -.099, -.060, .022), (-.010, -.097, -.061, .017), (.017, -.093, -.063, .013), (-.004, -.090, -.118, .030), (.013, -.088, -.114, .021), (-.018, -.084, -.112, .025)): clump((x, y, z), (0, -.12, -1), L, .0024, 1.2, 1., 5, 0)   # icicles
    o = mesh('beard', vs, fs, 'brow_hair', True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o, np.clip(np.array(cs), 0, 1)
