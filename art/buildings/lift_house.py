# Concrete head building of the Ashmoor lift. Front -Y. Doors slide behind the front wall into its pocket.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start(1.1)
g=G(); F=.05
for n,h in(('conc_a','7F858B'),('conc_b','8A9095'),('conc_c','757B82'),('car_wall','8E979B'),('car_low','5E6B70'),('stain','666C70')): mat(n,h,'matte')
CM=['conc_a','conc_b','conc_a','conc_c']
YF=-2.0; YB=2.95; HB=3.86; OW,OH=1.1,2.40            # front plane, back plane, body height, opening half width / height
# --- body: dark core with cast panels standing on it (shadow joints), tie holes
def panels(place,us,vs,hole=None,ties=True,mat_i=0,skip=''):
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            a,b,c,d=us[i],us[i+1],vs[j],vs[j+1]
            if hole and hole((a+b)/2,(c+d)/2): continue
            place((a+b)/2,(c+d)/2,b-a-.028,d-c-.028,CM[(i*3+j*2+mat_i)%4],ties)
def front(u,v,w,h,m,ties):
    g.box((w,.06,h),(u,YF+.0,v),m,b=.014,cut=.75,skip='+y')
    if ties:
        for s in(-1,1):
            for t in(-1,1): g.add([(u+s*(w/2-.17)+.021*math.cos(a),YF-.0315,v+t*(h/2-.17)+.021*math.sin(a)) for a in[k*math.pi/2 for k in range(4)]],[tuple(range(4))],'steel_dark')
us=[-4,-3.03,-2.06,-OW-.16,OW+.16,2.06,3.03,4]; vs=[0,1.28,OH+.16,HB]
panels(front,us,vs,lambda u,v:abs(u)<OW+.1 and v<OH)
def side(s):
    def f(u,v,w,h,m,ties): g.box((.06,w,h),(s*3.97,u,v),m,cut=1.25,skip='-x' if s>0 else '+x')
    return f
sv=[0,1.28,OH+.16,HB]; su=[YF-.03,-.75,.5,1.75,YB+.03]
panels(side(1),su,sv,mat_i=1); panels(side(-1),su,sv,mat_i=2)
panels(lambda u,v,w,h,m,t:g.box((w,.06,h),(u,YB,v),m,cut=1.6,skip='-y'),[-4,-2,0,2,4],[0,1.28,OH+.16,HB])
g.box((7.88,.02,HB),(0,YB-.03,HB/2),'steel_dark'); 
for s in(-1,1): g.box((.02,4.9,HB),(s*3.94,.47,HB/2),'steel_dark'); g.box((3.94-OW,.02,HB),(s*(3.94+OW)/2,YF+.03,HB/2),'steel_dark')
g.box((2*OW,.02,HB-OH),(0,YF+.03,(HB+OH)/2),'steel_dark')
# parapet and roof snow
g.box((8.08,5.1,.10),(0,.475,HB+.05),'concrete_dark',b=.02,cut=1.6); g.snow(7.98,5.0,.30,(0,.475,HB+.10),step=1.2,over=.09,sd=1)
# lift motor room on the roof, louvres and a ladder
tx,ty,tw,td=0,.75,3.5,2.9; tz0,tz1=HB+.05,4.70
for s in(-1,1):
    g.box((.10,td,tz1-tz0),(s*tw/2,ty,(tz0+tz1)/2),'conc_c',cut=1.5,skip='-z+z'); g.box((tw,.10,tz1-tz0),(tx,ty+s*td/2,(tz0+tz1)/2),'conc_a',cut=1.2,skip='-z+z')
for x in(-.95,.95):
    g.box((1.0,.06,.44),(x,ty-td/2-.045,4.40),'steel_dark')
    for k in range(5): g.box((.92,.07,.018),(x,ty-td/2-.085,4.23+k*.085),'paint_grey',rot=(.7,0,0),skip='-x+x')
