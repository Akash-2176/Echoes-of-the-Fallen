"""Snowy spruce: a trunk with whorls of drooping boughs. Every bough is its own closed-looking spray:
a dark needle skirt underneath, thick snow lying on top, saw-tooth edge, dark gaps between the tiers."""
from _kit import *
def leaf(V,F,M,p,a,L,dr,rng,dark=0):
    """Cheap bough for high up: a bent leaf of needles with a leaf of snow on it (4 triangles)."""
    up=Vector((0,0,1)); o=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-o.y,o.x,0)); W=L*rng.uniform(.50,.72); q=rng.uniform(.45,.62)
    e=p+o*L-up*dr; l=p+o*L*q+sd*W-up*dr*.95; r=p+o*L*q-sd*W-up*dr*.95; b=len(V); V+=[p,l,e,r]; F+=[(b,b+1,b+2),(b,b+2,b+3)]; M+=[0,dark]
    h=up*L*.12; q=p+up*L*.16; b=len(V); V+=[q,q.lerp(l,.74)+h,q.lerp(e,.86)+h,q.lerp(r,.74)+h]; F+=[(b,b+1,b+2),(b,b+2,b+3)]; M+=[2,2]
def bough(V,F,M,p,ang,L,W,drop,rng,segs,snow,lift=.12,slope=.5,twigs=0):
    """Full spray: needle fingers fringing a drooping spine, a rounded pillow of snow lying along it."""
    c,s=math.cos(ang),math.sin(ang); side=Vector((-s,c,0)); out=Vector((c,s,0)); up=Vector((0,0,1))
    mid=lambda t: p+out*L*t+up*(L*lift*math.sin(math.pi*min(1,t*1.1))-drop*max(0,t)**1.8)
    pw={5:(.55,.86,1.0,.88,.60),4:(.62,1.0,.90,.58),3:(.75,1.0,.62)}[segs]; b=len(V); sp=[mid(.06+.90*i/segs) for i in range(segs+1)]; V+=sp
    fine=twigs or (2 if segs>=4 else 1)
    for i in range(segs):
        for k in(1,-1):
          for h in range(fine):
            w=W*pw[i]*rng.uniform(.80,1.25); a=mid(.06+.90*(i+(.5 if fine==1 else .25+.5*h))/segs+.12+rng.uniform(-.03,.05)); V.append(a+side*k*w-up*w*slope*rng.uniform(.9,1.35)); (F.append((b+i,b+i+1,len(V)-1)) if fine==1 else (V.append((sp[i]+sp[i+1])/2),F.append((b+i,len(V)-1,len(V)-2) if h==0 else (len(V)-1,b+i+1,len(V)-2)))); M.append(1 if rng.random()<.35 else 0)
    if snow:
        T=[.14,.40,.66,.90] if segs>=4 else [.2,.74]; pf=[.26,.48,.50,.28] if segs>=4 else [.42,.42]; rows=[]; th=W*snow
        for t,f in zip(T,pf):
            m=mid(t); rows.append(len(V)); wl,wr=(W*f*rng.uniform(.75,1.3) for _ in(0,1)); j=rng.uniform(-.05,.05)*L
            V+=[m+side*wl+out*(j+.06*L)-up*(wl*slope*1.0),m+up*th*rng.uniform(.75,1.2)*(.65+f*.6),m-side*wr+out*(.06*L-j)-up*(wr*slope*1.0)]
        tip=len(V); V+=[mid(1.01)+up*.02,mid(.0)+up*th*.45]
        for r0,r1 in zip(rows,rows[1:]): F+=[(r0,r0+1,r1+1,r1),(r0+1,r0+2,r1+2,r1+1)]; M+=[2,2]
        r=rows[-1]; F+=[(r,r+1,tip),(r+1,r+2,tip)]; r=rows[0]; F+=[(tip+1,r+1,r),(tip+1,r+2,r+1)]; M+=[2]*4
