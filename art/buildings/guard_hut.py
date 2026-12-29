# Guard hut in the fence line. Front door on -Y, open back doorway on +Y (hidden by false_wall at `at_wall`).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start(.9)
g=G(); X,Y,T,F=2.5,2.0,.2,.05
for n,h in(('sid_a','4C6656'),('sid_b','466050'),('sid_c','526C5B'),('brk_a','6E4038'),('brk_b','633830'),('brk_c','7A483E'),('brk_d','55332D'),('fl_a','6B513D'),('fl_b','60473480'[:6]),('fl_c','745943'),
           ('dado','5B7062'),('cream','C3B898'),('ceil','B5AC92'),('trim','D0C6AA'),('iron','2A2D31'),('iron_b','353A3F'),('desk','6E7B7C'),('desk_top','3E4A46'),('box_b','4A6480'),('box_g','557564'),('box_r','7C7468'),('carton','8A7358'),('sheet','737B80')): mat(n,h,'matte')
SILL=.92; CE=2.50; WT=2.72
# openings per wall: (u0,u1,v0,v1) in world x (front/back) or y (sides)
DOOR=(.50,1.70,0,F+2.17); WF=(-1.80,-.40,1.02,2.06); BACK=(.35,1.45,0,F+2.15); WW=(-1.55,-.30,1.02,2.06); WE=(-1.45,-.35,1.02,2.06)
inside=lambda o,u,v: o[0]<u<o[1] and o[2]<v<o[3]
def wall(L,ops,place,ends):
    us=spans(-L,L,.56,*[q for o in ops for q in o[:2]],-L+T,L-T); vs=spans(0,WT,.6,F,1.0,SILL,*[q for o in ops for q in o[2:]])
    g.plate(us,vs,lambda u,v: not any(inside(o,u,v) for o in ops),place,T,lambda u,v:'mortar' if v<SILL else 'sid_b',lambda u,v:'dado' if v<1.0 else 'cream','trim')
P={'S':lambda u,v,w:(u,-Y+w,v),'N':lambda u,v,w:(-u,Y-w,v),'W':lambda u,v,w:(-X+w,-u,v),'E':lambda u,v,w:(X-w,u,v)}   # u runs left->right seen from outside
flip=lambda o:(-o[1],-o[0],o[2],o[3])
OPS={'S':[DOOR,WF],'N':[flip(BACK)],'W':[flip(WW)],'E':[WE]}; LEN={'S':X,'N':X,'W':Y,'E':Y}
for k in 'SNWE': wall(LEN[k],OPS[k],P[k],0)
# --- brick base and lapped boards, cut round the openings
def runs(k,v0,v1,m=0.):
    r=[(-LEN[k],LEN[k])]
    for o in OPS[k]:
        if o[2]<v1-.01 and o[3]>v0+.01:
            q=[]
            for a,b in r:
                if o[1]+m<=a or o[0]-m>=b: q.append((a,b)); continue
                if o[0]-m>a: q.append((a,o[0]-m))
                if o[1]+m<b: q.append((o[1]+m,b))
            r=q
    return r
BR=['brk_a','brk_b','brk_c','brk_a','brk_c','brk_d']; ch=SILL/9
for k in 'SNWE':
    p=P[k]
    for c in range(9):
        z=c*ch; J=.006
        for a,b in runs(k,z,z+ch,.0):
            n=max(1,round((b-a)/.33)); l=(b-a)/n; xs=[a+l*i for i in range(n+1)]
            if c%2: xs=[a]+[x+l/2 for x in xs[:-1]]+[b]
            for i in range(len(xs)-1):
                u,v=xs[i]+J,xs[i+1]-J; g.quad(p(u,z+J,-.008),p(v,z+J,-.008),p(v,z+ch-J,-.008),p(u,z+ch-J,-.008),random.choice(BR))
    e=.1675; n=int((WT-SILL-.05)/e)+1
    for c in range(n):
        z=SILL+.05+c*e; zt=min(z+e+.012,WT); 
        for a,b in runs(k,z,zt-.02):
            us=spans(a,b,1.8); m=('sid_a','sid_b','sid_c')[(c*2+ord(k))%3]
            g.strip([[p(u,z,-.034) for u in us],[p(u,zt,-.010) for u in us]],m); g.strip([[p(u,z,0) for u in us],[p(u,z,-.034) for u in us]],m)
    for a,b in runs(k,SILL-.02,SILL+.05,.075):                  # stone course on top of the brick
        q0,q1=p(a,SILL-.02,-.045),p(b,SILL+.05,.0); c=[(q0[i]+q1[i])/2 for i in range(3)]; s=[abs(q0[i]-q1[i]) for i in range(3)]; g.box(s,c,'concrete',cut=1.6)
for sx in(-1,1):
    for sy in(-1,1): g.box((.11,.11,WT-SILL-.05),(sx*(X-.015),sy*(Y-.015),(WT+SILL+.05)/2),'trim',cut=1.0,skip='-z+z')
# --- openings: casings, windows
def bx(k,u0,u1,v0,v1,w0,w1,m,**kw):
    a,b=P[k](u0,v0,w0),P[k](u1,v1,w1); g.box([abs(a[i]-b[i]) for i in range(3)],[(a[i]+b[i])/2 for i in range(3)],m,**kw)
