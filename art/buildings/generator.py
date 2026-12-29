# Open-frame three-cylinder diesel generator set, 2 m skid. Radiator left (-X), alternator and controls right.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start(.45)
g=G(); EG='paint_green'; mat('skid','2B3036','matte'); mat('core','23282D','matte'); mat('green_dk','3A5044','matte')
Z=.62   # shaft height of fan / crank line is lower
# --- skid
for s in(-1,1):
    y=s*.36; g.box((2.0,.02,.14),(0,y,.07),'skid',cut=.34)
    for z in(.008,.132): g.box((2.0,.07,.016),(0,y-s*.025,z),'skid',cut=.5)
    for x in(-.72,.72): g.lathe([(.034,-.012),(.034,.012)],(x,y,.07),'core',8,'Y',cap=(1,1))
for x in(-.97,-.55,.12,.6,.97): g.box((.06,.70,.12),(x,0,.07),'skid')
for x,y in((-.45,.24),(-.45,-.24),(.05,.24),(.05,-.24),(.72,.2),(.72,-.2)):
    g.lathe([(.045,.14),(.036,.165),(.045,.19)],(x,y,0),'rubber',8); g.box((.12,.10,.018),(x,y,.198),'steel_dark')
# --- radiator
rx=-.875
g.box((.10,.78,.09),(rx,0,.185),'skid',b=.01); g.box((.13,.78,.13),(rx,0,1.085),'skid',b=.03)
for s in(-1,1): g.box((.10,.07,.86),(rx,s*.355,.64),'skid',b=.008,cut=.45)
g.box((.05,.66,.82),(rx,0,.63),'core',cut=.28)
for i in range(15): g.box((.012,.64,.012),(rx-.045,0,.27+i*.053),'steel_dark',rot=(0,.6,0),skip='-y+y')
for y in(-.16,.16): g.box((.008,.012,.78),(rx-.052,y,.63),'steel_dark')
g.lathe([(.034,1.15),(.034,1.175),(.02,1.185)],(rx,-.2,0),'brass',8,cap=(0,1))
g.pipe([(rx+.05,.18,1.08),(-.70,.18,1.09),(-.58,.13,1.03),(-.53,.10,.98)],.028,'rubber',7); g.pipe([(rx+.05,-.22,.25),(-.72,-.20,.25),(-.6,-.17,.33),(-.55,-.15,.38)],.028,'rubber',7)
# shroud ring + wire fan guard
g.lathe([(.335,.05),(.335,.13),(.345,.13),(.345,.05)][::-1],(rx-.01,0,Z),'skid',20,'X')
gx=-.665
for r in(.33,.22,.11): g.pipe([(gx,r*math.cos(a),Z+r*math.sin(a)) for a in[2*math.pi*k/16 for k in range(16)]],.005,'steel',3,closed=True,smooth=False)
for k in range(8):
    a=2*math.pi*(k+.5)/8; g.wire((gx,.07*math.cos(a),Z+.07*math.sin(a)),(gx,.335*math.cos(a),Z+.335*math.sin(a)),.005); 
    if k%2: g.wire((gx,.335*math.cos(a),Z+.335*math.sin(a)),(rx+.1,.34*math.cos(a),Z+.34*math.sin(a)),.006)
# --- engine
g.box((.70,.36,.44),(-.20,0,.54),EG,b=.018,cut=.24); g.box((.62,.28,.13),(-.20,0,.275),'green_dk',b=.03,cut=.3)
g.box((.72,.42,.03),(-.20,0,.345),EG,b=.006,cut=.3)
CX=(-.43,-.205,.02)
for x in CX:
    g.box((.195,.34,.13),(x,0,.83),EG,b=.012); g.box((.165,.25,.085),(x,.02,.935),'green_dk',b=.028)
    g.lathe([(.014,.977),(.014,.995)],(x,.02,0),'steel',6,cap=(0,1))
    for y in(-.15,.155):
        for q in(-.07,.07): g.lathe([(.013,.893),(.013,.91)],(x+q,y,0),'steel_dark',6,cap=(0,1))
    # injector and its steel pipe down to the pump
    g.lathe([(.018,.895),(.018,.955),(.01,.985)],(x+.02,-.145,0),'steel',6,cap=(0,1))
    px=-.33+CX.index(x)*.055
    g.pipe([(x+.02,-.145,.975),(x+.02,-.20,.985),(x+.02-.02,-.245,.93),((x+px)/2,-.265,.80),(px,-.265,.72),(px,-.25,.655)],.0065,'steel',5)
    g.box((.10,.012,.09),(x,-.185,.66),'green_dk',b=.004) if x>-.1 else None
