# Corrugated-iron generator shed: mono-pitch roof, timber frame, open doorway to the front (-Y).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start(1.0)
g=G(); X,Y=2.4,1.9; F=.05
for n,h in(('zinc_a','7E8A90'),('zinc_b','6F7B82'),('zinc_c','8B959A'),('rusty','6A4A3C'),('in_a','59636A'),('in_b','505A60')): mat(n,h,'matte')
ztop=lambda y: 2.66-.105*y          # roof line: high at the front, falls to the back
def sheet(A,B,z0,zt,mats,out,rows=2,amp=.022,pitch=.25,w=1.0,sd=0):
    """Corrugated wall from A to B; out = distance along the outward normal (right-hand side of A->B)."""
    A,B=Vector((*A,0)),Vector((*B,0)); L=(B-A).length; u=(B-A)/L; n=Vector((u.y,-u.x,0)); N=max(1,round(L/pitch)); st=N*4
    segs={}
    for i in range(st):
        segs.setdefault(int(i*L/st/w+sd),[]).append(i)
    for k,ii in segs.items():
        cols=[]
        for i in ii+[ii[-1]+1]:
            p=A+u*(L*i/st)+n*(out+amp*(0,1,0,-1)[i%4]); a=z0(p) if callable(z0) else z0; t=zt(p) if callable(zt) else zt
            cols.append([(p.x,p.y,a+(t-a)*j/rows) for j in range(rows+1)])
        g.strip([[c[j] for c in cols] for j in range(rows+1)],mats[k%len(mats)],True)
top=lambda p: ztop(p.y)
D=.72; DH=2.25
OUT=['zinc_a','zinc_b','zinc_a','zinc_c','rusty','zinc_b','zinc_a']
f=-Y
walls=[((-X,f),(-D,f),F,top),((-D,f),(D,f),DH,top),((D,f),(X,f),F,top),((X,-Y),(X,Y),F,top),((X,Y),(.98,Y),F,top),((.98,Y),(.40,Y),F,1.25),((.98,Y),(.40,Y),1.95,top),((.40,Y),(-X,Y),F,top),((-X,Y),(-X,.75),F,top),((-X,.75),(-X,-.25),F,1.15),((-X,.75),(-X,-.25),1.85,top),((-X,-.25),(-X,-Y),F,top)]
for i,(a,b,z0,z1) in enumerate(walls):
    sheet(a,b,z0,z1,OUT,.04,1 if z0>1 or z1==1.15 else 2,sd=i*2+1)
    sheet(b,a,z0,z1,['in_a','in_b','in_a'],.045,1,sd=i)
# corner and opening trims
for x in(-X,X):
    for y in(-Y,Y):
        sx,sy=(1 if x>0 else -1),(1 if y>0 else -1); h=ztop(y)
        g.box((.02,.16,h-F),(x+sx*.072,y,(h+F)/2),'zinc_b',cut=2.7); g.box((.16,.02,h-F),(x,y+sy*.072,(h+F)/2),'zinc_b',cut=2.7)