def casing(k,o,w0,w1,wd=.08,bot=False,m='trim'):
    bx(k,o[0]-wd,o[0],o[2] if bot else max(o[2],F if w1>0 and w0>=T-.01 else 0),o[3],w0,w1,m,cut=1.2); bx(k,o[1],o[1]+wd,o[2] if bot else max(o[2],F if w1>0 and w0>=T-.01 else 0),o[3],w0,w1,m,cut=1.2); bx(k,o[0]-wd,o[1]+wd,o[3],o[3]+wd,w0,w1,m,cut=1.2)
def window(k,o,cols,snow=True):
    casing(k,o,-.045,0,bot=True); casing(k,o,T,T+.022,bot=True)
    bx(k,o[0]-.11,o[1]+.11,o[2]-.06,o[2],-.09,.02,'trim',cut=1.); bx(k,o[0]-.08,o[1]+.08,o[2]-.045,o[2],T-.02,T+.07,'trim',cut=1.)
    a,b,c,d=o; r=.035
    for q in((a,a+r,c,d),(b-r,b,c,d)): bx(k,*q,.07,.12,'paint_grey')
    for q in((a,b,c,c+r),(a,b,d-r,d)): bx(k,*q,.07,.12,'paint_grey')
    for i in range(1,cols): u=a+(b-a)*i/cols; bx(k,u-.014,u+.014,c,d,.075,.115,'paint_grey')
    h=c+(d-c)*.66; bx(k,a,b,h-.014,h+.014,.078,.112,'paint_grey')
    us=spans(a,b,.5); g.plate(us,[c,h,d],lambda u,v:1,lambda u,v,w:P[k](u,v,.095),0,'glass',None,None)
    for i in range(cols):                                    # snow blown into the pane corners
        u=a+(b-a)*i/cols+.014; q=(b-a)/cols-.028; t=.06+.05*nz(i,ord(k)); V=[P[k](u,c+r,.07),P[k](u+q,c+r,.07),P[k](u+q,c+r+t*2.0,.076),P[k](u+q*.62,c+r+t*.7,.066),P[k](u+q*.2,c+r+t*.55,.066),P[k](u,c+r+t*1.3,.076)]
        g.add(V,[(0,1,2,3,4,5)],'snow')
    A,B=P[k](a-.08,c+.0,-.042),P[k](b+.08,c+.0,-.042); g.ridge(A,B,.09,.065,5,ord(k),arc=4)
window('S',WF,3); window('W',flip(WW),3); window('E',WE,2)
casing('S',DOOR,-.045,0,.085); casing('S',DOOR,T,T+.022,.08)
for s in(0,1): bx('S',(DOOR[0],DOOR[1]-.042)[s],(DOOR[0]+.042,DOOR[1])[s],0,DOOR[3],-.02,T+.005,'trim',cut=.9)
bx('S',DOOR[0],DOOR[1],DOOR[3]-.042,DOOR[3],-.02,T+.005,'trim'); bx('S',DOOR[0]+.04,DOOR[1]-.04,.0,F+.012,-.03,T,'steel')
bo=flip(BACK); casing('N',bo,-.036,0,.075); casing('N',bo,T,T+.026,.075); bx('N',bo[0],bo[1],0,F+.006,-.03,T,'wood_dark',cut=.6)
# --- floor, skirting, ceiling
ix,iy=X-T,Y-T; NP=12; pw=2*iy/NP
for i in range(NP):
    y=-iy+i*pw; cut=[-ix,(-1.1,.5,-.2,1.3)[i%4],ix]
    for a,b in zip(cut,cut[1:]):
        us=spans(a,b,.8); g.strip([[(u,y+.004,F) for u in us],[(u,y+pw-.004,F) for u in us]],random.choice(['fl_a','fl_b','fl_c']))
g.quad((-ix,-iy,F-.004),(ix,-iy,F-.004),(ix,iy,F-.004),(-ix,iy,F-.004),'wood_dark'); 
g.box((2*X+.16,2*Y+.16,.09),(0,0,-.005),'concrete',cut=.9,skip='-z+z')
def skirt(a,b,ax,pos):
    if ax=='x': g.box((b-a,.018,.10),((a+b)/2,pos,F+.05),'trim',cut=1.2,skip='-z')
    else: g.box((.018,b-a,.10),(pos,(a+b)/2,F+.05),'trim',cut=1.2,skip='-z')
skirt(-ix,DOOR[0]-.08,'x',-iy+.009); skirt(DOOR[1]+.08,ix,'x',-iy+.009); skirt(-ix,BACK[0]-.075,'x',iy-.009); skirt(BACK[1]+.075,ix,'x',iy-.009); skirt(-iy,iy,'y',-ix+.009); skirt(-iy,iy,'y',ix-.009)
for s in(-1,1): None
g.plate(spans(-ix,ix,.6),spans(-iy,iy,.6),lambda u,v:1,lambda u,v,w:(-u,v,CE),0,'ceil',None,None)
for x in(-1.0,1.0): g.box((.10,2*iy,.10),(x,0,CE-.05),'trim',cut=.9,skip='+z')
# --- roof: rafter tails, deck, fascia, snow
sl=math.atan(-.045); R=lambda y:WT+.10-.045*y; RX,RY=2.88,2.40
g.box((2*RX,2*RY,.10),(0,0,R(0)),'wood_dark',rot=(sl,0,0),cut=.95)
for i in range(9):
    x=-2.6+i*.65
    for s in(-1,1): g.box((.06,.40,.09),(x,s*(Y+.19),R(s*(Y+.19))-.09),'trim',rot=(sl,0,0))
