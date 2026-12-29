# 200-litre oil drum used as a fire barrel: two rolling hoops, punched air holes, burning logs.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start(.8)
g=G(); R=.29; N=16
mat('burnt','3A2C28','matte'); mat('char','191615','matte'); mat('sooty','2A2523','matte')
L=[(R,.02),(R+.008,.03),(R,.05)]
g.lathe([(R+.012,.0),(R+.012,.03),(R,.04),(R,.27),(R+.016,.29),(R,.31)],m='burnt',n=N)
g.lathe([(R,.31),(R,.56),(R+.016,.58),(R,.60)],m='rust',n=N)
g.lathe([(R,.60),(R,.80)],m='burnt',n=N)
g.lathe([(R,.80),(R+.004,.875),(R+.014,.885),(R+.012,.9),(R-.006,.9)],m='sooty',n=N)
g.lathe([(R-.008,.9),(R-.012,.62)],m='char',n=N)
# air holes: glowing slots with a bent-out lip above
e=G()
for z,off in((.14,0),(.45,.5)):
    for k in range(4 if z<.3 else 3):
        A=2*math.pi*(k+off)/(4 if z<.3 else 3)-math.pi/2+.2; c,s=math.cos(A),math.sin(A); q=.055 if z<.3 else .035
        P=lambda t,h,r:(r*c-t*s,r*s+t*c,z+h)
        r1=R+.004
        e.add([P(-q,-.03,r1),P(q,-.03,r1),P(q*.75,.03,r1),P(-q*.75,.03,r1)],[(0,1,2,3)],'glow_warm')
        g.add([P(-q*1.05,.028,r1),P(q*1.05,.028,r1),P(q*.8,.05,r1+.04),P(-q*.8,.05,r1+.04)],[(0,1,2,3)],'sooty')
# coals
co=[];n=10
e.lathe([(.27,.74),(.20,.80),(.10,.83)],m='glow_warm',n=n,cap=(0,1),smooth=False,wave=lambda j,k:.035*nz(j*1.3,k*2.1)*2)
for i in range(7):
    A=i*2.4; r=.09+.13*((i*37)%10)/10; g.box((.09,.08,.07),(r*math.cos(A),r*math.sin(A),.815-.12*r),'char',rot=(A,.5*i,A*2))
# logs leaning out of the drum
def log(a,b,r,m='bark_dark'):
    a,b=Vector(a),Vector(b); g.pipe([a,b],r,m,6,cap=False,smooth=False)
    d=(b-a).normalized(); g.pipe([b,b+d*.006],r*.86,'wood_pale',6,smooth=False)
    e.pipe([a+d*.05,a+d*.2],r*1.04,'glow_warm',6,cap=False,smooth=False)
log((.1,.06,.70),(-.25,.2,1.22),.042); log((-.1,.0,.72),(.36,.10,1.16),.036); log((.03,-.05,.74),(.0,.33,1.08),.034)
# melted ring: bare earth, then a soft snow bank
g.lathe([(.46,.006),(.27,.012)],m='earth',n=14)
g.lathe([(.85,-.01),(.66,.05),(.5,.045),(.42,.0)],m='snow',n=14,wave=lambda j,k:.03*nz(j*.8,k)*(0<k<3))
g.count(); e.count(); g.obj('brazier'); e.obj('embers')
f=G()
def tongue(x,y,r,h,tw,sd):
    f.lathe([(r*.55,0),(r,h*.22),(r*.62,h*.55),(.004,h)],(x,y,0),'glow_warm',5,smooth=True)
    V,F=f.d[('glow_warm',True)]
    for i in range(len(V)-20,len(V)):
        a=V[i]; t=a[2]/h; V[i]=(a[0]+tw*t*t+.03*math.sin(t*5+sd),a[1]+.03*math.cos(t*4+sd),a[2])
tongue(0,0,.13,.46,.05,0); tongue(-.11,-.05,.085,.30,-.05,1); tongue(.12,-.03,.09,.34,.06,2); tongue(.02,.12,.08,.27,.0,3.5)
o=f.obj('flames'); o.location=(0,0,.80)
marker('at_light',(0,0,1.15)); col('drum',(.6,.6,.9),(0,0,.45)); preview_light((0,-.0,1.4),30)
finish('brazier',1000,samples=64,dist=2.6)
