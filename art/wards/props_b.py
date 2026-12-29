"""The Wards, second part: Helen's room, the chapel, the treatment rooms, the big things along the walls.
References (looked at or read only, nothing copied; no brands): electroplexy machines of the 1950s to 70s and cast-iron radiators and pews on commons.wikimedia.org;
continuous baths with canvas covers: photographs of American state hospitals described by the National Library of Medicine; folding ward screens, linen hampers, iron cots: general knowledge of hospital catalogues 1930 to 1970."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from _wards import *
add_cols([('doll_skin_fabric','C9B296','matte'),('doll_hair_wool','4A3122','matte'),('doll_dress_fabric','6F8576','matte'),('doll_apron_fabric','CFC8B6','matte'),('doll_shoe_fabric','2C2826','matte'),('thread_ink','2A2522','matte'),('stuffing_wool','D8D0BC','matte'),('screen_cloth_fabric','A9BBAE','matte'),('hymn_red_leather','5E2420','gloss'),('hymn_blue_leather','2B3A4C','gloss'),('dry_flower_needle','8A7350','matte'),('case_leather','2A2725','gloss'),('panel_cream_ink','EDE4C8','gloss'),('rubber_red_plastic','7C3B30','matte'),('gauze_fabric','D9D4C4','matte'),('radiator_paint','C9C5B4','gloss'),('hamper_fabric','9FA08E','matte'),('gown_fabric','A8B6BC','matte'),('lid_card','D9D2BC','matte'),('neon_off_glass','7E3F28','gloss')])
fN=(0,-1,0)

# ---------------------------------------------------------------- Helen's room
def bed_child():
    """Iron cot 1.60 x 0.78 with a patchwork quilt, the sheet turned down, a name card with stars drawn on it."""
    g=new(.55,dust=.16); L,W=1.62,.78; hw,y0,y1=iron_bed(g,L,W,.92,.70,'cream_paint',bars=6,wheels=False); q=random.Random(8)
    dent=lambda x,y:-.020*math.exp(-(x/.15)**2-((y-.10)/.40)**2); T=mattress(g,hw,y0,y1,.42,lambda x,y:.525+dent(x,y),stripes=False); pillow(g,.0,y1-.20,.56,.32,.530,.11,dent=.035)
    # sheet at the head end, folded back over the quilt
    top=lambda x,y:.531+dent(x,y); yt=y1-.40
    def over(x,y,z0): d=abs(x)-hw; s=1 if x>0 else -1; return (x,y,top(x,y)+z0) if d<=0 else (s*(hw+.012+.036*min(1,d/.05)+.009*math.sin(y*17+s)*min(1,d/.05)+.02*d),y,top(hw,y)+z0-d)
    xs=[-hw-.20,-hw-.10,-hw-.03,-hw]+[-hw+2*hw*i/8 for i in range(1,8)]+[hw,hw+.03,hw+.10,hw+.20]
    g.strip([[over(x,y,z) for x in xs] for y,z in((yt-.15,.010),(yt-.148,.019),(yt-.07,.022),(yt+.01,.018),(yt+.06,.004),(yt+.20,.002))],'linen_white_fabric',True)
    # the quilt: 9 x 10 patches, each stuffed a little; the near corner (x > 0, foot) lies folded over
    M=('quilt_a_fabric','quilt_d_fabric','quilt_b_fabric','quilt_c_fabric','quilt_d_fabric','quilt_e_fabric'); D=.27; U=[-hw-D+(2*hw+2*D)*i/9 for i in range(10)]; ya,yb=y0-.02,yt-.02; V=[ya+(yb-ya)*j/9 for j in range(10)]
    def pt(u,v,h):
        x,y,z=over(u,v,.006+h); d=max(0,abs(u)-hw); return (x+(1 if u>0 else -1)*(h*.9 if d>0 else 0),y,z-(h*.9 if d>0 else 0)+.006*nz(u*7,v*7))
    for i in range(9):
        for j in range(9):
            m=M[(i*2+j*3+(i*j)%2+(1 if q.random()<.15 else 0))%6]; u0,u1,v0,v1=U[i],U[i+1],V[j],V[j+1]
            rows=[[pt(u0+(u1-u0)*a,v0+(v1-v0)*b,(.013*math.sin(math.pi*a)**.6*math.sin(math.pi*b)**.6 if 0<a<1 and 0<b<1 else 0)) for a in(0,.25,.5,.75,1)] for b in(0,.25,.5,.75,1)]; g.strip(rows,m,True)
            if (i+j)%4==0: c=V3(rows[2][2]); n=(V3(rows[2][3])-c).cross(V3(rows[3][2])-c).normalized(); [g.pipe([c+n*.001,c+n*.012+V3((.006*k,.004*k,-.004))],.0011,'cloth_red_fabric',3) for k in(-1,1)]
    for u in(-hw-D,hw+D): e=[pt(u,ya+(yb-ya)*k/14,0) for k in range(15)]; g.pipe(e,.006,'quilt_a_fabric',5)
    g.pipe([pt(U[0]+(U[-1]-U[0])*k/16,ya,0) for k in range(17)],.006,'quilt_a_fabric',5)
    aged(lambda p,n,su,c: lerp(c,[.30*c[0]+.55*c[1]+.15*c[2]+.02]*3,.34) if su==11 else None)   # washed a hundred times
    stain(.0,y0+.35,.14,.20,.5)
    # foot board: name card, scratched stars
    y=-L/2+.02; g.box((.26,.004,.12),(0,y-.018,.60),'cream_paint',b=.001); [g.pipe([(s*.10,y-.020,.655),(s*.10,y-.018,.695)],.0035,'steel_worn',5) for s in(-1,1)]; k=card(g,0,.60,y-.0202,.235,.095,'',None,'paper_old',seed=4); k.l=.0008; k.hand('Helen',-.10,-.004,.032,'wax_blue_ink',bold=.12,wob=.9,slant=.05); k.type('MARSH  AGE 9',-.10,-.034,.0085,'ink',mono=False,bold=.13)
    for u,v,r in((.055,.020,.012),(.085,-.010,.009),(.088,.030,.006)): k.ink([(u+r*math.cos(math.pi/2+a*4*math.pi/5),v+r*math.sin(math.pi/2+a*4*math.pi/5)) for a in range(6)],.0016,'wax_yellow_ink')
    marker('at_chart',(0,y-.03,.60)); col('col_a',(W+.04,L,.62),(0,0,.31)); done(g,'bed_child',9500,views=('front','left'),shots=[shot('foot',(.35,-1.7,1.15),(0,-.5,.58))])
def doll():
    """A cloth doll, 0.25 high as it sits (0.40 long): calico body, wool plaits, one button eye gone and only the thread left, mended knee."""
    g=new(.35,dust=.14,low=.03); sk='doll_skin_fabric'; q=random.Random(2)
    # legs forward, feet falling outwards; one knee is patched
    for s in(-1,1):
        P=[(s*.030,.0,.026),(s*.036,-.045,.031),(s*.043,-.085,.026),(s*.050,-.092,.027),(s*.056,-.150,.022)]; [g.pipe(p,.021,sk,9,r2=.018) for p in(P[:3],)]; g.pipe(P[2:],.0175,sk,9,r2=.0155); f=V3(P[-1]); g.pipe([f+V3((0,.020,.0)),f],.0185,'doll_apron_fabric',9); ball(g,f+V3((s*.007,-.014,.014)),.021,'doll_shoe_fabric',10,6,(.85,1.0,1.45)); g.pipe([f+V3((-s*.012,-.004,.017)),f+V3((0,-.010,.023)),f+V3((s*.014,-.004,.017))],.0022,'doll_shoe_fabric',4)
    g.quad((.034,-.074,.0475),(.050,-.076,.0475),(.049,-.060,.0500),(.035,-.058,.0500),'quilt_a_fabric')
    for k in range(5): g.pipe([(.033+.0038*k,-.077,.0482),(.034+.0038*k,-.072,.0490)],.0006,'thread_ink',3)
    ball(g,(0,.012,.075),.050,'doll_dress_fabric',12,7,(.92,.72,1.35),.10)
    # dress: skirt spread over the thighs
    rows=[]
    for t,(r,z) in enumerate(((.036,.116),(.046,.098),(.060,.074),(.078,.050),(.094,.020))):
        rows.append([((r*math.cos(a)*(1.02 if t<4 else 1.08)*(1+.05*math.sin(a*9)*(t>1)),.010+r*math.sin(a)*(1.10 if math.sin(a)<0 else .62)*(1+.05*math.sin(a*9+1)*(t>1)),max(.004,z+(.028*max(0,-math.sin(a))**1.5*(t-1)*.34*(.55+.45*abs(math.cos(a*1.0+0.))) if t>1 else 0)+.003*math.sin(a*9)*(t>2)))) for a in[2*math.pi*j/36 for j in range(36)]])
    g.strip(rows[::-1],'doll_dress_fabric',True,True); g.pipe([V3(p)+V3((0,0,.001)) for p in rows[-1]],.0022,'doll_apron_fabric',4,closed=True)
    # apron with an H stitched on it
    ap=[[(x*(.030+.012*t),.010-(.0505,.066,.086)[t]*1.0-.0035,(.100,.080,.0635)[t]+.0045-.004*abs(x)) for x in(-1,-.5,0,.5,1)] for t in range(3)]; g.strip(ap[::-1],'doll_apron_fabric',True); g.pipe([(.038*math.cos(a),.010+.030*math.sin(a)-.003,.113) for a in[2*math.pi*j/16 for j in range(16)]],.0035,'doll_apron_fabric',5,closed=True)
    H_=lambda x,z:(x,.010-.0505-.0045-(.105-z)*.72,z+.0025); [g.pipe([H_(*a),H_(*b)],.0011,'cloth_red_fabric',4) for a,b in(((-.008,.097),(-.008,.082)),((.008,.097),(.008,.082)),((-.008,.0895),(.008,.0895)))]
    # arms hang down, mitten hands
    for s in(-1,1): P=[(s*.034,.012,.130),(s*.052,.006,.108),(s*.066,-.010,.080),(s*.068,-.036,.056)]; g.pipe(P[:2],.0185,'doll_dress_fabric',9,r2=.021); g.pipe(P[1:],.0135,sk,8,r2=.0115); ball(g,V3(P[-1])+V3((0,-.009,-.006)),.0145,sk,8,5,(.9,1.15,.8))
    # head, leaning; hair of wool; face stitched with thread
    c=V3((.006,-.002,.196)); R=Euler((.16,.10,.10)).to_matrix(); hp=lambda x,y,z:c+R@V3((x,y,z)); g.pipe([(0,.006,.132),hp(0,.004,-.040)],.017,sk,9); ball(g,c,.050,sk,16,10,(.92,.88,1.06),.03,3,R); on=lambda x,z,l=.0012:hp(x,-(max(1e-6,1-(x/.046)**2-(z/.053)**2))**.5*.044-l,z)
    [g.pipe([on(-.018+.006*a*k,.006+.006*b*k,.001) for k in(-1,0,1)],.0010,'thread_ink',4) for a,b in((1,1),(1,-1))]; g.pipe([on(-.018,.004),on(-.019,-.006,.003),on(-.0165,-.016,.002)],.0007,'thread_ink',3)
    e=on(.018,.006,.001); d=(e-c).normalized(); ex,ey,_=basis(d); g.add([e+(ex*math.cos(a)+ey*math.sin(a))*.0082 for a in[k*.5236 for k in range(12)]]+[e+d*.0026+(ex*math.cos(a)+ey*math.sin(a))*.0072 for a in[k*.5236 for k in range(12)]],[(k,(k+1)%12,(k+1)%12+12,k+12) for k in range(12)]+[tuple(range(12,24))],'bakelite_ink'); [g.pipe([e+d*.0028+(ex*a+ey*b)*.0022,e+d*.0028-(ex*a+ey*b)*.0022],.0007,'doll_apron_fabric',3) for a,b in((1,1),(1,-1))]
    g.pipe([on(-.013,-.019),on(-.006,-.0235),on(.003,-.0240),on(.012,-.0195)],.0011,'cloth_red_fabric',4); [g.pipe([on(x,-.0265-.0),on(x+.0005,-.0195)],.0006,'thread_ink',3) for x in(-.009,-.003,.003,.009)]; [blot(g,on(s*.027,-.010,.0006),(on(s*.027,-.010)-c),.0075,'quilt_a_fabric',9,3+s,1.,.0006) for s in(-1,1)]
    for j in range(26):   # wool from the parting down over both sides
        t=j/25; y=-.040+.086*t; s=1 if j%2 else -1; z=.053*max(.0,1-(y/.050)**2)**.5; P=[hp(0,y*.93,z+.004)]+[hp(s*.0520*math.sin(a),y*(.95+.05*a),z*math.cos(a)+.0035+(-.002 if a>1.2 else 0)) for a in(.45,.9,1.35,1.75)]; g.pipe(P,.0044,'doll_hair_wool',5)
    ball(g,c+R@V3((0,.012,.004)),.0505,'doll_hair_wool',14,8,(.95,.80,1.05),.05,9,R)
    for s in(-1,1): P=[hp(s*.049,.012,-.010),hp(s*.060,.004,-.030)+V3((0,0,-.004)),V3((s*.062,-.012,.135)),V3((s*.057,-.026,.108))]; [g.pipe([p+V3((.004*math.cos(k*2.1+i*1.5),.004*math.sin(k*2.1+i*1.5),0)) for i,p in enumerate(P)],.0052,'doll_hair_wool',5,r2=.0044) for k in range(3)]; e=P[-1]; ball(g,e,.0072,'cloth_red_fabric',7,4,(1,1,.55)); [g.pipe([e,e+V3((.004*k,-.003,-.016))],.0032,'doll_hair_wool',4,r2=.001) for k in(-1,0,1)]
    ball(g,(-.052,.020,.122),.0085,'stuffing_wool',7,5,(1.2,1,.8),.4); done(g,'doll',5200,views=('front','face'),shots=[shot('head',(.10,-.36,.27),(0,0,.17))])

# ---------------------------------------------------------------- screen, linen
def ward_screen():
    """Folding ward screen: three frames of steel tube on small wheels, gathered cloth laced between two rods; one cloth is torn, all are brown at the hem."""
    g=new(.4,dust=.12); H=1.70; q=random.Random(5); A=((-.33,.0,math.radians(180+24)),(-.33,.0,0),(.33,.0,math.radians(-28)))
    PW=.66; ends=[]
    for i,(x0,y0,a) in enumerate(A):
        k=G(); w=.64; c,s_=math.cos(a),math.sin(a); X=lambda u,y,z:(x0+c*u-s_*y,y0+s_*u+c*y,z)
        k.pipe(fillet([(.015,0,.10),(.015,0,H),(w-.0,0,H),(w-.0,0,.10)],.07,5),.0115,'steel_worn' if 0 else 'cream_paint',8); k.pipe([(.015,0,.145),(w,0,.145)],.008,'cream_paint',7)
        for z in(H-.10,.215): k.pipe([(.015,0,z),(w,0,z)],.0045,'steel_worn',6)
        [chips(k,(u,-.0115,.3),(u,-.0115,1.5),(0,-1,0),(1,0,0),4,.016,.001,'rust_spot',i*3+int(u*9)) for u in(.015,w)]; [blot(k,(u,-.0112,z),(0,-1,0),.008,'rust_spot',7,i+int(z*9),1.6) for u in(.015,w) for z in(.20,.42,1.35)]
        # gathered cloth between the rods, front and back seen
        n=43; Z=[.190,.215,.235,.42,.68,.95,1.22,1.46,1.58,1.60,1.625]; rows=[]
        for z in Z:
            f=(z-.215)/1.385; amp=.006+.011*max(0,math.sin(math.pi*max(0,min(1,f))))**.5; gg=.5 if .21<z<.22 or 1.595<z<1.605 else 1
            rows.append([(.035+(w-.055)*u,amp*gg*math.sin(u*2*math.pi*(11+i)+.9*math.sin(f*2+i)+q.uniform(-.05,.05)),z+.004*math.sin(u*40)*(z<.2)) for u in[j/(n-1) for j in range(n)]])
        def cloth(R): k.strip(R,'screen_cloth_fabric',True); k.strip([[(x,y+.0012,z) for x,y,z in r][::-1] for r in R],'screen_cloth_fabric',True)
        if i!=2: cloth(rows)
        else:   # torn from top to bottom beside a seam: the two edges stand apart
            j0=17; op=[0,0,.006,.026,.040,.026,.009,0,0,0,0]; Lf=[[(x-o*math.exp(-(j0-j)*.9),y-o*.9*math.exp(-(j0-j)*.8),z) for j,(x,y,z) in enumerate(rw[:j0+1])] for rw,o in zip(rows,op)]; Rt=[[(x+o*.7*math.exp(-j*.9),y+o*.5*math.exp(-j*.8),z) for j,(x,y,z) in enumerate(rw[j0:])] for rw,o in zip(rows,op)]; cloth(Lf); cloth(Rt)
            [k.pipe([Lf[a][-1],V3(Lf[a][-1])+V3((.012,-.012,-.05-.02*(a%2)))],.0011,'screen_cloth_fabric',3) for a in(3,4,5)]
        M=Matrix.Translation((x0,y0,0))@Matrix.Rotation(a,4,'Z')@Matrix.Translation((.0,0,0)); put(g,k,M)
        for u in((w,) if i!=1 else (.015,w)): p=X(u,0,0); castor(g,p[0],p[1],.10,.032,q.uniform(-1.5,1.5),w=.018)
        [g.lathe([(.016,z-.02),(.016,z+.02)],(x0+ (0 if i!=1 else 0),y0,0),'steel_worn',8,cap=(1,1)) for z in(.35,1.35)]; col('col_'+'abc'[i],(abs(c)*w+.05,abs(s_)*w+.06,H),(*X(w/2,0,H/2),))
    # damp climbed the hems, hands made the edges grey
    aged(lambda p,n,s,c: lerp(c,(c[0]*.52,c[1]*.42,c[2]*.30),max(0,min(.85,1.25*max(0,1-(p.z-.17)/(.24+.16*nz(p.x*4,p.y*4+3)))+.20*nz(p.x*3,p.z*4)))) if s==11 else None)
    pl=G(); pl.box((.10,.0015,.045),(0,0,0),'brass'); card(pl,0,0,-.0009,.09,.036,'WARD 2',.013,None,'ink'); put(g,pl,turned((0,-.0125,H-.0),0)); done(g,'ward_screen',9500,views=('front','face'),shots=[shot('low',(.9,-1.3,1.0),(.45,0,.75))])
def linen_cart():
    """Linen hamper: canvas bag hung in a tube frame on castors, full of sheets and gowns that nobody washed."""
    g=new(.55,dust=.18); W,D,H=.92,.58,.86; m='steel_worn'; q=random.Random(7); lp=rloop(W,D,.07,H,k=4); g.pipe(lp,.0125,m,8,closed=True); lp=rloop(W-.02,D-.02,.07,.155,k=4); g.pipe(lp,.0115,m,8,closed=True)
    for x in(-1,1):
        for y in(-1,1): X,Y=x*(W/2-.018),y*(D/2-.018); g.pipe([(X,Y,.13),(X,Y,H)],.0115,m,8); castor(g,X,Y,.135,.05,q.uniform(-2,2))
        g.pipe(fillet([(x*W/2,-.16,H-.01),(x*(W/2+.075),-.16,H+.03),(x*(W/2+.075),.16,H+.03),(x*W/2,.16,H-.01)],.03),.010,m,8)
    g.box((W-.08,D-.08,.012),(0,0,.155),'mesh_steel')
    rows=[]; n=44   # the bag: belly out between the posts, seams at the corners
    for z,b in((.170,.0),(.175,.022),(.24,.034),(.36,.044),(.52,.040),(.68,.028),(.80,.010),(.858,.004)):
        R=resample(rloop(W-.05,D-.05,.08,z,k=4),n); rows.append([(p.x*(1+b*2/W*(1-(2*abs(p.x)/W)**8)*(abs(p.y)<.9*D/2 or 1))+.004*nz(p.x*9,z*9),p.y*(1+(b*2/D+.02*math.sin(p.x*21+z*4)*(b>.02))),z) for p in R])
    g.strip(rows,'hamper_fabric',True,True); g.strip([[(p.x,p.y,H+.0145) for p in resample(rloop(W+.028,D+.028,.08,0,k=4),n)],[(p.x,p.y,H-.085+.006*math.sin(i*1.3)) for i,p in enumerate(resample(rloop(W+.040,D+.040,.08,0,k=4),n))]][::-1],'hamper_fabric',True,True); g.strip([[(p.x,p.y,H+.0145) for p in resample(rloop(W+.028,D+.028,.08,0,k=4),n)],[(p.x,p.y,H-.03) for p in resample(rloop(W-.045,D-.045,.07,0,k=4),n)]],'hamper_fabric',True,True)
    # stencil on the front
    bul=lambda z:(lambda k:k)(.034+(.044-.034)*max(0,min(1,(z-.24)/.12)) if z<.36 else .044-.004*(z-.36)/.16 if z<.52 else .040-.012*(z-.52)/.16); s=hung(g,0,.47,-D/2,0,.6,.3); s.curl=lambda u,v:(D/2-.025)*(1+bul(.47+v)*2/D+.02*math.sin(u*21+(.47+v)*4))-D/2; s.l=.0045
    s.type('WARD 2',0,.030,.075,'ink_soft',mono=False,align='C',bold=.17,wob=.05); s.type('SOILED LINEN',0,-.055,.040,'ink_soft',mono=False,align='C',bold=.16,wob=.05)
    # heap: lumps of cloth, folds as rolled edges
    nx,ny=22,15; top=lambda x,y:.80+.17*math.exp(-((x+.06)/.30)**2-(y/.20)**2)+.055*nz(x*7,y*7,2)+.030*math.sin(x*23+y*9)*math.cos(y*19-x*6)
    for m_,(xa,xb),lift in(('linen_fabric',(-1,.18),0),('gown_fabric',(.02,1),.012)): g.strip([[(( W/2-.05)*(xa+(xb-xa)*i/nx),(D/2-.05)*(2*j/ny-1),min(1.03,top((W/2-.05)*(xa+(xb-xa)*i/nx),(D/2-.05)*(2*j/ny-1))+lift-.05*(abs(2*j/ny-1)>.99))) for i in range(nx+1)] for j in range(ny+1)],m_,True)
    for x0,mm,sd in((-.31,'linen_white_fabric',1),(.33,'gown_fabric',2)):   # pieces that hang over the edge
        rr=random.Random(sd); P=[(.12,.985),(.02,.965),(-.10,.945),(-.20,.93),(-D/2+.0,.895),(-D/2-.035,.865),(-D/2-.050,.80),(-D/2-.052,.74),(-D/2-.056,.70-.03*sd)]; g.strip([[(x0+(.10+.012*k)*(u*2-1)+.01*math.sin(k+u*3),y-.012*abs(math.sin(u*7+k*.3+sd))*(k>3),z+.012*math.sin(u*9+sd)*(k<5)+(.03*math.sin(u*5+sd) if k==8 else 0)) for u in[i/12 for i in range(13)]] for k,(y,z) in enumerate(P)][::-1],mm,True)
    [g.pipe([(.33+.05*a,-D/2-.060,.66),(.33+.060*a,-D/2-.064,.58),(.33+.055*a,-D/2-.060,.50+.03*a)],.0035,'gown_fabric',4) for a in(-1,1)]
    aged(lambda p,n,s,c: lerp(c,(c[0]*.55,c[1]*.44,c[2]*.30),max(0,min(.75,.9*(nz(p.x*4,p.y*4,p.z*4+5)-.1)+.6*max(0,1-(p.z-.17)/.16)))) if s==11 else None); col('col_a',(W+.04,D+.08,.95),(0,0,.475)); done(g,'linen_cart',7500,views=('front','top'),shots=[shot('stencil',(.25,-1.25,.95),(0,-.2,.6))])

# ---------------------------------------------------------------- chapel
def pew():
    """Oak bench of 2.2 m: shaped ends, a plank seat worn hollow in three places, a book rail behind the back with hymn books, a number."""
    g=new(.45,dust=.26,low=.10); L=2.20; m='oak_wood'; E=[(-.21,0),(.24,0),(.24,.06),(.225,.10),(.245,.50),(.285,.86),(.283,.93),(.255,.965),(.225,.945),(.205,.88),(.180,.70),(.130,.615),(-.02,.600),(-.13,.605),(-.185,.585),(-.205,.545),(-.195,.10),(-.21,.06)]; n=len(E)
    for s in(-1,1):   # y forward is -y: seat faces -y
        x0,x1=s*L/2,s*(L/2-.045); V=[(x0,y,z) for y,z in E]+[(x1,y,z) for y,z in E]; f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]; f=f if s>0 else [k[::-1] for k in f]; g.add(V,f+[((i+1)%n,i,i+n,(i+1)%n+n) if s>0 else (i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
        cx=s*(L/2+.0008); g.lathe([(.075,-.0),(.070,.006),(.058,.006),(.054,.001)] if s>0 else [(.054,-.001),(.058,-.006),(.070,-.006),(.075,0)],(cx,.03,.36),m,18,'X'); [g.box((.006,.016,.085),(cx,.03,.36),'oak_dark_wood',b=.002),g.box((.006,.060,.016),(cx,.03,.372),'oak_dark_wood',b=.002)]
    W=L-.09; X=[-W/2+W*i/22 for i in range(23)]; Yy=[-.200,-.190,-.10,.0,.10,.185]; hol=lambda x,y:.014*sum(math.exp(-((x-c)/.17)**2-((y+.02)/.12)**2) for c in(-.68,.02,.66))
    g.strip([[(x,y,.450-hol(x,y)-(.008 if y<-.195 else 0)+.12*max(0,y-.1)) for x in X] for y in Yy],m,True); g.box((W,.385,.030),(0,-.0075,.427),m,skip='+z',cut=.6); g.box((W,.022,.075),(0,-.165,.385),m,b=.003,cut=.7); g.box((W,.03,.04),(0,.10,.10),'oak_dark_wood')
    for z,h in((.555,.155),(.725,.160),(.875,.115)): g.box((W,.022,h-.004),(0,.205+(z-.55)*.115,z),m,rot=(-.115,0,0),b=.003,cut=.6)
    g.box((W+.0,.055,.028),(0,.258,.952),m,b=.009,cut=.6)
    # book rail behind
    g.box((W,.105,.016),(0,.300,.700),m,b=.002,cut=.7); g.box((W,.014,.060),(0,.349,.735),m,b=.003,cut=.7); [g.box((.016,.10,.05),(x,.297,.672),m) for x in(-.7,0,.7)]
    for x,mm,a in((-.62,'hymn_red_leather',.10),(-.55,'hymn_blue_leather',-.12),(.18,'hymn_red_leather',.28),(.83,'hymn_blue_leather',.0)): k=G(); k.box((.026,.095,.145),(0,0,.0725),mm,b=.002); k.box((.020,.003,.136),(0,.0466,.0725),'paper_old'); k.box((.020,.090,.002),(0,0,.1450),'paper_old'); [k.box((.0268,.0965,.002),(0,-.0006,z),'gold_brass') for z in(.03,.115)]; put(g,k,Matrix.Translation((x,.302,.709))@Matrix.Rotation(a,4,'Y')@Matrix.Rotation(math.pi,4,'Z'))
    k=G(); a_,b_=openbook(k,.095,.145,'hymn_blue_leather',.012,3,None,'paper_old')   # one lies open on the seat
    for s_,nm,ls in((a_,'41',('Abide with me','fast falls the','eventide.','The darkness','deepens. Lord,','with me abide.')),(b_,'42',('Lead, kindly','light, amid the','encircling gloom','Lead thou me on.','The night is','dark.'))): s_.type(nm,0,.052,.0090,'ink',mono=False,align='C',bold=.13); [s_.type(t,-.038,.034-.0105*i,.0052,'ink',mono=False,bold=.12) for i,t in enumerate(ls)]; [s_.rule(-.038,-.034-.007*i,.030-.006*(i%2),-.034-.007*i,.0008,'ink_soft') for i in range(3)]
    put(g,k,turned((.42,-.06,.452),.22)); g.lathe([(.017,-.001),(.017,.0015)][::-1] if 0 else [(.017,-.0015),(.017,.001)],(-L/2+.0225+0,-.0,0) if 0 else (L/2-.022,.200,.90),'brass',1 if 0 else 12,'Y',cap=(1,0)) if 0 else None
    q=random.Random(3); aged(lambda p,nn,s,c: lerp(c,(c[0]*1.45,c[1]*1.32,c[2]*1.12),min(.6,hol(p.x,p.y)*55)) if s==5 and .42<p.z<.46 and nn.z>.8 else (lerp(c,(c[0]*.45,c[1]*.40,c[2]*.34),max(0,min(.6,.35+nz(p.x*6,p.z*3)))) if s==5 and p.z>.93 else None)); chips(g,(-W/2,-.200,.442),(W/2,-.200,.442),fN,(0,0,1),8,.022,.002,'wood_pale',4); [chips(g,(s*L/2,-.205,.12),(s*L/2,-.200,.5),fN,(s,0,0),4,.02,.002,'wood_pale',s+3) for s in(-1,1)]
    for x,r in((-.30,.018),(-.27,.011),(.72,.014)): g.lathe([(r,0),(r*.9,.0016),(0,.002)],(x,-.09,.4505),'candle_ink',10)
    col('col_a',(L,.50,.62),(0,.02,.31)); col('col_b',(L,.14,.97),(0,.24,.485)); done(g,'pew',5200,views=('front','back'),shots=[shot('seat',(.75,-.75,1.05),(.35,0,.45))])
def altar():
    """The hospital's own altar: a plain table 1.6 x 0.7 with a white cloth and a narrow runner, a wooden cross made in the workshop, an open service book, dead flowers in a medicine glass."""
    g=new(.45,dust=.24); W,D,H=1.55,.66,.93; m='pine_wood'
    for x in(-1,1):
        for y in(-1,1): g.lathe([(.030,0),(.034,.05),(.026,.10),(.032,.45),(.036,.72),(.040,.76)],(x*(W/2-.09),y*(D/2-.08),0),m,10,cap=(1,0)); g.box((.085,.085,.16),(x*(W/2-.09),y*(D/2-.08),.81),m,b=.004)
    [g.box((W-.24,.026,.11),(0,y*(D/2-.08),.83),m,cut=.7) for y in(-1,1)]; [g.box((.026,D-.22,.11),(x*(W/2-.09),0,.83),m) for x in(-1,1)]; g.box((W-.20,.05,.035),(0,0,.20),m,b=.004,cut=.7); [g.box((.05,D-.18,.035),(x*(W/2-.09),0,.165),m,b=.004) for x in(-1,1)]; g.box((W,D,.034),(0,0,H-.018),m,b=.004,cut=.6)
    tablecloth(g,W+.012,D+.012,H,.30,'cloth_white_fabric',26,20,seed=2,wave=.012,k=9)
    # runner with a hem and a small cross stitched on the front end
    P=[(D/2+.045,H-.22),(D/2+.028,H-.02),(D/2-.02,H+.0060),(0,H+.0065),(-D/2+.03,H+.0070),(-D/2-.012,H+.0055),(-D/2-.040,H-.02),(-D/2-.060,H-.20),(-D/2-.070,H-.40)]; w=.17; g.strip([[(x*w,y,z+.0008*math.sin(x*5)) for x in(-1,-.5,0,.5,1)] for y,z in P][::-1],'cloth_red_fabric',True); [g.strip([[(x*w,y-.0016 if y<0 else y,z+.0016) for x in b] for y,z in P][::-1],'gold_brass' if 0 else 'quilt_c_fabric') for b in((-.93,-.86),(.86,.93))]
    tl=V3((0,-.0099,-.2)).normalized(); s=Sheet(g,(0,-D/2-.0645,H-.285),(1,0,0),(0,.05,1),.3,.2); s.l=.004; s.rect(-.012,-.075,.012,.065,'quilt_c_fabric'); s.rect(-.045,.010,.045,.032,'quilt_c_fabric',.0042); [s.rect(-w+.008,z,w-.008,z+.008,'quilt_c_fabric') for z in(-.100,)]
    z=H+.0075   # cross on a stepped foot
    g.box((.17,.12,.022),(0,.16,z+.011),'oak_dark_wood',b=.003); g.box((.12,.085,.020),(0,.16,z+.032),'oak_dark_wood',b=.003); g.box((.036,.026,.46),(0,.16,z+.272),'oak_dark_wood',b=.004); g.box((.25,.022,.036),(0,.160,z+.375),'oak_dark_wood',b=.004); [screw(g,(a,.1465,z+.375+b),fN,.0035,'brass') for a,b in((-.008,.008),(.008,-.008))]
    k=G(); a_,b_=openbook(k,.15,.215,'leather_black',.026,5,'red_worn_paint','paper_old'); a_.type('EVENING PRAYER',0,.082,.0078,'ink_red',mono=False,align='C',bold=.14)
    for i,t in enumerate(('Lighten our darkness,','we beseech thee, O Lord;','and by thy great mercy','defend us from all perils','and dangers of this night.')): a_.type(t,-.062,.060-.0145*i,.0063,'ink',mono=False,bold=.12)
    b_.type('FOR THE SICK',0,.082,.0078,'ink_red',mono=False,align='C',bold=.14); [b_.rule(-.060,.062-.0115*i,.058-.010*(i%3),.062-.0115*i,.0011,'ink_soft') for i in range(9)]; b_.hand('R. Abel   H. Marsh\nC. Reedish',-.060,-.062,.0085,'ink_blue'); put(g,k,turned((-.40,-.10,z),.14))
    # medicine glass with dry stalks, wax where candles stood
    gx,gy=.44,.08; g.lathe([(.030,0),(.032,.004),(.034,.10),(.031,.10),(.028,.008),(0,.008)],(gx,gy,z),'glass',12); q=random.Random(6)
    for i in range(7):
        a=i*.95; r=.05+.035*q.random(); h=q.uniform(.22,.33); e=V3((gx+r*math.cos(a),gy+r*math.sin(a)*.8,z+h)); g.pipe([(gx-.010*math.cos(a),gy-.010*math.sin(a),z+.012),(gx+.02*math.cos(a),gy+.02*math.sin(a),z+.10),e,e+V3((.022*math.cos(a),.022*math.sin(a),-.020))],.0014,'dry_flower_needle',4); ball(g,e+V3((.026*math.cos(a),.026*math.sin(a),-.026)),.013,'crust_paper' if i%2 else 'dry_flower_needle',7,4,(1,1,.8),.35,i)
    [g.add([(gx+x,gy+y,z+.0012),(gx+x+.010,gy+y-.005,z+.003),(gx+x+.020,gy+y+.002,z+.0012),(gx+x+.010,gy+y+.006,z+.002)],[(0,1,2,3)],'dry_flower_needle') for x,y in((.05,-.03),(-.07,-.05),(.02,-.07),(.09,.03))]; [g.lathe([(r,0),(r*.92,.002),(r*.4,.0035),(0,.002)],(x,y,z-.001),'candle_ink',11,wave=lambda j,k_:0) for x,y,r in((-.62,.12,.026),(.63,.10,.030),(.66,.06,.012))]
    aged(lambda p,nn,s,c: lerp(c,(c[0]*.62,c[1]*.50,c[2]*.34),max(0,min(.7,1.2*math.exp(-((p.x-.55)/.10)**2-((p.y+.10)/.09)**2)*(p.z>.9)+.8*max(0,1-(p.z-.62)/.10)*(p.z<.75)))) if s==11 else None); marker('at_top',(0,-.05,z)); col('col_a',(W+.06,D+.10,H),(0,0,H/2)); done(g,'altar',7500,views=('front','face'),shots=[shot('top',(.25,-.95,1.65),(0,0,.98))])