for s in(-1,1): g.box((2*RX+.05,.035,.17),(0,s*(RY+.012),R(s*RY)-.01),'trim',cut=1.6); g.box((.035,2*RY,.17),(s*(RX+.012),0,R(0)-.01),'trim',rot=(sl,0,0),cut=1.6)
g.snow(2*RX+.02,2*RY+.02,.31,(0,0,R(0)+.065),rot=(sl,0,0),over=.09,step=.66,sd=4,drop=.05)
for x,l in((-2.62,.16),(-2.2,.25),(-.2,.12),(.25,.2),(2.1,.17),(2.6,.27)): g.lathe([(.002,-l),(.018,-.02),(.022,.03)],(x,-RY-.02,R(-RY)-.09),'ice',5)
# --- outside dressing
g.box((1.7,.95,.11),(1.1,-Y-.50,-.005),'concrete',cut=.6,skip='-z')
g.drift((-2.62,-Y-.06,0),(.22,-Y-.06,0),.75,.42,8,1,side=-1); g.drift((1.9,-Y-.06,0),(2.65,-Y-.06,0),.6,.36,4,2,side=-1)
for s in(-1,1): g.drift((s*(X+.06),-Y if s>0 else Y,0),(s*(X+.06),(Y if s>0 else -Y),0),.8,.46,8,s*3+5,side=-1)
g.drift((2.6,Y+.06,0),(1.62,Y+.06,0),.6,.34,4,6,side=-1); g.drift((.18,Y+.06,0),(-2.6,Y+.06,0),.75,.48,7,7,side=-1)
g.box((1.36,.03,.24),(-1.10,-Y-.06,2.33),'paint_cream',cut=.5); block_text(g,'GUARD HUT',.125,(-1.10,-Y-.077,2.268),'ink',gap=.24)
g.box((.30,.022,.40),(.10,-Y-.055,1.56),'paint_cream',cut=.3); g.box((.30,.004,.10),(.10,-Y-.068,1.70),'paint_red',skip='+y'); g.text('STOP',.09,(.10,-Y-.0715,1.70),'paint_cream',depth=0,bold=.01); g.text('ALL VISITORS',.036,(.10,-Y-.0675,1.585),'ink',depth=0,bold=.006); g.text('SIGN IN HERE',.036,(.10,-Y-.0675,1.525),'ink',depth=0,bold=.006)
# bulkhead lamp over the door (its glass is part of the shell; unlit), meter box with cable, stove pipe
g.box((.20,.05,.13),(1.1,-Y-.06,2.43),'iron',b=.01); g.box((.14,.05,.08),(1.1,-Y-.10,2.43),'plastic_grey',b=.018)
g.box((.13,.34,.46),(X+.10,1.15,1.55),'paint_grey',b=.012); g.pipe([(X+.09,1.15,1.78),(X+.09,1.15,2.3),(X+.09,1.15,2.64)],.02,'steel_dark',5); g.pipe([(X+.07,1.15,1.33),(X+.07,1.15,.6),(X+.07,1.15,-.02)],.026,'steel_dark',5); g.lathe([(.055,0),(.05,.02)],(X+.165,1.15,1.62),'plastic_grey',9,'X',cap=(0,1)); g.snow(.15,.36,.08,(X+.10,1.15,1.785),step=.4,low=True,sd=8)
sx,sy=-1.55,1.28
g.lathe([(.075,R(sy)-.05),(.075,3.42)],(sx,sy,0),'iron_b',10); g.lathe([(.14,3.44),(.03,3.55)],(sx,sy,0),'iron',10,cap=(1,1))
for i in range(3): a=2.1*i; g.box((.012,.012,.10),(sx+.068*math.cos(a),sy+.068*math.sin(a),3.42),'iron')
g.lathe([(.24,R(sy)+.33),(.16,R(sy)+.40),(.078,R(sy)+.42)],(sx,sy,0),'snow',10)
# ============ interior ============
# --- stove: pot-bellied cast iron on a hearth plate, pipe through the ceiling, shield on the wall
g.box((.86,.86,.016),(sx,sy+.02,F+.008),'sheet',cut=.45,skip='-z'); g.box((.80,.012,1.15),(sx,iy-.035,F+.62),'sheet',cut=.6)
for q in(-.34,.34): g.box((.02,.03,.02),(sx+q,iy-.015,F+.95),'iron')
zb=F+.016
g.box((.44,.44,.13),(sx,sy,zb+.17),'iron',b=.018)
for a in(-1,1):
    for b in(-1,1): g.box((.06,.06,.12),(sx+a*.18,sy+b*.18,zb+.055),'iron',rot=(b*-.18,a*.18,0))
