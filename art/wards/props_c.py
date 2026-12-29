"""The Wards, third part: the day room and the small things that were left lying.
References (looked at or read only, nothing copied; no brands): wooden-cased portable televisions of about 1970 with two channel knobs and a grille on the right, ward armchairs with flat beech arms and vinyl cushions, welded walking frames with rubber feet, enamelled medicine cabinets with a glass door: general knowledge of hospital furniture 1955 to 1985."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from _wards import *
add_cols([('tv_wood','5A3B25','gloss'),('tv_grille_ink','2A2521','matte'),('tv_silver_ink','A9A79E','gloss'),('snow_glow','FFFFFF','glow'),('vinyl_sage_leather','5F7564','gloss'),('vinyl_sage_dark_leather','3E5044','gloss'),('table_top_plastic','A98F6A','gloss'),('table_edge_ink','3B332C','gloss'),('draught_red_ink','7E2C24','gloss'),('draught_cream_ink','CDBF9C','gloss'),('felt_fabric','574840','matte'),('felt_in_wool','B7A489','matte'),('felt_sole_ink','2E2A27','matte'),('alu_steel','A3A8A8','metal'),('pill_white_ink','DDD9CC','gloss'),('pill_blue_ink','5C7893','gloss'),('pill_pink_ink','B98A86','gloss'),('cup_paper','DAD5C6','matte'),('tray_enamel_ink','C6C8BE','gloss'),('book_green_leather','39493C','matte'),('book_grey_leather','5B5E62','matte'),('book_tan_leather','8A6B45','matte'),('frame_gold_ink','6E5A38','gloss'),('mat_paper','D4CAB0','matte')])
fN=(0,-1,0)
def tv_stand():
    """Television of about 1970 in a wooden case on a tube stand with castors: bulging grey tube, silver front panel with two channel knobs, cloth grille, bent aerial. `screen` is the lit picture (snow); hidden, the dead glass behind it shows."""
    g=new(.45,dust=.26); q=random.Random(4); SH=.60; m='steel_worn'
    for x in(-1,1):   # stand
        g.pipe(fillet([(x*.27,-.19,.10),(x*.25,-.17,SH-.02),(x*.25,.17,SH-.02),(x*.27,.19,.10)],.06,5),.0125,'black_crackle',8); [castor(g,x*.27,y*.19,.105,.035,q.uniform(-2,2),w=.018) for y in(-1,1)]
    g.box((.56,.40,.018),(0,0,SH),'laminate_brown_wood',b=.003); g.box((.50,.33,.016),(0,0,.24),'laminate_brown_wood',b=.003); [g.pipe([(-.262,y,.24),(.262,y,.24)],.008,'black_crackle',7) for y in(-.12,.12)]
    W,H,D=.64,.45,.36; z0=SH+.022; zc=z0+H/2; yf=-D/2+.02; t=.018   # case: a sleeve of veneer
    [g.box((W,D,t),(0,.02,z),'tv_wood',b=.004) for z in(z0+t/2,z0+H-t/2)]; [g.box((t,D,H-2*t),(x*(W/2-t/2),.02,zc),'tv_wood') for x in(-1,1)]; [g.box((.03,.03,.012),(x*.25,y,z0-.007),'rubber') for x in(-1,1) for y in(-.10,.14)]
    # back: a swelling of black hardboard with slots, mains lead
    B=[[(x*a,.02+D/2+y,zc+z*b) for x,z in((-.30,-.205),(.30,-.205),(.30,.205),(-.30,.205))] for y,a,b in((-.004,1,1),(.035,.86,.84),(.095,.52,.55))]; g.strip([r[::-1] for r in B],'card_black',False,True); g.add(B[-1],[(3,2,1,0)],'card_black'); [g.quad((x+.012,.02+D/2+.0555-.0,zc+.03+.0),(x,.02+D/2+.0555,zc+.03),(x,.02+D/2+.0555,zc+.10),(x+.012,.02+D/2+.0555,zc+.10),'ink') if 0 else None for x in(-.1,0,.1)]
    cable(g,[(-.12,.02+D/2+.06,zc-.13),(-.15,.36,zc-.22),(-.24,.31,.50),(-.30,.24,.26),(-.27,.12,.250),(-.10,.06,.254),(.08,.10,.254)],.0042,'rubber',6,4); plug(g,(.08,.10,.256),(1,-.15,0))
    # front: frame round the tube on the left, panel on the right
    fx=-.075; TW,TH=.42,.345; y=yf+.012; O=[(-W/2+t,z0+t),(.170,z0+t),(.170,z0+H-t),(-W/2+t,z0+H-t)]; N_=8
    def rr(w,h,r,yy): return [(fx+px,yy,zc+py) for px,py,_ in rloop(w,h,r,0,k=N_)]
    inner=rr(TW,TH,.055,y); outer=[(max(O[0][0],min(.170,fx+(a-fx)*1.6)),y,max(O[0][1],min(O[2][1],zc+(c-zc)*1.6))) for a,_,c in inner]; g.strip([outer,inner],'bakelite_ink',False,True); g.strip([inner,rr(TW-.018,TH-.018,.050,y+.018)],'tv_silver_ink',False,True); g.strip([rr(TW+.010,TH+.010,.06,y-.0008),rr(TW,TH,.055,y-.003)],'tv_silver_ink',False,True)
    bul=lambda u,v:-.030*(1-(u/(TW/2))**2*.55-(v/(TH/2))**2*.45)
    def tube(mm,o,nu,nv,k=None,G_=None):
        rows=[]; hw,hh,r=TW/2-.008,TH/2-.008,.05
        for j in range(nv+1):
            row=[]
            for i in range(nu+1):
                u,v=hw*(2*i/nu-1),hh*(2*j/nv-1); du,dv=max(0,abs(u)-hw+r),max(0,abs(v)-hh+r); d=math.hypot(du,dv)
                if d>r: u-=math.copysign(du*(1-r/d),u); v-=math.copysign(dv*(1-r/d),v)
                p=(fx+u,y+.018+bul(u,v)-o,zc+v); k and tint(p,k(u,v,i,j)); row.append(p)
            rows.append(row)
        G_.strip(rows,mm,True)
    tube('screen_glass',0,10,8,None,g)
    def snow(u,v,i,j):   # a picture that did not hold: snow, a bright band that rolls, darker corners, something like a doorway
        b=.05+.26*q.random()**1.7; b*=1.35 if .05<v<.085 else 1; b*=.75 if j%2 else 1.05; b*=1-.55*((u/(TW/2))**4+(v/(TH/2))**4)*.7; dr=(abs(u)<.040)*(v<.085)*(v>-.12); b=b*.45+.20*dr if dr else b; fg=math.exp(-(u/.013)**4)*(-.12<v<.018)+math.exp(-(u/.010)**2-((v-.030)/.012)**2); b*=1-.85*min(1,fg);   # a lit door, somebody in it
        return (b*.78,b*.90,b)
    k=G(); tube('snow_glow',.0012,34,26,snow,k); part(k,'screen',(fx,y,zc))
    px=.243; g.box((.142,.010,H-2*t),(px-.004+.002,y+.005,zc),'tv_silver_ink',b=.002)
    for z,n,mk in((zc+.150,12,'VHF'),(zc+.055,14,'UHF')):
        g.lathe([(.036,-.002),(.036,0)],(px,y,z),'bakelite_ink',24,'Y',cap=(1,0)); g.lathe([(0,-.026),(.016,-.026),(.019,-.022),(.022,-.004),(.026,-.002)],(px,y,z),'bakelite_ink',16,'Y'); g.box((.0065,.010,.036),(px,y-.027,z),'tv_silver_ink',b=.002,rot=(0,.5 if n==12 else -.9,0)); s=hung(g,px,z,y-.0021,0,.1,.1); s.l=.0004; [s.type(str(i+2) if n==12 else str(14+5*i),.031*math.cos(math.radians(110-360*i/n)),.031*math.sin(math.radians(110-360*i/n))-.002,.0046,'china_dial',mono=False,align='C',bold=.15,wob=0) for i in range(n) if n==12 or i%2==0]; s=hung(g,px-.050,z+.038,y-.0002,0,.03,.01); s.l=.0004; s.type(mk,0,0,.006,'ink',mono=False,align='C',bold=.15,wob=0)
    for i,(x,t_) in enumerate(((-.040,'ON'),(0,'LIGHT'),(.040,'SOUND'))): g.lathe([(0,-.016),(.008,-.016),(.0095,-.013),(.0095,0)],(px+x,y,zc-.022),'bakelite_ink',12,'Y'); s=hung(g,px+x,zc-.041,y-.0002,0,.03,.01); s.l=.0004; s.type(t_,0,-.002,.0050,'ink',mono=False,align='C',bold=.15,wob=0)
    g.box((.118,.004,.135),(px-.002,y-.001,zc-.125),'tv_grille_ink'); [g.box((.118,.004,.0035),(px-.002,y-.004,zc-.186+.0135*i),'tv_silver_ink') for i in range(10)]
    # aerial, one arm bent and wrapped in foil
    g.lathe([(.055,0),(.052,.012),(.030,.030),(0,.034)],(.05,.06,z0+H),'bakelite_ink',14); az=z0+H+.026; g.pipe([(.035,.06,az),(-.17,.08,az+.36)],.0024,'chrome_bright',5,r2=.0014); ball(g,(-.171,.08,az+.363),.004,'chrome_bright',6,4); P=[(.065,.06,az),(.15,.05,az+.17),(.27,.03,az+.24)]; g.pipe(P,.0024,'chrome_bright',5,r2=.0014); crumple(g,.262,.032,az+.235,.020,5,'tin_steel',7,5)
    c=card(g,-.02,z0+H-.0091,-D/2+.0195,.11,.013,'OFF AT NINE',.0068,'sticker_white_paint','ink_red',a=.02,seed=3)
    [chips(g,(x*W/2,yf-.02+.0,z0+.02),(x*W/2,yf-.02,z0+H-.02),fN,(x,0,0),4,.012,.001,'wood_pale',x+3) for x in(-1,1)]; g.lathe([(.045,.0005),(.041,.0008),(.040,.0005)],(-.18,.02,z0+H),'ink_coffee',18)   # ring of a wet cup
    # a programme paper on the lower shelf
    s=flat(g,-.02,-.06,.2485,.3,.21,.28,corner(.21,.28,1,-1,.07,.03),3,.8); s.body('paper_old'); s.type('TELEVISION',-.09,.105,.016,'ink',mono=False,bold=.14,wob=0); s.type('WEEK OF 15 NOVEMBER 1987',-.09,.088,.0065,'ink',mono=False,bold=.13,wob=0); [s.type(t_,-.09,.066-.017*i,.0075,'ink',mono=False,bold=.12,wob=0) for i,t_ in enumerate(('6.00  NEWS AND WEATHER','6.30  THE GARDEN HOUR','7.15  FILM: LATE TRAIN','9.00  LAST NEWS','9.10  END OF PROGRAMMES'))]; s.ring(-.02,.024,.050,.0016,'ink_blue',.3,6.4,22)
    marker('at_light',(fx,y-.10,zc)); col('col_a',(.66,.46,1.10),(0,.02,.55)); done(g,'tv_stand',8500,views=('front','face'),shots=[shot('panel',(.35,-.75,.98),(.12,0,.86)),shot('back',(-.8,1.0,1.0),(0,.1,.7))])
def armchair_ward():
    """Day room armchair about 1960: beech frame with flat arms, sage vinyl seat and back, split on the front edge, arms bare where hands lay."""
    g=new(.55,dust=.24); m='beech_wood'; v='vinyl_sage_leather'; W=.66; q=random.Random(6)
    for x in(-1,1):
        X=x*(W/2-.022); g.pipe([(X,-.300,0),(X,-.285,.30),(X,-.280,.600)],.0205,m,9,r2=.018); g.pipe([(X,.330,0),(X,.262,.30),(X,.258,.44),(X,.300,.70),(X,.365,.965)],.0200,m,9,r2=.016); g.box((.030,.54,.055),(X,-.005,.335),m,b=.004); g.lathe([(.022,0),(.021,.012)],(X,-.300,0),'rubber',9); g.lathe([(.022,0),(.021,.012)],(X,.330,0),'rubber',9)
        # arm: flat, wide in front, bent
        P=[(-.345,.606,.038),(-.30,.622,.042),(-.10,.628,.040),(.12,.610,.034),(.300,.580,.026)]; R_=[[(X+x*.006+a*w,y,z+h) for a,h in((-1,-.012),(1,-.012),(1,.008),(.7,.012),(-.7,.012),(-1,.008))] for y,z,w in P]; g.strip([r[::-1] for r in R_] ,m,True,True) if 0 else g.strip(R_[::-1],m,True,True); g.add(R_[0],[(0,1,2,3,4,5)],m); g.add(R_[-1],[(5,4,3,2,1,0)],m)
    g.box((W-.06,.026,.055),(0,-.268,.335),m,b=.004); g.box((W-.06,.026,.055),(0,.240,.335),m,b=.004); g.box((W-.05,.030,.040),(0,.362,.945),m,b=.006); g.pipe([(-W/2+.03,.02,.14),(W/2-.03,.02,.14)],.012,m,8); [g.pipe([(x*(W/2-.022),-.290,.14),(x*(W/2-.022),.285,.14)],.012,m,8) for x in(-1,1)]
    def cushion(M,w,d,h,sag,seed,split=False):
        k=G(); nx,ny=14,12; f=lambda a:(1-abs(a)**5); z=lambda i,j:h/2*(f(2*i/nx-1)*f(2*j/ny-1))**.35; dent=lambda a,b:sag*math.exp(-(a/.55)**2-((b+.05)/.6)**2)
        xs=[w/2*math.sin(math.pi/2*(2*i/nx-1)) for i in range(nx+1)]; ys=[d/2*math.sin(math.pi/2*(2*j/ny-1)) for j in range(ny+1)]
        up=lambda x,y:h/2+(-.030*max(0,(abs(x)-w/2+.05)/.05)**2-.030*max(0,(abs(y)-d/2+.05)/.05)**2)-dent(2*x/w,2*y/d)+.003*nz(x*9,y*9,seed)
        k.strip([[(x,y,up(x,y)) for x in xs] for y in ys],v,True); lo=lambda x,y:-h/2+.012
        for s in(-1,1): k.strip([[(s*(w/2+.010*b),y,lo(0,0)+(up(w/2,y)-lo(0,0))*t) for y in ys][::-s] for t,b in((0,0),(.5,1),(1,0))],v,True); k.strip([[(x,s*(d/2+.010*b),lo(0,0)+(up(x,d/2)-lo(0,0))*t) for x in xs][::s] for t,b in((0,0),(.5,1),(1,0))],v,True)
        k.add([(-w/2,-d/2,lo(0,0)),(w/2,-d/2,lo(0,0)),(w/2,d/2,lo(0,0)),(-w/2,d/2,lo(0,0))],[(3,2,1,0)],'vinyl_sage_dark_leather')
        E=[(x,y) for x,y,_ in rloop(w-.004,d-.004,.02,0,k=2)]; k.pipe([(x,y,up(max(-w/2,min(w/2,x)),max(-d/2,min(d/2,y)))+.002) for x,y in [tuple(p)[:2] for p in resample([(a,b,0) for a,b in E],40)]],.0045,'vinyl_sage_dark_leather',5,closed=True)
        for a,b in((-.12,-.08),(.12,-.08),(-.12,.10),(.12,.10)): (ball(k,(a,b,up(a,b)-.001),.009,'vinyl_sage_dark_leather',8,4,(1,1,.5)) if not split else None)
        if split:   # the front edge has opened, foam and a strip of tape
            zz=up(0,-d/2); S=[(-.15,.0),(-.10,.010),(-.03,.015),(.05,.012),(.10,.0),(.04,-.007),(-.04,-.010),(-.11,-.006)]; k.add([(x,-d/2-.0135+.004*abs(b)*0,b+.004) for x,b in S],[tuple(range(8))[::-1]],'crumb_paper'); [ball(k,(x,-d/2-.010,.005),r_,'crumb_paper',7,4,(1.6,.6,.8),.5,i) for i,(x,r_) in enumerate(((-.07,.009),(.0,.012),(.055,.008)))]; k.box((.075,.0012,.040),(.145,-d/2-.0115,.004),'black_crackle',rot=(0,.15,0)); k.box((.06,.0012,.040),(.12,-d/2-.0125,.006),'black_crackle',rot=(0,-.2,0))
        put(g,k,M)
    cushion(Matrix.Translation((0,-.020,.415))@Matrix.Rotation(-.07,4,'X'),W-.085,.55,.115,.030,1,True); cushion(Matrix.Translation((0,.262,.700))@Matrix.Rotation(1.80,4,'X') @Matrix.Rotation(math.pi,4,'Z') if 0 else Matrix.Translation((0,.262,.700))@Matrix.Rotation(math.pi/2-.21,4,'X'),W-.085,.50,.095,.014,2)
    aged(lambda p,nn,s,c: lerp(c,(c[0]*1.45,c[1]*1.35,c[2]*1.15),max(0,min(.75,1.1*math.exp(-((p.y+.24)/.12)**2)*(nn.z>.3)))) if s==5 and .59<p.z<.66 else (lerp(c,(c[0]*.55,c[1]*.50,c[2]*.42),max(0,min(.6,.75*(nz(p.x*6,p.y*6,p.z*6)-.05)+.45*math.exp(-(p.x/.13)**2-((p.z-.86)/.08)**2)))) if s==13 else None))
    card(g,0,.945,.3465,.12,.022,'WARD 2',.012,'sticker_white_paint','ink',seed=2); col('col_a',(W+.04,.74,.62),(0,0,.31)); col('col_b',(W,.16,.97),(0,.30,.485)); done(g,'armchair_ward',6000,views=('front','back'),shots=[shot('seat',(.55,-1.0,1.05),(0,0,.5))])
def table_games():
    """Square day room table 0.90 with a draughts game that stopped in the middle, the taken men, a tin with more games, a score sheet."""
    g=new(.4,dust=.26); W,Z=.90,.735; q=random.Random(9); O=rloop(W,W,.05,Z,k=4); g.add(O,[tuple(range(len(O)))],'table_top_plastic'); g.strip([[(x,y,Z-.030) for x,y,_ in O],[(x*1.003,y*1.003,Z-.028) for x,y,_ in O],[(x*1.003,y*1.003,Z-.002) for x,y,_ in O],[(x,y,Z) for x,y,_ in O]],'table_edge_ink',False,True); g.add([(x,y,Z-.030) for x,y,_ in O],[tuple(range(len(O)))[::-1]],'wood_dark')
    for x in(-1,1):
        for y in(-1,1): g.pipe([(x*.37,y*.37,Z-.03),(x*.41,y*.41,.03)],.0145,'steel_worn',9,r2=.0125); g.lathe([(.017,0),(.019,.004),(.016,.034)],(x*.411,y*.411,0),'rubber',9,cap=(1,1)); g.box((.07,.07,.004),(x*.37,y*.37,Z-.032),'steel_worn')
        g.box((.02,.70,.04),(x*.37,0,Z-.05),'table_edge_ink'); g.box((.70,.02,.04),(0,x*.37,Z-.05),'table_edge_ink')
    # board: 8 x 8, men on the dark squares, red moves down
    sq=.042; a=.10; k=G(); B=8*sq; k.box((B+.036,B+.036,.012),(0,0,.006),'walnut_wood',b=.002); s=flat(k,0,0,.0122,0,B,B); [s.rect(-B/2+i*sq,-B/2+j*sq,-B/2+(i+1)*sq,-B/2+(j+1)*sq,'oak_dark_wood' if (i+j)%2==0 else 'pine_wood',.0002) for i in range(8) for j in range(8)]; k.box((.0014,B+.036,.0006),(0,0,.0124),'black_crackle')
    def man(kk,x,y,z,mm,king=False,rot=0.):
        for lv in range(2 if king else 1): zz=z+.0085*lv; kk.lathe([(.0150,0),(.0162,.001),(.0162,.0068),(.0150,.0080),(.0118,.0080),(.0112,.0068),(.0066,.0068),(.0060,.0080),(0,.0080)],(x+.0008*lv,y,zz),mm,14)
    pos=lambda c:(-B/2+('abcdefgh'.index(c[0])+.5)*sq,-B/2+(int(c[1])-.5)*sq)
    for c in 'a1 c1 g1 b2 d2 h2 e3 c5'.split(): x,y=pos(c); man(k,x+q.uniform(-.003,.003),y+q.uniform(-.003,.003),.0126,'draught_cream_ink',c=='g1')
    for c in 'b8 f8 h8 a7 e7 g7 d6 h6 g5'.split(): x,y=pos(c); man(k,x+q.uniform(-.003,.003),y+q.uniform(-.003,.003),.0126,'draught_red_ink')
    put(g,k,turned((-.05,.02,Z),a)); z=Z+.0004
    for i,(x,y,mm) in enumerate(((.24,-.20,'draught_red_ink'),(.285,-.215,'draught_red_ink'),(.262,-.250,'draught_red_ink'),(-.33,.22,'draught_cream_ink'),(-.335,.262,'draught_cream_ink'),(-.29,.30,'draught_cream_ink'))): man(g,x,y,z,mm)
    man(g,-.332,.24,z+.0084,'draught_cream_ink')
    # tin of dominoes, some out of it
    k=G(); k.box((.17,.095,.052),(0,0,.026),'tin_steel',b=.004,skip='+z'); k.box((.160,.085,.002),(0,0,.030),'steel_dark'); s=Sheet(k,(0,-.0480,.026),(1,0,0),(0,0,1),.16,.045); s.l=.0006; s.rect(-.078,-.020,.078,.020,'card_green'); s.l=.0010; s.type('DOMINOES',0,-.006,.0145,'paper_old',mono=False,align='C',bold=.15,wob=0)
    def dom(kk,M,a_,b_):
        d=G(); d.box((.024,.048,.008),(0,0,.004),'black_crackle',b=.0012); t=flat(d,0,0,.0081,0,.024,.048); t.l=.0002; t.rule(-.009,0,.009,0,.0008,'china_dial'); P={0:(),1:((0,0),),2:((-1,1),(1,-1)),3:((-1,1),(0,0),(1,-1)),4:((-1,1),(1,1),(-1,-1),(1,-1)),5:((-1,1),(1,1),(0,0),(-1,-1),(1,-1)),6:((-1,1),(1,1),(-1,0),(1,0),(-1,-1),(1,-1))}
        for n_,o in((a_,.012),(b_,-.012)): [t.fill([(u*.0062+.0017*math.cos(h*1.0472),o+w*.0062+.0017*math.sin(h*1.0472)) for h in range(6)],'china_dial',.0003) for u,w in P[n_]]
        put(kk,d,M)
    [dom(k,turned((-.055+.028*i,.012*(i%2),.031+.0085*(i%2)),q.uniform(-.3,.3)),q.randrange(7),q.randrange(7)) for i in range(5)]; put(g,k,turned((.29,.24,z),-.25)); [dom(g,turned((x,y,z),a_),n_,m_) for x,y,a_,n_,m_ in((.16,.33,.7,6,3),(.20,.375,-.3,3,1),(.34,.10,1.2,5,5))]
    # score sheet, pencil stub, an ash tray, a cup
    s=flat(g,.33,-.05,z,-.35,.105,.15,corner(.105,.15,1,1,.04,.012),4,.7); s.body('paper_white',4,5); s.hand('Carl  Sam',-.046,.056,.0098,'ink_blue'); s.rule(-.046,.049,.046,.049,.0006,'ink_blue'); s.rule(.000,.066,.000,-.050,.0005,'ink_blue')
    for u,n_ in((-.044,17),(.006,4)):
        for i in range(n_): r_=i//5; x=u+.0065*(i%5)+0; y=.036-.018*r_; s.ink([(x,y),(x+.001,y+.012)],.0009,'ink_blue') if i%5<4 else s.ink([(x-.0285,y+.002),(x-.003,y+.010)],.0009,'ink_blue')
    k=G(); k.pipe([(0,-.030,.0036),(0,.028,.0036)],.0034,'wax_green_ink',6); k.lathe([(.0033,-.030),(.0006,-.041)][::-1],(0,0,.0036),'pine_wood',6,'Y'); put(g,k,turned((.40,.0,z),.5)); g.lathe([(.040,0),(.046,.004),(.050,.026),(.046,.026),(.040,.008),(0,.007)],(-.34,-.20,z),'amber_glass',16,cap=(1,0)); [g.pipe([(-.34+.03*math.cos(t),-.20+.03*math.sin(t),z+.012),(-.34+.055*math.cos(t),-.20+.055*math.sin(t),z+.030)],.0036,'butt_paper',6) for t in(.6,2.4)]; g.lathe([(.030,.010),(0,.013)],(-.34,-.20,z),'ash_ink',10); cup(g,.12,-.34,z,.036,.066,a=.6,m='china_dial',rim='china_blue_ink',tea='water_plain_ink',saucer=False)
    [g.lathe([(r,.0003),(r-.0035,.0004)],(x,y,Z),'ink_coffee_thin',20) for x,y,r in((.02,-.36,.036),(-.22,.36,.034))]; [g.quad((x,-W/2-.0022,Z-.026),(x+.05,-W/2-.0022,Z-.026),(x+.05,-W/2-.0022,Z-.004),(x+.01,-W/2-.0022,Z-.004),'crumb_paper') for x in(.26,)]
    col('col_a',(W,W,Z+.02),(0,0,(Z+.02)/2)); done(g,'table_games',8500,views=('front','face'),shots=[shot('top',(.15,-.85,1.45),(0,-.02,.74))])
def medicine_cabinet():
    """Enamelled steel wall cabinet 0.50 x 0.62 with a glass door that stands open a little; bottles left inside. Back at y 0, origin in the middle."""
    g=new(.35,dust=.20,low=0); W,H,D=.50,.62,.17; m='enamel'; g.box((W,.004,H),(0,-.003,0),m); [g.box((W,D,.012),(0,-D/2,z*(H/2-.006)),m,b=.002) for z in(-1,1)]; [g.box((.012,D,H-.024),(x*(W/2-.006),-D/2,0),m) for x in(-1,1)]; [g.box((x_,.004,h_),(a,-D+.002,b),m) for x_,h_,a,b in((.022,H-.02,-W/2+.017,0),(.022,H-.02,W/2-.017,0),(W-.03,.022,0,H/2-.017),(W-.03,.022,0,-H/2+.017))]
    S=(-H/2+.014,-.105,.095); [g.box((W-.03,D-.03,.005),(0,-D/2+.005,z),'glass') for z in S[1:]]; [g.box((W-.03,.004,.010),(0,-D+.022,z),m) for z in S[1:]]; q=random.Random(5)
    B=[(S[0],(-.18,'amber_glass',.026,.12,('IODINE',)),(-.105,'green_glass',.028,.14,('POISON',)),(-.01,'jar_flint_glass',.036,.115,('SALTS',)),(.095,'amber_glass',.025,.11,('ETHER',)),(.175,'amber_glass',.022,.085,('DROPS',))),(S[1],(-.17,'jar_flint_glass',.032,.105,('SWABS',)),(-.07,'amber_glass',.022,.10,('SYRUP',)),(.12,'amber_glass',.027,.13,('SLEEPING','DRAUGHT'))),(S[2],(-.12,'amber_glass',.020,.08,('BROMIDE',)),(.03,'jar_flint_glass',.030,.10,('LINT',)))]
    for z,*L in B: [jar(g,x,-.085+q.uniform(-.015,.012),z+.0025 if z!=S[0] else z,r,h,mm,t_,q.uniform(-.3,.3),seed=i+int(z*9)) for i,(x,mm,r,h,t_) in enumerate(L)]
    k=G(); k.lathe([(.019,-.045),(.019,.045)],(0,0,0),'amber_glass',10,'X',cap=(1,1)); k.lathe([(.011,.045),(.011,.055)],(0,0,0),'plastic_black',8,'X',cap=(1,1)); put(g,k,turned((.17,-.09,S[2]+.0215),.4)); [g.lathe([(0,.0),(.0045,.0008),(.0045,.0022),(0,.003)],(.09+.013*i,-.07-.013*(i*7%4),S[2]+.0026),('pill_white_ink','pill_blue_ink')[i%2],8) for i in range(6)]
    for i in range(3): r_=.019; g.lathe([(r_,-.030),(r_,.030)],(.02+.042*i-.05*(i==2)+.0,-.085+.004*i,S[1]+.0225+(.033 if i==2 else 0)),'gauze_fabric' if 0 else 'cloth_white_fabric',12,'Y',cap=(1,1))
    # door, open 38 degrees, hinged on the left
    l=G(); dw,dh=W-.004,H-.004; [l.box((.045,.014,dh),(x,0,0),m,b=.003) for x in(.0225,dw-.0225)]; [l.box((dw-.09,.014,.045),(dw/2,0,z*(dh/2-.0225)),m,b=.003) for z in(-1,1)]; l.box((dw-.088,.003,dh-.088),(dw/2,.001,0),'glass'); s=hung(l,dw/2,.17,-.0014,0,.36,.1); s.l=.0006; s.type('MEDICINES',0,0,.032,'exit_green_paint',mono=False,align='C',bold=.15,wob=0); s.type('NURSE ONLY',0,-.030,.013,'exit_green_paint',mono=False,align='C',bold=.15,wob=0); l.lathe([(.007,-.022),(.012,-.020),(.012,-.016),(.006,-.010),(.006,0)],(dw-.022,-.007,-.02),'chrome_bright',11,'Y',cap=(1,0)); l.lathe([(.006,-.001),(.006,0)],(dw-.022,-.007,-.06),'chrome_bright',9,'Y',cap=(1,0)); l.box((.0018,.001,.007),(dw-.022,-.0084,-.06),'black_crackle'); chips(l,(dw,-.007,-dh/2),(dw,-.007,dh/2),fN,(1,0,0),7,.008,.003,'rust_spot',3); chips(l,(0,-.007,-dh/2),(dw,-.007,-dh/2),fN,(0,0,-1),6,.008,.003,'rust_spot',4)
    [l.ink if 0 else l.quad((x0,-.0012,z0),(x1,-.0012,z1),(x1+.0018,-.0012,z1),(x0+.0018,-.0012,z0),'print_white') for x0,z0,x1,z1 in((.08,-.25,.14,-.12),(.14,-.12,.11,-.02),(.14,-.12,.26,-.09),(.26,-.09,.31,-.255))]; c=Sheet(l,(.23,.0035,-.02),(-1,0,0),(0,0,1),.13,.17,None,4,.6); c.l=.0; c.body('paper_old'); c.l=.0005; c.type('TAKEN OUT',-.056,.066,.0075,'ink',mono=False,bold=.14); [c.hand(t_,-.056,.046-.0155*i,.0078,'ink_blue') for i,t_ in enumerate(('16 Nov  4  L.P.','17 Nov  9  L.P.','18 Nov  12 L.P.','19 Nov  all of it'))]
    put(g,l,Matrix.Translation((-W/2+.002,-D-.008,0))@Matrix.Rotation(-math.radians(38),4,'Z')); [g.lathe([(.005,z-.025),(.005,z+.025)],(-W/2+.001,-D-.004,0),'steel_worn',8,cap=(1,1)) for z in(-.2,.2)]; streaks(g,-.2,.2,-H/2+.02,-D-.0004,3,.02,.006,'rust_spot',2)
    done(g,'medicine_cabinet',7000,wall=True,views=('front','face'),shots=[shot('in',(.30,-.75,.10),(.02,-.05,-.02))])
def slippers():
    """A pair of brown felt slippers, trodden down at the heel, one turned away as if somebody had stepped out of them asleep."""
    g=new(.25,dust=.22,low=.02)
    def one(M,s,seed):
        k=G(); L=.268; W=lambda t:(.030+.018*math.sin(min(1,t*1.15)*math.pi*.92+.35)**1.0)*(1 if t<.97 else .7); n=17   # t 0 heel (+y) .. 1 toe (-y)
        def loop(z,o,zf=None):
            out=[]
            for j in range(26):
                a=2*math.pi*j/26; y=-math.cos(a); x=math.sin(a); t=(1+y*-1)/2 if 0 else (1-math.cos(a))/2; w=(.0345+.0125*math.sin(math.pi*min(1,t*1.02)**1.5))*(abs(x)**.48)*(1 if x>0 else -1); out.append((w*(1+o)+.006*s*math.sin(math.pi*t),L*(.5-t)*(1+o*.35),z if zf is None else zf(t,abs(x))))
            return out
        r0,r1=loop(0,0),loop(.010,.03); k.strip([r0,r1],'felt_sole_ink',False,True); k.add(r0,[tuple(range(26))[::-1]],'felt_sole_ink'); k.add(loop(.011,-.10),[tuple(range(26))],'felt_in_wool')
        # upper: over the toes a vault, round the heel a low trodden edge
        he=lambda t,x:(.024+.010*math.sin(t*9+seed) if t<.18 else .046+.014*min(1,(t-.18)/.3))
        T=[.36,.42,.52,.64,.76,.86,.94,.980,.997]; rows=[]
        for t in T: w=(.0345+.0125*math.sin(math.pi*min(1,t*1.02)**1.5))*(2*math.sqrt(max(1e-4,t*(1-t))))**.48*1.0; h=(.060 if t<.6 else .060-.030*((t-.6)/.4)**1.6 if t<.95 else .027 if t<.99 else .0125)+.0025*math.sin(t*40); rows.append([(-w*math.cos(b)*1.02+.006*s*math.sin(math.pi*t),L*(.5-t),.009+(h-.009)*math.sin(b)**.75) for b in[math.pi*i/12 for i in range(13)]])
        k.strip([r for r in rows[::-1]],'felt_fabric',True); k.strip([[(x*.93,y,max(.0095,z*.955-.001)) for x,y,z in r] for r in rows[:4]],'felt_in_wool',True); k.pipe(rows[0],.0034,'cloth_red_fabric',5)
        A=[j for j in range(27) if 1]; edge=loop(0,.03); wall=[]   # heel part from one side round the back to the other
        idx=[j%26 for j in range(-6,7)]; e0=[edge[j] for j in idx]; tt=[(1-math.cos(2*math.pi*j/26))/2 for j in range(-6,7)]; hh=[min(.054,.020+.10*max(0,t-.10)**1.1+.004*math.sin(j*1.7+seed)) for j,t in enumerate(tt)]
        o0=[(x,y,.009) for x,y,_ in e0]; o1=[(x*1.0,y*1.0+(.006 if t<.1 else 0),h*.6) for (x,y,_),h,t in zip(e0,hh,tt)]; o2=[(x*.95,y-(.012 if t<.1 else 0),h) for (x,y,_),h,t in zip(e0,hh,tt)]; k.strip([o0,o1,o2],'felt_fabric',True); k.strip([[(x*.93,y*.985,z) for x,y,z in r][::-1] for r in(o0,o1,o2)],'felt_in_wool',True); k.pipe(o2,.0030,'cloth_red_fabric',5)
        [ball(k,(.006*s+a*.008,-.012-.010*(abs(a)),.0625),.0062,'felt_in_wool',7,4,(1.1,1,.6),.3,i) for i,a in enumerate((-1,0,1))]; put(g,k,M)
    one(turned((-.062,.0,0),.06),1,1); one(turned((.075,-.035,0),-.42),-1,2); aged(lambda p,nn,s,c: lerp(c,(c[0]*1.25,c[1]*1.22,c[2]*1.15),max(0,min(.55,.9*(nz(p.x*30,p.y*30)-.1)))) if s==11 else None); done(g,'slippers',2200,views=('front','top'),shots=[shot('near',(.18,-.42,.30),(0,0,.02))])
def walking_frame():
    """Welded walking frame of light metal, 0.84 high: grips worn, four rubber feet, a name on a strip of plaster, a cloth bag tied to the front."""
    g=new(.3,dust=.14); m='alu_steel'; W,H=.56,.84; q=random.Random(3); SX={}
    for x in(-1,1):   # each side is one bent tube: front leg, hand rail, back leg
        g.pipe(fillet([(x*(W/2-.0),-.235,.02),(x*(W/2-.035),-.150,H),(x*(W/2-.035),.150,H),(x*(W/2),.235,.02)],.075,6),.0125,m,9); g.pipe([(x*(W/2-.035),-.085,H),(x*(W/2-.035),.095,H)],.0175,'bakelite_ink',10); [g.lathe([(.0195,y),(.0195,y+.003)],(x*(W/2-.035),0,H),'bakelite_ink',10,'Y',cap=(1,1)) for y in(-.085,-.045,-.005,.035,.075,.095)]; g.pipe([(x*(W/2-.016),-.198,.40),(x*(W/2-.016),.198,.40)],.0095,m,8)
        for y in(-1,1): X,Y=x*(W/2),y*.236; g.lathe([(.0245,0),(.0250,.006),(.0170,.022),(.0160,.055)],(X,Y,0),'rubber',11,cap=(1,1)); [g.lathe([(.0045,-.0145),(.0045,.0145)],(x*(W/2-.0052*(z/.13)),y*(.236-.014*(z/.13)),z+.01),'steel',7,'X',cap=(1,1)) for z in(.13,)]
    for z in(.40,.70): Y=-.236+.0858*(z/.82); X=W/2-.035*(z/.82); g.pipe([(-X,Y,z),(X,Y,z)],.0105,m,8); [g.lathe([(.0165,-.010),(.0145,.012)],(x*X,Y,z),m,9,'X') for x in(-1,1)]
    # plaster with the name round the front bar
    zb=.70; yb=-.236+.0858*(zb/.82); s=Sheet(g,(.10,yb-.0112,zb),(1,0,0),(0,0,1),.095,.018,lambda u,v:-(.0112-math.sqrt(max(1e-9,.0112**2-min(v*v,.0112**2*.98)))),3,.8); s.body('paper_old',3,4); s.l=.0008; s.hand('E. Moss',-.040,-.0045,.0100,'ink_blue',bold=.12); g.lathe([(.0110,.052),(.0110,.148)],(0,yb,zb),'paper_old',10,'X')
    # bag of flowered cloth on the front bar with knitting needles in it
    rows=[]
    for i,(z,w,d) in enumerate(((.69,.118,.016),(.655,.120,.026),(.58,.130,.042),(.50,.138,.050),(.455,.125,.040),(.440,.090,.012))): rows.append([(-.085+w*math.cos(a)*(1+.04*math.sin(a*7+i)),yb-.016-d*.6-d*math.sin(a)*(1+.10*math.sin(a*5+i))*-1*-1,z) for a in[2*math.pi*j/22 for j in range(22)]])
    g.strip(rows[::-1],'quilt_b_fabric',True,True); g.add(rows[-1],[tuple(range(22))[::-1]],'quilt_b_fabric'); g.add([(x,y,z-.012) for x,y,z in rows[0]],[tuple(range(22))],'black_crackle'); g.pipe([V3(p) for p in rows[0]],.0042,'quilt_a_fabric',5,closed=True)
    for x in(-.175,.005): g.pipe([(x+a_,yb+b_,z) for a_,b_,z in((0,-.018,.690),(0,-.013,.708),(0,.004,.7135),(0,.013,.700),(0,.004,.687),(0,-.012,.690))],.0032,'quilt_a_fabric',5); [g.pipe([(x,yb-.018,.695),(x+.020*s_,yb-.026,.668),(x+.026*s_,yb-.024,.640)],.0030,'quilt_a_fabric',4) for s_ in(-1,1)]
    [(g.pipe([(-.10+.03*i,yb-.030,.60),(-.06+.05*i,yb-.032,.80)],.0022,'silver_steel',5),ball(g,(-.06+.05*i,yb-.032,.802),.0055,'cloth_red_fabric',7,4)) for i in(0,1)]; ball(g,(-.13,yb-.026,.685),.030,'cloth_red_fabric',10,6,(1.1,.8,1),.10)
    done(g,'walking_frame',4600,views=('front','back'),shots=[shot('bag',(.25,-.95,.95),(-.02,-.15,.62))])
def pill_cups():
    """The evening round: a tray with paper cups on name cards; most were never emptied. The names agree with the ward board."""
    g=new(.25,dust=.16,low=0); W,D=.40,.28; q=random.Random(8); R=[rloop(w,d,r,z,k=4) for w,d,r,z in((W-.03,D-.03,.03,0),(W-.004,D-.004,.038,.014),(W,D,.04,.016),(W-.008,D-.008,.036,.0155),(W-.034,D-.034,.028,.0025))]; g.strip(R,'tray_enamel_ink',False,True); g.add(R[-1],[tuple(range(len(R[-1])))],'tray_enamel_ink'); g.add(R[0],[tuple(range(len(R[0])))[::-1]],'tray_enamel_ink')
    N=('1 FINCH','2 LIND','3 ABEL','4 CRANE','5 MOSS','6 PIKE','7 MARSH','8 TULL','9 VOSS','10 DUNN','11 QUILL','12 REEDISH'); z=.0027
    for i,nm in enumerate(N):
        x=-.135+.090*(i%4); y=.085-.082*(i//4); flatcard(g,x,y-.031,z,.076,.017,nm,.0082,q.uniform(-.05,.05),'paper_white','ink',False,i+1,.6); sub=i in(2,6,11)
        if i==9: g_=G(); g_.lathe([(.0135,0),(.0190,.030),(.0203,.0305),(.0180,.0295),(.0128,.0012),(0,.0012)],(0,0,0),'cup_paper',14); put(g,g_,Matrix.Translation((x+.012,y,z+.0165))@Matrix.Rotation(1.9,4,'Z')@Matrix.Rotation(math.pi/2-.16,4,'X')); continue
        g.lathe([(.0135,0),(.0190,.030),(.0203,.0305),(.0180,.0295),(.0128,.0012),(0,.0012)],(x,y,z),'cup_paper',11)
        if not sub: [g.lathe([(0,0),(.0042,.0006),(.0042,.0022),(0,.0028)],(x+.0062*math.cos(a),y+.0062*math.sin(a),z+.0016+.0024*(j==2)),('pill_white_ink','pill_blue_ink','pill_pink_ink')[(i+j)%3],6) for j,a in enumerate((q.random()*6,q.random()*6+2,1.))]
        else: g.lathe([(0,0),(.0042,.0006),(.0042,.0022),(0,.0028)],(x,y,z+.0016),'black_crackle',8) if 0 else None
    [g.lathe([(0,0),(.0042,.0006),(.0042,.0022),(0,.0028)],(x,y,z),mm,8) for x,y,mm in((.075,-.095,'pill_blue_ink'),(.100,-.088,'pill_white_ink'),(.17,-.115,'pill_pink_ink'))]; tumbler(g,.165,.105,z,.026,.080)
    s=flat(g,-.255,-.02,.0,.16,.11,.15,corner(.11,.15,-1,1,.04,.012),6,.6); s.body('paper_yellow'); s.type('EVENING  19 NOV',-.047,.058,.0062,'ink',mono=False,bold=.14); s.rule(-.047,.052,.047,.052); [s.hand(t_,-.047,.038-.0160*i,.0083,'ink_blue') for i,t_ in enumerate(('3, 7, 12: none.','They sleep.','The others would','not wake up to','take theirs.','          L.P.'))]
    done(g,'pill_cups',4600,ground=True,views=('desk','front'),shots=[shot('near',(.0,-.38,.36),(-.02,0,0))])
def books_pile():
    """Seven books from the day room, stacked by somebody who had time; the top one lies open on its face, glasses beside it."""
    g=new(.45,dust=.26,low=0); q=random.Random(12); z=0; T=(('THE HUMAN BRAIN','book_green_leather',.17,.245,.042,'butt_paper'),('DISEASES OF SLEEP','leather_wine',.16,.235,.036,'butt_paper'),('A HISTORY OF THE VALLEY','book_tan_leather',.155,.230,.030,'ink'),('CHESS FOR ALL','book_grey_leather',.145,.215,.026,'paper_white'),('BIRDS OF THE SNOW LINE','book_b',.140,.205,.030,'butt_paper'),('CLOCKS AND WATCHES','leather_brown',.135,.200,.024,'butt_paper'))
    for i,(t,m,w,h,th,tm) in enumerate(T):   # spines face -y: the book's height runs along x
        k=G(); c=.0028; k.box((h,w,c),(0,0,c/2),m,b=.0008); k.box((h,w,c),(0,0,th-c/2),m,b=.0008); n=6; k.strip([[(x,-w/2+.004-.006*math.sin(math.pi*j/n),c*.4+(th-c*.8)*j/n) for x in(-h/2,0,h/2)] for j in range(n+1)],m,True); k.box((h-.008,w-.010,th-2*c),(0,.002,th/2),'paper_old'); [k.box((h-.0082,.0004,.0007),(0,w/2-.0028,th*f),'paper_dark') for f in(.25,.42,.6,.78)]; [k.strip([[(x+d,-w/2+.0032-.0062*math.sin(math.pi*j/n),c*.4+(th-c*.8)*j/n) for d in(0,.0022)] for j in range(1,n)],tm) for x in(-h/2+.018,-h/2+.024,h/2-.026,h/2-.020)]
        s=Sheet(k,(0,-w/2-.0021,th/2),(1,0,0),(0,0,1),h,th); s.l=.0005; sz=min(.0125,(h-.075)/(len(t)*.80*.92)); s.type(t,0,-sz/2,sz,tm,mono=False,align='C',bold=.15,wob=0); [k.quad(*[(a*h/2-a*u,b_*w/2-b_*v+0*(b_),th+.0004) for u,v in((0,0),(.016,0),(0,.014),(0,.014))][::(1 if a*b_>0 else -1)][:4],'paper_dark') if 0 else None for a in(-1,1) for b_ in(-1,1)]
        put(g,k,turned((q.uniform(-.010,.010),q.uniform(-.008,.008),z),q.uniform(-.13,.13))); z+=th+.0003
    # the last one face down like a roof
    k=G(); w,h=.125,.185
    for s_ in(-1,1): P=[(0,.034),(s_*.018,.033),(s_*.06,.022),(s_*w,.004)]; k.strip([[(x,y,zz) for x,zz in P] for y in(-h/2,h/2)][::1 if s_>0 else -1],'cloth_red_fabric' if 0 else 'leather_green',True); k.strip([[(x*.97,y,zz-.0035-.004*(j==1)) for j,(x,zz) in enumerate(P)] for y in(-h/2+.003,h/2-.003)][::-1 if s_>0 else 1],'paper_old',True); [k.strip([[(x*.97,y,zz-.0032) for x,zz in P],[(x*.97,y,max(.0,zz-.012)) for x,zz in P]][::1 if (y*s_)>0 else -1],'paper_old') for y in(-h/2+.003,h/2-.003)]
    put(g,k,turned((-.012,.0,z),1.35)); k=G()   # reading glasses on the floor in front
    for s_ in(-1,1): k.pipe([(s_*.032+.021*math.cos(a),0,.020+.0175*math.sin(a)) for a in[2*math.pi*j/14 for j in range(14)]],.0017,'bakelite_ink',5,closed=True); k.lathe([(0,.0),(.0205,0)],(s_*.032,0,.020),'glass',14,'Y'); k.pipe([(s_*.053,0,.027),(s_*.056,.02,.026),(s_*.052,.095,.012),(s_*.050,.120,.0022)],.0016,'bakelite_ink',5)
    k.pipe([(-.012,0,.024),(0,-.002,.028),(.012,0,.024)],.0017,'bakelite_ink',5); put(g,k,Matrix.Translation((.045,-.165,.0014))@Matrix.Rotation(.35,4,'Z')); done(g,'books_pile',3600,views=('front','face'),shots=[shot('spines',(.05,-.62,.22),(0,0,.09))])
def picture_frame_wall():
    """Colour print of a mountain lake in a worn gilt frame 0.62 x 0.46, hanging crooked; the glass is cracked, damp came in from below. Back at y 0, origin in the middle."""
    g=new(.12,dust=.16,low=0); W,H,F=.62,.46,.040; k=G(); k.box((W-.02,.010,H-.02),(0,-.006,0),'card_grey')
    for s in(-1,1):
        for (a,b) in(((-W/2,s*H/2),(W/2,s*H/2)),((s*W/2,-H/2),(s*W/2,H/2))):
            hz=a[1]==b[1]; o=lambda p,d,y:((p[0]-math.copysign(d,p[0]),y,p[1]-math.copysign(d,p[1]))); fl=(s<0)==hz
            for pr,mm in((((0,-.001),(0,-.018),(.005,-.026),(.013,-.028),(.021,-.022)),'frame_gold_ink'),(((.021,-.022),(.024,-.019),(.030,-.020),(.034,-.018),(F,-.012)),'gold_brass')): rows=[[o(a,d,y),o(b,d,y)] for d,y in pr]; k.strip(rows if fl else [r[::-1] for r in rows],mm)
            [k.pipe([V3(o(a,.0215,-.0215))*(1-t)+V3(o(b,.0215,-.0215))*t for t in(0,1)],.0022,'frame_gold_ink',5)]
    y0=-.0112; m=hung(k,0,0,y0,0,W-2*F+.004,H-2*F+.004,None,3,.35); m.body('mat_paper',8,6); w,h=.43,.285; s=hung(k,0,.012,y0-.0003,0,w,h,None,2,.1); s.l=.0002; vg=lambda c,u,v:tuple(x*(1-.25*(abs(u)/(w/2))**4-.2*(abs(v)/(h/2))**4)*(1+.05*nz(u*300,v*300)) for x in c); hz=-.030
    ridge=lambda u,b,a,f,p:b+a*(nz(u*f+p,p)+.5*nz(u*f*2.7+p,3)+.22*nz(u*f*7+p,9))
    m1=lambda u:ridge(u,.040,.060,9,2.)+.040*math.exp(-((u+.05)/.05)**2); m2=lambda u:ridge(u,.010,.030,11,5.)
    sky=lambda v:(.36+.36*max(0,1-(v-hz)/.13),.46+.20*max(0,1-(v-hz)/.13),.56+.0*max(0,1-(v-hz)/.13))
    def mount(u,v): t=(v-hz)/max(.02,m1(u)-hz); sn=max(0,min(1,(t-.62+.25*nz(u*60,v*60))*5)); r=(.20+.10*nz(u*50,v*25),.25+.10*nz(u*50,v*25),.33+.08*nz(u*50,v*25)); lit_=.85+.45*max(0,nz(u*38+v*20,2)); return tuple((a*(1-sn)+b*sn)*lit_ for a,b in zip(r,(.86,.86,.87)))
    grid(s,-w/2,hz,w/2,h/2,10,8,lambda u,v:vg(sky(v),u,v)); n=44; U=[-w/2+w*i/n for i in range(n+1)]
    def land(f,c,l,nv,base=hz):
        rows=[]
        for j in range(nv+1):
            r=[]
            for u in U: v=base+(f(u)-base)*j/nv; p=s.P(u,v,l); tint(tuple(p),tuple(max(.01,min(1,x)) for x in vg(c(u,v),u,v))); r.append(p)
            rows.append(r)
        k.strip(rows,'photo_paper')
    land(m1,mount,.0006,7); land(m2,lambda u,v:(.20+.07*nz(u*70,v*50),.27+.08*nz(u*70,v*50),.22),.0010,3)
    grid(s,-w/2,-h/2,w/2,hz,22,14,lambda u,v:vg(tuple(a*(.80+.16*math.sin(v*420+3*nz(u*20,v*60))) for a in((.42,.48,.50) if abs(u+.05)>.05+.25*(hz-v) else (.64,.66,.66))),u,v),.0010)
    for x,hh in((-.205,.150),(-.185,.115),(-.160,.135),(.150,.10),(.172,.165),(.200,.140)):   # firs on both shores
        b=-.060-.05*(abs(x)>.17); [poly(s,[(x-.020*(1-t)*hh/.13-.003,b+hh*t),(x+.020*(1-t)*hh/.13+.003,b+hh*t),(x,b+hh*(t+.32))],vg((.09+.03*t,.14+.05*t,.10+.02*t),x,b),.0014+.0001*i) for i,t in enumerate((.10,.28,.46,.64))]; poly(s,[(x-.002,b-.004),(x+.002,b-.004),(x+.002,b+hh*.12),(x-.002,b+hh*.12)],(.10,.07,.05),.0013)
    blob(s,[(-w/2,-h/2),(-.10,-h/2),(-.125,-.105),(-.16,-.082),(-w/2,-.055)],lambda u,v:vg((.20+.09*nz(u*90,v*90),.24+.09*nz(u*90,v*90),.13),u,v),None,3,.0012); blob(s,[(w/2,-h/2),(w/2,-.062),(.17,-.075),(.13,-.10),(.08,-h/2)],lambda u,v:vg((.18+.09*nz(u*90,v*90),.22+.09*nz(u*90,v*90),.12),u,v),None,3,.0012)
    poly(s,[(.010,-.075),(.022,-.082),(.052,-.082),(.066,-.073),(.050,-.076),(.024,-.076)],(.24,.13,.09),.0016); poly(s,[(.012,-.0835),(.064,-.0835),(.058,-.089),(.020,-.089)],(.24,.27,.27),.0014); poly(s,[(.034,-.076),(.042,-.076),(.041,-.060),(.0375,-.056),(.034,-.061)],(.16,.13,.14),.0018)   # a boat with one person, seen from behind
    s.l=.0004; m.l=.0006; m.type('MORNING ON THE LAKE',0,-h/2-.012,.0085,'ink_soft',mono=False,align='C',bold=.12,wob=0)
    # damp, cracks, a wire and a nail
    aged(lambda p,nn,su,c: lerp(c,(c[0]*.62+.05,c[1]*.50+.03,c[2]*.30),max(0,min(.85,1.7*max(0,1-(p.z+H/2-.03)/(.085+.05*nz(p.x*9,2)))))) if su in(15,0) and p.y>-.016 and p.y<-.010 else None)
    G2=hung(k,0,0,-.0160,0,W-2*F,H-2*F); G2.l=.0; c0=(.115,.060); q=random.Random(4)
    for a in(.2,.9,1.7,2.35,3.05,3.9,4.7,5.5):
        L=q.uniform(.10,.30); P=[c0]; a_=a
        for i in range(4): a_+=q.uniform(-.22,.22); x=max(-W/2+F,min(W/2-F,P[-1][0]+L/4*math.cos(a_))); z=max(-H/2+F,min(H/2-F,P[-1][1]+L/4*math.sin(a_))); P.append((x,z))
        G2.ink(P,.0006,'print_white')
    G2.ink([(c0[0]+.024*math.cos(a)*(1+.2*math.sin(a*3)),c0[1]+.020*math.sin(a)) for a in[.5*i for i in range(9)]],.0005,'print_white'); chips(k,(-W/2,-.018,-H/2),(W/2,-.018,-H/2),fN,(0,0,-1),7,.016,.004,'china_dial',2); chips(k,(W/2,-.018,-H/2),(W/2,-.018,H/2),fN,(1,0,0),4,.016,.004,'china_dial',5)
    put(g,k,Matrix.Rotation(.045,4,'Y')); g.pipe([(-.16,-.004,H/2-.03),(0,-.006,H/2+.055),(.16,-.004,H/2-.03)],.0011,'steel_worn',4); g.lathe([(.004,-.022),(.004,-.020),(.0018,-.019),(.0018,0)],(0,0,H/2+.057),'steel_worn',8,'Y',cap=(1,0)); done(g,'picture_frame_wall',7500,wall=True,views=('face','front'),shots=[shot('near',(.06,-.42,.02),(.05,0,.0))])
run([tv_stand,armchair_ward,table_games,medicine_cabinet,slippers,walking_frame,pill_cups,books_pile,picture_frame_wall])
