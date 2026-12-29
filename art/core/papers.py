"""Core papers: the pressure chart, Vorne's diary, the row of hooks with helmets and coats.
References (from general knowledge and mine or plant museums, nothing copied): enamelled pipe charts with colour coded lines, bound engineers' day books, safety helmets of about 1970 with a short brim and ridges, waxed work coats."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','wards')); from _wards import *
def valve_chart():
    """Framed chart on a board, 0.62 x 0.46: three coloured pipes run to one lock, each with a dial and its number."""
    g=new(.12,dust=.12,low=0); W,H,F=.62,.46,.022; g.box((W,.012,H),(0,-.006,0),'oak_dark_wood'); [g.box((W,.022,F),(0,-.011,s*(H/2-F/2)),'oak_wood',b=.004) for s in(-1,1)]; [g.box((F,.022,H-2*F),(s*(W/2-F/2),-.011,0),'oak_wood',b=.004) for s in(-1,1)]; [screw(g,(a*(W/2-F/2),-.022,b*(H/2-F/2)),(0,-1,0),.004,'brass') for a in(-1,1) for b in(-1,1)]
    s=hung(g,0,0,-.0128,0,W-2*F-.008,H-2*F-.008,corner(W-2*F-.008,H-2*F-.008,1,-1,.07,.018),3,.60); s.body('paper_white',10,8); w,h=s.w/2,s.h/2; s.head('BRIDGE LOCK',.034,-.131,h-.034,'ink',.013); s.type('WORKING PRESSURE',-.225,h-.062,.0085,'ink',mono=False,bold=.14); s.type('ASHMOOR CORE\nSHEET 7 OF 9',w-.014,h-.030,.0068,'ink_soft',align='R',gap=1.9); s.rule(-w+.014,h-.072,w-.014,h-.072,.0010,'ink')
    Y=(.070,-.010,-.090); box_=(.165,-.125,.245,.105)
    for i,(n,k,m,v) in enumerate((('RED','4','pipe_red_ink',.070),('BLUE','2','pipe_blue_ink',-.010),('YELLOW','5','pipe_yellow_ink',-.090))):
        s.l=.0007; s.type(n,-.262,v-.0065,.0145,m,mono=False,bold=.17,wob=0); s.ink([(-.165,v),(-.045,v)],.012,m); s.ink([(.045,v),(.120,v),(.120,v),(box_[0],v)],.012,m); [s.rect(a-.003,v-.010,a+.003,v+.010,m) for a in(-.150,-.060,.060,.150)]
        s.l=.0010; s.ink([(-.110+.017*math.cos(a),v+.017*math.sin(a)) for a in[2*math.pi*j/16 for j in range(17)]],.0032,'ink'); s.ink([(-.127,v),(-.093,v)],.0022,'ink'); s.ink([(-.110,v-.017),(-.110,v+.017)],.0022,'ink')   # the hand wheel, from the front
        # the dial 0 to 6 with the needle on the right number
        R=.036; s.l=.0010; s.fill([(R*math.cos(a),v+R*math.sin(a)) for a in[2*math.pi*j/26 for j in range(26)]],'paper_old',.0010); s.l=.0013; s.ink([(R*math.cos(a),v+R*math.sin(a)) for a in[2*math.pi*j/26 for j in range(27)]],.0022,'ink')
        for d in range(7): a=math.pi/2+1.8-.6*d; s.ink([(R*.80*math.cos(a),v+R*.80*math.sin(a)),(R*.95*math.cos(a),v+R*.95*math.sin(a))],.0010,'ink'); s.type(str(d),R*.60*math.cos(a)+.0008,v+R*.60*math.sin(a)-.0032,.0064,'ink',mono=False,align='C',bold=.15,wob=0)
        a=math.pi/2+1.8-.6*int(k); s.ink([(-.006*math.cos(a),v-.006*math.sin(a)),(R*.46*math.cos(a),v+R*.46*math.sin(a))],.0024,m); s.ink([(R*.74*math.cos(a),v+R*.74*math.sin(a)),(R*.97*math.cos(a),v+R*.97*math.sin(a))],.0040,m)
        s.head(k,.060,.090,v+.0285,m,.02) if 0 else None; s.type(k,.1425,v+.012,.022,m,mono=False,align='C',bold=.17,wob=0)
    s.l=.0010; s.frame(*box_,.0020,'ink'); s.type('LOCK',.205,.060,.0125,'ink',mono=False,align='C',bold=.16,wob=0); s.ink([(.187,-.020),(.187,.012),(.193,.022),(.217,.022),(.223,.012),(.223,-.020)],.0040,'ink'); s.rect(.178,-.062,.232,-.018,'ink'); s.fill([(.205+.006*math.cos(a),-.036+.006*math.sin(a)) for a in[j*.8 for j in range(8)]],'paper_old',.0013); s.rect(.2025,-.052,.2075,-.036,'paper_old',.0013); s.type('ALL THREE',.205,-.090,.0072,'ink',mono=False,align='C',bold=.15,wob=0); s.type('AT ONCE',.205,-.103,.0072,'ink',mono=False,align='C',bold=.15,wob=0)
    s.l=.0010; s.rule(-w+.014,-.135,w-.014,-.135,.0008,'ink'); s.type('WRONG PRESSURE: HORN, AND THE LIGHT GOES. WAIT FIVE SECONDS. STAND STILL.',-.262,-.152,.0062,'ink',mono=False,bold=.13); s.hand('I would rather it stayed up.  V.',.010,-.178,.0105,'ink_blue',bold=.09,slant=.30)
    # coffee: a ring and a run that dried
    s.l=.0016; s.ring(.055,.158,.040,.0040,'ink_coffee',.2,6.1,34,.0016); s.ring(.055,.158,.037,.0020,'ink_coffee_thin',1.,5.,26,.0016); q=random.Random(5); [s.fill([(u+r*math.cos(a)*q.uniform(.8,1.2),v+r*math.sin(a)*q.uniform(.8,1.2)) for a in[j*.785 for j in range(8)]],'ink_coffee_thin',.0016) for u,v,r in((.112,.112,.006),(.122,.100,.0035),(.006,.196,.004),(.128,.128,.003))]
    done(g,'valve_chart',9000,wall=True,views=('face','front'),shots=[shot('close',(-.05,-.40,-.02),(-.05,0,-.02))])
def vorne_diary():
    """His day book, open at the last two entries: small slanted hand in dark blue."""
    g=new(.08,dust=.10,low=0); W,H=.160,.225; a,b=openbook(g,W,H,'leather_brown',.017,5,'red_worn_paint','paper_old')
    [g.add([(s*(W+.006),y*(H/2+.006),.0036),(s*(W+.006)-s*.028,y*(H/2+.006),.0036),(s*(W+.006),y*(H/2+.006)-y*.028,.0036)],[(0,1,2) if s*y>0 else (0,2,1)],'brass') for s in(-1,1) for y in(-1,1)]
    for s in(a,b): [s.rule(-.070,.0852-.0112*k,.070,.0852-.0112*k,.0002,'ink_line') for k in range(17)]
    ln=lambda s,k,t,m='ink_blue',sz=.0063:s.hand(t,-.069,.0875-.0112*k,sz,m,bold=.095,wob=.55,slant=.34)
    a.hand('19 November 1987',-.010,.1010,.0062,'ink',bold=.10,slant=.34)
    for k,t in enumerate(('03:20. Every clock stopped','with her. My own too.','','I thought I was building a','bed for people who cannot','sleep. It is an ear.','It listens, and what it hears','it keeps.','','It asked me for Helen by','name. I had not told it','her name.')): ln(a,k,t) if t else None
    ln(a,13,'She drew it for me today.',sz=.0063); ln(a,14,'It has my coat on.')
    b.hand('20 November',.010,.1010,.0062,'ink',bold=.10,slant=.34)
    for k,t in enumerate(('The last car has gone. I told','them I was in it.','','The men in the hall do not','come up any more. They stand','and wait until I look away.','','It opens for one mind only.','It does not give it back.','I sat down in the chair twice,','and twice I stood up again.','','T. Cole would have found the','fault. I should have asked','while there was time.')): ln(b,k,t) if t else None
    b.ink([(-.069,.0875-.0112*8-.0016),(-.02,.0875-.0112*8-.0022),(.036,.0875-.0112*8-.0014)],.0006,'ink'); inkbits(a,2,7); b.hand('E. Vorne',.018,-.098,.0088,'ink_blue',bold=.08,slant=.38)
    k=G(); k.box((.052,.115,.0009),(0,0,.0004),'photo_paper'); 
    pn=G(); pn.lathe([(.0004,-.074),(.0030,-.062),(.0044,-.058),(.0052,-.030),(.0052,.040),(.0044,.058),(0,.060)],(0,0,0),'bakelite_ink',9,'Y',cap=(1,0)); pn.lathe([(.0055,-.028),(.0055,-.024)],(0,0,0),'gold_brass',9,'Y'); put(g,pn,turned((W+.030,.01,.0052),.12)); done(g,'vorne_diary',9500,views=('desk',),shots=[shot('left',(-.08,-.05,.27),(-.08,0,.01)),shot('right',(.08,-.05,.27),(.08,0,.01))])
def _helmet(g,M,m,no=None,strap=True):
    """Safety helmet about 1970: ridged dome, short brim longer in front, webbing inside, chin strap."""
    k=G(); n=26; rows=[]
    for t in(0,.10,.28,.5,.72,.88,1.):
        r=[]
        for j in range(n): a=2*math.pi*j/n; e=math.cos(t*math.pi/2)**.62 if t<1 else 0; rd=1+(.035 if j%13 in(0,) else 0)*t; r.append((.108*e*math.cos(a)*(1.0),.132*e*math.sin(a),.128*math.sin(t*math.pi/2)**.95*rd))
        rows.append(r)
    k.strip(rows,m,True,True); br=[[(math.cos(a)*(.108+w*(1)),math.sin(a)*(.132+w*(1+.9*max(0,-math.sin(a))**2)),z-(.010*max(0,-math.sin(a)) if w>.01 else 0)) for a in[2*math.pi*j/n for j in range(n)]] for w,z in((0,.0),(.020,-.004),(.0205,-.0075),(-.001,-.004))]; k.strip(br[::-1],m,False,True); k.lathe([(.100,.012),(.095,.060),(.05,.10),(0,.112)],(0,0,0),'black_crackle',14)
    for x in(-.030,0,.030): P=[(x,.135*math.cos(b)*-1*.98,.004+.129*math.sin(b)**.95*(1-(x/.13)**2*.5)) for b in[.78+i*(math.pi-1.15)/9 for i in range(10)]]; band(k,[(p[0],p[1],p[2]+.0015) for p in P],(-.012 if x else -.016,0,0),.004,m,True)
    [k.pipe([(.098*math.cos(a),.12*math.sin(a),.006),(.05*math.cos(a),.05*math.sin(a),.055)],.004,'canvas_dark_fabric',4) for a in(.5,1.6,2.7,3.7,4.7,5.8)]
    if strap: cable(k,[(-.100,.01,-.004),(-.090,.0,-.07),(-.02,-.02,-.115),(.06,-.01,-.09),(.100,.01,-.004)],.0035,'strap_leather',5,4)
    if no: s=Sheet(k,(0,-.129,.046),(1,0,0),(0,.42,1),.06,.03,lambda u,v:-(u*u)*4.6); s.l=.006; s.body('paper_white',4,1); s.type(no,0,-.0075,.0150,'ink',mono=False,align='C',bold=.15,wob=0)
    q=random.Random(hash(m)%7 if 0 else len(m)); [blot(k,(.1085*math.cos(a)*.98,.1325*math.sin(a)*.98,.030+.02*q.random()),(math.cos(a),math.sin(a),.35),q.uniform(.006,.014),'ink_shoe',8,i,1.4,.0030) for i,a in enumerate((3.6,4.3,5.4,.6))]; put(g,k,M)
def helmet_hook():
    """Board with five double hooks: two coats, three helmets, one hook empty with its name still above. Back at y 0; the board is at 1.72 above the floor (origin on the floor)."""
    g=new(.35,dust=.25,low=.10); W=1.60; Z=1.70; g.box((W,.022,.13),(0,-.011,Z),'ward_dark_paint',b=.003,cut=.5); chips(g,(-W/2,-.022,Z+.065),(W/2,-.022,Z+.065),(0,-1,0),(0,0,1),9,.018,.003,'wood_pale'); [screw(g,(x,-.022,Z+.045),(0,-1,0),.006,'steel') for x in(-.72,-.24,.24,.72)]
    X=(-.64,-.32,0,.32,.64); N=('OAKES','DAHL','PRYCE','BRANDT','LOWE')
    for x,n in zip(X,N):
        card(g,x,Z+.040,-.0225,.115,.026,n,None,'paper_old',seed=len(n)); g.box((.030,.006,.075),(x,-.025,Z-.020),'iron_steel',b=.002); g.pipe(fillet([(x,-.026,Z+.002),(x,-.095,Z+.010),(x,-.110,Z+.050)],.025),.0055,'iron_steel',7); g.lathe([(0,-.010),(.0085,-.004),(.0085,.004),(0,.010)],(x,-.110,Z+.055),'iron_steel',9); g.pipe(fillet([(x,-.026,Z-.040),(x,-.060,Z-.052),(x,-.066,Z-.026)],.02),.0050,'iron_steel',7); g.lathe([(0,-.008),(.007,-.003),(.007,.003),(0,.008)],(x,-.066,Z-.022),'iron_steel',8)
    hang=lambda x,sd: Matrix.Translation((x,-.150,Z-.020))@Matrix.Rotation(1.12,4,'X')@Matrix.Rotation(.10*sd,4,'Z')
    _helmet(g,hang(-.32,1),'hat_yellow_ink','14'); _helmet(g,hang(.32,-1),'hat_white_ink','2'); _helmet(g,hang(.64,.5),'hat_red_ink','FIRE')
    coat(g,-.64,-.060,Z-.045,1.02,'coat_oil_fabric',3,.44,.15,.62,'coat_brown_fabric'); coat(g,0,-.060,Z-.045,.88,'coat_blue_fabric',7,.42,.13,.60)
    s=Sheet(g,(.055,-.225,Z-.36),(1,-.25,0),(0,0,1),.075,.030); s.l=.002; s.body('paper_white',1,1); s.type('PRYCE',0,-.0045,.0100,'ink_red',mono=False,align='C',bold=.15,wob=0)
    # what stands below: one pair of boots, white with dust
    for i,(x,a) in enumerate(((-.70,.10),(-.57,-.16))):
        k=G(); k.strip([[(.0475*c*(.80+.2*(abs(y+.06)<.09)),y,z0) for c,z0 in((-1,0),(1,0))] for y in(-.17,-.12,-.03,.05,.115)],'rubber'); P=[[(0+.046*w*math.cos(t),y+l*math.sin(t)*1.,z) for t in[2*math.pi*j/12 for j in range(12)]] for z,y,l,w in((.004,-.030,.145,1.05),(.022,-.030,.146,1.05),(.030,-.030,.138,.98),(.060,-.020,.122,.95),(.085,.010,.092,.90),(.12,.040,.070,.90),(.18,.052,.058,.92),(.26,.052,.060,1.0),(.262,.052,.052,.88),(.20,.052,.050,.80))]; k.strip(P[:3],'rubber',False,True); k.strip(P[2:],'leather_black',True,True); [k.pipe([(-.022,-.022+.012*j*1.,.098+.022*j),(.022,-.016+.012*j,.102+.022*j)],.0022,'canvas_dark_fabric',4) for j in range(4)]; put(g,k,turned((x,-.19,0),a))
    col('col_a',(W,.32,1.75),(0,-.16,.875)); done(g,'helmet_hook',10500,ground=True,views=('front','face'),shots=[shot('helmet',(.75,-1.05,1.75),(.40,-.1,1.62))])
run([valve_chart,vorne_diary,helmet_hook])