for s in(-1,1): g.box((.10,.20,DH),(s*(D+.0),f,DH/2+F/2),'wood_dark',b=.008,cut=.8)
g.box((2*D+.26,.22,.13),(0,f,DH+.06),'wood_dark',b=.008,cut=.8)
# window with bars and frame
for z in(1.15,1.85): g.box((.18,1.1,.05),(-X,.25,z),'wood_dark')
for y in(-.25,.25,.75): g.box((.16 if y!=.25 else .05,.05,.72),(-X,y,1.5),'wood_dark')
g.quad((-X-.02,-.23,1.17),(-X-.02,-.23,1.83),(-X-.02,.73,1.83),(-X-.02,.73,1.17),'glass'); g.snow(.12,1.12,.06,(-X-.08,.25,1.175),step=.5,low=True,over=.02,sd=6)
# north window: looks across the grounds to the lift house
for z in(1.25,1.95): g.box((.66,.17,.05),(.69,Y,z),'wood_dark')
for x in(.40,.69,.98): g.box((.05 if x!=.69 else .03,.15 if x!=.69 else .04,.70),(x,Y,1.6),'wood_dark')
g.quad((.42,Y+.01,1.27),(.96,Y+.01,1.27),(.96,Y+.01,1.93),(.42,Y+.01,1.93),'glass'); g.snow(.6,.11,.06,(.69,Y+.1,1.275),step=.3,low=True,over=.02,sd=9)
# intercom to the lift on the east wall
ix,iy,iz=X-.13,1.42,1.60; g.box((.09,.25,.38),(ix,iy,iz),'paint_grey',b=.012); g.box((.012,.20,.33),(ix-.049,iy,iz),'paint_cream',b=.004)
for k in range(7): g.box((.010,.14,.009),(ix-.058,iy,iz+.035+k*.017),'steel_dark')
g.lathe([(.022,-.018),(.026,0)],(ix-.055,iy,iz-.06),'plastic_black',10,'X',cap=(1,0)); g.box((.006,.12,.035),(ix-.058,iy,iz-.125),'paper'); g.pipe([(ix+.02,iy,iz-.19),(ix+.03,iy,.9),(ix+.03,iy,.2)],.012,'steel_dark',5)
# timber frame inside
for x in(-1,1):
    for y in(-1,0,1):
        yy=y*(Y-.10); xx=x*(X-.10); h=ztop(yy)-.12
        if x<0 and y==0: yy=-.36
        g.box((.09,.09,h-F),(xx,yy,(h+F)/2),'wood',cut=.9,skip='-z+z')
for z in(.35,2.18):
    g.box((2*X-.3,.05,.09),(0,Y-.075,z),'wood',cut=2.2)
    g.box((.05,2*Y-.3,.09),(X-.075,0,z),'wood',cut=2.2)
    g.box((.05,2*Y-.3,.09),(-X+.075,0,z),'wood',cut=2.2)