g.box((.22,.02,.075),(sx,sy-.225,zb+.17),'iron_b',b=.004); g.pipe([(sx-.05,sy-.23,zb+.17),(sx-.05,sy-.265,zb+.17),(sx+.05,sy-.265,zb+.17),(sx+.05,sy-.23,zb+.17)],.007,'steel',4)
g.lathe([(.165,zb+.235),(.185,zb+.26),(.225,zb+.36),(.235,zb+.45),(.215,zb+.56),(.165,zb+.66),(.155,zb+.70),(.20,zb+.72),(.21,zb+.745)],(sx,sy,0),'iron',16,cap=(0,1))
for z,r in((.36,.231),(.555,.222)): g.lathe([(r,zb+z-.012),(r+.008,zb+z),(r,zb+z+.012)],(sx,sy,0),'iron_b',16)
g.lathe([(.085,zb+.748),(.085,zb+.76)],(sx-.0,sy-.09,0),'iron_b',10,cap=(0,1)); g.pipe([(sx-.03,sy-.09,zb+.765),(sx-.03,sy-.09,zb+.785),(sx+.03,sy-.09,zb+.785),(sx+.03,sy-.09,zb+.765)],.006,'steel',4)
dz=zb+.45
g.box((.24,.035,.22),(sx,sy-.232,dz),'iron_b',b=.012)
g.lathe([(.016,0),(.016,.05)],(sx+.10,sy-.27,dz),'steel',5); g.box((.10,.014,.02),(sx+.10,sy-.268,dz+.02),'steel')
for z in(-.06,.06): g.box((.03,.02,.035),(sx-.13,sy-.236,dz+z),'iron')
g.lathe([(.075,zb+.745),(.075,1.5),(.075,1.52)],(sx,sy+.06,0),'iron_b',12); g.lathe([(.082,1.50),(.082,1.56)],(sx,sy+.06,0),'iron',12); g.lathe([(.075,1.55),(.075,CE)],(sx,sy+.06,0),'iron_b',12); g.lathe([(.14,CE-.02),(.14,CE-.002)],(sx,sy+.06,0),'iron',12,cap=(1,0)); g.lathe([(.08,2.05),(.08,2.09)],(sx,sy+.06,0),'iron',12)
g.box((.12,.008,.02),(sx+.09,sy+.06,1.28),'steel')
# log crate and coal bucket
cx,cy=-2.03,.62; 
for s in(-1,1): g.box((.018,.52,.30),(cx+s*.19,cy,F+.16),'carton'); g.box((.38,.018,.30),(cx,cy+s*.26,F+.16),'carton')
for i,(dx,dz2) in enumerate(((-.11,.09),(.0,.08),(.11,.09),(-.06,.18),(.06,.19),(0,.28),(.115,.27))): g.pipe([(cx+dx,cy-.22+.02*(i%3),F+dz2+.05),(cx+dx,cy+.21,F+dz2+.05)],.052,'bark',6,smooth=False,cap=False); g.pipe([(cx+dx,cy-.226+.02*(i%3),F+dz2+.05),(cx+dx,cy-.22+.02*(i%3),F+dz2+.05)],.050,'wood_pale',6,smooth=False)
g.lathe([(.10,F),(.14,F+.26),(.13,F+.265),(.10,F+.18)],(-2.05,1.42,0),'steel_dark',10); g.lathe([(.115,F+.2),(.05,F+.25)],(-2.05,1.42,0),'iron',8,cap=(0,1),smooth=False); g.pipe([(-2.05,1.28,F+.25),(-2.05,1.33,F+.36),(-2.05,1.42,F+.40),(-2.05,1.51,F+.36),(-2.05,1.56,F+.25)],.006,'steel',4)
# --- steel desk under the gate-side window
dy=-.92; dxc=-1.86; dw=.74; dl=1.52; top=.78; g.box((dw,dl,.035),(dxc,dy,top-.0175),'desk',b=.008,cut=.4); g.box((dw-.05,dl-.05,.006),(dxc,dy,top+.001),'desk_top',cut=.38,skip='-z')
g.box((dw-.06,dl-.06,.09),(dxc-.01,dy,top-.08),'desk',cut=.5,skip='+z')
fx=dxc+dw/2-.035
for s,rows in((-1,(.14,.14,.14)),(1,(.20,.24))):
    yc=dy+s*(dl/2-.23); h=sum(rows)+.02*len(rows)+.01; g.box((dw-.09,.40,h),(dxc-.015,yc,top-.125-h/2),'desk',cut=.4)
    z=top-.135
    for r in rows: g.box((.014,.36,r),(fx-.012,yc,z-r/2),'desk',b=.004); g.box((.022,.11,.016),(fx+.004,yc,z-r*.32),'chrome'); z-=r+.02
    for q in(-1,1): g.box((.045,.045,top-.12-F),(dxc+q*(dw/2-.07),dy+s*(dl/2-.055),(top-.12+F)/2),'desk')
g.box((.018,dl-.9,.40),(dxc-dw/2+.06,dy,top-.32),'desk'); g.box((.014,.56,.055),(fx+.002,dy,top-.08),'desk',b=.003)
D=top+.004
# on the desk: blotter, open log book, mug, pencils, tray, base radio with hand microphone, torch battery box
g.box((.46,.66,.006),(dxc+.09,dy+.02,D+.003),'fabric_navy',skip='-z')
def flat(u,v,w,h,z,m,a=0,t=.004): g.box((w,h,t),(u,v,z+t/2),m,rot=(0,0,a),skip='-z')
lb=(dxc+.03,dy-.52); 
g.box((.24,.34,.012),(*lb,D+.006),'fabric_navy',rot=(0,0,.12),skip='-z')
for s in(-1,1): flat(lb[0]-s*.082*math.sin(.12),lb[1]+s*.082*math.cos(.12),.22,.155,D+.012,'paper',.12,.012)
for s in(-1,1):
    for i in range(5): flat(lb[0]-s*.082*math.sin(.12)-.07+.032*i,lb[1]+s*.082*math.cos(.12),.004,.12-.02*(i%2),D+.0242,'ink',.12,.0008)
