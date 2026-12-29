"""Someone standing under the snow. 1.85 m. Head bowed, arms drawn in, no face: only a hollow where it was."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _kit import *
reset(); parts=[]
def e(c,r,rot=(0,0,0)): b=ball('b',1,(0,0,0),'snow',sub=3); b.scale=r; b.location=c; b.rotation_euler=rot; parts.append(b)
def c(p,q,a,b): 
    P,Q=Vector(p),Vector(q)
    for i in range(9): t=i/8; e(P.lerp(Q,t),(a+(b-a)*t,)*3)
# legs together, long coat, chest, slumped shoulders (one lower), forearms folded to the belly, head sunk forward
c((.10,.02,.10),(.09,.02,.85),.165,.17); c((-.11,-.02,.10),(-.08,.01,.85),.17,.17); e((0,.02,.80),(.215,.165,.26)); e((0,.04,1.10),(.185,.135,.27)); e((0,.045,1.33),(.225,.135,.13))
c((.20,.04,1.375),(.292,.035,1.115),.090,.076); c((.292,.035,1.115),(.02,-.200,1.035),.074,.060); c((-.205,.05,1.345),(-.300,.05,1.075),.090,.076); c((-.300,.05,1.075),(.06,-.195,.925),.074,.060)
e((0,.030,1.485),(.135,.125,.10)); c((0,.05,1.50),(.17,.05,1.42),.10,.10); c((0,.05,1.49),(-.18,.06,1.385),.10,.10); e((.05,.13,1.15),(.19,.12,.36)); e((.012,-.045,1.625),(.108,.125,.142),(.42,.10,0)); 
# the load of snow: on the skull, on each shoulder, in the crook of the arms, a skirt round the feet
e((.020,.004,1.735),(.138,.152,.105)); e((.05,.065,1.61),(.12,.115,.16)); e((.185,.05,1.425),(.135,.130,.085)); e((-.195,.06,1.395),(.140,.135,.085)); e((.0,.055,1.47),(.20,.125,.085)); e((0,.115,1.42),(.16,.09,.10)); e((.10,-.135,1.10),(.09,.05,.030)); e((0,.0,.10),(.36,.34,.22)); e((.05,.03,.25),(.25,.24,.26)); e((-.10,.10,.02),(.42,.36,.13))
o=join(parts,'f'); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.022; r.use_smooth_shade=True; sm=o.modifiers.new('s','SMOOTH'); sm.factor=.6; sm.iterations=12; apply(o)
F=Vector((.012,-.168,1.625))                                     # face hollow
bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
for v in bm.verts:
    p=v.co.copy(); q=p-F; k=(q.x/.080)**2+(q.y/.16)**2+(q.z/.104)**2
    if k<1.0: v.co.y+=.046*(1-k)**1.1
    n=v.normal; v.co+=n*min(1,max(0,k-.9))*(.016*nz(p.x,p.y,p.z*.7,6,3)+.010*nz(*p,15,5))
    if p.z>.3: v.co+=Vector((.022,.012,0))*max(0,nz(p.x*2,p.y*2,p.z*7,1.6,8))*max(0,n.x)*2.2      # wind-packed ridges on one side
    if v.co.z<0: v.co.z=-.03
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<-.02],context='FACES'); bm.to_mesh(o.data); bm.free()
z=max(v.co.z for v in o.data.vertices); s=1.85/z
for v in o.data.vertices: v.co.z*=s
vg=o.vertex_groups.new(name='w')
for v in o.data.vertices: q=v.co-F; vg.add([v.index],1.0 if (q.x/.10)**2+(q.z/.13)**2>1 or v.co.y>0 else .30,'REPLACE')
d=o.modifiers.new('d','DECIMATE'); d.vertex_group='w'; d.ratio=1440/tris(o); apply(o)
F.z*=s; DK=common._lin('1E2A3A')
tint(lambda o,v,c: lerp3(c,DK,.95*max(0,1-((v.x-F.x)/.078)**2-((v.z-F.z)/.102)**2)**.8) if v.y<-.02 and v.y<F.y+.14 else c[:3])
soft(o,180); o.name='snow_figure'; bpy.context.view_layer.update(); col('body',(.62,.56,1.85),(0,0,.925))
finish('snow_figure',1500,views=('face','side'),dist=3.6,look=(0,0,.93),shots=[('near',(.35,-1.7,1.62),(0,0,1.30),None,1,32),('q',(1.7,-2.2,1.62),(0,0,.95),None,1,32),('far',(3,-14,1.65),(0,0,.9),None,1,60)])