g.box((tw+.3,td+.3,.10),(tx,ty,tz1+.05),'concrete_dark',b=.02,cut=1.1); g.snow(tw+.26,td+.26,.27,(tx,ty,tz1+.09),step=.8,over=.07,sd=5)
# --- porch: two piers, a deep canopy, floor slab
for s in(-1,1):
    g.box((.36,1.0,2.90),(s*3.05,-2.52,1.45),'conc_b',b=.03,cut=1.0); g.box((.40,1.04,.10),(s*3.05,-2.52,.05),'concrete_dark')
g.box((6.9,1.12,.26),(0,-2.55,3.00),'conc_a',b=.03,cut=.7)
g.box((6.94,.04,.10),(0,-3.115,3.02),'concrete_dark',cut=1.8)
g.snow(6.86,.98,.17,(0,-2.60,3.13),step=.6,over=.07,sd=8,amp=.10)
for x,l in((-3.2,.22),(-2.6,.13),(-1.5,.19),(-.4,.11),(.9,.17),(2.2,.24),(2.75,.12),(3.3,.18)): g.lathe([(.002,-l),(.018,-.02),(.024,.03)],(x,-3.09,2.89),'ice',5)
g.box((6.6,1.36,.10),(0,-2.67,.0),'concrete',cut=.7,skip='-z')
# name: free-standing letters on a rail at the canopy edge
y=-2.98; zb=3.36
g.box((5.3,.05,.05),(0,y+.05,zb-.03),'steel_dark',cut=1.4)
for x in(-2.5,-1.5,-.5,.5,1.5,2.5):
    g.box((.04,.04,.34),(x,y+.06,zb-.16),'steel_dark'); g.pipe([(x,y+.06,zb+.30),(x,y+.32,zb-.16)],.012,'steel_dark',4)
LW=block_text(g,'ASHMOOR',.66,(0,y,zb),depth=.09,gap=.24); print('MODEL letters width',LW)
xs=-LW/2
for c in 'ASHMOOR':
    w=GLYPH[c][0]*.66; a,b=(xs+.03,xs+w-.03)
    if c=='A': a,b=xs+w*.36,xs+w*.64
    if c in 'OSR': a,b=xs+w*.18,xs+w*(.72 if c=='R' else .82)
    if c in 'HM': 
        for q in(xs+.066,xs+w-.066): g.ridge((q-.075,y+.045,zb+.655),(q+.075,y+.045,zb+.655),.10,.06,2,q,arc=4)
    else: g.ridge((a,y+.045,zb+.655),(b,y+.045,zb+.655),.10,.065,3,xs,arc=4)
    xs+=w+.24*.66
# --- steel portal, indicator dial, call plate
pf=YF-.07
for s in(-1,1): g.box((.16,.40,OH+.10),(s*(OW+.08),YF+.13,(OH+.10)/2),'paint_grey',b=.012,cut=1.3)
g.box((2*OW+.32,.40,.16),(0,YF+.13,OH+.08),'paint_grey',b=.012,cut=1.3)
g.box((2*OW,.42,.03),(0,YF+.14,F+.005),'steel',cut=1.1); 
for k in(0,1): g.box((2*OW,.02,.012),(0,-1.67+k*.06,F+.026),'steel_dark')
ix,iz=0,2.62
A=[math.pi*k/12 for k in range(13)]
def fan(r,y,m,sc=1.): g.add([(ix+r*math.cos(a),y,iz+r*math.sin(a)*sc) for a in A],[tuple(range(13))],m)
g.strip([[(ix+r*math.cos(a),y_,iz+r*math.sin(a)) for a in A] for r,y_ in((.245,YF-.03),(.245,YF-.075),(.205,YF-.075),(.205,YF-.05))][::-1],'brass'); fan(.206,YF-.05,'paint_cream'); g.box((.49,.05,.03),(ix,YF-.055,iz-.012),'brass')
for i,a in enumerate((.35,.96,1.57,2.18,2.79)):
    c,s=math.cos(a),math.sin(a); p=lambda r,t:(ix+r*c-t*s,YF-.052,iz+r*s+t*c); g.quad(p(.15,-.008),p(.195,-.008),p(.195,.008),p(.15,.008),'ink')
