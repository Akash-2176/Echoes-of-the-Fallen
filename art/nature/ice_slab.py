"""Broken river ice: three tilted plates 12-18 cm thick, pushed over each other, snow on the high sides."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _kit import *
reset(); rng=random.Random(12); o=[]; mat('ice_edge','6FA3BF','gloss')
def plate(c,r,rot,seed,th,sn=True):
    q=random.Random(seed); n=7; pts=[]
    for i in range(n): t=2*math.pi*(i+q.uniform(-.28,.28))/n; k=r*q.uniform(.80,1.12); pts.append((k*math.cos(t)*1.25,k*math.sin(t)*.85))
    M=Matrix.Translation(Vector(c))@Euler(rot).to_matrix().to_4x4(); P=[]
    P.append(mesh('top',[(x*.96,y*.96,th) for x,y in pts],[tuple(range(n))],'ice'))
    vs=[(x*.96,y*.96,th) for x,y in pts]+[(x*1.02,y*1.02,th*.72) for x,y in pts]+[(x*.95,y*.95,0) for x,y in pts]
    P.append(mesh('edge',vs,[(k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n,k*n+(i+1)%n) for k in(0,1) for i in range(n)],'ice_edge')); P.append(mesh('bot',[(x*.95,y*.95,0) for x,y in pts],[tuple(reversed(range(n)))],'ice_edge'))
    if sn: s=[(x*.80+r*.09*math.sin(seed),y*.80+r*.07) for x,y in pts]; P.append(snow_pad('sn',s,lambda x,y:th,.075,seed,.35,.02,rings=((1,-.1),(None,.4),(.75,1.0)),scale=3))
    for p in P: orient(p,lambda c:(c.x,c.y,(c.z-th*.5)*4)); p.data.transform(M); p.data.update()
    return P
o+=plate((0,.05,-.03),.62,(math.radians(5),math.radians(-3),.3),3,.15); o+=plate((.38,-.18,.12),.50,(math.radians(-9),math.radians(-24),1.2),8,.13); o+=plate((-.52,-.22,.03),.34,(math.radians(22),math.radians(14),2.2),5,.12)
for i in range(3): a=2.1+i*1.35; b=box('ch',(.16,.11,.08),(.88*math.cos(a),.72*math.sin(a),.03),'ice',(rng.uniform(-.4,.4),rng.uniform(-.4,.4),a),0); o.append(b)
join(o,'ice_slab'); finish('ice_slab',300,views=('front','back'),dist=3.4)
