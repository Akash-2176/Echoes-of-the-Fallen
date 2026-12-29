# The whole Labs floor from plan.json: walls, floors, ceilings, door frames, windows, pipes, signs, growths. One object per room, so what is out of view is not drawn.
# Game x = Blender x, game z = -Blender y. Only the inside faces are made; walls are 20 cm thick.
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'buildings')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _lab import *
new(1.0,dust=0,low=0); random.seed(11); HERE=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(os.path.join(HERE,'plan.json'))); T=P['wall']; R={r['id']:r for r in P['rooms']}
for n,h,k in (('tile_mint','86AE9A','gloss'),('tile_white','D2D0C4','gloss'),('tile_grey','9AA39F','gloss'),('cream_a','C9BD9B','matte'),('cream_b','BEB08C','matte'),('paint_blue_pale','7E97A3','gloss'),('paint_olive','6D7357','gloss'),('trim_green','2E4A3C','gloss'),('trim_dark','2A2E31','gloss'),
 ('terr_a','A7A296','gloss'),('terr_b','979286','gloss'),('terr_c','B3AEA1','gloss'),('terr_dark','4E5552','gloss'),('board_a','C6C1B2','matte'),('board_b','B5AF9E','matte'),('board_wet','8A7450','matte'),('void','050607','matte'),('conc_a','7F858B','matte'),('conc_b','8A9095','matte'),('conc_c','6E747A','matte'),
 ('paint_line_yellow','C79A2C','matte'),('paint_line_red','A03A2C','matte'),('paint_line_blue','3C6488','matte'),('sheet_lift','8E979B','metal'),('flesh_a','8E3A3C','gloss'),('flesh_b','B4615A','gloss'),('flesh_dark','2A1416','gloss'),('zinc_duct','8B9296','metal'),('paint_door','4C6656','gloss'),('terr_stain','6F6858','gloss'),('conc_cream_wet','8C7A56','matte'),('board_ring','4E3F2A','matte'),('board_old','75644A','matte'),('conc_cream_a','C9BD9B','matte'),('conc_cream_b','BEB08C','matte'),('conc_wet','55565A','matte')): mat(n,h,k)
rnd=random.Random(4)
LOOK={'corridor':('tile_mint',1.30,('conc_cream_a','conc_cream_b'),('terr_a','terr_b','terr_c'),'board'),'office':('paint_olive',1.05,('conc_cream_a','conc_cream_b'),('terr_dark','terr_dark','terr_b'),'board'),'lab':('tile_white',1.95,('conc_cream_a','conc_cream_a'),('terr_a','terr_c','terr_b'),'board'),
 'ward':('paint_blue_pale',1.25,('conc_cream_a','conc_cream_b'),('terr_c','terr_a','terr_a'),'board'),'plant':('conc_c',1.1,('conc_a','conc_b'),('concrete','concrete_dark','concrete'),'conc'),'contain':('tile_grey',1.6,('conc_a','conc_b'),('concrete_dark','concrete','concrete_dark'),'conc'),'lift':('sheet_lift',1.0,('sheet_lift','sheet_lift'),('steel_dark','steel_dark','steel_dark'),'steel')}
def y_(z): return -z
def room_at(x,z):
    for r in P['rooms']:
        if r['x0']-.02<=x<=r['x1']+.02 and r['z0']-.02<=z<=r['z1']+.02: return r
def _wear(p,n,s,c):
    """Eleven years without a cleaner: dirt in the corners and along the walls, a trodden way in the middle, brown water in the ceiling."""
    x,z=p.x,-p.y; r=room_at(x,z)
    if not r: return None
    v=.5+.5*nz(x*1.3,z*1.3,p.z*1.3)
    if n.z>.8 and p.z<.02:
        d=sorted((x-r['x0'],r['x1']-x,z-r['z0'],r['z1']-z)); k=.60*math.exp(-max(0,d[0])/.20)*(.55+.8*v)+.25*math.exp(-max(0,d[1])/.35)*math.exp(-max(0,d[0])/.35)+.55*max(0,nz(x*.6,z*.6,2.)-.02); return lerp(c,(.075,.062,.045),max(0,min(.85,k)))
    if n.z<-.8 and p.z>r['h']-.05: return lerp(c,(c[0]*.52,c[1]*.36,c[2]*.18),max(0,min(.8,(nz(x*.42,z*.42,7.)-.10)*2.2)))
    if abs(n.z)<.3:
        k=0
        if p.z<.46: k=.62*(1-p.z/.46)*(.45+.9*v)
        elif p.z>r['h']-.40: k=.42*(1-(r['h']-p.z)/.40)*(.3+v)
        k+=.35*max(0,nz(x*.7,z*.7,p.z*.5+4.)-.12); return lerp(c,(.085,.066,.042),max(0,min(.8,k)))
aged(_wear)
def split(g,x0,x1,z0,z1,r,m):   # floor pieces beside a wall are cut once more, so that the dirt line can stay narrow
    xs=[x0]+[e for e in(r['x0']+.20,r['x1']-.20) if x0+.05<e<x1-.05]+[x1]; zs=[z0]+[e for e in(r['z0']+.20,r['z1']-.20) if z0+.05<e<z1-.05]+[z1]
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]): face(g,[(a,y_(c),0),(b,y_(c),0),(b,y_(d),0),(a,y_(d),0)],m,(0,0,1))
def face(g,ps,m,inn):
    a,b,c=[Vector(p) for p in ps[:3]]; n=(b-a).cross(c-a); g.add(ps if n.dot(Vector(inn))>0 else ps[::-1],[tuple(range(len(ps)))],m)
def cutlist(a,b,step,extra):
    return spans(a,b,step,*[e for e in extra if a<e<b])
WALLS=[]   # room, side, axis position, from, to, inward
for r in P['rooms']:
    WALLS+= [(r,'n','x',r['z0'],r['x0'],r['x1'],(0,-1,0)),(r,'s','x',r['z1'],r['x0'],r['x1'],(0,1,0)),(r,'w','z',r['x0'],r['z0'],r['z1'],(1,0,0)),(r,'e','z',r['x1'],r['z0'],r['z1'],(-1,0,0))]