# ---------------------------------------------------------------- treatment
def bathtub_ward():
    """Tub for baths that lasted a day: cast iron with a rolled rim, over it a laced canvas with a hole for the neck, straps that meet under the tub, mixing taps and a dial thermometer at the foot. Head at +y."""
    g=new(.6,dust=.20,low=.14); W,L,H=.76,1.78,.62; e='enamel'; n=52; ring=lambda w,l,r,z,dy=0.:resample(rloop(w,l,r,z,0,dy,k=7),n)
    R=[ring(W*k,L*j,.30*k,z) for k,j,z in((.52,.70,.10),(.66,.80,.125),(.80,.90,.20),(.90,.955,.34),(.955,.985,.50),(.965,.990,.578))]; g.strip(R,e,True,True); g.add(R[0],[tuple(range(n))[::-1]],e); rim=ring(W+.015,L+.015,.33,H-.020); g.pipe(rim,.019,e,8,closed=True)
    ins=[ring(W-.02,L-.02,.31,H-.02),ring(W*.88,L*.94,.27,.40),ring(W*.74,L*.86,.22,.22),ring(W*.50,L*.66,.14,.165)]; g.strip(ins[::-1] if 0 else [r[::-1] for r in ins[::-1]],e,True,True); g.add(ins[-1],[tuple(range(n))],e)
    for x in(-1,1):
        for y in(-1,1):   # claw feet
            X,Y=x*W*.33,y*L*.36; g.pipe([(X*.92,Y,.19),(X*1.12,Y*1.03,.12),(X*1.16,Y*1.05,.055),(X*1.22,Y*1.07,.018)],.030,'iron_steel',7,r2=.026); [ball(g,(X*1.22+x*.020+.0,Y*1.07+d,.013),.016,'iron_steel',6,4,(1.3,.8,.8)) for d in(-.022,0,.022)]
    # canvas cover, from the neck hole to beyond the rim
    hc=V3((0,.545,0)); er=ring(W+.055,L+.055,.35,H+.010); hr=.098; rows=[]; q=random.Random(4)
    def pnt(p,f):
        d=(V3((p.x,p.y,0))-hc); a=math.atan2(d.y,d.x); h=hc+V3((hr*1.12*math.cos(a),hr*math.sin(a),0)); b=h+(V3((p.x,p.y,0))-h)*f; ln=(V3((p.x,p.y,0))-h).length; sag=-.055*4*f*(1-f)*min(1,ln/.9)+.007*math.sin(a*13)*f*(1-f)*4*min(1,ln/.5)+(.010+.022*(1-f)**6)+.004*nz(b.x*9,b.y*9); return (b.x,b.y,H+.002+sag)
    for f in(1.,.90,.74,.56,.38,.22,.10,.03,0): rows.append([pnt(p,f) for p in er])
    sk=[(p.x*1.012,p.y*1.006,H-.050-.010*math.sin(i*1.7)) for i,p in enumerate(er)]; g.strip([sk,[(p.x*1.010,p.y*1.005,H-.005) for p in er]]+rows,'canvas_fabric',True,True); g.pipe([V3(p)+V3((0,0,.002)) for p in rows[-1]][::2],.0095,'leather_brown',7,closed=True); g.strip([[(p[0]*.97,p[1]*.997+.0016,p[2]-.010) for p in rows[-1]],rows[-1]][::1],'canvas_dark_fabric',True,True)
    # a slit from the hole to the head end, laced
    zt=lambda y:H+.018; y0=hc.y+hr; y1=L/2+.020
    for i in range(7): y=y0+.020+(y1-y0-.035)*i/6; [g.lathe([(.0045,0),(.0070,.0015),(.0070,.0),(.0,.0004)] if 0 else [(.0072,.0),(.0060,.0022),(.0036,.0022)],(s*.022,y,zt(y)-.001),'brass',8) for s in(-1,1)]; g.pipe([(-.022,y,zt(y)+.003),(.022,y+(y1-y0-.035)/6*.8*(i<6),zt(y)+.004)],.0021,'linen_fabric',5); g.pipe([(.022,y,zt(y)+.003),(-.022,y+(y1-y0-.035)/6*.8*(i<6),zt(y)+.006)],.0021,'linen_fabric',5)
    g.strip([[(-.0022,y,zt(y)+.0002),(.0022,y,zt(y)+.0002)] for y in(y0,y1)],'black_crackle'); cable(g,[(.022,y1-.02,zt(0)+.004),(.05,y1+.012,H-.01),(.045,y1+.018,H-.10),(.07,y1+.020,H-.17)],.0021,'linen_fabric',5,4)
    # straps round the whole tub
    def cz(x,y):
        d=V3((x,y,0))-hc; a=math.atan2(d.y,d.x); h=hc+V3((hr*1.12*math.cos(a),hr*math.sin(a),0)); p=min(er,key=lambda p:abs((math.atan2(p.y-hc.y,p.x-hc.x)-a+math.pi)%(2*math.pi)-math.pi)); t=(V3((p.x,p.y,0))-h).length; return pnt(p,max(0,min(1,(V3((x,y,0))-h).length/t)))[2]
    for i,y in enumerate((.28,-.06,-.40,-.70)):
        w=(W+.055)/2*(1 if y>-.6 else .985)+.004; sg=lambda x,y=y:cz(x,y)+.012; P=[(-w*.50,y,.095),(-w*.78,y,.16),(-w*.98,y,.40),(-w-.006,y,H-.02),(-w*.96,y,H+.016)]+[(x*w,y,sg(x*w)) for x in(-.85,-.7,-.55,-.4,-.25,-.12,0,.12,.25,.4,.55,.7,.85)]+[(w*.96,y,H+.016),(w+.006,y,H-.02),(w*.98,y,.40),(w*.78,y,.16),(w*.50,y,.095)]; band(g,P,(0,-.05,0),.004,'leather_brown',True); band(g,[(w*.5,y,.095),(0,y,.088),(-w*.5,y,.095)],(0,-.05,0),.004,'leather_brown')
        x=(.16,-.14,.12,-.16)[i]; buckle(g,(x,y,sg(x)+.0075),(1,0,0),(0,1,0),.055,.036); band(g,[(x+.02,y,sg(x)+.0085),(x+.10,y,sg(x+.1)+.0105),(x+.17,y+.004,sg(x+.17)+.016)],(0,-.042,0),.003,'leather_brown',True); [g.lathe([(.0028,0),(.0028,.0006)],(x+.05+.024*j,y,sg(x+.06)+.0125),'black_crackle',6,cap=(0,1)) for j in range(3)]
    # taps at the foot
    fy=-L/2-.105
    for x,t in((-.10,'HOT'),(.10,'COLD')): g.pipe([(x,fy,0),(x,fy,.74)],.0125,'steel_worn',9); g.lathe([(.034,0),(.030,.006),(.014,.010)],(x,fy,0),'steel_worn',12); g.lathe([(.019,.70),(.021,.72),(.021,.76),(.015,.775),(.008,.785),(.008,.815)],(x,fy,0),'brass',10,cap=(1,1)); [g.pipe([(x-.034*math.cos(a),fy-.034*math.sin(a),.82),(x+.034*math.cos(a),fy+.034*math.sin(a),.82)],.0055,'steel_worn',6) for a in(.4,.4+math.pi/2)]; g.lathe([(.014,.812),(.014,.827),(.010,.830)],(x,fy,0),'china_dial',10,cap=(1,1)); plaque(g,(x,fy-.0225,.735),.046,.020,t,.011,'sticker_white_paint','ink',0)
    g.pipe([(-.10,fy,.735),(.10,fy,.735)],.012,'brass',9); g.pipe(fillet([(0,fy,.735),(0,fy,.80),(0,fy+.13,.80),(0,fy+.13,.70)],.04,5),.0125,'steel_worn',9); g.lathe([(.0165,.690),(.0165,.712)],(0,fy+.13,0),'steel_worn',10); 
    g.pipe([(0,fy,.735),(0,fy-.030,.735)],.008,'brass',7); g.lathe([(.048,-.018),(.050,-.014),(.050,0)],(0,fy-.030,.735),'brass',20,'Y',cap=(0,0)); g.lathe([(0,-.016),(.02,-.016),(.047,-.016)],(0,fy-.030,.735),'china_dial',20,'Y'); s=hung(g,0,.735,fy-.0465,0,.1,.1); s.l=.0003
    for i,t in enumerate(('60','','80','','100','','120')): a=math.radians(220-i*43); s.ink([(.034*math.cos(a),.034*math.sin(a)),(.042*math.cos(a),.042*math.sin(a))],.0014,'ink'); s.type(t,.026*math.cos(a),.026*math.sin(a)-.003,.0072,'ink',mono=False,align='C',bold=.14,wob=0) if t else None
    s.type('BATH F',0,-.030,.0048,'ink',mono=False,align='C',bold=.13,wob=0); a=math.radians(212); s.ink([(-.008*math.cos(a),-.008*math.sin(a)),(.033*math.cos(a),.033*math.sin(a))],.0018,'ink_red',.0007)
    # drain pipe, rust, old water marks on the canvas
    g.pipe(fillet([(0,-L*.30,.10),(0,-L*.30,.04),(0,fy+.02,.04),(0,fy+.02,0)],.03),.018,'steel_worn',8)
    aged(lambda p,nn,su,c: lerp(c,(c[0]*.60,c[1]*.46,c[2]*.28),max(0,min(.8,1.5*abs(math.sin(5.5*nz(p.x*1.6+4,p.y*1.6)))**6*.6+1.0*math.exp(-(p.x/.16)**2-((p.y-.25)/.30)**2)*(.5+nz(p.x*8,p.y*8))+.5*max(0,1-abs(p.z-(H-.05))/.03)))) if su==11 and p.z>H-.08 else None)
    aged(lambda p,nn,su,c: lerp(c,(.16,.075,.035),max(0,min(.8,1.2*math.exp(-(p.x/.10)**2-((p.y+.3)/.4)**2)*(nn.z>.4)+.7*math.exp(-((p.z-.33)/.025)**2)))) if su==8 and p.z<.5 and abs(p.x)<W*.46 and nn.z>-.1 and p.z>.15 and (abs(p.x)<W*.40 and abs(p.y)<L*.42) else None)
    aged(lambda p,nn,su,c: [q_*.34 for q_ in c] if su==8 and p.z<.45 and p.z>.15 and abs(p.x)<W*.445 and abs(p.y)<L*.47 and nn.x*p.x+nn.y*p.y<=.001 and nn.z>-.05 else None)   # no light gets in under the canvas
    [drip(g,(x,y,z),nn,.16,.012,'rust_stain',i) for i,(x,y,z,nn) in enumerate(((-.352,.3,.40,(-1,0,.25)),(.352,-.2,.42,(1,0,.25)),(.05,-L*.478,.44,(0,-1,.2))))]; col('col_a',(W+.06,L+.06,.66),(0,0,.33)); col('col_b',(.30,.16,.85),(0,fy,.425)); done(g,'bathtub_ward',10500,views=('front','left'),shots=[shot('neck',(.55,.0,1.35),(0,.45,.62)),shot('taps',(.45,-1.75,1.15),(0,-.95,.7))])