for x in(-.85,1.0): g.box((.09,.05,ztop(Y)-.1-F),(x,Y-.075,(ztop(Y)-.1+F)/2),'wood',cut=.9)
sl=math.atan(-.105)
for x in(-2.28,-1.0,.2,1.3,2.28): g.box((.06,2*Y,.13),(x,0,ztop(0)-.06),'wood',rot=(sl,0,0),cut=2)
for y in(-1.75,-.6,.6,1.75): g.box((2*X,.05,.05),(0,y,ztop(y)+.02),'wood_dark',cut=1.2)
# roof: corrugated sheet falling to the back, fascia, snow
R=lambda y: ztop(y)+.065
n=20*4; rows=[]
for y in(-2.16,0,2.16): rows.append([(-2.62+5.24*i/n,y,R(y)+.022*(0,1,0,-1)[i%4]) for i in range(n+1)])
g.strip(rows,'in_b',True)
g.box((5.24,.035,.16),(0,-2.15,R(-2.15)-.06),'wood_dark',cut=1.8); g.box((5.24,.035,.10),(0,2.15,R(2.15)-.05),'wood_dark',cut=1.8)
for s in(-1,1): g.box((.035,4.3,.16),(s*2.61,0,R(0)-.05),'wood_dark',rot=(sl,0,0),cut=1.1)
g.snow(5.22,4.32,.25,(0,0,R(0)+.075),rot=(sl,0,0),over=.09,step=.68,sd=2,drop=.05)
for x,l in((-2.1,.20),(-1.7,.13),(-.9,.24),(.35,.15),(1.2,.22),(1.9,.12)): g.lathe([(.002,-l),(.016,-.02),(.02,.03)],(x,-2.19,R(-2.15)-.10),'ice',5)
# flue: collects the generator's exhaust (at_smoke) and leaves through the roof
fx,fy=-1.07,1.04
g.lathe([(.13,1.48),(.05,1.62),(.05,2.62)],(fx,fy,0),'rust',10); g.lathe([(.055,2.6),(.055,3.25),(.055,3.27)],(fx,fy,0),'rust',10); g.lathe([(.12,3.30),(.02,3.40)],(fx,fy,0),'rust',10,cap=(1,1))
for k in range(3): a=k*2.1; g.box((.012,.012,.12),(fx+.05*math.cos(a),fy+.05*math.sin(a),3.27),'rust')
g.lathe([(.18,R(fy)+.24),(.12,R(fy)+.32),(.056,R(fy)+.35)],(fx,fy,0),'snow',9); g.box((.02,.9,.02),(fx,fy+.42,1.9),'steel_dark')
# floor
g.box((2*X+.1,2*Y+.1,.10),(0,0,0),'concrete',cut=.62,skip='-z'); g.box((1.5,.5,.08),(0,-Y-.26,.0),'concrete',cut=.8,skip='-z')
g.lathe([(.5,F+.004),(.22,F+.006)],(-.5,.62,0),'concrete_dark',11,cap=(0,1),wave=lambda j,k:0,smooth=False)     # old oil stain
# fuse panel board + conduit
bx=1.45; g.box((.75,.03,1.02),(bx,Y-.115,1.48),'wood',cut=.4)
g.pipe([(bx-.13,Y-.22,1.13),(bx-.13,Y-.19,.95),(bx-.13,Y-.17,.30),(bx-.4,Y-.17,.16),(-.1,Y-.17,.16),(-.1,1.2,.10)],.02,'steel_dark',6)
g.pipe([(bx+.13,Y-.17,1.12),(bx+.13,Y-.17,.98),(bx+.33,Y-.17,.98),(bx+.33,Y-.17,2.30),(bx+.33,Y-.4,2.42),(0,0,2.53)],.016,'steel_dark',6)
# shelf, cans, drum, tools
g.box((.32,1.25,.035),(X-.24,.55,1.45),'wood',cut=.6)
for y in(.05,1.05): g.box((.26,.03,.03),(X-.22,y,1.33),'steel_dark',rot=(0,.55,0))
for y,h,r,m in((.05,.17,.055,'paint_green'),(.20,.12,.06,'paint_cream'),(.62,.20,.05,'steel_dark')): g.lathe([(r,1.468),(r,1.468+h),(r*.9,1.475+h)],(X-.24,y,0),m,9,cap=(0,1))
g.box((.2,.34,.16),(X-.24,.92,1.548),'wood_dark',b=.008);   # the free place at .40 is for the film box
dx,dy=2.0,-1.25; g.lathe([(.285,F),(.285,.33),(.30,.345),(.285,.36),(.285,.62),(.30,.635),(.285,.65),(.285,.90),(.295,.915),(.27,.915),(.27,.895)],(dx,dy,0),'paint_blue',14,cap=(0,1)); g.lathe([(.035,.895),(.035,.925)],(dx-.14,dy,0),'steel_dark',6,cap=(0,1))
for q,(jx,jy) in enumerate(((1.42,-1.62),(1.16,-1.60))): g.box((.17,.33,.42),(jx,jy,F+.21),('paint_green','paint_grey')[q],rot=(0,0,.1*q),b=.03); g.pipe([(jx,jy-.10,F+.42),(jx,jy-.09,F+.47),(jx,jy+.06,F+.47),(jx,jy+.07,F+.42)],.012,'steel_dark',5)
tx=-X+.09
g.pipe([(tx,-1.2,1.2),(tx,-1.2,2.0)],.012,'steel',5); g.box((.02,.09,.12),(tx,-1.2,2.02),'steel')
g.box((.03,.05,1.35),(-X+.14,-1.55,.75),'wood_pale',rot=(0,-.06,0)); g.box((.03,.24,.32),(-X+.18,-1.55,.24),'steel',rot=(0,-.06,0))
# door leaf slid open on its rail, plate over the doorway
rail=DH+.20
g.box((2.6,.03,.05),(1.0,f-.10,rail),'steel_dark',cut=1.3)