g.lathe([(.036,D),(.040,D+.09),(.034,D+.09),(.030,D+.02)],(dxc-.20,dy-.28,0),'paint_cream',10); g.lathe([(.034,D+.07),(.001,D+.071)],(dxc-.20,dy-.28,0),'bark_dark',10); g.pipe([(dxc-.20,dy-.243,D+.07),(dxc-.20,dy-.215,D+.06),(dxc-.20,dy-.215,D+.03),(dxc-.20,dy-.243,D+.02)],.006,'paint_cream',4)
g.lathe([(.033,D),(.033,D+.09)],(dxc-.27,dy-.42,0),'steel_dark',8,cap=(0,0))
for i,m in enumerate(('paint_green','paint_red','ink')): g.pipe([(dxc-.27,dy-.42,D+.01),(dxc-.27+.03*math.cos(i*2.2),dy-.42+.03*math.sin(i*2.2),D+.165)],.004,m,4,smooth=False)
rxx,ry=dxc-.17,dy+.46
g.box((.24,.40,.15),(rxx,ry,D+.082),'iron_b',b=.01); g.box((.006,.37,.125),(rxx+.122,ry,D+.082),'steel'); g.box((.004,.15,.09),(rxx+.126,ry-.095,D+.085),'iron',skip='-x')
for i in range(4): g.box((.004,.13,.007),(rxx+.129,ry-.095,D+.055+i*.02),'steel_dark',skip='-x')
g.lathe([(.034,0),(.03,.02)],(rxx+.125,ry+.05,D+.095),'plastic_black',10,'X',cap=(0,1)); g.lathe([(.018,0),(.016,.016)],(rxx+.125,ry+.125,D+.055),'plastic_black',8,'X',cap=(0,1)); g.box((.004,.07,.035),(rxx+.126,ry+.125,D+.118),'paint_cream',skip='-x')
for q in(-.14,.14): g.box((.18,.02,.012),(rxx,ry+q,D+.004),'rubber')
g.pipe([(rxx+.13,ry-.15,D+.03),(rxx+.20,ry-.17,D+.008),(rxx+.27,ry-.10,D+.008),(rxx+.30,ry-.02,D+.02)],.006,'rubber',4); g.box((.055,.085,.032),(rxx+.31,ry+.03,D+.017),'plastic_black',rot=(0,0,-.3),b=.008)
g.pipe([(rxx-.05,ry+.15,D+.155),(rxx-.05,ry+.17,D+.55)],.003,'steel',3,smooth=False)
# --- banker's chair, pushed back and half turned
ch=G(); cz=.46
ch.box((.44,.42,.035),(0,0,cz),'wood',b=.012); ch.box((.36,.34,.03),(0,0,cz-.03),'wood_dark')
ch.lathe([(.05,.14),(.045,.30),(.028,.31),(.028,cz-.04)],(0,0,0),'steel_dark',9)
for i in range(4):
    a=math.pi/4+i*math.pi/2; c,s=math.cos(a),math.sin(a); ch.pipe([(.03*c,.03*s,.17),(.16*c,.16*s,.14),(.27*c,.27*s,.075)],.026,'wood_dark',5); ch.lathe([(.028,-.013),(.028,.013)],(.28*c,.28*s,.028),'iron',8,'X',cap=(1,1)); ch.pipe([(.28*c,.28*s,.03),(.28*c,.28*s,.07)],.009,'steel',4)
for s in(-1,1): ch.pipe([(s*.19,.19,cz),(s*.20,.225,cz+.20),(s*.195,.255,cz+.42)],.018,'wood',5); 
for x in(-.11,-.037,.037,.11): ch.pipe([(x,.195,cz+.01),(x,.235,cz+.22),(x*1.02,.262,cz+.38)],.010,'wood',4)
rows=[]
for z,r in((cz+.36,0),(cz+.46,.012)): rows.append([(x,.235+.05*(1-(x/.24)**2)+r,z) for x in(-.24,-.12,0,.12,.24)]+[(x,.235+.05*(1-(x/.24)**2)+r+.026,z) for x in(.24,.12,0,-.12,-.24)])
ch.strip(rows,'wood',False,True); ch.add(rows[1],[(0,1,8,9),(1,2,7,8),(2,3,6,7),(3,4,5,6)],'wood')
for s in(-1,1): ch.pipe([(s*.198,.225,cz+.21),(s*.24,.08,cz+.21),(s*.23,-.12,cz+.20)],.017,'wood',5); ch.pipe([(s*.23,-.10,cz+.20),(s*.20,-.13,cz)],.013,'wood',5)
M=Matrix.Translation((-1.06,-.78,F))@Matrix.Rotation(math.radians(-62),4,'Z')
for (m,sm),(V,Fc) in ch.d.items(): g.add([M@Vector(v) for v in V],Fc,m,sm)
# --- shelf unit with film boxes on the east wall
sx0=ix-.17; y0,y1=.42,1.52; SH=[.12,.58,1.02,1.42,1.80]
for y in(y0,y1):
    for q in(-1,1): g.box((.035,.035,1.86),(sx0+q*.14,y,F+.93),'steel_dark',cut=1.)
for z in SH: g.box((.32,y1-y0+.03,.025),(sx0,(y0+y1)/2,F+z),'sheet',cut=.4)
g.pipe([(sx0+.15,y0,F+.2),(sx0+.15,y1,F+1.7)],.006,'steel_dark',3,smooth=False); g.pipe([(sx0+.15,y1,F+.2),(sx0+.15,y0,F+1.7)],.006,'steel_dark',3,smooth=False)
def filmbox(x,y,z,m,a=0.,up=True):
    s=(.042,.042,.062) if up else (.062,.042,.042); g.box(s,(x,y,z+s[2]/2),m,rot=(0,0,a),skip='-z'); g.box((s[0]+.0012,s[1]+.0012,s[2]*.3) if up else (.02,s[1]+.0012,s[2]+.0012),(x,y,z+s[2]*(.34 if up else .5)),'paint_cream',rot=(0,0,a),skip='-z+z' if up else '-z')