def ect_unit():
    """Treatment machine of about 1955 on a steel trolley: leatherette case with metal corners, cream front with two meters, knobs, a dial like a telephone for the number of pulses, a neon lamp, a red button; electrodes with cloth pads."""
    g=new(.45,dust=.16); TW,TD,TZ=.66,.46,.78; m='steel_worn'; q=random.Random(3)
    for x in(-1,1):
        for y in(-1,1): X,Y=x*(TW/2-.02),y*(TD/2-.02); g.pipe([(X,Y,.11),(X,Y,TZ+.03)],.0115,m,8); castor(g,X,Y,.115,.042,q.uniform(-2,2))
    for z in(TZ,.30): g.box((TW-.03,TD-.03,.012),(0,0,z-.006),'enamel',b=.003); [g.box((TW-.03,.006,.030),(0,y*(TD/2-.016),z+.003),'enamel',b=.002) for y in(-1,1)]; [g.box((.006,TD-.03,.030),(x*(TW/2-.016),0,z+.003),'enamel',b=.002) for x in(-1,1)]
    g.pipe(fillet([(TW/2-.01,-TD/2+.02,TZ+.01),(TW/2+.06,-TD/2+.02,TZ+.05),(TW/2+.06,TD/2-.02,TZ+.05),(TW/2-.01,TD/2-.02,TZ+.01)],.03),.010,m,8)
    # case
    W,D,H=.50,.27,.33; z0=TZ+.012; zc=z0+H/2; cy=.045; yf=cy-D/2; g.box((W,D,H),(0,cy,zc),'case_leather',b=.006,cut=.4,skip='-y'); [g.box(sz,at,'case_leather',b=.003) for sz,at in(((W,.016,.018),(0,yf+.006,z0+.009)),((W,.016,.018),(0,yf+.006,z0+H-.009)),((.018,.016,H),(-W/2+.009,yf+.006,zc)),((.018,.016,H),(W/2-.009,yf+.006,zc)))]
    for x in(-1,1):
        for z in(-1,1): X,Z=x*(W/2-.012),zc+z*(H/2-.012); g.box((.030,.030,.030),(X,yf+.012,Z),m,b=.006); screw(g,(X,yf-.003,Z),fN,.0028,'steel')
    g.pipe(fillet([(-.09,cy,z0+H),(-.085,cy,z0+H+.030),(.085,cy,z0+H+.030),(.09,cy,z0+H)],.02),.0075,'leather_black',8); [g.box((.030,.026,.008),(x*.09,cy,z0+H+.003),m,b=.002) for x in(-1,1)]
    PW,PH=W-.036,H-.036; y=yf+.012; g.box((PW,.004,PH),(0,y+.002,zc),'panel_cream_ink'); y-=.0004; [screw(g,(a*(PW/2-.010),y,zc+b*(PH/2-.010)),fN,.0034,'steel') for a in(-1,1) for b in(-1,1)]; s=hung(g,0,zc,y,0,PW,PH); s.l=.0003
    s.frame(-PW/2+.020,-PH/2+.018,PW/2-.020,PH/2-.018,.0008,'ink'); s.type('ELECTROPLEXY UNIT',-PW/2+.030,PH/2-.040,.0115,'ink',mono=False,bold=.14,wob=0); s.type('TYPE 4   TO BE USED BY A DOCTOR ONLY',-PW/2+.030,PH/2-.053,.0048,'ink',mono=False,bold=.13,wob=0)
    # meters
    def meter(x,z,w,h,unit,marks,a):
        g.box((w,.014,h),(x,y-.007,z),'bakelite_ink',b=.003); t=hung(g,x,z+.004,y-.0143,0,w-.014,h-.020,None,3,.3); t.body('paper_old',3,2); t.l=.0004; o=-h/2+.016; Rr=h*.62; [t.ink([(Rr*math.cos(b),o+Rr*math.sin(b)),((Rr+.005*(1.5 if i%2==0 else 1))*math.cos(b),o+(Rr+.005*(1.5 if i%2==0 else 1))*math.sin(b))],.0009,'ink') for i,b in enumerate([math.radians(140-10*k) for k in range(11)])]; t.ink([(Rr*math.cos(math.radians(140-5*k)),o+Rr*math.sin(math.radians(140-5*k))) for k in range(21)],.0007,'ink'); [t.type(mk,(Rr-.009)*math.cos(math.radians(140-100*i/(len(marks)-1))),o+(Rr-.009)*math.sin(math.radians(140-100*i/(len(marks)-1)))-.002,.0055,'ink',mono=False,align='C',bold=.14,wob=0) for i,mk in enumerate(marks)]; t.type(unit,0,o+.012,.0052,'ink',mono=False,align='C',bold=.13,wob=0); return (x,y-.0165,z+.004+o,Rr,a)
    mt=[meter(-.135,zc+.035,.130,.105,'VOLTS',('0','50','100','150'),140),meter(.0,zc+.035,.130,.105,'MILLIAMPERES',('0','400','800','1200'),140)]
    for i,(x,yy,z,Rr,a) in enumerate(mt):
        k=G(); b=math.radians(a); c_,s_=math.cos(b),math.sin(b); k.add([(x-s_*.0011,yy,z+c_*.0011),(x+s_*.0011,yy,z-c_*.0011),(x+c_*Rr*1.02,yy,z+s_*Rr*1.02)],[(0,1,2),(2,1,0)],'ink_red'); k.lathe([(0,-.0022),(.0055,-.0018),(.0060,0)],(x,yy,z),'bakelite_ink',9,'Y')
        if i: part(k,'needle',(x,yy,z))
        else: put(g,k,Matrix.Identity(4))
    # telephone dial for the pulses
    dx,dz=.150,zc+.030; g.lathe([(.054,0),(.054,-.006),(.050,-.009)][::-1],(dx,y,dz),'bakelite_ink',24,'Y'); g.lathe([(0,-.0092),(.02,-.0092),(.050,-.0092)],(dx,y,dz),'china_dial',24,'Y'); t=hung(g,dx,dz,y-.0094,0,.11,.11); t.l=.0002
    fr=lambda i:math.radians(62+27*i); [t.type(str((i+1)%10),.0385*math.cos(fr(i)),.0385*math.sin(fr(i))-.0035,.0072,'ink',mono=False,align='C',bold=.15,wob=0) for i in range(10)]
    n=60; O=[(.0465*math.cos(2*math.pi*j/n),.0465*math.sin(2*math.pi*j/n)) for j in range(n)]   # finger wheel: ring segments between the holes
    yw=y-.0145
    for rr0,rr1 in((.0,.0275),(.0465,.0500)): g.lathe([(rr1,.0025),(rr1,0),(rr0,0)] [::-1],(dx,yw,dz),'bakelite_ink',30,'Y')
    for i in range(10): a=fr(i)+math.radians(13.5); c_,s_=math.cos(a),math.sin(a); w=.0052; g.quad(*[(dx+c_*r-s_*k,yw,dz+s_*r+c_*k) for r,k in((.026,-w*.55),(.048,-w*1.0),(.048,w*1.0),(.026,w*.55))],'bakelite_ink')
    a=fr(9)+math.radians(13.5)*3; [g.quad(*[(dx+math.cos(b)*r,yw,dz+math.sin(b)*r) for b,r in((a0,.026),(a0,.048),(a1,.048),(a1,.026))],'bakelite_ink') for a0,a1 in[(fr(9)+math.radians(18)+k*math.radians(9.5),fr(9)+math.radians(18)+(k+1)*math.radians(9.5)) for k in range(7)]]; g.lathe([(0,-.0008),(.018,-.0008)],(dx,yw,dz),'paper_old',18,'Y'); u=hung(g,dx,dz,yw-.0010,0,.04,.04); u.l=.0002; u.type('PULSES',0,-.0025,.0055,'ink',mono=False,align='C',bold=.14,wob=0); g.pipe([(dx+.030,yw-.002,dz-.044),(dx+.044,yw-.003,dz-.032)],.0022,m,5)
    # lower row: knobs, neon lamp, button, switch, sockets
    zk=zc-.080
    def kn(x,nm,marks,p,r=.017):
        s.type(nm,x,zk-zc-.038,.0052,'ink',mono=False,align='C',bold=.14,wob=0)
        for i,mk in enumerate(marks): a=math.radians(215-250*i/(len(marks)-1)); s.ink([(x+.0205*math.cos(a),zk-zc+.0205*math.sin(a)),(x+.0245*math.cos(a),zk-zc+.0245*math.sin(a))],.0009,'ink'); s.type(mk,x+.0300*math.cos(a),zk-zc+.0290*math.sin(a)-.002,.0044,'ink',mono=False,align='C',bold=.14,wob=0)
        g.lathe([(r,-.002),(r,-.006),(r*.80,-.010),(r*.74,-.022),(r*.60,-.024),(0,-.024)][::-1],(x,y,zk),'bakelite_ink',14,'Y'); a=math.radians(p); g.quad(*[(x+math.cos(a)*u_-math.sin(a)*v_,y-.0245,zk+math.sin(a)*u_+math.cos(a)*v_) for u_,v_ in((.001,-.0010),(.0115,-.0010),(.0115,.0010),(.001,.0010))],'china_dial')
    kn(-.170,'VOLTAGE',('70','90','110','130','150'),90-0); kn(-.075,'SECONDS',('0.1','0.3','0.5','0.7','1.0'),90)
    g.lathe([(.011,0),(.011,-.004),(.008,-.006)][::-1],(-.005,y,zk+.012),m,12,'Y'); ball(g,(-.005,y-.007,zk+.012),.0075,'neon_off_glass',9,5); s.type('MAINS',-.005,zk-zc-.008,.0046,'ink',mono=False,align='C',bold=.14,wob=0); g.box((.018,.004,.030),(-.005,y-.002,zk-.026),m); g.box((.009,.012,.014),(-.005,y-.008,zk-.021),'bakelite_ink',b=.002,rot=(.4,0,0)); s.type('ON',.015,zk-zc-.018,.0044,'ink',mono=False,align='C',bold=.14,wob=0); s.type('OFF',.016,zk-zc-.036,.0044,'ink',mono=False,align='C',bold=.14,wob=0)
    g.lathe([(.017,0),(.017,-.006),(.0145,-.008)][::-1],(.075,y,zk),m,16,'Y'); g.lathe([(0,-.017),(.010,-.0165),(.0120,-.014),(.0120,-.007)],(.075,y,zk),'tag_red_ink',14,'Y'); s.type('TREAT',.075,zk-zc-.038,.0060,'ink_red',mono=False,align='C',bold=.15,wob=0)
    for i,x in enumerate((.135,.175)): g.lathe([(.0045,-.004),(.0105,-.004),(.0105,0)],(x,y,zk),'bakelite_ink',10,'Y'); g.lathe([(0,-.030),(.0065,-.029),(.0070,-.004)],(x,y,zk),('bakelite_ink','tag_red_ink')[0],8,'Y')
    s.type('ELECTRODES',.155,zk-zc-.038,.0052,'ink',mono=False,align='C',bold=.14,wob=0)
    # the electrodes lie on the case: two discs with cloth pads on a rubber band
    zt=z0+H+.002; ex=.155
    for i,(x,yy,tilt) in enumerate(((.165,.0,.10),(.215,.095,-.14))): M=Matrix.Translation((x,yy,zt+.006))@Matrix.Rotation(tilt,4,'Y'); k=G(); k.lathe([(.026,0),(.028,.004),(.028,.009),(.022,.012),(0,.013)],(0,0,0),'gauze_fabric',14,cap=(1,0)); k.lathe([(.0225,.012),(.0225,.016),(.012,.018),(0,.018)],(0,0,0),m,14); k.lathe([(.008,.018),(.008,.030),(0,.032)],(0,0,0),'bakelite_ink',9); put(g,k,M)
    band(g,[(.165,.018,zt+.024),(.12,.055,zt+.010),(.085,.10,zt+.008),(.10,.135,zt+.010),(.155,.14,zt+.012),(.205,.115,zt+.024)],(0,0,.026),.0025,'rubber_red_plastic',True)
    for i,(x,yy,x2) in enumerate(((.165,.0,.135),(.215,.095,.175))): cable(g,[(x,yy,zt+.032),(x+.035,yy-.03,zt+.050),(.262,-.02-.02*i,zt+.012),(.274,-.10,z0+H-.05),(.268,-.165,z0+.13+.02*i),(x2+.03,yf-.075,zk+.0-.02),(x2,yf-.045,zk),(x2,y-.027,zk)],.0036,('rubber','rubber_red_plastic')[i],6,4)
    cable(g,[(-.10,cy+D/2-.005,z0+.05),(-.13,cy+D/2+.05,z0+.02),(-.26,.20,TZ+.02),(-.345,.16,.62),(-.35,.10,.36),(-.27,.06,.330),(-.14,.12,.325),(-.10,.05,.322)],.0042,'rubber',6,4); plug(g,(-.10,.05,.322),(.2,-1,0))
    # lid against the lower shelf, record, bowl with gauze, rubber bite block
    k=G(); k.box((W,.035,H),(0,0,H/2),'case_leather',b=.006); k.box((W-.03,.002,H-.03),(0,-.0185,H/2),'lid_card'); t=hung(k,0,H/2,-.0197,0,W-.04,H-.04); t.l=.0003; t.type('BEFORE USE',-.215,.115,.0125,'ink',mono=False,bold=.14,wob=0)
    for i,ln in enumerate(('1. MOUTHPIECE BETWEEN THE TEETH','2. PADS WET WITH SALT WATER','3. FOUR HANDS ON THE PATIENT','4. SET VOLTS AND SECONDS','5. LAMP MUST GLOW','6. DO NOT TOUCH. PRESS TREAT')): t.type(ln,-.215,.085-.0205*i,.0085,'ink',mono=False,bold=.13,wob=0)
    t.hand('Mr Reedish: 6 times. No more. L.P.',-.215,-.065,.0125,'ink_red',bold=.11); put(g,k,Matrix.Translation((.02,-.075,.303))@Matrix.Rotation(-.42,4,'X'))
    g.lathe([(.050,0),(.054,.004),(.078,.045),(.082,.047),(.078,.048),(.052,.008),(0,.008)],(-.20,-.07,TZ+.001),'enamel',18); [ball(g,(-.20+.022*math.cos(a),-.07+.022*math.sin(a),TZ+.030),.022,'gauze_fabric',8,5,(1.2,1,.7),.3,int(a*3)) for a in(.3,2.4,4.6)]
    k=G(); k.box((.062,.030,.018),(0,0,.009),'rubber_red_plastic',b=.006); k.box((.012,.040,.010),(.034,0,.009),'rubber_red_plastic',b=.003); put(g,k,turned((-.245,-.175,TZ+.001),.6)); [g.box((.0016,.026,.0012),(-.245+.012*k,-.175+.008*k,TZ+.0190),'black_crackle',rot=(0,0,.6)) for k in(-1,0,1)]
    s=flat(g,.20,-.165,TZ+.0008,.12,.17,.10,corner(.17,.10,1,1,.03,.008),4,.5); s.body('paper_old',4,3); s.type('SUBJECT 12   REEDISH',-.078,.034,.0062,'ink',mono=False,bold=.13); s.rule(-.078,.029,.078,.029); [s.hand(t,-.078,.016-.0118*i,.0066,'ink_blue') for i,t in enumerate(('9 Nov   110 V  0.5 s','11 Nov  120 V  0.5 s','13 Nov  130 V  0.7 s','14 Nov  asleep.'))]
    marker('at_lamp',(-.005,y-.014,zk+.012)); col('col_a',(TW+.04,TD+.02,1.12),(0,0,.56)); done(g,'ect_unit',13500,views=('front','face'),shots=[shot('panel',(.0,-.78,1.06),(0,0,.95)),shot('top',(.35,-.75,1.55),(.05,0,.98)),shot('lid',(.05,-1.0,.85),(0,0,.45))])