sheet((D+.12,f-.10),(D+1.52,f-.10),.10,DH+.10,['zinc_c','zinc_a'],.02,1,sd=1)
for z in(.18,1.15,2.2): g.box((1.42,.03,.10),(D+.82,f-.165,z),'wood_dark',cut=1.2)
for s in(-.68,.68): g.box((.10,.032,2.2),(D+.82+s,f-.163,1.2),'wood_dark',cut=1.2)
q=Vector((1.26,0,.92)); g.box((q.length,.028,.09),(D+.82,f-.166,1.67),'wood_dark',rot=(0,-math.atan2(.92,1.26),0)); g.box((q.length,.028,.09),(D+.82,f-.166,.665),'wood_dark',rot=(0,-math.atan2(.92,1.26),0))
for s in(-.5,.5): g.box((.05,.02,.22),(D+.82+s,f-.19,rail-.06),'steel_dark'); g.lathe([(.05,-.012),(.05,.012)],(D+.82+s,f-.135,rail+.04),'steel_dark',9,'Y',cap=(1,1))
g.box((1.05,.025,.22),(-1.50,f-.09,1.75),'paint_cream',cut=.6)
g.text('GENERATOR',.135,(-1.50,f-.105,1.75),'ink',depth=0,bold=.012,spacing=1.05)
# ground snow banked on the walls
g.drift((-X-.05,-Y-.07,0),(-D-.15,-Y-.07,0),.55,.34,5,1,side=-1); g.drift((D+.2,-Y-.2,0),(X+.05,-Y-.2,0),.5,.26,5,2,side=-1)
g.drift((X+.07,-Y,0),(X+.07,Y,0),.7,.45,8,3,side=-1); g.drift((X,Y+.07,0),(-X,Y+.07,0),.75,.5,9,4,side=-1); g.drift((-X-.07,Y,0),(-X-.07,-Y,0),.65,.42,8,5,side=-1)
g.count(); g.obj('shed')
# pendant lamp (dead until the generator runs): `bulb` is its own node
l=G(); l.pipe([(0,-.1,2.60),(0,-.1,2.22)],.008,'rubber',4); l.lathe([(.19,2.06),(.15,2.12),(.05,2.17),(.04,2.24)],(0,-.1,0),'paint_green',12,cap=(0,1)); l.lathe([(.05,2.165),(.145,2.112),(.185,2.055)],(0,-.1,0),'paint_cream',12); l.obj('lamp_shade')
join([bpy.data.objects['shed'],bpy.data.objects['lamp_shade']],'shed')
b=G(); b.lathe([(.02,-.05),(.038,-.03),(.036,0),(.02,.035)],m='glow_warm',n=8,cap=(1,1)); o=b.obj('bulb'); o.location=(0,-.1,2.10)
b=G(); b.lathe([(.030,0),(.030,.02),(.020,.042),(.004,.05)],m='glow_red',n=10,cap=(1,1)); o=b.obj('call_lamp'); o.location=(X-.14,1.42,1.80)
marker('at_phone',(X-.19,1.42,1.58)); marker('at_lamp',(0,-.1,2.0)); marker('at_generator',(-.55,.75,F)); marker('at_fusebox',(bx,Y-.13-.09,1.13))
col('col_floor',(2*X+.1,2*Y+.1,.3),(0,0,F-.15)); col('col_step',(1.5,.5,.2),(0,-Y-.26,.04-.1))
for n,s,a in(('back',(5,.2,2.8),(0,Y+.02,1.4)),('right',(.2,4,2.8),(X+.02,0,1.4)),('left',(.2,4,2.8),(-X-.02,0,1.4)),('front_l',(X-D,.25,2.8),(-(X+D)/2,-Y,1.4)),('front_r',(X-D,.35,2.8),((X+D)/2,-Y-.05,1.4)),('lintel',(1.6,.25,.5),(0,-Y,2.5)),('drum',(.6,.6,.95),(dx,dy,.5)),('cans',(.5,.36,.5),(1.29,-1.61,.3)),('shelf',(.36,1.3,.4),(X-.24,.55,1.55))): col(n,s,a)
preview_light((0,-.1,1.95),45)
finish('shed',6600,samples=64,shots=[('eye',(0,-4.6,1.65),(0,0,1.35),None,1,30),('in',(.55,-1.7,1.65),(-.4,1.6,1.2),None,1,20),('in2',(-1.6,-1.4,1.65),(2.2,1.2,1.1),None,1,20)])