zf=F+SH[2]+.0125      # the film shelf (1.08 m): loose boxes left and right, a clear spot in the middle for the pickup
k=0
for r in range(3):
    for c in range(4):
        for h in range(2 if r else 1): filmbox(sx0-.09+c*.052,y0+.10+r*.052,zf+h*.062,('box_b','box_g','box_b')[r],.0); k+=1
g.box((.006,.40,.10),(sx0-.166,y0+.55,F+SH[2]-.045),'paper',skip='+x'); block_text(g,'FILM',.062,(sx0-.1705,y0+.55,F+SH[2]-.076),'ink',gap=.28,rotz=-math.pi/2)
for c,(a,b,r) in enumerate(((-.07,.92,.2),(.0,.96,-.1),(-.03,1.02,.6))): filmbox(sx0+a,y0+b,zf,('box_g','box_b','box_g')[c],r)
filmbox(sx0-.02,y0+.86,zf,'box_b',.3,False)
def carton(x,y,z,s,m='carton',a=0,lab=True):
    g.box(s,(x,y,z+s[2]/2),m,rot=(0,0,a),skip='-z'); 
    if lab: g.box((.003,s[1]*.5,s[2]*.35),(x-(s[0]/2+.001)*math.cos(a),y-(s[0]/2+.001)*math.sin(a),z+s[2]*.55),'paper',rot=(0,0,a),skip='+x')
    None
q=F+.0125
carton(sx0,y0+.25,q+SH[0],(.27,.38,.32)); carton(sx0,y0+.72,q+SH[0],(.27,.34,.25),'box_r',.05)
carton(sx0+.01,y0+.82,q+SH[1],(.26,.36,.28),'carton',-.06)
for i in range(6): m=('fabric_navy','box_r','box_g','fabric_navy','box_r','sid_a')[i]; g.box((.24,.055,.30),(sx0,y0+.10+i*.062,q+SH[1]+.15),m,rot=(0 if i<5 else -.12,0,0),skip='-z'); g.box((.003,.034,.08),(sx0-.1215,y0+.10+i*.062,q+SH[1]+.20),'paper',skip='+x') if i<5 else None
g.box((.20,.30,.10),(sx0,y0+.24,q+SH[3]+.05),'paint_green',b=.01); g.pipe([(sx0,y0+.17,q+SH[3]+.10),(sx0,y0+.17,q+SH[3]+.13),(sx0,y0+.31,q+SH[3]+.13),(sx0,y0+.31,q+SH[3]+.10)],.006,'steel',4)
for i,(r,h,m) in enumerate(((.045,.12,'steel'),(.05,.10,'paint_cream'),(.04,.14,'box_g'))): g.lathe([(r,0),(r,h)],(sx0+.02,y0+.55+i*.12,q+SH[3]),m,9,cap=(0,1))
carton(sx0,y0+.36,q+SH[4],(.26,.46,.20),'carton',.04); g.lathe([(.10,0),(.09,.12),(.03,.13)],(sx0,y0+.86,q+SH[4]),'iron_b',10,cap=(0,1))
# --- wall phone (north wall)
px,pz=-.14,1.45; py=iy
g.box((.15,.018,.24),(px,py-.009,pz),'iron'); g.box((.145,.075,.225),(px,py-.055,pz-.005),'plastic_black',b=.022)
g.lathe([(.050,-.014),(.054,0)],(px+.012,py-.094,pz-.02),'plastic_black',14,'Y',cap=(1,0)); g.lathe([(.020,-.004),(.020,0)],(px+.012,py-.108,pz-.02),'paper',10,'Y',cap=(1,0))
for i in range(10): a=.5+i*.5; g.lathe([(.0075,-.002),(.0075,0)],(px+.012+.036*math.cos(a),py-.108,pz-.02+.036*math.sin(a)),'steel',5,'Y',cap=(1,0))
hx=px-.055; g.pipe([(hx,py-.118,pz-.07),(hx,py-.126,pz+.02),(hx,py-.118,pz+.11)],.013,'plastic_black',6)
for s,z in((1,pz+.115),(-1,pz-.08)): g.lathe([(.027,0),(.024,.028)],(hx,py-.125,z),'plastic_black',9,'Y',cap=(1,1))
C=[(hx+.012*math.cos(t*2.0)+.05*math.sin(t/24*math.pi),py-.09+.012*math.sin(t*2.0)+.05*t/24,pz-.10-.30*math.sin(t/24*math.pi)**.8*(1) ) for t in range(25)]; g.pipe(C,.004,'plastic_black',3,cap=False,smooth=False)
g.pipe([(px,py-.008,pz+.12),(px,py-.008,CE)],.006,'trim',4,smooth=False); g.box((.13,.004,.17),(px-.20,py-.004,pz+.02),'paper',skip='+y')
for i in range(6): g.box((.09-.015*(i%3),.002,.005),(px-.20,py-.0065,pz+.08-i*.022),'ink',skip='+y')
# --- calendar, November 1987, last days crossed out
kx,kz=-.72,1.55; g.box((.32,.006,.44),(kx,iy-.004,kz),'paper',skip='+y'); g.box((.32,.002,.17),(kx,iy-.0085,kz+.135),'fabric_navy',skip='+y')
g.add([(kx-.16,iy-.0105,kz+.05),(kx+.16,iy-.0105,kz+.05),(kx+.16,iy-.0105,kz+.09),(kx+.07,iy-.0105,kz+.165),(kx+.02,iy-.0105,kz+.115),(kx-.05,iy-.0105,kz+.19),(kx-.16,iy-.0105,kz+.10)],[tuple(range(7))],'snow_shade')
g.text('NOV 1987',.045,(kx,iy-.0085,kz+.022),'ink',depth=0,bold=.01)
for r in range(5):
    for c in range(7):
        if (r==0 and c<0) or r*7+c>29: continue
        x,z=kx-.126+c*.042,kz-.035-r*.036; d=r*7+c
        if d<17: 
            for s in(-1,1): g.quad((x-.012,iy-.0085,z-s*.010-.002),(x+.012,iy-.0085,z+s*.010-.002),(x+.012,iy-.0085,z+s*.010+.002),(x-.012,iy-.0085,z-s*.010+.002),'paint_red' if d==16 else 'ink')
        else: g.quad((x-.011,iy-.0085,z-.009),(x+.011,iy-.0085,z-.009),(x+.011,iy-.0085,z+.009),(x-.011,iy-.0085,z+.009),'snow_shade')
