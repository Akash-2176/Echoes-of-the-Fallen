"""3 m logs stacked 1.2 m deep and high between stakes, snow on top."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _kit import *
reset(); rng=random.Random(6); o=[]; R=.135; rows=[]; z=R
for k,c in enumerate((4,3,4,3)):
    for i in range(c):
        y=(i-(c-1)/2)*R*2.06+rng.uniform(-.012,.012); rows.append((y,z+rng.uniform(-.01,.01),R*rng.uniform(.86,1.02),k))
    z+=R*1.80
n=8
for y,zz,r,k in rows:
    a=rng.uniform(-.09,.09); L=1.5+rng.uniform(-.07,.05); r2=r*rng.uniform(.82,.96); s0=rng.random()
    A,B=(r,r2) if rng.random()<.5 else (r2,r); vs=[]
    for x,q in((-L+a,A),(0,(A+B)/2),(L+a,B)):
        for i in range(n): t=2*math.pi*(i+s0)/n; w=1+.05*math.cos(3*t+s0*9); vs.append((x,y+q*w*math.cos(t),zz+q*w*math.sin(t)))
    o.append(orient(soft(mesh('log',vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)],rng.choice(('bark','bark','bark_dark'))),40),lambda c:(0,c.y-y,c.z-zz)))
    for x,q,s in((-L+a,A,-1),(L+a,B,1)):
        ring=[(x,y+q*f*math.cos(2*math.pi*(i+s0)/n),zz+q*f*math.sin(2*math.pi*(i+s0)/n)) for f in(1,.86) for i in range(n)]
        o.append(orient(mesh('rim',ring,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'bark_dark'),lambda c:(s,0,0)))
        o.append(orient(mesh('end',[(x+s*.002,y+q*f*math.cos(2*math.pi*(i+s0)/n),zz+q*f*math.sin(2*math.pi*(i+s0)/n)) for f in(.86,.40) for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'wood_pale'),lambda c:(s,0,0)))
        o.append(orient(mesh('heart',[(x+s*.002,y+q*.40*math.cos(2*math.pi*(i+s0)/n),zz+q*.40*math.sin(2*math.pi*(i+s0)/n)) for i in range(n)],[tuple(range(n))],'wood'),lambda c:(s,0,0)))
for x in(-1.0,1.0):
    for s in(1,-1): o.append(limb('stake',[(x,s*.60,-.1),(x+.01,s*.615,1.22)],[.036,.030],'wood_dark',5,True))
top=lambda x,y:1.02-.50*max(0,abs(y)-.22)**1.3
ring=[]
for i in range(20):
    t=2*math.pi*i/20; c,s=math.cos(t),math.sin(t); ring.append((1.44*math.copysign(abs(c)**.35,c)+.05*nz(c,s,0,3),.44*math.copysign(abs(s)**.45,s)+.05*nz(c,s,4,3)))
o.append(snow_pad('cap',ring,top,.17,2,.22,.03,rings=((1,-.35),(None,.25),(.95,.72),(.72,1.0),(.35,1.05)),scale=1.6))
for s in(1,-1):                                  # snow caught in the steps of the stack and drifted at the foot
    q=[(1.22*math.copysign(abs(math.cos(t))**.4,math.cos(t)),s*.50+.085*math.sin(t)) for t in(2*math.pi*i/12 for i in range(12))]; o.append(snow_pad('ledge',q,lambda x,y:.60,.07,3+s,.3,.01,rings=((1,-.3),(None,.3),(.75,.9)),scale=2))
o.append(drift(1.50,.62,.15,26,.55,3,spread=1.2))
join(o,'log_pile'); col('pile',(3.0,1.2,1.15),(0,0,.575)); finish('log_pile',2000,views=('front','back'),dist=5.6)
