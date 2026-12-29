"""Bare hobblebush pressed down by snow: a soft lumpy mound with twigs breaking out."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _kit import *
reset(); rng=random.Random(9); o=[]
for x,y,z,r,f in((0,0,.22,.36,.85),(.27,.12,.20,.25,.8),(-.26,.08,.18,.27,.8),(.05,-.24,.15,.24,.75)):
    b=ball('m',r,(0,0,0),'snow',(1,1,f),1); b.scale=(1,1,1)
    for v in b.data.vertices: c=v.co*(1+.16*nz(*v.co,3.1,x*9+3)); v.co=Vector((x+c.x,y+c.y,max(-.04,z+c.z*f)))
    soft(b,90); o.append(b)
for i in range(14):
    a=i*2.399; r=rng.uniform(.12,.34); p=Vector((r*math.cos(a),r*math.sin(a),.22)); d=Vector((math.cos(a)*rng.uniform(.3,.9),math.sin(a)*rng.uniform(.3,.9),rng.uniform(.7,1.2))).normalized(); L=rng.uniform(.42,.68)
    q=p+d*L*.6; e=q+(d+Vector((math.cos(a)*.5,math.sin(a)*.5,-.12))).normalized()*L*.42; o.append(limb('tw',[p,q,e],[.012,.008,.003],'bark',3))
    if i%2==0:
        s=p+d*L*.55; w=Vector((math.cos(a+1.3),math.sin(a+1.3),.75)).normalized(); o.append(limb('tw2',[s,s+w*L*.34],[.006,.002],'bark',3))
    if i%3==0: o.append(ball('blob',.045,tuple(q+Vector((0,0,.022))),'snow',(1.35,1.1,.75),0))
join(o,'bush_snow'); finish('bush_snow',400,views=('front','side'),dist=2.7)