def holes(r,side,ax,pos,a,b):
    H=[]
    for d in P['doors']:
        if d['axis']==ax and abs(d['z' if ax=='x' else 'x']-pos)<T*.75: c=d['x' if ax=='x' else 'z']; H.append((c-d['w']/2,c+d['w']/2,0,d['h'],'door',d))
    for d in P['windows']:
        if d['axis']==ax and abs(d['z' if ax=='x' else 'x']-pos)<T*.75: c=d['x' if ax=='x' else 'z']; H.append((c-d['w']/2,c+d['w']/2,d['y0'],d['y1'],'window',d))
    H=[h for h in H if h[0]>a-.05 and h[1]<b+.05]
    if r['id']=='hall' and side=='n': H.append((-1.5,1.5,0,2.7,'open',None))
    if r['id']=='cross' and side=='s': H.append((-1.5,1.5,0,2.7,'open',None))
    return H
def pt(ax,pos,inn,u,v,w=0.):   # a point on the wall, w metres into the room
    x,z=(u,pos) if ax=='x' else (pos,u); return (x+inn[0]*w,y_(z)+inn[1]*w,v)
def slab(g,ax,pos,inn,u0,u1,v0,v1,w0,w1,m,b=0,cut=0,skip=''):
    a=Vector(pt(ax,pos,inn,u0,v0,w0)); c=Vector(pt(ax,pos,inn,u1,v1,w1)); g.box(tuple(abs(k) for k in (c-a)),tuple((a+c)/2),m,b=b,cut=cut,skip=skip)
def blob(g,c,r,m,n=7,sq=(1,1,1),sd=0.):
    V=[]; F=[]; k=5
    for i in range(k+1):
        th=math.pi*i/k
        for j in range(n):
            ph=2*math.pi*j/n+i*.4; q=r*(1+.35*nz(i*1.7+sd,j*1.3+sd,sd)); V.append((c[0]+q*math.sin(th)*math.cos(ph)*sq[0],c[1]+q*math.sin(th)*math.sin(ph)*sq[1],c[2]+q*math.cos(th)*sq[2]))
    for i in range(k):
        for j in range(n): F.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    g.add(V,F,m,True)
def growth(g,at,inn,size,sd):
    """A patch of mold on a wall or floor: red heads on black threads, thicker in the middle. inn: the way it grows."""
    q=random.Random(sd); n=Vector(inn).normalized(); t=n.cross(Vector((0,0,1))) if abs(n.z)<.9 else Vector((1,0,0)); t.normalize(); s=n.cross(t); at=Vector(at)
    for i in range(int(26*size)+8):
        a=q.random()*6.283; d=size*q.random()**.7; c=at+t*math.cos(a)*d+s*math.sin(a)*d*.8; L=(.03+.13*q.random())*(1.15-d/size)*(1+size*.5); r=.012+.05*q.random()*(1.1-d/size)*(.6+size*.5)
        tip=c+n*L+Vector((0,0,-.25*L)); g.pipe([c,c+n*L*.6,tip],.0035+.05*r,'flesh_dark',4,cap=False,r2=.003,smooth=False); blob(g,tip,r,'flesh_a' if q.random()<.6 else 'flesh_b',6,(1,1,1.3),sd+i)
    for i in range(int(9*size)+4):
        a=q.random()*6.283; L=size*(.8+.9*q.random()); p=[at]; d=t*math.cos(a)+s*math.sin(a); side=n.cross(d)
        for k in range(1,6): p.append(at+d*L*k/5+side*math.sin(k*1.3+i)*.06*size+n*.006)
        g.pipe(p,.009,'flesh_dark',4,cap=False,r2=.002,smooth=False)
