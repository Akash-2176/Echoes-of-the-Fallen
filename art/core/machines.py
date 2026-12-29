# The big things of Area 4, The Core. ONLY=name[,name] sh art/build.sh core/machines
# Front is -Y (+Z in the game), origin on the floor in the middle. Moving parts are own nodes with their turning point as origin; rotation 0 is what the model shows.
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','deep')); from _deepkit import *
from _deepkit import _lab
from mathutils import Matrix,Euler,Vector
MORE=(('amber_tube_glow','FF9A3C','glow'),('amber_core_glow','FFB45E','glow'),('lamp_red_off','5A1F1A','gloss'),('mach_paint','5E6A66','gloss'),('mach_dark_paint','3A4345','gloss'),('mach_blue_paint','47596A','gloss'),('tape_brown_ink','2E1C12','gloss'),('band_red_paint','8E2F26','gloss'),('band_blue_paint','35597C','gloss'),('band_yellow_paint','B08A35','gloss'),('insul_porcelain','4A2A20','gloss'),('fabric_rag','6E5B4A','matte'),('fabric_overall','3F4F5E','matte'),('leather_boot','2A211B','gloss'),('ceramic_porcelain','C6BEA9','gloss'),('copper_bar','8A5A3C','metal'),('growth_a_ink','6E3C14','gloss'),('growth_b_ink','8C5118','gloss'),('growth_tip_ink','C98A48','gloss'),('conc_plaster','C9C5B8','matte'),('conc_mould','A9A498','matte'),('wood_reel','7A6248','matte'),('wood_reel_b','6A5440','matte'),('rust_deep','4A3022','matte'),('locker_paint','5C7078','gloss'),('locker_b_paint','566A62','gloss'),('cart_red_paint','6E2C26','gloss'))
def N_(ao=.6,dust=.35,low=.15): g=new(ao,dust,low); [mat(*k) for k in MATS+MORE]; return g
def cir(r,n,z=0,c=(0,0),a0=0.): return [(c[0]+r*math.cos(a0+2*math.pi*i/n),c[1]+r*math.sin(a0+2*math.pi*i/n),z) for i in range(n)]
def ringx(g,at,R,r,m,n=20,k=6,ax='Y'):   # hoop with its axis along ax
    x,y,z=at; P=[]
    for i in range(n): t=2*math.pi*i/n; a,b=R*math.cos(t),R*math.sin(t); P.append((x+a,y,z+b) if ax=='Y' else (x+a,y+b,z) if ax=='Z' else (x,y+a,z+b))
    g.pipe(P,r,m,k,closed=True)
def bolts(g,at,R,k,ax='Y',s=-1,r=.012,m='steel_worn',a0=.3):
    for i in range(k):
        t=a0+2*math.pi*i/k; a,b=R*math.cos(t),R*math.sin(t); n={'X':(s,0,0),'Y':(0,s,0),'Z':(0,0,s)}[ax]; x,y,z=at; p=(x+a,y,z+b) if ax=='Y' else (x+a,y+b,z) if ax=='Z' else (x,y+a,z+b); g.lathe([(r,0),(r*.9,s*r*.8)] if s>0 else [(r*.9,-r*.8),(r,0)],p,m,6,ax,cap=(s<0,s>0),smooth=False)
def disc(g,at,n,r,m,k=14):
    n=Vector(n).normalized(); t=n.cross(Vector((0,0,1)) if abs(n.z)<.9 else Vector((1,0,0))).normalized(); b=n.cross(t); at=Vector(at); g.add([at+t*r*math.cos(2*math.pi*i/k)+b*r*math.sin(2*math.pi*i/k) for i in range(k)],[tuple(range(k))],m)
def tube(g,P,R,m,k=7,lump=0.,q=None):   # pipe that gets thinner; closed at both ends
    P=[Vector(p) for p in P]; rows=[]; a=None
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=(a-d*a.dot(d)).normalized() if a else d.cross(Vector((.3,.2,1)) if abs(d.z)<.9 else Vector((1,0,0))).normalized(); b=d.cross(a); rows.append([p+(a*math.cos(t)+b*math.sin(t))*R[i]*(1+(q.uniform(-lump,lump) if q else 0)) for t in [2*math.pi*j/k for j in range(k)]])
    g.strip([r+[r[0]] for r in rows],m,True); g.add(rows[0][::-1],[tuple(range(k))],m); g.add(rows[-1],[tuple(range(k))],m)
def flange(g,at,r,ax='Z',m='steel_dark',t=.03,k=8):
    g.lathe([(r*1.7,-t),(r*1.7,t)],at,m,16,ax,cap=(1,1)); x,y,z=at; d={'X':(t,0,0),'Y':(0,t,0),'Z':(0,0,t)}[ax]; [bolts(g,tuple(a+s*b for a,b in zip(at,d)),r*1.38,k,ax,s,min(.016,r*.16)) for s in(-1,1)]
