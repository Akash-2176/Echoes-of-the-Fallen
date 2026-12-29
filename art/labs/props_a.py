import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from _lab import *
def lab_bench():
    g=new(.6); W=2.4; D=.75; H=.90
    g.box((W-.08,D-.14,.10),(0,.03,.05),'plastic_black',skip='-z'); g.box((W-.02,D-.08,.74),(0,.02,.47),'cab_grey',cut=.6,skip='-z+z')
    n=5; w=(W-.06)/n
    for i in range(n):
        x=-W/2+.03+w*(i+.5)
        if i in(1,4): [drawer(g,x,-D/2+.055,.80-k*.18,w-.02,.165,'cab_green') for k in range(4)]
        else: drawer(g,x,-D/2+.055,.765,w-.02,.13,'cab_green'); g.box((w-.02,.018,.53),(x,-D/2+.055,.415),'cab_green',b=.004); g.box((.016,.014,.10),(x+w*.36,-D/2+.032,.60),'steel',b=.003)
    sx=.82; x0,x1,y0,y1=sx-.20,sx+.20,-.19,.15   # the top is cut out round the basin
    us=[-W/2,-W/2+.008,-.55,0,.35,x0,x1,W/2-.008,W/2]; vs=[-D/2,-D/2+.008,y0,y1,D/2]; zt=lambda x,y: H if abs(x)<W/2-.004 and y>-D/2+.004 else H-.008
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            if us[i]>=x0 and us[i+1]<=x1 and vs[j]>=y0 and vs[j+1]<=y1: continue
            g.quad(*[(x,y,zt(x,y)) for x,y in((us[i],vs[j]),(us[i+1],vs[j]),(us[i+1],vs[j+1]),(us[i],vs[j+1]))],'top_black')
    for a,b in(((-W/2,-D/2),(W/2,-D/2)),((W/2,-D/2),(W/2,D/2)),((W/2,D/2),(-W/2,D/2)),((-W/2,D/2),(-W/2,-D/2))): za,zb=zt(*a),zt(*b); g.quad((*a,H-.036),(*b,H-.036),(*b,H-.008),(*a,H-.008),'top_black')
    g.quad((-W/2,-D/2+.08,H-.036),(W/2,-D/2+.08,H-.036),(W/2,-D/2,H-.036),(-W/2,-D/2,H-.036),'top_black'); B=[rloop(w_,d_,r_,H-z_,sx,-.02) for w_,d_,r_,z_ in((.402,.342,.02,.0),(.396,.336,.03,.012),(.372,.312,.04,.15),(.32,.26,.05,.17),(.06,.06,.029,.176))]; g.strip(B,'enamel',True,True)
    g.box((.44,.02,.02),(sx,-.20,H+.006),'enamel',b=.005); g.box((.44,.02,.02),(sx,.16,H+.006),'enamel',b=.005); [g.box((.02,.36,.02),(sx+s*.21,-.02,H+.006),'enamel',b=.005) for s in(-1,1)]   # sink
    g.pipe([(sx,.22,H),(sx,.22,H+.30),(sx,.19,H+.36),(sx,.10,H+.38),(sx,.04,H+.33)],.012,'brass',7); g.box((.10,.012,.012),(sx,.22,H+.16),'brass')
    for x in(-.75,-.05): g.lathe([(.022,0),(.016,.03),(.012,.09)],(x,.12,H),'brass',8,cap=(0,1)); [g.pipe([(x,.12,H+.075),(x+s*.06,.09,H+.085)],.006,'brass',5) for s in(-1,1)]; g.box((.03,.008,.02),(x,.12,H+.10),'stripe_yellow_paint')
    for x in(-W/2+.04,0,W/2-.04): g.box((.03,.05,.62),(x,.33,H+.31),'steel_worn')
    for z in(H+.26,H+.58): g.box((W,.20,.022),(0,.30,z),'cab_grey',b=.004,cut=.8); g.box((W,.008,.03),(0,.198,z+.024),'steel')
    q=random.Random(8); K=['amber_glass','amber_glass','green_glass','clear_jar','clear_jar','enamel']
    i=0
    for z in(H+.271,H+.591):
        x=-W/2+.12
        while x<W/2-.1:
            r=q.uniform(.030,.050); t=q.random()
            if t<.36: jar(g,x,.29+q.uniform(-.02,.02),z,r,q.uniform(.16,.24),('amber_glass','green_glass','jar_flint_glass')[i%3],CHEM[(i*4+2)%len(CHEM)],q.uniform(-.35,.35),('bakelite_plastic','cream','red_paint')[i%3],seed=i+1,n=9,nu=4); i+=1
            elif t<.70: bottle(g,x,.29+q.uniform(-.02,.03),z,r*.9,q.uniform(.13,.22),q.choice(K))
            x+=r*2+q.uniform(.02,.12)
    # what forty years of work leave behind
    for i in range(n):
        x=-W/2+.03+w*(i+.5); y=-D/2+.046; F=(('GLASS','TUBES','LABELS','CLOTHS') if i==1 else ('KNIVES','NEEDLES','RUBBER','KEYS'))
        if i in(1,4): [holder(g,x,y,.845-k*.18,F[k],.062,.022,seed=k+i) for k in range(4)]; [boxchips(g,(w-.02,.018,.165),(x,-D/2+.055,.80-k*.18),2,.010,.004,k+i*7,'tfflfr') for k in range(4)]
        else:
            holder(g,x,y,.806,('SAFETY','','FILMS','DISHES')[i] if i<4 else '',.075,.022,seed=i); d=(x,-D/2+.055,.415); boxchips(g,(w-.02,.018,.53),d,4,.014,.004,i*3,'tfflfrbf'); g.lathe([(.0085,-.004),(.0085,0)],(x+w*.36,-D/2+.046,.695),'brass',9,'Y',cap=(1,0)); g.box((.0018,.001,.007),(x+w*.36,-D/2+.0415,.695),'black_crackle')
            [g.lathe([(.006,-.022),(.006,.022)],(x-w/2+.013,-D/2+.045,z),'steel_worn',7,cap=(1,1)) for z in(.22,.61)]
    streaks(g,sx-.2,sx+.2,.67,-D/2+.0455,5,.16,.012,'rust_stain',4)
    chips(g,(-W/2,-D/2,H),(W/2,-D/2,H),(0,-1,0),(0,0,1),10,.009,.008,'plastic_grey',3)
    for (x,y,r,m,k) in((-.32,-.16,.055,'ink_coffee',1),(.18,.02,.040,'print_mid',2),(-.98,-.20,.030,'rust_stain',3),(.05,-.24,.022,'print_mid',4)): blot(g,(x,y,H),(0,0,1),r,m,13,k,.75,.0008)
    s=flat(g,.36,-.12,H+.0002); s.ring(0,0,.044,.0035,'print_light',k=20); s.ring(.075,.030,.044,.0030,'print_light',a1=4.,k=14)
    g.lathe([(.034,.005),(.028,.007),(.020,.004),(0,.003)][::-1],(sx,-.02,H-.177),'brass',12); [g.box((.034,.003,.002),(sx,-.02+k*.009,H-.171),'black_crackle') for k in(-1,0,1)]; aged(lambda p,nn,su,c: lerp(c,(.20,.085,.03),max(0,min(.85,(H-.02-p.z)*4*math.exp(-((p.x-sx)/.10)**2)+.8*math.exp(-(math.hypot(p.x-sx,p.y+.02)/.09)**2)))) if abs(p.x-sx)<.21 and .70<p.z<H-.004 and -.2<p.y<.16 else None); g.lathe([(.022,H),(.020,H+.012),(.013,H+.016)],(sx,.22,0),'brass',10)
    for x in(-.75,-.05): card(g,x,H+.10,.1155,.027,.017,'GAS',None,None)
    # a rail of sockets under the shelf with two leads that belong to somebody
    g.box((.62,.045,.055),(-.42,.222,H+.215),'cab_grey',b=.004); [(g.box((.062,.004,.040),(-.66+.12*k,.1985,H+.215),'bakelite_plastic',b=.001),[g.lathe([(.0038,-.0045),(.0001,-.0046)][::-1],(-.66+.12*k+a*.0095,.200,H+.215),'print_mid',7,'Y') for a in(-1,1)]) for k in range(5) if k!=2]
    plug(g,(-.42,.175,H+.215),(0,1,0),'black_crackle'); cable(g,[(-.42,.175,H+.215),(-.42,.150,H+.205),(-.40,.13,H+.08),(-.36,.09,H+.005),(-.22,-.02,H+.005),(-.16,-.16,H+.005),(-.20,-.33,H+.005),(-.21,-.383,H-.03),(-.21,-.392,.60)],.0036,'rubber',5,4)
    s=flat(g,-1.0,-.14,H+.0015,.18,.15,.21,corner(.15,.21,1,-1,.05,.02),6,.6); s.body('paper_yellow'); s.head('BENCH RULES',.0095,0,.082,'ink',.013); s.type('1. WASH YOUR HANDS.\n2. WRITE EVERY DISH DOWN.\n3. NOTHING RED LEAVES THIS ROOM.\n4. IF A DISH IS EMPTY,\n   LOCK THE DOOR FIRST.',-.066,.062,.0044,gap=2.1); s.hand('5. then look up',-.062,-.012,.0085,'ink_red')
    col('col_a',(W,D,1.0),(0,0,.5)); col('col_b',(W,.24,.65),(0,.30,1.2)); done(g,'lab_bench',12700,views=('front','face'),shots=[shot('top',(-.5,-1.5,1.55),(-.55,.05,1.0)),shot('sink',(1.1,-1.2,1.5),(.7,0,.85))])