a=2.79; c,s=math.cos(a),math.sin(a); g.add([(ix+.016*s,YF-.058,iz-.016*c+.02),(ix-.016*s,YF-.058,iz+.016*c+.02),(ix+.17*c,YF-.058,iz+.17*s)],[(0,2,1)],'paint_red'); g.lathe([(.02,-.012),(.02,0)],(ix,YF-.052,iz+.018),'brass',8,'Y',cap=(1,0))
cx=OW+.42; g.box((.15,.025,.30),(cx,YF-.042,1.20),'steel',b=.005); g.lathe([(.032,-.022),(.036,0)],(cx,YF-.055,1.25),'paint_cream',10,'Y',cap=(1,0)); g.lathe([(.016,-.012),(.016,0)],(cx,YF-.055,1.13),'steel_dark',8,'Y',cap=(1,0))
g.pipe([(cx,YF-.04,1.35),(cx,YF-.04,2.2),(cx,YF-.04,2.86)],.014,'steel_dark',5)
g.box((.62,.02,.30),(-OW-.55,YF-.045,1.62),'paint_cream',cut=.4); block_text(g,'LIFT',.12,(-OW-.55,YF-.057,1.63),'ink',gap=.25); g.text('STATION STAFF ONLY',.042,(-OW-.55,YF-.057,1.55),'ink',depth=0,bold=.008)
# canopy lamp housing (the bulb is its own node), conduit
g.lathe([(.20,2.74),(.17,2.79),(.10,2.815),(.10,2.875)],(0,-2.5,0),'paint_green',14); g.lathe([(.10,2.812),(.165,2.782),(.195,2.735)],(0,-2.5,0),'paint_cream',14)
g.pipe([(.09,-2.5,2.85),(cx,-2.5,2.85),(cx,-2.06,2.85)],.014,'steel_dark',5)
# --- the lift car
X=1.36; y0,y1=-1.50,1.10; CH=2.42
def nx(z): return 'car_low' if z<1.0 else 'car_wall'
zs=spans(F,CH,.5,1.0); ys=spans(y0,y1,.45)
for s in(-1,1):
    pl=(lambda u,v,w:(X+w,u,v)) if s>0 else (lambda u,v,w:(-X-w,-u,v))
    # inside skins, facing the passenger
    for j in range(len(zs)-1):
        for i in range(len(ys)-1):
            q=[(s*X,ys[i],zs[j]),(s*X,ys[i+1],zs[j]),(s*X,ys[i+1],zs[j+1]),(s*X,ys[i],zs[j+1])]
            g.quad(*(q if s<0 else q[::-1]),nx((zs[j]+zs[j+1])/2))
    g.box((.03,y1-y0,CH-F),(s*(X+.017),(y0+y1)/2,(CH+F)/2),'car_wall',cut=1.3)
g.plate(spans(-X,X,.45),zs,lambda u,v:1,lambda u,v,w:(u,y1-w,v),.0,(lambda u,v:nx(v)),None,None)
g.plate(spans(-X,X,.34),spans(y0-.0,y1,.33),lambda u,v:1,lambda u,v,w:(u,v,F-w),.0,'steel_dark',None,None)
g.plate(spans(-X,X,.6),spans(y0,y1,.5),lambda u,v:1,lambda u,v,w:(-u,v,CH),.0,'car_wall',None,None)
for i in range(9):                                       # tread bars on the floor plate
    g.box((2.3,.022,.008),(0,y0+.22+i*.27,F+.003),'steel',skip='-z',cut=1.2)
