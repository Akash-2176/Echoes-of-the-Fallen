"""Mid-1980s estate car, worn, no brand. Front -Y, driver on +X. Real size 4.79 x 1.71 x 1.46, wheelbase 2.64."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _carkit import *
reset(); ao_reach(.16)
FAST='--fast' in sys.argv
# ---------- colours ----------
M=lambda n,h,k='matte':mat(n,h,k)
M('body','1B3238','paint'); M('bodyin','1C2224'); M('black','1F2224','gloss'); M('rub','25282A'); M('tyre','26282A'); M('under','121415'); M('bright','9DA3A6','metal'); M('alu','9EA4A6','metal'); M('wheelp','8F9496','metal')
M('refl','D3D8DA','metal'); M('lens','A9AEAE','gloss'); M('flute','C9CDCB','gloss'); M('red_lens','6A1F1D','gloss'); M('red_dark','431615','gloss'); M('clear_lens','8E8D86','gloss'); M('smoke_lens','6B6454','gloss'); M('snowc','C6D1DE'); M('scut','25292B'); M('platec','A3A196')
M('mirrorf','D9E2E8','mirror'); M('slat','2E3234','gloss'); M('void','0B0C0D')
M('dash','726E69','leather'); M('dtop','938E86'); M('dash2','75726D'); M('face','3F4143'); M('knob','2B2D30','gloss'); M('knobp','83868A','gloss'); M('mark','C9C7BC'); M('thread','B9B1A0'); M('strip','8E9293','metal')
M('seat','8B7B66','leather'); M('seat2','9C8C76','cloth'); M('seatd','6B6052'); M('head','A7A399'); M('visor','B2AEA3'); M('trim','A19D96'); M('carpet','7A7268','cloth'); M('mat','4A4B4B'); M('belt','3A3B3D','cloth')
M('dial','15181B'); M('wheelr','35373A','leather'); M('hub','6B6A6A'); M('flask','5E7466','gloss'); M('map1','B9C2B0'); M('map2','8FA3A0'); M('ticket','D6D4C8')
M('lampglow','DDEBFF','glow'); M('dialglow','B9CCD2','glow'); M('telltale','3A6B58','glow')
BODY=[]; INT=[]; DOOR=[]; DGL=[]; WGL=[]; LGL=[]; LAMP=[]; GLOW=[]
FA,RA,WZ=-1.53,1.11,.307; UP=lambda c:(0,0,1); OUT=lambda c:(c.x,0,(c.z-.75)*.6)
# ---------- skin of the sides: x as a function of (y, height) ----------
PL=[(.15,.780),(.22,.800),(.32,.826),(.44,.846),(.56,.856),(.66,.858),(.72,.855)]; PU=[(.72,.855),(.78,.848),(.84,.836),(.89,.822),(.93,.806)]
SK=.72                                                                     # soft crease under the rubbing strip
def T(y): return .935-.118*(max(0,-.75-y)/1.5)**1.25                       # bonnet line drops to the front
def flare(y,v):
    f=0
    for c in(FA,RA):
        d=math.hypot(y-c,v-WZ); k=sm(1-(d-.372)/.115); f=max(f,k*.021*sm((v-.16)/.2))
    return f
def X(y,v):
    if v<=.93: x=cspline(PL,v) if v<=SK else cspline(PU,v)
    else: t=(v-.93)/.455; x=.801-.173*t+.011*math.sin(math.pi*min(1,max(0,t)))
    if y<-1.1: x-=.080*((-1.1-y)/1.15)**2.2
    if y>1.3: x-=.042*((y-1.3)/.95)**2
    return x+flare(y,v)
def side(s,off=0): return lambda y,v:(s*(X(y,v)+off),y,v)
def zs(y): return T(y)-.062
def wingpt(y,q):
    """Side, shoulder and wing top in one sweep. q: height up to .72, then stretched to the shoulder, .86-.94 round it, .94-1.16 inward."""
    if q<=.72: return Vector((X(y,q),y,q))
    z1=zs(y); g=lambda q:X(y,.72+(q-.72)*1.0)
    if q<=.86: z=.72+(q-.72)*(z1-.72)/.14; return Vector((X(y,min(.90,.72+(z-.72)*.86)),y,z))
    x1=X(y,min(.90,.72+(z1-.72)*.86)); x2,z2=x1-.060,T(y)+.001
    if q<=.94:
        t=(q-.86)/.08; a=(-.012,.085); b=(-.080,.012); h0,h1,h2,h3=2*t**3-3*t*t+1,t**3-2*t*t+t,3*t*t-2*t**3,t**3-t*t
        return Vector((h0*x1+h1*a[0]+h2*x2+h3*b[0],y,h0*z1+h1*a[1]+h2*z2+h3*b[1]))
    t=(q-.94)/.22; return Vector((x2+(.592-x2)*t,y,z2+.010*t*(1-.35*t)))
def wing_f(s): return lambda y,q:(lambda p:(s*p.x,p.y,p.z))(wingpt(y,q))
def arc(cy,r,a0,a1,n): return [(cy+r*math.cos(math.radians(a0+(a1-a0)*i/n)),WZ+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def scr(u,t):
    """Windscreen: u across -1..1, t up 0..1."""
    k=1-u*u; b=Vector((.765*u,-.800-.16*k,.922+.012*k)); q=Vector((.612*u,-.262-.07*k,1.383+.030*k)); p=b.lerp(q,t); p.y-=.012*math.sin(math.pi*t); return p
def wingtop():
    r=[]
    for q in(.98,1.04,1.10,1.16):
        y=-.80
        for _ in range(4): y=scr(min(1,wingpt(y,q).x/.765),0).y-.030
        r.append((y,q))
    return r
R=.372
wing=[(-.757,.205),(-.765,.93)]+wingtop()+[(-2.236,1.16),(-2.236,.862),(-2.128,.862),(-2.128,.50),(-2.10,.36),(-1.95,.29)]+arc(FA,R,183,-14.8,20)
fdoor=[(-.750,.205),(-.759,.915),(-.735,.930),(-.215,1.375),(.248,1.375),(.267,.925),(.267,.205)]
fwin=[(-.630,.955),(-.195,1.335),(.212,1.335),(.228,.955)]
rdoor=[(.273,.205),(.273,.925),(.254,1.375),(1.022,1.375),(1.065,.925),(1.065,.69)]+arc(RA,.386,99,195.4,10)
rwin=[(.317,.955),(.300,1.335),(.985,1.335),(1.020,.955)]
quart=[(1.071,.925),(1.028,1.375),(2.020,1.375),(2.225,.925),(2.232,.900),(2.155,.898),(2.155,.50),(2.13,.40),(1.90,.36),(1.475,.29)]+arc(RA,R,2.6,96,11)
qwin=[(1.125,.955),(1.075,1.335),(1.945,1.335),(2.105,.955)]
YS=[-2.18,-2.06]+[FA+k*.115 for k in range(-4,5)]+[-.9,-.6,-.42,-.2,.05]+[.45]+[RA+k*.115 for k in range(-4,5)]+[1.72,1.86,2.02]
VS=[.30,.41,.52,.62,.72,.82,.92]; WVS=VS[:-2]+[.79,.86,.888,.914,.94,1.05]; GVS=VS+[1.07,1.22]
def cuts(p,ls,k): lo=min(q[k] for q in p); hi=max(q[k] for q in p); return [l for l in ls if lo+.012<l<hi-.012]
def skin(nm,poly,win,s,f=None,vs=GVS): return skinpanel(nm,poly,[rounded(win,.035,3)] if win else [],f or side(s),cuts(poly,YS,0),cuts(poly,vs,1),'body',want=OUT)
def window(nm,win,s,out,gl):
    """Black rubber frame that stands a little proud, then the pane."""
    a=dense(rounded(win,.035,2),.30); g=lambda d,o:[side(s,o)(*p) for p in inset(a,d)]
    out.append(orient(loft(nm+'_seal',[g(-.012,.0005),g(-.010,.0055),g(.010,.002),g(.014,-.014)],'black',50),OUT)); b=inset(a,.012); gl.append(orient(surfpoly(nm+'_g',b,side(s,-.008)),OUT))
def surfpoly(nm,b,f,m='glass'): return skinpanel(nm,b,[],f,(),cuts(b,[1.08,1.21],1),m,r=0,step=.6)[0]
def ribbon(nm,pts,sec,s,off,m,f=None):
    """Moulding on the skin along (y, height): sec is a list of (out, up)."""
    P=[Vector((f or side(s,off))(y,v)) for y,v in pts]; k=len(sec); vs=[(p.x+s*o,p.y,p.z+u) for p in P for o,u in sec]; n=len(P)
    return orient(soft(mesh(nm,vs,[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(n-1) for j in range(k-1)]+[tuple(range(k)),tuple((n-1)*k+j for j in reversed(range(k)))],m),40),lambda c:(s,0,0))
STR=[(-.006,-.017),(.007,-.014),(.010,-.007),(.010,.007),(.007,.014),(-.006,.017)]; BRI=[(.009,-.0045),(.0125,-.003),(.0125,.003),(.009,.0045)]
def strip(y0,y1,s):
    n=max(1,round(abs(y1-y0)/.45)); p=[(y0+(y1-y0)*i/n,.735) for i in range(n+1)]; return [ribbon('st',p,STR,s,0,'black'),ribbon('st',p,BRI,s,0,'bright')]
def handle(y,s):
    z=.812; x=X(y,z); t=math.atan((X(y,.84)-X(y,.78))/.06); q=(0,s*t,0); fr=[(a,b) for a,b in squircle(.158,.050,12,.35)]; W=lambda a,b,d:(s*(x+d+(b)*math.tan(t)),y+a,z+b)
    o=[loft('hf',[[W(a,b,-.002) for a,b in fr],[W(a*.985,b*.96,.0045) for a,b in fr],[W(a*.93,b*.80,.0045) for a,b in fr],[W(a*.90,b*.70,-.009) for a,b in fr]],'black',40,cap1=True)]
    o+=[rb('hl',(.010,.118,.021),(s*(x+.000),y,z+.004),'bright',q,.004),cyl('hk',.008,.004,(s*(X(y+.02,.765)+.001),y+.095*0+.01,.765),'alu',(0,math.pi/2,0),10)]; return [orient(o[0],lambda c:(s,0,0))]+o[1:]
for s in(1,-1):
    BODY+=skin('wing',wing,None,s,wing_f(s),WVS); BODY+=skin('quart',quart,qwin,s); window('qw',qwin,s,BODY,WGL)
    BODY+=skin('rdoor',rdoor,rwin,s); window('rw',rwin,s,BODY,WGL); BODY+=handle(.94,s)
    D,G=(DOOR,DGL) if s==1 else (BODY,WGL)
    D+=skin('fdoor',fdoor,fwin,s); window('fw',fwin,s,D,G); D+=handle(.145,s)
    D+=strip(-.742,.260,s); BODY+=strip(.281,1.058,s)+strip(1.078,2.135,s)+strip(-2.118,-.766,s)
    # belt moulding under the windows
    for y0,y1,L in((-.70,.262,D),(.279,1.060,BODY),(1.076,2.19,BODY)): L.append(ribbon('bm',[(y0+(y1-y0)*i/3,.938) for i in range(4)],[(-.004,-.008),(.006,-.006),(.006,.006),(-.004,.008)],s,.001,'black'))
    # sill with its step
    BODY.append(orient(ext_y('sill',[(s*.800,.222),(s*.806,.214),(s*.802,.165),(s*.770,.150),(s*.70,.150),(s*.70,.222)],-1.165,.735,'rub'),lambda c:(s*(abs(c.x)-.74),0,(c.z-.19)*2)) if 0 else rb('sill',(.10,1.90,.075),(s*.756,-.215,.183),'rub',(0,0,0),.012))
    # rolled arch lips and wheel wells
    for c in(FA,RA):
        A=arc(c,R-.001,196,-16,16); n=len(A); f=wing_f(s) if c==FA else side(s); P=[Vector(f(*p)) for p in A]; nn=[]
        vs=P+[p+Vector((s*.002,-(p.y-c)*.022,-(p.z-WZ)*.022)) for p in P]+[p+Vector((-s*.030,-(p.y-c)*.03,-(p.z-WZ)*.03)) for p in P]
        BODY.append(orient(soft(mesh('lip',vs,[(k*n+i,k*n+i+1,(k+1)*n+i+1,(k+1)*n+i) for k in(0,1) for i in range(n-1)],'body'),60),lambda q:(s*.3,(c-q.y),WZ-q.z)))
        C=arc(c,R+.004,205,-25,14); n=15; BODY.append(orient(soft(mesh('well',[(s*.80,y,z) for y,z in C]+[(s*.50,y,z) for y,z in C]+[(s*.50,c,.2)],[(i,i+1,n+i+1,n+i) for i in range(n-1)]+[(n+i,n+i+1,2*n) for i in range(n-1)],'under')),lambda q:(s*.4,c-q.y,WZ-q.z)))
        # mud flap
        y=c+R+.028; BODY.append(rb('flap',(.20,.010,.235),(s*.742,y+.012,.205),'rub',(math.radians(7),0,0),.004))
    # dark jambs behind the shut lines
    for ln in ([(-.754,.2),(-.762,.925)],[(.270,.2),(.270,.925),(.251,1.375)],[(1.068,.70),(1.068,.925),(1.025,1.375)]):
        for a,b in zip(ln,ln[1:]):
            f=side(s,-.020); k=4; BODY.append(orient(mesh('jamb',[f(a[0]+(b[0]-a[0])*i/k+d,a[1]+(b[1]-a[1])*i/k) for i in range(k+1) for d in(-.03,.03)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k)],'under'),OUT))
# fuel flap on the right rear wing, air outlets behind the side glass
def patch(s,poly,off,m,k=3,r=.02,seg=1): return skinpanel('patch',rounded(poly,r,k),[],side(s,off),(),(),m,r=.0022,depth=.004,step=.20,seg=seg,want=OUT)
ff=[(1.62,.60),(1.62,.79),(1.80,.79),(1.80,.60)]; ff=[(y,z+.0) for y,z in ff]
BODY+=patch(-1,[(1.665,.535),(1.665,.705),(1.835,.705),(1.835,.535)],.0006,'under',4,.03)+patch(-1,[(1.6695,.5395),(1.6695,.7005),(1.8305,.7005),(1.8305,.5395)],.0032,'body',4,.028)
for s in(1,-1):
    BODY+=patch(s,[(1.985,.785),(1.985,.850),(2.115,.850),(2.115,.785)],.003,'black',2,.010)
    for i in range(6): y=2.003+i*.0188; BODY.append(orient(mesh('lv',[side(s,.0045)(y,.795),side(s,.0045)(y+.009,.795),side(s,.0045)(y+.012,.840),side(s,.0045)(y+.003,.840)],[(0,1,2,3)],'void'),OUT))
# ---------- windscreen, bonnet, cowl ----------
WS=[surf('ws',lambda a,t:scr((a*2-1)*.968,.03+.932*t),8,4,'glass')]
def frame(u0,u1,t0,t1,m,o0,n,k=1):
    f=lambda a,t:scr(u0+(u1-u0)*a,t0+(t1-t0)*t)+Vector((0,-1,.62)).normalized()*(o0*math.sin(math.pi*min(1,max(0,(t if abs(u1-u0)>.5 else a))))+.001); return surf('ring',f,n if abs(u1-u0)>.5 else 3,3 if abs(u1-u0)>.5 else n,m)
BODY+=[frame(-1,1,-.002,.040,'rub',.006,14),frame(-1,1,.952,1.004,'black',.006,14),frame(-1.004,-.950,0,1,'black',.006,7),frame(.950,1.004,0,1,'black',.006,7)]
FY=lambda x:-2.266+.030*(x/.585)**2                                        # front line in plan
def bz(x,y): w=.335+.075*max(0,min(1,(y+2.27)/1.35)); return T(y)+.0062+.020*(1-(x/.585)**2)+.011*sm((w-abs(x))/.028+.5)
def bon(a,t):
    x=(a*2-1)*.585; y1=scr(x/.765,0).y-.112; y0=FY(x); y=y0+(y1-y0)*t; return (x,y,bz(x,y))
BA=sorted({0,1}|{.5+k*d for k in(-1,1) for d in(0,.1,.2,.27,.285,.30,.315,.33,.345,.36,.42,.47)}); BT=[0,.03,.10,.25,.45,.65,.83,1]
BODY.append(orient(surf('bonnet',bon,BA,BT,'body'),UP))
def edge(nm,f,pts,out,r,depth,seg=3,m='body',want=None,flat=False):
    P=[Vector(f(*p)) for p in pts]; N=[]; O=[]
    for p,q in zip(pts,P):
        n=Vector((0,0,1)) if flat else fnormal(f,*p); n=-n if n.dot(Vector(want(q)))<0 else n; d=Vector(out); d=(d-n*d.dot(n)).normalized(); N.append(n); O.append(d)
    return orient_soft(lip(nm,P,N,O,r,depth,m,seg,False))
def level(o,n,z):
    for v in list(o.data.vertices)[-n:]: v.co.z=z
    return o
BODY.append(level(edge('nose',bon,[(a if 0<a<1 else abs(a-.001),.001) for a in BA],(0,-1,0),.020,.052,4,want=UP,flat=True),len(BA),.762))
BODY+=[edge('bs',bon,[(k,t if 0<t<1 else abs(t-.001)) for t in BT],(k*2-1,0,0),.003,.02,1,want=UP) for k in(.001,.999)]+[edge('br',bon,[(a if 0<a<1 else abs(a-.001),.999) for a in BA],(0,1,0),.004,.02,1,want=UP)]
QS=[.862,.875,.89,.905,.92,.94,1.0,1.08,1.158]
for s in(1,-1):
    f=wing_f(s); BODY.append(level(edge('wnose',f,[(-2.235,q) for q in QS],(0,-1,0),.020,.050,4,want=lambda c:(s*max(0,abs(c.x)-.70)*8,0,.3)),len(QS),.752))
    BODY.append(orient(surf('gap',lambda a,t:(s*(.578+.022*a),-2.25+1.36*t,T(-2.25+1.36*t)-.018),1,8,'under'),UP))
def cow(a,t):
    x=(a*2-1)*.600; p=Vector((x,scr(x/.765,0).y-.106,0)); p.z=bz(min(.585,max(-.585,x)),p.y)-.002; q=scr(x/.765,-.01); r=p.lerp(q,t); r.z-=.010*math.sin(math.pi*t); return r
BODY.append(orient(surf('cowl',cow,12,4,'scut'),UP))
for s in(1,-1):
    for i in range(11): x=s*(.175+i*.0235); a=(x/.6+1)/2; BODY.append(orient(mesh('slot',[Vector(cow(a+da,t))+Vector((0,0,.0012)) for da,t in((-.004,.18),(.004,.18),(.004,.66),(-.004,.66))],[(0,1,2,3)],'void'),UP))
# ---------- roof and tail ----------
def Yr(v): return cspline([(.36,2.262),(.52,2.280),(.72,2.279),(.90,2.262),(1.00,2.222),(1.15,2.157),(1.385,2.050)],v)
def tail(x,v,off=0): xr=x/.80; return (x,Yr(v)+.030*(1-xr*xr)+off,v)
RP=[(0,.0),(.25,.004),(.5,.013),(.72,.026),(.88,.042),(.96,.056),(1,.075)]
def roof(a,t):
    u=a*2-1; yf=scr(u,1).y-.004; yr=2.045+.028*(1-u*u); y=yf+(yr-yf)*t; e=max(0,.12-t)/.12
    return (.630*u,y,1.460-cspline(RP,abs(u))-.030*e*e*(1-abs(u)**4)-.030*max(0,(t-.88)/.12)**2)
RA_=[0,.02,.05,.12,.25,.5,.75,.88,.95,.98,1]
BODY.append(orient(surf('roof',roof,RA_,[0,.025,.06,.12,.30,.50,.70,.88,.93,.965,1],'body'),UP)); BODY.append(edge('rback',roof,[(min(.999,max(.001,a)),.999) for a in RA_],(0,1,0),.016,.030,3,want=UP))
for s in(1,-1):
    # screen pillar
    def ap(a,t):
        q=side(s,-.002); y0,z0=(-.745,.932); y1,z1=(-.222,1.379); e=Vector(q(y0+(y1-y0)*t,z0+(z1-z0)*t)); b=scr(s,t)+Vector((0,-.004,.0025)); p=b.lerp(e,a); n=Vector((s*.75,-.55,.35)); return p+n*.010*math.sin(math.pi*a)
    BODY.append(orient(surf('apil',ap,3,7,'body'),lambda c:(s,-1,.5))); BODY.append(orient(surf('apil2',lambda a,t:Vector(side(s,-.002-.016*a)(-.745+.523*t+.030*a,.932+.447*t-.006*a)),1,6,'under'),lambda c:(s,-.2,.3)))
    BODY.append(tube('gutter',[(s*.796,-.812,.936),(s*.716,-.52,1.180),(s*.640,-.268,1.386),(s*.638,-.20,1.390),(s*.638,.9,1.390),(s*.636,2.02,1.387)],.0075,'black',6))
    # roof rail on feet
    rz=1.482; BODY.append(limb('rail',[(s*.545,.36,1.425),(s*.545,.40,1.470),(s*.545,.47,rz),(s*.545,1.10,rz+.003),(s*.545,1.76,rz-.006),(s*.545,1.83,1.462),(s*.545,1.87,1.415)],[.0125]*7,'black',6))
    for y in(.44,1.11,1.79): BODY.append(rb('rfoot',(.034,.075,.05),(s*.545,y,1.448),'black',(0,0,0),.002,1))
    # rounded rear corner between side and tailgate
    gx=lambda v:cspline([(.50,.712),(.90,.712),(1.0,.676),(1.15,.624),(1.375,.548)],v); ye=lambda v:cspline([(.50,2.16),(.88,2.20),(.925,2.225),(1.15,2.123),(1.375,2.020)],v)
    def rc(a,v):
        p=Vector(side(s)(ye(v),v)); q=Vector(tail(s*gx(v),v)); L=(q-p).length*.9; t=a; h0,h1,h2,h3=2*t**3-3*t*t+1,t**3-2*t*t+t,3*t*t-2*t**3,t**3-t*t; m0=Vector((0,L*1.15,0)); m1=Vector((-s*L*1.15,0,0)); return p*h0+m0*h1+q*h2+m1*h3
    BODY.append(orient(surf('rcor',rc,6,[.898,.94,1.0,1.08,1.17,1.26,1.34,1.385],'body'),lambda c:(s,1,0))); BODY.append(orient(surf('rcor',lambda a,v:rc(a,v),7,[.50,.7,.9],'under'),lambda c:(s,1,0)))
gate=[(.704,.500),(.704,.90),(.668,1.0),(.616,1.15),(.541,1.366),(-.541,1.366),(-.616,1.15),(-.668,1.0),(-.704,.90),(-.704,.500)]
gwin=[(.600,.972),(.508,1.312),(-.508,1.312),(-.600,.972)]; gw=rounded(gwin,.055,4); BK=lambda c:(0,1,.1)
def gatef(x,v): d=.010*sm((.255-abs(x))/.03+.5)*sm((v-.63)/.03+.5)*sm((.80-v)/.03+.5); p=tail(x,v); return (p[0],p[1]-d-.004*sm((v-.585)/-.02+.5),p[2])
BODY+=skinpanel('gate',gate,[gw],gatef,[-.45,-.272,-.238,.238,.272,.45],[.575,.614,.646,.72,.784,.816,.92,1.12],'body',want=BK)
BODY.append(orient(surf('gbk',lambda a,v:tail((a*2-1)*(gx(v)+.012),v,-.020),1,[.48,.9,1.0],'under'),BK)); BODY.append(orient(surf('gbk',lambda a,v:tail((a*2-1)*(gx(v)+.012),v,-.020),1,[1.345,1.39],'under'),BK))
for s in(1,-1): BODY.append(orient(surf('gbk',lambda a,v:tail(s*(gx(v)-.03+.045*a),v,-.020),1,[.98,1.1,1.2,1.35],'under'),BK))
g=lambda d,o:[tail(*p,o) for p in inset(dense(gw,.4),d)]
BODY.append(orient(loft('gseal',[g(-.014,.0005),g(-.012,.006),g(-.003,.007),g(.012,.002),g(.016,-.016)],'black',50),BK)); b=inset(gw,.014); WGL.append(orient(skinpanel('gg',b,[],lambda x,v:tail(x,v,-.008),[-.3,0,.3],[1.14],'glass',r=0,step=.6)[0],BK))
# ---------- lamps ----------
def wrap(nm,path,z0,z1,m,nb,rip,out=.0,na=None,ends=True,crown=.004,lean=0):
    """Lens that runs round a corner. path: smooth (x,y) points; ripples across its height."""
    P=[Vector(p) for p in path]; L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
    fx=[(l/L[-1],p.x) for l,p in zip(L,P)]; fy=[(l/L[-1],p.y) for l,p in zip(L,P)]; c=sum(P,Vector((0,0)))/len(P)
    def f(a,b):
        x,y=cspline(fx,a),cspline(fy,a); e=1e-3; t=Vector((cspline(fx,a+e)-cspline(fx,a-e),cspline(fy,a+e)-cspline(fy,a-e))).normalized(); n=Vector((t.y,-t.x))
        if n.dot(Vector((x,y))-Vector((0,0 if y>0 else 0)))<0: n=-n
        d=out+crown*(1-(2*b-1)**8)*(1-(2*a-1)**10)+(.0016*abs(math.sin(math.pi*b*rip)) if rip else 0); return (x+n.x*d,y+n.y*d+lean*(b),z0+(z1-z0)*b)
    na=na or 10; o=surf(nm,f,[0,.02]+[i/na for i in range(1,na)]+[.98,1],[0,.03]+[i/nb for i in range(1,nb)]+[.97,1],m); return orient(o,lambda q:(q.x,q.y*.6,0))
for s in(1,-1):
    TP=[(s*.716,2.292),(s*.745,2.290),(s*.772,2.283),(s*.795,2.266),(s*.808,2.240),(s*.814,2.205),(s*.818,2.160)]
    BODY.append(wrap('tback',TP,.516,.896,'black',1,0,-.004,8,crown=0))
    for z0,z1,m,r in((.522,.612,'red_lens',2),(.616,.690,'smoke_lens',2),(.694,.766,'clear_lens',2),(.770,.890,'red_lens',3)): BODY.append(wrap('tl',TP,z0,z1,m,r*2,r,.006,5))
    BODY.append(loft('tcap',[[(x*1.0,y,.8915) for x,y in TP]+[(s*.716,2.16,.8915)],[(x+s*.006,y+.006,.8915) for x,y in TP]+[(s*.716,2.16,.8915)]],'black',30,cap1=True))
    # front: lamp unit between the grille and the indicator
    x0,x1,z0,z1=.352,.640,.560,.744; y0,y1=FY(x0)+.006,FY(x1)+.006
    LF=lambda a,b,d:(s*(x0+(x1-x0)*a),y0+(y1-y0)*a-d,z0+(z1-z0)*b+.010*d)
    def bowl(a,b,l=0): u,w=(2*a-1)*1.35,(2*b-1); return LF(a,b,-.010-.062*max(0,1-(u*u*.60+w*w*.62)/1.02)-.006*max(0,1-abs(b-.5)*8)*0+l)
    BODY.append(orient(surf('bowl',bowl,10,7,'refl'),lambda c:(0,-1,0)))
    c=Vector(LF(.5,.5,-.045)); BODY+=[cyl('bulb',.011,.040,c,'lens',(math.pi/2,0,0),10),cyl('bulbs',.0165,.010,c+Vector((0,.022,0)),'alu',(math.pi/2,0,0),12),cyl('bulbt',.0105,.006,c+Vector((0,-.022,0)),'slat',(math.pi/2,0,0),10),rb('shade',(.034,.018,.004),c+Vector((0,-.004,-.016)),'alu',(0,0,0),.001,1)]
    LAMP+=[orient(surf('lit',lambda a,b:bowl(a,b,.007),[i/10 for i in range(1,10)],[i/7 for i in range(1,7)],'lampglow'),lambda c:(0,-1,0)),cyl('litb',.013,.044,c,'lampglow',(math.pi/2,0,0),8)]
    # glass with flutes: pale ribs, a plain band, and a clear pane in front
    def rib(a0,a1,b0,b1,d=.001): return orient(mesh('rib',[LF(a0,b0,d),LF(a1,b0,d),LF(a1,b1,d),LF(a0,b1,d)],[(0,1,2,3)],'flute'),lambda c:(0,-1,0))
    for i in range(1,24):
        a=i/24; mid=.24<a<.76; BODY+=[rib(a-.0024,a+.0024,.02,.27)]+([rib(a-.0016,a+.0016,.27,.74)] if (i%2==0 or not mid) else [])+[rib(a-.0024,a+.0024,.74,.98)]
    BODY+=[rib(0,1,b-.006,b+.006,.0015) for b in(.27,.74)]
    LGL.append(orient(surf('glass_l',lambda a,b:LF(a,b,.004+.010*(1-(2*a-1)**4)*(1-(2*b-1)**4)),8,[0,.08,.5,.92,1],'glass'),lambda c:(0,-1,0)))
    fr=lambda e,d:[LF(a,b,d) for a,b in rounded([(-e,-e*1.5),(1+e,-e*1.5),(1+e,1+e*1.5),(-e,1+e*1.5)],.03,2)]
    BODY.append(orient_soft(weigh(loft('lframe',[fr(-.002,.004),fr(.008,.006),fr(.020,.002),fr(.024,-.020)],'lens',50))))
    # indicator round the corner, thin dark gap between
    IP=[(s*.654,FY(.654)+.004),(s*.700,FY(.70)+.006),(s*.738,FY(.72)+.016),(s*.762,FY(.72)+.040),(s*.775,FY(.72)+.075),(s*.781,-2.134)]
    BODY.append(wrap('iback',IP,.553,.750,'black',1,0,-.006,8,crown=0)); BODY.append(wrap('ind',IP,.628,.744,'clear_lens',6,3,.001,5)); BODY.append(wrap('ind',IP,.560,.624,'smoke_lens',4,2,.001,5))
    BODY.append(orient(surf('uplamp',lambda a,b:(s*(.34+.42*a),FY(min(.72,.34+.42*a))+.02+.05*max(0,a-.85)/.15,.50+.055*b),6,1,'body'),lambda c:(0,-1,0)))
    BODY.append(ribbon('chr',[(0,0),(1,0)],[(0,0)],s,0,'bright') if 0 else orient(weigh(loft('chr',[[(s*x,FY(min(x,.72))-.004+e+max(0,x-.72)*.5,.751+h) for x in(.345,.45,.55,.65,.70,.735,.755)] for e,h in((.012,-.004),(-.006,-.004),(-.009,0),(-.006,.004),(.012,.004))],'bright')),lambda c:(0,-1,.3)))
BODY.append(orient(surf('fback',lambda a,b:((a*2-1)*.74,FY((a*2-1)*.6)+.085,.50+.27*b),6,1,'void'),lambda c:(0,-1,0)))
# grille: bright frame, deep horizontal slats, three uprights
gf=lambda e,d:[(x,FY(x)+.004-d,z) for x,z in dense(rounded([(-.336-e,.556-e),(.336+e,.556-e),(.336+e,.746+e),(-.336-e,.746+e)],.018,3),.12)]
BODY.append(orient_soft(weigh(loft('gframe',[gf(-.012,.012),gf(-.007,.017),gf(-.001,.016),gf(.002,-.02)],'bright',50))))
for i in range(8):
    z=.5755+i*.0215; BODY.append(orient(soft(mesh('gs',[(x,FY(x)+dy,z+dz) for dy,dz in((.040,.004),(-.001,.0065),(-.004,.002),(-.001,-.003),(.038,-.001)) for x in(-.324,0,.324)],[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(4) for k in range(2)],'slat'),30),lambda c:(0,-.4 if abs(c.z-z-.0015)<.0035 else 0,c.z-z-.0015)))
for x in(-.243,-.162,-.081,0,.081,.162,.243): BODY.append(box('gu',(.006,.030,.172),(x,FY(x)+.012,.651),'slat'))
# ---------- bumpers ----------
def bump(p0,sg):
    p=[(x,y*sg) for x,y in p0]; p=p+[(-x,y) for x,y in reversed(p) if x]; 
    if sg>0: p=p[::-1]
    P=[Vector(q) for q in p]; n=len(P); N=[]
    for i in range(n): d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); v=Vector((d.y,-d.x)); v=v if v.dot(P[i])>0 else -v; N.append(v)
    def sw(nm,sec,m,z,a=35,cap=True,rng=None):
        ii=rng or range(n); k=len(sec); vs=[(P[i].x+N[i].x*o,P[i].y+N[i].y*o,z+u) for i in ii for o,u in sec]; r=len(ii); fs=[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(r-1) for j in range(k-1)]
        if cap: fs+=[tuple(range(k)),tuple((r-1)*k+j for j in reversed(range(k)))]
        o=weld(soft(mesh(nm,vs,fs,m),a)); return o
    BODY.append(sw('bump',[(-.055,-.088),(.010,-.088),(.030,-.070),(.036,-.030),(.036,-.012),(.030,-.007),(.030,.003),(.036,.008),(.036,.034),(.031,.052),(.018,.064),(-.055,.070)],'rub',.440,28))
    BODY.append(sw('bch',[(-.004,.070),(.004,.075),(.004,.085),(-.006,.090),(-.050,.090)],'bright',.440,40)); BODY.append(sw('bln',[(.0345,.0140),(.0385,.0155),(.0385,.0205),(.0345,.022)],'bright',.440,20))
    for i in (6,n-7): BODY.append(rb('bclip',(.026,.060,.030),(P[i].x+N[i].x*-.018,P[i].y+N[i].y*-.018,.440+.080),'black',(0,0,math.atan2(N[i].y,N[i].x)-math.pi/2),.002,1))
FBP=[(.842,1.945),(.846,2.03),(.847,2.12),(.842,2.19),(.826,2.245),(.796,2.285),(.750,2.312),(.68,2.330),(.50,2.346),(.25,2.357),(0,2.361)]
RBP=[(.842,1.60),(.849,1.75),(.850,1.95),(.849,2.12),(.842,2.20),(.826,2.255),(.796,2.293),(.750,2.318),(.68,2.334),(.40,2.350),(0,2.357)]
bump(FBP,-1); bump(RBP,1)
BODY+=[orient(surf('val',lambda a,b:((a*2-1)*.74,-2.262+.05*abs(a*2-1)**3+.10*(1-b)**1.5,.215+.15*b),10,3,'under'),lambda c:(0,-1,-.2)),orient(surf('valr',lambda a,b:((a*2-1)*.76,2.24-.05*abs(a*2-1)**3-.12*(1-b)**1.5,.235+.15*b),8,3,'body'),lambda c:(0,1,-.2)),orient(surf('ltail',lambda a,v:tail((a*2-1)*.71,v,-.004),8,[.37,.45,.52],'body'),BK)]
BODY+=[box('under',(1.36,3.5,.04),(0,-.12,.215),'under'),box('under2',(1.1,.8,.10),(0,1.85,.33),'under'),lathe('exh',[(.018,-.02),(.021,-.05),(.021,.12),(.023,.122),(.024,.12),(.024,-.30)],12,'alu','Y',(-.50,2.235,.262)),lathe('exhi',[(0,.03),(.0205,.03)],12,'void','Y',(-.50,2.235,.262))]
# rear: number plate in its recess, handle bar, wiper, hinges
BODY+=[rb('plate',(.305,.006,.152),(0,2.309,.7145),'platec',(math.radians(1),0,0),.004,1),letters('num','KLR 482',.078,(0,2.3128,.708),'fabric_navy',(math.radians(91),0,math.pi)),letters('num','MOUNTAIN STATE',.014,(0,2.3126,.772),'fabric_navy',(math.radians(91),0,math.pi)),rb('ph',(.34,.022,.016),(0,2.306,.806),'black',(0,0,0),.005),
  rb('gh',(.30,.022,.020),(0,2.322,.602),'bright',(0,0,0),.007)]+[rb('ghf',(.03,.022,.026),(x,2.312,.602),'black',(0,0,0),.005) for x in(-.13,.13)]+[cyl('gk',.012,.012,(-.21,2.311,.602),'alu',(math.pi/2,0,0),12),
  cyl('rwp',.020,.030,(.02,2.286,.944),'black',(math.radians(100),0,0),12),beam('rwa',(.02,2.300,.946),(.30,2.258,1.000),.010,.014,'black',(0,1,0)),limb('rwb',[(-.06,2.263,.998),(.20,2.265,.992),(.46,2.236,1.004)],[.005,.006,.004],'rub',5)]
for x in(-.40,.40): BODY.append(rb('hinge',(.055,.10,.016),(x,2.045,1.432),'body',(math.radians(-14),0,0),.006))
# ---------- wipers, aerial, wing mirrors ----------
nrmS=Vector((0,-.62,.78)).normalized()
for u0,u1,t1 in((.05,.70,.080),(-.70,-.06,.070)):
    piv=scr(u0,-.03)+Vector((0,-.035,.004)); BODY+=[cyl('wp',.017,.020,piv,'black',(math.radians(25),0,0),12)]; tip=scr((u0+u1)/2+.06,(t1+.035)/2+.012)+nrmS*.026; BODY.append(limb('wa',[piv+Vector((0,0,.012)),piv.lerp(tip,.22)+nrmS*.012,tip],[.008,.007,.0045],'black',5,True))
    e0,e1=u0+.03,u1; q=[scr(e0+(e1-e0)*k/6,.030+(t1-.030)*k/6) for k in range(7)]; BODY.append(orient(soft(mesh('wbl',[p+nrmS*d+Vector((0,0,h)) for d,h in((.004,0),(.013,.002),(.014,.006),(.004,.004)) for p in q],[(j*7+i,j*7+i+1,((j+1)%4)*7+i+1,((j+1)%4)*7+i) for j in range(4) for i in range(6)],'rub'),40),lambda c:nrmS)); BODY.append(limb('wbf',[p+nrmS*.019 for p in q[1:6]],[.003,.0038,.0045,.0038,.003],'black',5))
BODY+=[limb('aer',[(-.735,-.98,.92),(-.752,-.93,1.12),(-.765,-.885,1.43)],[.004,.0022,.0013],'steel',5),lathe('aerb',[(0,.03),(.008,.028),(.015,.004),(.016,0)],10,'black','Z',(-.735,-.98,.918))]
MYAW=math.radians(17)
def wingmirror(s):
    c=Vector((s*.925,-.520,1.010)); R_=Matrix.Rotation(s*MYAW,3,'Z')@Matrix.Rotation(math.radians(3),3,'X'); n=22; W=lambda sq,d,dx=0:[c+R_@Vector((s*dx+x,d,z)) for x,z in sq]
    S=lambda w,h,p=.42:squircle(w,h,n,p); o=[weigh(loft('mh',[W(S(.186,.116),.010),W(S(.194,.124),.010),W(S(.202,.132),.004),W(S(.204,.134),-.010),W(S(.200,.130),-.036),W(S(.184,.116),-.062),W(S(.150,.092),-.082),W(S(.090,.055),-.092)],'black',60,cap1=True),75),loft('mi',[W(S(.186,.116),.010),W(S(.180,.110),-.004)],'black',60)]
    def face(r,k): t=2*math.pi*k/n; x,z=S(.182,.112)[k%n]; return c+R_@Vector((x*r,-.003-.0*r,z*r))
    vs=[face(r,k) for r in(1,.66,.33) for k in range(n)]+[c+R_@Vector((0,-.003,0))]; fs=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in(0,1) for k in range(n)]+[(2*n+k,2*n+(k+1)%n,3*n) for k in range(n)]
    g=mesh('mg',vs,fs,'mirrorf'); g=orient(setN(g,lambda p,vi:(lambda q:(R_@Vector((q.x*1.3,1,q.z*2.2))+Vector((0,0,.060))).normalized())(R_.transposed()@(g.data.vertices[vi].co-c))),lambda q:(0,1,0)); o.append(g)
    o+=[orient(weigh(loft('ma',[[Vector((s*(.775+.058*t),-.555-.012*t+dy*(1-.25*t),.985-.012*t+dz)) for dy,dz in((-.050,-.030),(.040,-.030),(.045,-.018),(.026,.030),(.012,.038),(-.030,.034),(-.052,.0))] for t in(0,.5,1)],'black',40,True,True)),lambda q:(0,q.y+.56,q.z-.98))]; return o
DOOR+=wingmirror(1); BODY+=wingmirror(-1)
# ---------- wheels ----------
def wheel(nm,s,y,seed):
    A=lambda r,t,h:(s*h,r*math.cos(t),r*math.sin(t)); o=[]
    tr=[(.182,-.070),(.250,-.0940),(.288,-.080),(.297,-.064),(.2985,-.030),(.292,-.027),(.2985,-.024),(.2985,.024),(.292,.027),(.2985,.030),(.297,.064),(.288,.080),(.258,.0930),(.200,.0905),(.182,.070)]
    o.append(lathe('ty',[(r,s*h) for r,h in tr],24,'tyre','X',a=32))
    vs=[];fs=[]; K=22
    for row,(h0,h1,h2) in enumerate(((.034,.066,.082),(-.034,-.066,-.082),(-.019,.019,None))):
        for k in range(K):
            t0=2*math.pi*(k+(.5 if row%2 else 0))/K; w=2*math.pi/K*.64; sk=.06*(1 if row<2 else 2)*(1 if row%2 else -1); b=len(vs); r1=.307
            if h2: P=[(r1,t0,h0),(r1,t0+w,h0),(r1-.001,t0+w+sk,h1),(r1-.001,t0+sk,h1),(.284,t0+w+sk,h2+math.copysign(.005,h2)),(.284,t0+sk,h2+math.copysign(.005,h2)),(.296,t0,h0),(.296,t0+w,h0)]; vs+=[A(*p) for p in P]; fs+=[tuple(b+i for i in q) for q in((0,1,2,3),(3,2,4,5),(0,3,5,6),(1,7,4,2))]
            else: P=[(r1,t0,h0),(r1,t0+w,h0),(r1,t0+w+sk,h1),(r1,t0+sk,h1),(.296,t0,h0),(.296,t0+w,h0),(.296,t0+w+sk,h1),(.296,t0+sk,h1)]; vs+=[A(*p) for p in P]; fs+=[tuple(b+i for i in q) for q in((0,1,2,3),(0,3,7,4),(1,5,6,2))]
    T_=mesh('tread',vs,fs,'tyre'); bm=bmesh.new(); bm.from_mesh(T_.data); bm.normal_update()
    def outw(f): c=f.calc_center_median(); return Vector((0,c.y,c.z)).normalized()
    # orient each block about its own centre
    vis=set()
    for f0 in bm.faces:
        if f0 in vis: continue
        st=[f0]; isl=[]
        while st:
            f=st.pop()
            if f in vis: continue
            vis.add(f); isl.append(f); st+=[g for e in f.edges for g in e.link_faces if g not in vis]
        c=sum((f.calc_center_median() for f in isl),Vector())/len(isl); c-=outw(isl[0])*.006
        for f in isl:
            if f.normal.dot(f.calc_center_median()-c)<0: f.normal_flip()
    bm.to_mesh(T_.data); bm.free(); o.append(T_)
    # steel wheel: rim well, face with ten windows, cap
    rim=[(.186,.080),(.186,.0885),(.180,.0885),(.175,.076),(.170,.050),(.160,.044),(.152,.050)]; o.append(lathe('rim',[(r,s*h) for r,h in rim],24,'wheelp','X',a=40))
    fh=lambda r:cspline([(.040,.076),(.066,.074),(.085,.060),(.105,.058),(.130,.066),(.142,.062),(.152,.050)],r); NW=10
    for k in range(NW):
        t0=2*math.pi*k/NW; dt=2*math.pi/NW; g=lambda r,q,d=0:A(r,t0+q*dt,fh(r)-d); hl=[(.110,.24),(.108,.5),(.110,.76),(.136,.80),(.141,.5),(.136,.20)]
        o.append(orient(skinpanel('sp',[(.152,0),(.152,.33),(.152,.67),(.152,1),(.095,1),(.066,1),(.066,0),(.095,0)],[hl],lambda r,q:g(r,q),(),(),'wheelp',r=0,step=1)[0],lambda c:(s,0,0)))
        o.append(orient(soft(mesh('spw',[g(*p) for p in hl]+[g(p[0],p[1],.022) for p in hl],[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],'wheelp'),50),lambda c:-(Vector((0,c.y,c.z))-Vector((0,A(.125,t0+.5*dt,0)[1],A(.125,t0+.5*dt,0)[2])))))
    o.append(lathe('dr',[(.060,s*.030),(.150,s*.030)],10,'void','X')); o.append(lathe('cap',[(.066,s*.072),(.064,s*.080),(.056,s*.085),(.030,s*.087),(0,s*.088)],14,'bright','X',a=50))
    for k in range(5): t=2*math.pi*(k+.5)/5; o.append(cyl('nut',.0075,.012,A(.0785,t,.070),'alu',(0,math.pi/2,0),6))
    # snow packed into the rim well
    def sn(a,b): t=2*math.pi*a; h=max(0,.35+1.5*nz(math.cos(t),math.sin(t),seed,1.3,seed)); r=.176-(.006+.030*h)*b; return A(r,t,.050+.026*(1-(2*b-1)**2)*min(1,h*2.0+.2)+.018*(1-b))
    o.append(orient(surf('wsnow',sn,20,2,'snow',keep=lambda a,b:.35+1.5*nz(math.cos(2*math.pi*a),math.sin(2*math.pi*a),seed,1.3,seed)>.12),lambda c:(s,0,0)))
    w=kjoin(o,nm); w.location=(s*.722,y,WZ) if y<0 else (s*.712,y,WZ); return w
for i,(nm,s,y) in enumerate((('wheel_fl',1,FA),('wheel_fr',-1,FA),('wheel_rl',1,RA),('wheel_rr',-1,RA))): wheel(nm,s,y,i+3)
# ---------- snow ----------
def lay(name,f,outline,H,seed=0,lipw=.006,rings=((1.0,-.25),(None,.30),(.985,.62),(.94,.86),(.84,.97),(.62,1.0),(.32,1.0)),lump=.35,scale=2.2,edge=.03,up=None):
    """Settled snow on any surface f(u,v): outline in (u,v) metres, wavering edge, soft rolled lip."""
    n=len(outline); cu=sum(p[0] for p in outline)/n; cv=sum(p[1] for p in outline)/n; vs=[]; UPV=Vector(up or (0,0,1))
    O=[]
    for i,(u,v) in enumerate(outline): d=Vector((u-cu,v-cv)); O.append(d*(1+edge*(1.7*nz(u,v,1,5.0,seed)+.30*nz(u,v,2,13.0,seed))/max(.05,d.length)))
    for k,(q,h) in enumerate(rings):
        for d in O:
            L=d.length or 1e-6; e=d*(1+lipw/L) if q is None else d*q; p=Vector(f(cu+e.x,cv+e.y)); g=1+lump*2*nz(cu+e.x,cv+e.y,0,scale,seed)+lump*.7*nz(cu+e.x,cv+e.y,3,scale*3,seed); vs.append(p+UPV*(H*h*(g if h>0 else 1)))
    vs.append(Vector(f(cu,cv))+UPV*H); R_=len(rings); fs=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(R_-1) for i in range(n)]+[((R_-1)*n+i,(R_-1)*n+(i+1)%n,R_*n) for i in range(n)]
    o=soft(mesh(name,vs,fs,'snowc'),80); return orient(o,lambda c:UPV if 0 else (0,0,1)) if 0 else recalc(o)
def recalc(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); up=sum((f.normal.z*f.calc_area() for f in bm.faces),0)
    if up<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o
def box_out(u0,u1,v0,v1,n,p=.30): return [((u0+u1)/2+(u1-u0)/2*math.copysign(abs(math.cos(t))**p,math.cos(t)),(v0+v1)/2+(v1-v0)/2*math.copysign(abs(math.sin(t))**p,math.sin(t))) for t in [2*math.pi*(i+.5)/n for i in range(n)]]
def roofxy(x,y):
    u=max(-.985,min(.985,x/.630)); yf=scr(u,1).y; yr=2.045+.028*(1-u*u); return roof((u+1)/2,max(0,min(1,(y-yf)/(yr-yf))))
BODY.append(lay('sroof',roofxy,box_out(-.612,.612,-.19,2.04,52,.22),.046,3,.004,((1.0,-.25),(None,.34),(.975,.70),(.90,.92),(.62,1.0)),edge=.022,scale=1.7))
hood_=lambda x,y:(x,y,bz(max(-.585,min(.585,x)),y)+.0005)
# wiper well: low drift that climbs the foot of the glass at both ends
def well(x,t): q=scr(max(-1,min(1,x/.765)),0); p=Vector(cow(max(0,min(1,(x/.6+1)/2)),max(0,min(1,t*1.15)))) if t<.87 else scr(x/.765,(t-.87)*.45)+nrmS*.002; p.x=x; return p
for s in(1,-1): BODY.append(lay('swell',lambda a,b,s=s:well(s*a,b),[(a if 1 else 0,b) for a,b in box_out(.20,.70,.02,1.10,22,.60)],.020,5+s,.002,edge=.09,scale=5,rings=((1,-.25),(None,.35),(.92,.75),(.60,1))))
BODY.append(lay('swell',well,box_out(-.24,.17,.20,.90,18,.7),.010,9,.002,edge=.09,scale=6,rings=((1,-.3),(None,.35),(.85,.85),(.45,1))))
# along the leading edge and corners of the bonnet
BR=((1,-.3),(None,.38),(.93,.80),(.62,1.0))
for i,(u0,u1,v0,v1,h,p,e) in enumerate(((-.56,.30,-2.250,-2.10,.015,.60,.07),(.34,.57,-2.245,-2.16,.012,.6,.045))): BODY.append(lay('sbon',hood_,box_out(u0,u1,v0,v1,26 if i==0 else 14,p),h,14+i,.002,BR,edge=e,scale=6))
for s in(1,-1): BODY.append(lay('swing',lambda a,q,s=s:wing_f(s)(a,q),box_out(-1.42 if s>0 else -1.75,-.84,.935,1.14,16,.6),.010,20+s,.002,BR,edge=.07,scale=6))
# bumper tops and the tail
def btop(P0,sg):
    P=[Vector((x,y*sg)) for x,y in P0]; P=P+[Vector((-p.x,p.y)) for p in reversed(P) if p.x]; L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
    m=L[-1]/2; fx=[(l-m,p.x) for l,p in zip(L,P)]; fy=[(l-m,p.y) for l,p in zip(L,P)]
    def f(u,v): p=Vector((cspline(fx,u),cspline(fy,u),.530)); e=.004; d=Vector((cspline(fx,u+e)-cspline(fx,u-e),cspline(fy,u+e)-cspline(fy,u-e),0)).normalized(); n=Vector((d.y,-d.x,0)); n=n if n.dot(Vector((p.x,p.y,0)))>0 else -n; return p+n*v
    return f
SR=((1,-.3),(None,.40),(.70,.95))
fb=btop(FBP,-1); rbk=btop(RBP,1)
for f,rs in((fb,((-.98,-.42,.030),(-.36,.62,.026),(.68,1.02,.034))),(rbk,((-1.02,-.30,.036),(-.26,.98,.042)))):
    for k,(a,b,h) in enumerate(rs): BODY.append(lay('sbump',f,box_out(a,b,-.050,.012,20,.42),h,30+k,.004,SR,edge=.006,scale=5))
BODY.append(lay('sgate',lambda x,v:Vector(tail(x,v))+Vector((0,.004,0)),box_out(-.57,.52,.958,.985,30,.45),.022,41,.003,SR,edge=.006,scale=5,up=(0,.8,.6)))
for s,L in((1,DOOR),(-1,BODY)):
    c=Vector((s*.925,-.520,1.010)); Rm=Matrix.Rotation(s*MYAW,3,'Z'); L.append(lay('smir',lambda x,y,c=c,Rm=Rm:c+Rm@Vector((x,y-.035,.066-.30*max(0,abs(x)-.06)**1.5-.5*max(0,-y-.02)**1.4)),box_out(-.090,.090,-.038,.036,20,.55),.022,44+s,.004,SR,edge=.006,scale=7))
    # snow that has slid against the side glass, and clots on the arch and flap
    BODY.append(lay('sq',lambda y,v,s=s:side(s,.006)(y,v),box_out(1.15,1.62 if s>0 else 1.9,.944,.972,14,.5),.014,50+s,.002,SR,edge=.008,scale=6,up=(s*.75,0,.65)))
# ================= INTERIOR =================
def ext(nm,prof,x0,x1,m,a=40,caps=True,ax='X'):
    """Extrude a (y,z) profile along x, with soft shading over its rounded corners."""
    n=len(prof); g=(lambda x,p:(x,p[0],p[1])) if ax=='X' else (lambda y,p:(p[0],y,p[1])); vs=[g(x0,p) for p in prof]+[g(x1,p) for p in prof]; fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    if caps: fs+=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    o=mesh(nm,vs,fs,m); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return weigh(o,a)
EX=.36; HUB=Vector((EX,-.290,.797)); AX=Vector((0,math.cos(math.radians(25)),math.sin(math.radians(25)))); TILT=math.radians(-65)
I=INT.append; PI2=math.pi/2
INT+=[box('floor',(1.50,1.80,.02),(0,.10,.215),'carpet'),box('load',(1.36,1.12,.03),(0,1.70,.56),'carpet'),box('fire',(1.5,.03,.72),(0,-.80,.55),'carpet'),ext('kick',[(-.79,.22),(-.62,.22),(-.79,.42)],-.74,.74,'carpet'),
  ext('tun',rounded([(-.79,.10),(1.0,.10),(1.0,.35),(-.30,.37),(-.79,.46)],.02,2),-.125,.125,'carpet'),rb('fm',(.40,.52,.012),(.36,-.44,.234),'mat',(0,0,0),.005),rb('fm',(.40,.52,.012),(-.36,-.44,.234),'mat',(0,0,0),.005)]
# ---- dash top pad ----
def pad(a,t):
    u=a*2-1; p=scr(u,0); y0=p.y+.012; y=y0+(-.462-y0)*t; z=.914-.010*u*u-.006*t+.006*math.sin(math.pi*t); return (p.x*(.985-.005*t),y,z)
I(orient(surf('dashtop',pad,14,6,'dash'),UP))
for x0,x1 in((-.66,-.30),(-.20,.12),(.25,.62)):
    n=round((x1-x0)/.022)
    for i in range(n): x=x0+(x1-x0)*(i+.5)/n; a=(x/.765+1)/2; y=pad(a,.20)[1]; z=pad(a,.20)[2]+.001; I(mesh('defr',[(x-.008,y-.010,z),(x+.008,y-.010,z),(x+.008,y+.010,z),(x-.008,y+.010,z)],[(0,1,2,3)],'void'))
I(orient(surf('bulk',lambda a,b:Vector((scr(a*2-1,0).x*.99,scr(a*2-1,0).y+.004,.60+.345*b)),10,1,'scut'),lambda c:(0,1,0)))
# passenger side: rounded pad, ledge, glovebox
low=rounded([(-.62,.900),(-.452,.904),(-.424,.880),(-.436,.800),(-.448,.772),(-.62,.772)],.016,3); I(ext('plow',low,-.752,-.217,'dash'))
low2=rounded([(-.62,.772),(-.424,.770),(-.418,.700),(-.455,.545),(-.60,.505),(-.70,.60),(-.70,.772)],.014,2); I(ext('plow2',low2,-.752,-.180,'dash2'))
low3=rounded([(-.62,.756),(-.440,.756),(-.436,.700),(-.462,.560),(-.60,.515),(-.70,.60),(-.70,.756)],.014,2); I(ext('dlow',low3,.115,.752,'dash2')); I(ext('dlow2',rounded([(-.62,.900),(-.452,.902),(-.424,.880),(-.432,.756),(-.62,.756)],.014,3),.700,.752,'dash'))
def gb_(x0,x1,z0,z1,m,t=.006,r=.012): f=lambda x,z:(x,-.421-(.765-z)*.215-(0 if z<.70 else .0),z); return f
def lowf(x,z): return (x,(-.419-(.700-z)*.239) if z<.700 else (-.4185-(z-.700)*.075),z)
FRONT=lambda c:(0,1,0)
INT+=skinpanel('glove',rounded([(-.250,.752),(-.655,.752),(-.655,.560),(-.250,.560)],.014,3),[],lambda x,z:(lambda p:(p[0],p[1]+.006,p[2]))(lowf(x,z)),(),[.700],'dash',r=.004,depth=.012,step=.2,seg=2,want=FRONT)
INT+=[lathe('gl',[(0,.012),(.011,.012),(.012,.009),(.017,.009),(.019,.006),(.020,0)],16,'strip','Y',(-.452,lowf(0,.722)[1]+.006,.722)),box('gls',(.002,.002,.012),(-.452,lowf(0,.722)[1]+.019,.722),'void')]
def bar(x0,x1,z,y,h=.007): return ext('bar',rounded([(y-.01,z-h/2),(y+.004,z-h/2),(y+.004,z+h/2),(y-.01,z+h/2)],.0025,1),x0,x1,'strip')
I(bar(-.74,-.217,.762,-.424)); 
# ---- binnacle: hooded, from the driver's door to past the centre ----
hood=rounded([(-.86,.884),(-.63,.944),(-.520,.957),(-.432,.957),(-.394,.947),(-.391,.929),(-.408,.924),(-.505,.926),(-.86,.875)],.016,1); HX0,HX1=-.215,.700
HL=[0]
for p_,q_ in zip(hood,hood[1:]): HL.append(HL[-1]+math.dist(p_,q_))
def hoodf(a,t):
    """Crowned across, rolled down and drawn back at both ends."""
    x=HX0+(HX1-HX0)*a; e=abs(2*a-1)**10; k=t*HL[-1]; y=cspline([(l,p[0]) for l,p in zip(HL,hood)],k); z=cspline([(l,p[1]) for l,p in zip(HL,hood)],k); w=sm((y+.75)/.25); return (x,y-.014*e*w,z-.012*e*w+.004*(1-(2*a-1)**2)*w)
I(orient(surf('hood',hoodf,[0,.006,.02,.05,.10,.3,.5,.7,.90,.95,.98,.994,1],[l/HL[-1] for l in HL],'dash'),lambda c:(0,(c.y+.47)*.4,c.z-.936+.02*(c.y<-.55))))
def hz(y): return cspline([(-.86,.884),(-.63,.944),(-.520,.956),(-.432,.957),(-.394,.947)],y)
for yy in(-.4400,-.4290):
    n=68; vs=[];fs=[]; HZ=lambda x,y:hz(y)+.0014+.004*(1-((x-HX0)/(HX1-HX0)*2-1)**2)
    for i in range(n): x=HX0+.040+(HX1-HX0-.080)*i/n; b=len(vs); vs+=[(x,yy-.0007,HZ(x,yy)),(x+.0074,yy-.0007,HZ(x,yy)),(x+.0074,yy+.0007,HZ(x,yy)),(x,yy+.0007,HZ(x,yy))]; fs.append((b,b+1,b+2,b+3))
    I(orient(mesh('stitch',vs,fs,'thread'),UP))
chk=rounded([(-.86,.862),(-.505,.930),(-.418,.934),(-.412,.918),(-.436,.770),(-.86,.770)],.008,1)
for x0,x1,m in((.688,.702,'dash'),(.592,.600,'face'),(.134,.142,'face'),(-.219,-.205,'dash')): I(ext('chk',chk if m=='dash' else [(y-.012,z-.001) for y,z in chk],x0,x1,m))
I(ext('binlip',rounded([(-.56,.764),(-.424,.764),(-.414,.772),(-.416,.784),(-.430,.790),(-.56,.784)],.006,2),HX0,HX1,'dash')); I(bar(HX0+.003,HX1-.003,.762,-.412))
# instruments. Face leans back 15 degrees.
FR=math.radians(-75); fm=Matrix.Rotation(FR,3,'X')
def face(x,z,dx,dy,dz=0): return Vector((x,-.507,z))+fm@Vector((dx,dy,dz))   # dx left(+X), dy down, dz to the driver
SP=(EX,.838); FN=tuple(fm@Vector((0,0,1)))
def plate(nm,cx,cz,w,h,m,d0=.0,d1=.003,r=.004,k=2): 
    q=rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,k); n=len(q); e=min(.0015,r*.4); vs=[face(cx,cz,x,y,d0) for x,y in q]+[face(cx,cz,x,y,d1-e) for x,y in q]+[face(cx,cz,x*(1-2*e/w),y*(1-2*e/h),d1) for x,y in q]
    return orient(soft(mesh(nm,vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in(0,1) for i in range(n)]+[tuple(range(2*n,3*n))],m),30),lambda c:(Vector(c)-face(cx,cz,0,0,-.02)))
C0=(.367,.846)
I(plate('fp',*C0,.450,.158,'face',-.004,.0,.004,1))
fr=lambda w,h,d,r=.012:[face(*C0,x,y,d) for x,y in rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],r,3)]
I(orient(weigh(loft('fun',[fr(.402,.124,.001),fr(.408,.130,.002),fr(.436,.150,.060)],'dash2',30)),lambda c:Vector((C0[0],c.y,C0[1]))-Vector(c)+Vector((0,.02,0)))); I(orient(loft('fun2',[fr(.396,.118,.0008),fr(.402,.124,.0014)],'strip'),lambda c:FN))
def dial(cx,cz,r,ticks,a0,a1,big=5,tl=.012,w=.0022):
    N=24 if r>.03 else 12; I(lathe('dd',[(0,.003),(r,.003)],N,'dial','Z',face(cx,cz,0,0),35,1.0,(FR,0,0))); I(lathe('dr',[(r-.001,.002),(r+.001,.0072),(r+.0035,.0072),(r+.0055,0)],N,'strip','Z',face(cx,cz,0,0),50,1.0,(FR,0,0)))
    for i in range(ticks+1):
        t=math.radians(a0+(a1-a0)*i/ticks); b=i%big==0; L=tl if b else tl*.55; hw=(w if b else w*.6)/2; q=lambda rr,o:face(cx,cz,-rr*math.cos(t)+o*math.sin(t),-rr*math.sin(t)-o*math.cos(t),.0045)
        GLOW.append(orient(mesh('tk',[q(r-.004-L,-hw),q(r-.004-L,hw),q(r-.004,hw),q(r-.004,-hw)],[(0,1,2,3)],'dialglow'),lambda c:FN))
dial(*SP,.0525,24,225,-45,4)
RT=(math.radians(105),0,math.pi)
for i in range(7): t=math.radians(225-45*i); GLOW.append(letters('n',str(i*20),.0110,face(*SP,-.0290*math.cos(t),-.0290*math.sin(t),.0045),'dialglow',RT))
GLOW.append(letters('mph','MPH',.0072,face(*SP,0,.030,.0045),'dialglow',RT)); I(plate('odo',*[SP[0],SP[1]-.0125],.026,.0065,'knob',.003,.0042,.001,1)); GLOW.append(letters('od','084217',.0058,face(SP[0],SP[1]-.0125,0,0,.0045),'dialglow',RT))
CL=(.226,.838); dial(*CL,.043,12,90,-270,3,.009)
def hand(cx,cz,L,a,w,back=.004):
    t=math.radians(a); d=Vector((-math.cos(t),-math.sin(t))); e=Vector((-d.y,d.x)); q=lambda r,o:face(cx,cz,d.x*r+e.x*o,d.y*r+e.y*o,.0062); GLOW.append(orient(mesh('hand',[q(-back,-w/2),q(-back,w/2),q(L,w/4),q(L,-w/4)],[(0,1,2,3)],'dialglow'),lambda c:FN)); I(lathe('hc',[(0,.0085),(.0045,.0085),(.006,.006),(.006,.003)],10,'knob','Z',face(cx,cz,0,0),50,1.0,(FR,0,0)))
hand(*CL,.022,-5,.0036); hand(*CL,.034,48,.0026)
for i,n_ in enumerate(('12','3','6','9')): t=math.radians(90-90*i); GLOW.append(letters('cn',n_,.0088,face(*CL,-.0245*math.cos(t),-.0245*math.sin(t),.0045),'dialglow',RT))
for cz,k,l in((.866,.3,'C   H'),(.814,.72,'E   F')): dial(.502,cz,.0215,4,160,20,2,.006); hand(.502,cz,.016,160-140*k,.0022,.002); GLOW.append(letters('gl',l,.0062,face(.502,cz,0,.009,.0045),'dialglow',RT))
# warning lamps in a row under the dials, and the two arrows
for i,(m,on) in enumerate((('head',0),('knob',0),('telltale',1),('red_dark',0),('red_dark',0),('knob',0),('map2',0),('knob',0),('head',0),('red_dark',0))):
    q=[(-.0085,-.0034),(.0085,-.0034),(.0085,.0034),(-.0085,.0034)]; vs=[face(C0[0],C0[1],.118-i*.0262+a,.0525+b,.0022) for a,b in q]; (GLOW if on else INT).append(orient(mesh('wl',vs,[(0,1,2,3)],m),lambda c:FN))
for s in(1,-1): I(orient(mesh('arr',[face(EX,.892,s*a+s*.075,b,.002) for a,b in((0,-.0055),(0,.0055),(.010,0))],[(0,1,2)],'telltale' if 0 else 'map2'),lambda c:FN))
# ---- vents ----
def vent(cx,cz,w,h,y=-.424,n=5,v=3):
    I(box('vb',(w,.004,h),(cx,y-.034,cz),'void')); q=lambda e,d:[(cx+a,y+d,cz+b) for a,b in rounded([(-w/2-e,-h/2-e),(w/2+e,-h/2-e),(w/2+e,h/2+e),(-w/2-e,h/2+e)],.006,2)]
    I(orient_soft(weigh(loft('vf',[q(.007,-.014),q(.007,.002),q(.0055,.004),q(.002,.004),q(.000,.001),q(0,-.034)],'face',35))))
    for i in range(v): I(box('vv',(.0022,.012,h),(cx-w/2+w*(i+1)/(v+1),y-.020,cz),'knob'))
    for i in range(n): I(box('vl',(w,.014,.0036),(cx,y-.006,cz-h/2+h*(i+.5)/n),'trim',(math.radians(-24),0,0)))
    I(rb('vk',(.012,.012,.011),(cx,y+.004,cz),'knobp',(0,0,0),.002,1))
vent(.645,.874,.062,.070,-.420,5,2)
INT+=[rb('swp',(.080,.006,.050),(.646,-.437,.808),'face',(math.radians(14),0,0),.004),lathe('lk',[(0,.030),(.010,.030),(.0135,.026),(.0140,.008),(.019,.006),(.020,0)],16,'knobp','Y',(.660,-.438,.808)),rb('lkm',(.003,.004,.012),(.660,-.408,.812),'knob',(0,0,0),.001,1),rb('rk',(.016,.012,.026),(.625,-.431,.808),'knob',(math.radians(14),0,0),.003)]
# ---- centre stack: radio over two vents ----
I(rb('cpan',(.336,.02,.158),(-.036,-.448,.850),'face',(math.radians(-5),0,0),.004)); vent(.046,.808,.142,.052,-.428,5,4); vent(-.118,.808,.142,.052,-.428,5,4)
R=Vector((-.036,-.434,.882)); r_=lambda dx,dy,dz:R+Vector((dx,dy,dz))
INT+=[rb('rad',(.228,.022,.066),R,'knob',(0,0,0),.004),rb('radf',(.118,.004,.052),r_(0,.0115,0),'face',(0,0,0),.002),rb('rslot',(.090,.003,.012),r_(.006,.0135,-.0155),'void',(0,0,0),.001,1),rb('rsl2',(.084,.002,.0025),r_(.006,.0150,-.0085),'strip',(0,0,0),.0005,1),rb('rwin',(.056,.002,.0145),r_(.022,.0135,.0135),'dial',(0,0,0),.001,1)]
GLOW+=[letters('rt','AM 1040',.0095,r_(.022,.0150,.0133),'dialglow',(PI2,0,math.pi))]
for i in range(3):
    for j in range(2): I(rb('rb',(.0125,.006,.0065),r_(-.0165-i*.0155,.0145,.0182-j*.0098),'knobp',(0,0,0),.0015,1))
I(rb('rej',(.012,.006,.012),r_(-.050,.0145,-.0155),'knobp',(0,0,0),.0015,1))
for s in(1,-1):
    INT+=[lathe('kn',[(0,.032),(.0105,.032),(.0125,.029),(.0130,.012),(.0165,.010),(.0175,.004),(.0175,0)],14,'knobp','Y',r_(s*.087,.006,.002)),rb('knm',(.002,.003,.008),r_(s*.087,.038,.008),'void',(0,0,0),.0005,1)]; GLOW.append(orient(mesh('kd',[r_(s*.087+a,.0118,.026+b) for a,b in((-.006,0),(.006,0),(.006,.0012),(-.006,.0012))],[(0,1,2,3)],'dialglow'),FRONT))
# ---- lower console ----
con=rounded([(-.70,.745),(-.412,.756),(-.372,.742),(-.378,.722),(-.402,.700),(-.455,.470),(-.430,.375),(-.36,.36),(-.36,.24),(-.70,.24)],.010,2); I(ext('con',con,-.178,.118,'dash2'))
def cf(z): return -.402-(.700-z)*.230
CR=math.radians(-13); cn=lambda x,z,d:(x,cf(z)+d*.974,z+d*.225)
INT+=[rb('cp1',(.268,.006,.056),cn(-.03,.664,.000),'face',(CR,0,0),.003),rb('cp2',(.268,.006,.062),cn(-.03,.598,.000),'face',(CR,0,0),.003)]
I(lathe('cig',[(0,.020),(.009,.020),(.011,.017),(.011,.004),(.015,.003),(.015,0)],14,'knobp','Y',cn(.082,.664,.004)))
for k,(m) in enumerate(('knob','knob','knob','knob')):
    x=.040-k*.036; INT+=[rb('swb',(.024,.004,.040),cn(x,.664,.004),'void',(CR,0,0),.002,1),rb('sw',(.019,.012,.034),cn(x,.664,.006),m,(CR+math.radians(7 if k%2 else -7),0,0),.003),rb('swm',(.009,.002,.004),cn(x,.6745,.0125),'mark' if k!=2 else 'red_lens',(CR,0,0),.0005,1)]
I(rb('blank',(.024,.005,.040),cn(-.108,.664,.003),'dash2',(CR,0,0),.002,1)); I(rb('blk',(.016,.005,.034),cn(-.142,.664,.003),'red_dark',(CR,0,0),.002,1))
for z,xk,ln in((.612,.055,.110),(.584,.012,.110)):
    INT+=[rb('sl',(ln,.003,.0045),cn(.030,z,.0035),'void',(CR,0,0),.001,1),rb('slk',(.010,.020,.016),cn(xk,z,.012),'knobp',(CR,0,0),.003)]
    for i in range(5): I(orient(mesh('slm',[cn(.030-ln/2+ln*i/4+a,z+.0095+b,.0036) for a,b in((-.0006,0),(.0006,0),(.0006,.0035),(-.0006,.0035))],[(0,1,2,3)],'mark'),FRONT))
for k in range(3): INT+=[rb('hb',(.019,.012,.017),cn(-.050-k*.0225,.598,.005),'knob',(CR,0,0),.0025),rb('hbm',(.007,.002,.003),cn(-.050-k*.0225,.598,.0117),'mark',(CR,0,0),.0005,1)]
I(lathe('fan',[(0,.024),(.012,.024),(.0145,.021),(.0155,.006),(.019,.004),(.019,0)],16,'knobp','Y',cn(-.139,.598,.003))); I(rb('fanm',(.003,.003,.012),cn(-.139,.603,.027),'void',(CR,0,0),.0008,1))
INT+=[rb('ash',(.17,.014,.066),cn(-.03,.510,.002),'dash',(CR,0,0),.006),rb('ashp',(.050,.012,.010),cn(-.03,.532,.010),'strip',(CR,0,0),.003),rb('tray',(.18,.09,.012),(-.03,-.33,.366),'dash2',(0,0,0),.004)]
# gear lever, handbrake, pedals
INT+=[rb('gb',(.17,.21,.026),(0,-.20,.366),'dash2',(0,0,0),.009),loft('gait',[[(math.copysign(abs(math.cos(t))**p,math.cos(t))*r,-.20+math.copysign(abs(math.sin(t))**p,math.sin(t))*r*1.15,z) for t in [2*math.pi*(k+.5)/12 for k in range(12)]] for r,z,p in((.062,.372,.4),(.060,.386,.5),(.047,.398,.6),(.050,.408,.6),(.036,.424,.7),(.039,.434,.7),(.024,.450,.9),(.013,.470,1),(.009,.480,1))],'hub',65),limb('gst',[(0,-.20,.46),(0,-.192,.565)],[.0065,.0055],'strip',8),
  lathe('gk',[(0,.548),(.013,.550),(.017,.562),(.0225,.580),(.024,.594),(.021,.606),(.012,.612),(0,.613)],14,'knob','Z',(0,-.190,0),60),lathe('gkt',[(0,.6140),(.010,.6135),(.012,.6125)],12,'mark','Z',(0,-.190,0),60)]
INT+=[rb('hbb',(.075,.32,.035),(0,.19,.372),'dash2',(0,0,0),.012),limb('hbl',[(0,.32,.385),(0,.22,.420),(0,.10,.452)],[.013,.0125,.0115],'strip',8),limb('hbg',[(0,.20,.427),(0,.17,.436),(0,.11,.452),(0,.065,.464),(0,.055,.466)],[.012,.0175,.0165,.0165,.008],'hub',10,True),cyl('hbt',.006,.016,(0,.049,.468),'knobp',(math.radians(75),0,0),8)]
for x,w,h in((.265,.050,.12),(.365,.078,.062),(.470,.062,.062)):
    INT+=[rb('ped',(w,.014,h),(x,-.640,.345),'mat',(math.radians(-35),0,0),.004),beam('pa',(x,-.65,.36),(x,-.72,.55),.014,.012,'steel_dark',(1,0,0))]
    for k in range(3): I(box('pr',(w*.8,.004,.004),(x,-.640+.0065+(k-1)*h*.16,.345+.0065+(k-1)*h*.22),'knob',(math.radians(-35),0,0)))
# ---- steering column, stalks, key ----
c=HUB-AX*.120; zx=Matrix.Rotation(TILT,3,'X'); col_=lambda sq,h:[HUB+zx@Vector((x,y,h)) for x,y in sq]
sq_=lambda w,h,dy=0:[(x,y+dy) for x,y in squircle(w,h,20,.5)]
INT+=[weigh(loft('shroud',[col_(sq_(.120,.115,.012),-.250),col_(sq_(.116,.110,.010),-.180),col_(sq_(.104,.096,.006),-.095),col_(sq_(.092,.086,.004),-.070),col_(sq_(.070,.066,.003),-.066)],'dash2',50,cap1=True),60),cyl('colm',.026,.05,HUB-AX*.060,'knob',(TILT,0,0),14)]
I(orient(mesh('shs',[HUB+zx@Vector((s*(.0530+.0035*k),.012,h)) for h,k in((-.100,0),(-.185,2)) for s in(1,)]+[HUB+zx@Vector((s*(.0530+.0035*k),.0135,h)) for h,k in((-.100,0),(-.185,2)) for s in(1,)],[(0,1,3,2)],'void'),lambda c:(1,0,0)))
for s in(1,-1):
    st=HUB-AX*.092; INT+=[limb('stk',[st+Vector((s*.040,0,0)),st+Vector((s*.075,.004,.004)),st+Vector((s*.105,.012,.012)),st+Vector((s*.122,.016,.015))],[.0065,.0055,.0055,.0075],'knob',8),rb('stke',(.046,.014,.020),st+Vector((s*.142,.020,.018)),'knob',(math.radians(20),s*math.radians(-8),s*math.radians(12)),.005),rb('stkm',(.018,.002,.003),st+Vector((s*.142,.0275,.021)),'mark',(math.radians(20),s*math.radians(-8),s*math.radians(12)),.0005,1)]
kc=HUB-AX*.130+Vector((-.060,.0,-.018)); INT+=[lathe('ign',[(0,.012),(.010,.012),(.013,.009),(.015,0)],14,'strip','Y',kc),rb('keyb',(.004,.020,.012),kc+Vector((0,.022,0)),'strip',(0,0,0),.001,1),rb('keyh',(.007,.022,.026),kc+Vector((0,.040,-.002)),'knob',(0,0,0),.004),limb('ring',[kc+Vector((0,.048+.011*math.sin(t)*.4,-.022+.011*math.cos(t))) for t in [2*math.pi*k/10 for k in range(11)]],[.0011]*11,'strip',4),rb('fob',(.005,.022,.042),kc+Vector((0,.050,-.056)),'fabric_navy',(math.radians(6),0,0),.004)]
# ---- seats ----
def gro(x,xs,w=.0075,d=.010): return sum(-d*math.exp(-((x-q)/w)**2) for q in xs)
def cushion(nm,x0,W,path,chan,cross,bol,th,m,mside,N_=6):
    """Upholstery: path is the centre profile [(y,z)], seams sink in, bolsters rise, sides roll down."""
    P=[Vector(p) for p in path]; L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
    fy=[(l,p.x) for l,p in zip(L,P)]; fz=[(l,p.y) for l,p in zip(L,P)]; H=W/2
    def f(u,t):
        l=t; y,z=cspline(fy,l),cspline(fz,l); e=2e-3; d=Vector((cspline(fy,l+e)-cspline(fy,l-e),cspline(fz,l+e)-cspline(fz,l-e))).normalized(); n=Vector((-d.y,d.x)); a=abs(u); s=1 if u>0 else -1; r=.040
        if a<=H-r: x=u; h=bol*sm((a-(H-.155))/.085)+gro(a,chan)+gro(l,cross,.008,.009)*sm((H-.10-a)/.03+.5)
        elif a<=H-r+r*PI2: q=(a-(H-r))/r; x=s*(H-r+r*math.sin(q)); h=bol-r*(1-math.cos(q))
        else: x=s*H; h=bol-r-(a-(H-r+r*PI2))
        return (x0+x,y+n.x*h,z+n.y*h)
    A=sorted({round(v,4) for c in chan for v in(c-.011,c,c+.011)}|{0,H-.155,H-.10,H-.07,H-.040,H-.040+.031,H-.040+.0628,H-.040+.0628+th}); A=[-a for a in reversed(A) if a]+A
    B=sorted({round(L[-1]*k/N_,4) for k in range(N_+1)}|{round(v,4) for c in cross for v in(c-.012,c,c+.012)}); lim=H-.10
    o=surf(nm,f,A,B,m); return o
ring_=lambda c:(0,0,1)
def seat(x):
    o=[cushion('cu',x,.500,[(-.150,.320),(-.180,.350),(-.188,.395),(-.160,.440),(-.100,.462),(.02,.456),(.16,.440),(.30,.432)],[.058],[.33],.026,.10,'seat','seat')]
    a=math.radians(14); 0
    o+=[cushion('bk',x,.490,[(.262,.440),(.272,.560),(.285,.690),(.300,.800),(.325,.930),(.345,1.005),(.375,1.036),(.408,1.030),(.420,1.000)],[.058],[.345],.026,.085,'seat','seat')]
    o+=[ext('bkp',rounded([(.345,.44),(.385,.44),(.462,.98),(.415,1.02),(.38,.98)],.012,2),x-.232,x+.232,'seatd'),rb('sb',(.42,.44,.12),(x,.05,.300),'seatd',(0,0,0),.012),rb('spk',(.36,.012,.30),(x,.438,.72),'seatd',(math.radians(-8),0,0),.005)]
    o+=[weigh(loft('hr',[[(x+px,.402+py*.115+.10*(z-1.07)*.5,z) for px,py in [(a_*w,b_*d) for a_,b_ in squircle(1,.62,12,.6)]] for z,w,d in((1.062,.19,.55),(1.070,.225,.85),(1.095,.245,1.0),(1.150,.245,1.0),(1.185,.232,.92),(1.203,.200,.70),(1.209,.12,.35))],'seat',60,True,True),70)]
    for s in(1,-1): o.append(cyl('hp',.0055,.075,(x+s*.06,.398,1.040),'strip',(math.radians(-10),0,0),8))
    s=1 if x>0 else -1; o+=[cyl('rcl',.026,.018,(x-s*.256,.300,.440),'knob',(0,PI2,0),14),rb('sbk',(.026,.045,.090),(x-s*.275,.215,.430),'knob',(math.radians(-15),0,0),.006),rb('sbr',(.018,.020,.012),(x-s*.275,.204,.476),'red_lens',(math.radians(-15),0,0),.002,1)]; return o
INT+=seat(EX)+seat(-EX)
INT+=[cushion('rc',0,1.24,[(.560,.33),(.545,.40),(.575,.468),(.66,.482),(.80,.468),(.98,.455)],[.10,.40],[],.012,.08,'seat','seat',5),cushion('rk',0,1.24,[(.960,.46),(.990,.70),(1.020,.86),(1.045,.970),(1.075,1.000),(1.105,.985)],[.10,.40],[],.012,.05,'seat','seat',5),ext('rkp',[(1.03,.44),(1.09,.44),(1.15,.96),(1.10,.98)],-.60,.60,'carpet')]
# ---- things left in the car ----
SQ=Matrix.Rotation(math.radians(24),3,'Z')@Matrix.Rotation(math.radians(-2),3,'X'); sc=Vector((-.375,.005,.4905)); Q=lambda x,y,z=0:sc+SQ@Vector((x,y,z))
def sheet(nm,q,m,z,curl=0): return orient(surf(nm,lambda a,b:q((a-.5)*z[0],(b-.5)*z[1],z[2]+curl*((2*a-1)**2)+.004*math.sin(3*b)),5,4,m),UP)
INT+=[sheet('env',lambda x,y,z:Q(x+.045,y-.040,z),'ticket',(.225,.115,.000),.002),sheet('let',Q,'paper',(.150,.205,.006),.010)]
for i in range(11): w=.115 if i%4!=3 else .070; y=-.075+i*.0135; I(orient(surf('ink',lambda a,b:(lambda x:Q(x,y+.0022*b+.0006*math.sin(x*400),.0072+.010*(x/.075)**2+.004*math.sin(3*((y+.1025)/.205))))(-.0575+(w)*(1-a) if 0 else .0575-w*a),4,1,'fabric_navy'),UP))
TH=lambda pr,m,n=12:lathe('fl',pr,n,m,'X',(-.62 if 0 else -.545,.232,.515),40,1.0,(0,0,math.radians(8))); INT+=[TH([(0,0),(.036,0),(.0405,.004),(.0405,.018),(.039,.020)],'strip'),TH([(.0395,.020),(.0395,.185)],'flask'),TH([(.0405,.185),(.0405,.190),(.036,.205),(.033,.210)],'strip'),TH([(.0345,.210),(.0355,.214),(.0345,.262),(.031,.267),(0,.268)],'knobp')]
for h in(.055,.062,.145): I(TH([(.0400,h),(.0400,h+.0035)],'mark'))
# folded map on the dash, ticket in the corner of the screen
MR=Matrix.Rotation(math.radians(-14),3,'Z'); mc=Vector((-.445,-.600,.9135)); mp=lambda x,y,z:mc+MR@Vector((x,y,z))
for j in range(3):
    for i in range(4): x0=-.115+i*.0575; up=.010*(i%2); I(orient(surf('map',lambda a,b:mp(x0+.0575*a,-.075+.15*b+j*.004,.002+j*.0045+(.010*(a if i%2==0 else 1-a))*(.4+.6*j/2)),1,1,'map1' if j%2==0 else 'mark'),UP))
for k,(pts,m) in enumerate(((((-.10,-.05),(-.05,-.02),(.0,-.035),(.05,.02),(.11,.03)),'fabric_navy'),(((-.08,.06),(-.03,.02),(.02,.04),(.10,-.05)),'red_dark'),(((-.11,.01),(-.04,.045),(.03,.0),(.08,.06)),'map2'))):
    f=lambda x,y,z=.0125:mp(x,y+.008,z+.010*(1-abs(((x+.115)/.0575)%2-1))); d=dense(list(pts)+[pts[-1]],.028)[:-1]; I(orient(mesh('mapl',[f(x,y+e) for x,y in d for e in(-.0012,.0012)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(d)-1) if (Vector(d[i])-Vector(d[i+1])).length<.05],m),UP))
tk=lambda a,b,d=0:scr(.70+.085*a,.055+.165*b)-nrmS*(.006+d); I(orient(surf('tkt',tk,2,2,'ticket'),lambda c:-nrmS)); I(orient(surf('tkb',lambda a,b:tk(.06+.88*a,.78+.14*b,.0008),1,1,'fabric_navy'),lambda c:-nrmS))
for i in range(5): I(orient(surf('tkl',lambda a,b:tk(.12+(.6 if i%2 else .74)*a,.12+.12*i+.03*b,.0008),1,1,'ink'),lambda c:-nrmS))
# ---- doors ----
def bary(nm,prof,y0,y1,s,m,a=40): return ext(nm,[(s*(.752-d),z) for d,z in prof],y0,y1,m,a,True,'Y')
def card(y0,y1,s,front):
    f=lambda y,z,d=0:(s*(.752-d),y,z); yc=(y0+y1)/2; L=y1-y0; IN=lambda c:(-s,0,0)
    o=[bary('ctop',rounded([(-.048,.936),(.014,.934),(.038,.912),(.040,.855),(.020,.804),(-.02,.802)],.010,2),y0,y1,s,'dtop',50),box('card',(.020,L,.60),f(yc,.515),'seatd')]
    o+=skinpanel('cins',rounded([(y0+.018,.500),(y1-.018,.500),(y1-.018,.796),(y0+.018,.796)],.010,2),[],lambda y,z:f(y,z,.016+.006*math.sin(math.pi*(z-.5)/.296)),(),[.56,.62,.68,.74],'seat2',r=.004,depth=.01,step=.4,seg=1,want=IN)
    o+=[rb('cbr',(.006,L-.04,.007),f(yc,.492,.016),'strip',(0,0,0),.002,1),rb('clow',(.016,L-.02,.25),f(yc,.355,.014),'dash2',(0,0,0),.002)]
    if front:
        g0=(-.600,.722); o.append(rb('spk',(.014,.128,.100),f(*g0,.026),'face',(0,0,0),.006))
        for k in range(8): o.append(box('spl',(.006,.114,.0050),f(g0[0],g0[1]-.038+k*.011,.034),'trim'))
        arm=[(-.500,.782,.024),(-.492,.784,.050),(-.468,.765,.064),(-.430,.715,.068),(-.392,.668,.068),(-.350,.646,.066)]; o.append(limb('pull',[f(a,b,c) for a,b,c in arm],[.018,.021,.022,.022,.024,.026],'dash2',8,True))
        o+=[weigh(loft('arm',[[f(y,.640+pz*(1 if pz>0 else 1.0)*h,.012+(pd+.5)*.070) for pd,pz in squircle(1,1,14,.45)] for y,h in((-.395,.040),(-.370,.054),(-.330,.060),(-.05,.060),(.080,.054),(.115,.036))],'dash2',60,True,True),65)]
        la=(-.345,.752); ck=(-.560,.610); pk=(y0+.02,.16)
    else:
        o+=[rb('arm',(.062,.34,.052),f(yc,.640,.042),'dash2',(0,0,0),.014,1)]; la=(yc+.02,.752); ck=(yc-.19,.590)
    o+=[rb('lat',(.012,.108,.052),f(*la,.024),'dash2',(0,0,0),.008),rb('latv',(.004,.084,.034),f(*la,.030),'void',(0,0,0),.001,1),rb('latp',(.012,.013,.036),f(la[0]+.012,la[1],.034),'strip',(math.radians(-8),0,0),.004)]
    a=math.radians(28); h=.085; e=(ck[0]-math.sin(a)*h*-1,ck[1]-math.cos(a)*h); o+=[lathe('crk',[(s*-.026,0),(.018*0,0)][:0] or [(0,-s*.030),(.012,-s*.030),(.019,-s*.022),(.022,-s*.006),(.024,0)],12,'knob','X',f(*ck,.020)),weigh(beam('crh',f(*ck,.046),f(*e,.052),.018,.010,'strip',(1,0,0),.003)),lathe('crn',[(0,-s*.034),(.008,-s*.034),(.0115,-s*.028),(.0105,-s*.006),(.007,0)],10,'knob','X',f(*e,.052))]
    o.append(limb('pin',[(s*.778,y1-.055,.93),(s*.777,y1-.055,.965),(s*.777,y1-.055,.972)],[.0035,.0035,.006],'knob',5,True))
    if not front:
        for q in [q for q in o if q.name.split('.')[0] in('crn','latv','crk','crh')]: o.remove(q); bpy.data.objects.remove(q,do_unlink=True)
    if front:
        o+=[rb('pock',(.050,.62,.110),f(-.350,.315,.036),'dash2',(0,0,0),.012),rb('pocv',(.036,.560,.004),f(-.350,.3705,.036),'void',(0,0,0),.001,1)]
        if s<0: o.append(rb('pocm',(.010,.16,.13),f(-.42,.365,.036),'map1',(math.radians(6),0,0),.002,1))
        else: o.append(rb('pocc',(.012,.20,.10),f(-.30,.360,.036),'ticket',(math.radians(-4),0,0),.002,1))
    return o
DOOR+=card(-.730,.250,1,True); INT+=card(-.730,.250,-1,True)
B_=lambda *a:weigh(beam(*a))
for s in(1,-1):
    INT+=card(.300,.98,s,False); INT+=[rb('sidet',(.03,1.16,.40),(s*.715,1.66,.73),'dash2',(0,0,0),.006),rb('wh',(.16,.74,.32),(s*.63,1.11,.50),'carpet',(0,0,0),.04)]
    A=scr(s*.985,.0); B=scr(s*.985,1.0); I(B_('Ap',(s*.742,A.y+.035,.905),(s*.594,B.y+.030,1.372),.050,.034,'trim',(0,1,.6),.012)); I(orient(mesh('Aps',[(s*(.742-.0145),A.y+.045,.915),(s*(.594-.0125),B.y+.040,1.365),(s*(.594-.0125),B.y+.0425,1.365),(s*(.742-.0145),A.y+.0475,.915)],[(0,1,2,3)],'seatd'),lambda c:(-s,.5,0)))
    I(B_('Bp',(s*.752,.272,.93),(s*.594,.255,1.37),.085,.028,'trim',(s,0,.4),.010)); I(B_('Cp',(s*.752,1.070,.93),(s*.594,1.03,1.37),.085,.028,'trim',(s,0,.4),.010)); I(B_('Dp',(s*.735,2.17,.93),(s*.575,1.99,1.37),.10,.05,'trim',(s,0,.4),.012))
    I(B_('hrl',(s*.592,-.25,1.362),(s*.592,2.02,1.362),.050,.034,'trim',(0,0,1),.012))
    # belt with its runner, grab handle, visor
    I(B_('belt',(s*.724,.292,.40),(s*.582,.270,1.255),.044,.003,'belt',(s,0,.3),.001)); I(rb('bku',(.024,.060,.034),(s*.580,.262,1.262),'knob',(0,0,0),.007)); I(rb('bkt',(.006,.045,.055),(s*.640,.262,.93),'strip',(0,s*math.radians(-18),0),.002,1))
    I(limb('grab',[(s*.575,-.10+k,1.352-.0*k) if j in(0,3) else (s*.548,-.10+k,1.338) for j,k in enumerate((0,.03,.17,.20))],[.010,.009,.009,.010],'trim',8,True)) if s<0 else None
    VR=Matrix.Rotation(math.radians(11),3,'X'); vc=Vector((s*.335,-.196,1.360)); vq=lambda w,h,d:[vc+VR@Vector((x,y,d)) for x,y in rounded([(-w/2,-h/2),(w/2,-h/2),(w/2-.012,h/2),(-w/2+.012,h/2)],.030,2)]
    I(weigh(loft('visor',[vq(.385,.135,-.012),vq(.405,.152,-.009),vq(.410,.158,0),vq(.405,.152,.009)],'visor',50,True,True),40)); I(limb('vpin',[vc+VR@Vector((s*.21,-.066,.0)),vc+VR@Vector((s*.235,-.066,.004)),vc+VR@Vector((s*.245,-.060,.018))],[.005,.005,.007],'knob',6)); I(rb('vclip',(.018,.020,.014),vc+VR@Vector((-s*.200,-.066,.006)),'knob',(0,0,0),.004))
    I(rb('vband',(.060,.150,.003),vc+VR@Vector((s*.07,0,-.0125)),'trim',(math.radians(11),0,0),.001,1)) if s>0 else I(rb('vmir',(.13,.065,.002),vc+VR@Vector((0,0,-.0128)),'mirrorf',(math.radians(11),0,0),.0005,1))
I(rb('vcard',(.075,.052,.002),Vector((.335,-.196,1.360))+Matrix.Rotation(math.radians(11),3,'X')@Vector((.055,.018,-.0155)),'ticket',(math.radians(11),0,math.radians(6)),.0005,1))
def lining(a,t): p=roof(a,t); return (p[0]*.965,p[1]+.02*(1-t),p[2]-.034+.004*(math.exp(-((t-.24)/.006)**2)+math.exp(-((t-.55)/.006)**2)))
I(orient(surf('head',lining,8,[0,.05,.12,.225,.24,.255,.4,.535,.55,.565,.8,1],'head'),lambda c:(0,0,-1)))
I(orient(surf('hdr',lambda a,t:scr((a*2-1)*.965,1.0-.060*t)+Vector((0,.030+.018*(1-t)-.010*math.sin(math.pi*t),-.022+.004*t-.004*math.sin(math.pi*t))),12,4,'trim'),lambda c:(0,.6,-1)))
INT+=[rb('dome',(.110,.070,.014),(0,.10,1.419),'strip',(0,0,0),.004),rb('domel',(.080,.050,.012),(0,.10,1.412),'clear_lens',(0,0,0),.005)]
# ---- inner mirror ----
MC=Vector((0,-.352,1.302)); d=Vector((EX,.20,1.16))-MC; yaw=math.atan2(-(d.x/2),d.y); MM=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(math.radians(4),3,'X'); n=24; sq=lambda w,h:squircle(w,h,n,.36); W_=lambda q,y:[MC+MM@Vector((x,y,z)) for x,z in q]
I(weigh(loft('mir',[W_(sq(.224,.050),.013),W_(sq(.232,.058),.0145),W_(sq(.242,.068),.012),W_(sq(.245,.071),.004),W_(sq(.236,.063),-.010),W_(sq(.200,.044),-.018)],'knob',60,cap1=True),70))
vs=[MC+MM@Vector((x*r,.0126,z*r)) for r in(1,.62,.3) for x,z in sq(.226,.052)]+[MC+MM@Vector((0,.0126,0))]; g=mesh('mig',vs,[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in(0,1) for k in range(n)]+[(2*n+k,2*n+(k+1)%n,3*n) for k in range(n)],'mirrorf')
I(orient(setN(g,lambda p,vi:(lambda q:(MM@Vector((q.x*.9,1,q.z*3.2))+Vector((0,0,-.115))).normalized())(MM.transposed()@(g.data.vertices[vi].co-MC))),FRONT)); INT+=[limb('ms',[MC+MM@Vector((0,-.012,.010)),MC+Vector((0,-.026,.045)),(0,-.350,1.372)],[.009,.007,.010],'knob',8),rb('msb',(.055,.045,.014),(0,-.338,1.379),'knob',(math.radians(-20),0,0),.005),rb('mlev',(.014,.012,.014),MC+MM@Vector((0,.004,-.039)),'knob',(0,0,0),.003)]
# ================= MOVING PARTS =================
W=[lathe('rim',[(.178+.0135*math.cos(a),.0135*math.sin(a)) for a in [2*math.pi*k/10 for k in range(11)]],42,'wheelr','Z',a=80)]
hp=lambda w,h,z,dy=0,tp=.0:[(x*(1+tp*(y/h)),y+.008+dy,z) for x,y in squircle(w,h,26,.34)]
W+=[weigh(loft('pad',[hp(.150,.090,-.055),hp(.178,.118,-.040),hp(.186,.126,-.022),hp(.182,.122,-.008),hp(.170,.110,-.001),hp(.150,.092,.0015)],'hub',50,True,True),60),lathe('boss',[(.045,-.075),(.050,-.050)],16,'knob','Z')]
W+=[orient(loft('padg',[[(x,y,.0022) for x,y,z in hp(.142,.030,0,-.024)],[(x,y,.0022) for x,y,z in hp(.138,.026,0,-.024)]],'void'),UP),rb('badge',(.040,.018,.003),(0,.030,.0025),'strip',(0,0,0),.0015),rb('badgei',(.034,.012,.003),(0,.030,.0033),'knob',(0,0,0),.001,1)]
def spoke(nm,p,q,w0,w1,t0=.017,t1=.013):
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); x=Vector((0,0,1)).cross(d).normalized(); y=d.cross(x); R_=[]
    for k in range(5): t=k/4; c=p.lerp(q,t)+y*(-.004*math.sin(math.pi*t)); w=w0+(w1-w0)*sm(t); h=t0+(t1-t0)*t; R_.append([c+x*a*w+y*b*h for a,b in squircle(1,1,12,.5)])
    return weigh(loft(nm,R_,'hub',60),60)
for s in(1,-1): W+=[spoke('sp',(s*.070,-.012,-.022),(s*.176,-.016,-.001),.066,.046),spoke('sp2',(s*.066,.045,-.024),(s*.094,.152,-.001),.052,.040)]
SW=kjoin(W,'steering_wheel'); SW.location=HUB; SW.rotation_euler=(TILT,0,0)
nd=join([mesh('nd',[(-.0024,.010,0),(.0024,.010,0),(.0008,-.043,0),(-.0008,-.043,0)],[(3,2,1,0)],'lampglow')],'needle0')
nd.data.transform(Matrix.Rotation(math.radians(135),4,'Z')); cap=cyl('ncap',.0075,.004,(0,0,.001),'knob',n=14); NS=join([nd,cap],'needle_speed'); NS.location=face(*SP,0,0,.0075); NS.rotation_euler=(FR,0,0)
# ================= WEAR =================
SALT=(.072,.075,.074); MUD=(.034,.031,.027)
def dirt(o,k,p,c):
    if o.startswith(('glass','lamps','dials','steer','needle')) or k in('k_glow','k_mirror','k_glass','k_leather','k_cloth'): return None
    y=p.y; a=abs(p.x); big=nz(p.x*1.0,y*1.4,p.z*2.2,2.6,3); fine=nz(p.x,y*1.2,p.z*.7,11,5)
    if o.startswith('wheel_'):
        if c[2]>.55: return None
        r=math.hypot(p.y-(FA if y<0 else RA),p.z-WZ); d=.42+.5*big+.35*fine; d*=1.0 if r>.18 else .75; return lerp3(c,tuple(q*.62 for q in SALT),max(0,min(.62,d)))
    if k=='k_metal' and y<-2.16 and y>-2.27 and .562<p.z<.742 and .354<a<.638 and c[2]>.05:
        u,w=(a-.496)/.144,(p.z-.652)/.092; q=.34+.66*min(1,(u*u*.8+w*w*.5))**.8-.20*math.exp(-((abs(u)-.42)/.16)**2-((w+.15)/.5)**2); return (.46*q,.48*q,.49*q)
    if min(c)>.45: return None                                              # snow stays clean
    outside=a>.735 or y<-2.0 or y>2.10 or p.z>1.40
    if not outside or p.z>1.0: return None
    d=.90*sm((.56-p.z+.22*big+.08*fine)/.40)
    for ax in(FA,RA):
        t=y-(ax+.36)
        if 0<t<.75 and p.z<.80: d=max(d,.95*sm(1-t/.62+.35*big)*sm((.74-p.z)/.30+.25*fine))
    if y>2.10: d=max(d,.60*sm((.86-p.z+.25*big)/.45))
    if y<-2.0: d=max(d*.8,.30*sm((.78-p.z+.2*big)/.3))
    d*=.80 if k=='k_paint' else .60 if k=='k_matte' else .42 if k=='k_gloss' else .35
    return lerp3(c,lerp3(SALT,MUD,.35+.6*sm((.36-p.z)/.18)),min(.88,d))
# inner skins: the game culls back faces, so the outer panels round the windows would be see-through from the seats
def liner(nm,win,out,s,o=-.017):
    a=rounded(inset(dense(win,9),.0175),.035,3); n=len(a); q=[min(out,key=lambda c:(c[0]-p[0])**2+(c[1]-p[1])**2) for p in a]; f=side(s,o)
    vs=[f(*p) for p in a]+[f(*p) for p in out]; fs=[]
    for i in range(n):
        j=(i+1)%n; u,v=n+out.index(q[i]),n+out.index(q[j]); fs.append((i,j,u) if u==v else (i,j,v,u))
    return orient(mesh(nm,vs,fs,'trim'),lambda c:(-s,0,0))
for s in(1,-1):
    (DOOR if s>0 else INT).append(liner('lin',fwin,[(-.742,.915),(-.222,1.378),(.262,1.378),(.267,.915)],s))
    INT+=[liner('lin',rwin,[(.273,.915),(.254,1.378),(1.030,1.378),(1.068,.915)],s),liner('lin',qwin,[(1.071,.915),(1.028,1.378),(2.02,1.378),(2.20,.915)],s)]
    def pil(a,t):
        g=scr(s*.934,t); h=scr(s,t); e=Vector(side(s,-.018)(-.745+.523*t,.925+.454*t)); p=g.lerp(h,a*2) if a<=.5 else h.lerp(e,a*2-1); return p+Vector((-s*.003,.006,-.003))
    INT.append(orient(surf('lin',pil,2,3,'trim'),lambda c:(-s,1,-.3)))
    INT.append(orient(mesh('lin',[(s*.747,y,z) for y,z in((.235,.18),(.320,.18),(.320,.945),(.235,.945))],[(0,1,2,3)],'trim'),lambda c:(-s,0,0)))
DIRT[0]=dirt
# ================= JOIN =================
report(BODY,200); report(INT+DOOR,200); kjoin(BODY+INT,'car'); H=Vector((X(-.745,.6)-.01,-.748,.60)); D=kjoin(DOOR,'door_driver',H)
g=kjoin(DGL,'glass_door',H); keep_parent(g,D); kjoin(WGL,'glass_windows'); kjoin(WS,'glass_windscreen'); kjoin(LGL,'glass_lamps'); kjoin(LAMP,'lamps_on'); kjoin(GLOW,'dials_on')
_lap_=time.time(); print("TIME joined")
for o in bpy.context.scene.objects:
    if o.type=='MESH': print('MODEL node',o.name,tris(o))
EYE=Vector((EX,.200,1.160)); marker('at_eye',EYE); marker('at_light_l',(.49,-2.33,.65)); marker('at_light_r',(-.49,-2.33,.65)); marker('at_exit',(1.55,-.20,0))
col('body',(1.72,4.78,.95),(0,0,.475)); col('cabin',(1.40,2.75,.55),(0,.75,1.20))
finish('car',48000,views=('front','back'),dist=6.2,look=(0,0,.65),samples=24 if FAST else 64,shots=[('side',(7,0,1.0),(0,0,.72),None,1,50),('eye_fwd',EYE,EYE+Vector((0,-1,-.12)),None,1,20),('eye_down',EYE,EYE+Vector((-.05,-.75,-.42)),None,1,24),
  ('eye_left',EYE,EYE+Vector((1,-.45,-.2)),None,1,20),('eye_right',EYE,EYE+Vector((-1,-.55,-.25)),None,1,20),('seats',(0,-.45,1.25),(0,1.2,.62),None,1,18),('dials',EYE,EYE+Vector((-.08,-.72,-.29)),None,1,50),('walk',(2.3,-1.9,1.65),(.3,-.4,.8),None,1,30),
  ('lamp',(.9,-3.3,.95),(.45,-2.2,.62),None,1,60),('wheel',(1.9,-2.0,.6),(.8,-1.53,.35),None,1,50),('tail',(1.5,3.5,1.1),(.55,2.2,.75),None,1,50),('dash',(-.1,.35,1.18),(-.05,-.6,.78),None,1,24)])