def glassware():
    g=new(.2,dust=.12,low=0); q=random.Random(2); W='print_white'
    def marks(x,y,r0,z0,r1,z1,n,s=('',),a0=-1.1):   # printed scale on the glass
        for i in range(n):
            t=i/max(1,n-1); r=(r0+(r1-r0)*t)*1.015; z=z0+(z1-z0)*t; w=.42 if i%2==0 else .24; g.strip([[(x+r*math.cos(a0+w*j/3),y+r*math.sin(a0+w*j/3),z+d) for j in range(4)] for d in(-.0006,.0006)],W)
    def flask(x,y,r,liq=None,txt=None,cork=False,n=16):
        if liq: g.lathe([(r*.95,.003),(r*.955,.009),(r*.72,r*.8),(0,r*.8)],(x,y,0),liq,n,cap=(1,0))
        g.lathe([(r*.93,0),(r,.006),(r*.98,.013),(r*.36,r*1.72),(r*.32,r*1.86),(r*.32,r*2.24),(r*.40,r*2.30),(r*.41,r*2.35),(r*.36,r*2.37)],(x,y,0),'glass',n); marks(x,y,r*.94,.02,r*.62,r*1.05,6)
        if cork: g.lathe([(r*.27,r*2.12),(r*.36,r*2.52),(r*.35,r*2.56)],(x,y,0),'cork_carton',10,cap=(0,1))
        if txt: label(g,x,y,r*.52,r*.80,r*1.15,r*.44,txt,.0072,'tape_clear_paper',-.15,3)
    flask(-.28,.02,.055,'liquid_a',('MOLD 3',),True); flask(-.14,.10,.04); flask(.42,-.06,.06,'liquid_b',('OLD COFFEE','NOT MINE'))
    for x,y,r,h,l in((-.38,-.10,.035,.10,.45),(-.05,-.10,.045,.12,.30),(.34,.12,.03,.08,.0)):
        g.lathe([(r*.92,0),(r,.005),(r,h-.004),(r*1.07,h),(r*1.05,h+.0025)],(x,y,0),'glass',16); marks(x,y,r,h*.22,r,h*.84,7)
        if l: g.lathe([(r*.93,.003),(r*.95,h*l),(0,h*l)],(x,y,0),'liquid_a' if x<-.2 else 'saline_ink',14,cap=(1,0))
    g.pipe([(-.055,-.095,.012),(-.012,-.070,.20)],.0028,'glass',6)   # stirring rod
    for z in(.09,.02): g.box((.26,.06,.012),(.12,.02,z),'wood',b=.002)
    [g.box((.012,.06,.105),(.12+s*.125,.02,.0525),'wood',b=.002) for s in(-1,1)]
    for i in range(6):
        x=.02+i*.04; g.lathe([(.0115,.0965),(.0085,.0967)],(x,.02,0),'wood_dark',9)
        if i==3: continue
        g.lathe([(.001,.018),(.006,.021),(.008,.027),(.0085,.150),(.0105,.153)],(x,.02,0),'glass',9); g.lathe([(.001,.020),(.0068,.028),(.0068,.05+.012*(i%3)),(0,.05+.012*(i%3))],(x,.02,0),('liquid_a','liquid_b','flesh_dark')[i%3],7); label(g,x,.02,.122,.0085,.013,.016,(str(i+1),),.0085,'paper_white',0,i,nu=3)
    # burner: foot, tube with its collar, two air holes, hose pushed over the ribbed inlet
    bx,by=-.20,-.12; g.lathe([(.046,0),(.048,.004),(.044,.012),(.020,.018),(.012,.024)],(bx,by,0),'steel_worn',16,cap=(1,0)); g.lathe([(.0115,.024),(.0115,.034),(.0088,.036),(.0088,.128),(.0105,.131),(.0105,.137),(.0082,.138)],(bx,by,0),'brass',12); g.lathe([(.0118,.040),(.0122,.041),(.0122,.056),(.0118,.057)],(bx,by,0),'chrome_bright',12); blot(g,(bx+.002,by-.0123,.0485),(0,-1,0),.0042,'black_crackle',8,1); g.pipe([(bx,by,.029),(bx-.036,by-.014,.029)],.0042,'brass',7); cable(g,[(bx-.022,by-.009,.029),(bx-.055,by-.025,.022),(bx-.10,by-.045,.009),(bx-.16,by-.06,.008)],.0062,'rubber',7,4)
    s=flat(g,.16,-.14,.0022,.3,curl=corner(.21,.297,1,1,.08,.022),seed=5,old=.4); s.body(); s.head('CULTURE 3',.0105,-.092,.118,'ink',.012,'LEFT'); s.table(-.092,.103,(.030,.060,.092),(('DAY','SIZE MM','SEEN'),('1','2','red'),('2','6','red, warm'),('3','19','leans to window'),('4','44','leans to me'),('5','-','dish is empty')),.0125,.0052,hand=(0,1,2)); s.hand('where did it go?',-.05,-.02,.0095,'ink_red',rot=.08); s.ring(.05,-.09,.034); g.pipe([(.10,-.16,.0065),(.205,-.105,.0065)],.0034,'sticker_yellow_paint',6); g.pipe([(.205,-.105,.0065),(.214,-.1003,.0065)],.0034,'wood_pale',6,r2=.0008); g.pipe([(.100,-.16,.0065),(.094,-.1631,.0065)],.0035,'brass',6)
    blot(g,(.33,.02,.0002),(0,0,1),.030,'ink_coffee',12,3,.7); done(g,'glassware',5000,views=('front','desk'))