for s in(-1,1):
    for yy in(-.85,-.20,.45): g.box((.018,.04,CH-F),(s*(X-.008),yy,(CH+F)/2),'steel',cut=1.2)
    g.pipe([(s*(X-.07),y0+.32,.98),(s*(X-.07),-.2,.98),(s*(X-.07),y1-.12,.98)],.02,'steel',7)
    for yy in(y0+.35,-.2,y1-.15): g.box((.07,.03,.03),(s*(X-.035),yy,.98),'steel_dark')
    g.box((.03,y1-y0,.14),(s*(X-.014),(y0+y1)/2,F+.07),'steel_dark',cut=1.3)
    g.box((X-OW+.06,.06,CH-F),(s*(X+OW+.03)/2,y0+.02,(CH+F)/2),'car_wall',cut=.8)              # front returns
g.box((2*X,.05,.05),(0,y0-.0,CH-.02),'steel'); g.box((2*OW+.1,.14,.03),(0,-1.55,OH+.02),'steel_dark'); g.box((2*OW+.1,.16,.02),(0,-1.55,F),'steel')
for x in(-.45,.45): g.box((.04,.018,CH-F),(x,y1-.008,(CH+F)/2),'steel',cut=1.2)
g.pipe([(-X+.12,y1-.07,.98),(0,y1-.07,.98),(X-.12,y1-.07,.98)],.02,'steel',7); g.box((2*X,.03,.14),(0,y1-.014,F+.07),'steel_dark',cut=1.3)
for x in(-.9,0,.9): g.box((.03,.07,.03),(x,y1-.035,.98),'steel_dark')
g.box((1.3,.74,.05),(0,-.2,CH-.025),'steel',b=.01)
# car control station, right wall near the doors; notice on the back wall
qy=-1.02; g.box((.03,.30,.74),(X-.016,qy,1.38),'brass',b=.006)
for i in range(5):
    for d in(0,1): g.box((.018,.036,.036),(X-.036,qy-.05+d*.10,1.16+i*.085),'paint_cream' if d==0 else 'steel_dark',skip='+x')
g.box((.02,.20,.09),(X-.036,qy,1.67),'plastic_black',skip='+x'); g.box((.016,.05,.05),(X-.036,qy,1.08),'paint_red',skip='+x')
g.box((.52,.012,.36),(0,y1-.014,1.62),'paint_cream',skip='+y'); block_text(g,'LIFT',.07,(0,y1-.022,1.70),'ink',gap=.25)
for i,w in enumerate((.40,.34,.38,.26)): g.box((w,.002,.012),(-.20+w/2,y1-.0215,1.64-i*.038),'ink',skip='+y')
# --- extras outside: ladder, vent, pipes, drifts
for q in(1.15,1.60): g.pipe([(4.17,q,.5),(4.17,q,2.2),(4.17,q,4.25),(3.95,q,4.40)],.02,'steel_dark',5)
for i in range(13): g.pipe([(4.17,1.15,.65+i*.28),(4.17,1.60,.65+i*.28)],.013,'steel_dark',3,cap=False,smooth=False)
for z in(.9,2.2,3.5):
    for q in(1.15,1.60): g.box((.2,.03,.03),(4.08,q,z),'steel_dark')
