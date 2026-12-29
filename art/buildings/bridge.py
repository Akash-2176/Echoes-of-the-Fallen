# Timber stringer footbridge. Deck top is z = 0; spans 7 m along Y.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _kit import *
start(1.)
g=G(); L=7.
mat('plank_a','8A6E54','matte'); mat('plank_b','6C523D','matte')
# three log stringers on sill timbers
for x in(-.68,0,.68): g.pipe([(x,-3.45,-.27),(x,-1.2,-.27),(x,1.2,-.27),(x,3.45,-.27)],.15,'bark',7)
for y in(-3.2,3.2): g.box((2.3,.3,.3),(0,y,-.55),'wood_dark',cut=1.2)
# deck planks with gaps, slightly uneven ends
n=29; p=L/n
for i in range(n):
    y=-L/2+(i+.5)*p; m=random.choice(['wood','plank_a','plank_b','wood'])
    g.box((1.96+random.uniform(-.05,.05),p-.022,.06),(random.uniform(-.015,.015),y,-.03),m,rot=(0,0,random.uniform(-.006,.006)),skip='-z' if i%2 else '',cut=1.05)
# posts, outrigger bearers, braces, rails
ys=[-3.3,-1.65,0,1.65,3.3]
for y in ys:
    g.box((2.7,.13,.14),(0,y,-.155),'wood_dark')
    for s in(-1,1):
        g.box((.12,.12,1.36),(s*.96,y,.36),'wood_dark',b=.0,cut=.7)
        a=Vector((s*1.28,y,-.13)); b=Vector((s*1.01,y,.52)); d=b-a; g.box((.07,.08,d.length),(a+b)/2,'wood',rot=(0,math.atan2(d.x,d.z),0),skip='-z+z')
        for z in(.05,.62): g.lathe([(.016,-.0),(.012,.015)],(s*.90,y,z),'steel_dark',5,'X') if s>0 else None
for s in(-1,1):
    for k in range(4):
        g.box((.05,1.63,.13),(s*.875,(ys[k]+ys[k+1])/2,.52),('wood','plank_a')[k%2],cut=.85,skip='')
    for a,b in((-3.55,-.01),(.01,3.55)): g.box((.2,b-a,.06),(s*.96,(a+b)/2,1.07),'wood',cut=1.2)
# snow: caps on the rails, banks along the kerbs, trodden middle
for s in(-1,1):
    g.ridge((s*.96,-3.5,1.10),(s*.96,-.1,1.10),.2,.085,6,s*3); g.ridge((s*.96,-.02,1.10),(s*.96,3.5,1.10),.2,.085,6,s*7)
    g.drift((s*.70,-3.56,0),(s*.70,3.56,0),.52,.10,20,s*2.3,amp=.4,arc=6)
    g.ridge((s*.875,-3.2,.585),(s*.875,-.05,.585),.045,.03,4,s,arc=3); g.ridge((s*.875,.05,.585),(s*.875,3.2,.585),.045,.03,4,s*4,arc=3)
g.count(); g.obj('bridge')
col('col_deck',(2.,L,.3),(0,0,-.15)); col('col_rail_l',(.24,L+.1,1.35),(-.96,0,.55)); col('col_rail_r',(.24,L+.1,1.35),(.96,0,.55))
finish('bridge',3000,samples=64,ground=False,dist=9,shots=[('walk',(0.1,-5.2,1.65),(0,0,.2),None,1,30),('low',(4,-3.6,-.35),(0,0,.1),None,1,35)])