def microscope():
    """Black stand of the fifties: horseshoe foot, curved arm, turret with three lenses, stage with clips, mirror."""
    g=new(.18,dust=.2,low=0); m='bakelite_plastic'; c='chrome_bright'
    foot=[(-.034,-.118),(-.058,-.112),(-.066,-.090),(-.072,.040),(-.060,.080),(-.030,.095),(.030,.095),(.060,.080),(.072,.040),(.066,-.090),(.058,-.112),(.034,-.118),(.026,-.100),(.026,.010),(.012,.028),(-.012,.028),(-.026,.010),(-.026,-.100)][::-1]
    n=len(foot); R=[[(x*k,(y+.01)*k-.01,z) for x,y in foot] for k,z in((1.,0),(1.02,.004),(1.02,.017),(.96,.023))]; g.strip(R,m,True); 
    top=R[-1]; g.add(top,[tuple(range(n))],m,False); g.box((.040,.050,.050),(0,.062,.045),m,b=.008)
    # arm: a flat curved casting
    A=[(.075,.050),(.098,.090),(.104,.150),(.098,.205),(.078,.250),(.045,.280),(.010,.292)]; B=[(.040,.055),(.062,.095),(.068,.150),(.062,.196),(.046,.228),(.022,.248),(.000,.256)]
    for i in range(6): a0,a1,b0,b1=A[i],A[i+1],B[i],B[i+1]; w=.013; g.add([(s*w,*p) for s in(-1,1) for p in(a0,a1,b1,b0)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7)],m,False)
    for s in(-1,1): g.lathe([(.021,-.007),(.0235,-.005),(.0235,.005),(.021,.007)],(s*.033,.082,.100),c,18,'X',cap=(1,1)); g.lathe([(.0125,-.006),(.014,-.004),(.014,.004),(.0125,.006)],(s*.029,.085,.066),c,14,'X',cap=(1,1)); g.pipe([(0,.082,.100),(s*.033,.082,.100)],.006,'steel_worn',7); g.pipe([(0,.085,.066),(s*.029,.085,.066)],.004,'steel_worn',7); [g.box((.0105,.002,.0014),(s*.033,.082+.0236*math.cos(a),.100+.0236*math.sin(a)),'steel_dark',rot=(a,0,0)) for a in[k*.5236 for k in range(12)]]
    # stage
    g.box((.115,.112,.009),(0,-.030,.122),m,b=.002); g.box((.03,.07,.022),(0,.028,.112),m,b=.004); g.lathe([(.0125,.1268),(.0001,.1269)][::1],(0,-.045,0),'dial_face',12); g.box((.076,.026,.0012),(.006,-.045,.1275),'glass'); g.box((.020,.0262,.0014),(-.022,-.045,.1276),'paper_white'); blot(g,(.004,-.045,.1284),(0,0,1),.0065,'flesh_a',9,2,.8,.0004)
    for s in(-1,1): cable(g,[(s*.045,.004,.1275),(s*.043,-.015,.1325),(s*.034,-.045,.1290),(s*.030,-.052,.1310)],.0022,c,5,3); g.lathe([(.005,.1265),(.005,.1315),(.003,.133)],(s*.045,.006,0),c,8)
    # body tube, turret, lenses, eyepiece on one leaning axis
    ax=Vector((0,.50,.866)).normalized(); o=Vector((0,-.030,.232)); ex=Vector((1,0,0)); ey=ax.cross(ex)
    def turn(P,o,ax,mm,n=16,e1=ex):
        e2=ax.cross(e1); g.strip([[o+ax*t+(e1*math.cos(2*math.pi*j/n)+e2*math.sin(2*math.pi*j/n))*r for j in range(n)] for t,r in P],mm,True,True)
    g.box((.044,.074,.044),(0,-.013,.264),m,b=.006); turn([(-.010,.016),(.0,.021),(.030,.021),(.034,.0175)],o+ax*.062,ax,c); turn([(.0,.0165),(.070,.0165)],o+ax*.094,ax,m); turn([(0,.0185),(.007,.0185),(.0071,.0150),(.030,.0150),(.034,.0160),(.043,.0160),(.045,.013),(.0445,.0075)],o+ax*.160,ax,c); turn([(.0440,.0076),(.0442,.0002)],o+ax*.160,ax,'glass_dark_ink')
    t=Vector((0,-.030,.243)); turn([(0,.004),(0,.026),(-.006,.028),(-.013,.024),(-.016,.010)][::-1],t,Vector((0,.12,1)).normalized(),c,18)
    for (dx,dy,L,cc) in((0,-.012,.074,'card_red'),(.021,.016,.055,'sticker_yellow_paint'),(-.021,.016,.046,'card_blue')):
        d=Vector((dx*.75,-.004+dy*.55,-.050)).normalized(); e1=d.cross(Vector((0,1,0))).normalized(); p=t+Vector((dx*.55,dy*.55-.002,-.012)); turn([(0,.0085),(L*.34,.0085),(L*.36,.0098),(L*.62,.0098),(L*.66,.0078),(L*.86,.0072),(L*.98,.0045),(L,.003)],p,d,c,12,e1); turn([(L*.42,.0100),(L*.50,.0100)],p,d,cc,12,e1)
    # mirror in its fork under the stage
    M=Euler((math.radians(-38),0,0)).to_matrix(); o2=Vector((0,-.045,.066)); 
    for z0,mm,rr in((.0021,'mirrorface_ink',.020),(0,c,.0235)): turn([(-.002 if mm==c else z0,.0005 if mm!=c else .0235),(z0,rr)],o2,M@Vector((0,-.2,1)).normalized(),mm,16) if mm==c else turn([(z0,.020),(z0,.0004)],o2,M@Vector((0,-.2,1)).normalized(),mm,16)
    g.pipe([(-.026,-.045,.066),(-.022,-.045,.050),(0,-.045,.042),(.022,-.045,.050),(.026,-.045,.066)],.0028,c,6); g.pipe([(0,-.045,.042),(0,-.02,.040),(0,.05,.045)],.005,c,7)
    chips(g,(-.036,-.113,.020),(-.066,-.106,.020),(-.2,-1,0),(0,0,1),3,.006,.002,'brass_bright',4); chips(g,(-.057,-.086,.1265),(.057,-.086,.1265),(0,-1,0),(0,0,1),5,.005,.001,'brass_bright',6); done(g,'microscope',3200,views=('front','desk'),shots=[shot('close',(.24,-.34,.30),(0,-.01,.17))])