g.box((.10,1.0,.60),(-4.03,.3,3.0),'paint_grey',b=.012)
for k in range(6): g.box((.05,.9,.02),(-4.085,.3,2.78+k*.09),'steel_dark',rot=(0,.6,0),skip='-y+y')
g.pipe([(-4.08,1.9,-.02),(-4.08,1.9,2.0),(-4.08,1.9,3.80)],.055,'paint_grey',8); g.pipe([(-4.06,2.15,-.02),(-4.06,2.15,1.6),(-4.02,2.15,1.7)],.03,'steel_dark',6)
g.drift((-4.0,YF-.03,0),(-3.2,YF-.03,0),.6,.42,6,1,side=-1); g.drift((3.25,YF-.03,0),(4.0,YF-.03,0),.6,.45,6,2,side=-1)
g.drift((4.0,YF,0),(4.0,YB,0),.95,.55,8,3,side=-1); g.drift((4,YB+.03,0),(-4,YB+.03,0),1.,.65,11,4,side=-1); g.drift((-4.0,YB,0),(-4.0,YF,0),.95,.55,8,5,side=-1)
for s in(-1,1): g.drift((s*2.85,-3.18,0) if s<0 else (.95,-3.36,0),(-.95,-3.36,0) if s<0 else (2.85,-3.18,0),.55,.13,6,s*3+4)
g.count(); g.obj('lift_house')
# --- sliding doors
for s,n in((-1,'door_l'),(1,'door_r')):
    d=G(); w=OW+.03; cx_=s*w/2; h=OH+.03-F
    d.box((w-.006,.05,h),(cx_,0,h/2),'paint_blue',b=.006,cut=.62)
    for z,hh in((.52,.74),(1.98,.50)):                     # pressed panels
        d.box((w-.24,.012,hh),(cx_,-.028,z),'paint_blue'); d.box((w-.24,.012,hh),(cx_,.028,z),'paint_blue')
    vx=cx_; vz=1.36
    for yy in(-1,1):
        d.box((.34,.014,.52),(vx,yy*.028,vz),'steel_dark',b=.006); d.box((.24,.008,.42),(vx,yy*.036,vz),'plastic_grey')
        for k in(-1,0,1): d.wire((vx+k*.07,yy*.0405,vz-.21),(vx+k*.07,yy*.0405,vz+.21),.004,'steel')
        for k in(-1,0,1): d.wire((vx-.12,yy*.0405,vz+k*.12),(vx+.12,yy*.0405,vz+k*.12),.004,'steel')
        d.box((w-.02,.006,.12),(cx_,yy*.026,.07),'steel')
    d.box((.03,.056,h-.02),(s*.014,0,h/2),'rubber',cut=1.2)
    d.pipe([(s*.10,-.03,.95),(s*.10,-.075,.97),(s*.10,-.075,1.18),(s*.10,-.03,1.20)],.012,'steel',5)
    o=d.obj(n); o.location=(0,-1.645,F+.01)
b=G(); b.lathe([(.03,-.07),(.055,-.04),(.05,.0),(.03,.03)],m='glow_warm',n=9,cap=(1,1)); o=b.obj('bulb'); o.location=(0,-2.5,2.79)
b=G(); b.box((1.14,.58,.02),(0,0,0),'glow_warm',cut=.6); o=b.obj('car_light'); o.location=(0,-.2,CH-.056)
marker('at_lamp',(0,-2.5,2.62)); marker('at_inside',(0,-.2,F)); marker('at_tess_a',(-2.0,-2.62,F)); marker('at_tess_b',(2.0,-2.62,F))
# --- colliders
col('col_floor',(6.6,1.36,.3),(0,-2.67,F-.15)); col('col_car_floor',(2*X,3.15,.3),(0,-.45,F-.15))
for s,n in((-1,'l'),(1,'r')):
    col('col_wall_'+n,(4-X,YB-YF+.06,3.9),(s*(4+X)/2,(YB+YF)/2,1.95)); col('col_jamb_'+n,(X-OW,.56,2.6),(s*(X+OW)/2,-1.75,1.3)); col('col_pier_'+n,(.38,1.02,2.9),(s*3.05,-2.52,1.45))
col('col_back',(2*X,YB-y1,3.9),(0,(YB+y1)/2,1.95)); col('col_canopy',(6.9,1.12,.4),(0,-2.55,3.05))
def pose():
    for n,s in(('door_l',-1),('door_r',1)): bpy.data.objects[n].location.x=s*1.08
preview_pose(pose); preview_light((0,-2.5,2.55),60); preview_light((0,-.2,2.2),45)
finish('lift_house',9000,samples=64,look=(0,-.3,2.2),dist=13,views=('front','back','face'),shots=[('eye',(-1.6,-8.2,1.65),(0,-1,2.1),None,1,30),('door',(.3,-4.6,1.65),(0,0,1.55),None,1,24),('car',(.0,-2.2,1.65),(.15,1,1.3),None,1,18),('carout',(-.7,.8,1.65),(.6,-2,1.3),None,1,18)])