OBJ={}; WHOLE=[]
for r in P['rooms']:
    g=G(); OBJ[r['id']]=g; low,hl,ups,fl,ce=LOOK[r['look']]; x0,x1,z0,z1,h=r['x0'],r['x1'],r['z0'],r['z1'],r['h']; A=(x1-x0)*(z1-z0)
    # floor
    S=.6 if r['look'] not in('plant','contain') else 1.0; xs=cutlist(x0,x1,S,()); zs=cutlist(z0,z1,S,())
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            k=rnd.random(); m=fl[0] if k<.62 else fl[1] if k<.86 else fl[2]
            if r['look']=='office': m='terr_dark' if (i+j)%2 else 'terr_b'
            split(g,xs[i],xs[i+1],zs[j],zs[j+1],r,m)
    # ceiling: boards in a grid, some gone; or concrete with beams
    if ce=='board':
        xs=cutlist(x0,x1,.6,()); zs=cutlist(z0,z1,.6,()); gone=set()
        for i in range(len(xs)-1):
            for j in range(len(zs)-1):
                k=rnd.random(); q=[(xs[i],y_(zs[j]),h),(xs[i+1],y_(zs[j]),h),(xs[i+1],y_(zs[j+1]),h),(xs[i],y_(zs[j+1]),h)]
                near=any(abs(xs[i]+.3-a)<1.0 and abs(zs[j]+.3-b)<1.0 for a,b in gone); lost=k<.035 or (near and k<.30)
                if lost:
                    gone.add((xs[i]+.3,zs[j]+.3)); u=.42
                    for a,b,inn in ((0,1,(0,-1,0)),(1,2,(-1,0,0)),(2,3,(0,1,0)),(3,0,(1,0,0))):
                        c=Vector(((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2,h)); m_=(Vector(q[a])+Vector(q[b]))/2; face(g,[q[a],q[b],(*q[b][:2],h+u),(*q[a][:2],h+u)],'void',tuple(c-m_))
                    face(g,[(a,b,h+u) for a,b,_ in q],'void',(0,0,-1)); g.pipe([(q[0][0],(q[0][1]+q[2][1])/2,h+.2),(q[1][0],(q[0][1]+q[2][1])/2,h+.2)],.05,'zinc_duct',6,cap=False)
                    if rnd.random()<.42:   # a board on the floor, or hanging by one edge
                        a=rnd.random()*6.28; fx,fy=(q[0][0]+q[2][0])/2+rnd.uniform(-.3,.3),(q[0][1]+q[2][1])/2+rnd.uniform(-.3,.3)
                        if x0+.5<fx<x1-.5 and z0+.5<-fy<z1-.5: g.box((.56,.42,.018),(fx,fy,.03),'board_b',rot=(rnd.uniform(-.05,.05),.04,a))
                    if rnd.random()<.6:   # loose cables
                        cx,cy=(q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2; L=rnd.uniform(.25,.7); g.pipe([(cx,cy,h+.35),(cx+.05,cy+.03,h-.1),(cx+.02,cy-.04,h-L)],.008,'rubber',4); g.pipe([(cx-.1,cy,h+.35),(cx-.12,cy+.05,h-.05),(cx-.05,cy+.02,h-L*.6)],.006,'paint_red',4)
                else: face(g,q,'board_wet' if (near and k<.6) or k>.97 else 'board_a' if k<.7 else 'board_b',(0,0,-1)); WHOLE.append((r['id'],xs[i],xs[i+1],zs[j],zs[j+1],h,near)) if not lost else None
        for v in xs: g.box((.024,z1-z0,.006),(v,y_((z0+z1)/2),h-.002),'cream_b',cut=2.4,skip='-x+x-y+y+z')
        for v in zs: g.box((x1-x0,.024,.006),((x0+x1)/2,y_(v),h-.002),'cream_b',cut=2.4,skip='-x+x-y+y+z')
    else:
        xs=cutlist(x0,x1,1.0,()); zs=cutlist(z0,z1,1.0,())
        for i in range(len(xs)-1):
            for j in range(len(zs)-1): face(g,[(xs[i],y_(zs[j]),h),(xs[i+1],y_(zs[j]),h),(xs[i+1],y_(zs[j+1]),h),(xs[i],y_(zs[j+1]),h)],'steel' if ce=='steel' else ('conc_a','conc_b','conc_c')[rnd.randrange(3)],(0,0,-1))
        if r['look']=='contain':
            for z in (z0+2.4,z0+5.2,z0+8.0,z0+10.8): g.box((x1-x0,.34,.30),((x0+x1)/2,y_(z),h-.15),'conc_c',b=.02,cut=1.0,skip='-x+x+z')
    # walls
    for (rr,side,ax,pos,a,b,inn) in WALLS:
        if rr is not r: continue
        H=holes(r,side,ax,pos,a,b); us=cutlist(a,b,.75,[e for q in H for e in q[:2]]); vs=sorted({0,.12,.44,h-.38,hl,h,*[e for q in H for e in q[2:4] if e<h]}); vs=spans(0,h,.8,*vs); shade=[rnd.random() for _ in us]
        for i in range(len(us)-1):
            for j in range(len(vs)-1):
                uc,vc=(us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2
                if any(q[0]<uc<q[1] and q[2]<vc<q[3] for q in H): continue
                m=low if vc<hl else ups[shade[i]<.35]; face(g,[pt(ax,pos,inn,us[i],vs[j]),pt(ax,pos,inn,us[i+1],vs[j]),pt(ax,pos,inn,us[i+1],vs[j+1]),pt(ax,pos,inn,us[i],vs[j+1])],m,inn)
        free=[]; c=a
        for q in sorted(q for q in H if q[2]<.1): free.append((c,q[0])); c=q[1]
        free.append((c,b)); free=[f for f in free if f[1]-f[0]>.05]
        if r['look']!='lift':
            for f in free: slab(g,ax,pos,inn,*f,0,.12,0,.018,'trim_green' if r['look'] in('corridor','lab','ward') else 'trim_dark',cut=1.2)
            c=a
            for q in sorted(q for q in H if q[3]>hl>q[2] or q[4]=='open'): 
                if q[0]-c>.05: slab(g,ax,pos,inn,c,q[0],hl-.018,hl+.018,0,.012,'trim_green' if r['look'] in('corridor','lab','ward') else 'trim_dark',cut=1.5)
                c=q[1]
            if b-c>.05: slab(g,ax,pos,inn,c,b,hl-.018,hl+.018,0,.012,'trim_green' if r['look'] in('corridor','lab','ward') else 'trim_dark',cut=1.5)
        else:
            for u in (a+.02,b-.02): slab(g,ax,pos,inn,u-.02,u+.02,0,h,0,.03,'steel_dark')
            if side!='s' or r['id']!='shaft': slab(g,ax,pos,inn,a+.1,b-.1,.92,.98,.03,.07,'steel',b=.01) if not H else None
# door frames, window frames, glass
FR=.075
for d in P['doors']:
    ax=d['axis']; x,z,w,h=d['x'],d['z'],d['w'],d['h']; own='hall' if x in(-1.6,1.6) else 'cross' if abs(z+30.1)<.01 else 'sleep' if d['id']=='sleep_b' else 'hall' if d['id']=='lift' else 'contain'; g=OBJ[own]
    big=d['id'] in('sealed','lift','shaft'); m='steel_dark' if big else 'paint_door'; D=T+.07
    def B(sz,at,mm=m,**k):   # sz (along, through, up), at (along, through, up) from the door centre
        if ax=='x': g.box(sz,(x+at[0],y_(z)+at[1],at[2]),mm,**k)
        else: g.box((sz[1],sz[0],sz[2]),(x+at[1],y_(z)+at[0],at[2]),mm,**k)
    for s in(-1,1): B((FR,D,h+FR),(s*(w/2+FR/2-.02),0,(h+FR)/2),b=.008,cut=1.1)
    B((w+2*FR-.04,D,FR),(0,0,h+FR/2-.0),b=.008,cut=1.0); B((w,T+.02,.012),(0,0,.004),'steel',cut=.7,skip='-z')
    for s in(-1,1): B((.012,T*.5,h),(s*(w/2-.026),0,h/2),'trim_dark')
def sign(g,ax,x,z,inn,h,word,m='trim_dark',tm='cream_a',size=.11):
    W=.62*len(word)*size+.18; pos=z if ax=='x' else x; u=x if ax=='x' else z; slab(g,ax,pos,inn,u-W/2,u+W/2,h-.10,h+.10,.0,.02,m,b=.004)
    a=0 if inn[1]<0 else math.pi if inn[1]>0 else math.pi/2 if inn[0]>0 else -math.pi/2; [screw(g,pt(ax,pos,inn,u+k*(W/2-.025),h,.020),inn,.006,'steel') for k in(-1,1)]; g.text(word,size,pt(ax,pos,inn,u,h,.0215),tm,rot=(math.pi/2,0,a),depth=0,bold=.012,res=2)
gh,gc=OBJ['hall'],OBJ['cross']; W_,E_,N_,S_=(1,0,0),(-1,0,0),(0,-1,0),(0,1,0)
# the rooms along the hall have plates next to their doors (props_c, door_plates): over the doors run pipes
sign(gc,'x',-8,-30,S_,2.36,'DR. A. VORNE'); sign(gc,'x',8,-30,S_,2.36,'COLD STORE','paint_line_blue'); sign(gc,'x',0,-30,S_,2.45,'CONTAINMENT','paint_line_red'); sign(gc,'x',10.6,-27,N_,2.36,'SLEEP LABORATORY','paint_line_blue'); sign(OBJ['contain'],'x',0,-44,S_,2.42,'SERVICE LIFT','paint_line_yellow','ink')
gh.text('LEVEL 1',.30,pt('z',1.5,E_,-3.2,1.95,.003),'trim_green',rot=(math.pi/2,0,-math.pi/2),depth=0,bold=.02,res=2); gh.text('LABORATORIES',.13,pt('z',1.5,E_,-3.2,1.68,.003),'trim_green',rot=(math.pi/2,0,-math.pi/2),depth=0,bold=.015,res=2)
# painted lines on the floor show the way, as in hospitals: yellow to the power room, blue to the sleep laboratory, red to containment
def line(g,pts,m):
    for (a,b),(c,d) in zip(pts,pts[1:]):
        L=math.hypot(c-a,d-b); n=max(1,int(L/.55)); w=.035; hx,hz=(w,0) if abs(c-a)<.01 else (0,w)
        for i in range(n):
            if rnd.random()<.07: continue
            p,q=i/n,(i+1)/n; u0,v0,u1,v1=a+(c-a)*p,b+(d-b)*p,a+(c-a)*q,b+(d-b)*q; face(g,[(u0-hx,y_(v0-hz),.0035),(u0+hx,y_(v0+hz),.0035),(u1+hx,y_(v1+hz),.0035),(u1-hx,y_(v1-hz),.0035)],m,(0,0,1))
line(gh,[(1.02,-.6),(1.02,-11),(1.5,-11)],'paint_line_yellow'); line(gh,[(.88,-.6),(.88,-16.2),(1.5,-16.2)],'paint_line_blue'); line(gh,[(.74,-.6),(.74,-27)],'paint_line_red'); line(gc,[(.74,-27),(.74,-28.4),(0,-28.4),(0,-30)],'paint_line_red'); line(OBJ['contain'],[(0,-30.3),(0,-44)],'paint_line_yellow')
for w in P['windows']:
    g=OBJ['hall']; x,z,hw,a,b=w['x'],w['z'],w['w']/2,w['y0'],w['y1']; q=random.Random(w['id']); D=T+.05
    for v in(a-.02,b+.02): g.box((D,2*hw+.1,.05),(x,y_(z),v),'paint_door',b=.006,cut=.8)
    for s in(-1,0,1): g.box((D if s else .06,.05,b-a),(x,y_(z)+s*(hw+.005),(a+b)/2),'paint_door',b=.006,cut=.6)
    g.box((D+.16,2*hw+.14,.022),(x,y_(z),a+.01),'steel',b=.004,cut=.8)
    for k,(p0,p1) in enumerate(((-hw+.03,-.03),(.03,hw-.03))):
        broken=w['broken']==2 or (w['broken']==1 and k==0)
        if not broken: g.box((.006,p1-p0,b-a-.05),(x,y_(z)+(p0+p1)/2,(a+b)/2),'glass'); continue
        edge=[]; n=9
        for i in range(n): edge.append((p0+(p1-p0)*i/n,a+.025,0,1))
        for i in range(n-3): edge.append((p1,a+.025+(b-a-.05)*i/(n-3),-1,0))
        for i in range(n): edge.append((p1-(p1-p0)*i/n,b-.025,0,-1))
        for i in range(n-3): edge.append((p0,b-.025-(b-a-.05)*i/(n-3),1,0))
        ip=[]
        for (u,v,nu,nv) in edge: L=q.choice((.02,.05,.10,.16,.26))*(1.0 if nv!=1 else .8); cu,cv=(p0+p1)/2,(a+b)/2; dx,dy=cu-u,cv-v; l=math.hypot(dx,dy); ip.append((u+dx/l*L,v+dy/l*L))
        for i in range(len(edge)):
            j=(i+1)%len(edge); m_=((edge[i][0]+edge[j][0])/2,(edge[i][1]+edge[j][1])/2); V=[(x,y_(z)+edge[i][0],edge[i][1]),(x,y_(z)+edge[j][0],edge[j][1]),(x,y_(z)+ip[j][0],ip[j][1]),(x,y_(z)+ip[i][0],ip[i][1])]; g.add(V+[(p[0]+.004,p[1],p[2]) for p in V],[(0,1,2,3),(7,6,5,4)],'glass')
        for i in range(46):   # pieces on the floor, both sides
            s=q.choice((-1,-1,1)); px=x+s*(.14+.8*q.random()**1.6); py=y_(z)+q.uniform(p0-.1,p1+.1); r_=.012+.05*q.random()**2; a0=q.random()*6.28; g.add([(px+r_*math.cos(a0+k*2.1)*(1+.6*(k==1)),py+r_*math.sin(a0+k*2.1),.006+.004*(k==0)) for k in range(3)],[(0,1,2)],'glass')
# pipes, cable tray, duct, conduits in the corridors
def run_(g,x,z0,z1,h,r,m,sag=0):
    n=max(2,int(abs(z1-z0)/3)); g.pipe([(x,y_(z0+(z1-z0)*i/n),h) for i in range(n+1)],r,m,8)
    for i in range(n):
        z=z0+(z1-z0)*(i+.5)/n; g.lathe([(r+.012,-.03),(r+.012,.03)],(x,y_(z),h),'steel_dark',8,'Y',cap=(1,1)); g.box((.02,.02,2.7-h),(x,y_(z),h+(2.7-h)/2),'steel_dark')
run_(gh,-1.28,-.1,-26.9,2.50,.065,'paint_grey'); run_(gh,-1.10,-.1,-26.9,2.55,.035,'paint_red'); run_(gh,-1.40,-.1,-26.9,2.33,.025,'brass')
for s in(-1,1): gh.box((.018,26.8,.07),(1.18+s*.16,13.45,2.47),'steel',cut=1.6)
for i in range(54): gh.box((.32,.022,.012),(1.18,.4+i*.5,2.445),'steel')
for k,(m,r) in enumerate((('rubber',.02),('rubber',.016),('paint_blue',.012),('rubber',.018),('paint_grey',.014))): gh.pipe([(1.06+k*.055+.012*math.sin(i*1.7+k),i*1.34+.05,2.475+.006*math.sin(i*2.3+k)) for i in range(21)],r,m,5)
for s,zz in ((1,(-12.6,12.6)),): 
    n=9; gc.pipe([(zz[0]+(zz[1]-zz[0])*i/n,y_(-27.25),2.5) for i in range(n+1)],.075,'zinc_duct',8); gc.pipe([(zz[0]+(zz[1]-zz[0])*i/n,y_(-27.46),2.55) for i in range(n+1)],.03,'paint_red',6)
    for i in range(9): gc.box((.05,.3,.02),(-11.2+i*2.8,y_(-27.3),2.41),'steel_dark')
# prep lab: a big round air duct under the ceiling, as in old teaching laboratories
gp=OBJ['prep']; dz=-14.6; gp.pipe([(-12.6+i*1.1,y_(dz),2.62) for i in range(10)],.20,'zinc_duct',14)
for i in range(9): gp.lathe([(.215,-.02),(.215,.02)],(-12.1+i*1.1,y_(dz),2.62),'zinc_duct',14,'X',cap=(1,1)); 
for i in range(3): X=-11+i*3.1; gp.pipe([(X,y_(dz),2.62),(X,y_(dz),2.2)],.12,'zinc_duct',10,cap=False); gp.lathe([(.12,0),(.30,-.16)],(X,y_(dz),2.22),'zinc_duct',12); gp.lathe([(.298,-.16),(.118,0)],(X,y_(dz),2.222),'trim_dark',12)
# conduits and boxes on the walls
for (g,ax,pos,inn,u,h0,h1) in ((gh,'z',1.5,E_,-7.2,1.45,2.45),(gh,'z',1.5,E_,-9.6,1.45,2.45),(gh,'z',-1.5,W_,-8.0,1.45,2.3),(gh,'z',-1.5,W_,-21.5,1.45,2.3),(gc,'x',-30,S_,-4.2,1.45,2.6),(gc,'x',-30,S_,4.2,1.45,2.6),(gc,'x',-27,N_,-6,1.45,2.4)):
    g.pipe([pt(ax,pos,inn,u,h0,.02),pt(ax,pos,inn,u,h1,.02)],.013,'steel',5); slab(g,ax,pos,inn,u-.06,u+.06,h0-.18,h0,.0,.055,'paint_grey',b=.006); slab(g,ax,pos,inn,u-.018,u+.018,h0-.12,h0-.06,.055,.075,'plastic_black')
# notice boards with papers, an extinguisher, a stretcher rail
def board(g,ax,pos,inn,u,sd,w=1.3):
    q=random.Random(sd); slab(g,ax,pos,inn,u-w/2,u+w/2,1.35,2.1,0,.02,'wood_dark',b=.004); slab(g,ax,pos,inn,u-w/2+.03,u+w/2-.03,1.38,2.07,.02,.024,'fabric_dark')
    ex=Vector((0,0,1)).cross(Vector(inn)); sg=1 if (ex.x if ax=='x' else -ex.y)>0 else -1; N_=NOTES[sd]
    for i,(du,dv,w_,h_,m,a,T_) in enumerate(N_):
        du*=w/1.3; c_,s_=math.cos(a),math.sin(a); S_=Sheet(g,pt(ax,pos,inn,u+sg*du,1.725+dv,.0255+.0014*i),ex*c_+Vector((0,0,s_)),Vector((0,0,c_))-ex*s_,w_,h_,corner(w_,h_,q.choice((-1,1)),-1,w_*.35,.014),sd*10+i,.6); S_.body(m,3,3); v=h_/2-.012
        for t,k,sz in T_:
            v-=sz*(1.0 if k=='h' else 1.25); f=min(sz,w_*.88/(max(len(l) for l in t.split('\n'))*(.62 if k=='h' else .84 if k=='t' else .74)))
            if k=='h': S_.type(t,0,v,f,'ink',mono=False,align='C',bold=.19,wob=0)
            elif k=='t': S_.type(t,-w_*.44,v,f,'ink'); v-=1.75*f*t.count('\n')
            else: S_.hand(t,-w_*.44,v,f,'ink_red' if k=='r' else 'ink_blue'); v-=1.6*f*t.count('\n')
            v-=sz*.55
        p=S_.P(0,h_/2-.010,.003); blot(g,p,inn,.006,('card_red','card_blue','sticker_yellow_paint','card_green')[(i+sd)%4],8,i,1.,.001)
NOTES={1:((-.42,.13,.21,.29,'paper_white',.02,(('LIFT TIMES','h',.020),('DOWN  06:00  14:00\nUP    22:00\nTHE LAST LIFT DOES\nNOT WAIT FOR YOU.','t',.0085),('it did not wait','r',.013))),(-.12,.05,.21,.30,'paper_old',-.03,(('NIGHT STAFF','h',.020),('COUNT THE CHAIRS IN\nEVERY ROOM. WRITE THE\nNUMBER DOWN. IF IT IS\nWRONG, DO NOT SIT.','t',.0085))),(.17,.17,.16,.12,'paper_yellow',.05,(('who took\nmy lamp? L.P.','b',.016),)),(.20,-.12,.21,.28,'paper_white',.03,(('QUIET','h',.030),('PEOPLE SLEEP BEHIND\nTHE BLUE DOORS.','t',.0085))),(.47,.04,.21,.30,'paper_green',-.02,(('CANTEEN','h',.022),('MON  SOUP\nTUE  FISH\nWED  SOUP\nTHU  STATION CLOSES','t',.0095)))),
 2:((-.44,.05,.21,.30,'paper_white',.03,(('RED MOLD','h',.022),('DO NOT TOUCH.\nDO NOT BREATHE NEAR IT.\nKEEP A LAMP ON IT.\nCALL THE PREP ROOM.','t',.0085),('no one answers','r',.013))),(-.15,-.06,.20,.28,'paper_pink',-.04,(('LOST','h',.030),('one voice.\nmine. if you hear\nit, do not follow.','b',.012))),(.14,.12,.21,.29,'paper_white',.02,(('LAMP ROUND','h',.020),('HALL 1    OAKES\nHALL 2    PENN\nCROSS     HARLAN\nCELL      NOBODY','t',.0090))),(.44,-.03,.21,.30,'paper_old',-.02,(('SAFETY','h',.024),('LIGHT IS SAFE.\nTHE DARK IS NOT EMPTY.\nWALK. NEVER RUN.','t',.0088)))),
 3:((-.40,.06,.21,.30,'paper_white',-.03,(('VISITORS','h',.022),('NO VISITORS BELOW\nLEVEL 2 SINCE\n1 OCTOBER 1987.','t',.0090))),(-.08,.02,.21,.29,'paper_blue',.03,(('SUBJECT 7','h',.022),('PLEASE KNOCK.\nSHE IS NINE YEARS OLD.\nSHE LIKES THE LAMP ON.','t',.0088),('and stories  T.','b',.013))),(.28,-.04,.24,.18,'paper_yellow',.04,(('it copies the last\nthing you say','r',.017),)))}
board(gh,'z',1.5,E_,-6.0,1); board(gh,'z',-1.5,W_,-23.6,2); board(gc,'x',-30,S_,-10.6,3,1.1)
def ext(g,x,z,wx):
    g.lathe([(.0,.0),(.075,.01),(.078,.05),(.078,.46),(.06,.52),(.025,.55),(.025,.60)],(x,y_(z),.95),'paint_red',12); g.box((.05,.10,.05),(x,y_(z),1.58),'plastic_black'); g.pipe([(x,y_(z)-.04,1.56),(x-wx*.06,y_(z)-.11,1.45),(x-wx*.03,y_(z)-.10,1.1)],.011,'rubber',5); g.box((.02,.12,.3),(x+wx*.085,y_(z),1.25),'steel_dark')
ext(gh,1.40,-13.9,1); ext(gc,-12.6,-28.3,-1); ext(OBJ['contain'],4.9,-32,1)
# containment: hazard stripes round the door and on the edge of the cell place, ribs on the walls
g=OBJ['contain']
for i in range(17):
    u=-1.2+i*.15; m='paint_line_yellow' if i%2 else 'trim_dark'; face(g,[pt('x',-30.2,N_,u,2.34,.004),pt('x',-30.2,N_,u+.15,2.34,.004),pt('x',-30.2,N_,u+.07,2.52,.004),pt('x',-30.2,N_,u-.08,2.52,.004)],m,N_); face(gc,[pt('x',-30,S_,u,2.60,.004),pt('x',-30,S_,u+.15,2.60,.004),pt('x',-30,S_,u+.10,2.68,.004),pt('x',-30,S_,u-.05,2.68,.004)],m,S_)
for s,inn in((-5,W_),(5,E_)):
    for z in (-32.6,-35.4,-38.2,-41,-43.6): slab(g,'z',s,inn,z-.09,z+.09,0,3.6,0,.16,'steel_dark',b=.012,cut=.9)
g.pipe([(-4.7,y_(-30.3+-1.5*i),3.1) for i in range(10)],.11,'zinc_duct',9); g.pipe([(4.62,y_(-30.3+-1.5*i),3.0) for i in range(10)],.06,'paint_red',8)
# the molds have been here for eleven years
for gid,at,inn,s,sd in (('hall',(-1.5,-24.9,.0),W_,.42,2),('hall',(1.5,-13.95,2.2),E_,.22,3),('prep',(-12.7,-19.2,.5),W_,.75,4),('prep',(-6.4,-20,2.4),N_,.45,5),('prep',(-12.1,-19.6,.0),(0,0,1),.6,6),('sleep',(12.2,-15.9,.7),E_,.6,7),('sleep',(7.0,-15,2.3),S_,.35,8),('cross',(-12.7,-27.6,1.0),W_,.55,9),('cross',(12.7,-29.4,.3),E_,.65,10),('cross',(4.9,-30,2.1),S_,.4,11),('store',(12.7,-35.4,.8),E_,.8,12),('store',(11.8,-36,.2),N_,.6,13),('contain',(-5,-43.2,1.1),W_,.9,14),('contain',(-4.3,-44,.3),N_,.8,15),('contain',(5,-34.0,2.0),E_,.5,16),('contain',(-3.9,-31.2,.0),(0,0,1),.55,17),('power',(6.2,-12.6,2.0),E_,.3,18)): growth(OBJ[gid],(at[0],y_(at[1]),at[2]),inn,s,sd)
# loose papers
for gid,n in(('hall',16),('night',14),('prep',10),('sleep',10),('office',22),('cross',10)):
    r=R[gid]
    for i in range(n):
        x,z=rnd.uniform(r['x0']+.3,r['x1']-.3),rnd.uniform(r['z0']+.3,r['z1']-.3); a=rnd.random()*6.28; c,s=math.cos(a),math.sin(a); z_=.004+.0006*i; V=[(x+c*u-s*v,y_(z)+s*u+c*v,z_+.01*(k==2)*rnd.random()) for k,(u,v) in enumerate(((-.105,-.148),(.105,-.148),(.105,.148),(-.105,.148)))]; OBJ[gid].add(V,[(0,1,2,3)],'paper')
        if i%2==0: S_=flat(OBJ[gid],x,y_(z),z_,a); S_.l=.0032; S_.type(('NIGHT LOG','REPORT','SUBJECT 7','LAMPS')[i//2%4],-.085,.122,.0115,'ink',mono=False,bold=.17,wob=0)
        for k in range(5): e=.095-.045*k; q=[(-.08,e),(.08-.05*(k%2),e),(.08-.05*(k%2),e+.007),(-.08,e+.007)]; OBJ[gid].add([(x+c*u-s*v,y_(z)+s*u+c*v,z_+.0012) for u,v in q],[(0,1,2,3)],'ink')
# ---- what the years did: loose tiles, trolley scuffs, water, cracks, wheel marks. Own random numbers, so the rest of the floor stays as it is.
q=random.Random(77); FREE={}
def places(r,vmin,vmax,wd):   # a random free place on a wall of the room: (ax,pos,inn,u,v)
    for _ in range(40):
        rr,side,ax,pos,a,b,inn=q.choice([w for w in WALLS if w[0] is r]) if q.random()<.35 else max([w for w in WALLS if w[0] is r],key=lambda w:(w[5]-w[4])*q.random()); u=q.uniform(a+.2,b-.2-wd); v=q.uniform(vmin,vmax)
        if all(u+wd<h_[0]-.12 or u>h_[1]+.12 for h_ in holes(r,side,ax,pos,a,b)): return ax,pos,inn,u,v
def wquad(g,ax,pos,inn,ps,m,w): face(g,[pt(ax,pos,inn,u,v,w) for u,v in ps],m,inn)
for rid,n in(('hall',11),('prep',12),('cross',10),('contain',6)):
    r=R[rid]; g=OBJ[rid]; low,hl=LOOK[r['look']][:2]
    for _ in range(n):   # tiles that fell off: the 15 cm grid of the tile picture
        w=places(r,.15,hl-.7,.75)
        if not w: continue
        ax,pos,inn,u,v=w; i0,j0=round(u/.15),max(1,round(v/.15)); cells={(0,0)}
        while len(cells)<q.choice((2,4,5,7)): a,b=q.choice(sorted(cells)); cells.add(q.choice(((a+1,b),(a,b+1),(max(0,a-1),b),(a,max(0,b-1)))))
        for a,b in cells:
            U,V=(i0+a)*.15,(j0+b)*.15
            if V+.15>hl-.02: continue
            wquad(g,ax,pos,inn,[(U,V),(U+.15,V),(U+.15,V+.15),(U,V+.15)],'conc_wet',.0030); wquad(g,ax,pos,inn,[(U+.006,V+.004),(U+.146,V+.006),(U+.144,V+.138),(U+.005,V+.141)],('conc_a','conc_b')[(a+b)%2],.0045)
            if q.random()<.6:
                c=pt(ax,pos,inn,U+q.uniform(-.1,.25),0,q.uniform(.08,.42)); s=q.uniform(.03,.075); a0=q.random()*6.28; k_=q.choice((3,4)); g.add([(c[0]+s*math.cos(a0+6.283*k/k_)*q.uniform(.7,1.2),c[1]+s*math.sin(a0+6.283*k/k_)*q.uniform(.7,1.2),.006+.004*q.random()) for k in range(k_)],[tuple(range(k_))],low)
    for _ in range(n):   # tiles that were replaced from another box
        w=places(r,.15,hl-.4,.3)
        if w: ax,pos,inn,u,v=w; U,V=round(u/.15)*.15,max(1,round(v/.15))*.15; wquad(g,ax,pos,inn,[(U,V),(U+.15,V),(U+.15,V+.15),(U,V+.15)],{'tile_mint':'tile_white','tile_white':'tile_grey'}.get(low,'tile_mint'),.0026)
for rid,n in(('hall',46),('cross',34),('sleep',26),('prep',20),('night',12),('office',8),('store',12),('power',8),('contain',14),('lift',10),('shaft',8)):
    r=R[rid]; g=OBJ[rid]; low,hl=LOOK[r['look']][:2]; plaster=LOOK[r['look']][2][0].startswith('conc_cream')
    for _ in range(n):   # trolleys and beds hit the walls at their own heights
        w=places(r,0,1,.1)
        if not w: continue
        ax,pos,inn,u,_v=w; v=q.choice((.24,.81,.81,.90,.90,.55))+q.gauss(0,.018); L=q.uniform(.06,.55); a=q.uniform(-.02,.02); t=q.uniform(.004,.011); wquad(g,ax,pos,inn,[(u,v),(u+L,v+a),(u+L*.92,v+a+t),(u+L*.05,v+t*.7)],q.choice(('ink_shoe','trim_dark','trim_dark','conc_a')),.0034+.0004*q.random())
    for _ in range(n//3 if rid not in('lift','shaft') else 0):   # water that ran down from the ceiling
        w=places(r,0,1,.3)
        if not w: continue
        ax,pos,inn,u,_v=w; L=q.uniform(.35,r['h']-hl); b=q.uniform(.02,.07); T_=r['h']; rows=[(u+b*math.sin(k*1.7)*.25,b*(1-.75*k/5)*q.uniform(.7,1.2),T_-L*k/5) for k in range(6)]
        for (a0,b0,v0),(a1,b1,v1) in zip(rows,rows[1:]): wquad(g,ax,pos,inn,[(a0-b0,v0),(a0+b0,v0),(a1+b1,v1),(a1-b1,v1)],'conc_cream_wet' if plaster else 'conc_wet',.0030)
    for _ in range(n//5 if rid not in('lift','shaft') else 0):   # cracks in the upper wall
        w=places(r,hl+.15,r['h']-.15,.6)
        if not w: continue
        ax,pos,inn,u,v=w; a=q.choice((.5,2.6,.2,-.6)); pp=[(u,v)]
        for k in range(7): a+=q.uniform(-.7,.7); pp.append((pp[-1][0]+.11*math.cos(a),min(r['h']-.03,max(hl+.05,pp[-1][1]+.11*math.sin(a)))))
        for k,((a0,v0),(a1,v1)) in enumerate(zip(pp,pp[1:])): t=.0032*(1-k/8); wquad(g,ax,pos,inn,[(a0,v0-t),(a1,v1-t*.85),(a1,v1+t*.85),(a0,v0+t)],'trim_dark',.0032)
    k_=max(2,int((r['x1']-r['x0'])*(r['z1']-r['z0'])/9)) if rid not in('lift','shaft') else 1
    for _ in range(k_): x,z=q.uniform(r['x0']+.35,r['x1']-.35),q.uniform(r['z0']+.35,r['z1']-.35); blot(g,(x,y_(z),0),(0,0,1),q.uniform(.07,.30),'terr_stain' if LOOK[r['look']][3][0].startswith('terr') else 'conc_wet',13,int(q.random()*999),q.uniform(.5,1),.0024)
def wheels(g,pts,gap=.42):   # the bed with the stiff castor
    for s in(-1,1):
        P_=[]
        for i,(x,z) in enumerate(pts): a,b=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]; d=math.hypot(b[0]-a[0],b[1]-a[1]); nx,nz_=-(b[1]-a[1])/d,(b[0]-a[0])/d; P_.append(((x+nx*gap/2*s,z+nz_*gap/2*s),(nx,nz_)))
        for i,((p0,n0),(p1,n1)) in enumerate(zip(P_,P_[1:])):
            if q.random()<.22: continue
            t=q.uniform(.004,.009); face(g,[(p0[0]-n0[0]*t,y_(p0[1]-n0[1]*t),.0028),(p0[0]+n0[0]*t,y_(p0[1]+n0[1]*t),.0028),(p1[0]+n1[0]*t,y_(p1[1]+n1[1]*t),.0028),(p1[0]-n1[0]*t,y_(p1[1]-n1[1]*t),.0028)],'trim_dark',(0,0,1))
wheels(gh,[(.25+.22*math.sin(k*.45),-1.2-.62*k) for k in range(38)]); wheels(gh,[(-.55+.10*math.sin(k*.7+1),-15.5-.6*k) for k in range(18)]); wheels(gc,[(1.2+.6*k,-28.3+.25*math.sin(k*.5)) for k in range(17)]); wheels(OBJ['sleep'],[(10.6-.15*k*(k>6)*.2,-26.4+.55*k) for k in range(14)])
for (rid,a,b,c,d,h,near) in WHOLE:   # rings of old water in the boards that still hang
    if q.random()>(.34 if near else .055): continue
    e=q.uniform(.12,.24); x,z=q.uniform(a+e+.03,b-e-.03) if b-a>2*e+.07 else (a+b)/2,q.uniform(c+e+.03,d-e-.03) if d-c>2*e+.07 else (c+d)/2; e=min(e,(b-a)/2.4,(d-c)/2.4); sd=int(q.random()*999)
    for k,(f,m) in enumerate(((1.,'board_ring'),(.90,'board_old'),(.58,'board_ring'),(.50,'board_old'))): blot(OBJ[rid],(x,y_(z),h),(0,0,-1),e*f/1.15,m,11,sd,.85,.0030+.0012*k)
# buttons in the lifts
for gid,x,z in(('lift',1.2,.7),('shaft',1.3,-44.8)):
    g=OBJ[gid]; slab(g,'z',x,E_,z-.09,z+.09,1.0,1.42,0,.015,'steel',b=.004); [g.lathe([(.018,-.0),(.018,.012)],pt('z',x,E_,z,1.10+.09*k,.027),'cream_a',8,'X',cap=(1,1)) for k in range(4)]; S_=Sheet(g,pt('z',x,E_,z,1.21,.0156),(0,-1,0),(0,0,1),.18,.42); S_.l=.0006; [S_.type(t,-.080,-.115+.09*k,.0125,'ink',mono=False,bold=.17,wob=0) for k,t in enumerate(('STOP','DOWN','UP','BELL'))]; S_.type('6 PEOPLE',0,-.185,.0115,'ink_red',mono=False,align='C',bold=.16,wob=0); [screw(g,pt('z',x,E_,z+a*.078,1.21+b*.195,.015),E_,.005,'steel') for a in(-1,1) for b in(-1,1)]
tot=0
for k,g in OBJ.items(): tot+=g.tris(); g.obj('room_'+k)
print('MODEL tris',tot)
SHOTS=[('hall',(0,1.0,1.6),(.25,9,1.35)),('board',(-.35,6.0,1.7),(1.5,6.0,1.7)),('prep',(-2.2,18.9,1.65),(-9,13.5,1.1)),('sleep',(2.4,25.6,1.65),(9,18,1.2)),('cross',(-5.5,28.5,1.6),(-12,28.6,1.2)),('contain',(0,31,1.65),(-2.5,40,1.2)),('ceiling',(0,14,.7),(.2,18,2.7)),('office',(-7.2,30.9,1.65),(-11.5,34.5,1.0)),('wall',(.4,20.2,1.2),(-1.5,22.2,.8))]
finish('labs_shell',budget=98000,samples=24,ground=False,views=(),shots=[shot(n_,a,b,20) for n_,a,b in SHOTS])
