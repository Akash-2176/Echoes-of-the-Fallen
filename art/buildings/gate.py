# Double-leaf chain-link vehicle gate, 6 m between the outer faces of the posts. Leaves are separate nodes with hinge origins.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start()
PX=2.91; HX=2.78; z0,z1=.14,2.0
g=G()
for s in(-1,1):
    g.pipe([(s*PX,0,-.02),(s*PX,0,1.2),(s*PX,0,2.36)],.083,'paint_grey',12); g.lathe([(.09,2.35),(.088,2.385),(.04,2.42)],(s*PX,0,0),'steel_dark',12,cap=(0,1))
    g.lathe([(.088,2.40),(.10,2.44),(.07,2.50),(.02,2.52)],(s*PX,0,0),'snow',12,cap=(0,1))
    g.lathe([(.24,-.02),(.24,.05),(.20,.075)],(s*PX,0,0),'concrete',10,cap=(0,1))
    for z in(.34,1.78):       # strap and gudgeon
        g.lathe([(.092,z-.035),(.092,z+.035)],(s*PX,0,0),'steel_dark',12); g.box((.09,.05,.045),(s*(PX-.10),0,z-.05),'steel_dark')
    g.lathe([(.75,-.02),(.5,.07),(.3,.15),(.1,.21)],(s*(PX-.02),.1,0),'snow',11,wave=lambda j,k:.05*nz(j*.8,k,s)*(k>0))
# electric gate operator, inside right: cabinet, conduit and a dead warning lamp on the post
OX=3.11      # clear of the leaf when it swings in
g.box((.34,.26,.62),(OX,.42,.36),'paint_green',b=.014,cut=.32); g.box((.40,.32,.05),(OX,.42,.02),'concrete')
g.box((.22,.008,.12),(OX,.286,.50),'steel_dark'); g.snow(.36,.28,.11,(OX,.42,.67),step=.2,low=True,sd=3)
for i in range(4): g.box((.20,.012,.012),(OX,.285,.22+i*.04),'steel_dark',rot=(.5,0,0))
g.pipe([(OX,.30,.62),(3.0,.18,.74),(PX+.02,.095,.87),(PX+.02,.095,1.95)],.016,'steel_dark',6)
g.box((.12,.10,.10),(PX,.12,2.0),'paint_grey',b=.008); g.lathe([(.045,2.05),(.045,2.14),(.025,2.17)],(PX,.12,0),'plastic_grey',8,cap=(0,1))
g.count(); g.obj('gate')
def leaf(s):
    l=G(); a,b=s*HX,s*.035; r=.027; A,B=min(a,b),max(a,b); zm=1.05
    l.pipe([(a,0,z0),(a,0,z1),(b,0,z1),(b,0,z0)],r,'steel',8,closed=True)
    l.pipe([(a,0,zm),((a+b)/2,0,zm),(b,0,zm)],.02,'steel',6,cap=False)
    l.pipe([(a,.012,z0),(b,.012,zm)],.016,'steel',6,cap=False); l.pipe([(a,.012,zm),(b,.012,z1)],.016,'steel',6,cap=False)
    # fabric, offset so it stays inside the frame
    chainlink(l,A+.02,B-.02,z0+.02,z1-.02,-.022)
    for z in(.34,1.78): l.lathe([(.022,z-.02),(.022,z+.07)],(s*(HX+.035),0,0),'steel_dark',7,cap=(1,1)); l.lathe([(.033,z-.03),(.033,z+.03)],(a,0,0),'steel_dark',8); l.box((.05,.03,.04),(s*(HX+.02),0,z+.02),'steel_dark')
    # three strands on upright stubs
    for x in(a,(a+b)/2,b): l.pipe([(x,0,z1),(x,0,z1+.33)],.014,'steel_dark',5)
    for z in(.10,.205,.31): barbed(l,(A,-.012,z1+z),(B,-.012,z1+z),.2)
    # drop bolt at the meeting stile
    l.pipe([(b+s*.05,-.035,.05),(b+s*.05,-.035,.95),(b+s*.05,-.075,.97)],.010,'steel_dark',5)
    for z in(.25,.7): l.box((.05,.05,.03),(b+s*.045,-.02,z),'steel_dark')
    l.ridge((A+.03,0,z1+.022),(B-.03,0,z1+.022),.06,.045,8,s*2,arc=4); l.ridge((A+.1,0,zm+.016),(B-.1,0,zm+.016),.045,.03,7,s*5,arc=3)
    if s<0:
        x,z=-1.42,1.38; l.box((.78,.012,.46),(x,-.045,z),'paint_cream',b=.0,cut=.4); l.box((.72,.006,.15),(x,-.051,z+.12),'paint_red',skip='+y')
        l.text('NO ENTRY',.125,(x,-.0555,z+.12),'paint_cream',depth=0,bold=.012); l.text('GATE POWER OFF',.066,(x,-.053,z-.035),'ink',depth=0,bold=.01); l.text('REPORT TO GUARD HUT',.05,(x,-.053,z-.135),'ink',depth=0,bold=.008)
        for q in(-.36,.36):
            for w in(-.2,.2): l.box((.018,.03,.018),(x+q,-.042,z+w),'steel_dark')
        l.ridge((x-.37,-.045,z+.225),(x+.37,-.045,z+.225),.045,.035,4,3,arc=3)
    else:   # chain and padlock holding both stiles
        P=[]
        for k in range(12):
            t=2*math.pi*k/12; P.append((.085*math.cos(t),.052*math.sin(t),1.22+.03*math.cos(t*1)-.012*math.sin(t*3)))
        l.pipe(P,.011,'steel_dark',5,closed=True); l.pipe([(-.02,-.055,1.17),(-.02,-.058,1.225),(.025,-.058,1.225),(.025,-.055,1.17)],.006,'steel',5); l.box((.075,.032,.075),(.003,-.056,1.14),'brass',b=.007)
    l.count(); n='leaf_l' if s<0 else 'leaf_r'; o=l.obj(n,(s*(HX+.035),0,0)); col('col_l' if s<0 else 'col_r',(HX-.02,.12,2.3),(s*(HX/2+.01),0,1.2),parent=o)
leaf(-1); leaf(1)
for s,n in((-1,'l'),(1,'r')): col('col_post_'+n,(.2,.2,2.4),(s*PX,0,1.2))
col('operator',(.4,.32,.75),(OX,.42,.37))
def pose():
    for n,a in(('leaf_l',-70),('leaf_r',70)): bpy.data.objects[n].rotation_euler=(0,0,math.radians(-a))
preview_pose(pose)
finish('gate',5000,samples=64,dist=8.5,shots=[('open',(1.2,-6,1.65),(0,0,1.2),None,1,28)],views=('front','back','face'))
