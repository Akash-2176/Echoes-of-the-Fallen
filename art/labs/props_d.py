"""Furniture and small things that make the Labs look used. Floor and table things stand on z=0, wall things have their back at y=0 and their centre at the origin. Front -Y."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from _lab import *
from props_c import clip
def coat_stand():
    """Turned post on three iron feet, a lab coat on the front hook; its owner never came back for it."""
    g=new(.4); q=random.Random(3); g.lathe([(.030,.10),(.034,.13),(.024,.16),(.021,.30),(.026,.33),(.021,.36),(.019,1.55),(.026,1.58),(.030,1.62),(.022,1.65),(.018,1.76),(.028,1.79),(.030,1.82),(.016,1.85),(0,1.86)],(0,0,0),'wood',10,cap=(1,0))
    for k in range(3): a=math.radians(90+120*k); c,s=math.cos(a),math.sin(a); g.pipe([(.02*c,.02*s,.20),(.10*c,.10*s,.17),(.20*c,.20*s,.055),(.255*c,.255*s,.020)],.014,'black_crackle',6); g.lathe([(.024,0),(.024,.012),(.012,.024)],(.262*c,.262*s,0),'black_crackle',8,cap=(1,1))
    for k in range(5): a=math.radians(-90+72*k); c,s=math.cos(a),math.sin(a); f=lambda r,z:(r*c,r*s,z); g.pipe([f(.02,1.70),f(.07,1.69),f(.115,1.735),f(.125,1.775)],.0065,'brass',6); g.lathe([(0,-.010),(.010,-.004),(.010,.004),(0,.010)],f(.125,1.782),'brass',8); g.pipe([f(.02,1.64),f(.062,1.615),f(.082,1.64)],.0055,'brass',5)
    # the coat: rings of cloth from the collar to the hem, folds grow downwards
    m='coat_fabric'; cx,cy=0,-.155; rows=[]; n=44; Z=[1.655,1.63,1.60,1.555,1.49,1.38,1.24,1.10,.96,.82,.70,.655]; W=[.050,.070,.115,.175,.205,.205,.200,.205,.215,.225,.232,.234]; D=[.030,.036,.045,.055,.066,.075,.078,.080,.084,.088,.092,.092]; A=[.0,.002,.004,.005,.006,.007,.010,.013,.017,.022,.026,.027]
    for i,z in enumerate(Z):
        r=[]
        for j in range(n):
            t=2*math.pi*j/n; ct,st=math.cos(t),math.sin(t); f=A[i]*(math.sin(t*9+.6+z*.7)+.55*math.sin(t*5+2.+z*1.4)); e=.62; x=W[i]*math.copysign(abs(ct)**e,ct); y=D[i]*math.copysign(abs(st)**e,st); L=math.hypot(x,y); k=1+f/max(.05,L); r.append((cx+x*k+.010*math.sin(z*4),cy+y*k+(.012 if st<0 else 0)*(1-z/1.7),z+.012*math.sin(t*3+1)*(i==len(Z)-1)))
        rows.append(r)
    g.strip(rows[::-1],m,True,True); g.strip([[(cx+(p[0]-cx)*.96,cy+(p[1]-cy)*.94,p[2]+.002) for p in r] for r in (rows[-1],rows[-3],rows[-6])],'coat_fabric_dark',True,True)
    def front(x,z):   # y of the cloth at the front
        i=min(range(len(Z)),key=lambda i:abs(Z[i]-z)); i=max(0,min(len(Z)-2,i if Z[i]>=z else i-1)); t=(Z[i]-z)/(Z[i]-Z[i+1]); g_=lambda r:min((p for p in r if p[1]<cy),key=lambda p:abs(p[0]-x))[1]; return g_(rows[i])*(1-t)+g_(rows[i+1])*t
    for s in(-1,1):   # sleeves hang straight down
        P=[(s*.165,cy,1.565),(s*.212,cy-.012,1.49),(s*.232,cy-.022,1.36),(s*.243,cy-.020,1.22),(s*.250,cy-.032,1.08),(s*.246,cy-.045,.965)]; R=[.050,.056,.052,.049,.047,.050]; sr=[]
        for i,(p,r) in enumerate(zip(P,R)): sr.append([(p[0]+r*math.cos(t)*(1+.12*math.sin(3*t+i*1.7)),p[1]+r*.86*math.sin(t)*(1+.12*math.sin(4*t+i)),p[2]+(.012*math.sin(t+i) if 0<i<5 else 0)) for t in[2*math.pi*j/12 for j in range(12)]])
        g.strip(sr[::-1],m,True,True); g.add(sr[0],[tuple(range(12))],m); g.add([(a+(P[-1][0]-a)*.06,b+(P[-1][1]-b)*.06,c+.004) for a,b,c in sr[-1]],[tuple(range(12))[::-1]],'coat_fabric_dark'); g.strip([[(P[-1][0]+(a-P[-1][0])*1.05,P[-1][1]+(b-P[-1][1])*1.05,c+dz) for a,b,c in sr[-1]] for dz in(-.002,.032)],m,True,True)
        # lapel and collar
        L=[(s*.004,1.40),(s*.062,1.535),(s*.050,1.560),(s*.085,1.575),(s*.052,1.640),(s*.016,1.642)]; V=[(x,front(x,min(z,1.60))-.010-(.012 if z>1.6 else 0),z) for x,z in L]; g.add(V,[tuple(range(6))[::s]],m); V2=[(x,y+.004,z) for x,y,z in V]; g.strip([V,V2],'coat_fabric_dark')
    s=[(x,front(.004,z)-.0045,z) for z in(1.40,1.25,1.10,.95,.80,.665) for x in(.0035,)]; g.strip([[(p[0]-.0018,p[1],p[2]) for p in s],[(p[0]+.0018,p[1],p[2]) for p in s]],'coat_fabric_dark')
    for z in(1.34,1.19,1.04,.89): g.lathe([(.0,-.0045),(.0075,-.004),(.009,0)],(-.018,front(-.018,z)-.001,z),'print_dark' if z!=1.04 else 'print_mid',9,'Y')
    for (x,z,w,h) in((.105,1.36,.085,.095),(-.115,1.00,.13,.15),(.115,1.00,.13,.15)):   # pockets
        C=[(x-w/2,z+h/2),(x+w/2,z+h/2),(x+w/2,z-h/2+.012),(x+w/2-.012,z-h/2),(x-w/2+.012,z-h/2),(x-w/2,z-h/2+.012)]; y=min(front(a,b) for a,b in C)-.004; V=[(a,y,b) for a,b in C]; g.add(V+[(a,y+.018,b) for a,_,b in V],[(5,4,3,2,1,0)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)],m); g.quad((x-w/2+.004,y-.0008,z+h/2-.014),(x+w/2-.004,y-.0008,z+h/2-.014),(x+w/2-.004,y-.0008,z+h/2-.0125),(x-w/2+.004,y-.0008,z+h/2-.0125),'coat_fabric_dark')
        if z>1.2:
            for i,c in enumerate(('card_blue','red_paint')): g.pipe([(x-.012+.016*i,y+.006,z+.02),(x-.012+.016*i,y+.004,z+h/2+.028-.008*i)],.0038,c,6)
            b=hung(g,x,z-.004,y-.0012,.05,.064,.026,None,2,.5); b.body('paper_white',2,1); b.type('T. HARLAN',0,.0015,.0068,mono=False,align='C',bold=.16,wob=0); b.type('NIGHT TECHNICIAN',0,-.0085,.0034,align='C')
    aged(lambda p,n,su,c: lerp(c,(c[0]*.5,c[1]*.42,c[2]*.30),max(0,min(.75,(.80-p.z)*2.4*(.6+nz(p.x*8,p.y*8,p.z*3))))) if su==11 and p.z<.80 else None)
    col('col_a',(.5,.5,1.86),(0,-.03,.93)); done(g,'coat_stand',6000,views=('front','back'),shots=[shot('coat',(.25,-1.1,1.5),(0,-.1,1.3))])
def waste_bin():
    g=new(.25); prof=[(.108,0),(.112,.006),(.118,.05),(.121,.055),(.1185,.06),(.132,.22),(.135,.225),(.1325,.23),(.1385,.300)]; g.lathe(prof,(0,0,0),'grey_hammer_paint',20,cap=(1,0)); g.lathe([(.1385,.300),(.1425,.302),(.1425,.309),(.137,.309),(.106,.01),(.0,.01)],(0,0,0),'grey_hammer_paint',20); [chips(g,(.139*math.cos(a),.139*math.sin(a),.300),(.139*math.cos(a+.35),.139*math.sin(a+.35),.300),(math.cos(a+.17),math.sin(a+.17),0),(0,0,1),2,.010,.002,seed=int(a*9)) for a in(3.9,4.8,5.3)]
    q=random.Random(6)
    for i,(x,y,z,r) in enumerate(((.03,.04,.235,.048),(-.055,.02,.24,.044),(.015,-.055,.245,.050),(-.02,.01,.305,.045),(.066,-.012,.272,.040),(.235,-.06,.030,.036),(-.215,-.13,.026,.031))): crumple(g,x,y,z,r,i,('paper_white','paper_yellow','paper_white','paper_old','paper_blue','paper_white','paper_old')[i],8,6)
    s=Sheet(g,(-.06,.052,.315),(.8,.5,.15),(-.25,.15,.95),.13,.15,lambda u,v:.012*math.sin(u*40)+.01*math.sin(v*30),3,.4); s.body('paper_white',5,5); s.type('DEAR MOTHER,\nI AM WELL.\nTHE WORK IS',-.055,.045,.0070,gap=2.)
    g.lathe([(.027,0),(.034,.080),(.035,.081),(.033,.079),(.026,.003)],(.105,-.200,.034),'paper_white',10,'X',cap=(1,0)); col('col_a',(.29,.29,.31),(0,0,.155)); done(g,'waste_bin',1600)
def clock_wall():
    """School clock, stopped at 03:20. hand_h, hand_m and hand_s are nodes with their origin on the axle."""
    g=new(.12,low=0); R=.155; g.lathe([(R+.012,0),(R+.014,-.030),(R+.010,-.042),(R+.002,-.046),(R-.004,-.040),(R-.004,-.022)][::-1],(0,0,0),'black_crackle',36,'Y'); s=hung(g,0,0,-.020,0,2*R,2*R,None,4,.8); g.lathe([(R-.002,-.0200),(R*.72,-.0200),(R*.36,-.0200),(0.0001,-.0200)][::-1],(0,0,0),'dial_face',30,'Y')
    aged(lambda p,n,su,c: lerp(c,(c[0]*.62,c[1]*.50,c[2]*.32),max(0,min(.7,(math.hypot(p.x,p.z)/R-.68)*1.6*(.7+nz(p.x*14,p.z*14))))) if p.y<-.0195 and p.y>-.0203 and su==19 else None)
    for k in range(60): a=k*math.pi/30; b=k%5==0; r0,r1=R-.020 if b else R-.013,R-.007; u=(math.sin(a),math.cos(a)); v=(math.cos(a),-math.sin(a)); w=.0021 if b else .0007; s.fill([(u[0]*r+v[0]*w*e,u[1]*r+v[1]*w*e) for r,e in((r0,1),(r1,1),(r1,-1),(r0,-1))],'ink')
    for h in range(1,13): a=h*math.pi/6; s.head(str(h),.034,(R-.040)*math.sin(a),(R-.040)*math.cos(a)-.001,'ink',.012,res=2)
    s.type('ASHMOOR STATION',0,.044,.0062,'ink_soft',align='C'); s.type('ELECTRIC',0,-.052,.0052,'ink_soft',align='C')
    for nm,a,l,t,w,m,y in(('hand_h',100,.078,.016,.0062,'black_crackle',-.026),('hand_m',120,.116,.020,.0044,'black_crackle',-.029),('hand_s',7,.120,.032,.0014,'red_paint',-.032)):
        k=G(); a=math.radians(a); u=(math.sin(a),math.cos(a)); v=(math.cos(a),-math.sin(a)); P=[(u[0]*r+v[0]*e*w,y+d,u[1]*r+v[1]*e*w) for d in(0,.0012) for r,e in((-t,.8),(-t,-.8),(l*.86,-1),(l,-.15),(l,.15),(l*.86,1))]; k.add(P,[tuple(range(6)),tuple(range(11,5,-1))]+[(i,i+6,(i+1)%6+6,(i+1)%6) for i in range(6)],m); k.obj(nm,(0,y,0))
    g.lathe([(0,-.036),(.006,-.035),(.007,-.022)],(0,0,0),'brass',10,'Y'); c=hung(g,0,0,-.0385,0,.3,.3)   # crack across the glass
    [c.ink(P,.0007,'print_white') for P in([(-.02,.148),(-.012,.085),(.022,.030),(.030,-.045),(.075,-.128)],[(-.012,.085),(-.075,.040),(-.146,.030)],[(.022,.030),(.090,.052),(.142,.040)])]
    [screw(g,(x*(R+.007),-.0445,0),(0,-1,0),.0035,'steel') for x in(-1,1)]; [chips(g,((R+.013)*math.cos(a),-.036,(R+.013)*math.sin(a)),((R+.013)*math.cos(a+.3),-.036,(R+.013)*math.sin(a+.3)),(0,-1,0),(math.cos(a+.15),0,math.sin(a+.15)),2,.008,.003,seed=int(a*5)) for a in(3.6,4.9,.7)]; done(g,'clock_wall',2000,wall=True,views=('face','front'))
def sink_unit():
    """Cast-iron sink with a high back, two taps, a trap underneath; years of drops have painted the bowl."""
    g=new(.4); W,D=.66,.48; zr=.86; cy=-.01; y1=D/2; m='enamel'
    L=[rloop(W-.17,D-.17,.05,zr-.235,0,cy),rloop(W-.13,D-.13,.06,zr-.20,0,cy),rloop(W-.08,D-.08,.06,zr-.035,0,cy),rloop(W-.03,D-.03,.06,zr-.020,0,cy),rloop(W,D,.06,zr-.012,0,cy),rloop(W,D,.06,zr-.002,0,cy),rloop(W-.012,D-.012,.055,zr+.004,0,cy),rloop(W-.045,D-.045,.05,zr,0,cy),rloop(W-.075,D-.075,.05,zr-.03,0,cy),rloop(W-.12,D-.12,.05,zr-.17,0,cy),rloop(W-.17,D-.17,.05,zr-.190,0,cy),rloop(.10,.10,.049,zr-.198,0,cy)]; g.strip(L,m,True,True); g.add(L[0],[tuple(range(len(L[0])))[::-1]],m); g.lathe([(.034,.004),(.030,.006),(.024,.002),(0,.001)][::-1],(0,cy,zr-.199),'brass',12); [g.box((.044,.004,.002),(0,cy+k*.011,zr-.196),'black_crackle') for k in(-1,0,1)]
    g.add(rloop(.10,.10,.049,zr-.1985,0,cy),[tuple(range(16))],'brass')
    # the back
    B=[(-W/2+.01,zr-.01),(W/2-.01,zr-.01),(W/2-.01,zr+.24),(W/2-.03,zr+.30),(W/2-.09,zr+.325),(-W/2+.09,zr+.325),(-W/2+.03,zr+.30),(-W/2+.01,zr+.24)]; n=8; f=[(x,y1-.050,z) for x,z in B]; k=[(x*.985,y1-.058,zr+(z-zr)*.985+.002) for x,z in B]; b=[(x,y1,z) for x,z in B]; g.strip([b,f,k][::-1],m,False,True); g.add(k,[tuple(range(n))],m)
    yb=y1-.058
    for s,c in((-1,'print_dark'),(1,'card_red')):   # taps
        x=s*.105; z=zr+.17; g.lathe([(.030,0),(.030,-.006),(.018,-.010)][::-1],(x,yb,z),'brass',12,'Y'); g.pipe([(x,yb,z),(x,yb-.075,z),(x,yb-.105,z-.010),(x,yb-.115,z-.045)],.0125,'brass',9); g.lathe([(.014,-.046),(.016,-.044),(.016,-.030),(.013,-.028)],(x,yb-.115,z),'brass',9,cap=(1,0)); g.lathe([(.014,.005),(.012,.030),(.0075,.034),(.0075,.052)],(x,yb-.058,z),'brass',9); a=.5*s
        [g.pipe([(x-.036*math.cos(a+e),yb-.058-.036*math.sin(a+e),z+.056),(x+.036*math.cos(a+e),yb-.058+.036*math.sin(a+e),z+.056)],.0052,'brass',6) for e in(0,math.pi/2)]; g.lathe([(.009,.052),(.009,.061),(.0,.063)],(x,yb-.058,z),c,8)
    g.box((.10,.004,.034),(0,yb-.002,zr+.255),'sticker_white_paint',b=.001); t=hung(g,0,zr+.255,yb-.0044,0,.1,.03); t.type('WASH HANDS',0,.003,.0072,mono=False,align='C',bold=.15,wob=0); t.type('HOT WATER 18:00 - 22:00',0,-.0095,.0036,align='C')
    g.box((.10,.055,.014),(-.235,yb-.030,zr+.045),m,b=.004); g.box((.058,.032,.017),(-.235,yb-.032,zr+.060),'paper_yellow',b=.007,rot=(0,0,.2))   # soap
    # trap, wall pipes, brackets
    p='steel_worn'; g.lathe([(.032,0),(.032,-.03),(.022,-.035),(.022,-.07)][::-1],(0,cy,zr-.235),'brass',10); g.pipe([(0,cy,zr-.30),(0,cy,zr-.42),(.0,cy+.03,zr-.46),(0,cy+.075,zr-.46),(0,cy+.10,zr-.42),(0,cy+.10,zr-.36),(0,cy+.13,zr-.33),(0,y1,zr-.33)],.021,p,10); [g.lathe([(.027,-.012),(.027,.012)],(0,cy+d,z),p,8,cap=(1,1)) for d,z in((0,zr-.40),(.10,zr-.40))]; g.lathe([(.042,-.004),(.042,0)],(0,y1,zr-.33),p,12,'Y',cap=(1,0))
    for s in(-1,1): x=s*.105; g.pipe([(x,y1-.02,zr-.03),(x,y1-.02,.30),(x,y1,.28)],.009,p,6); g.lathe([(.013,-.02),(.013,.02)],(x,y1-.02,.42),'brass',7,cap=(1,1)); g.box((.034,.006,.010),(x,y1-.046,.42),'brass'); X=s*(W/2-.07); g.box((.022,.30,.035),(X,.075,zr-.245),'black_crackle',b=.004); g.add([(X+d,y1,zr-.26) for d in(-.009,.009)]+[(X+d,y1,.40) for d in(-.009,.009)]+[(X+d,-.05,zr-.26) for d in(-.009,.009)],[(0,2,4),(1,5,3),(2,3,5,4)],'black_crackle')
    q=random.Random(2); [chips(g,(-W/2+.08,-D/2+cy,zr-.004),(W/2-.08,-D/2+cy,zr-.004),(0,-1,0),(0,0,1),5,.016,.004,m,1) for m in('black_crackle',)]; [blot(g,(x,yb-.0002,z),(0,-1,0),r,'rust_spot',8,int(x*99)) for x,z,r in((.26,zr+.10,.010),(-.20,zr+.22,.007),(.02,zr+.06,.006))]
    aged(lambda p,nn,su,c: lerp(c,(.17,.075,.028),max(0,min(.80,1.15*math.exp(-((p.x-.105)/.045)**2)*(p.z<zr+.10)*(p.z>zr-.21)*(p.y>cy-.03)*(nn.z>.2 or nn.y<-.3)+1.0*math.exp(-(math.hypot(p.x,p.y-cy)/.075)**2)*(zr-.21<p.z<zr-.15)))) if su==8 else None)
    # a towel over a rail on the side
    g.pipe([(W/2-.02,-.13,zr-.075),(W/2+.045,-.13,zr-.075),(W/2+.045,.10,zr-.075),(W/2-.02,.10,zr-.075)],.006,p,6); R=[]
    for i in range(9): t=i/8; h=(.30*(1-t*2)-0) if t<.5 else .22*(t*2-1); X=W/2+.045+(.010 if t<.5 else -.010)*(1 if h>.02 else .4)*(-1); R.append([(X+(.009 if t<.5 else -.009)+.006*math.sin(j*1.9+i*.3),-.105+.18*j/8+.008*math.sin(i),zr-.066-h+.008*math.sin(j*1.1)*(i in(0,8))) for j in range(9)])
    g.strip(R,'linen_fabric',True); col('col_a',(W,D,1.1),(0,0,.55)); done(g,'sink_unit',5000,views=('front','face'),shots=[shot('bowl',(.25,-.85,1.45),(0,0,.88))])
def reagent_shelf():
    """Two oak boards on iron brackets; every bottle has its name."""
    g=new(.25,low=0); W,H,D=1.0,.58,.17; q=random.Random(4); g.box((W,.016,.09),(0,-.008,H/2-.045),'wood',cut=.4); [g.box((W,D,.022),(0,-D/2,z),'wood',b=.003,cut=.35) for z in(-.24,.05)]; [g.box((W,.008,.016),(0,-D+.004,z+.034),'brass') for z in(-.24,.05)]; [g.box((.006,.008,.03),(x,-D+.004,z+.022),'brass') for z in(-.24,.05) for x in(-W/2+.01,0,W/2-.01)]
    for x in(-W/2+.06,W/2-.06): g.box((.022,.018,H),(x,-.009,0),'black_crackle',b=.003); [screw(g,(x,-.018,z),(0,-1,0),.0055,'steel_worn') for z in(-.27,-.04,.26)]; [g.pipe([(x,-.012,z-.115),(x,-.07,z-.085),(x,-D+.02,z-.014)],.006,'black_crackle',6) for z in(-.24,.05)]
    G_=('amber_glass','jar_flint_glass','green_glass','amber_glass'); i=0
    for z,X in((-.229,(-.43,-.325,-.21,-.095,.115,.225,.335,.435)),(.061,(-.42,-.29,-.18,.02,.13,.40))):
        for x in X:
            r=q.uniform(.036,.047); h=q.uniform(.15,.205); jar(g,x,-.085+q.uniform(-.012,.012),z,r,h,G_[(i*3+int(z>0))%4],CHEM[i%len(CHEM)],q.uniform(-.3,.3),('bakelite_plastic','cream','bakelite_plastic','red_paint')[i%4],seed=i+1,tm='ink_red' if CHEM[i%len(CHEM)][0] in('ETHER','ACETONE') else 'ink'); i+=1
    # one lies on its side and has run dry; one is missing, its ring is still in the dust
    g.lathe([(.032,0),(.036,.005),(.036,.10),(.033,.113),(.021,.128),(.015,.134),(.015,.146)],(.235,-.075,.061+.036),'jar_flint_glass',11,'X',cap=(1,1)); blot(g,(.35,-.095,.0612),(0,0,1),.030,'ink_coffee',11,2,1.4); s=flat(g,-.065,-.085,.0612); s.ring(0,0,.036,.004,'ink_coffee',k=22); [drip(g,(x,-D-.0006,.058),(0,-1,0),.018,.008,'ink_coffee',seed=k) for k,x in enumerate((.345,.365))]
    b=hung(g,0,H/2-.045,-.0166,0,.26,.05,None,3,.8); b.body('paper_old',3,1); b.type('REAGENTS',0,-.001,.0150,mono=False,align='C',bold=.15,wob=0); b.type('PUT THEM BACK IN ORDER',0,-.0175,.0062,'ink_soft',align='C'); done(g,'reagent_shelf',6000,wall=True,views=('face','front'),shots=[shot('close',(-.25,-.62,-.08),(-.25,0,-.13))])
def slide_box():
    """Flat wooden box of microscope slides, lid open, three slides left out."""
    g=new(.1,low=0); W,D,H=.20,.115,.032; w='wood'; t=.005; g.box((W,D,t),(0,0,t/2),w); [g.box((W,t,H),(0,s*(D/2-t/2),H/2),w,b=.0008) for s in(-1,1)]; [g.box((t,D-2*t,H),(s*(W/2-t/2),0,H/2),w) for s in(-1,1)]; g.box((t,D-2*t,H*.8),(0,0,H*.4),w); [g.box((.0022,.010,H-.006),(sx*(.004+.0077*k+.0035)+0,s*(D/2-t-.004),H/2),'wood_dark',skip='-z') for sx in(-1,1) for k in range(0,12) for s in(-1,1)] if 0 else None
    q=random.Random(7)
    for sx in(-1,1):
        for k in range(12):
            if q.random()<.17: continue
            x=sx*(.0095+.0072*k); y=.0; a=q.uniform(-.09,.09); g.box((.0011,.076,.025),(x,y,t+.0128),'glass',rot=(0,a,0)); g.box((.0014,.020,.0252),(x,-.027,t+.0129),('paper_white','paper_yellow','paper_pink')[k%3],rot=(0,a,0)); g.box((.0013,.008,.008),(x,.012,t+.013),('flesh_a','flesh_b')[k%2],rot=(0,a,0))
    # lid leans back on its hinges
    R=Euler((math.radians(-112),0,0)).to_matrix(); o=Vector((0,D/2+.001,H)); P=lambda x,y,z:o+R@Vector((x,y,z)); 
    def lb(sx,sy,sz,x,y,z): V=[P(x+a*sx/2,y+b*sy/2,z+c*sz/2) for a,b,c in((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]; g.add(V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],w)
    lb(W,D,.005,0,-D/2,.0095); lb(W,.005,.012,0,-.0025,.004); lb(W,.005,.012,0,-D+.0025,.004); [lb(.005,D,.012,s*(W/2-.0025),-D/2,.004) for s in(-1,1)]; [g.lathe([(.0028,-.010),(.0028,.010)],(s*.06,D/2+.002,H),'brass',7,'X',cap=(1,1)) for s in(-1,1)]; g.box((.018,.002,.012),(0,-D/2-.001,H-.007),'brass',b=.0004); g.lathe([(.0022,-.004),(.0022,0)],(0,-D/2-.002,H-.007),'brass_bright',7,'Y',cap=(1,0))
    c=P(0,-D/2,.0068); s=Sheet(g,c,R@Vector((1,0,0)),R@Vector((0,-1,0)),.150,.080,None,2,.6); s.n=-(s.n) if s.n.dot(Vector((0,-1,.3)))<0 else s.n; s.body('paper_old',3,2); s.head('SLIDES 41 - 64',.0125,0,.024,'ink',.012); [s.hand(x,-.068,v,.0068) for x,v in(('41-48  red mold, day 1',.006),('49-56  day 3: it has moved',-.0085),('57-64  do not leave open',-.023))]
    for i,(x,y,a) in enumerate(((-.135,-.095,.5),(-.02,-.105,-.12),(.085,-.098,.25))):
        c_,s_=math.cos(a),math.sin(a); g.box((.076,.026,.0012),(x,y,.0008+.0),'glass',rot=(0,0,a)); f=flat(g,x-c_*.027,y-s_*.027,.0016,a,.022,.026,None,i,.5); f.l=.0002; f.body('paper_white',1,1); f.type(('49','56','61')[i],0,-.002,.0085,'ink_blue',mono=False,align='C',wob=.6,bold=.12); blot(g,(x+c_*.010,y+s_*.010,.0014),(0,0,1),.0068,'flesh_a',10,i,.8)
    done(g,'slide_box',2000,views=('desk','front'))
def mug():
    """Enamel mug: chipped rim, blue edge, coffee dried to a crust."""
    g=new(.08,dust=.1,low=0); r=.041; g.lathe([(.034,0),(.038,.003),(r,.010),(r+.0005,.084)],(0,0,0),'enamel',22,cap=(1,0)); g.lathe([(r+.0005,.084),(r+.0022,.0865),(r+.0010,.089),(r-.0022,.087)],(0,0,0),'card_blue',22); g.lathe([(r-.0022,.087),(r-.0026,.012),(r-.008,.007)],(0,0,0),'enamel',22); g.lathe([(r-.0026,.020),(.016,.019),(0,.0195)],(0,0,0),'water_plain_ink',22)
    for z,k in((.034,1),(.047,2)): s=[(r-.0030,z+.0022*math.sin(j*1.1*k)) for j in range(23)]; g.strip([[( (r-.0031)*math.cos(j*math.pi/11),(r-.0031)*math.sin(j*math.pi/11),z+d+.0022*math.sin(j*2*math.pi/11*k)) for j in range(23)] for d in(.0016,0)],'ink_coffee')
    cable(g,[(r-.002,0,.071),(r+.016,0,.073),(r+.027,0,.061),(r+.027,0,.044),(r+.017,0,.028),(r-.002,0,.022)],.0048,'enamel',7,3); s=Sheet(g,(0,-r-.0006,.044),(1,0,0),(0,0,1),.07,.05,lambda u,v:-(r-math.sqrt(max(1e-8,r*r-u*u)))); s.l=.0003; s.type('NIGHT',0,.006,.0115,'card_blue',mono=False,align='C',bold=.17,wob=0); s.type('SHIFT',0,-.0115,.0115,'card_blue',mono=False,align='C',bold=.17,wob=0)
    for a,z,rr in((-2.2,.079,.0065),(-.9,.010,.0060),(-2.6,.018,.0045),(-1.9,.0855,.004)): n=(math.cos(a),math.sin(a),0); blot(g,((r+.0008)*n[0],(r+.0008)*n[1],z),n,rr,'black_crackle',8,int(z*999),.8,.0006); blot(g,((r+.0008)*n[0],(r+.0008)*n[1],z),n,rr*.55,'rust_spot',7,int(z*99),.8,.0010)
    done(g,'mug',1500,views=('front','desk'))
def telephone_desk():
    """Desk telephone of the sixties: moulded black case, finger wheel, handset on its cradle (node handset), coiled lead."""
    g=new(.15,dust=.35,low=0); m='bakelite_plastic'; L=[]
    for z,y0,y1,w,r in((0,-.112,.108,.202,.024),(.006,-.116,.112,.208,.026),(.026,-.114,.111,.206,.026),(.034,-.108,.110,.203,.026),(.070,-.052,.104,.186,.026),(.100,-.004,.096,.166,.024),(.107,.008,.090,.154,.020),(.109,.018,.082,.140,.016)): L.append(rloop(w,y1-y0,r,z,0,(y0+y1)/2,4))
    g.strip(L,m,True,True); g.add(L[-1],[tuple(range(len(L[-1])))],m); [g.lathe([(.012,0),(.010,.004)],(sx*.075,y,-.0),'rubber',7) for sx in(-1,1) for y in(-.08,.075)]
    # the dial lies on the sloping front
    d=Vector((0,.107,.069)).normalized(); c=Vector((0,-.060,.0665)); s=Sheet(g,c,(1,0,0),d,.2,.2); s.l=0; n=s.n; ring=lambda r,h,k=28:[s.P(r*math.cos(2*math.pi*j/k),r*math.sin(2*math.pi*j/k),h) for j in range(k)]
    g.strip([ring(.062,-.004),ring(.062,.0025),ring(.058,.0042),ring(.045,.0036)],m,True,True); g.strip([ring(.0445,.0036),ring(.0445,.0085),ring(.0425,.0098),ring(.0175,.0098),ring(.0165,.0112),ring(.0155,.0112)],'black_crackle',True,True); g.strip([ring(.0158,.0113,20),ring(.0001,.0113,20)],'paper_old',False,True); s.l=.0118; s.type('NIGHT\nDESK',0,.0012,.0042,align='C',mono=False,bold=.16,wob=0,gap=1.7)
    for i in range(10):
        a=math.radians(60+30*i); u,v=.0305*math.cos(a),.0305*math.sin(a); s.l=.0101; s.fill([(u+.0066*math.cos(k*.628),v+.0066*math.sin(k*.628)) for k in range(10)],'print_mid'); s.l=.0104; s.fill([(u+.0054*math.cos(k*.628)+.0006,v+.0054*math.sin(k*.628)-.0008) for k in range(10)],'bakelite_plastic'); s.l=.0044; s.type(str((i+1)%10),.0515*math.cos(a),.0515*math.sin(a)-.0032,.0070,'sticker_white_paint',mono=False,align='C',bold=.16,wob=0)
    a=math.radians(-12); s.g.pipe([s.P(.055*math.cos(a),.055*math.sin(a),.006),s.P(.046*math.cos(a),.046*math.sin(a),.0135),s.P(.030*math.cos(a-.1),.030*math.sin(a-.1),.0135)],.0016,'chrome_bright',5)
    for sx in(-1,1): g.box((.022,.062,.020),(sx*.045,.050,.114),m,b=.006); [g.box((.020,.012,.026),(sx*.045,.050+e*.030,.130),m,b=.005) for e in(-1,1)]; g.lathe([(.0045,0),(.0045,.006)],(sx*.045,.050,.124),'chrome_bright',7,cap=(0,1))
    h=G(); hz=.150; P=[(-.088,.050,hz+.006),(-.070,.050,hz+.017),(-.040,.050,hz+.022),(.040,.050,hz+.022),(.070,.050,hz+.017),(.088,.050,hz+.006)]; h.pipe(P,.0145,m,10)
    for sx in(-1,1): ax=Vector((sx*.34,0,-1)).normalized(); ex=Vector((0,1,0)); ey=ax.cross(ex); o=Vector((sx*.090,.050,hz+.012)); h.strip([[o+ax*t+(ex*math.cos(2*math.pi*j/16)+ey*math.sin(2*math.pi*j/16))*r for j in range(16)] for t,r in((-.012,.004),(-.008,.016),(.004,.024),(.016,.0275),(.022,.0275),(.025,.024),(.026,.010))],m,True,True); [h.add([o+ax*.0262+ex*(math.cos(k*1.05)*.012+math.cos(q*1.57)*.0014)+ey*(math.sin(k*1.05)*.012+math.sin(q*1.57)*.0014) for q in range(4)],[(0,1,2,3)],'print_mid') for k in range(6)]
    h.obj('handset',(0,.050,hz)); C=[]; A=[Vector(p) for p in((-.098,.050,.140),(-.130,.040,.085),(-.150,.0,.030),(-.175,-.055,.012),(-.160,-.105,.011),(-.125,-.095,.012),(-.104,-.070,.014))]; seg=len(A)-1; N=150
    for i in range(N+1):
        t=i/N*seg; k=min(seg-1,int(t)); f=t-k; p0,p1,p2,p3=A[max(0,k-1)],A[k],A[k+1],A[min(seg,k+2)]; p=.5*((2*p1)+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3); v=((p2-p0)+(2*p0-5*p1+4*p2-p3)*2*f+(3*p1-p0-3*p2+p3)*3*f*f).normalized(); e1=v.cross(Vector((0,0,1)) if abs(v.z)<.9 else Vector((0,1,0))).normalized(); e2=v.cross(e1); a=i*2*math.pi/5; C.append(p+(e1*math.cos(a)+e2*math.sin(a))*.0058)
    g.pipe(C,.0017,'rubber',4); cable(g,[(.03,.110,.010),(.06,.155,.004),(.13,.185,.004),(.16,.24,.004)],.0026,'rubber',5); screw(g,(.0,-.1165,.014),(0,-1,0),.003); done(g,'telephone_desk',5500,views=('front','desk'))
def ashtray():
    g=new(.08,dust=.2,low=0); n=24; w=lambda j,k:(-.006 if j%6==0 and k in(2,3) else 0); g.lathe([(.050,0),(.058,.004),(.063,.026),(.055,.027),(.046,.010),(.030,.0075),(0,.0075)],(0,0,0),'amber_glass',n,cap=(1,0),wave=w); g.lathe([(.040,.0095),(.025,.0115),(0,.0125)],(.004,0,0),'ash_ink',12); q=random.Random(2)
    for i,(x,y,a,z,t) in enumerate(((.052,.0,3.0,.026,-.28),(-.018,.018,.7,.016,.0),(.008,-.022,2.2,.015,.03),(-.012,-.006,4.1,.019,.05),(.020,.012,5.2,.018,.0))):
        d=Vector((math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t))); p=Vector((x,y,z)); L=.020 if i else .034; g.pipe([p-d*.012,p+d*.006],.0040,'butt_paper',7); g.pipe([p+d*.006,p+d*(.006+L*.5),p+d*(.006+L)+Vector((0,0,-.001))],.0039,'paper_white',7); g.pipe([p+d*(.006+L),p+d*(.010+L)],.0038,'ash_ink' if i else 'print_dark',6,r2=.0028)
    g.box((.0022,.040,.0022),(-.01,-.012,.0205),'wood_pale',rot=(.06,0,1.0)); g.box((.0028,.005,.0028),(-.027,-.0235,.0190),'black_crackle',rot=(0,0,1.0)); [blot(g,(.085+.012*k,-.02+.017*(k%2),.0002),(0,0,1),.006-.001*k,'ash_ink',8,k) for k in range(3)]; done(g,'ashtray',1200,views=('front','desk'))
def radio_small():
    """Portable set in a leather case; the needle stands between two stations."""
    g=new(.12,dust=.3,low=0); W,H,D=.25,.165,.078; g.box((W,D,H),(0,0,H/2),'leather',b=.007,cut=.12); y=-D/2; g.box((W-.022,.004,H-.028),(0,y-.001,H/2-.002),'cream_dark_paint',b=.0015,cut=.10); s=hung(g,0,H/2,y-.0032,0,W,H); u0=-W/2+.02
    g.box((W-.030,.003,.072),(0,y-.0035,.052),'mesh_steel',b=.001); [g.box((W-.036,.0016,.0014),(0,y-.0056,.021+.0052*k),'chrome_bright') for k in range(13)]; [g.box((.0014,.0012,.066),(-.10+.0125*k,y-.0053,.052),'chrome_bright') for k in range(17)]
    g.box((.150,.004,.040),(0,y-.003,.122),'black_crackle',b=.001); s.l=.0024; [s.type(t,-.062+.031*k,.0475,.0058,'dial_face',mono=False,align='C',bold=.14,wob=0) for k,t in enumerate(('550','700','900','1200','1600'))]; [s.rule(-.062+.0062*k,.0395,-.062+.0062*k,.0435 if k%5 else .0455,.0005,'dial_face') for k in range(21)]; s.rule(-.066,.0385,.066,.0385,.0006,'dial_face'); s.type('KILOCYCLES',0,.0265,.0046,'dial_face',align='C'); s.l=.0034; s.rule(.0415,.024,.0405,.055,.0011,'ink_red')
    for x,z,t in((-.099,.122,'VOLUME'),(.099,.122,'TUNING')): g.lathe([(.0165,-.004),(.0165,-.013),(.0145,-.0155),(.004,-.0165),(0,-.0165)][::-1],(x,y,z),'chrome_bright',18,'Y'); g.lathe([(.0095,-.0170),(.0002,-.0172)][::-1],(x,y,z),'brass_bright',14,'Y'); [g.box((.0012,.004,.0022),(x+.0165*math.cos(a),y-.009,z+.0165*math.sin(a)),'black_crackle',rot=(0,-a,0)) for a in[k*math.pi/6 for k in range(12)]]; s.l=.0006; s.type(t,x,-.0235+.043,.0038,align='C') if 0 else None
    cable(g,[(-.085,0,H-.002),(-.080,0,H+.022),(-.045,0,H+.046),(0,0,H+.053),(.045,0,H+.046),(.080,0,H+.022),(.085,0,H-.002)],.0065,'leather',7,3); [g.lathe([(.009,-.012),(.009,.012)],(sx*.085,0,H+.002),'brass',8,'Y',cap=(1,1)) for sx in(-1,1)]; g.pipe([(W/2-.018,D/2-.012,H-.01),(W/2+.030,D/2-.004,H+.165)],.0022,'chrome_bright',6); g.lathe([(0,.004),(.0035,.0),(0,-.004)],(W/2+.031,D/2-.004,H+.168),'chrome_bright',6)
    for z in(.012,H-.008):   # stitching
        for k in range(15): x=-W/2+.015+.0157*k; g.quad((x,y-.0006,z),(x+.007,y-.0006,z),(x+.007,y-.0006,z+.0012),(x,y-.0006,z+.0012),'coat_fabric')
    t=hung(g,.062,.018,y-.0072,-.06,.075,.018,None,2,.6); t.body('tape_clear_paper',2,1); t.hand('do not tune!',-.034,-.004,.0078,'ink_red'); marker('at_sound',(0,y,H/2)); done(g,'radio_small',2800,views=('front','face'))
def vent_grille():
    """Louvred air grille; rust, grey fluff, one screw gone and the corner bent out."""
    g=new(.15,low=0); W,H=.52,.36; F=.036; m='cream_dark_paint'; [g.box((W,.012,F),(0,-.006,s*(H/2-F/2)),m,b=.003,cut=.2) for s in(-1,1)]; [g.box((F,.012,H-2*F),(s*(W/2-F/2),-.006,0),m,b=.003,cut=.2) for s in(-1,1)]; g.quad((-W/2+F,-.0008,-H/2+F),(W/2-F,-.0008,-H/2+F),(W/2-F,-.0008,H/2-F),(-W/2+F,-.0008,H/2-F),'plastic_black'); q=random.Random(5); n=10
    for k in range(n):
        z=-H/2+F+.014+(H-2*F-.028)*k/(n-1); b=.35 if k==3 else 0; g.box((W-2*F+.004,.020,.0022),(0,-.0095,z-(.004 if b else 0)),m,rot=(.72+b,0,.0+b*.12),cut=.16)
        for j in range(3): x=q.uniform(-.2,.2); crumple(g,x,-.013,z+.004,q.uniform(.004,.008),k*7+j,'fluff_paper',5,4,.6) if q.random()<.55 else None
    g.box((.010,.006,H-2*F),(0,-.018,0),m)
    for a in(-1,1):
        for b in(-1,1):
            x,z=a*(W/2-F/2),b*(H/2-F/2)
            if a==1 and b==-1: blot(g,(x,-.0121,z),(0,-1,0),.0042,'plastic_black',9,3); blot(g,(x,-.0118,z),(0,-1,0),.010,'rust_spot',9,4); continue
            screw(g,(x,-.012,z),(0,-1,0),.0062,'steel_worn'); drip(g,(x,-.0122,z-.006),(0,-1,0),.012 if b<0 else .05,.007,seed=a+b*2)
    boxchips(g,(W,.012,H),(0,-.006,0),6,.013,.003,3); [drip(g,(x,-.0122,-H/2+F-.002),(0,-1,0),.026,.007,seed=k) for k,x in enumerate((-.15,-.02,.11))]
    V=_bend(g,lambda p:Vector((p.x,p.y-.05*max(0,(p.x-p.z-.30)/.14)**1.6,p.z)) if p.x-p.z>.30 else p); done(g,'vent_grille',2600,wall=True,views=('front','face'))
def _bend(g,f):
    for (m,s),(V,F) in g.d.items(): V[:]=[tuple(f(Vector(v))) for v in V]
def cable_mess():
    """Leads torn out of the machines and left on the floor."""
    g=new(.2,dust=.08); q=random.Random(9)
    def loose(a,b,k,sp,z=.0045): P=[Vector(a)]; [P.append(Vector(a).lerp(Vector(b),i/(k+1))+Vector((q.uniform(-sp,sp),q.uniform(-sp,sp),0))) for i in range(1,k+1)]; P.append(Vector(b)); return [(p.x,p.y,z+(i%3)*z*.9) for i,p in enumerate(P)]
    for i,(a,b,r,m,k) in enumerate((((-.58,.12),(.46,-.24),.0045,'rubber',5),((-.50,-.22),(.52,.18),.0045,'rubber',5),((-.10,.36),(.18,-.36),.0040,'print_mid',4),((.54,-.06),(-.36,.28),.0036,'cream_dark_paint',4))):
        P=loose((*a,0),(*b,0),k,.12,r); cable(g,P,r,m if m!='print_mid' else 'plastic_grey',6,6); d=Vector(P[-1])-Vector(P[-2]); d.z=0; e=Vector(P[-1]); e.z=.011; plug(g,e,d,('plastic_black','cream_dark_paint')[i%2]); d=Vector(P[0])-Vector(P[1]); d.z=0; d.normalize(); p=Vector(P[0])
        [g.pipe([p,p+d*.018+Vector((d.y,-d.x,0))*e_*.010,p+d*.034+Vector((d.y,-d.x,.2))*e_*.016],.0014,c,4) for e_,c in((-1,'card_blue'),(0,'wood_dark'),(1,'card_green'))]
    # a coil of thin electrode leads, held by tape
    for i,c in enumerate(('card_red','card_blue','sticker_yellow_paint','card_green','sticker_white_paint','print_dark')):
        x0,y0=.16+.008*i,.10-.006*i; P=[(x0+(.095+.004*math.sin(j+i))*math.cos(j*.7+i*.2),y0+(.075+.004*math.cos(j*1.3+i))*math.sin(j*.7+i*.2),.006+.0022*((i+j//9)%4)) for j in range(17)]; e=(-.10-.055*i,-.10-.02*(i%3)-.03*i*.3,.003); P+=[(P[-1][0]-.06,P[-1][1]-.07-.012*i,.004),e]; cable(g,P,.0013,c,3,2); g.lathe([(.0055,0),(.0050,.0022),(.002,.0032)],(e[0],e[1],.001),'brass_bright',9,cap=(0,1))
    g.lathe([(.0175,-.010),(.0185,0),(.0175,.010)],(.162+.095,.095,.012),'tape_clear_paper',8,'Y'); g.box((.055,.030,.026),(-.28,-.02,.013),'cream_dark_paint',b=.004,rot=(0,0,.4)); [g.lathe([(.0045,.0265),(.0,.0266)][::-1],(-.28+.014*k*math.cos(.4),-.02+.014*k*math.sin(.4),0),'black_crackle',8) for k in(-1,0,1)]
    t=flat(g,-.02,.22,.0012,.7,.12,.03,lambda u,v:.004+.004*math.sin(u*50),3,.6); t.body('tape_clear_paper',8,1); t.hand('ch. 4 - 6',-.045,-.005,.0105,'ink'); done(g,'cable_mess',5500,views=('desk','front'))
def broken_glass():
    """Splinters of a flask and a pane on the floor: a neck, a curved wall, many flat pieces."""
    g=new(.2,low=0); q=random.Random(12)
    for i in range(46):
        a=q.random()*6.283; d=.36*q.random()**.75; x,y=d*math.cos(a)*1.15,d*math.sin(a)*.85; r=.007+.052*q.random()**2.6*(1.2-d); k=3 if q.random()<.6 else 4; b=q.random()*6.28; tl=q.uniform(-.13,.13)*(r<.03); P=[Vector((x+r*q.uniform(.5,1.35)*math.cos(b+j*6.283/k),y+r*q.uniform(.5,1.35)*math.sin(b+j*6.283/k),0)) for j in range(k)]; z=.0012; T=[(p.x,p.y,z+.0028+abs(tl)*r*(j==0)*3) for j,p in enumerate(P)]; B=[(p[0],p[1],p[2]-.0024) for p in T]
        g.add(T+B,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))],'glass'); g.add(T+B,[(j,j+k,(j+1)%k+k,(j+1)%k) for j in range(k)],'clear_jar')
    n=16; f=[[(r*math.cos(2*math.pi*j/n)*1.,r*math.sin(2*math.pi*j/n),z) for j in range(n+1)] for r,z in((.021,.075),(.018,.071),(.018,.030))]; jag=[(.018+.010*q.random(),.030-.030*q.random()) for _ in range(n)]; jag.append(jag[0]); f.append([(jag[j][0]*math.cos(2*math.pi*j/n),jag[j][0]*math.sin(2*math.pi*j/n),jag[j][1]) for j in range(n+1)]); R=Euler((0,math.radians(82),.6)).to_matrix(); g.strip([[R@Vector(p)+Vector((-.13,.02,.0215)) for p in r] for r in f],'glass',True)   # neck of the flask
    rows=[[(.10+.055*math.cos(t),-.07+.055*math.sin(t),z*(1+.35*math.sin(t*7+1)) if z>.01 else .001) for t in[1.9+j*.22 for j in range(9)]] for z in(0,.022,.046)]; g.strip(rows,'glass',True); g.lathe([(0,.002),(.055,.002),(.056,.007),(.0,.007)],(.10,-.07,0),'glass',18)
    s=flat(g,.02,.10,.0004); [s.fill([(.05*math.cos(k*.45)*(1+.35*math.sin(k*2.1+e))+e*.03,.034*math.sin(k*.45)*(1+.3*math.sin(k*1.7+e))) for k in range(14)],m,.0003+.0002*e) for e,m in enumerate(('ink_coffee','ink_stain'))]; done(g,'broken_glass',1500,views=('desk','front'))
def ceiling_panel_fallen():
    """A ceiling board that came down: broken in two, wet stains, a bent rail and its wire."""
    g=new(.3,dust=0); mat('board_a','C6C1B2','matte'); mat('board_wet','8A7450','matte'); mat('board_core','9B9284','matte'); q=random.Random(4); t=.018; edge=[(-.30,.02),(-.21,-.03),(-.15,.015),(-.05,-.02),(.03,.045),(.12,.01),(.20,.04),(.30,-.01)]
    def half(sg,M):
        P=edge+[(.30,sg*.30),(-.30,sg*.30)]; P=P[::sg] if sg>0 else P[::-1]; P=P if sg>0 else P; n=len(P); T=[M@Vector((x,y,t)) for x,y in P]; B=[M@Vector((x,y,0)) for x,y in P]
        a=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); 
        if a<0: T,B=T[::-1],B[::-1]
        c=sum(T,Vector())/n; g.add(T+[c],[(i,(i+1)%n,n) for i in range(n)],'board_a'); g.add(B,[tuple(range(n))[::-1]],'board_wet'); g.add(T+B,[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],'board_core')
        for i in range(13):
            for j in range(5): x,y=-.27+.045*i,sg*(.27-.045*j); g.add([M@Vector((x+a*.0035,y+b*.0035,t+.0004)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'print_mid',False)
    half(1,Matrix.Translation((.03,.06,.002))@Euler((.0,0,.12)).to_matrix().to_4x4()); half(-1,Matrix.Translation((-.05,-.06,.004))@Euler((-.16,.05,-.18)).to_matrix().to_4x4()@Matrix.Translation((0,0,.0)))
    aged(lambda p,n,s,c: lerp(c,(c[0]*.55,c[1]*.40,c[2]*.24),max(0,min(.85,.9*math.exp(-(((p.x-.10)/.16)**2+((p.y-.20)/.12)**2))+.5*max(0,nz(p.x*7,p.y*7))))) if s==22 else None)
    for i in range(26): a=q.random()*6.28; d=.10+.32*q.random(); r=.006+.020*q.random()**2; x,y=d*math.cos(a),d*math.sin(a)*.9; crumple(g,x,y,r*.45,r,i,('board_a','board_core')[i%2],5,4,.6)
    for i in range(7): blot(g,(q.uniform(-.38,.38),q.uniform(-.34,.34),.0002),(0,0,1),q.uniform(.03,.07),'dust_ink',10,i,.7,.0003+.00005*i)
    P=[(-.46,.30,.004),(-.18,.335,.006),(.12,.33,.030),(.42,.26,.012)]; g.strip([[Vector(p)+Vector((0,-.012,.0)) for p in P],[Vector(p)+Vector((0,.012,.0)) for p in P]],'cream_dark_paint'); g.strip([[Vector(p) for p in P],[Vector(p)+Vector((0,0,.028)) for p in P]],'cream_dark_paint'); cable(g,[(.12,.33,.058),(.16,.30,.12),(.23,.27,.07),(.30,.18,.006),(.26,.06,.024)],.0014,'steel_worn',4); done(g,'ceiling_panel_fallen',1800,views=('front','desk'))
def wheelchair():
    """Folding chair with chrome tubes, green vinyl, spoked wheels. wheel_l and wheel_r turn on their axles."""
    g=new(.4); m='chrome_bright'; X=.215; R=.30; ay,az=.175,R; S=8
    for s in(-1,1):
        x=s*X; g.pipe([(x,.30,.915),(x,.215,.905),(x,.195,.87),(x,.185,.50),(x,.18,.12)],.0115,m,S); g.lathe([(.015,-.075),(.0165,-.02),(.0165,.03),(.014,.036)],(x,.245+.02,.909),'rubber',9,'Y',cap=(1,1)); g.pipe([(x,.185,.50),(x,-.215,.50),(x,-.245,.485),(x,-.255,.45),(x,-.275,.13)],.0115,m,S); g.pipe([(x,.18,.16),(x,-.27,.16)],.0105,m,S); g.pipe([(x,-.215,.50),(x,-.205,.16)],.0105,m,S)
        ax=s*(X+.022); g.pipe([(ax,.185,.62),(ax,.18,.70),(ax,.14,.715),(ax,-.13,.715),(ax,-.17,.70),(ax,-.18,.50)],.0095,m,7); g.box((.040,.27,.030),(ax,-.005,.732),'vinyl_green_leather',b=.010,cut=.14); g.box((.003,.33,.17),(ax-s*.004,.0,.605),m,cut=.2,b=0)   # arm and side plate
        g.pipe([(x,-.275,.16),(x,-.33,.13),(x*.92,-.375,.105)],.0095,m,7); g.box((.155,.115,.010),(s*.118,-.395,.098),'steel_worn',b=.003,rot=(-.14 if s<0 else 1.15,0,0)) if s<0 else g.box((.010,.115,.150),(x*.90,-.392,.165),'steel_worn',b=.003)   # one plate down, one folded up
        cx,cy=x,-.245; g.pipe([(cx,cy+.0,.17),(cx,cy+.02,.125),(cx,cy+.045,.068)],.0085,m,6); [g.box((.003,.022,.075),(cx+e*.018,cy+.045,.088),m) for e in(-1,1)]; g.lathe([(.055,-.011),(.0675,-.010),(.0675,.010),(.055,.011)],(cx,cy+.045,.0675),'rubber',16,'X'); g.lathe([(.008,-.014),(.008,.014)],(cx,cy+.045,.0675),m,8,'X',cap=(1,1)); [g.pipe([(cx,cy+.045+.008*math.cos(a),.0675+.008*math.sin(a)),(cx,cy+.045+.056*math.cos(a),.0675+.056*math.sin(a))],.004,'steel_worn',4,cap=False) for a in[k*math.pi/3 for k in range(6)]]
        w=G(); wx=s*(X+.062); c=(wx,ay,az); w.lathe([(R-.022,-.012),(R-.004,-.0125),(R,-.006),(R,.006),(R-.004,.0125),(R-.022,.012)],c,'rubber',32,'X'); w.lathe([(R-.024,.010),(R-.030,.004),(R-.030,-.004),(R-.024,-.010)][::-1],c,m,32,'X'); w.pipe([(wx+s*.030,ay+(R-.022)*math.cos(k*math.pi/14),az+(R-.022)*math.sin(k*math.pi/14)) for k in range(28)],.0065,m,5,closed=True); w.lathe([(.020,-.024),(.020,.024)],c,m,10,'X',cap=(1,1)); [w.pipe([(wx+s*.0,ay+(R-.026)*math.cos(a),az+(R-.026)*math.sin(a)),(wx+s*.030,ay+(R-.024)*math.cos(a),az+(R-.024)*math.sin(a))],.003,m,4,cap=False) for a in[k*math.pi/3+.2 for k in range(6)]]
        for k in range(24): a=k*math.pi/12; e=(-1 if k%2 else 1)*.018; b=a+(.35 if k%4<2 else -.35); w.pipe([(wx+e,ay+.019*math.cos(b),az+.019*math.sin(b)),(wx,ay+(R-.028)*math.cos(a),az+(R-.028)*math.sin(a))],.0012,'steel_worn',3,cap=False,smooth=False)
        w.obj('wheel_l' if s<0 else 'wheel_r',c); g.pipe([(s*(X-.01),ay,az),(s*(X+.10),ay,az)],.008,'steel_worn',7); g.pipe([(s*(X+.012),-.10,.52),(s*(X+.030),-.12,.60)],.006,'steel_worn',6); g.lathe([(.009,-.02),(.009,.02)],(s*(X+.030),-.12,.612),'rubber',7,cap=(1,1))
    for a,b in((-1,1),(1,-1)): g.pipe([(a*X,-.02+.012*a,.175),(b*(X-.01),-.02+.012*a,.485)],.0100,m,7)
    g.lathe([(.012,-.020),(.012,.020)],(0,-.02,.330),'steel_worn',8,'Y',cap=(1,1)); v='vinyl_green_leather'
    seat=[[(-X+2*X*i/10,-.235+.40*j/8,.505-.055*math.sin(math.pi*i/10)**.8+.004*nz(i*.9,j*.8)) for i in range(11)] for j in range(9)]; g.strip(seat,v,True); g.strip([[ (x,y,z-.007) for x,y,z in r] for r in seat][::-1],'coat_fabric_dark',True); g.strip([[(x,y,z-.007) for x,y,z in seat[0]],seat[0]],v,True)
    bk=[[(-X+2*X*i/10,.190+.045*math.sin(math.pi*i/10)**.8+.004*nz(i,j,2),.53+.345*j/7) for i in range(11)] for j in range(8)]; g.strip(bk,v,True); g.strip([[(x,y+.007,z) for x,y,z in r] for r in bk][::-1],v,True); g.strip([bk[-1],[(x,y+.007,z) for x,y,z in bk[-1]]],v,True)
    for u in(-.12,-.04,.04,.12): i=(u+X)/(2*X); y=.190+.045*math.sin(math.pi*i)**.8; g.quad((u-.0012,y-.0025,.56),(u+.0012,y-.0025,.56),(u+.0012,y-.0025,.85),(u-.0012,y-.0025,.85),'black_crackle')   # seams
    [blot(g,p,(0,-.25,1),r,mm,9,k) for k,(p,r,mm) in enumerate((((.07,-.10,.4555),.030,'mattress_fabric'),((-.09,.02,.463),.015,'mattress_fabric')))]; t=Sheet(g,(0,.243,.79),(-1,0,0),(0,0,1),.20,.045); t.l=.0002; t.type('SLEEP LAB  2',0,-.008,.020,'sticker_white_paint',mono=False,align='C',wob=.1,bold=.16)
    aged(lambda p,n,s,c: lerp(c,(.10,.045,.02),max(0,min(.7,(.35-p.z)*1.8*(.4+nz(p.x*20,p.y*20,p.z*20))))) if s==10 and p.z<.35 else None); col('col_a',(.62,.80,.92),(0,-.03,.46)); done(g,'wheelchair',8000,views=('front','back'),shots=[shot('seat',(.7,-1.0,1.25),(0,0,.55))])
def iv_stand():
    g=new(.35); m='chrome_bright'; 
    for k in range(5): a=k*1.2566+.3; c,s=math.cos(a),math.sin(a); g.pipe([(.02*c,.02*s,.115),(.13*c,.13*s,.10),(.265*c,.265*s,.075)],.0115,'steel_worn',7,r2=.009); g.pipe([(.265*c,.265*s,.080),(.265*c,.265*s,.052)],.007,'steel_worn',6); [g.box((.034,.003,.030),(.265*c+e*-s*.012,.265*s+e*c*.012,.040),'steel_worn',rot=(0,0,a)) for e in(-1,1)]; ex=(-s,c); g.strip([[(.265*c+r*math.cos(j*.5236)*c+ex[0]*w,.265*s+r*math.cos(j*.5236)*s+ex[1]*w,.026+r*math.sin(j*.5236)) for j in range(12)] for r,w in((.018,-.009),(.026,-.008),(.026,.008),(.018,.009))],'rubber',True,True)
    g.lathe([(.030,.095),(.034,.10),(.034,.13),(.020,.145),(.017,.16)],(0,0,0),'steel_worn',12,cap=(1,0)); g.pipe([(0,0,.12),(0,0,1.12)],.0135,m,10); g.lathe([(.0135,1.09),(.020,1.095),(.020,1.135),(.0145,1.14)],(0,0,0),'black_crackle',10,cap=(1,1)); g.pipe([(.018,0,1.115),(.040,0,1.115)],.004,'steel',6); g.lathe([(.012,-.006),(.012,.006)],(.044,0,1.115),'black_crackle',8,'X',cap=(1,1)); g.pipe([(0,0,1.12),(0,0,1.90)],.0085,m,8)
    for s in(-1,1): g.pipe([(0,0,1.885),(s*.08,0,1.915),(s*.125,0,1.900),(s*.135,0,1.870),(s*.120,0,1.850),(s*.105,0,1.862)],.0045,m,6)
    x,z=.118,1.585; g.pipe([(x-.030,0,z+.055),(x-.020,0,z+.215),(x,0,z+.262),(x+.020,0,z+.215),(x+.030,0,z+.055)],.0016,'steel',4); g.lathe([(.0,.215),(.034,.212),(.040,.200),(.041,.085),(.036,.060),(.016,.040),(.0145,.020),(.017,.016),(.017,.004)][::-1],(x,0,z),'glass',16,cap=(0,0)); g.lathe([(.0,.120),(.0385,.120),(.0385,.086),(.034,.062),(.013,.040),(.0125,.02)][::-1],(x,0,z),'saline_ink',14); g.lathe([(.018,-.004),(.018,.012)],(x,0,z),'rubber',10,cap=(1,1)); g.lathe([(.0425,.075),(.0425,.082)],(x,0,z),'steel',16)
    label(g,x,0,z+.140,.041,.062,.062,('SALINE 0.9 %','500 ML','BED 2'),.0078,'paper_white',seed=3); g.lathe([(.003,-.012),(.010,-.016),(.010,-.055),(.003,-.062)][::-1],(x,0,z),'glass',10); cable(g,[(x,0,z-.06),(x+.010,-.02,1.35),(x+.050,-.05,1.08),(x+.045,-.03,.86),(x-.01,-.045,.80),(x-.045,-.035,.92),(x-.055,-.03,1.02)],.0024,'cream_dark_paint',5,5); g.box((.020,.014,.030),(x+.047,-.048,1.09),'sticker_white_paint',b=.003,rot=(0,.15,0)); g.pipe([(x-.055,-.03,1.02),(x-.058,-.028,1.045)],.0035,'card_blue',6); g.pipe([(x-.058,-.028,1.045),(x-.062,-.026,1.080)],.0009,'steel',4)
    g.pipe([(-.010,-.012,1.04),(.03,-.022,1.05)],.003,'tape_clear_paper',4) if 0 else None; col('col_a',(.44,.44,1.9),(0,0,.95)); done(g,'iv_stand',3500,views=('front',),shots=[shot('bottle',(.35,-.85,1.75),(.09,0,1.62)),shot('base',(.5,-1.0,.6),(0,0,.12))])
def _crate(g,x,y,z,W,D,H,a,words,sd,lid=True):
    """Nailed boards on battens; the letters went on with a stencil."""
    q=random.Random(sd); M=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'); k=G(); t=.018; n=max(2,round(H/.15)); h=H/n
    for i in range(n):
        for s in(-1,1): e=q.uniform(-.0025,.0025); k.box((W,t,h-.006),(0,s*(D/2-t/2)+e,h*(i+.5)),'wood_pale' if q.random()<.35 else 'wood',b=.002,skip='+y' if s<0 else '-y'); k.box((t,D-2*t,h-.006),(s*(W/2-t/2)+e,0,h*(i+.5)),'wood_pale' if q.random()<.35 else 'wood')
    for sx in(-1,1): [k.box((.055,t,H),(sx*(W/2-.03),s*(D/2+t/2),H/2),'wood',b=.003) for s in(-1,1)]; [screw(k,(sx*(W/2-.03)+e*.012,-D/2-t,h*(i+.5)+e*.02),(0,-1,0),.0042,'rust_spot','rust_spot') for i in range(n) for e in(-1,1)]; k.box((.10,.012,.03),(0,0,0),'wood') if 0 else None; k.pipe([(sx*W/2,-.07,H*.66),(sx*(W/2+.030),-.05,H*.62),(sx*(W/2+.032),.05,H*.62),(sx*W/2,.07,H*.66)],.008,'mattress_fabric',6)
    k.box((W-.04,D-.04,.012),(0,0,.010),'wood_dark')
    if lid: m=max(3,round(D/.14)); [k.box((W+.004,(D+2*t)/m-.006,t),(0,-D/2-t+(D+2*t)*(i+.5)/m,H+t/2),'wood_pale' if q.random()<.3 else 'wood',b=.002) for i in range(m)]
    s=hung(k,0,0,-D/2-.0030,0,W,H); s.l=.0004
    for t_,u,v,size in words: s.type(t_,u,v,size,'black_crackle',mono=False,align='C',wob=0,bold=.17)
    for (mm,sm),(V,F) in k.d.items(): g.add([M@Vector(p) for p in V],F,mm,sm)
    return M
def crate_stack():
    g=new(.45); _crate(g,-.30,.02,0,.74,.52,.46,.03,[('ASHMOOR STATION',0,.32,.045),('GLASS  40 MM',0,.21,.052),('2 SHEETS',0,.12,.045)],1); _crate(g,.42,-.03,0,.58,.50,.40,-.10,[('RED LAMPS',0,.24,.048),('12 PIECES',0,.14,.040)],2,False); M=_crate(g,-.26,.0,.479,.60,.46,.36,-.07,[('ASHMOOR',0,.255,.052),('THIS SIDE UP',0,.055,.040)],3); s=Sheet(g,M@Vector((0,-.2333,.0)),M.to_3x3()@Vector((1,0,0)),(0,0,1),.6,.36); s.l=.0004
    for e in(-1,1): s.fill([(e*.16-.012,.12),(e*.16+.012,.12),(e*.16+.012,.175),(e*.16+.034,.175),(e*.16,.225),(e*.16-.034,.175),(e*.16-.012,.175)],'black_crackle')
    q=random.Random(5); [g.pipe([(.42+q.uniform(-.24,.24),-.03+q.uniform(-.20,.20),.33),(.42+q.uniform(-.24,.24),-.03+q.uniform(-.20,.20),.37+.05*q.random()),(.42+q.uniform(-.27,.27),-.03+q.uniform(-.24,.24),.36)],.0026,'strap_canvas_fabric' if i%3 else 'paper_yellow',3,cap=False,smooth=False) for i in range(70)]; g.add([(.42+dx,-.03+dy,.33+.02*nz(dx*9,dy*9)) for dx,dy in((-.27,-.21),(.27,-.25),(.25,.21),(-.25,.23))],[(0,1,2,3)],'strap_canvas_fabric')
    for i,(x,y) in enumerate(((.32,-.08),(.45,.02))): g.lathe([(.0,.06),(.022,.055),(.034,.030),(.034,.012),(.020,-.02),(.020,-.05)],(x,y,.395),'vinyl_red_leather',12)   # red lamps in the straw
    g.box((.62,.14,.018),(.60,-.375,.115),'wood',b=.002,rot=(1.15,0,.10)); g.box((.62,.13,.018),(.50,-.33,.010),'wood_pale',b=.002,rot=(0,0,.35)); g.pipe([(.05,-.02,.875),(.17,-.24,.880),(.20,-.26,.900)],.009,'steel_worn',6); g.pipe([(.05,-.02,.875),(.03,.02,.870),(.015,.03,.862)],.009,'steel_worn',6,r2=.004)
    col('col_a',(.80,.58,.87),(-.29,.01,.435)); col('col_b',(.64,.58,.42),(.42,-.03,.21),-.10); done(g,'crate_stack',6000,views=('front','face'))
def _box(g,x,y,z,a,words,sd,lid=True,W=.33,D=.40,H=.26):
    q=random.Random(sd); M=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'); k=G(); c='archive_carton'; dent=q.uniform(.0,.02)
    k.box((W,D,H),(0,0,H/2),c,b=.003,cut=.14,skip='+z' if not lid else ''); 
    if lid: k.box((W+.012,D+.012,.055),(0,0,H-.020),'archive_lid_carton',b=.004,cut=.14)
    else: k.box((W-.008,D-.008,H-.01),(0,0,H/2+.003),'paper_dark',skip='+z')
    V=[(.042*math.cos(t)+(.022 if math.cos(t)>0 else -.022),-D/2-.0009,H*.70+.014*math.sin(t)-.012) for t in[2*math.pi*j/14 for j in range(14)]]; k.add(V,[tuple(range(14))],'plastic_black')   # hand hole
    s=hung(k,.0,H*.35,-D/2-.0006,q.uniform(-.03,.03),.20,.095,None,sd,.7); s.body('paper_white',3,2); s.frame(-.095,-.042,.095,.042,.0010,'ink_red'); s.type(words[0],-.088,.024,.0088,'ink_red',bold=.15,wob=0); [s.hand(t,-.084,.0015-.0225*i,.0165,'ink',bold=.10) for i,t in enumerate(words[1:])]
    if q.random()<.6: k.quad((-.028,-D/2-.0070,H-.045),(.028,-D/2-.0070,H-.045),(.028,-D/2-.0070,H+.004),(-.028,-D/2-.0070,H+.004),'tape_clear_paper') if lid else None
    for (mm,sm),(V,F) in k.d.items():
        P=[Vector(v) for v in V]; P=[Vector((p.x-(dent*(p.z/H) if p.x>W/2-.01 and p.y<-D/2+.06 else 0),p.y+(dent*(p.z/H)*.8 if p.x>W/2-.05 and p.y<-D/2+.02 and mm==c else 0),p.z)) for p in P]; g.add([M@p for p in P],F,mm,sm)
    return M
def filing_boxes():
    """Archive cartons, written on by hand; one is open and somebody has taken a file out."""
    g=new(.35); T='ASHMOOR  FILES'; _box(g,-.36,.02,0,.04,(T,'Subject 1 - 3','1984, closed'),1); _box(g,.0,.0,0,-.03,(T,'Subject 4 - 6','1986, closed'),2); _box(g,-.34,.01,.264,-.06,(T,'Night reports','Jan - Oct 87'),3); _box(g,.385,-.02,0,.09,(T,'Photographs','every room'),5); M=_box(g,.02,-.01,.264,.10,(T,'Subject 7','not closed'),4,False)
    q=random.Random(8); R=M.to_3x3()
    for i in range(13):
        y=-.140+.0240*i; up=.05 if i==4 else q.uniform(-.012,.004); m=('card_blue','paper_brown','card_green','paper_brown','card_red')[i%5]; tl=q.uniform(-.09,.05); 
        if i==5: continue
        o=M@Vector((0,y,.012+up)); k=G(); k.box((.305,.0022,.235),(0,0,.1175),m,rot=(tl,0,0)); k.box((.07,.0022,.016),(-.10+.05*(i%4),-math.sin(tl)*.24,.242),m,rot=(tl,0,0)); k.box((.295,.004,.225),(0,.004,.1165),'paper_white',rot=(tl,0,0)); [g.add([o+R@Vector(v) for v in V],F,mm,sm) for (mm,sm),(V,F) in k.d.items()]
    # the file lies open in front
    g.box((.24,.31,.002),(-.13,-.40,.001),'paper_brown',rot=(0,0,.25)); g.box((.24,.31,.002),(.105,-.338,.002),'paper_brown',rot=(0,.02,.25)); s=flat(g,-.13,-.40,.0030,.27,curl=corner(.21,.297,1,-1,.08,.02),seed=2); s.body(); s.head('SUBJECT 7',.018,0,.112,'ink',.013); s.type('SEE THE FILM.  DO NOT TRUST\nTHE WRITTEN REPORTS OF THIS NIGHT.',-.088,.085,.0050,gap=2.); s.rect(-.05,-.075,.05,.045,'print_white',.0006); s.rect(-.044,-.060,.044,.039,'print_dark',.0010); s.l=.0013; s.fill([(-.030,-.060),(.030,-.060),(.030,.015),(-.030,.015)],'print_mid'); s.l=.0016; [s.fill([(e*.013+.0062*math.cos(k*.785),-.008+.0075*math.sin(k*.785)) for k in range(8)],'print_light') for e in(-1,1)]; [s.fill([(e*.013-.008,-.050),(e*.013+.008,-.050),(e*.013+.0045,-.016),(e*.013-.0045,-.016)],'print_light') for e in(-1,1)]; s.l=.0008; s.hand('two, on one film',-.048,-.095,.0085,'ink_red')
    col('col_a',(1.12,.46,.27),(.0,0,.135)); col('col_b',(.72,.44,.27),(-.16,0,.40)); done(g,'filing_boxes',6000,views=('front','face'),shots=[shot('open',(.1,-.85,.95),(0,-.15,.35))])
T=[coat_stand,waste_bin,clock_wall,sink_unit,reagent_shelf,slide_box,mug,telephone_desk,ashtray,radio_small,vent_grille,cable_mess,broken_glass,ceiling_panel_fallen,wheelchair,iv_stand,crate_stack,filing_boxes]
if __name__=='__main__': run(T)