def dial(g,at,R,rim='steel_dark',tilt=0.,unit=None,size=1.):
    """Round scale 0 to 6 facing -Y (leaning back by tilt): number 0 low left, 3 on top, 0.6 rad apart."""
    M=Euler((-tilt,0,0)).to_matrix(); o=Vector(at); P=lambda u,v,w=0:o+M@Vector((u,-w,v)); k=24; A=[2*math.pi*i/k for i in range(k)]
    g.strip([[P(R*1.10*math.cos(t),R*1.10*math.sin(t),-.06) for t in A],[P(R*1.10*math.cos(t),R*1.10*math.sin(t),.022) for t in A],[P(R*1.0*math.cos(t),R*1.0*math.sin(t),.022) for t in A],[P(R*.98*math.cos(t),R*.98*math.sin(t),.004) for t in A]],rim,True,True); g.add([P(R*.99*math.cos(t),R*.99*math.sin(t),.004) for t in A],[tuple(range(k))],'dial_face')
    S=Sheet(g,P(0,0,.0048),M@Vector((1,0,0)),M@Vector((0,0,1)),2*R,2*R); S.l=.0003
    for i in range(31):
        t=math.pi/2+1.8-.12*i; big=i%5==0; r0,r1=R*(.72 if big else .80),R*.90; w=R*(.018 if big else .008); c,s=math.cos(t),math.sin(t); S.fill([(r0*c+s*w,r0*s-c*w),(r1*c+s*w,r1*s-c*w),(r1*c-s*w,r1*s+c*w),(r0*c-s*w,r0*s+c*w)],'ink')
        if big: S.type(str(i//5),R*.54*c,R*.54*s-R*.09,R*.19,'ink',mono=False,align='C',bold=.17,wob=0)
    if unit: S.type(unit,0,-R*.62,R*.11,'ink_soft',mono=False,align='C',bold=.15,wob=0)
    return P,M
def dial_needle(name,at,R,tilt=0.,m='ink_red'):
    q=G(); t=math.pi/2+1.8; c,s=math.cos(t),math.sin(t); f=lambda u,v,w:(u*c-v*s,-w,u*s+v*c); q.add([f(-R*.20,-R*.045,.013),f(-R*.20,R*.045,.013),f(R*.80,R*.012,.013),f(R*.80,-R*.012,.013)][::-1],[(0,1,2,3)],m); q.lathe([(0,-.019),(R*.07,-.018),(R*.09,-.006)],(0,0,0),'black_crackle',8,'Y'); o=q.obj(name,(0,0,0)); o.location=at; o.rotation_euler=(-tilt,0,0); return o
def plinth(g,w,d,h,m='conc_c',z=0): g.box((w,d,h),(0,0,z+h/2),m,b=.02,cut=.5)
def rustspots(g,pts,seed=1,m='rust_spot'):
    q=random.Random(seed)
    for p,n in pts: blot(g,p,n,q.uniform(.012,.045),m,8,int(q.random()*999),q.uniform(.6,1.5),.0015)
def facespots(g,x0,x1,z0,z1,y,k,seed=1,m='rust_spot'): q=random.Random(seed); rustspots(g,[((q.uniform(x0,x1),y,q.uniform(z0,z1)),(0,-1,0)) for _ in range(k)],seed,m)

def core_heart():
    g=N_(1.2,.30,.2); q=random.Random(5); W=1.2
    # base: a round machine room of its own, panels and doors all round
    g.lathe([(1.20,0),(1.20,.10),(1.12,.14),(1.12,.92),(1.18,.96),(1.18,1.04),(.95,1.10),(.78,1.12)],(0,0,0),'mach_dark_paint',24)
    for i in range(12):
        a=2*math.pi*i/12-math.pi/2; u=Vector((math.cos(a),math.sin(a),0)); t=Vector((-u.y,u.x,0)); R_=(0,0,a+math.pi/2); c=u*1.105
        g.box((.50,.04,.66),tuple(c+Vector((0,0,.53))),('mach_paint','cab_grey','mach_paint')[i%3],rot=R_,b=.012); 
        if i%3==0:
            for k in range(5): g.box((.36,.012,.018),tuple(u*1.128+Vector((0,0,.34+.07*k))),'ink_dark',rot=R_)
        elif i%3==1:
            for k in range(3): p=u*1.13+t*(-.14+.14*k)+Vector((0,0,.68)); g.pipe([p,p+u*.03],.045,'steel_dark',10); disc(g,p+u*.031,u,.040,'dial_face'); g.pipe([p+u*.032,p+u*.032+t*.02*(k-1)+Vector((0,0,.03))],.003,'ink_red',3)
            for k in range(6): p=u*1.128+t*(-.17+.068*k)+Vector((0,0,.42)); g.pipe([p,p+u*.035],.014,'bakelite_plastic',6)
        else:
            for s in(-1,1): p=u*1.128+t*s*.19; g.box((.02,.02,.08),tuple(p+Vector((0,0,.53))),'steel_worn',rot=R_)
            blot(g,u*1.127+t*.05+Vector((0,0,.5)),u,.05,'rust_spot',9,i,1.3,.001)
        for s in(-1,1): 
            for zz in(.24,.82): screw(g,u*1.126+t*s*.225+Vector((0,0,zz)),u,.010,'steel_worn')
    # the spine at the back, the breastbone in front, ribs between them: a chest three metres high
    def prof(z): f=max(0,min(1,(z-1.1)/5.4)); return .72+.46*math.sin(math.pi*min(1,f*1.12+.06))**.8
    for z0,z1 in((1.1,6.75),): 
        g.box((.34,.26,z1-z0),(0,1.0,(z0+z1)/2),'mach_dark_paint',b=.03,cut=1.1); [g.box((.46,.34,.10),(0,1.0,1.35+.40*k),'steel_worn',b=.02) for k in range(14)]
        g.pipe([(0,-prof(1.7)*1.0,1.50),(0,-prof(2.0)*1.0,1.95),(0,-prof(3.0)*1.02,3.0),(0,-prof(4)*1.02,4.0),(0,-prof(5)*.98,5.0)],.075,'steel_dark',8)
    for i in range(9):
        zf=1.95+.40*i; r=prof(zf); 
        for s in(-1,1):
            P=[]
            for k in range(11): t=k/10; a=math.pi/2-math.pi*t; x=s*math.cos(a)*r*1.0; y=math.sin(a)*(r*1.0 if t>.5 else 1.0-(1-r)*t*2); P.append((x,y,zf+.42*math.cos(math.pi*t*.5)-.42*t*.35))
            g.pipe(P,.052-.0015*i,'steel_worn',7); p=Vector(P[4]); g.pipe([p-Vector((0,0,.07)),p+Vector((0,0,.07))],.066,'steel_dark',7)
            if i in(1,4,7): cable(g,[Vector(P[2])*1.03,Vector(P[3])*1.10+Vector((0,0,-.35)),Vector(P[2])*1.08+Vector((0,0,-.9)),Vector(P[1])*1.05+Vector((0,0,-1.3))],.022,'rubber',5,3)
    # the glass column with the light in it
    for z in(1.12,3.02,4.92,6.72): g.lathe([(.60,-.06),(.66,-.05),(.66,.05),(.60,.06),(.50,.06),(.50,-.06)],(0,0,z),'steel_dark',20)
    for z0,z1 in((1.18,2.96),(3.08,4.86),(4.98,6.66)): g.lathe([(.52,0),(.52,z1-z0)],(0,0,z0),'glass',20); [g.pipe([(.60*math.cos(a),.60*math.sin(a),z0-.06),(.60*math.cos(a),.60*math.sin(a),z1+.06)],.014,'brass',6) for a in(.6,1.65,2.7,3.75,4.8,5.85)]
    # head: collar, insulators, cable ends reaching for the ceiling
    g.lathe([(.66,6.78),(.95,6.86),(1.0,6.95),(1.0,7.10),(.80,7.20),(.50,7.24),(.50,7.36),(.0,7.38)][::1],(0,0,0),'mach_dark_paint',20)
    for i in range(8):
        a=2*math.pi*(i+.5)/8; x,y=.74*math.cos(a),.74*math.sin(a); g.lathe([(.06,7.18),(.075,7.21),(.05,7.235),(.07,7.265),(.045,7.29),(.062,7.32),(.035,7.35)],(x,y,0),'ceramic_porcelain',8); g.pipe([(x,y,7.34),(x*1.02,y*1.02,7.5)],.030,'rubber',6)
    # magnetic drums: three rings that turn, tape shining on them, heads that touch it stand still
    for i,(z,r,h) in enumerate(((1.36,.86,.26),(5.62,.90,.30),(6.36,.84,.22))):
        w=G(); w.lathe([(r-.16,-h/2),(r-.02,-h/2),(r,-h/2+.02),(r,-h/2+.035),(r-.022,-h/2+.045),(r-.022,h/2-.045),(r,h/2-.035),(r,h/2-.02),(r-.02,h/2),(r-.16,h/2),(r-.16,-h/2)],(0,0,0),'steel_worn',32); w.lathe([(r-.019,-h/2+.05),(r-.019,h/2-.05)],(0,0,0),'tape_brown_ink',32)
        for k in range(12): a=2*math.pi*k/12; u=Vector((math.cos(a),math.sin(a),0)); w.pipe([u*(r-.09)+Vector((0,0,h/2)),u*(r-.09)+Vector((0,0,h/2+.012))],.028,'ink_dark' if k%3 else 'brass',7); w.box((.012,.018,h-.10),tuple(u*(r-.012)),'brass' if k%6==0 else 'steel_dark',rot=(0,0,a))
        for k in range(5): a=2*math.pi*k/5+.3*i; w.box((r*.20,.05,.035),(math.cos(a)*(r-.24),math.sin(a)*(r-.24),0),'steel_dark',rot=(0,0,a))
        w.obj(f'ring_{i+1}',(0,0,0)).location=(0,0,z)
        for a in(-2.2,-.9,.45,2.4): u=Vector((math.cos(a),math.sin(a),0)); g.box((.07,.09,h*.7),tuple(u*(r+.050)+Vector((0,0,z))),'bakelite_plastic',rot=(0,0,a),b=.01); g.pipe([u*(r+.08)+Vector((0,0,z)),u*(r+.12)+Vector((0,0,z-.05)),u*(r+.10)+Vector((0,0,z-h*.8-.08)) if i else u*(r+.06)+Vector((0,0,z-.28))],.014,'rubber',5)
    # light: a string of glowing bodies on a thin stem
    l=G(); l.lathe([(.035,1.2),(.035,6.64)],(0,0,0),'amber_core_glow',8)
    for i in range(17): z=1.42+.32*i; r=(.20+.13*math.sin(math.pi*(i+.5)/17))*(1 if i%2 else .82); l.lathe([(0,-.10),(r*.55,-.085),(r*.95,-.03),(r,.0),(r*.95,.03),(r*.55,.085),(0,.10)],(0,0,z),'amber_core_glow' if i%2 else 'amber_tube_glow',14)
    for k in range(5): a=1.257*k; l.pipe([(.36*math.cos(a+.25*j),.36*math.sin(a+.25*j),1.25+.54*j) for j in range(11)],.010,'amber_tube_glow',4)
    l.obj('glow_core')
    for i in range(7): a=.35+math.pi*i/6.4; p=Vector((1.15*math.cos(a),1.15*math.sin(a),.25)); u=Vector((math.cos(a),math.sin(a),0)); cable(g,[p-u*.05,p+u*.10+Vector((0,0,-.05)),p+u*.16+Vector((.05,0,-.20)),p+u*(.10)+Vector((.30*math.cos(i),.12,-.225))],.035,'rubber',6,4)
    plaque(g,(0,-1.182,1.0),.40,.055,'CONDUIT  DO NOT TOUCH',None,'brass_bright','ink_dark',2)
    col('body',(1.75,2.3,7.4),(0,0,3.7)); col('body2',(2.35,1.45,7.4),(0,0,3.7)); marker('at_light',(0,-.2,3.6))
    done(g,'core_heart',25000,views=('front','back'),shots=[shot('up',(0.9,-3.2,1.6),(0,0,3.6),22),shot('base',(1.5,-2.8,1.5),(0,0,.9),35),shot('ribs',(-1.4,-2.9,3.6),(0,0,4.6),35)])

def valve_station():
    g=N_(.5); 
    g.box((.62,.46,.05),(0,.02,.025),'steel_dark',b=.008); bolts(g,(0,.02,.05),.0,0); [g.lathe([(.020,0),(.018,.018)],(x,y+.02,.05),'steel_worn',6,cap=(0,1),smooth=False) for x in(-.27,.27) for y in(-.19,.19)]
    # the pipe comes out of the floor, passes the valve and goes back into the floor behind
    g.pipe([(0,0,.05),(0,0,1.02)],.095,'mach_paint',14); flange(g,(0,0,.16),.095); flange(g,(0,0,.88),.095); g.lathe([(.10,.90),(.17,.98),(.20,1.08),(.20,1.22),(.17,1.32),(.10,1.38)],(0,0,0),'mach_dark_paint',14,cap=(1,1)); 
    g.pipe([(0,.05,1.15),(0,.24,1.15),(0,.32,1.08),(0,.34,.95),(0,.34,.0)],.075,'mach_paint',12); flange(g,(0,.21,1.15),.075,'Y'); flange(g,(0,.34,.30),.075); g.box((.30,.22,.03),(0,.34,.012),'steel_dark')
    g.lathe([(.055,-.30),(.055,-.24),(.085,-.23),(.085,-.19),(.13,-.18),(.13,-.12)],(0,0,1.15),'steel_dark',14,'Y',cap=(1,0)); bolts(g,(0,-.18,1.15),.108,6,'Y',-1,.011)
    for s in(-1,1): g.pipe([(s*.20,-.02,1.02),(s*.25,-.02,.85),(s*.25,-.02,.05)],.022,'steel_worn',6)
    # dial on a bent pipe above the wheel
    g.pipe([(0,0,1.36),(0,0,1.46),(0,-.06,1.52),(0,-.10,1.52)],.020,'brass',8); g.lathe([(.125,-.17),(.125,-.10),(.06,-.08)],(0,0,1.53),'steel_dark',20,'Y',cap=(1,1)); dial(g,(0,-.176,1.53),.115,'steel_worn',0,'BAR')
    w=G(); R=.25; ringx(w,(0,0,0),R-.018,.018,'red_worn_paint',28,8); w.lathe([(.045,-.03),(.050,-.02),(.050,.035),(.035,.05)],(0,0,0),'red_worn_paint',12,'Y',cap=(1,1)); w.lathe([(.018,-.055),(.022,-.03)],(0,0,0),'brass',6,'Y',cap=(1,0),smooth=False)
    for k in range(5): a=math.pi/2+2*math.pi*k/5; c,s=math.cos(a),math.sin(a); w.pipe([(c*.04,0,s*.04),(c*.13,.012,s*.13),(c*(R-.02),0,s*(R-.02))],.0125,'red_worn_paint',6)
    for a0_,a1_ in((.5,1.15),(2.1,2.5),(3.6,3.75)): w.pipe([((R-.018)*math.cos(a0_+(a1_-a0_)*j/5),-.0014,(R-.018)*math.sin(a0_+(a1_-a0_)*j/5)) for j in range(6)],.0172,'steel_worn',8)
    w.obj('wheel',(0,0,0)).location=(0,-.33,1.15); dial_needle('needle',(0,-.176,1.53),.115)
    for nme,m in(('red','band_red_paint'),('blue','band_blue_paint'),('yellow','band_yellow_paint')):
        b=G(); b.lathe([(.0975,.46),(.0975,.66)],(0,0,0),m,16); b.lathe([(.0775,.52),(.0775,.72)],(0,.34,0),m,14); b.lathe([(.1275,-.150),(.1275,-.125)],(0,0,1.53),m,20,'Y'); b.box((.15,.004,.075),(0,-.215,.98),m); q=random.Random(3)
        for k in range(5): a=-math.pi/2+q.uniform(-1.4,1.4); blot(b,(.0977*math.cos(a),.0977*math.sin(a),q.uniform(.48,.64)),(math.cos(a),math.sin(a),0),q.uniform(.010,.020),'mach_paint',7,k,1.2,.0008)
        b.obj('band_'+nme)
    g.box((.16,.012,.085),(0,-.207,.98),'steel_worn'); g.box((.03,.10,.03),(0,-.155,.98),'steel_dark'); drip(g,(.03,-.0965,.86),(0,-1,0),.18,.03,'rust_stain',2,.002)
    col('valve',(.62,.74,1.62),(0,.06,.81)); done(g,'valve_station',6000,views=('front','back'),shots=[shot('hand',(.05,-1.0,1.62),(0,0,1.33),45)])

def core_bridge():
    g=N_(.6,.3,0); L=3.9; W=1.8
    for s in(-1,1):   # the bearings stay on the edge
        g.box((.16,.26,.18),(s*1.00,-.13,.09),'mach_dark_paint',b=.015); g.lathe([(.075,-.09),(.075,.09)],(s*1.00,0,.02),'steel_worn',12,'X',cap=(1,1)); [g.lathe([(.016,0),(.014,.014)],(s*1.0+a*.05,-.21,.18),'steel_worn',6,cap=(0,1),smooth=False) for a in(-1,1)]
    p=G(); p.lathe([(.045,-.93),(.045,.93)],(0,0,-.0),'steel_dark',10,'X',cap=(1,1))
    for s in(-1,1): p.box((.10,3.60,.24),(s*.84,1.84,-.115),'mach_dark_paint',b=.012,cut=.9); p.box((.16,3.60,.02),(s*.84,1.84,-.235),'mach_dark_paint',cut=.9); [p.box((.02,.05,.20),(s*.785,.35+.6*k,-.115),'steel_dark') for k in range(6)]
    for k in range(7): p.box((1.6,.07,.12),(0,.12+.59*k if k<6 else 3.60,-.07),'steel_dark')
    for k in range(6): a,b=.12+.59*k,.12+.59*(k+1) if k<5 else 3.60; p.wire((-.79,a,-.13),(.79,b,-.13),.014,'steel_dark')
    p.box((W,L-.02,.012),(0,L/2+.0,.008),'steel_plate_b',cut=.45); q=random.Random(4)
    for i in range(6): p.box((W-.24,.006,.004),(0,.65*i+.02,.015),'ink_seam')
    for i in range(38):   # raised tread
        for j in range(9):
            if q.random()<.12: continue
            x,y=-.72+.18*j+(.09 if i%2 else 0),.10+.099*i; s=1 if (i+j)%2 else -1
            if x>.80: continue
            c,d=.030*.7,.030*.7*s; p.add([(x-c-.005*s,y-d+.005,.0148),(x-c+.005*s,y-d-.005,.0148),(x+c+.005*s,y+d-.005,.0148),(x+c-.005*s,y+d+.005,.0148)],[(0,1,2,3) if s>0 else (3,2,1,0)],'steel_worn')
    for s in(-1,1):   # rails, kick plate, worn hand rail
        p.pipe([(s*.86,.10,.0),(s*.86,.10,1.0),(s*.86,.16,1.05),(s*.86,L-.30,1.05),(s*.86,L-.24,1.0),(s*.86,L-.24,.0)],.024,'steel_rail',8); [p.pipe([(s*.86,.10,h),(s*.86,L-.24,h)],.013,'steel_rail',6) for h in(.38,.71)]; [p.pipe([(s*.86,y,.0),(s*.86,y,1.05)],.019,'steel_rail',6) for y in(.98,1.86,2.74)]; p.box((.008,L-.36,.11),(s*.875,L/2-.07,.07),'steel_plate_a',cut=.9)
        [p.pipe([(s*.86,a_,1.0505),(s*.86,b_,1.0505)],.0243,'steel_edge',8) for a_,b_ in((.55,1.15),(1.6,1.82),(2.3,2.65))]
        for k in range(12): x0=s*.79; y=.16+.30*k; p.add([(x0-.045,y,.0156),(x0+.045,y+.06,.0156),(x0+.045,y+.17,.0156),(x0-.045,y+.11,.0156)],[(0,1,2,3)],'paint_line_yellow') if q.random()>.15 else None
    p.box((1.5,.14,.03),(0,L-.09,-.013),'steel_worn',b=.006)
    for i in range(12): blot(p,(q.uniform(-.7,.7),q.uniform(.2,3.7),.0146),(0,0,1),q.uniform(.02,.055),'rust_deep',11,i,.7,.0004)
    p.obj('span',(0,0,0)); col('deck',(1.8,3.9,.2),(0,1.95,-.09)); col('rail_l',(.08,3.62,1.05),(-.87,1.88,.54)); col('rail_r',(.08,3.62,1.05),(.87,1.88,.54))
    done(g,'core_bridge',12000,ground=False,views=('front','back'),shots=[shot('walk',(0,-1.0,1.6),(0,2.6,.1),24)])

def cabin_desk():
    g=N_(.5,.10,.12); W,D=3.6,.9; q=random.Random(8)
    for x in(-1.2,0,1.2):   # three pedestals, open knee space between
        w=.52 if x else .46; g.box((w,.68,.70),(x,.06,.41),'cab_green',b=.01,cut=.35); g.box((w-.04,.62,.07),(x,.08,.035),'steel_dark')
        for k in range(2): g.box((w-.05,.012,.30),(x,-.286,.24+.33*k),'cab_green',b=.004); g.box((.12,.018,.016),(x,-.30,.33+.33*k),'steel_worn',b=.003); 
        boxchips(g,(w,.68,.70),(x,.06,.41),4,.012,.006,int(x*3)+4,'flfr'); facespots(g,x-.2,x+.2,.1,.7,-.293,3,int(x*5)+9)
    g.box((W,.40,.045),(0,-.25,.775),'top_black',b=.008,cut=.6)   # writing edge
    T=math.radians(24); c,s=math.cos(T),math.sin(T); H=.50   # sloping board
    P=lambda u,v,w=0.:Vector((u,-.045+v*c+w*s*-1,.80+v*s+w*c)); PV=Vector((0,-s,c))
    V=[P(-W/2,0),P(W/2,0),P(W/2,H),P(-W/2,H)]; back=.45; nx=12
    for i in range(nx): a,b=-W/2+W*i/nx,-W/2+W*(i+1)/nx; g.add([P(a,0),P(b,0),P(b,H),P(a,H)],[(0,1,2,3)],'cab_grey'); zt=P(0,H).z; g.add([(b,back,.755),(a,back,.755),(a,back,zt),(b,back,zt)],[(0,1,2,3)],'cab_green'); g.add([P(a,H),P(b,H),(b,back,zt),(a,back,zt)],[(0,1,2,3)],'cab_grey')
    for sd in(-1,1): x=sd*W/2; f=[(x,-.045,.755),(x,back,.755),(x,back,P(0,H).z),tuple(P(x,H)),tuple(P(x,0))]; g.add(f if sd>0 else f[::-1],[tuple(range(5))],'cab_green')
    g.box((W,.49,.02),(0,.20,.765),'cab_green')
    for u in(-.62,.62): a,b=P(u,0,.001),P(u,H,.001); g.add([P(u-.003,0,.001),P(u+.003,0,.001),P(u+.003,H,.001),P(u-.003,H,.001)],[(0,1,2,3)],'ink_dark')
    def onboard(u,v,w=.0012): return P(u,v,w)
    # the picture that matters: three pressures in their colours, each with its lamp
    tilt=math.pi/2-T
    for i,(u,m) in enumerate(((-.40,'band_red_paint'),(0,'band_blue_paint'),(.40,'band_yellow_paint'))):
        o=P(u,.27,.030); g.pipe([P(u,.27,0),P(u,.27,.03)],.128,'steel_dark',20); dial(g,o,.115,m,tilt,'BAR'); n_=dial_needle(f'needle_{i}',o,.115,tilt)
        S=Sheet(g,P(u,.27,.001),(1,0,0),P(0,1)-P(0,0),.3,.5); S.l=.0006; S.rect(-.10,-.200,.10,-.160,m); S.type(('RED','BLUE','YELLOW')[i],0,-.190,.020,'sticker_white_paint',mono=False,align='C',bold=.17,wob=0,l=.0012)
        g.pipe([P(u,.450,0),P(u,.450,.014)],.026,'steel_worn',12); k=G(); a=P(u,.450,.014); k.lathe([(0,.020),(.012,.018),(.019,.008),(.020,0)][::-1],(0,0,0),'lamp_green_glow',10); o_=k.obj(f'lamp_{i}'); o_.location=a; o_.rotation_euler=(T,0,0)
    # left board: switches, small meters; right board: the lever for the bridge
    for i in range(5):
        for j in range(2): u,v=-1.58+.20*i,.13+.13*j; g.pipe([P(u,v,0),P(u,v,.008)],.022,'steel_worn',10); d=.5*(1 if q.random()<.6 else -1); g.pipe([P(u,v,.006),P(u,v+d*.022,.036)],.006,'bakelite_plastic',6)
    for i in range(3): u=-1.50+.30*i; g.pipe([P(u,.40,0),P(u,.40,.018)],.058,'steel_dark',16); disc(g,P(u,.40,.0188),PV,.053,'dial_face',16); e=P(u+.030*math.cos(2.2-i),.40+.030*math.sin(2.2-i),.0200); f=P(u,.40,.0200); g.pipe([f,e],.002,'ink_red',3)
    S=Sheet(g,P(-1.18,.02,.001),(1,0,0),P(0,1)-P(0,0),1,.06); S.l=.0006; S.type('LIGHT   HORN   FANS   PUMPS   PHONE',0,.022,.017,'ink',mono=False,align='C',bold=.15,wob=0)
    u=1.12; S=Sheet(g,P(u,.25,.001),(1,0,0),P(0,1)-P(0,0),.8,.5); S.l=.0006; [S.rect(*k_,'dial_face',.0002) for k_ in((-.35,.145,-.11,.235),(-.36,-.025,-.10,.065),(.115,.155,.215,.20),(.115,-.21,.255,-.165))]; S.type('BRIDGE',-.23,.175,.040,'ink',mono=False,align='C',bold=.18,wob=0); S.type('UP',.145,.165,.024,'ink',mono=False,bold=.17,wob=0); S.type('DOWN',.145,-.20,.024,'ink',mono=False,bold=.17,wob=0); S.type('SET ALL THREE\nPRESSURES FIRST',-.23,.03,.018,'ink',mono=False,align='C',bold=.15,wob=0)
    pv=P(u,.235,.02); g.box((.13,.40,.05),tuple(P(u,.235,.012)),'steel_dark',rot=(T,0,0),b=.008); g.add([P(u-.016,.05,.0385),P(u+.016,.05,.0385),P(u+.016,.42,.0385),P(u-.016,.42,.0385)],[(0,1,2,3)],'void')
    l=G(); d=Vector((0,math.sin(math.radians(18)),math.cos(math.radians(18)))); l.lathe([(.045,-.018),(.045,.018)],(0,0,0),'steel_worn',12,'X',cap=(1,1)); l.pipe([d*.0,d*.33],.0135,'steel_worn',8); l.pipe([d*.30+Vector((-.07,0,0)),d*.30+Vector((.07,0,0))],.022,'red_worn_paint',10); l.pipe([d*.30-d*.03,d*.30+d*.03],.022,'red_worn_paint',8); l.obj('bridge_lever',(0,0,0)).location=pv
    marker('at_lever',tuple(pv+d*.30))
    # what lay there on the last night
    S=flat(g,-.75,-.26,.7985,.06,.30,.21,None,3,.6); S.body('paper_old',3,2); S.type('SHIFT LOG',-.13,.075,.012,'ink',mono=False,bold=.17,wob=0); S.hand('02:10  all three steady\n02:50  it beats faster\n03:05  someone is on the bridge\n03:20',-.13,.045,.0095,'ink_blue',gap=1.9)
    S=flat(g,.62,-.27,.7985,-.2,.21,.297,None,5,.6); S.body('paper_white',2,3); S.type('PRESSURE  1987',-.085,.12,.011,'ink',mono=False,bold=.17,wob=0); [S.rect(-.085,.09-.022*k,.02+.05*((k*3)%2),.094-.022*k,'ink_soft') for k in range(8)]; S.ring(.03,-.05,.038)
    g.lathe([(.032,0),(.036,.005),(.036,.09),(.033,.09),(.031,.01),(0,.01)],(.30,-.33,.798),'enamel',14); g.pipe([(-.60,-.33,.803),(-.46,-.30,.803)],.004,'wood_panel_a',6); [chips(g,(-W/2+.6*k,-.45,.7965),(-W/2+.6*(k+1),-.45,.7965),(0,0,1),(0,-1,0),2,.012,.004,'conc_b',k) for k in range(6)]
    col('desk',(3.6,.92,1.02),(0,0,.51)); done(g,'cabin_desk',12000,views=('front','back'),shots=[shot('sit',(0,-.95,1.55),(0,.15,.92),26),shot('lever',(.95,-.8,1.5),(1.1,.1,.95),35)])

def conduit_chair():
    g=N_(.5,.35,.15); q=random.Random(6); g.lathe([(.62,0),(.62,.05),(.58,.07),(0,.07)],(0,.10,0),'steel_plate_b',24); bolts(g,(0,.10,.07),.56,12,'Z',1,.014)
    g.lathe([(.20,.07),(.16,.10),(.13,.30),(.17,.36)],(0,.05,0),'mach_dark_paint',14)
    g.box((.60,.58,.05),(0,.04,.375),'steel_dark',b=.01); 
    # cushions of old leather, cracked, seat height 0.48
    def cushion(w,d,t,at,rot,m='vinyl_black_leather',nx=6,ny=6):
        R_=Euler(rot).to_matrix(); rows=[]
        for j in range(ny+1):
            r=[]
            for i in range(nx+1): u,v=i/nx*2-1,j/ny*2-1; e=max(0,(1-abs(u)**4)*(1-abs(v)**4))**.5; h=t*(.35+.65*e)-.012*math.exp(-((u*1.2)**2+(v+.1)**2)*3); r.append(Vector(at)+R_@Vector((u*w/2,v*d/2,h)))
            rows.append(r)
        g.strip(rows,m,True); lo=[[Vector(at)+R_@Vector(((i/nx*2-1)*w/2,(j/ny*2-1)*d/2,0)) for i in range(nx+1)] for j in range(ny+1)]
        E=[(rows[0],lo[0]),([r[-1] for r in rows],[r[-1] for r in lo]),(rows[-1][::-1],lo[-1][::-1]),([r[0] for r in rows][::-1],[r[0] for r in lo][::-1])]; [g.strip([b,a],m) for a,b in E]
        return R_
    cushion(.54,.52,.085,(0,.01,.400),(0,0,0)); tl=math.radians(8); B=lambda u,v,w=0.:Vector((u,.30+v*math.sin(tl)-w*math.cos(tl),.46+v*math.cos(tl)+w*math.sin(tl)*0))
    g.box((.56,.05,.98),tuple(B(0,.46,-.025)),'steel_dark',rot=(-tl,0,0),b=.012); cushion(.48,.56,.075,tuple(B(0,.30,.0)),(math.pi/2-tl,0,0)); cushion(.30,.24,.085,tuple(B(0,.79,.0)),(math.pi/2-tl,0,0),nx=4,ny=4)
    for i in range(9): blot(g,(q.uniform(-.2,.2),q.uniform(-.2,.2),.478),(0,0,1),q.uniform(.012,.03),'strap_leather',7,i,2.2,.005,q.random()*3)
    for s in(-1,1):
        g.pipe([(s*.34,.28,.38),(s*.34,.28,.70),(s*.34,-.20,.70),(s*.34,-.20,.38)],.026,'steel_worn',8); g.box((.11,.46,.04),(s*.34,.02,.735),'vinyl_black_leather',b=.014)
        for y in(-.10,.12): x=s*.34; P_=[(x+.075*math.cos(t),y,.735+.075*math.sin(t)) for t in[math.pi*k/7 for k in range(8)]]; [g.strip([[(p[0],p[1]-.024,p[2]) for p in P_],[(p[0],p[1]+.024,p[2]) for p in P_]][::k_],'strap_leather',True) for k_ in(1,-1)]; g.box((.045,.056,.006),(x,y,.812),'brass',b=.001)
        for y in(-.10,.12): [g.box((.008,.048,.07),(s*.34+e*.074,y,.715),'strap_leather') for e in(-1,1)]
        g.pipe([(s*.16,-.24,.36),(s*.17,-.40,.20),(s*.17,-.46,.12)],.020,'steel_worn',7); P_=[(s*.17+.065*math.cos(t),-.36+.065*math.sin(t)*.6,.27+.02*math.sin(t)) for t in[2*math.pi*k/10 for k in range(10)]]; g.pipe([(p[0],p[1]-.05,p[2]) for p in P_],.012,'strap_leather',5,closed=True)
    g.box((.46,.22,.03),(0,-.47,.10),'steel_plate_a',rot=(math.radians(20),0,0),b=.008); [g.box((.42,.012,.006),(0,-.53+.04*k,.0955+.0148*k),'rubber',rot=(math.radians(20),0,0)) for k in range(4)]
    b_=G()
    P_=[(-.29,.10,.52),(-.22,-.02,.60),(0,-.08,.63),(.12,-.06,.62)]; [b_.strip([[(p[0],p[1]-.025,p[2]) for p in P_],[(p[0],p[1]+.025,p[2]) for p in P_]][::k_],'strap_leather',True) for k_ in(1,-1)]; b_.box((.05,.06,.008),(.12,-.06,.625),'brass'); P_=[(.29,.10,.52),(.33,.0,.44),(.34,-.05,.30),(.33,-.06,.16)]; [b_.strip([[(p[0],p[1]-.025,p[2]) for p in P_],[(p[0],p[1]+.025,p[2]) for p in P_]][::k_],'strap_leather',True) for k_ in(1,-1)]
    b_.obj('strap_lap')
    # mast behind the back; the ring runs on it
    for s in(-1,1): g.pipe([(s*.11,.56,.07),(s*.11,.56,2.12)],.022,'steel_worn',8)
    g.box((.32,.12,.10),(0,.56,2.13),'mach_dark_paint',b=.015); g.box((.36,.14,.42),(0,.60,.62),'mach_paint',b=.02); [g.pipe([(-.10+.10*k,.53,.74),(-.10+.10*k,.52,.74)],.03,'dial_face',10) for k in range(3)]; g.box((.30,.10,.05),(0,.53,1.15),'steel_dark'); g.pipe([(0,.44,1.15),(0,.52,1.15)],.03,'steel_dark',6)
    b=G(); R_=.155; z=0
    b.box((.30,.09,.12),(0,.56,.03),'mach_dark_paint',b=.012); [b.lathe([(.034,-.07),(.034,.07)],(s*.11,.56,.03),'brass',10) for s in(-1,1)]; b.pipe([(0,.52,.05),(0,.36,.09),(0,.29,.05)],.024,'steel_worn',8)
    ringx(b,(0,.13,0),R_,.020,'steel_worn',24,8,'Z'); b.lathe([(R_-.012,-.03),(R_-.012,.03)][::-1],(0,.13,0),'vinyl_black_leather',24); b.pipe([(0,.13+R_*math.cos(t),.14*math.sin(t)) for t in[math.pi*k/10 for k in range(11)]],.013,'steel_worn',6); b.pipe([(R_*math.cos(t),.13,.14*math.sin(t)) for t in[math.pi*k/10 for k in range(11)]],.013,'steel_worn',6)
    for k in range(8): a=2*math.pi*(k+.5)/8; u=Vector((math.cos(a),math.sin(a),0)); p=Vector((0,.13,0)); b.pipe([p+u*(R_+.035),p+u*(R_-.045)],.010,'brass',6); b.pipe([p+u*(R_-.045),p+u*(R_-.052)],.017,'black_crackle',8); cable(b,[p+u*(R_+.035),p+u*(R_+.07)+Vector((0,0,.05)),Vector((u.x*.08,.42,.13)),Vector((u.x*.04,.54,.10))],.005,'rubber',4,3)
    b.obj('band',(0,0,0)).location=(0,0,1.62)
    for s in(-1,1): cable(g,[(s*.10,.66,.50),(s*.22,.82,.30),(s*.30,.80,.06),(s*.52,.62,.09)],.030,'rubber',6,5)
    cable(g,[(0,.60,2.18),(0,.72,2.24),(.05,.80,1.9),(.10,.72,1.0),(.08,.67,.80)],.016,'rubber',6,5)
    marker('at_seat',(0,.02,.48)); col('chair',(.86,1.15,1.2),(0,.10,.6)); col('mast',(.36,.2,2.15),(0,.58,1.08)); done(g,'conduit_chair',14000,views=('front','back'),shots=[shot('near',(.5,-1.5,1.65),(0,.1,1.0),35)])

def main_switch():
    g=N_(.5,.35,.15); W,H,D=1.2,1.9,.42; y0=-D/2
    # open cabinet: back, sides, top; the doors stand open flat against the sides
    g.box((W,.03,H-.1),(0,D/2-.015,.1+(H-.1)/2),'mach_dark_paint',cut=.6); [g.box((.03,D,H-.1),(s*(W/2-.015),0,.1+(H-.1)/2),'mach_paint',b=.005,cut=.6) for s in(-1,1)]; g.box((W+.06,D+.06,.04),(0,0,H+.0),'mach_paint',b=.01,cut=.5); g.box((W,D,.03),(0,0,.115),'mach_paint'); g.box((W-.06,D-.06,.10),(0,0,.05),'steel_dark')
    for s in(-1,1):
        g.box((.025,.56,H-.24),(s*(W/2+.030),-D/2-.25,.1+(H-.2)/2+.03),'mach_paint',b=.005,cut=.6); [g.pipe([(s*(W/2+.012),-D/2-.005,z-.05),(s*(W/2+.012),-D/2-.005,z+.05)],.012,'steel_worn',6) for z in(.4,1.0,1.6)]
        [blot(g,(s*(W/2+.0435),-D/2-.25+a,z),(s,0,0),r,'rust_spot',9,int(z*9),1.3,.001) for a,z,r in((.1,.5,.03),(-.12,1.4,.05),(.05,1.1,.02))]
    S=Sheet(g,(W/2+.0165,-D/2-.27,1.35),(0,1,0) if False else (0,-1,0),(0,0,1),.4,.3); S.body('sticker_yellow_paint',1,1); S.l=.001; S.type('DANGER',0,.075,.045,'ink',mono=False,align='C',bold=.18,wob=0); S.type('MAIN SWITCH\nNEVER OPEN\nUNDER LOAD',0,.01,.026,'ink',mono=False,align='C',bold=.16,wob=0)
    g.box((1.02,.04,1.36),(0,.10,1.10),'conc_vest_a',b=.008,cut=.4); yb=.08   # slate board
    for k,x in enumerate((-.30,0,.30)):
        for z,tw in((1.52,1),(.98,0)):
            g.box((.10,.05,.13),(x,yb-.025,z),'ceramic_porcelain',b=.01); g.box((.075,.05,.09),(x,yb-.075,z),'copper_bar',b=.006); [g.box((.012,.075,.09),(x+s*.020,yb-.135,z),'copper_bar') for s in(-1,1)]
            if not tw: g.lathe([(.016,-.045),(.016,.045)],(x,yb-.14,z),'steel_worn',8,'X',cap=(1,1))
            e=1 if tw else -1; g.box((.05,.03,.14),(x,yb-.02,z+e*.13),'copper_bar'); 
        for z,e in((1.71,1),(.79,-1)): g.pipe([(x,yb-.03,z),(x,yb-.03,z+e*.05)],.038,'copper_bar',10)
        cable(g,[(x,yb-.03,1.75),(x,yb-.02,1.83),(x*1.05,yb+.0,1.98),(x*1.08,yb+.05,2.10),(x*1.1,yb+.17,2.15)],.042,'rubber',9,4); cable(g,[(x,yb-.03,.75),(x,yb-.05,.55),(x*1.05+.05*(k-1),yb-.12,.32),(x*1.1+.12,yb-.22,.17),(x*1.1+.24,yb-.40,.045),(x*1.2+.30+.1*k,yb-.75,.045)],.045,'rubber',9,5)
        g.box((.12,.05,.17),(x,yb-.02,.60),'ceramic_porcelain',b=.012) if False else None
    piv=(0,yb-.14,.98); l=G()   # blades up: closed. Pull the bar and they come down and out.
    for x in(-.30,0,.30): l.box((.026,.055,.60),(x,-.0,.28),'copper_bar',b=.004); l.box((.05,.03,.05),(x,-.03,.42),'ceramic_porcelain',b=.006)
    l.box((.80,.045,.055),(0,-.055,.42),'wood_panel_a',b=.008); l.pipe([(0,-.07,.42),(0,-.16,.43)],.016,'steel_worn',8); l.pipe([(-.12,-.17,.43),(.12,-.17,.43)],.024,'red_worn_paint',10); l.pipe([(0,-.155,.43),(0,-.185,.43)],.026,'steel_worn',8)
    l.obj('lever',(0,0,0)).location=piv
    g.box((.16,.05,.10),(.36,yb-.02,1.735) if False else (-.42,yb-.03,1.70),'steel_dark',b=.008); g.lathe([(.035,-.02),(.035,0)],(-.42,yb-.055,1.70),'steel_worn',12,'Y',cap=(1,0)); p=G(); p.lathe([(0,-.045),(.018,-.040),(.028,-.022),(.030,0)],(0,0,0),'lamp_amber_glow',12,'Y'); p.obj('lamp',(0,0,0)).location=(-.42,yb-.075,1.70)
    plaque(g,(.15,yb-.002,1.24),.20,.05,'3000 AMPERE',.018,'brass_bright','ink_dark',2); boxchips(g,(W+.06,D+.06,.04),(0,0,H),6,.02,.01,3,'tftltr'); [blot(g,(.0,yb-.0015,z),(0,-1,0),.16,'ink_dark',12,int(z*5),1.2,.0008) for z in(1.27,)]
    col('switch',(1.26,.48,1.95),(0,0,.97)); [col(f'door_{"lr"[s>0]}',(.06,.56,1.7),(s*.63,-.46,.98)) for s in(-1,1)]; done(g,'main_switch',9000,views=('front','back'),shots=[shot('near',(.25,-1.4,1.6),(0,0,1.25),32)])

def pump_big():
    g=N_(.6,.35,.18); X=-.62; Z=.86   # shaft along X
    g.box((3.0,1.25,.16),(0,0,.08),'conc_c',b=.02,cut=.6); [g.box((2.8,.12,.16),(0,s*.40,.24),'mach_dark_paint',b=.01,cut=.7) for s in(-1,1)]; [g.box((.10,.80,.12),(x,0,.23),'mach_dark_paint') for x in(-1.2,-.3,.4,1.2)]
    # snail-shaped housing, thicker towards the outlet that goes up
    n=22; rows=[]
    for i in range(n+1):
        t=math.pi/2-.15-2*math.pi*i/n*.97; R=.36+.10*i/n; r=.10+.085*i/n; c,s=math.cos(t),math.sin(t); rows.append([(X+r*1.15*math.cos(a),-(R+r*math.sin(a))*c,Z+(R+r*math.sin(a))*s) for a in[2*math.pi*k/9 for k in range(10)]])
    g.strip(rows,'mach_paint',True); [g.lathe([(0,-.02),(.44,-.02),(.46,0),(.46,.02),(0,.02)],(X+s*.12,0,Z),'mach_paint',26,'X') for s in(-1,1)]; [bolts(g,(X+s*.14,0,Z),.41,18,'X',s,.017) for s in(-1,1)]
    g.pipe([(X,-.38,Z+.05),(X,-.44,Z+.35),(X,-.44,1.98)],.165,'mach_paint',14); flange(g,(X,-.44,1.50),.165,'Z','steel_dark',.035,10); flange(g,(X,-.44,1.98),.165,'Z','steel_dark',.035,10); g.pipe([(X,-.44,1.98),(X,-.44,2.18),(X,-.34,2.32),(X,-.10,2.36),(X,.55,2.36)],.15,'mach_dark_paint',14); flange(g,(X,.52,2.36),.15,'Y')
    g.lathe([(.24,-.62),(.24,-.34),(.30,-.16)],(X,0,Z),'mach_paint',16,'X'); flange(g,(X-.62,0,Z),.20,'X','steel_dark',.035,10); g.pipe([(X-.62,0,Z),(X-.80,0,Z),(X-.86,0,Z-.08),(X-.86,0,.0)],.19,'mach_dark_paint',14); g.box((.34,.5,.42),(X,0,.42),'mach_dark_paint',b=.03)
    # bearing blocks, motor with cooling ribs
    for x in(-.24,.40): g.box((.13,.34,.56),(x,0,.60),'mach_dark_paint',b=.03); g.pipe([(x-.08,0,Z),(x+.08,0,Z)],.12,'steel_worn',12); g.pipe([(x,0,Z+.11),(x,0,Z+.20)],.022,'brass',7)
    M=.98; g.lathe([(0,-.42),(.26,-.42),(.34,-.36),(.35,-.30),(.35,.30),(.34,.36),(.27,.42),(0,.42)],(M,0,Z),'mach_blue_paint',22,'X')
    for k in range(20): a=2*math.pi*(k+.5)/20; g.box((.56,.012,.05),(M,.365*math.sin(a),Z+.365*math.cos(a)),'mach_blue_paint',rot=(-a,0,0))
    g.box((.62,.54,.10),(M,0,.44),'mach_dark_paint',b=.02); [g.box((.10,.12,.22),(M+a*.2,b*.22,.52),'mach_dark_paint') for a in(-1,1) for b in(-1,1)]; g.box((.30,.20,.20),(M,-.36,Z+.28),'mach_dark_paint',b=.02); cable(g,[(M,-.44,Z+.22),(M+.02,-.52,Z-.1),(M+.05,-.56,.40),(M+.2,-.60,.18),(M+.52,-.62,.03)],.028,'rubber',7,4)
    ringx(g,(M,0,Z+.40),.05,.012,'steel_worn',12,5); [g.box((.012,.40,.014),(M+.421,0,Z-.14+.055*k),'ink_dark') for k in range(6)]
    plaque(g,(M,-.4615,Z+.28),.20,.09,'PUMP 2\n45 KW  1961',.024,'brass_bright','ink_dark',2)
    # cage round the flywheel, open to the eye
    C=.08
    for x in(C-.11,C+.11): ringx(g,(x,0,Z),.53,.012,'paint_line_yellow',28,5,'X')
    for k in range(18): a=2*math.pi*k/18; g.pipe([(C-.11,.53*math.cos(a),Z+.53*math.sin(a)),(C+.11,.53*math.cos(a),Z+.53*math.sin(a))],.006,'steel_worn',4)
    [g.pipe([(C+x,s*.42,.30),(C+x,s*.40,Z-.34)],.014,'steel_worn',5) for x in(-.11,.11) for s in(-1,1)]
    w=G(); w.lathe([(.40,-.05),(.46,-.05),(.47,-.04),(.47,.04),(.46,.05),(.40,.05),(.39,.0),(.40,-.05)],(0,0,0),'steel_worn',30,'X'); w.lathe([(.05,-.42),(.05,.55)],(0,0,0),'steel_edge',10,'X'); w.lathe([(.09,-.07),(.09,.07)],(0,0,0),'steel_dark',12,'X',cap=(1,1))
    for k in range(6): a=math.pi*k/3; w.pipe([(0,.08*math.cos(a),.08*math.sin(a)),(0,.41*math.cos(a),.41*math.sin(a))],.026,'steel_worn',6)
    w.box((.012,.05,.10),(.052,0,.43),'paint_line_yellow'); w.obj('rotor',(0,0,0)).location=(C,0,Z)
    q=random.Random(3); [blot(g,(X+q.uniform(-.3,.4),q.uniform(-.6,-.5),.1605),(0,0,1),q.uniform(.05,.13),'ink_dark',12,i,1.4) for i in range(4)]; drip(g,(X,-.626,.95),(0,-1,0),.0,.0) if False else None
    col('pump',(3.0,1.25,1.42),(0,0,.71)); col('pipe',(.40,.9,1.2),(X,-.15,1.9)); done(g,'pump_big',20000,views=('front','back'),shots=[shot('near',(.9,-2.2,1.65),(-.1,0,.95),30)])

def bushing(g,x,y,z,h,r=.09,n=8,m='insul_porcelain'):
    P=[(r*.8,0)]; [P.extend([(r*(1.25-.35*k/n),h*(k+.25)/n),(r*(1.30-.35*k/n),h*(k+.40)/n),(r*(.72-.2*k/n),h*(k+.75)/n)]) for k in range(n)]; g.lathe(P,(x,y,z),m,12,cap=(0,1)); g.lathe([(r*1.6,0),(r*1.6,.04),(r*1.2,.06)],(x,y,z-.02),'steel_worn',12,cap=(0,1)); g.pipe([(x,y,z+h),(x,y,z+h+.10)],.022,'copper_bar',7); g.box((.07,.05,.05),(x,y,z+h+.09),'copper_bar',b=.005)

def transformer():
    g=N_(.65,.35,.18); W,D,H=1.75,.86,1.45; z0=.22
    [g.box((2.2,.12,.10),(0,s*.34,.05),'steel_dark',b=.01,cut=.7) for s in(-1,1)]; [g.lathe([(.09,-.04),(.09,.04)],(x,s*.34,.15),'steel_worn',12,'Y',cap=(1,1)) for x in(-.7,.7) for s in(-1,1)]
    g.box((W,D,H),(0,0,z0+H/2),'mach_paint',b=.02,cut=.45); g.box((W+.12,D+.12,.05),(0,0,z0+H+.025),'mach_paint',b=.008,cut=.45); [g.lathe([(.014,0),(.012,.016)],(x,s*(D/2+.035),z0+H+.05),'steel_worn',6,cap=(0,1),smooth=False) for x in[-.84+.14*k for k in range(13)] for s in(-1,1)]
    # cooling fins: front and back banks between two headers
    for s in(-1,1):
        for x0 in(-.44,.44):
            for k in range(11): g.box((.016,.26,1.05),(x0-.33+.066*k,s*(D/2+.17),z0+.68),'mach_paint',b=.004,cut=.55)
            for z in(z0+.22,z0+1.14): g.pipe([(x0-.36,s*(D/2+.17),z),(x0+.36,s*(D/2+.17),z)],.042,'mach_dark_paint',8); g.pipe([(x0,s*(D/2-.01),z),(x0,s*(D/2+.17),z)],.042,'mach_dark_paint',8)
    # oil vessel on its arms, with the pipe down to the tank
    T=z0+H+.05; g.lathe([(0,-.62),(.15,-.61),(.19,-.58),(.19,.58),(.15,.61),(0,.62)],(0,.26,T+.42),'mach_paint',18,'X'); [g.box((.05,.10,.30),(x,.26,T+.13),'mach_dark_paint') for x in(-.4,.4)]; g.pipe([(.55,.26,T+.25),(.55,.26,T+.12),(.55,.10,T+.0)],.03,'steel_worn',7); g.pipe([(-.625,.26,T+.42),(-.64,.26,T+.42)],.075,'steel_dark',14); disc(g,(-.6415,.26,T+.42),(-1,0,0),.065,'dial_face'); g.pipe([(-.52,.20,T+.24),(-.70,.14,T+.1),(-.95,.10,T-.25),(-.95,.10,T-.42)],.014,'steel_worn',5); g.lathe([(.045,-.18),(.045,0)],(-.95,.10,T-.42),'glass',10,cap=(1,1)); 
    for x in(-.55,0,.55): bushing(g,x,-.16,T,.62)
    for x in(-.66,-.22,.22,.66): cable(g,[(x,.02,T),(x,.03,T+.07)],.02,'rubber',5,1)
    for x in(-.55,0,.55): cable(g,[(x,-.16,T+.70),(x+.02,-.10,T+.86),(x+.03,.20,T+.95),(x+.03,.55,T+.90)],.018,'rubber',6,5)
    g.box((.30,.16,.42),(W/2+.08,-.12,z0+.95),'mach_dark_paint',b=.015); plaque(g,(0,-D/2-.302,z0+1.02),.34,.24,'DANGER\nHIGH\nVOLTAGE',.05,'sticker_yellow_paint','ink_dark',2); g.box((.40,.012,.03),(0,-D/2-.293,z0+1.0),'steel_dark')
    q=random.Random(5); [drip(g,(x,-D/2-.302,z0+.24),(0,-1,0),q.uniform(.05,.14),.02,'ink_dark',i) for i,x in enumerate(())]; [blot(g,(q.uniform(-.9,.9),q.uniform(-.95,-.62),.0015),(0,0,1),q.uniform(.08,.20),'ink_dark',14,i,1.5) for i in range(4)]
    g.pipe([(.72,-D/2,z0+.10),(.72,-D/2-.09,z0+.10)],.028,'brass',8); ringx(g,(.72,-D/2-.10,z0+.10),.045,.008,'red_worn_paint',12,5); boxchips(g,(W+.12,D+.12,.05),(0,0,z0+H+.025),6,.018,.006,4,'tf')
    col('trafo',(2.0,1.5,2.0),(0,0,1.0)); done(g,'transformer',20000,views=('front','back'),shots=[shot('near',(1.0,-2.4,1.7),(0,0,1.25),30)])

def tank_tall():
    g=N_(.6,.35,.18); R=.62; z0=.42; H=2.0
    g.lathe([(.0,z0-.20),(.30,z0-.17),(.50,z0-.08),(R,z0+.06),(R,z0+.62),(R+.006,z0+.625),(R+.006,z0+.645),(R,z0+.65),(R,z0+1.28),(R+.006,z0+1.285),(R+.006,z0+1.305),(R,z0+1.31),(R,z0+H),(.52,z0+H+.14),(.32,z0+H+.24),(0,z0+H+.28)],(0,0,0),'mach_paint',28)
    for k in range(4): a=math.pi/4+math.pi*k/2; x,y=.52*math.cos(a),.52*math.sin(a); g.box((.12,.12,z0+.22),(x,y,(z0+.22)/2),'mach_dark_paint',rot=(0,0,a),b=.01); g.box((.24,.24,.025),(x*1.05,y*1.05,.0125),'steel_dark',rot=(0,0,a)); g.lathe([(.016,0),(.014,.018)],(x*1.23,y*1.23,.025),'steel_worn',6,cap=(0,1),smooth=False)
    for z in(z0+.30,z0+1.72): g.lathe([(R+.002,-.04),(R+.016,-.035),(R+.016,.035),(R+.002,.04)],(0,0,z),'steel_dark',28)
    # manhole with its bolts, in front
    z=z0+.98; g.lathe([(.25,-R-.09),(.25,-R-.05),(.20,-R-.05),(.20,-R+.10)],(0,0,z),'mach_dark_paint',20,'Y',cap=(1,0)); bolts(g,(0,-R-.09,z),.215,12,'Y',-1,.015); g.pipe([(-.07,-R-.09,z),(-.07,-R-.15,z),(.07,-R-.15,z),(.07,-R-.09,z)],.012,'steel_worn',6)
    # pressure dial, safety valve, pipe over the top and down the back
    g.pipe([(.30,-R+.08,z0+1.50),(.30,-R-.05,z0+1.50)],.014,'brass',6); o=(.30,-R-.075,z0+1.50); g.lathe([(.09,-.03),(.09,.03)],o,'steel_dark',18,'Y',cap=(1,1)); disc(g,(.30,-R-.1065,z0+1.50),(0,-1,0),.080,'dial_face',18); g.pipe([(.30,-R-.109,z0+1.50),(.25,-R-.109,z0+1.455)],.003,'ink_red',3)
    for k in range(9): a=-.6+.55*k; p=(.30+.066*math.cos(a),-R-.108,z0+1.50+.066*math.sin(a)); g.box((.010,.002,.004),p,'ink_dark',rot=(0,-a,0))
    T=z0+H+.26; g.pipe([(0,0,T-.02),(0,0,T+.14),(.05,.10,T+.22),(.12,.55,T+.22),(.13,.72,T+.12),(.13,.72,.10)],.05,'steel_worn',9); flange(g,(0,0,T+.06),.05,'Z','steel_dark',.018,6); flange(g,(.13,.72,1.35),.05,'Z','steel_dark',.018,6); g.pipe([(-.24,0,T-.06),(-.24,0,T+.10)],.028,'brass',8); g.pipe([(-.24,0,T+.10),(-.24,-.0,T+.12),(-.10,0,T+.13)],.010,'steel_worn',5)
    # drain with a small wheel
    g.pipe([(0,0,z0-.18),(0,-.0,.16),(0,-.10,.12),(0,-.66,.12)],.040,'steel_worn',9); g.lathe([(.06,-.07),(.075,-.04),(.075,.04),(.06,.07)],(0,-.46,.12),'brass',10,'Y',cap=(1,1)); g.pipe([(0,-.46,.12),(0,-.46,.29)],.012,'steel_worn',6); ringx(g,(0,-.46,.29),.075,.010,'red_worn_paint',16,5,'Z'); g.box((.15,.012,.012),(0,-.46,.29),'red_worn_paint'); g.box((.012,.15,.012),(0,-.46,.29),'red_worn_paint')
    # number, painted on round the belly
    k_=G(); S=Sheet(g,(-.22,-R-.002,z0+1.52),(1,0,0),(0,0,1),.4,.3,curl=lambda u,v:-(R-math.sqrt(max(0,R*R-(u-.22)**2)))); S.l=.003; S.type('3',0,-.07,.17,'sticker_white_paint',mono=False,align='C',bold=.17,wob=0)
    for i in range(9): a=-math.pi/2+(-1.3+.33*i); drip(g,((R+.003)*math.cos(a),(R+.003)*math.sin(a),z0+(.62 if i%2 else 1.28)),(math.cos(a),math.sin(a),0),.10+.05*(i*7%5),.014,'rust_stain',i,.002)
    col('tank',(1.25,1.25,2.75),(0,0,1.37)); col('pipe',(.16,.16,2.4),(.13,.70,1.2)); done(g,'tank_tall',14000,views=('front','back'),shots=[shot('near',(.7,-2.2,1.65),(0,0,1.5),32)])

def cable_drum():
    g=N_(.6,.35,.18); R=.75; Zc=R; q=random.Random(9)   # lies on its rims, side to the front
    for s in(-1,1):
        y=s*.42
        for side,rot in((0,0),(1,math.pi/2)):   # two layers of boards, crossed
            yy=y+s*(.018 if side==0 else -.018); n=9; w=2*R/n
            for i in range(n):
                a=-R+w*i+.003; b=a+w-.006; e=q.uniform(-.012,.012) if side==0 else 0
                if side==0 and s<0 and i==7: a+=.03
                def h(x): return math.sqrt(max(0.0004,(R*(1 if side==0 else .985))**2-x*x))
                c=[(a,-h(a)),(a+(b-a)/2,-h((a+b)/2)),(b,-h(b)),(b,h(b)+0*e),(a+(b-a)/2,h((a+b)/2)),(a,h(a))]; c=[(u,v) if rot==0 else (-v,u) for u,v in c]; F=[(u,yy-.017,Zc+v) for u,v in c]; B=[(u,yy+.017,Zc+v) for u,v in c]; m='wood_reel' if (i*5+side)%3 else 'wood_reel_b'
                g.add(F,[tuple(range(6))],m); g.add(B[::-1],[tuple(range(6))],m); [g.add([F[(j+1)%6],F[j],B[j],B[(j+1)%6]],[(0,1,2,3)],m) for j in range(6)]
        for k in range(6): a=math.pi*k/3+.26; p=(.40*math.cos(a),y+s*.036,Zc+.40*math.sin(a)); g.lathe([(.040,0),(.040,.005)] if s>0 else [(.040,-.005),(.040,0)],p,'steel_dark',10,'Y',cap=(s<0,s>0)); bolts(g,(p[0],p[1]+s*.005,p[2]),0,1,'Y',s,.020)
        g.lathe([(.05,.0),(.13,.0),(.13,.012),(.05,.012)] if s>0 else [(.05,-.012),(.13,-.012),(.13,0),(.05,0)],(0,y+s*.036,Zc),'steel_dark',14,'Y'); disc(g,(0,y+s*.0365,Zc),(0,s,0),.052,'void'); ringx(g,(0,y,Zc),R+.002,.010,'steel_dark',36,4)
    g.lathe([(.34,-.40),(.34,.40)],(0,0,Zc),'wood_reel_b',18,'Y')
    for l,(r,n) in enumerate(((.565,15),(.61,11))):
        for i in range(n): y=-.372+.0525*i+(.026 if l else 0); ringx(g,(0,y,Zc),r+q.uniform(-.004,.004),.0262,'rubber' if (i*3+l)%7 else 'black_crackle',26,6)
    y=-.372+.0525*11+.026; cable(g,[(.0,y,Zc+.61),(.32,y,Zc+.55),(.60,y-.03,Zc+.20),(.72,y-.06,Zc-.25),(.86,y-.12,.12),(1.10,y-.22,.028),(1.32,y-.42,.028)],.026,'rubber',7,5)
    g.pipe([(1.32,y-.42,.028),(1.36,y-.455,.028)],.014,'copper_bar',7)
    for x in(-1,1): 
        for yy in(-.42,.42): g.add([(x*.26,yy-.05,0),(x*.50,yy-.05,0),(x*.50,yy-.05,.16),(x*.26,yy+.05,0),(x*.50,yy+.05,0),(x*.50,yy+.05,.16)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)] if x>0 else [(2,1,0),(3,4,5),(1,4,3,0),(2,5,4,1),(0,3,5,2)],'wood_reel_b')
    S=Sheet(g,(.045,-.4565,Zc+.235),(1,0,0),(0,0,1),.5,.2); S.l=.0012; S.type('CABLE 4 x 95',0,.0,.040,'sticker_white_paint',mono=False,align='C',bold=.16,wob=.1); S.type('240 M',0,-.066,.040,'sticker_white_paint',mono=False,align='C',bold=.16,wob=.1)
    col('drum',(1.5,.95,1.5),(0,0,.75)); done(g,'cable_drum',12000,views=('front','back'),shots=[shot('near',(.9,-1.7,1.6),(0,0,.8),35)])

def tool_cart():
    g=N_(.5,.3,.15); W,D=.78,.44; q=random.Random(2)
    for x in(-1,1):
        for y in(-1,1): X,Y=x*.32,y*.16; g.lathe([(.06,-.018),(.06,.018)],(X,Y,.06),'rubber',14,'X',cap=(1,1)); g.lathe([(.03,-.021),(.03,.021)],(X,Y,.06),'steel_worn',10,'X',cap=(1,1)); [g.box((.006,.05,.10),(X+s*.026,Y,.09),'steel_worn') for s in(-1,1)]; g.box((.07,.07,.01),(X,Y,.14),'steel_worn'); g.box((.03,.03,.74),(x*(W/2-.015),y*(D/2-.015),.50),'mach_blue_paint')
    for z in(.155,.86): g.box((W,D,.012),(0,0,z),'mach_blue_paint',b=.003,cut=.3); [g.box((W,.010,.06),(0,s*(D/2-.005),z+.03),'mach_blue_paint') for s in(-1,1)]; [g.box((.010,D,.06),(s*(W/2-.005),0,z+.03),'mach_blue_paint') for s in(-1,1)]
    g.box((W-.04,D-.05,.36),(0,.0,.665),'mach_blue_paint',b=.006,cut=.3)
    for k in range(3): pull=.10 if k==1 else 0; z=.565+.115*k; g.box((W-.08,.014,.10),(0,-D/2+.012-pull,z),'mach_blue_paint',b=.004); g.box((.30,.014,.012),(0,-D/2-.004-pull,z+.03),'steel_worn',b=.002); 
    [g.box((.012,.12,.07),(s*(W/2-.06),-D/2-.035,.675),'steel_worn') for s in(-1,1)]; g.box((W-.12,.10,.004),(0,-D/2-.035,.645),'steel_dark'); [g.pipe([(-.26+.075*k,-D/2-.07,.655),(-.26+.075*k,-D/2+.0,.655)],.008+.001*k,'chrome_bright',7) for k in range(7)]
    g.pipe([(W/2,-.16,.90),(W/2+.09,-.16,.96),(W/2+.09,.16,.96),(W/2,.16,.90)],.012,'steel_worn',7)
    # tools on top: big spanner, hammer, pipe wrench, rag, oil can, jar with bolts
    t=.8675
    g.box((.24,.024,.008),(-.12,-.10,t+.004),'steel_worn',rot=(0,0,.25),b=.002); [g.lathe([(.026,0),(.026,.010)],(-.12+s*.125*math.cos(.25),-.10+s*.125*math.sin(.25),t),'steel_worn',8,cap=(1,1)) for s in(-1,1)]; g.pipe([(-.30,.04,t+.014),(-.05,.09,t+.014)],.012,'wood_panel_a',7); g.box((.035,.10,.034),(-.03,.094,t+.018),'steel_dark',rot=(0,0,.2),b=.005)
    crumple(g,.20,-.10,t,.075,4,'fabric_rag'); g.lathe([(.045,0),(.048,.01),(.048,.09),(.012,.15),(.008,.17)],(.25,.09,t),'steel_dark',14,cap=(1,1)); g.pipe([(.25,.09,t+.165),(.30,.09,t+.21),(.36,.09,t+.235)],.004,'brass',5); g.lathe([(.032,0),(.034,.004),(.034,.075),(.028,.085)],(.10,.11,t),'glass',12,cap=(1,1)); [g.lathe([(.009,0),(.008,.008)],(.10+.016*math.cos(k*1.3),.11+.016*math.sin(k*1.3),t+.006+.007*k),'steel_worn',6,cap=(1,1),smooth=False) for k in range(7)]
    g.box((.34,.20,.16),(-.14,.02,.245),'mach_dark_paint',b=.008); g.pipe([(-.24,.02,.325),(-.24,.02,.36),(-.04,.02,.36),(-.04,.02,.325)],.007,'steel_worn',6); cable(g,[(.14+.07*math.cos(k*.7),.0+.10*math.sin(k*.7),.175+.0045*k) for k in range(20)],.010,'rubber',5,1)
    boxchips(g,(W,D,.07),(0,0,.885),6,.014,.005,4,'tftltr'); col('cart',(.80,.46,.95),(0,0,.475)); done(g,'tool_cart',6000,views=('front','back'),shots=[shot('near',(.4,-1.1,1.55),(0,0,.7),40)])

def locker_row():
    g=N_(.55,.35,.18); n=5; w=.38; W=n*w; D=.50; H=1.85; z0=.10; q=random.Random(12); F=-D/2
    g.box((W,D,.02),(0,0,z0+.01),'locker_paint'); g.box((W,.012,H),(0,D/2-.006,z0+H/2),'locker_paint',cut=.6); g.add([(-W/2,F,z0+H),(W/2,F,z0+H),(W/2,D/2,z0+H+.10),(-W/2,D/2,z0+H+.10)],[(0,1,2,3)],'locker_paint'); g.add([(W/2,D/2,z0+H),(-W/2,D/2,z0+H),(-W/2,D/2,z0+H+.10),(W/2,D/2,z0+H+.10)],[(0,1,2,3)],'locker_paint'); [g.add(([(s*W/2,F,z0+H),(s*W/2,D/2,z0+H),(s*W/2,D/2,z0+H+.10)])[::s],[(0,1,2)],'locker_paint') for s in(-1,1)]
    for i in range(n+1): g.box((.012 if 0<i<n else .016,D,H),(-W/2+w*i,0,z0+H/2),'locker_paint',cut=.6)
    [g.box((.04,.04,.10),(x,y,.05),'steel_dark') for x in(-W/2+.03,-W/6,W/6,W/2-.03) for y in(-.2,.2)]
    for i in range(n):
        x=-W/2+w*(i+.5); A={1:1.9,3:.22}.get(i,0.); M=Matrix.Translation((x-w/2+.01,F-.004,z0+H/2+.005))@Matrix.Rotation(-A,4,'Z'); m='locker_b_paint' if i==4 else 'locker_paint'; d=G(); dw=w-.022
        d.box((dw,.016,H-.03),(dw/2,0,0),m,b=.003,cut=.5)
        for zz in(.62,-.62):
            for k in range(5): d.box((dw*.55,.010,.010),(dw/2,-.011,zz+.035*k),m,rot=(.6,0,0)); d.box((dw*.55,.002,.012),(dw/2,-.0088,zz+.035*k-.014),'ink_dark')
        d.box((.022,.03,.12),(dw-.035,-.018,.0),'steel_worn',b=.004); d.box((.075,.003,.045),(dw/2,-.0095,.52),'brass_bright')
        if i!=1: S=Sheet(d,(dw/2,-.0112,.52),(1,0,0),(0,0,1),.07,.04); S.l=.0005; S.type(str(11+i),0,-.013,.026,'ink_dark',mono=False,align='C',bold=.17,wob=0)
        boxchips(d,(dw,.016,H-.03),(dw/2,0,0),6,.013,.004,i+3,'flfr'); [blot(d,(q.uniform(.05,dw-.05),-.0085,q.uniform(-.85,-.4)),(0,-1,0),q.uniform(.012,.035),'rust_spot',10,i*7+j,1.4,.0012) for j in range(3)]
        for (mm,sm),(V,Fc) in d.d.items(): g.add([M@Vector(v) for v in V],Fc,mm,sm)
        if A: g.box((w-.02,D-.03,.008),(x,.0,z0+H-.32),'locker_paint'); g.pipe([(x-w/2,.02,z0+H-.42),(x+w/2,.02,z0+H-.42)],.008,'steel_worn',6)
    x=-W/2+w*1.5   # open one: overall on its hook, boots, a helmet on the shelf
    g.pipe([(x,.02,z0+H-.42),(x,.02,z0+H-.50),(x-.12,.02,z0+H-.56)],.004,'steel_worn',4); rows=[]
    for j in range(9):
        t=j/8; hw=.05+.085*min(1,t*4)-.02*math.sin(t*3); rows.append([(x+hw*math.cos(a)*(1+.10*math.sin(5*a+j)),.04+.05*math.sin(a)*(1+.2*math.sin(4*a+2)),z0+H-.52-.95*t) for a in[2*math.pi*k/14 for k in range(15)]])
    g.strip(rows[::-1],'fabric_overall',True)
    for s in(-1,1): bx=x+s*.07; g.lathe([(.05,0),(.052,.03),(.046,.10),(.050,.26)],(bx,.05,z0+.02),'leather_boot',10,cap=(1,0)); g.lathe([(.05,.0),(.05,.05),(.03,.075),(0,.08)],(bx,-.05,z0+.02),'leather_boot',10)
    g.lathe([(.14,0),(.12,.01),(.118,.05),(.09,.11),(.0,.14)],(x,.02,z0+H-.315),'bakelite_plastic',16); boxchips(g,(W,D,.02),(0,0,z0+.012),6,.02,.006,2,'tf'); g.box((.30,.22,.12),(-W/2+.35,.06,z0+H+.10),'carton',rot=(math.atan(.2),0,.2)) 
    a=1.9; col('lockers',(W+.02,D+.03,1.98),(0,0,.99)); done(g,'locker_row',10000,views=('front','back'),shots=[shot('near',(.5,-1.8,1.6),(-.15,0,1.1),35)])

def mould_block(g,at,w,h,kind,seed,lean=0.,yaw=0.,m='conc_plaster'):
    """Half of a two-part plaster mould, hollow side to the front. kind: face, hand, foot."""
    q=random.Random(seed); T=.12; nx,nz=(20,26) if kind=='face' else (16,20); E=Euler((-lean,0,yaw)).to_matrix(); o=Vector(at); gs=lambda x,s:math.exp(-(x/s)**2)
    def deep(u,v):   # u,v in -1..1
        if kind=='face':
            e=max(0,1-(u/.66)**2-((v-.02)/.80)**2); d=.062*e**.38 if e>0 else 0; d+=min(1,e*2)*(.034*gs(u,.10)*gs(v+.02,.20)+.016*gs(u,.17)*gs(v+.16,.07)-.026*(gs(u-.27,.15)+gs(u+.27,.15))*gs(v-.18,.09)+.012*gs(u,.24)*gs(v+.38,.055)-.012*gs(u,.26)*gs(v+.47,.035)+.010*gs(u,.22)*gs(v+.60,.08)); return max(0,d)
        if kind=='hand':
            d=.040*max(0,1-(u/.42)**2-((v+.35)/.42)**2)**.5; 
            for k,(x,l) in enumerate(((-.32,.45),(-.11,.62),(.11,.66),(.32,.52))): e=max(0,1-((u-x*(1+.25*max(0,v)))/.095)**2); d=max(d,.030*e**.5*(1 if -.3<v<l else 0))
            t=(v+.25)*.8+(.0); e=max(0,1-((u+.45+(v+.2)*.5)/.12)**2); return max(d,.030*e**.5*(1 if -.45<v<.12 else 0))
        e=max(0,1-((u-.08*v)/(.40+.10*v))**2-(v/.86)**2); return .055*e**.5
    rows=[[o+E@Vector((w/2*(i/nx*2-1),-T/2+deep(i/nx*2-1,j/nz*2-1),h/2+h/2*(j/nz*2-1))) for i in range(nx+1)] for j in range(nz+1)]; g.strip(rows,m,True)
    bk=[o+E@Vector((x*w/2,T/2,z)) for x,z in((-1,0),(1,0),(1,h),(-1,h))]; g.add(bk[::-1],[(0,1,2,3)],m); fr=[rows[0],[r[-1] for r in rows],rows[-1][::-1],[r[0] for r in rows][::-1]]
    for e_,(a,b) in zip(fr,((0,1),(1,2),(2,3),(3,0))): g.add(list(e_)+[bk[b],bk[a]],[tuple(range(len(e_)+2))[::-1]],m)
    for x,z in((-.86,.07),(.86,.07),(-.86,.93),(.86,.93)): p=o+E@Vector((x*w/2,-T/2-.001,h*z)); disc(g,p,E@Vector((0,-1,0)),.012,'ink_dark',8)
def mould_rack():
    g=N_(.42,.22,.15); W,D,H=2.0,.62,2.05; q=random.Random(21)
    for x in(-1,0,1):
        for y in(-1,1): g.box((.045,.045,H),(x*(W/2-.022),y*(D/2-.022),H/2),'steel_dark'); g.box((.10,.10,.008),(x*(W/2-.022),y*(D/2-.022),.004),'steel_worn')
    LV=(.16,.68,1.20,1.72)
    for z in LV:
        for k in range(5): g.box((W-.02,.112,.030),(q.uniform(-.006,.006),-D/2+.068+.121*k,z-.015),'wood_reel' if (k+int(z*9))%3 else 'wood_reel_b',b=.003,cut=.5)
        [g.box((W,.03,.05),(0,s*(D/2-.018),z-.055),'steel_dark',cut=.7) for s in(-1,1)]
    g.pipe([(-W/2+.02,D/2,.1),(W/2-.02,D/2,H-.1)],.010,'steel_worn',5); g.pipe([(W/2-.02,D/2+.012,.1),(-W/2+.02,D/2+.012,H-.1)],.010,'steel_worn',5)
    J=[(0,(-.74,'foot'),(-.45,'foot'),(.22,'face'),(.68,'face')),(1,(-.72,'face'),(-.30,'face'),(.24,'hand'),(.52,'hand'),(.80,'hand')),(2,(-.70,'hand'),(-.42,'hand'),(.30,'face'),(.72,'face'))]
    for l,*it in J:
        for k,(x,kd) in enumerate(it): w,h={'face':(.31,.40),'hand':(.23,.36),'foot':(.22,.38)}[kd]; mould_block(g,(x,-.12+q.uniform(-.04,.04),LV[l]),w,h,kd,l*9+k,.16+q.uniform(0,.08),q.uniform(-.14,.14),'conc_plaster' if (l+k)%3 else 'conc_mould')
        for k in range(3): x=-.7+.68*k+q.uniform(-.1,.1); g.box((.28,.12,.33),(x,.19,LV[l]+.165),'conc_mould',rot=(0,0,q.uniform(-.08,.08)),b=.012)
    # top: closed pairs, tied; one empty place with its outline in the dust
    for k,x in enumerate((-.72,-.30,.66)): g.box((.34,.40,.12),(x,0,LV[3]+.06),'conc_plaster',b=.014); g.box((.34,.40,.12),(x+.008,.004,LV[3]+.186),'conc_mould',b=.014); [g.box((.352,.022,.252),(x+.004,s*.11,LV[3]+.124),'strap_leather') for s in(-1,1)]
    g.lathe([(.12,0),(.15,.16),(.145,.16),(.115,.01),(0,.01)],(.20,.0,LV[3]),'steel_worn',16); blot(g,(.20,.0,LV[3]+.05),(0,0,1),.12,'conc_plaster',14,1)
    for l,x,t in((0,.45,'FACE'),(1,-.5,'FACE'),(1,.52,'HAND L'),(2,-.56,'HAND R'),(2,.5,'FACE'),(0,-.6,'FOOT')): S=Sheet(g,(x,-D/2-.0035,LV[l]-.052),(1,0,0),(0,0,1),.13,.045,seed=l*3+int(x*9),old=.7); S.body('paper_old',2,2); S.type(t,0,-.009,.018,'ink',mono=False,align='C',bold=.16,wob=.3)
    for i in range(26): blot(g,(q.uniform(-.95,.95),q.uniform(-.30,.05),LV[i%4]+.0008),(0,0,1),q.uniform(.012,.04),'conc_plaster',8,i,1.4,.001)
    for i in range(8): x=q.uniform(-.8,.8); g.box((q.uniform(.02,.05),q.uniform(.02,.04),q.uniform(.012,.03)),(x,-.40-q.uniform(0,.10),.010),'conc_plaster',rot=(q.uniform(-.2,.2),0,q.random()*3))
    col('rack',(2.02,.66,2.05),(0,0,1.02)); done(g,'mould_rack',22000,views=('front','back'),shots=[shot('near',(.5,-1.6,1.6),(.1,0,1.15),35)])

def roots(g,q,start,d,L,r,depth,grav,bound,m=('growth_a_ink','growth_b_ink')):
    P=[Vector(start)]; R=[r]; n=max(4,int(L/.11)); d=Vector(d).normalized()
    for i in range(n): d=(d+Vector((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1)))*.34+grav(P[-1])).normalized(); P.append(bound(P[-1]+d*L/n,r*(1-.8*(i+1)/n))); R.append(max(.004,r*(1-.86*((i+1)/n)**1.2)*(1+.16*math.sin(i*2.1+r*90))))
    tube(g,P,R,m[depth%2],8 if r>.04 else 6 if r>.018 else 4,.10,q)
    if depth>0:
        for k in range(q.randint(2,3) if depth>1 else 2): i=q.randint(1,max(2,n-2)); e=(P[min(i+1,n)]-P[i-1]).normalized(); s=e.cross(Vector((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1)))).normalized(); roots(g,q,P[i],e*.55+s,L*q.uniform(.42,.62),R[i]*.66,depth-1,grav,bound,m)
    else: g.lathe([(0,-1.0*R[-1]-.006),(R[-1]+.007,0),(0,R[-1]+.006)],tuple(P[-1]),'growth_tip_ink',6)