# injection pump, fuel + oil filter, starter, dipstick (front side)
g.box((.24,.12,.14),(-.275,-.235,.58),'steel',b=.015); g.lathe([(.055,-.43),(.06,-.40)],(0,-.235,.57),'steel_dark',10,'X',cap=(1,1))
for i in range(3): g.lathe([(.016,.64),(.016,.665)],(-.33+i*.055,-.245,0),'steel_dark',6)
g.box((.09,.09,.04),(.03,-.235,.625),'steel_dark',b=.006); g.lathe([(.02,.445),(.05,.455),(.052,.60),(.045,.607)],(.03,-.245,0),'paint_cream',10,cap=(1,0))
g.pipe([(.0,-.245,.64),(-.05,-.27,.67),(-.12,-.275,.64),(-.16,-.25,.60)],.007,'brass',5)
g.lathe([(.05,-.12),(.055,-.10),(.055,.10),(.045,.12)],(.02,-.25,.42),'steel_dark',10,'X',cap=(1,1)); g.lathe([(.028,-.09),(.028,.07)],(.03,-.25,.49),'steel_dark',8,'X',cap=(1,1))
g.pipe([(-.52,-.17,.38),(-.52,-.23,.5),(-.52,-.22,.72)],.006,'steel',5); g.pipe([(-.52,-.22,.72),(-.50,-.22,.76),(-.54,-.22,.76)],.006,'brass',4,closed=True)
# crank and water-pump pulleys with V-belt
for z,r in((.40,.085),(Z,.06)): g.lathe([(r,-.05),(r*.82,-.035),(r,-.02)],(-.555,0,z),'steel_dark',12,'X',cap=(1,1))
B=[(-.59,.088*math.cos(a),.40+.088*math.sin(a)) for a in[math.pi+k*math.pi/5 for k in range(6)]]+[(-.59,.063*math.cos(a),Z+.063*math.sin(a)) for a in[k*math.pi/4 for k in range(5)]]
g.pipe(B,.011,'rubber',4,closed=True,smooth=False)
g.lathe([(.035,-.665),(.035,-.55)],(0,0,Z),'steel_dark',8,'X')
# air cleaner (oil-bath canister) on top left
g.lathe([(.075,.99),(.095,1.0),(.095,1.14),(.108,1.15),(.108,1.185),(.05,1.215)],(-.49,-.05,0),'skid',14,cap=(1,1)); g.lathe([(.014,1.21),(.014,1.235)],(-.49,-.05,0),'steel',6,cap=(0,1))
g.lathe([(.042,-.42),(.042,.06)],(0,-.05,1.03),'skid',9,'X',cap=(1,1))
for x in CX[1:]: g.pipe([(x+.02,-.05,1.03),(x+.02,-.09,.99),(x+.02,-.12,.90)],.026,'skid',7)
# exhaust: manifold at the back, silencer, stack
for x in CX: g.pipe([(x,.15,.84),(x,.23,.84),(x+.03,.255,.82)],.028,'rust',7)
g.lathe([(.042,-.50),(.045,-.46),(.045,.07),(.03,.09)],(0,.265,.82),'rust',9,'X',cap=(1,1))
g.pipe([(-.18,.265,.84),(-.18,.275,.95),(-.18,.29,1.06)],.032,'rust',8); g.box((.10,.10,.014),(-.18,.27,.90),'steel_dark')
g.lathe([(.03,-.46),(.082,-.43),(.082,.02),(.03,.05)],(0,.29,1.10),'rust',12,'X',cap=(1,1))
g.pipe([(-.43,.29,1.10),(-.49,.29,1.11),(-.52,.29,1.16),(-.52,.29,1.30)],.030,'rust',8,cap=False)
# --- bell housing + alternator
ax=.50
g.lathe([(.23,.13),(.30,.155),(.30,.27),(.27,.30)],(0,0,ax),EG,18,'X',cap=(1,1))
for k in range(9): a=2*math.pi*k/9; g.lathe([(.012,.27),(.012,.285)],(0,.283*math.cos(a),ax+.283*math.sin(a)),'steel',5,'X',cap=(0,1))
g.lathe([(.265,.30),(.265,.42),(.25,.425),(.25,.70),(.265,.705),(.265,.80),(.235,.86),(.10,.875)],(0,0,ax),'paint_grey',18,'X',cap=(0,1))
for k in range(18):
    a=2*math.pi*(k+.5)/18; q=(0,0,0)
    if math.sin(a)>.55: continue
    g.box((.26,.016,.022),(.563,.256*math.cos(a),ax+.256*math.sin(a)),'paint_grey',rot=(a,0,0))
for k in range(12): a=2*math.pi*(k+.5)/12; g.box((.010,.075,.026),(.862,.17*math.cos(a),ax+.17*math.sin(a)),'core',rot=(a,0,0),skip='-x')
for y in(-.2,.2): g.box((.30,.08,.10),(.60,y,.255),'paint_grey',b=.008)
g.box((.40,.34,.12),(.565,0,.79),'paint_grey',b=.012)
# --- control cabinet, face towards the player
px,pz,py=.565,1.07,-.12
g.box((.50,.24,.44),(px,0,pz),'paint_green',b=.014,cut=.26); fy=py-.004
g.box((.44,.012,.38),(px,fy,pz),'plastic_black',b=.003)
ND=[]
def dial(x,z,r,ang):
    g.lathe([(r*1.14,-.016),(r*1.14,0)],(x,fy-.004,z),'steel_dark',14,'Y',cap=(0,0)); g.lathe([(r,-.012),(r,0)],(x,fy-.004,z),'paint_cream',14,'Y',cap=(1,0))
    y=fy-.0175; ND.append((x,z,r))
    for a in(-.6,.2,1.05,1.9,2.75,3.6): g.add([(x+math.cos(a)*r*.74-.002,y,z+math.sin(a)*r*.74),(x+math.cos(a)*r*.95+.002,y,z+math.sin(a)*r*.95),(x+math.cos(a+.1)*r*.95,y,z+math.sin(a+.1)*r*.95)],[(0,1,2),],'ink')
