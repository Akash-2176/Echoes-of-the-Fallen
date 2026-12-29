# Timber yard-light pole with a steel bracket and a radial-wave enamel reflector (1950s).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start()
g=G()
rows=[(.125,-.02),(.118,.35),(.11,1.5),(.10,3.0),(.088,4.6),(.085,5.0)]
g.lathe(rows,m='wood_dark',n=9); g.lathe([(.085,5.0),(.05,5.05)],m='wood',n=9,cap=(0,1))
for z in(1.2,4.93): g.lathe([(.118 if z<2 else .092,z-.025),(.118 if z<2 else .092,z+.025)],m='steel',n=9)       # steel bands
g.box((.1,.012,.14),(0,-.116,1.72),'paint_cream',skip='+y'); g.text('G7',.07,(0,-.124,1.72),'ink',depth=0)
# bracket: horizontal arm, curved brace, wall plate
Z=4.62; Y=-1.25
g.box((.11,.03,.34),(0,-.095,Z-.08),'steel_dark',b=.006)
for z in(Z+.05,Z-.21): g.lathe([(.017,.108),(.017,.128)],(0,-.24,z),'steel',5,'Y',cap=(1,0))
g.pipe([(0,-.09,Z),(0,-.6,Z+.03),(0,-1.05,Z+.05),(0,-1.2,Z+.02),(0,Y,Z-.07)],.026,'paint_grey',6)
g.pipe([(0,-.09,Z-.2),(0,-.42,Z-.10),(0,-.72,Z+.02)],.014,'paint_grey',5)
# socket housing + radial wave reflector
c=(0,Y,0)
g.lathe([(.075,Z-.235),(.072,Z-.19),(.062,Z-.06),(.036,Z-.03)],c,'paint_grey',8,cap=(0,1))
wv=lambda j,k:(.02,.012,0)[k]*(1 if j%2 else -1)
g.lathe([(.31,Z-.32),(.22,Z-.265),(.07,Z-.225)],c,'paint_green',24,wave=wv)
g.lathe([(.05,Z-.24),(.22,Z-.279),(.31,Z-.324)],c,'paint_cream',24,wave=lambda j,k:(0,.012,.02)[k]*(1 if j%2 else -1))
g.lathe([(.034,Z-.275),(.034,Z-.235)],c,'brass',6)
# feed cable down the pole, conduit guard at the foot
g.pipe([(.0,-.10,Z+.02),(.06,-.06,Z+.12),(.075,-.04,Z+.0),(.09,-.045,3.),(.10,-.05,1.5)],.008,'rubber',4)
g.pipe([(.1,-.05,1.55),(.113,-.055,-.02)],.022,'steel_dark',6)
# snow
g.lathe([(.075,5.035),(.1,5.06),(.085,5.11),(.03,5.14)],m='snow',n=9,cap=(0,1))
g.ridge((0,-.2,Z+.022),(0,-1.1,Z+.055),.05,.045,4,2,arc=4)
g.lathe([(.085,Z-.205),(.17,Z-.225),(.2,Z-.245)][::-1]+[(.16,Z-.18),(.075,Z-.14)],c,'snow',10)
g.lathe([(.55,-.02),(.36,.04),(.2,.13),(.115,.2)],m='snow',n=10,wave=lambda j,k:.05*nz(j*.7,k)*(k>0))
g.count(); g.obj('lamp_post')
b=G(); b.lathe([(.03,-.0),(.055,-.05),(.055,-.085),(.028,-.118)][::-1],(0,0,0),'glow_warm',8,cap=(1,1)); o=b.obj('bulb'); o.location=(0,Y,Z-.265)
marker('at_light',(0,Y,Z-.42)); col('post',(.24,.24,5),(0,0,2.5))
finish('lamp_post',1000,samples=64,dist=8.5,shots=[('detail',(1.1,-2.6,3.7),(0,-.75,4.5),None,1,45),('eye',(1.6,-4.2,1.65),(0,-.3,3.0),None,1,24)])
