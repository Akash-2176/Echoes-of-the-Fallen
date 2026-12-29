# 3 m of chain-link security fence. Post in the middle, so panels tile edge to edge along X without doubled posts.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start()
g=G()
chainlink(g,-1.5,1.5,.05,2.0)
g.pipe([(0,.045,0),(0,.045,.7),(0,.045,1.4),(0,.045,2.08)],.032,'steel_dark',8)                       # line post
g.pipe([(-1.5,.045,2.0),(-.75,.045,2.0),(0,.045,2.0),(.75,.045,2.0),(1.5,.045,2.0)],.021,'steel_dark',6,cap=False)   # top rail
g.lathe([(.04,1.955),(.042,2.05),(.03,2.10)],(0,.045,0),'steel',8,cap=(True,True))                   # post top / arm fitting
arm=[(0,.045,2.06),(0,-.045,2.22),(0,-.145,2.395)]
g.pipe(arm,.02,'steel',5)                                                                               # 45 degree outrigger towards the road
for i,f in enumerate((.12,.52,.95)):
    p=Vector(arm[0]).lerp(Vector(arm[2]),f)+Vector((0,-.012,.018)); barbed(g,(-1.5,p.y,p.z),(1.5,p.y,p.z))
g.wire((-1.5,.006,.06),(1.5,.006,.06),.005,'steel')                                                  # bottom tension wire
for z in(.3,.75,1.2,1.65): g.pipe([(-.04,.01,z),(0,-.012+.0,z+.004),(.04,.01,z),(.03,.085,z),(-.03,.085,z)],.0035,'steel',3,closed=True,smooth=False)
for x in(-1.2,-.6,.6,1.2): g.box((.012,.05,.05),(x,.045,2.0),'steel')
# snow: along the rail and the foot (same height at both ends, so it tiles)
for a,b,s in((-1.5,-.05,1.),(.05,1.5,5.)): g.ridge((a,.045,2.02),(b,.045,2.02),.05,.032,5,s,ends=False,arc=4,amp=.0)
g.ridge((0,.05,2.085),(0,-.13,2.40),.045,.03,2,3,arc=4)
rows=[]
for i in range(9):
    x=-1.5+3*i/8; k=1+.45*math.sin(2*math.pi*i/8)+.2*math.cos(4*math.pi*i/8); w=.42
    rows.append([(x,-w,-.01),(x,-w*.45,.07*k),(x,.03,.15*k),(x,w*.5,.08*k),(x,w,-.01)][::-1])
g.strip(rows,'snow',True)
g.count(); g.obj('fence_panel'); col('fence',(3,.12,2.4),(0,.02,1.2))
finish('fence_panel',1500,samples=64,dist=5.2,shots=[('detail',(.9,-1.6,1.9),(.1,0,2.0),None,1,45)])
