# Wall-mounted three-pole fuse switch box. Origin: bottom centre of its footprint, wall side at y = +0.09.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start(.18)
g=G(); W,D,H=.5,.18,.7; t=.012; gr='paint_grey'
mat('box_in','8E9490','matte'); mat('porcelain','9C9B95','gloss'); mat('label_green','3F6A50','matte')
yb=D/2; yf=-D/2+.022
g.box((W,t,H),(0,yb-t/2,H/2),'box_in',cut=.24)
for s in(-1,1): g.box((t,yb-yf,H),(s*(W/2-t/2),(yb+yf)/2,H/2),gr,cut=.36)
for z in(t/2,H-t/2): g.box((W-2*t,yb-yf,t),(0,(yb+yf)/2,z),gr)
for s in(-1,1):                                       # mounting ears, conduits
    g.box((.05,.008,.05),(s*.15,yb-.004,H+.02),gr); g.lathe([(.008,-.012),(.008,0)],(s*.15,yb-.008,H+.025),'steel_dark',5,'Y',cap=(1,0))
for x in(-.13,.13):
    g.lathe([(.034,-.028),(.034,.0)],(x,.01,0),'steel_dark',8,cap=(1,0)); g.pipe([(x,.01,-.02),(x,.01,-.10),(x,.045,-.15)],.022,'steel_dark',7)
# three fuse carriers; the middle fuse is gone
XS=(-.135,0,.135); zc=.475
g.box((.44,.02,.26),(0,yb-.035,zc),'plastic_black')
for k,x in enumerate(XS):
    g.box((.10,.022,.23),(x,yb-.05,zc),'porcelain')
    for s in(-1,1):
        z=zc+s*.047
        for q in(-1,1): g.box((.005,.045,.026),(x+q*.021,yb-.08,z),'brass',rot=(0,0,q*.16))
        g.box((.05,.008,.03),(x,yb-.062,z),'brass'); g.lathe([(.011,-.008),(.011,.0)],(x,yb-.061,zc+s*.098),'brass',6,'Y',cap=(1,0))
    if k!=1:
        y=yb-.085; g.lathe([(.017,zc-.034),(.017,zc+.034)],(x,y,0),'paper',14); g.lathe([(.0173,zc-.007),(.0173,zc+.007)],(x,y,0),'label_green',14)
        for s in(-1,1): g.lathe([(.0195,zc+s*.047-.015),(.0195,zc+s*.047+.015)],(x,y,0),'brass',14,cap=(1,1))
# knife switch and wiring below
g.box((.40,.018,.15),(0,yb-.026,.235),'porcelain')
for x in XS:
    for z in(.185,.285): g.box((.026,.03,.022),(x,yb-.05,z),'brass')
    g.box((.007,.022,.13),(x,yb-.068,.235),'brass')
    g.pipe([(x,yb-.05,.175),(x,yb-.055,.11),((x+(.13 if x>-.1 else -.13))/2,yb-.06,.06),((.13 if x>.1 else .11) if x>-.1 else -.13,.01,.01)],.007,('rubber','paint_red','fabric_navy')[XS.index(x)],4)
    g.pipe([(x,yb-.05,.295),(x,yb-.062,.325),(x,yb-.055,.36)],.007,'rubber',4)
g.box((.33,.016,.018),(0,yb-.082,.215),'plastic_black')
# main switch lever on the right-hand side
g.lathe([(.032,0),(.032,.02)],(W/2,.02,.30),'steel_dark',8,'X',cap=(0,1))
g.box((.014,.026,.15),(W/2+.026,.02,.365),'steel'); g.box((.022,.036,.07),(W/2+.026,.02,.45),'plastic_black',b=.006)
g.obj('fusebox')
# cover: hinge on the left edge
c=G(); hy=-D/2+.011; hx=-W/2
c.box((W+.012,.016,H+.012),(0,-D/2+.010,H/2),gr,b=.005,cut=.36)
c.box((W-.12,.008,H-.13),(0,-D/2,H/2),gr,b=.003)                                                        # pressed panel
for z in(.12,.58): c.pipe([(hx-.006,hy-.004,z-.045),(hx-.006,hy-.004,z+.045)],.010,'steel_dark',6)
c.box((.03,.02,.10),(W/2-.032,-D/2-.008,.36),'plastic_black',b=.005)                                     # latch
c.box((.15,.004,.15),(0,-D/2-.006,.47),'paint_cream',rot=(0,math.pi/4,0),skip='+y')
bolt=[(.012,.062),(-.036,-.006),(-.004,-.006),(-.014,-.062),(.036,.012),(.004,.012)]
c.add([(x,-D/2-.0095,.47+z) for x,z in bolt],[(0,1,2),(3,4,5),(0,2,5),(2,3,5)],'paint_red')
c.box((.20,.003,.05),(0,-D/2-.006,.22),'paint_cream',skip='+y'); c.text('MAIN',.042,(0,-D/2-.0085,.22),'ink',depth=0)
c.box((.24,.003,.30),(0,-D/2+.0205,.40),'paper',skip='-y')                                              # wiring card inside
for i in range(5): c.quad((.09,-D/2+.0225,.50-i*.045),(-.09+.02*(i%2),-D/2+.0225,.50-i*.045),(-.09+.02*(i%2),-D/2+.0225,.508-i*.045),(.09,-D/2+.0225,.508-i*.045),'ink')
o=c.obj('cover',(hx,hy,0))
marker('at_fuse',(0,yb-.085,zc)); col('box',(W,D,H),(0,0,H/2))
preview_pose(lambda:setattr(bpy.data.objects['cover'],'rotation_euler',(0,0,math.radians(-115))))
finish('fusebox',1700,samples=96,ground=False,views=('front','face'),shots=[('open',(.35,-1.25,.75),(-.12,0,.36),None,1,45),('open2',(.1,-.55,.55),(0,0,.4),None,1,35)])