def core_growth_a():   # on the floor: comes out of one knot and creeps outwards
    g=N_(.7,.10,.05); q=random.Random(31); B=lambda p,r:Vector((max(-1.4,min(1.4,p.x)),max(-1.1,min(1.1,p.y)),max(r*.55,min(.55,p.z)))); G_=lambda p:Vector((0,0,-1.2*p.z-.06))
    for k in range(9): a=2*math.pi*k/9+q.uniform(-.2,.2); roots(g,q,(.10*math.cos(a),.08*math.sin(a),.16),(math.cos(a)*1.3,math.sin(a),.35),q.uniform(1.0,1.5),q.uniform(.055,.085),2,G_,B)
    for k in range(7): a=.9*k; g.lathe([(0,-.10),(.10,-.07),(.14,0),(.10,.08),(0,.12)],(.13*math.cos(a),.11*math.sin(a),.10+.02*(k%3)),('growth_a_ink','growth_b_ink')[k%2],9)
    done(g,'core_growth_a',14000,shots=[shot('near',(.6,-1.9,1.5),(0,0,.1),35)])
def core_growth_b():   # on a wall (the wall is at y 0 behind it), climbs from the floor
    g=N_(.7,.10,.05); q=random.Random(47); B=lambda p,r:Vector((max(-1.1,min(1.1,p.x)),min(-r*.55,max(-.32,p.y)),max(r*.5,min(2.75,p.z)))); G_=lambda p:Vector((0,-1.4*p.y+.03,.10))
    for k in range(7): x=-.36+.12*k; roots(g,q,(x,-.10,.02),(x*1.6+q.uniform(-.2,.2),0,1.2),q.uniform(1.7,2.6),q.uniform(.045,.08),2,G_,B)
    for k in range(5): a=-.32+.16*k; roots(g,q,(a,-.10,.06),(a,-1,.0),.45,.05,1,lambda p:Vector((0,0,-.8*p.z)),lambda p,r:Vector((p.x,max(-.55,min(-r*.5,p.y)),max(r*.5,p.z))))
    done(g,'core_growth_b',14000,shots=[shot('near',(.6,-2.0,1.5),(0,0,1.2),35)])