dial(px-.14,pz+.095,.054,3.4); dial(px,pz+.095,.054,3.4); dial(px+.14,pz+.095,.054,3.4)
dial(px-.165,pz-.03,.03,3.3); dial(px-.085,pz-.03,.03,3.3)
for i,m in enumerate(('glass','glass','paint_red')): g.lathe([(.014,-.018),(.017,0)],(px+.03+i*.055,fy-.004,pz-.025),m if m!='glass' else 'plastic_grey',8,'Y',cap=(1,0))
g.lathe([(.022,-.012),(.022,0)],(px-.16,fy-.004,pz-.125),'brass',8,'Y',cap=(1,0)); g.box((.008,.02,.03),(px-.16,fy-.02,pz-.125),'steel')
g.box((.115,.004,.034),(px-.035,fy-.007,pz-.105),'paint_cream',skip='+y'); g.text('START',.03,(px-.035,fy-.0095,pz-.105),'ink',depth=0)
g.box((.13,.02,.10),(px+.125,fy-.008,pz-.10),'steel_dark',b=.004); g.box((.10,.006,.012),(px+.125,fy-.02,pz-.10),'core')
g.pipe([(px+.18,.0,pz-.2),(px+.27,-.02,pz-.24),(px+.27,-.05,.60),(px+.2,-.05,.55)],.014,'rubber',6)
# battery and leads on the skid
g.box((.26,.17,.17),(.27,-.265,.245),'plastic_black',b=.008); g.box((.27,.18,.02),(.27,-.265,.155),'skid')
for q,m in((-.09,'rubber'),(.09,'paint_red')):
    g.lathe([(.013,.33),(.013,.355)],(.27+q,-.265,0),'steel',6,cap=(0,1)); g.pipe([(.27+q,-.265,.35),(.27+q-.02,-.285,.40),(.18+q*.3,-.29,.43),(.12,-.27,.42)],.009,m,5)
g.count(); g.obj('generator')
f=G(); f.lathe([(.055,-.03),(.055,.03)],m='steel_dark',n=10,axis='X',cap=(1,1))
for k in range(6):
    a=k*math.pi/3; R=Euler((a,0,0)).to_matrix(); tw=Euler((0,0,.0)).to_matrix(); P=[]
    for r,w,p in((.04,.030,.9),(.17,.062,.6),(.295,.070,.42)):
        for s in(-1,1): P.append(R@Vector((s*w*math.sin(p),s*w*math.cos(p),r)))
    n=len(P); q=[p+Vector((.006,0,0)) for p in P]
    f.add(P+q,[(0,1,3,2),(2,3,5,4),(6,8,9,7),(8,10,11,9),(0,2,8,6),(2,4,10,8),(1,7,9,3),(3,9,11,5),(4,5,11,10)],'steel')
o=f.obj('fan'); o.location=(-.715,0,Z)
l=G(); l.lathe([(.016,-.03),(.016,.03)],m='steel',n=8,axis='X',cap=(1,1)); l.box((.014,.10,.018),(0,-.05,0),'steel'); l.box((.024,.075,.032),(0,-.125,0),'paint_cream',b=.008)
o=l.obj('lever'); o.location=(px+.125,fy-.02,pz-.10); o.rotation_euler=(math.radians(38),0,0)
for i,(x,z,r) in enumerate(ND):                          # needles point left at rest and turn clockwise about the dial's axis
    n=G(); n.add([(-r*.18,0,.0045),(-r*.18,0,-.0045),(r*.82,0,0)],[(0,1,2)],'paint_red'); n.add([(-r*.18,0,.0045),(-r*.18,0,-.0045),(r*.82,0,0)],[(0,2,1)],'paint_red'); o=n.obj(f'needle_{i}'); o.location=(x,fy-.0205,z); o.rotation_euler=(0,-math.radians(215),0)
n=G(); n.lathe([(.013,-.022),(.016,0)],m='glow_warm',n=10,axis='Y',cap=(1,0)); o=n.obj('run_lamp'); o.location=(px+.03,fy-.005,pz-.025)
marker('at_smoke',(-.52,.29,1.32)); col('body',(2.,.9,1.3),(0,0,.65))
finish('generator',7000,samples=64,shots=[('eye',(.5,-1.9,1.65),(-.05,0,.68),None,1,32),('panel',(.75,-1.0,1.35),(.45,0,1.0),None,1,40),('left',(-1.5,-1.5,1.2),(-.3,0,.65),None,1,35)])
