"""8 m dead spruce snag: grey, barkless, snapped top, crooked limbs with snow lying along them."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _kit import *
reset(); rng=random.Random(17); mat('snag','6E6860','matte'); o=[]
ax=lambda z:Vector((.16*math.sin(z*.55)+.012*z*z*.5,.12*math.sin(z*.8+1),z))
zs=[-.1,.25,.9,2.2,3.7,5.2,6.5,7.35]; rr=[.34,.225,.185,.165,.140,.112,.085,.070]
o.append(limb('trunk',[ax(z) for z in zs],rr,'snag',8))
t=ax(7.35)                                   # snapped top: long splinters
for i in range(6):
    a=i*2*math.pi/6; q=t+Vector((math.cos(a)*.062,math.sin(a)*.062,-.05)); b=t+Vector((math.cos(a+.9)*.062,math.sin(a+.9)*.062,-.05)); h=(.55,.16,.34,.70,.22,.10)[i]; o.append(mesh('spl',[q,b,t,(q+b)/2+Vector((math.cos(a)*.03,0,h))],[(0,1,3),(1,2,3),(2,0,3)],'wood_pale' if i%2 else 'snag'))
def snowline(P,R):                           # snow only where the limb lies flat enough
    up=Vector((0,0,1)); keep=[i for i in range(len(P)-1) if abs((P[i+1]-P[i]).normalized().z)<.62]
    for i in keep: 
        A,B=P[i].lerp(P[i+1],.06),P[i].lerp(P[i+1],.94); o.append(limb('sn',[A+up*R[i]*.7,A.lerp(B,.5)+up*(R[i]*.9+.012),B+up*R[i+1]*.7],[R[i]*.55,R[i]*.95+.012,R[i+1]*.5],'snow',3))
L=[(1.55,.55,.45,-.1),(2.25,2.9,1.35,.05),(2.75,4.6,1.75,.18),(3.35,1.1,1.55,.30),(3.9,3.4,1.45,.12),(4.45,5.5,1.40,.40),(4.95,2.1,1.15,.35),(5.5,4.1,1.05,.55),(5.95,.3,.95,.45),(6.4,2.8,.70,.7),(6.8,5.0,.55,.6)]
for z,a,l,rise in L:
    d=Vector((math.cos(a),math.sin(a),rise)); p=ax(z); r0=.030+.026*l; k=Vector((-d.y,d.x,0))*rng.choice((1,-1))
    P=[p,p+d*l*.38+k*.05*l,p+d*l*.72+k*.20*l-Vector((0,0,.10*l)),p+d*l+k*.12*l+Vector((0,0,.10*l))]; R=[r0,r0*.72,r0*.45,.008]; o.append(limb('lim',P,R,'snag',4)); snowline(P,R)
    if l>.9:
        for t_,s in((1,1),(2,-1)):
            q=P[t_]; e=(d.normalized()*.55+k.normalized()*s*.75+Vector((0,0,rng.uniform(-.1,.45)))).normalized(); m=l*rng.uniform(.30,.46); W=[q,q+e*m*.55+Vector((0,0,.03)),q+e*m+Vector((0,0,rng.uniform(-.10,.16)))]; o.append(limb('tw',W,[R[t_]*.75,R[t_]*.45,.005],'snag',4)); snowline(W[:2]+[W[2]],[R[t_]*.75,R[t_]*.45,.005])
for i in range(7): z=rng.uniform(.8,6.8); a=rng.random()*6.28; d=Vector((math.cos(a),math.sin(a),rng.uniform(-.1,.3))); o.append(limb('stub',[ax(z)+d*.08,ax(z)+d*rng.uniform(.26,.42)],[.026,.012],'snag',4,True))
o.append(drift(.36,.36,.20,14,1,6,spread=1.6)); o.append(limb('plaster',[ax(z)+Vector((-.145+.012*z,.05,0)) for z in(.3,1.2,2.3,3.3)],[.09,.075,.055,.01],'snow',5))
join(o,'dead_tree'); col('trunk',(.45,.45,2.6),(0,0,1.3)); finish('dead_tree',1500,views=('side','front'),dist=15,shots=[('near',(1.4,-4.2,1.65),(0,0,2.9),None,1,24)])