def rail_3m():
    g=N_(.4,.25,.12); m='steel_rail'
    g.pipe([(-1.476,0,.0),(-1.476,0,1.0),(-1.42,0,1.05),(1.42,0,1.05),(1.476,0,1.0),(1.476,0,0)],.024,m,9); [g.pipe([(-1.476,0,z),(1.476,0,z)],.014,m,6) for z in(.38,.71)]; [g.pipe([(x,0,0),(x,0,1.05)],.020,m,7) for x in(-.5,.5)]; g.box((2.95,.008,.11),(0,.018,.07),'steel_plate_a',cut=.8)
    for x in(-1.44,-.5,.5,1.44): g.box((.11,.11,.010),(x,0,.005),'steel_dark'); [g.lathe([(.009,0),(.008,.010)],(x+a*.038,b*.038,.010),'steel_worn',6,cap=(0,1),smooth=False) for a in(-1,1) for b in(-1,1)]
    [g.pipe([(a,0,1.0505),(b,0,1.0505)],.0243,'steel_edge',9) for a,b in((-1.0,-.45),(.1,.3),(.7,1.25))]; col('rail',(3.0,.08,1.08),(0,0,.54)); done(g,'rail_3m',2000,views=('front',))
run([core_heart,valve_station,core_bridge,cabin_desk,conduit_chair,main_switch,pump_big,transformer,tank_tall,cable_drum,tool_cart,locker_row,mould_rack,core_growth_a,core_growth_b,rail_3m])