def spruce(name,H,R,base,tiers,seed,trunk=.022,lean=0.0,squash=1.0,segs=3,crown=1.0,per=(7,4),dead=6,finishit=True,budget=1200,near=.17,far=.43):
    """H height, R lowest bough length, base: height of the lowest tier."""
    rng=random.Random(seed); V=[];F=[];M=[]
    axis=lambda z:Vector((lean*H*(z/H)**2+.05*math.sin(z*.9+seed),.05*math.cos(z*.7+seed),z))
    a0=rng.random()*6
    for i in range(tiers):
        f=i/(tiers-1); z=base+(H*.95-base)*(f**.84)                      # tiers close up toward the top
        L=R*((1-f)**.80*.89+.11)*rng.uniform(.84,1.12); n=max(per[1],round(per[0]+(per[1]-per[0])*f**.8)); a0+=2.399
        for k in range(n):
            if rng.random()<.07 and .05<f<.8: continue                    # missing bough: a dark gap
            ang=a0+2*math.pi*(k+rng.uniform(-.28,.28))/n; l=L*rng.uniform(.70,1.18); zz=z+rng.uniform(-.24,.24)*(H-base)/tiers
            if f>far: leaf(V,F,M,axis(zz)+Vector((0,0,.22*l)),ang,l*.93,l*rng.uniform(.62,.95)*(1.12-.75*f),rng,1 if k%3==0 else 0)
            else: bough(V,F,M,axis(zz),ang,l,min(l*.44,math.pi*l/n*1.1),l*rng.uniform(.18,.42),rng,4 if f<near else 3,rng.uniform(.30,.46),lift=.12+.2*f,slope=rng.uniform(.42,.66))
    o=mesh('boughs',V,F,'needles'); me=o.data; me.materials.append(mat('needles_dark')); me.materials.append(mat('snow'))
    me.polygons.foreach_set('material_index',M[:len(me.polygons)]); soft(o,120)
    # face everything outward and up so the light falls right
    orient(o,lambda c:(c.x*.25,c.y*.25,1))
    r0=H*trunk; zs=[-.1,.25,base+.5,H*.55,H*.97]; T=limb('trunk',[axis(z) for z in zs],[r0*1.75,r0*1.05,r0*.92,r0*.5,.012],'bark',6)
    P=[o,T]
    q=len(V); tv=[];tf=[]; top=axis(H*.955); 
    P.append(limb('leader',[axis(H*.93),axis(H)],[.045*crown,.008],'needles',4)); P.append(ball('tuft',.075*crown,axis(H*.968),'snow',(1,1,1.8),0))
    for k in range(dead):                                                   # dead snags below the crown
        a=rng.random()*6.28; z=rng.uniform(.9,base+.3); l=rng.uniform(.35,.9); p=axis(z); d=Vector((math.cos(a),math.sin(a),-.18)); P.append(limb('sn',[p+d*r0*.7,p+d*l],[.022,.006],'bark_dark',3))
    ring=[(1.0*rr*math.cos(t),1.0*rr*math.sin(t)) for t,rr in((2*math.pi*i/8,r0*rng.uniform(2.3,3.6)) for i in range(8))]
    P.append(snow_pad('mound',ring,lambda x,y:-.02,.17,seed,.2,.03,rings=((1,-.1),(.62,.8)),scale=1.5))
    if not finishit: return P
    join(P,name); col('trunk',(r0*2.2,r0*2.2,2.6),(0,0,1.3)); return P

def far_spruce(name,H,R,base,seed,n=36):
    """Distant copy: 36 single boughs in a spiral, each a bent leaf of needles with a leaf of snow on it."""
    rng=random.Random(seed); V=[];F=[];M=[]; up=Vector((0,0,1))
    for i in range(n):
        f=i/(n-1); z=base+(H*.95-base)*f**.86; L=R*((1-f)**.76*.92+.13)*rng.uniform(.80,1.18); a=i*2.399+rng.uniform(-.35,.35)
        o=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-o.y,o.x,0)); p=Vector((0,0,z+.22*L)); W=L*rng.uniform(.62,.80); dr=L*rng.uniform(.45,.70)*(1-.45*f)
        e=p+o*L-up*dr; l=p+o*L*.62+sd*W-up*dr*.95; r=p+o*L*.62-sd*W-up*dr*.95; b=len(V); V+=[p,l,e,r]; F+=[(b,b+1,b+2),(b,b+2,b+3)]; M+=[0,1 if i%4==0 else 0]
        h=up*L*.12; q=p+up*L*.16; b=len(V); V+=[q,q.lerp(l,.74)+h,q.lerp(e,.86)+h,q.lerp(r,.74)+h]; F+=[(b,b+1,b+2),(b,b+2,b+3)]; M+=[2,2]
    o=mesh('b',V,F,'needles'); o.data.materials.append(mat('needles_dark')); o.data.materials.append(mat('snow')); o.data.polygons.foreach_set('material_index',M); soft(o,95); orient(o,lambda c:(c.x*.3,c.y*.3,1))
    t=limb('t',[(0,0,-.1),(0,0,H)],[.24,.01],'bark',3); return join([o,t],name)
