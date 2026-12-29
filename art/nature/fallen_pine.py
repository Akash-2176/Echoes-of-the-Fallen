"""14 m spruce blown over across the road. Root plate at -X, crown to +X, lies along X."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _tree import *
reset(); rng=random.Random(31); o=[]; RX=-6.15
ax=lambda t:Vector((RX+.2+t*13.2,.10*math.sin(t*5),.98-.50*min(1,t*2.0)**.8+.10*math.sin(t*3.1)*t))       # butt held up by the plate, tip on the snow
rad=lambda t:.235*(1-t)**.85+.022
ts=[0,.02,.06,.15,.28,.42,.56,.70,.84,1.0]; R=[.42,.31]+[rad(t) for t in ts[2:]]; o.append(limb('trunk',[ax(t) for t in ts],R,'bark',10))
# broken snags on the bare part, some snapped short with pale wood
for i in range(16):
    t=.07+.24*i/16+rng.uniform(-.01,.01); a=rng.uniform(.1,3.0) if i%4 else rng.uniform(-.4,.2); d=Vector((rng.uniform(.15,.5),math.cos(a),math.sin(a))); r=rad(t); p=ax(t); L=rng.uniform(.18,.85); q=p+d*(r+L); o.append(limb('sn',[p+d*r*.8,p+d*(r+L*.6),q],[.030,.020,.008],'bark_dark',4))
    if i%5==0: o.append(limb('spl',[p+d*r*.9,p+d*(r+.22)],[.045,.030],'wood_pale',5,True))
# crown: side boughs flattened on the snow, top boughs swept up and back, denser to the tip
V=[];F=[];M=[]; n=84
for i in range(n):
    f=i/(n-1); t=.27+.70*f**.92; p=ax(t); L=(1.75*(1-f)**.8+.40)*rng.uniform(.62,1.25); m=i%5; sg=4 if i%5 in(0,3) and f<.75 else 3
    if m in(0,1,3): sd=1 if (i//5+m)%2 else -1; a=sd*rng.uniform(.45,1.35); dr=min(L*.45,p.z*.95); li=.10
    else: a=rng.uniform(-1.1,1.1); dr=-L*rng.uniform(.15,.75); li=.05                                              # the ones that point up
    bough(V,F,M,p,a,L,L*.36,dr,rng,sg,rng.uniform(.26,.40) if (dr>0 and rng.random()<.72) or rng.random()<.25 else 0,lift=li,twigs=2,slope=rng.uniform(.5,.95))
for v in V: v.z=max(v.z,.02+.02*math.sin(v.x*3))
b=mesh('boughs',V,F,'needles'); b.data.materials.append(mat('needles_dark')); b.data.materials.append(mat('snow')); b.data.polygons.foreach_set('material_index',M); soft(b,120); orient(b,lambda c:(0,c.y*.2,1)); o.append(b)
# snow lying along the trunk
P=[];k=16
for i in range(k+1):
    t=.035+.60*i/k; p=ax(t); r=rad(t)*(1+.25*math.exp(-t*30)); w=r*(.86+.22*nz(i*.9,0,0,1,5)); h=.10+.05*nz(i*.7,3,0,1,5); 
    if i in(0,k): w*=.35; h*=.2
    P+=[p+Vector((0,-w,r*.45)),p+Vector((0,-w*.95,r*.72+h*.55)),p+Vector((0,-.02,r+h)),p+Vector((0,w*.95,r*.72+h*.55)),p+Vector((0,w,r*.45))]
o.append(orient(soft(mesh('tsnow',P,[(5*i+j,5*i+j+1,5*i+j+6,5*i+j+5) for i in range(k) for j in range(4)],'snow'),85),lambda c:(0,c.y-.05,.5)))
# root plate: a wall of frozen earth standing on edge, 2.4 m across, 0.45 m thick
C=Vector((RX,0,1.02)); N=24; V=[];F=[];mi=[]
rim=lambda a:(1.12+.42*nz(math.cos(a),math.sin(a),0,1.9,8)+.30*nz(math.cos(a),math.sin(a),4,4.5,8))*(1.0 if math.sin(a)>-.5 else .90)
rows=((.0,-.30),(.34,-.34),(.68,-.26),(.95,-.12),(1.02,.06),(.90,.20),(.55,.26),(.20,.34))
for f,x in rows:
    for i in range(N): a=2*math.pi*i/N; r=rim(a)*f; V.append(C+Vector((x+(.34*nz(r*math.cos(a),r*math.sin(a),x,2.1,4)+.16*nz(r*math.cos(a),r*math.sin(a),x,6,4))*(f>0),r*math.cos(a),r*math.sin(a))))
for j in range(len(rows)-1):
    for i in range(N): F.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i)); mi.append(1 if nz(i*.7,j*.9,0,1,2)>.10 else 0)
pl=mesh('plate',V,F,'earth'); pl.data.materials.append(mat('bark_dark')); pl.data.polygons.foreach_set('material_index',mi); weld(pl); soft(pl,38); orient(pl,lambda c:(c.x-C.x,(c.y)*.35,(c.z-C.z)*.35)); o.append(pl)
for i in range(17):                                     # roots: thick near the middle, whipping out past the rim
    a=i*2.399+rng.uniform(-.2,.2); big=i%3==0; e=Vector((0,math.cos(a),math.sin(a))); s=Vector((0,-math.sin(a),math.cos(a))); r1=rim(a); w=rng.uniform(-.25,.25); r0=.115 if big else .055
    if e.z<-.45: r1*=.72
    P=[C+e*.12+s*w*1.5+Vector((-.30,0,0)),C+e*r1*.45+s*w*.4+Vector((-.40,0,0)),C+e*r1*.85+s*w+Vector((-.30,0,0)),C+e*r1*(1.22 if big else 1.10)+s*w*1.7+Vector((rng.uniform(-.38,-.05),0,.06)),C+e*r1*(1.36 if big else 1.26)+s*w*2.7+Vector((rng.uniform(-.55,.15),0,rng.uniform(-.12,.2)))]
    for q in P: q.z=max(q.z,.03)
    o.append(limb('root',P,[r0*1.2,r0,r0*.7,r0*.42,.008],'bark' if i%2 else 'wood_dark',5 if big else 4))
for i in range(16): a=rng.random()*6.28; r=rng.uniform(.2,.95); q=C+Vector((-.33,r*math.cos(a),r*math.sin(a))); q.z=max(q.z,.12); o.append(ball('clod',rng.uniform(.07,.16),q,'rock_dark' if i%3==0 else 'earth',(1,1.2,.9),1 if i%3==0 else 0,False))
top=[(RX+.02+.25*math.cos(t)*(1+.1*math.sin(3*t)),.95*math.sin(t)) for t in(2*math.pi*i/20 for i in range(20))]
o.append(snow_pad('ps',top,lambda x,y:C.z+math.sqrt(max(.05,1.12**2-(y*1.0)**2))+.10*nz(0,y,0,2,8)-.06,.19,6,.3,.02,rings=((1,-.5),(None,.2),(.85,.75),(.5,1.0)),scale=2))
o.append(drift(.60,1.25,.24,18,.8,4,RX,0,spread=1.7)); 
for x,y,rx,ry,h in((-3.2,-.05,1.5,.42,.16),(0.4,.1,1.6,.55,.14),(4.6,0,2.0,.8,.16)): o.append(drift(rx,ry,h,12,.8,int(x*3)+9,x,y,spread=1.35)); c=o[-1]
join(o,'fallen_pine'); col('root',(1.0,2.5,2.3),(RX,0,1.15)); col('trunk',(6.2,.75,1.25),(-2.9,0,.62)); col('crown',(6.8,2.0,1.35),(3.6,.0,.67))
finish('fallen_pine',4000,views=('front','back'),dist=15,shots=[('player',(-1.2,-6.5,1.65),(-.8,0,.8),None,1,22),('root',(-9.2,-3.0,1.65),(RX,0,1.0),None,1,28),('car',(0,-16,1.16),(0,0,1.0),None,1,28)])