def couch_treat():
    """Treatment couch 1.95 x 0.68: buttoned dark leather on a steel frame, head end raised, a roll for the neck, straps open on both sides, one lying on the floor. Head at +y."""
    g=new(.55,dust=.18); L,W=1.95,.68; m='steel_worn'; hw=W/2-.01; q=random.Random(2); fz=.46
    for x in(-1,1):
        g.box((.030,L-.10,.050),(x*(W/2-.035),0,fz),'cell_dark_paint',b=.004,cut=.7)
        for y in(-1,1): X,Y=x*(W/2-.04),y*(L/2-.16); g.pipe([(X,Y,.02),(X,Y,fz)],.019,'cell_dark_paint',9); g.lathe([(.026,0),(.024,.035)],(X,Y,0),'rubber',10,cap=(1,1)); chips(g,(X,Y-.019,.06),(X,Y-.019,.4),fN,(1,0,0),3,.016,.001,'bare_steel',int(x+y+5))
    for y in(-1,1): g.box((W-.10,.030,.050),(0,y*(L/2-.065),fz),'cell_dark_paint',b=.004); g.pipe([(-W/2+.04,y*(L/2-.16),.16),(W/2-.04,y*(L/2-.16),.16)],.010,'cell_dark_paint',7)
    # upholstery: pads with deep buttons; the head part is tilted up from y=.45
    hinge=.45; up=lambda y:max(0,(y-hinge))*.42; B=[(x,y) for y in(-.80,-.56,-.32,-.08,.16,.62,.82) for x in(-.18,.0,.18)]
    def top(x,y):
        z=.600+up(y); e=max(0,1-(hw-abs(x))/.07); f=max(0,1-min(y+L/2-.02,L/2-.02-y)/.07); z-=.030*min(1,e*e+f*f); z-=.020*sum(math.exp(-((x-a)/.026)**2-((y-b)/.026)**2) for a,b in B)
        z-=.012*math.exp(-(x/.17)**2)*(1 if y<.4 else .5)+.018*math.exp(-((y-.35)/.018)**2)*0; z-=.022*math.exp(-((y-hinge)/.014)**2); return z
    ys=sorted(set([round(-L/2+.02,4),round(-L/2+.032,4),round(-L/2+.055,4)]+[round(b+d,4) for _,b in B[::3] for d in(-.045,-.018,0,.018,.045)]+[hinge-.02,hinge-.008,hinge+.008,hinge+.02]+[-.44,-.20,.04,.30,.36,.52,.72]+[round(L/2-.055,4),round(L/2-.032,4),round(L/2-.02,4)])); xs=[-hw,-hw+.015,-hw+.045,-.225,-.198,-.18,-.162,-.10,-.045,-.018,0,.018,.045,.10,.162,.18,.198,.225,hw-.045,hw-.015,hw]
    g.strip([[(x,y,top(x,y)) for x in xs] for y in ys],'leather_wine',True); zb=lambda y:.492+up(y)
    for s in(-1,1): g.strip([[(s*(hw+.005*k),y,zb(y)+(top(hw,y)-zb(y))*t) for y in ys][::-s] for k,t in((0,0),(1.6,.5),(0,1))],'leather_wine',True); g.strip([[(s*(hw+.006),y,zb(y)+.010) for y in ys][::-s],[(s*(hw+.006),y,zb(y)+.016) for y in ys][::-s]],'leather_wine_dark'); [g.lathe([(.0045,-.002),(.0,.0035)][::1] if s>0 else [(0,-.0035),(.0045,.002)],(s*(hw+.007),y,zb(y)+.013),'brass',6,'X') for y in[-.93+.075*i for i in range(26)] if y<L/2-.03]
    for yy,sg in((ys[0],-1),(ys[-1],1)): g.strip([[(x,yy,zb(yy)+(top(x,yy)-zb(yy))*t) for x in xs][::-sg] for t in(0,1)],'leather_wine',True)
    g.add([(-hw,-L/2+.02,.492),(hw,-L/2+.02,.492),(hw,hinge,.492),(-hw,hinge,.492)],[(3,2,1,0)],'leather_wine_dark'); g.add([(-hw,hinge,.492),(hw,hinge,.492),(hw,L/2-.02,zb(L/2-.02)),(-hw,L/2-.02,zb(L/2-.02))],[(3,2,1,0)],'leather_wine_dark'); [ball(g,(x,y,top(x,y)+.003),.010,'leather_wine_dark',8,4,(1,1,.5)) for x,y in B]; [g.pipe([(x*(W/2-.06),L/2-.12,fz+.02),(x*(W/2-.06),L/2-.12,zb(L/2-.12))],.008,m,6) for x in(-1,1)]
    # neck roll
    k=G(); k.lathe([(0,-.17),(.030,-.168),(.045,-.158),(.048,-.12),(.044,0),(.048,.12),(.045,.158),(.030,.168),(0,.17)],(0,0,0),'leather_wine',12,'X'); put(g,k,turned((0,.575,top(.1,.575)+.036)))
    # two cracks in the leather with stuffing, wear where bodies lay
    for (x,y,l,a,sd) in((.10,-.44,.10,.4,1),(-.25,.05,.07,1.9,2)):
        c,s_=math.cos(a),math.sin(a); P=[(-.5,0),(-.25,.0045),(0,.007),(.25,.004),(.5,0),(.2,-.005),(0,-.006),(-.25,-.004)]; g.add([(x+l*(u*c)-v*s_,y+l*u*s_+v*c,top(x+l*u*c,y+l*u*s_)+.0012) for u,v in P],[tuple(range(8))[::-1]],'canvas_dark_fabric')
    aged(lambda p,nn,s,c: lerp(c,(.115,.060,.050),max(0,min(.5,.55*math.exp(-(p.x/.16)**2)*(.35+nz(p.x*8,p.y*5))+.25*max(0,nz(p.x*40,p.y*40))))) if s==13 and nn.z>.5 and p.z>.55 else None)
    T=lambda x,y:top(x,y); strapset(g,hw,-.62,T,True,1,side=1); strapset(g,hw,-.22,T,True,2,side=-1); strapset(g,hw,.22,T,False,3)
    # wrist cuffs of leather on short chains of strap, head band over the end
    for s in(-1,1): x,y=s*(hw-.075),-.02; band(g,[(s*(hw+.032),y,.47),(s*(hw+.012),y,top(hw,y)-.02),(s*(hw-.03),y,top(hw-.03,y)+.006),(x,y,top(x,y)+.006)],(0,-.03*s,0),.0035,'strap_leather',True); rc=[(x-s*.035+.040*math.cos(a),y,top(x-s*.035,y)+.046+.036*math.sin(a)) for a in[-math.pi/2+2*math.pi*k_/14*.90 for k_ in range(15)]]; band(g,rc,(0,.062,0),.005,'leather_brown',True); band(g,[(p_[0]*1.0,p_[1],p_[2]) for p_ in rc],(0,.05,0),-.003,'gauze_fabric',True); buckle(g,(x-s*.035,y,top(x-s*.035,y)+.088),(1,0,0),(0,1,0),.034,.026)
    y=.80; band(g,[(-hw-.03,y,.52),(-hw-.012,y,top(hw,y)-.02),(-hw+.03,y,top(hw-.03,y)+.007),(-.10,y-.02,top(.1,y)+.010),(-.02,y-.06,top(.02,y-.05)+.012),(.05,y-.12,top(.05,y-.12)+.008)],(0,-.05,0),.004,'leather_brown',True); buckle(g,(.045,y-.115,top(.05,y-.11)+.014),(.6,-.6,0),(.6,.6,0),.05,.034)
    # a pan of wadding pushed under it, a slipper-worn strip on the floor is left to the room
    k=G(); k.lathe([(.12,0),(.13,.004),(.165,.075),(.172,.077),(.165,.079),(.127,.010),(0,.010)],(0,0,0),'enamel',20); put(g,k,turned((-.05,.45,0),0)); marker('at_body',(0,-.05,.60)); col('col_a',(W+.04,L,.66),(0,0,.33)); done(g,'couch_treat',11500,views=('front','left'),shots=[shot('head',(.75,.05,1.35),(0,.45,.65)),shot('cuff',(-.75,-.75,1.15),(-.15,-.1,.6))])