def centrifuge():
    """Bench centrifuge: cream steel drum on a foot, lid with a latch, speed knob, clock and lamp."""
    g=new(.25,dust=.25,low=.05); m='cream'; g.lathe([(.196,.006),(.203,.012),(.205,.030),(.205,.176),(.203,.184)],(0,0,.02),m,28,cap=(1,0)); g.lathe([(.2035,.184),(.2075,.186),(.2075,.196),(.2035,.198)],(0,0,.02),'rubber',28); g.lathe([(.203,.198),(.200,.215),(.188,.236),(.160,.254),(.110,.268),(.060,.273)],(0,0,.02),m,28); g.lathe([(.060,.273),(.056,.2765),(.030,.279),(.0001,.280)],(0,0,.02),'chrome_bright',20); g.lathe([(.014,.279),(.011,.290),(.024,.300),(.027,.310),(.024,.320),(.012,.325),(0,.326)],(0,0,.02),'bakelite_plastic',14)
    # glass eye in the lid
    ax=Vector((0,-.32,1)).normalized(); o=Vector((0,-.110,.2865)); ex=Vector((1,0,0)); ey=ax.cross(ex); ring=lambda r,h,k=16:[o+ax*h+(ex*math.cos(2*math.pi*j/k)+ey*math.sin(2*math.pi*j/k))*r for j in range(k)]; g.strip([ring(.030,-.012),ring(.030,.004),ring(.023,.005),ring(.022,.001)],'chrome_bright',True,True); g.strip([ring(.0225,.0015),ring(.0003,.0018)],'glass_dark_ink',True,True)
    # latch and hinge
    for s,y in((1,-.206),): g.box((.030,.010,.050),(0,-.2075,.206),'steel_worn',b=.002); g.box((.020,.016,.012),(0,-.214,.222),'chrome_bright',b=.003); [screw(g,(k*.009,-.2125,.190),(0,-1,0),.003) for k in(-1,1)]
    g.box((.09,.018,.030),(0,.206,.208),'steel_worn',b=.003); g.lathe([(.007,-.050),(.007,.050)],(0,.215,.222),'steel_worn',9,'X',cap=(1,1))
    # control box
    g.box((.25,.055,.112),(0,-.192,.084),m,b=.007); y=-.2195; g.box((.232,.003,.096),(0,y-.0005,.084),'grey_hammer_paint',b=.001); [screw(g,(a*.109,y-.002,.084+b*.041),(0,-1,0),.0034) for a in(-1,1) for b in(-1,1)]; s=hung(g,0,.084,y-.0021,0,.23,.095); s.l=.0002
    for i in range(11):   # speed scale
        a=math.radians(225-27*i); s.ink([(-.055+.0275*math.cos(a),-.006+.0275*math.sin(a)),(-.055+(.034 if i%2==0 else .031)*math.cos(a),-.006+(.034 if i%2==0 else .031)*math.sin(a))],.0011,'sticker_white_paint')
        if i%2==0: s.type(str(i//2),-.055+.0395*math.cos(a),-.006+.0395*math.sin(a)-.0026,.0052,'sticker_white_paint',mono=False,align='C',bold=.16,wob=0)
    s.type('SPEED x 1000',-.055,-.0425,.0048,'sticker_white_paint',mono=False,align='C',bold=.15,wob=0); g.lathe([(.022,0),(.022,-.004),(.0175,-.006),(.0165,-.020),(.0145,-.022),(0,-.022)][::-1],(-.055,y-.002,.078),'bakelite_plastic',18,'Y'); g.box((.0018,.001,.014),(-.0615,y-.0245,.0845),'sticker_white_paint',rot=(0,-.75,0)); [g.box((.0018,.012,.002),(-.055+.0172*math.cos(a),y-.014,.078+.0172*math.sin(a)),'bakelite_plastic',rot=(0,-a,0)) for a in[k*.5236 for k in range(12)]]
    g.lathe([(.024,0),(.0245,-.006),(.022,-.008)][::-1],(.022,y-.002,.092),'chrome_bright',20,'Y'); g.lathe([(.0222,-.0055),(.0002,-.0056)][::-1],(.022,y-.002,.092),'dial_face',20,'Y'); t=hung(g,.022,.092,y-.0077,0,.05,.05); t.l=.0002
    for i in range(12): a=i*math.pi/6; t.ink([(.0165*math.cos(a),.0165*math.sin(a)),(.0200*math.cos(a),.0200*math.sin(a))],.0008,'ink')
    t.type('MIN',0,-.0105,.0040,align='C',mono=False,wob=0); t.ink([(0,0),(-.0095,.0125)],.0014,'ink_red',.0005); g.lathe([(.0036,-.009),(.0032,-.010),(0,-.010)][::-1],(.022,y-.002,.092),'brass',8,'Y')
    g.lathe([(.0115,0),(.0115,-.004),(.0085,-.006),(.0075,-.011),(0,-.013)][::-1],(.080,y-.002,.100),'vinyl_red_leather',12,'Y'); s.type('RUN',.080,-.0045,.0055,'sticker_white_paint',mono=False,align='C',bold=.15,wob=0); g.box((.020,.004,.026),(.080,y-.003,.055),'black_crackle',b=.001); g.box((.010,.010,.016),(.080,y-.007,.058),'print_light',b=.002,rot=(-.35,0,0)); s.type('ON',.0975,-.022,.0045,'sticker_white_paint',mono=False,align='C',wob=0); s.type('OFF',.0985,-.037,.0045,'sticker_white_paint',mono=False,align='C',wob=0); s.type('4000 RPM MAX',.030,-.0425,.0048,'sticker_white_paint',mono=False,align='C',bold=.15,wob=0)
    label(g,0,0,.158,.2055,.105,.018,('CLOSE LID BEFORE START',),.0062,'sticker_white_paint',.72,4,.5,nu=9); l=label(g,0,0,.130,.2058,.075,.028,('squeaks at 3,','do not worry'),.0098,'tape_clear_paper',-.75,5,.5,tm='ink_blue',nu=8)
    [g.lathe([(.024,0),(.021,.026)],(.14*math.cos(a),.14*math.sin(a),0),'rubber',10,cap=(1,0)) for a in(.8,2.35,3.9,5.5)]; cable(g,[(.05,.19,.06),(.07,.215,.02),(.16,.23,.004),(.215,.13,.004),(.225,.02,.004)],.0036,'rubber',6,5); plug(g,(.225,.02,.011),(0,-1,0))
    q=random.Random(3)
    for i in range(9): a=q.uniform(-2.9,-.25); z=q.choice((.034,.200,.200,.18+q.random()*.03)); r=.2062; blot(g,(r*math.cos(a),r*math.sin(a),z),(math.cos(a),math.sin(a),0),q.uniform(.004,.010),('bare_steel','rust_spot')[i%2],8,i,.7)
    boxchips(g,(.25,.055,.112),(0,-.192,.084),4,.007,.007,5); done(g,'centrifuge',4000,views=('front','desk'),shots=[shot('panel',(.10,-.62,.24),(0,-.2,.12))])
def terminal():
    g=new(.35); g.box((.44,.36,.05),(0,.05,.03),'cream',b=.01); V=[(-.21,-.12,.06),(.21,-.12,.06),(.20,.20,.06),(-.20,.20,.06),(-.21,-.09,.40),(.21,-.09,.40),(.16,.22,.34),(-.16,.22,.34)]
    g.add(V,[(4,5,6,7),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,1,5,4)],'cream'); a=math.atan2(.03,.34)
    P=lambda u,v,w:(u,-.105+v*.088-w,.23+v)   # the slanted front
    for u0,u1,v0,v1 in((-.185,.105,.125,.15),(-.185,.105,-.145,-.12),(-.185,-.16,-.12,.125),(.08,.105,-.12,.125)): g.add([P(u0,v0,.012),P(u1,v0,.012),P(u1,v1,.012),P(u0,v1,.012),P(u0,v0,-.01),P(u1,v0,-.01),P(u1,v1,-.01),P(u0,v1,-.01)],[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'plastic_black')
    n=6; rows=[[P(-.16+.24*i/n,-.12+.245*j/n,.010*(1-(2*i/n-1)**2)*(1-(2*j/n-1)**2)+.004) for i in range(n+1)] for j in range(n+1)]; g.strip(rows,'screen_glass',True)
    for k in range(3): knob(g,P(.145,.08-.05*k,0),'plastic_black',.012,.02)
    g.box((.05,.006,.07),P(.145,-.10,.002),'plastic_black',rot=(-a,0,0)); g.add([(-.22,-.36,.012),(.22,-.36,.012),(.22,-.17,.012),(-.22,-.17,.012),(-.215,-.355,.03),(.215,-.355,.03),(.215,-.175,.055),(-.215,-.175,.055)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'cream')
    for r in range(5):
        for c in range(13): x=-.185+.0295*c+.006*(r%3); g.box((.024,.024,.012),(x,-.33+.031*r,.040+.0042*r),'plastic_grey' if (c in(0,12) or r==4) else 'plastic_black',rot=(.13,0,0),skip='-z') if r else (g.box((.20,.022,.012),(0,-.332,.038),'plastic_black',rot=(.13,0,0),skip='-z') if c==6 else None)
    y=-.3605
    [g.box((.0022,.09,.0022),(-.150+.0125*k,.13,.366-.0),'black_crackle',rot=(-.19,0,0)) for k in range(25)]; n1=Vector((0,-.96,.088)).normalized()
    for k,tx in enumerate(('BRIGHT','FOCUS','LINE')): t=Sheet(g,P(.145,.054-.05*k,.0006),(1,0,0),(0,.088,1),.05,.02); t.l=.0005; t.type(tx,0,0,.0048,'ink',mono=False,align='C',bold=.16,wob=0)
    t=Sheet(g,P(-.10,.158,.0008),(1,0,0),(0,.088,1),.2,.02); t.l=.0003; t.type('DATA STATION 2',-.080,-.003,.0070,'ink',mono=False,bold=.17,wob=0)
    [screw(g,P(u,v,.012),tuple(n1),.0034) for u in(-.173,.093) for v in(-.133,.138)]; t=Sheet(g,P(.146,-.098,.0060),(1,0,0),(0,.088,1),.05,.07); t.l=.0004; t.type('ON',0,.014,.0055,'sticker_white_paint',mono=False,align='C',wob=0); t.type('OFF',0,-.020,.0055,'sticker_white_paint',mono=False,align='C',wob=0)
    K=('','ASDFGHJKL;:','QWERTYUIOP@','1234567890-','ZXCVBNM,./'); K={1:'ZXCVBNM,./',2:'ASDFGHJKL;:',3:'QWERTYUIOP@',4:'1234567890-'}
    for r,row in K.items():
        for c,ch in enumerate(row[:11],1): x=-.185+.0295*c+.006*(r%3); t=Sheet(g,(x,-.33+.031*r,.0463+.0042*r),(1,0,0),(0,1,.13),.02,.02); t.l=.0004; t.type(ch,0,-.0035,.0078,'ink' if r==4 else 'sticker_white_paint',mono=False,align='C',bold=.15,wob=0)
    blot(g,(.13,-.20,.0525),(0,-.13,1),.016,'ink_coffee',9,2,.7,.0004); s=Sheet(g,P(.02,.172,.0045),(1,0,-.06),(0,.088,1),.11,.035,None,4,.5); s.body('paper_yellow',2,1); s.hand('do not type its name',-.050,-.002,.0072,'ink_red')
    boxchips(g,(.44,.36,.05),(0,.05,.03),4,.008,.010,3,'flfr'); cable(g,[(.10,-.175,.030),(.13,-.15,.02),(.16,-.135,.028)],.0045,'rubber',6,4); cable(g,[(-.12,.215,.05),(-.12,.245,.03),(-.08,.255,.005),(.06,.258,.005)],.0045,'rubber',6,4); marker('at_sound',(0,-.1,.25))
    s=G(); s0=s; s=Sheet(s0,P(-.04,.0025,.0160),(1,0,0),(0,.088,1),.24,.24); s.l=.0006; [s.type(l,-.098,.088-.0235*k,.0086,'screen_ink_glow',mono=True,bold=.13,wob=0) for k,l in enumerate(('ASHMOOR SLEEP LAB','NIGHT 30','','SUBJECT 7   ASLEEP','CHAIRS      8','CHAIRS      8','CHAIRS      7')) if l]; s.rect(-.098,-.092,-.090,-.080,'screen_ink_glow'); s=s0; [s.quad(P(-.145,.09-.028*k,.0158),P(-.145+w,.09-.028*k,.0158),P(-.145+w,.099-.028*k,.0158),P(-.145,.099-.028*k,.0158),'screen_ink_glow') for k,w in enumerate(())]; s.obj('text',(0,0,0)); done(g,'terminal',4000,views=('front','desk'),shots=[shot('screen',(.02,-.62,.36),(-.02,-.1,.2))])
def tape_recorder():
    g=new(.3); W=.46; D=.20; H=.42; g.box((W,D,H),(0,.02,H/2+.01),'wood_dark',b=.008,cut=.3); y=-.085; g.box((W-.03,.012,H-.03),(0,y,H/2+.01),'steel_worn',b=.004); g.box((W-.03,.008,.13),(0,y-.006,.085),'plastic_black')
    for s in(-1,1): g.lathe([(.022,-.03),(.022,0)],(s*.105,y-.004,.30),'steel_dark',10,'Y',cap=(1,0))
    g.box((.10,.03,.05),(0,y-.02,.175),'plastic_black',b=.006); [g.lathe([(.008,-.035),(.008,0)],(x,y-.004,z),'steel',8,'Y',cap=(1,0)) for x,z in((-.09,.185),(.09,.185),(-.18,.20),(.18,.20))]
    g.pipe([(-.18,y-.03,.23),(-.18,y-.03,.205),(-.09,y-.03,.178),(0,y-.036,.150),(.09,y-.03,.178),(.18,y-.03,.205),(.18,y-.03,.23)],.003,'book_a',4)
    for k in range(5): g.box((.045,.016,.028),(-.11+.055*k,y-.016,.05),('plastic_grey','plastic_grey','plastic_grey','red_paint','plastic_grey')[k],b=.003)
    for s in(-1,1): gauge(g,(s*.165,y-.008,.095),.032,222)
    for nm,s,full in(('reel_l',-1,1),('reel_r',1,.55)):
        r=G(); c=(s*.105,y-.028,.30); r.lathe([(.03,.006),(.035+.052*full,.006),(.035+.052*full,-.006),(.03,-.006)],c,'book_a',20,'Y')
        for sd in(-.008,.008):
            r.lathe([(.082,sd-.0012),(.095,sd-.0012),(.095,sd+.0012),(.082,sd+.0012),(.082,sd-.0012)],c,'steel',22,'Y'); r.lathe([(.012,sd-.0012),(.034,sd-.0012),(.034,sd+.0012),(.012,sd+.0012)],c,'steel',14,'Y')
            for k in range(3): a=k*2.094+.3; r.pipe([(c[0]+.03*math.cos(a),c[1]+sd,c[2]+.03*math.sin(a)),(c[0]+.086*math.cos(a),c[1]+sd,c[2]+.086*math.sin(a))],.009,'steel',4)
        a=card(r,c[0]+.010,c[2]+.052,c[1]-.0070,.036,.013,('NO 7','TAKE UP')[s>0],None,'paper_white',seed=2); r.lathe([(.008,-.016),(.0105,-.014),(.0105,-.008)],c,'chrome_bright',10,'Y',cap=(1,0)); r.obj(nm,c)
    p=y-.0105; s=hung(g,0,.085,p,0,W-.03,.13); s.l=.0003
    for k,t in enumerate(('BACK','STOP','PLAY','REC','ON')): s.type(t,-.11+.055*k,-.058,.0062,'sticker_white_paint',mono=False,align='C',bold=.16,wob=0)
    for k,a in(-1,'LEFT EAR'),(1,'RIGHT EAR'): s.type(a,k*.165,-.054,.0052,'sticker_white_paint',mono=False,align='C',bold=.15,wob=0)
    g.box((.062,.004,.022),(-.055,p-.001,.118),'bakelite_plastic',b=.001); c=hung(g,-.055,.118,p-.0032,0,.06,.02); [(c.rect(-.026+.0135*i,-.008,-.0145+.0135*i,.008,'dial_face',.0002),c.type(d,-.0202+.0135*i,-.0052,.0105,'ink',mono=False,align='C',bold=.15,wob=0,l=.0005)) for i,d in enumerate('0320')]
    f=y-.0062; s=hung(g,0,.21,f,0,W,H); s.l=.0004; s.type('TWO TRACK RECORDER',0,.183,.0078,'ink',mono=False,align='C',bold=.16,wob=0); [screw(g,(a*(W/2-.028),f,b),(0,-1,0),.0048) for a in(-1,1) for b in(.032,.405)]; [screw(g,(a*.030,y-.0352,.175),(0,-1,0),.0030) for a in(-1,1)]
    n=card(g,.004,.200,y-.0355,.088,.020,'NIGHT 30',None,'tape_clear_paper','ink_red',.03,True,3)
    for a in(-1,1): g.box((.004,.030,.10),(a*(W/2+.002),.02,.30),'steel_worn',b=.001); cable(g,[(a*(W/2+.004),.02,.345),(a*(W/2+.020),.02,.335),(a*(W/2+.022),.02,.30),(a*(W/2+.020),.02,.265),(a*(W/2+.004),.02,.255)],.0062,'leather',7,3); [g.box((.028,.030,.028),(a*(W/2-.012),-.072+b*.184,.424),'brass',b=.004) for b in(0,1)]; [g.lathe([(.013,0),(.011,.012)],(a*(W/2-.04),b*.07+.02,0),'rubber',8,cap=(1,0)) for b in(-1,1)]
    chips(g,(-W/2,-.08,.425),(W/2,-.08,.425),(0,-1,0),(0,0,1),7,.012,.008,'wood_pale',2); cable(g,[(.10,.12,.06),(.12,.145,.02),(.08,.155,.005),(-.02,.150,.005),(-.10,.158,.005)],.0036,'rubber',6,5); plug(g,(-.10,.158,.012),(-1,.05,0)); marker('at_sound',(0,y,.2))
    l=G(); l.lathe([(.007,-.012),(.007,0)],(.0,y-.012,.115),'lamp_red_glow',8,'Y',cap=(1,0)); l.obj('lamp',(0,y-.012,.115)); done(g,'tape_recorder',5200,views=('front','face'),shots=[shot('panel',(.12,-.62,.22),(0,-.08,.13))])
def desk():
    g=new(.6); W=1.6; D=.78; g.box((W,D,.045),(0,0,.735),'top_black',b=.012,cut=.55); g.box((W+.01,D+.01,.012),(0,0,.708),'steel_worn',cut=.8)
    for s in(-1,1):
        g.box((.42,D-.08,.60),(s*(W/2-.24),.01,.40),'cab_grey',b=.01,cut=.4); [drawer(g,s*(W/2-.24),-D/2+.045,.62-k*.185,.38,.17,'cab_grey') for k in range(3)]; [g.box((.04,.04,.10),(s*(W/2-.24)+a*.16,.01+b*.28,.05),'steel_dark') for a in(-1,1) for b in(-1,1)]
    g.box((W-.9,.02,.42),(0,D/2-.10,.48),'cab_grey'); g.box((W-.92,D-.14,.07),(0,0,.67),'cab_grey'); g.box((.46,.33,.004),(.02,-.17,.7600),'book_d',b=.001); [g.add([(.02+a*.231,-.17+b*.166,.7625),(.02+a*.231-a*.07,-.17+b*.166,.7625),(.02+a*.231,-.17+b*.166-b*.07,.7625)][::(1 if a*b<0 else -1)],[(0,1,2)],'leather') for a in(-1,1) for b in(-1,1)]
    s=flat(g,.03,-.165,.7628,-.05,curl=corner(.21,.297,1,-1,.07,.012),seed=3,old=.35); s.body(); s.head('NIGHT ROUND',.0115,-.088,.120,'ink',.012,'LEFT'); s.table(-.090,.105,(.026,.082,.072),(('TIME','ROOM','SEEN'),('22:00','sleep lab','all asleep'),('23:30','prep lab','lamp is off'),('01:00','night room','8 chairs'),('01:30','night room','8 chairs'),('02:00','night room','7 chairs'),('03:20','','')),.0125,.0056,hand=(0,1,2)); s.hand('who is sitting?',-.02,-.010,.0100,'ink_red',rot=.06); s.rule(-.09,-.125,.02,-.125,.0005); s.type('SIGNED',-.09,-.133,.0036)
    s=flat(g,-.285,-.03,.7594,.12,seed=4,old=.5); s.body('paper_old'); s.head('LAMP SUPPLY',.0100,0,.122,'ink',.012); s.type('RED LAMPS      12 IN STOCK\nWHITE TUBES     4 IN STOCK\nLANTERN OIL     2 CANS\n\nKEEP ONE LAMP LIT IN EACH ROOM.\nTHE DARK ROOMS DO NOT STAY EMPTY.',-.088,.098,.0046,gap=2.1); s.ring(.03,-.07,.036)
    g.lathe([(.034,0),(.038,.09)],(-.62,.18,.758),'enamel',12,cap=(1,0)); g.lathe([(.031,.07),(.0,.07)],(-.62,.18,.758),'liquid_b',12); [g.pipe([(-.44+.012*i,.24,.80),(-.45+.02*i,.25+.01*i,.92)],.0035,('stripe_yellow_paint','red_paint','ink')[i],5) for i in range(3)]; g.lathe([(.035,0),(.035,.10)],(-.43,.245,.758),'plastic_black',10,cap=(1,0))
    for s,L in((-1,('REPORTS','LAMPS','PRIVATE')),(1,('FORMS','STAMPS','KEYS'))):
        x=s*(W/2-.24); F=-D/2+.036; [holder(g,x,F,.675-k*.185,L[k],.085,.024,seed=k) for k in range(3)]; [boxchips(g,(.38,.018,.17),(x,-D/2+.045,.62-k*.185),4,.012,.004,k*5+s,'tfflfrbf') for k in range(3)]; g.lathe([(.008,-.003),(.008,0)],(x+.155,F,.675),'brass',9,'Y',cap=(1,0)); g.box((.0018,.001,.007),(x+.155,F-.0035,.675),'black_crackle'); streaks(g,x-.19,x+.19,.16,F-.0012,3,.05,.008,seed=4+s)
        chips(g,(x-s*.21,-D/2+.05,.12),(x-s*.21,-D/2+.05,.70),(-s,0,0),(0,-1,0),6,.014,.010,seed=s+3)
    chips(g,(-W/2,-D/2,.757),(W/2,-D/2,.757),(0,-1,0),(0,0,1),9,.010,.012,'plastic_grey',3); s=flat(g,.42,-.05,.7583); s.ring(0,0,.040,.0035,'ink_coffee',k=22); s.ring(-.05,.045,.040,.0025,'ink_coffee',a1=3.5,k=14); [blot(g,(x,y,.7578),(0,0,1),r,m,11,k,.6) for k,(x,y,r,m) in enumerate(((.55,-.20,.05,'print_mid'),(-.45,-.30,.04,'print_mid'),(.66,.12,.03,'rust_stain')))]
    [g.box((.16,.002,.020),(-.68+.01*i,-.1862-.001*i,.775+.031*i),'paper_old',rot=(0,0,.1*i)) for i in(0,2)]; [card(g,-.68+.01*i,.775+.031*i,-.1865-.001*i,.12,.016,t,None,None,'dial_face',0) for i,t in((1,'SLEEP AND LIGHT'),(3,'LAMP CARE'))]
    for i in range(4): g.box((.24-.01*i,.17,.03),(-.68+.0,-.10,.775+.031*i),('book_a','book_b','book_c','book_d')[i],rot=(0,0,.1*i),b=.003)
    col('col_a',(W,D,.76),(0,0,.38)); done(g,'desk_steel',7000,views=('front','face'),shots=[shot('top',(.1,-1.05,1.45),(-.1,-.05,.75))])
def chair():
    g=new(.4)
    for k in range(5): a=k*1.2566+.3; c,s=math.cos(a),math.sin(a); g.pipe([(.03*c,.03*s,.11),(.29*c,.29*s,.065)],.018,'steel_worn',6); g.lathe([(.026,-.013),(.026,.013)],(.29*c,.29*s,.028),'rubber',9,'X' if abs(s)>.7 else 'Y',cap=(1,1))
    g.lathe([(.035,.08),(.03,.14),(.022,.15),(.022,.42)],(0,0,0),'steel_dark',10); g.box((.22,.22,.025),(0,0,.425),'steel_dark')
    def pad(cx,cy,cz,w,d,t,rx,m,sd):
        R=Euler((rx,0,0)).to_matrix(); rows=[]; n=8
        for j,(f,z) in enumerate(((.90,0),(1,.2),(1.0,.62),(.94,.88),(.78,1.0),(.4,1.03))): rows.append([Vector((cx,cy,cz))+R@Vector((w/2*f*math.copysign(abs(math.cos(2*math.pi*i/24))**.45,math.cos(2*math.pi*i/24)),d/2*f*math.copysign(abs(math.sin(2*math.pi*i/24))**.45,math.sin(2*math.pi*i/24)),t*z+.004*nz(i*.7+sd,j*2.+sd))) for i in range(24)])
        g.strip(rows,m,True,True); g.add(rows[-1],[tuple(range(24))],m,True); g.add(rows[0],[tuple(range(24))[::-1]],'plastic_black')
    pad(0,0,.44,.46,.44,.07,0,'vinyl_red_leather',1); g.pipe([(0,.10,.425),(0,.27,.43),(0,.30,.50),(0,.27,.70)],.016,'steel_worn',6); pad(0,.255,.80,.40,.30,.06,math.pi/2-.12+0,'vinyl_red_leather',5)
    g.add([(.06,-.10,.513),(.12,-.05,.514),(.10,.02,.514),(.05,-.02,.514)],[(0,1,2,3)],'mattress_fabric')   # a tear shows the filling
    for k in range(5): a=k*1.2566+.3; c,s=math.cos(a),math.sin(a); g.lathe([(.009,.02),(.011,.062)],(.29*c,.29*s,0),'steel_worn',7,cap=(1,1)); [g.box((.038,.003,.034),(.29*c-e*s*.0175 if abs(s)<=.7 else .29*c+e*.0175,.29*s+e*.0175 if abs(s)<=.7 else .29*s,.036),'steel_worn',rot=(0,0,0 if abs(s)<=.7 else math.pi/2)) for e in(-1,1)]
    P=[(.232*math.copysign(abs(math.cos(t))**.45,math.cos(t)),.222*math.copysign(abs(math.sin(t))**.45,math.sin(t)),.456) for t in[2*math.pi*i/28 for i in range(28)]]; g.pipe(P,.0042,'vinyl_red_leather',5,closed=True)
    [g.lathe([(.008,.5125),(.006,.5165),(0,.5175)],(x,y,-.0035),'vinyl_red_leather',8) for x in(-.09,.09) for y in(-.07,.09) if (x,y)!=(.09,-.07)]; tape(g,(-.13,-.12,.5145),(.8,.6,0),(-.6,.8,0),.10,.030,'print_mid'); [g.pipe([(.075+.012*i,-.055+.01*i,.5135),(.082+.011*i,-.048+.013*i,.524),(.092+.010*i,-.052+.012*i,.518)],.0010,'mattress_fabric',3,cap=False) for i in range(4)]
    g.pipe([(.08,-.02,.418),(.20,-.05,.410),(.235,-.055,.402)],.005,'steel_worn',6); g.lathe([(0,-.012),(.010,-.006),(.010,.006),(0,.012)],(.242,-.056,.400),'bakelite_plastic',8,'X'); [screw(g,(x,.288,z),(0,1,0),.006,'steel_worn') for x in(-.05,.05) for z in(.76,.83)]; g.box((.14,.006,.12),(0,.286,.795),'steel_worn',b=.002); chips(g,(0,.314,.45),(0,.314,.62),(0,1,0),(1,0,0),3,.012,.004,'rust_spot',2)
    col('col_a',(.46,.50,1.0),(0,.05,.5)); done(g,'chair_lab',3400,views=('front','back'))
def stool():
    g=new(.35)
    for k in range(4): a=k*math.pi/2+.785; c,s=math.cos(a),math.sin(a); g.pipe([(.10*c,.10*s,.60),(.23*c,.23*s,.02)],.014,'steel_worn',6); g.lathe([(.020,0),(.018,.03)],(.23*c,.23*s,0),'rubber',7,cap=(1,0))
    for z,r in((.22,.185),(.44,.137)): g.pipe([(r*math.cos(k*math.pi/8),r*math.sin(k*math.pi/8),z) for k in range(16)],.008,'steel_worn',5,closed=True)
    g.lathe([(.02,.45),(.02,.62)],(0,0,0),'steel_dark',8); g.lathe([(.0,.605),(.165,.608),(.175,.62),(.175,.635),(.165,.645),(.10,.638),(0,.634)],(0,0,0),'wood',20); 
    [g.lathe([(.0202,.455+.0135*k),(.0232,.459+.0135*k),(.0202,.463+.0135*k)],(0,0,0),'steel_worn',9) for k in range(10)]; g.lathe([(.034,.425),(.034,.452),(.022,.456)],(0,0,0),'steel_worn',10,cap=(1,0)); g.pipe([(.03,0,.44),(.062,0,.44)],.005,'steel_worn',6); g.box((.006,.022,.012),(.064,0,.44),'steel_worn',b=.002); [screw(g,(.11*math.cos(a),.11*math.sin(a),.6375),(0,0,1),.0055,'steel_worn') for a in(.4,2.5,4.6)]
    for k in range(4): a=k*math.pi/2+.785; c,s=math.cos(a),math.sin(a); [g.lathe([(.017,-.007),(.017,.007)],((.10+.13*(.60-z)/.58)*c,(.10+.13*(.60-z)/.58)*s,z),'rust_spot',7) for z in(.22,.44)]
    q=random.Random(5); [g.add([(x,y,.6405),(x+L*math.cos(a),y+L*math.sin(a),.6402),(x+L*math.cos(a)-.0012,y+L*math.sin(a)+.0016,.6402)],[(0,1,2)],'wood_pale') for x,y,a,L in[(q.uniform(-.08,.08),q.uniform(-.08,.08),q.random()*3.1,q.uniform(.02,.06)) for _ in range(9)]]; s=flat(g,-.05,.04,.6396); s.ring(0,0,.036,.003,'ink_coffee',k=18)
    aged(lambda p,nn,su,c: lerp(c,(.42,.27,.15),max(0,min(.55,(math.hypot(p.x,p.y)-.13)*9*(.5+nz(p.x*9,p.y*9))))) if p.z>.606 and su not in(10,) else None)
    for a,b in((.3,.9),(2.2,2.9),(4.3,4.8)): chips(g,(.193*math.cos(a),.193*math.sin(a),.226),(.193*math.cos(b),.193*math.sin(b),.226),(0,0,1),(math.cos((a+b)/2),math.sin((a+b)/2),0),2,.012,.002,'bare_steel',int(a*9))
    col('col_a',(.40,.40,.66),(0,0,.33)); done(g,'stool_lab',2200,views=('front','desk'))
def gas_bottle():
    g=new(.4); g.lathe([(.105,0),(.115,.015),(.115,1.18),(.108,1.25),(.085,1.31),(.045,1.345),(.036,1.36),(.036,1.40)],(0,0,0),'cab_grey',18,cap=(1,1)); g.lathe([(.116,1.0),(.116,1.17),(.109,1.25),(.086,1.31)],(0,0,.0005),'red_worn_paint',18); g.lathe([(.034,1.38),(.034,1.40),(.018,1.41),(.018,1.47)],(0,0,0),'brass',10,cap=(0,1)); g.pipe([(0,0,1.44),(0,-.07,1.44)],.013,'brass',7)
    g.lathe([(.034,1.475),(.038,1.485),(.034,1.495)],(0,0,0),'steel_worn',10,cap=(1,1)); gauge(g,(-.05,-.075,1.50),.03,100); gauge(g,(.045,-.075,1.47),.024,215); cable(g,[(0,-.10,1.44),(.02,-.135,1.405),(.09,-.145,1.24),(.135,-.075,1.0),(.140,-.02,.78),(.125,-.055,.60)],.0075,'rubber',7,4); label(g,0,0,.80,.1155,.125,.060,('ARGON',),.030,'paper_white',.0,3,.7,nu=8); label(g,0,0,.705,.1155,.125,.110,('PRESSED GAS','KEEP CHAINED','NEVER OIL THE VALVE'),.0100,'paper_white',0,4,.7,nu=8); label(g,0,0,.985,.1158,.085,.055,('TESTED','MARCH 1986'),.0095,'card_green',.55,5,.6,tm='dial_face',nu=6)
    s=Sheet(g,(0,-.1152,1.10),(1,0,0),(0,0,1),.2,.1,lambda u,v:-(.1175-math.sqrt(max(1e-8,.1175**2-u*u)))); s.l=.0016; s.type('ASHMOOR  44',0,-.005,.018,'sticker_white_paint',mono=False,align='C',bold=.14,wob=0)
    [g.lathe([(.1175,z),(.1190,z+.004),(.1190,z+.030),(.1175,z+.034)],(0,0,0),'steel_worn',18) for z in(.45,)]; g.box((.030,.012,.050),(.0,-.123,.467),'steel_worn',b=.003); cable(g,[(.118*math.cos(-.4),.118*math.sin(-.4),.466),(.16,.0,.44),(.15,.10,.46)],.0045,'steel_worn',5,3)
    [g.pipe([(0,0,1.487),(.034*math.cos(a),.034*math.sin(a),1.487)],.0045,'steel_worn',5) for a in[k*1.2566 for k in range(5)]]; [g.box((.003,.006,.02),(.036*math.cos(a),.036*math.sin(a),1.485),'steel_worn',rot=(0,0,a)) for a in[k*.6283 for k in range(10)]]; g.lathe([(.022,-.012),(.022,.012)],(0,-.045,1.44),'brass_bright',6,'Y',cap=(1,1)); g.lathe([(.016,-.03),(.018,-.012),(.018,.012)],(0,-.09,1.44),'brass',10,'Y',cap=(1,0)); g.lathe([(.0115,-.028),(.0125,-.026),(.0125,0)],(0,-.105,1.44),'black_crackle',8,'Y',cap=(1,0)); g.pipe([(-.05,-.06,1.47),(-.03,-.05,1.45),(0,-.05,1.44)],.006,'brass',6); g.pipe([(.045,-.06,1.445),(.02,-.05,1.44)],.006,'brass',6)
    g.lathe([(.0105,-.018),(.0105,.018)],(.125,-.055,.595),'brass',7,'Z',cap=(1,1)); q=random.Random(7)
    for i in range(22): a=q.uniform(-2.9,.1); z=q.choice((.02,.03,.05,q.uniform(.1,1.1),1.17,1.0)); r=.1168; blot(g,(r*math.cos(a),r*math.sin(a),z),(math.cos(a),math.sin(a),0),q.uniform(.005,.013),('bare_steel','rust_spot','rust_spot')[i%3],8,i,q.uniform(.5,1.4),.0009)
    [drip(g,(.1172*math.cos(a),.1172*math.sin(a),z),(math.cos(a),math.sin(a),0),L,.010,'rust_stain',i,.0012) for i,(a,z,L) in enumerate(((-1.95,1.0,.16),(-1.1,.45,.10),(-2.4,.45,.14),(-.75,1.0,.10)))]; col('col_a',(.24,.24,1.45),(0,0,.72)); done(g,'gas_bottle',3400,views=('front','face'),shots=[shot('valve',(.25,-.62,1.55),(0,0,1.36))])
def trolley():
    g=new(.45); W,D=.72,.45
    for x in(-1,1):
        for y in(-1,1): g.pipe([(x*W/2,y*D/2,.09),(x*W/2,y*D/2,.90)],.012,'steel',7); g.lathe([(.045,-.012),(.045,.012)],(x*W/2,y*D/2,.045),'rubber',10,'X',cap=(1,1)); g.box((.03,.05,.05),(x*W/2,y*D/2,.075),'steel_dark')
        g.pipe([(x*W/2,-D/2,.90),(x*W/2+x*.05,-D/2,.93),(x*W/2+x*.05,D/2,.93),(x*W/2,D/2,.90)],.012,'steel',7)
    for z in(.24,.80): g.box((W,D,.014),(0,0,z),'steel_worn',cut=.3); [g.box((W,.008,.04),(0,s*D/2,z+.018),'steel') for s in(-1,1)]; [g.box((.008,D,.04),(s*W/2,0,z+.018),'steel') for s in(-1,1)]
    g.box((.26,.15,.05),(-.17,.05,.832),'enamel',b=.012); g.box((.30,.26,.09),(.14,.0,.295),'linen_fabric',b=.03); bottle(g,.18,.12,.808,.035,.16,'amber_glass'); bottle(g,.28,.08,.808,.028,.13,'clear_jar'); g.lathe([(.05,0),(.075,.05),(.08,.052)],(.12,-.08,.808),'steel',14,cap=(1,0)); g.pipe([(-.05,-.12,.814),(-.22,-.10,.814)],.004,'steel',5); g.pipe([(-.05,-.15,.814),(-.20,-.17,.814)],.004,'steel',5)
    for x in(-1,1):
        for y in(-1,1): X,Y=x*W/2,y*D/2; [g.box((.003,.034,.052),(X+e*.0165,Y,.052),'steel_worn') for e in(-1,1)]; g.lathe([(.014,-.018),(.014,.018)],(X,Y,.045),'steel_worn',8,'X',cap=(1,1)); g.lathe([(.016,.098),(.016,.116)],(X,Y,0),'steel_worn',8,cap=(1,1)); [g.lathe([(.0165,z-.012),(.0165,z+.016)],(X,Y,0),'steel_worn',8) for z in(.24,.80)]; drip(g,(X-x*.004,-D/2-.0045,.775 if y>0 else .215),(0,-1,0),.05,.008,seed=int(x+y*3)) if y else None
        cable(g,[(x*(W/2+.05),-.14,.93),(x*(W/2+.05),.14,.93)],.0165,'rubber',8,1)
    Z=.8076; g.box((.22,.13,.002),(-.17,.05,.8585),'linen_fabric',b=.0); [g.lathe([(.017,0),(.018,.045),(.013,.052),(.013,.060)],(-.24+.045*k,.06,.859),('amber_glass','jar_flint_glass')[k%2],9) for k in range(3)]; [g.lathe([(.0145,.058),(.0145,.069)],(-.24+.045*k,.06,.859),'steel',9,cap=(0,1)) for k in range(3)]
    # tray with instruments: scissors, forceps, a syringe of the old kind
    g.box((.23,.12,.003),(-.13,-.135,Z+.0015),'chrome_bright'); [g.box((.23,.003,.012),(-.13,-.135+s*.060,Z+.006),'chrome_bright') for s in(-1,1)]; [g.box((.003,.12,.012),(-.13+s*.115,-.135,Z+.006),'chrome_bright') for s in(-1,1)]; z=Z+.006
    for s in(-1,1): g.pipe([(-.215,-.115+s*.010,z),(-.150,-.112-s*.004,z),(-.075,-.110-s*.008,z)],.0024,'steel',5); c=(-.226,-.115+s*.013,z); g.pipe([(c[0]+.0115*math.cos(t),c[1]+.0095*math.sin(t),z) for t in[k*.785 for k in range(8)]],.0020,'steel',4,closed=True); g.pipe([(-.21,-.153,z),(-.15,-.153+s*.006,z),(-.09,-.153+s*.0015,z)],.0020,'steel',4)
    g.lathe([(.0075,-.035),(.0075,.030)],(-.13,-.180,z+.003),'glass',9,'X',cap=(1,1)); g.pipe([(-.165,-.180,z+.003),(-.192,-.180,z+.003)],.002,'steel',5); g.lathe([(.009,-.002),(.009,.002)],(-.193,-.180,z+.003),'steel',9,'X',cap=(1,1)); g.pipe([(-.10,-.180,z+.003),(-.060,-.180,z+.003)],.0007,'steel',4)
    [g.box((.302-.004*k,.262-.004*k,.004),(.14,0,.262+.024*k),'coat_fabric_dark',b=.001) for k in range(1,4)]; card(g,0,.818,-D/2-.0045,.17,.022,'SLEEP LAB  2',None,'tape_clear_paper',seed=2); s=flat(g,.29,-.11,Z+.0004,-.2,.105,.148,corner(.105,.148,1,1,.04,.012),2,.4); s.body(); s.type('SUBJECT 7',-.044,.056,.0068,bold=.15); s.hand('no needle tonight.\nasks for the lamp\nto stay on.',-.044,.036,.0078); blot(g,(.03,.14,Z),(0,0,1),.024,'ink_coffee',11,5,.7)
    col('col_a',(W+.1,D+.04,.95),(0,0,.475)); done(g,'trolley',5400,views=('front',),shots=[shot('top',(.05,-.95,1.35),(0,-.02,.82))])
def cabinet():
    g=new(.45); W,D,H=.47,.62,1.32; g.box((W,D,H),(0,0,H/2+.02),'cab_green',b=.008,cut=.35); g.box((W-.04,D-.04,.02),(0,0,.01),'plastic_black')
    for k in range(4):
        z=.185+k*.32; o=.0 if k!=2 else .05; g.box((W-.03,.02+o,.30),(0,-D/2-.008-o/2,z),'cab_green',b=.004); g.box((.11,.016,.022),(0,-D/2-.030-o,z+.04),'steel_worn',b=.004); g.box((.09,.006,.045),(0,-D/2-.021-o,z+.10),'steel'); holder(g,0,-D/2-.024-o,z+.10,('SUBJECTS 1 - 6','SUBJECT 7','STAFF','LAMPS')[3-k],.078,.028,seed=k); g.lathe([(.007,-.010),(.0085,-.008),(.0085,0)],(.075,-D/2-.018-o,z+.04),'chrome_bright',8,'Y',cap=(1,0)); boxchips(g,(W-.03,.02+o,.30),(0,-D/2-.008-o/2,z),5,.014,.004,k*3+1,'tfflfrbf'); [drip(g,(x,-D/2-.0305-o,z+.028),(0,-1,0),.07,.007,seed=k+int(x*99)) for x in(-.05,.05)] if k in(1,3) else None
    g.lathe([(.012,-.01),(.012,0)],(W/2-.05,-D/2-.018,H-.03),'brass',8,'Y',cap=(1,0)); g.box((.33,.26,.09),(-.02,.05,H+.065),'archive_carton',rot=(0,0,.2),b=.003,cut=.12); g.box((.34,.27,.022),(-.02,.05,H+.103),'archive_lid_carton',rot=(0,0,.2),b=.003,cut=.14); s=Sheet(g,(-.02+.2*0+.0259,.05-.1274-.0012,H+.055),(math.cos(.2),math.sin(.2),0),(0,0,1),.14,.045,None,3,.6); s.body('paper_white',2,1); s.hand('old films',-.062,.005,.0130,'ink'); s.hand('do not play',-.062,-.0165,.0130,'ink_red')
    g.box((.24,.17,.03),(.02,.02,H+.129),'book_b',rot=(0,0,-.2),b=.003); g.box((.236,.166,.022),(.022,.0185,H+.129),'paper_old',rot=(0,0,-.2)); chips(g,(-W/2,-D/2,H+.02),(W/2,-D/2,H+.02),(0,-1,0),(0,0,1),6,.014,.008,seed=9); [chips(g,(s*W/2,-D/2,.05),(s*W/2,-D/2,H),(0,-1,0),(s,0,0),9,.014,.008,seed=4+s) for s in(-1,1)]; col('col_a',(W,D+.06,H+.1),(0,0,(H+.1)/2)); done(g,'cabinet_file',3400,views=('front','face'))
run([lab_bench,glassware,microscope,centrifuge,terminal,tape_recorder,desk,chair,stool,gas_bottle,trolley,cabinet])