# --- coat rail with a left-behind parka and cap (south wall, between window and door)
wy=-iy; g.box((.56,.022,.09),(.05,wy+.011,1.72),'wood',b=.006)
for x in(-.16,.0,.16,.27): g.pipe([(x,wy+.02,1.70),(x,wy+.07,1.70),(x,wy+.085,1.735)],.007,'brass',5); g.pipe([(x,wy+.02,1.745),(x,wy+.055,1.765)],.006,'brass',4)
co=(-.0,wy+.10); prof=[(1.70,.05,.035),(1.66,.13,.06),(1.58,.21,.075),(1.35,.20,.085),(1.05,.21,.09),(.86,.235,.095),(.84,.225,.085)]
rows=[]
for z,w,d in prof[::-1]: rows.append([(co[0]+w*math.cos(a)*(1+.05*math.sin(a*5+z*3)),co[1]+d*(math.sin(a)+.1*math.sin(a*6)),z) for a in[2*math.pi*j/16 for j in range(16)]])
g.strip(rows,'fabric_navy',True,True); g.add(rows[0],[tuple(range(16))[::-1]],'fabric_navy'); g.add(rows[-1],[tuple(range(16))],'fur')
for s in(-1,1):
    g.pipe([(co[0]+s*.15,co[1]+.0,1.62),(co[0]+s*.215,co[1]+.03,1.45),(co[0]+s*.235,co[1]+.045,1.22),(co[0]+s*.225,co[1]+.05,1.02)],.052,'fabric_navy',8,r2=.045); g.lathe([(.05,1.0),(.05,1.05)],(co[0]+s*.225,co[1]+.05,0),'fabric_dark',8,cap=(1,1))
    g.box((.12,.012,.13),(co[0]+s*.10,co[1]+.088,1.08),'fabric_navy',b=.004)