def radiator_old():
    """Cast-iron radiator, ten sections, 0.78 high, valve and pipe on the right; paint in thick layers coming off, a dry leak under the valve. Back towards +y."""
    g=new(.55,dust=.24,low=.12); n=10; p_=.062; m='radiator_paint'; H=.78; Y=(-.070,0,.070); q=random.Random(4); X0=-(n-1)*p_/2
    for i in range(n):
        x=X0+i*p_; ft=i in(0,n-1); Z=[.115,.165,.24,.44,.64,.715]
        for y in Y: g.lathe([(.0245 if z in(.115,.165,.64,.715) else .0205,z) for z in Z],(x,y,0),m,8)
        for z,s in((.115,-1),(.715,1)):   # rounded head and foot of the section
            prof=[(-.0945,0),(-.088,.022*s),(-.065,.040*s),(0,.048*s),(.065,.040*s),(.088,.022*s),(.0945,0),(.088,-.018*s),(0,-.024*s),(-.088,-.018*s)]; k=len(prof); V=[(x+a,y,z+h) for a,sc in((-.025,1),(.025,1)) for y,h in prof]; f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(j,j+k,(j+1)%k+k,(j+1)%k) for j in range(k)]; f=f if s<0 else [t[::-1] for t in f]; f=[t[::-1] for t in f]; g.add(V,f,m,True)
        if ft: [g.pipe([(x,y*1.05,.10),(x,y*1.15,.05),(x,y*1.25,.0)],.021,m,8,r2=.026) for y in(-.075,.075)]
        [g.lathe([(.026,-p_/2),(.026,p_/2)],(x+p_/2,0,z),m,10,'X') for z in(.125,.705)] if i<n-1 else None
        [blot(g,(x+q.uniform(-.008,.008),-.070-.0205,q.uniform(.22,.66)),fN,q.uniform(.008,.016),('rust_spot','cream_dark_paint','rust_spot')[k],8,i*3+k,q.uniform(1.2,2.6),.0012) for k in range(2 if i%3 else 3)]
    xr=X0+(n-1)*p_; [g.lathe([(.027,0),(.027,.012),(.018,.016)] if s>0 else [(.018,-.016),(.027,-.012),(.027,0)],(x+s*.027,0,z),m,10,'X',cap=(1,1)) for x,s,zz in((X0,-1,0),(xr,1,0)) for z in(.125,.705)]; xv=xr+.105; g.pipe([(xr+.03,0,.125),(xv,0,.125)],.014,'brass',9); g.lathe([(.017,0),(.017,.10),(.024,.105),(.024,.145),(.017,.152),(.014,.17),(.007,.175),(.007,.205)],(xv,0,0),'brass',10); g.lathe([(.010,.200),(.030,.204),(.036,.212),(.030,.220),(0,.222)],(xv,0,0),'bakelite_ink',12,cap=(1,0)); g.lathe([(.034,0),(.030,.006),(.016,.008)],(xv,0,0),'steel_worn',12); g.pipe([(X0-.03,0,.705),(X0-.055,0,.705)],.006,'brass',6); g.box((.004,.012,.012),(X0-.058,0,.705),'brass')
    # cast letters, drip pan, streaks
    s=hung(g,0,.715,-.0965,0,.4,.05); [drip(g,(xr+q.uniform(-.02,.02),-.0915,.60-.1*k),fN,.16,.010,'rust_spot',k,.0014) for k in range(3)]; g.lathe([(.055,0),(.058,.022),(.055,.022),(.052,.003),(0,.003)],(xv-.045,-.0,0) if 0 else (xv+.02,-.10,0),'tin_steel',16)
    g.lathe([(.050,.0035),(0,.0035)],(xv+.02,-.10,0),'rust_stain',14); aged(lambda p,nn,su,c: lerp(c,(c[0]*.55,c[1]*.42,c[2]*.28),max(0,min(.7,.9*(nz(p.x*7,p.y*9,p.z*3)-.15)+.7*max(0,1-abs(p.x-xr)/.10)*(p.z<.35)))) if su==8 else None); col('col_a',(n*p_+.16,.22,.80),(.03,0,.40)); done(g,'radiator_old',5000,views=('front','face'),shots=[shot('valve',(.75,-.75,.55),(.28,0,.22))])
run([bed_child,doll,ward_screen,linen_cart,pew,altar,bathtub_ward,ect_unit,couch_treat,radiator_old])
