"""Dead cattails 1.3 m standing in the frozen bank."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _kit import *
reset(); rng=random.Random(4); o=[]; mat('straw','8C7F66','matte'); mat('cattail','4F3B2C','matte')
for i in range(7):
    a=i*2.399; r=.05+.33*math.sqrt((i+.5)/7); p=Vector((r*math.cos(a)*1.25,r*math.sin(a)*.75,-.03)); h=rng.uniform(.85,1.38); l=Vector((rng.uniform(-.13,.20),rng.uniform(-.08,.08),0)); t=p+l*h+Vector((0,0,h))
    o.append(limb('st',[p,t],[.0075,.005],'straw',3)); 
    if i!=4: d=(t-p).normalized(); o.append(limb('ct',[t-d*.20,t-d*.18,t-d*.05,t-d*.035],[.006,.021,.021,.004],'cattail',3)); o.append(ball('sc',.020,tuple(t-d*.028),'snow',(1.1,1.1,.7),0)) if i in(1,6) else None
for i in range(11):                                  # long dry leaves, some snapped over
    a=i*2.399+1; r=.36*math.sqrt((i+.5)/11); p=Vector((r*math.cos(a)*1.25,r*math.sin(a)*.8,-.03)); h=rng.uniform(.5,.95); d=Vector((math.cos(a*1.7),math.sin(a*1.7)*.7,0)); w=Vector((-d.y,d.x,0))*.019; m=p+d*h*.16+Vector((0,0,h*.75)); e=m+(d*.42*h+Vector((0,0,-.18*h if i%3==0 else .22*h)))
    o.append(mesh('lf',[p-w,p+w,m-w*.8,m+w*.8,e],[(0,1,3,2),(2,3,4)],'straw'))
g=[(.60*(1+.15*nz(math.cos(t),math.sin(t),0,2,1))*math.cos(t),.42*(1+.15*nz(math.cos(t),math.sin(t),2,2,1))*math.sin(t)) for t in(2*math.pi*i/10 for i in range(10))]
o.append(snow_pad('foot',g,lambda x,y:-.03,.17,3,.3,.0,rings=((1,-.1),(.75,.5),(.40,1.0)),scale=2)); join(o,'reeds'); finish('reeds',300,views=('front','side'),dist=2.9)