g.box((.012,.01,.72),(co[0],co[1]+.094,1.24),'steel_dark'); g.pipe([(co[0]-.10,co[1]+.03,1.66),(co[0]-.05,co[1]+.075,1.62),(co[0]+.05,co[1]+.075,1.62),(co[0]+.10,co[1]+.03,1.66),(co[0]+.05,co[1]-.03,1.71),(co[0]-.05,co[1]-.03,1.71)],.035,'fur',6,closed=True)
# --- small things: clock, bin, mat, keys
cz=2.27; g.lathe([(.15,0),(.145,.035)],(-ix,-.92,cz),'iron',18,'X',cap=(0,1)); g.lathe([(.13,.0),(.13,.002)],(-ix+.036,-.92,cz),'paper',18,'X',cap=(0,1)); xk=-ix+.0395
for a,l,w in((2.2,.07,.007),(.75,.105,.005)): c,s=math.cos(a),math.sin(a); g.quad((xk,-.92+s*w,cz-c*w),(xk,-.92+c*l+s*w,cz+s*l-c*w),(xk,-.92+c*l-s*w,cz+s*l+c*w),(xk,-.92-s*w,cz+c*w),'ink')
for i in range(12): a=i*math.pi/6; c,s=math.cos(a),math.sin(a); g.quad((xk,-.92+c*.105+s*.004,cz+s*.105-c*.004),(xk,-.92+c*.122+s*.004,cz+s*.122-c*.004),(xk,-.92+c*.122-s*.004,cz+s*.122+c*.004),(xk,-.92+c*.105-s*.004,cz+s*.105+c*.004),'ink')
g.lathe([(.11,F),(.14,F+.30),(.13,F+.30),(.10,F+.05)],(-1.30,-1.58,0),'steel_dark',12); 
for i in range(3): g.box((.09,.07,.06),(-1.30+.03*i-.03,-1.58+.03*(i%2),F+.20+.03*i),'paper',rot=(i,.5*i,i*2))
g.box((.95,.55,.014),(1.10,-1.42,F+.007),'iron_b',cut=.5,skip='-z')
# --- ceiling lamp over the desk side
lx,ly=-1.18,-.55
g.pipe([(lx,ly,CE),(lx,ly,2.24)],.007,'iron',4); g.lathe([(.05,CE-.03),(.05,CE)],(lx,ly,0),'iron',8,cap=(1,0)); g.lathe([(.20,2.06),(.16,2.13),(.055,2.18),(.04,2.25)],(lx,ly,0),'paint_green',16,cap=(0,1)); g.lathe([(.05,2.172),(.155,2.122),(.195,2.055)],(lx,ly,0),'paint_cream',16)
g.count(); g.obj('guard_hut')
b=G(); b.lathe([(.018,-.055),(.038,-.03),(.036,0),(.02,.035)],m='glow_warm',n=9,cap=(1,1)); o=b.obj('bulb'); o.location=(lx,ly,2.105)
# glow behind the stove door slots
e=G()
for i in range(4): e.box((.15,.006,.013),(0,0,-.055+i*.034),'glow_warm',skip='+y')
o=e.obj('embers'); o.location=(sx,sy-.2505,dz)
# --- front door: hinge on the right jamb, opens into the room (rotation about up by -90 degrees)
d=G(); W=1.106; H=2.105; tk=.045; z0=F+.015
st=.11; wz0,wz1=1.10,1.92
for a,b_ in((0,st),(W-st,W)): d.box((b_-a,tk,H),(-(a+b_)/2,0,H/2),'paint_green',cut=.6)
for a,b_ in((0,.24),(.86,wz0),(wz1,H)): d.box((W-2*st,tk,b_-a),(-W/2,0,(a+b_)/2),'paint_green',cut=.45)
d.box((W-2*st,.018,.62),(-W/2,0,.55),'sid_c',cut=.45)
for s in(-1,1): d.box((W-2*st-.10,.012,.52),(-W/2,s*.012,.55),'sid_c',b=.005)
d.box((W-2*st,.006,wz1-wz0),(-W/2,0,(wz0+wz1)/2),'glass',skip='-x+x-z+z')
d.box((.026,.03,wz1-wz0),(-W/2,0,(wz0+wz1)/2),'paint_green'); d.box((W-2*st,.03,.026),(-W/2,0,(wz0+wz1)/2),'paint_green')
for s in(-1,1): d.box((W-.04,.004,.20),(-W/2,s*(tk/2+.002),.12),'steel',cut=.6); d.box((.055,.006,.19),(-W+st/2,s*(tk/2+.003),1.0),'brass'); d.pipe([(-W+st/2,s*(tk/2),1.02),(-W+st/2,s*(tk/2+.05),1.02),(-W+st/2+.12,s*(tk/2+.055),1.015)],.010,'brass',6); d.lathe([(.010,-.004),(.010,.004)],(-W+st/2,s*(tk/2+.006),.95),'iron',6,'Y',cap=(1,1))
for z in(.25,1.05,1.85): d.pipe([(.004,tk/2+.004,z-.05),(.004,tk/2+.004,z+.05)],.009,'steel',6); d.box((.07,.004,.09),(-.035,tk/2+.002,z),'steel')
d.count(); o=d.obj('door_front'); o.location=(DOOR[1]-.047,-iy-.0+.0-tk/2+.004,z0)
marker('at_lamp',(lx,ly,1.98)); marker('at_stove',(sx,sy-.30,dz)); marker('at_camera',(dxc+.17,dy+.09,D+.006)); marker('at_note',(dxc+.16,dy-.20,D+.006)); marker('at_film',(sx0-.05,y0+.55,zf)); marker('at_wall',((BACK[0]+BACK[1])/2,Y-T/2,F))
# --- colliders
wx=lambda n,a,b,y:col(n,(b-a,T+.02,WT),((a+b)/2,y,WT/2))
col('col_floor',(2*X,2*Y,.3),(0,0,F-.15)); col('col_step',(1.7,.95,.2),(1.1,-Y-.50,.05-.1))
wx('col_wall_s1',-X,DOOR[0]+.04,-Y+T/2); wx('col_wall_s2',DOOR[1]-.04,X,-Y+T/2); wx('col_wall_n1',-X,BACK[0],Y-T/2); wx('col_wall_n2',BACK[1],X,Y-T/2)
col('col_wall_w',(T+.02,2*Y,WT),(-X+T/2,0,WT/2)); col('col_wall_e',(T+.02,2*Y,WT),(X-T/2,0,WT/2))
col('col_desk',(dw+.04,dl,.8),(dxc-.01,dy,.4)); col('col_chair',(.46,.46,.95),(-1.06,-.78,.5),math.radians(-62)); col('col_stove',(.5,.52,1.0),(sx,sy,.5)); col('col_stovepipe',(.2,.2,1.6),(sx,sy+.05,1.75)); col('col_shelf',(.36,1.16,1.95),(sx0,(y0+y1)/2,1.0)); col('col_crate',(.42,.56,.4),(cx,cy,.25)); col('col_bucket',(.3,.3,.4),(-2.05,1.42,.25))
preview_light((lx,ly,2.0),42); preview_light((sx,sy-.5,dz),7)
def pose(): bpy.data.objects['door_front'].rotation_euler=(0,0,math.radians(-88))
if 'closed' not in os.environ.get('POSE',''): preview_pose(pose)
finish('guard_hut',14000,samples=64,dist=9.5,shots=[('eye',(-.3,-7.2,1.65),(-.1,0,1.55),None,1,32),('in',(1.1,-1.75,1.70),(-.35,1.4,1.2),None,1,17),('desk',(-.35,-.05,1.65),(-1.9,-1.05,.95),None,1,20),('camspot',(-1.0,-.72,1.55),(-1.72,-.95,.78),None,1,28),('north',(.2,-1.2,1.65),(-.6,1.8,1.3),None,1,20),('stove',(-.75,.0,1.45),(-1.7,1.35,.7),None,1,22),('shelf',(.7,.6,1.65),(2.3,1.0,1.1),None,1,22),('south',(-.2,1.5,1.65),(.3,-1.9,1.3),None,1,18)])
