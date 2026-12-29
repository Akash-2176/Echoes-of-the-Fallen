import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from _lab import *
NAMES=('LOCKS','AIR','LIFT','LAMPS')   # the order on the panel, left to right (src/world/labs.ts reads the same)
def breaker_panel():
    g=new(.5); W,D,H=2.1,.34,2.1; y=-D/2; g.box((W,D,H-.1),(0,0,H/2+.05),'cab_grey',b=.012,cut=.5); g.box((W-.06,D-.06,.1),(0,0,.05),'steel_dark'); [g.box((.008,.006,H-.16),(x,y-.002,H/2+.05),'steel_dark') for x in(-.52,0,.52)]
    g.box((W-.10,.02,.94),(0,y-.008,1.24),'plastic_black',b=.004,cut=.5)
    for k in range(4):
        x=-.78+.52*k
        g.box((.30,.03,.52),(x,y-.03,1.18),'enamel',b=.006); [g.box((.05,.05,.07),(x+s*.075,y-.06,1.39),'brass',b=.004) for s in(-1,1)]; [g.box((.05,.05,.07),(x+s*.075,y-.06,.98),'brass',b=.004) for s in(-1,1)]
        [g.lathe([(.012,-.012),(.012,0)],(x+a*.12,y-.045,1.18+b*.22),'steel',6,'Y',cap=(1,0)) for a in(-1,1) for b in(-1,1)]
        g.box((.34,.012,.10),(x,y-.024,1.555),'enamel',b=.003)   # name plate
        t=G(); t.text(NAMES[k],.062,(x,y-.0325,1.555),'ink',depth=0,bold=.02,res=2); t.obj(f'label_{k}')
        p=G(); q=random.Random(k+5)   # green paint slapped over the name
        rows=[[(x-.165+.33*i/9,y-.0336-.0010*((i+j)%2),1.555+(-.042+.084*j/3)*(1+.12*q.uniform(-1,1))+.006*math.sin(i*1.3+k)) for i in range(10)] for j in range(4)]; p.strip(rows,'paint_door'); [p.box((.008+.006*q.random(),.003,.03+.05*q.random()),(x+q.uniform(-.13,.13),y-.0325,1.50),'paint_door') for _ in range(4)]; p.obj(f'over_{k}')
        h=G(); hz=.98; hy=y-.075   # knife switch, open: it leans out and down; the game turns it up
        for s in(-1,1): h.box((.020,.016,.40),(x+s*.075,hy,hz+.20),'brass')
        h.box((.19,.022,.045),(x,hy,hz+.40),'plastic_black',b=.004); h.pipe([(x,hy,hz+.42),(x,hy,hz+.46)],.012,'steel',8); h.lathe([(.016,.0),(.024,.03),(.024,.12),(.018,.145),(.0,.15)],(x,hy,hz+.45),'red_paint',12); h.lathe([(.014,-.10),(.014,.10)],(x,hy,hz),'steel_dark',8,'X',cap=(1,1)); h.obj(f'handle_{k}',(x,hy,hz))
        l=G(); l.lathe([(.0,-.016),(.012,-.014),(.018,-.006),(.018,0)],(x+.20,y-.02,1.65),'lamp_red_glow',10,'Y'); l.obj(f'lamp_{k}',(x+.20,y-.02,1.65)); g.lathe([(.024,-.008),(.024,.0)],(x+.20,y-.014,1.65),'steel_dark',10,'Y',cap=(1,0))
    for i,x in enumerate((-.78,-.26,.26,.78)): gauge(g,(x,y-.002,1.88),.075); needle(f'needle_{i}',(x,y-.002,1.88),.07)
    g.box((1.2,.01,.09),(0,y-.003,.62),'stripe_yellow_paint'); s=hung(g,0,.62,y-.0088,0,1.2,.09); s.head('DANGER   3 x 380 V',.055,0,-.020,'ink',.02)
    s.fill([(-.545,-.034),(-.475,-.034),(-.51,.030)],'ink'); s.fill([(-.533,-.027),(-.487,-.027),(-.51,.016)],'stripe_yellow_paint',.0008); s.fill([(-.505,.008),(-.518,-.010),(-.511,-.010),(-.515,-.024),(-.501,-.005),(-.508,-.005)],'ink',.0012)
    for i,(x,t) in enumerate(((-.78,'AMPS'),(-.26,'AMPS'),(.26,'VOLTS'),(.78,'VOLTS'))): c=hung(g,x,1.88,y-.0216,0,.15,.15); c.l=.0002; c.type(t,0,-.040,.0125,'ink',mono=False,align='C',bold=.15,wob=0); [c.type(str(k*(100 if t=='AMPS' else 125)),.0385*math.cos(math.radians(225-67.5*k)),.0385*math.sin(math.radians(225-67.5*k))-.004,.0078,'ink',mono=False,align='C',bold=.14,wob=0) for k in range(5)]; [screw(g,(x+a*.095,y,1.88+b*.095),(0,-1,0),.006,'steel_worn') for a in(-1,1) for b in(-1,1)]
    P_=('MAIN 1','MAIN 2','MAIN 3','MAIN 4')
    for k in range(4):
        x=-.78+.52*k; f=y-.0454; s=hung(g,x,1.18,f,0,.30,.52); s.l=.0004; s.type('ON',.118,.196,.017,'ink_red',mono=False,align='C',bold=.16,wob=0); s.type('OFF',.112,-.225,.017,'ink',mono=False,align='C',bold=.16,wob=0); s.type('60 A',-.115,-.004,.013,'ink_soft',mono=False,align='C',bold=.15,wob=0); s.type(P_[k],-.112,-.245,.010,'ink_soft',mono=False,align='C',bold=.14,wob=0)
        for a in(-1,1): g.lathe([(.013,-.028),(.015,-.026),(.015,.026),(.013,.028)],(x+a*.075,y-.052,1.185),'cream',9,cap=(1,1)); [g.lathe([(.0155,-.007),(.0155,.007)],(x+a*.075,y-.052,1.185+b*.026),'brass',9,cap=(1,1)) for b in(-1,1)]; [screw(g,(x+a*.075+c*.014,y-.0852,z),(0,-1,0),.0065,'brass') for z in(1.39,.98) for c in(0,)]; [g.pipe([(x+a*.075,y-.045,z0),(x+a*.075,y-.045,z1)],.0055,'brass',6) for z0,z1 in((1.36,1.42),(1.0,1.36))] if a>5 else None
        q=random.Random(k+20)
        for i in range(3): blot(g,(x+q.choice((-1,1))*.075+q.uniform(-.02,.02),f,1.315+q.uniform(-.01,.02)),(0,-1,0),q.uniform(.014,.032),'ink_stain',11,k*3+i,1.5,.0003+.0002*i)
        boxchips(g,(.30,.03,.52),(x,y-.03,1.18),4,.010,.006,k+3); [screw(g,(x+a*.155,y-.030,1.555),(0,-1,0),.0045,'brass') for a in(-1,1)]; card(g,x+.20,1.605,y-.0025,.060,.020,'LIVE',None,'sticker_white_paint','ink_red',screws=0,seed=k)
    # doors of the lower part: hinges, turn locks, an inspection card
    for i,(a,b) in enumerate(((-1.05,-.52),(-.52,0),(0,.52),(.52,1.05))):
        h=1 if i%2 else -1; hx=(b-.03) if h>0 else a+.03; [g.lathe([(.009,-.045),(.009,.045)],(hx,y-.006,z),'steel_worn',7,cap=(1,1)) for z in(.22,.70)]; lx=(a+.06) if h>0 else b-.06; g.lathe([(.020,0),(.020,-.006),(.017,-.009),(0,-.009)][::-1],(lx,y,.45),'steel_worn',14,'Y'); g.box((.030,.012,.007),(lx,y-.014,.45),'steel_worn',b=.002,rot=(0,(.0,.5,-.1,.0)[i],0)); streaks(g,a+.05,b-.05,.20,y-.0015,2,.10,.012,seed=i)
        chips(g,(a+.02,y,.13),(b-.02,y,.13),(0,-1,0),(0,0,-1),5,.020,.004,seed=i+11)
    s=hung(g,-.26,.42,y-.004,.04,.12,.17,None,5,.7); s.body('paper_yellow'); s.type('INSPECTED',-.052,.066,.0095,bold=.16); s.table(-.052,.052,(.050,.050),(('DATE','NAME'),('MAR 85','Oakes'),('SEP 85','Oakes'),('MAR 86','Oakes'),('SEP 87','')),.0165,.0072,hand=(0,1)); s.hand('4 hums at night',-.052,-.062,.0085,'ink_red'); screw(g,(-.262,y-.005,.498),(0,-1,0),.004,'brass')
    chips(g,(-W/2,y,H),(W/2,y,H),(0,-1,0),(0,0,1),12,.018,.012,seed=2); [chips(g,(a*W/2,y,.1),(a*W/2,y,H),(0,-1,0),(a,0,0),10,.018,.012,seed=5+a) for a in(-1,1)]; [g.lathe([(.05,H-.002),(.05,H+.020),(.042,H+.026)],(x,.02,0),'steel_worn',10) for x in(-.8,-.6,-.4,.5,.7)]
    [g.box((.36,.012,.02),(s*.78,y-.004,.28+.05*k),'steel_dark') for s in(-1,1) for k in range(5)]
    [g.pipe([(x,.02,H-.02),(x,.02,2.68)],.035,'steel_worn',8) for x in(-.8,-.6,-.4,.5,.7)]; col('col_a',(W,D+.1,H),(0,0,H/2)); done(g,'breaker_panel',11500,views=('front','face'),shots=[shot('switch',(-.35,-1.15,1.5),(-.5,-.1,1.35)),shot('low',(.35,-1.0,.7),(0,-.1,.5))])
def hospital_bed():
    """Iron hospital bed: enamelled tube ends, spring frame with a crank, mattress worn hollow, sheet drawn half back, leather straps."""
    g=new(.55); L,W=2.0,.88; q=random.Random(5)
    for s,h in((-1,1.05),(1,.80)):
        y=s*L/2; g.pipe([(-W/2,y,.12),(-W/2,y,h-.09),(-W/2+.027,y,h-.027),(-W/2+.09,y,h),(W/2-.09,y,h),(W/2-.027,y,h-.027),(W/2,y,h-.09),(W/2,y,.12)],.017,'enamel',8); [g.pipe([(x,y,.42),(x,y,h)],.008,'enamel',6) for x in(-.26,-.09,.09,.26)]; g.pipe([(-W/2,y,.42),(W/2,y,.42)],.014,'enamel',6); g.pipe([(-W/2,y,.20),(W/2,y,.20)],.011,'enamel',6)
        for x in(-1,1):
            X=x*W/2; g.lathe([(.055,-.012),(.058,-.006),(.058,.006),(.055,.012)],(X,y+.0,.058),'rubber',14,'X',cap=(1,1)); g.lathe([(.030,-.016),(.030,.016)],(X,y,.058),'steel_worn',10,'X',cap=(1,1)); [g.box((.004,.026,.085),(X+a*.020,y,.088),'steel_worn') for a in(-1,1)]; g.lathe([(.022,.118),(.022,.135),(.018,.14)],(X,y,0),'steel_worn',9,cap=(1,1))
            for z,r in((h-.30,.019),(.42,.022)): g.lathe([(r,-.014),(r+.001,0),(r,.014)],(X,y,z),'enamel',9)
            [blot(g,(X+q.uniform(-.004,.004),y+s*.0168,z),(0,s,0),q.uniform(.006,.012),'bare_steel' if k else 'rust_spot',6,k+z*9,1.8) for k,z in enumerate((h-.14,.52,.33))]
    for x in(-1,1):
        X=x*(W/2-.022); g.box((.004,L-.04,.055),(X,0,.44),'enamel',cut=.7); g.box((.026,L-.04,.004),(X-x*.012,0,.415),'enamel',cut=.7)
        chips(g,(X+x*.002,-.8,.4675),(X+x*.002,.8,.4675),(0,0,1),(x,0,0),7,.03,0,seed=x+3)
    for i in range(9): g.pipe([(-W/2+.03,-L/2+.14+.215*i,.445),(W/2-.03,-L/2+.14+.215*i,.445)],.004,'steel_worn',4,cap=False)
    g.pipe([(0,-L/2+.09,.36),(0,-L/2+.44,.36)],.009,'steel_worn',6); g.pipe([(0,-L/2+.09,.36),(0,-L/2+.09,.27),(0,-L/2+.05,.27)],.008,'steel_worn',6); g.lathe([(.012,-.075),(.014,-.04),(.012,0)],(0,-L/2+.055,.27),'plastic_black',8,'Y',cap=(1,1)); g.lathe([(.016,-.015),(.016,.015)],(0,-L/2+.11,.36),'steel_worn',8,'Y',cap=(1,1))   # crank
    hw=W/2-.04; y0,y1=-L/2+.04,L/2-.04
    def top(x,y):   # the mattress, with a hollow where people lay
        e=max(0,1-(hw-abs(x))/.05)**2+max(0,1-min(y-y0,y1-y)/.05)**2; return .618+.010*nz(x*9,y*7)-.045*math.exp(-(x/.21)**2)*(1 if y>y0+.2 else .5)-.028*min(1,e)
    xs=[-hw,-hw+.015,-hw+.05]+[-.28+.07*i for i in range(9)]+[hw-.05,hw-.015,hw]; ys=[y0,y0+.015,y0+.05]+[y0+.05+(y1-y0-.1)*i/15 for i in range(1,15)]+[y1-.05,y1-.015,y1]
    rows=[[(x,y,top(x,y)) for x in xs] for y in ys]; g.strip(rows,'mattress_fabric',True)
    for sx in(-1,1): g.strip([[(sx*(hw+.006*math.sin(k*1.1)),y,z) for k,y in enumerate(ys)][::-sx] for z in(.468,.53)]+[[(sx*hw,y,top(hw,y)) for y in ys][::-sx]],'mattress_fabric',True)
    for sy,yy in((-1,y0),(1,y1)): g.strip([[(x,yy,z) for x in xs][::-sy] for z in(.468,.53)]+[[(x,yy,top(x,yy)) for x in xs][::-sy]],'mattress_fabric',True)
    for z in(.475,.588): g.pipe([(-hw-.003,y0-.003,z),(hw+.003,y0-.003,z),(hw+.003,y1+.003,z),(-hw-.003,y1+.003,z)],.005,'linen_fabric',4,closed=True)   # piping of the ticking
    aged(lambda p,n,s,c: lerp(c,(c[0]*.62,c[1]*.50,c[2]*.34),max(0,min(.8,1.5*math.exp(-((p.x-.03)/.17)**2-((p.y-.12)/.30)**2)*(.7+nz(p.x*9,p.y*9))))) if s==11 and p.z<.66 and n.z>.6 and p.y>-.22 and p.y<.52 else None)
    # sheet: one skin from the hem on the left, over the mattress, to the hem on the right; tucked under at the foot, thrown back at the hips
    fold=lambda x,y: .008+.010*(.5+.5*math.sin(x*15+y*9+3*nz(x*3,y*3)))+.012*max(0,math.sin(y*17+x*5+2*nz(x*4,y*2,5)))*(.3+.7*min(1,(y-y0)/.3))
    sy=[y0-.012,y0-.013,y0-.010]+[y0+.012+.80*i/15 for i in range(16)]; R=[]
    for j,y in enumerate(sy):
        r=[]; ty=max(y,y0+.004); drop=(.47,.53,None)[j] if j<3 else None; wv=lambda sd:.012*math.sin(y*21+sd)+.006*math.sin(y*47+sd); hem=.39+.018*math.sin(y*8)+.03*nz(y*4,2)
        for k,x in enumerate((-hw-.013,-hw-.014,-hw-.012)): r.append((x-abs(wv(1))*(1-.4*k)-.003,y,(hem,.49,top(-hw,ty)-.004)[k] if drop is None else max(drop,.45)))
        for x in [-hw+.012,-hw+.05]+[-.30+.05*i for i in range(13)]+[hw-.05,hw-.012]: r.append((x,y,(top(x,ty)+fold(x,y)*(1 if abs(x)<hw-.03 else .6)) if drop is None else drop))
        for k,x in enumerate((hw+.012,hw+.014,hw+.013)): r.append((x+abs(wv(4))*(.2+.4*k)+.003,y,(top(hw,ty)-.004,.49,hem)[k] if drop is None else max(drop,.45)))
        R.append(r)
    lip=[[(x,y+.05*math.sin(k*.35)-.0,z+.016*(1 if 2<k<len(R[0])-3 else 0)) for k,(x,y,z) in enumerate(R[-1])],[(x*1.0,y-.14+.05*math.sin(k*.35)+.02*math.sin(k*1.3),z+(.022 if 2<k<len(R[0])-3 else 0)) for k,(x,y,z) in enumerate(R[-1])]]   # the turned-down edge
    g.strip(R+lip,'linen_fabric',True)
    rows=[[(-.27+.54*i/12,L/2-.43+.34*j/8,top(0,.7)+.012+.105*(max(0,1-abs(2*i/12-1)**3.2)*max(0,1-abs(2*j/8-1)**3.2))**.5-.030*math.exp(-((i-6)/2.6)**2-((j-3.6)/2.2)**2)+.006*nz(i*.8,j*.9,3)) for i in range(13)] for j in range(9)]; g.strip(rows,'linen_fabric',True)   # pillow, a head's hollow in it
    def over(x,y): 
        z=top(max(-hw+.02,min(hw-.02,x)),y); return z+(fold(x,y)+(.030 if y>-.32 else .006) if y<-.10 else .005)
    for y,a in((.38,0),(-.18,1)):   # leather straps with buckles, one open
        xe=hw+.034; X=[-xe,-xe,-hw-.02]+[-.36+.06*i for i in range(13)]+[hw+.02,xe,xe]; n=len(X) if a else 9
        rows=[[(X[i],y+.024*e+(0 if a else .012*max(0,i-3)),(.43,.52,None)[i] if i<2 else (.52,.43)[i-len(X)+2] if i>=len(X)-2 else over(X[i],y)+(.004 if abs(X[i])<hw else -.012)) for i in range(n)] for e in(-1,1)]; g.strip(rows,'strap_leather')
        cx=-.02 if a else X[8]; cy=y+(0 if a else .06); cz=over(cx,cy)+.010; f=[(cx-.028,cy-.034,cz),(cx+.028,cy-.034,cz),(cx+.028,cy+.034,cz),(cx-.028,cy+.034,cz)]; g.pipe(f,.0035,'steel_worn',5,closed=True); g.pipe([(cx-.028,cy,cz+.002),(cx+.030,cy+.002,cz+.004)],.0025,'steel_worn',4)
        if a:
            for k in range(4): blot(g,(.06+.028*k,y,over(.06+.028*k,y)+.005),(0,0,1),.0035,'black_crackle',6,k)
        else:
            rows=[[(X[-1]-.0,.38+.024*e-.004*i,z) for i,z in enumerate((.52,.46,.40,.31))] for e in(1,-1)]; g.strip(rows,'strap_leather'); g.strip([[(X[-1]-.02,.38+.024*e,over(hw-.03,.38)-.01),(X[-1],.38+.024*e,.52)] for e in(1,-1)],'strap_leather')
    # card holder at the foot
    g.box((.15,.004,.10),(.0,-L/2-.020,.86),'steel_worn',b=.001); c=hung(g,0,.86,-L/2-.0225,0,.132,.082,old=.5); c.body('paper_white'); c.type('SLEEP LABORATORY',0,.027,.0062,align='C'); [c.rule(-.055,.012-.017*k,.055,.012-.017*k) for k in range(3)]; c.type('BED',-.054,.0145,.005); c.type('NIGHT',-.054,-.0025,.005); c.hand('no visitors',-.02,-.0205,.008)
    col('col_a',(W,L,.75),(0,0,.37)); done(g,'hospital_bed',6000,views=('front','face'),shots=[shot('foot',(.9,-2.0,1.35),(.1,-.6,.6)),shot('head',(1.1,.1,1.4),(0,.5,.6))])
def eeg():
    g=new(.45); W,D=1.15,.62
    for s in(-1,1): g.box((.40,D,.78),(s*(W/2-.20),0,.41),'cream',b=.012,cut=.4); [g.box((.16,.008,.010),(s*(W/2-.20),-D/2-.002,.66-.03*k),'steel_dark') for k in range(4)]; g.box((.02,.022,.12),(s*(W/2-.36),-D/2-.012,.52),'plastic_black',b=.004)
    g.box((W,D,.05),(0,0,.825),'steel_worn',b=.008,cut=.5); g.box((.34,D-.06,.7),(0,.02,.40),'plastic_black'); g.box((W-.06,.18,.36),(0,.20,1.02),'cream',b=.01,cut=.4); g.box((W-.12,.006,.28),(0,.107,1.03),'steel_dark')
    for r in range(2):
        for c in range(9): knob(g,(-.45+.112*c,.104,1.10-.13*r),'plastic_black',.024,.028); g.box((.004,.004,.02),(-.45+.112*c,.074,1.118-.13*r),'enamel')
    [g.lathe([(.007,-.01),(.007,0)],(-.45+.112*c,.104,1.165),'red_paint',6,'Y',cap=(1,0)) for c in range(9)]
    rows=[]; # the paper runs over the desk and down into a pile on the floor
    for (y,z) in ((.06,.856),(-.10,.858),(-.24,.858),(-.31,.85),(-.345,.80),(-.36,.62),(-.40,.35),(-.46,.10),(-.52,.03)): rows.append([(x,y,z) for x in(-.05,.20,.45)])
    g.strip(rows,'paper',False)
    for ch in range(8):
        x0=-.02+.058*ch; P=[(x0+.017*math.sin(i*2.1+ch*1.7)*math.sin(i*.37+ch)*(i<27),.05-.36*i/40,.8590) for i in range(29)]+[(x0,y_,z_) for y_,z_ in((-.24,.8590),(-.3108,.8512),(-.3462,.8006),(-.3612,.62),(-.4012,.3503),(-.4611,.1005))]; g.strip([[(x-.0014,y,z) for x,y,z in P],[(x+.0014,y,z) for x,y,z in P]],'ink'); g.pipe([(x0-.03,.09,.885),(x0,.05-.36*0-.0,.864)],.003,'steel',4)
    for i in range(7): a=.05*(i%3-1); g.box((.50,.30,.012),(.20+.01*(i%2),-.62,.008+.013*i),'paper',rot=(0,0,a))
    # printed panel, plate, switches, screws, rack handles
    s=hung(g,0,1.03,.1035,0,W-.12,.28); s.l=.0003; E_=('FRONT L','FRONT R','SIDE L','SIDE R','TOP','BACK L','BACK R','EYE','HEART')
    for c in range(9):
        x=-.45+.112*c; s.type(E_[c],x,.111,.0074,'sticker_white_paint',mono=False,align='C',bold=.15,wob=0); s.type('GAIN',x,.028,.0052,'print_light',mono=False,align='C',wob=0); s.type('FILTER',x,-.102,.0052,'print_light',mono=False,align='C',wob=0)
        for r in range(2):
            for i in range(7): a=math.radians(210-40*i); u,v=x+.031*math.cos(a),(.07-.13*r)+.031*math.sin(a); s.ink([(u,v),(x+.036*math.cos(a),(.07-.13*r)+.036*math.sin(a))],.0011,'print_light')
        if c: s.rule(x-.056,-.125,x-.056,.125,.0008,'print_mid')
    [screw(g,(a*(W/2-.072),.104,1.03+b*.128),(0,-1,0),.005,'steel') for a in(-1,1) for b in(-1,1)]; card(g,0,1.187,.1095,.36,.020,'BRAIN WAVE RECORDER   8 CHANNELS',None,'sticker_white_paint','ink',screws=0); [cable(g,[(a*(W/2-.012),.107,.93),(a*(W/2-.012),.080,.94),(a*(W/2-.012),.078,1.03),(a*(W/2-.012),.080,1.12),(a*(W/2-.012),.107,1.13)],.0055,'chrome_bright',6,2) for a in(-1,1)]
    s=flat(g,-.40,.0,.8508,0,.30,.4); s.l=.0004; [g.box((.030,.022,.008),(-.52+.05*k,.055,.854),'bakelite_plastic',b=.002) for k in range(5)]; [g.box((.012,.014,.012),(-.52+.05*k,.055,.862),'print_light',b=.002,rot=((-.3,.3)[k in(1,3)],0,0)) for k in range(5)]; [s.type(t,-.12+.05*k,.030,.0055,'ink',mono=False,align='C',bold=.15,wob=0) for k,t in enumerate(('MAINS','PAPER','PENS','LAMP','MARK'))]
    for k,t in enumerate(('15','30','60')): g.lathe([(.009,.850),(.0085,.860),(0,.861)],(-.50+.04*k,.0,0),('cream','cream','red_paint')[k],10); s.type(t,-.10+.04*k,-.024,.0060,'ink',mono=False,align='C',bold=.15,wob=0)
    s.type('MM / SEC',-.06,-.036,.0050,'ink',mono=False,align='C',wob=0)
    for a,L in(-1,('CABLES','PASTE','LAMPS')),(1,('PAPER','PENS','NIGHTS')): x=a*(W/2-.20); [g.box((.385,.003,.003),(x,-D/2-.0005,z),'steel_dark') for z in(.75,)] ; [holder(g,x+.02,-D/2-.001,.35-.0*k,L[2],.09,.026,seed=3) for k in(0,)]; boxchips(g,(.40,D,.78),(x,0,.41),6,.009,.012,a+4,'tfflfrbf'); streaks(g,x-.18,x+.18,.62,-D/2-.0008,3,.16,.010,seed=a+7)
    # ruled chart, time marks, what the night watch wrote
    for i in range(12): v=.045-.028*i; g.quad((-.048,v,.8587),(.448,v,.8587),(.448,v+.0006,.8587),(-.048,v+.0006,.8587),'ink_line')
    s=flat(g,.20,-.10,.8589,0,.5,.3); s.l=.0005; s.hand('03:20',-.235,-.115,.0135,'ink_red'); s.ink([(-.24,-.095),(.23,-.095)],.0012,'ink_red'); s.hand('all eight stop at once',-.13,-.118,.0110,'ink_red')
    s=flat(g,.21,-.62,.1004,.0,.50,.30,None,4,.5); s.body('paper_white',3,2); [s.ink([(-.24+.008*i,.115-.032*c+.009*math.sin(i*1.9+c*1.3)*math.sin(i*.31+c)) for i in range(48)],.0010,'ink') for c in range(6)]; s.type('SUBJECT 7   NIGHT 30',-.24,-.135,.0100,bold=.15)
    for i in range(5): a=.05*(i%3-1); g.box((.49,.004,.0012),(.20+.01*(i%2),-.7702,.014+.018*i),'paper_dark')
    # head box: eight sockets, leads that end in little cups
    g.box((.15,.085,.040),(-.37,-.19,.871),'cream_dark_paint',b=.005); s=flat(g,-.37,-.19,.8912,0,.15,.085); s.l=.0003; s.type('HEAD BOX',0,.029,.0070,'ink',mono=False,align='C',bold=.15,wob=0); C_=('card_red','card_blue','sticker_yellow_paint','card_green','sticker_white_paint','print_dark','card_red','card_blue')
    for k in range(8): x=-.415+.030*(k%4); yy=-.182-.022*(k//4); g.lathe([(.0050,.891),(.0050,.898),(.0,.8985)],(x,yy,0),C_[k],7); cable(g,[(x,yy,.898),(x-.005,yy-.010,.918),(x-.02-.012*k,-.27-.008*k,.875),(-.46-.010*k,-.335,.850),(-.475-.012*k,-.345,.72-.022*k)],.0016,C_[k],3,3); g.lathe([(.0055,0),(.0045,-.003),(0,-.004)][::-1],(-.475-.012*k,-.345,.718-.022*k),'brass_bright',7)
    q=random.Random(4); [g.pipe([(-.35+.02*i,.30,1.12),(-.5-.05*i,.36,.9+.03*i),(-.75-.03*i,.32,.55),(-.80,.2-.03*i,.05)],.004,('red_paint','ink','stripe_yellow_paint','cab_blue','enamel')[i%5],4) for i in range(7)]
    marker('at_log',(-.36,-.15,.855)); col('col_a',(W,D,.86),(0,0,.43)); col('col_b',(W,.22,1.25),(0,.2,.62)); done(g,'eeg',9500,views=('front','face'),shots=[shot('panel',(-.25,-.75,1.35),(-.2,.1,1.0)),shot('paper',(.35,-1.15,1.45),(.15,-.2,.75))])
def fume_hood():
    g=new(.6); W,D,H=1.8,.86,2.35; g.box((W,D,.84),(0,0,.44),'cab_grey',b=.008,cut=.6); [drawer(g,-W/2+.2+.35*k+.0,-D/2-.008,.45,.33,.70,'cab_green') for k in range(5)]; g.box((W+.04,D+.04,.05),(0,0,.90),'top_black',b=.01,cut=.6)
    for s in(-1,1): g.box((.08,D,H-.92),(s*(W/2-.04),0,(H+.92)/2),'cab_grey',b=.006,cut=.5)
    g.box((W,.04,H-.92),(0,D/2-.02,(H+.92)/2),'enamel',cut=.5); g.box((W,D,.42),(0,0,H-.21),'cab_grey',b=.008,cut=.6); g.box((W-.16,.012,.70),(0,-D/2+.05,1.62),'glass'); g.box((W-.16,.03,.035),(0,-D/2+.05,1.27),'steel_worn',b=.004); g.box((W-.16,.012,.02),(0,-D/2+.05,1.62),'steel_worn')
    g.pipe([(0,.1,H),(0,.1,2.95)],.16,'steel_worn',14); [knob(g,(x,-D/2-.022,.905),c,.016,.03) for x,c in((-.6,'red_paint'),(-.5,'stripe_yellow_paint'),(-.4,'cab_blue'),(.5,'red_paint'))]
    bottle(g,-.55,.18,.925,.07,.28,'amber_glass'); bottle(g,-.36,.22,.925,.05,.2,'clear_jar'); g.lathe([(.12,0),(.14,.04),(.15,.17),(.155,.18)],(.18,.05,.925),'enamel',16,cap=(1,0)); g.lathe([(.145,.13),(.0,.13)],(.18,.05,.925),'flesh_dark',16)
    q=random.Random(3)
    for i in range(16): a=q.random()*6.28; r=.12*q.random(); p=(.18+r*math.cos(a),.05+r*math.sin(a),1.05); t=(p[0]*1.0+.05*math.cos(a),p[1]+.05*math.sin(a),1.12+.14*q.random()); g.pipe([p,t],.004,'flesh_dark',4,cap=False); g.lathe([(.0,.03),(.016,.018),(.02,.0),(.012,-.012),(0,-.016)],t,'flesh_a' if i%3 else 'flesh_b',7)
    y=-D/2; card(g,-.47,2.27,y-.001,.42,.060,'FUME HOOD  1',None,'sticker_white_paint','ink',screws=1); card(g,-.02,2.262,y-.001,.30,.052,'KEEP THE GLASS BELOW\nTHE RED LINE',None,'stripe_yellow_paint','ink'); 
    for s_ in(-1,1): g.quad((s_*(W/2-.075),y-.0008,1.50),(s_*(W/2-.005),y-.0008,1.50),(s_*(W/2-.005),y-.0008,1.512),(s_*(W/2-.075),y-.0008,1.512),'ink_red') if s_>0 else g.quad((-W/2+.005,y-.0008,1.50),(-W/2+.075,y-.0008,1.50),(-W/2+.075,y-.0008,1.512),(-W/2+.005,y-.0008,1.512),'ink_red')
    s=hung(g,.60,2.06,y-.0032,0,.24,.24); gauge(g,(.66,y-.004,2.13),.062,160); s=hung(g,.66,2.13,y-.0238,0,.12,.12); s.l=.0002; s.type('AIR',0,-.032,.0115,'ink',mono=False,align='C',bold=.15,wob=0); g.box((.10,.012,.06),(.45,y-.005,2.13),'bakelite_plastic',b=.003); [(g.box((.020,.014,.028),(.43+.04*k,y-.015,2.133),('print_light','red_worn_paint')[k],b=.003,rot=((-.3,.3)[k],0,0))) for k in range(2)]; card(g,.45,2.085,y-.001,.10,.014,'FAN    LAMP',None,None)
    # sash: cords over pulleys, two finger pulls, wire in the glass, dirt
    [g.pipe([(s_*(W/2-.10),y+.045,1.28),(s_*(W/2-.10),y+.045,1.96)],.0025,'steel_worn',4) for s_ in(-1,1)]; [g.box((.16,.022,.016),(x,y+.028,1.272),'steel_worn',b=.004) for x in(-.45,.45)]; [g.box((.014,.026,.72),(s_*(W/2-.087),y+.045,1.62),'steel_worn') for s_ in(-1,1)]
    s=hung(g,.20,1.62,y+.0435,0,1.4,.6); s.l=.0004; s.hand('it opened the glass by itself',-.60,-.20,.030,'ink_red',rot=.03); q=random.Random(9); [blot(g,(q.uniform(-.7,.7),y+.0436,q.uniform(1.32,1.60)),(0,-1,0),q.uniform(.012,.030),'print_mid',10,i,1.3) for i in range(5)]
    for x,t in((-.6,'GAS'),(-.5,'AIR'),(-.4,'WATER'),(.5,'DRAIN')): card(g,x,.876,y-.0205,.060,.016,t,None,'sticker_white_paint','ink')
    for k in range(5): x=-W/2+.2+.35*k; f=y-.0175; holder(g,x,f,.735,('CLOTHS','ACID','DISHES','','WASTE')[k] or 'EMPTY',.08,.024,seed=k); boxchips(g,(.33,.018,.70),(x,y-.008,.45),6,.016,.004,k+2,'tfflfrbf'); [g.lathe([(.006,-.025),(.006,.025)],(x-.158,f-.001,z),'steel_worn',7,cap=(1,1)) for z in(.20,.70)]; streaks(g,x-.13,x+.13,.40,f-.0008,2,.20,.012,seed=k+4)
    chips(g,(-W/2,y,H),(W/2,y,H),(0,-1,0),(0,0,1),8,.018,.008,seed=1); [chips(g,(s_*W/2,y,1.0),(s_*W/2,y,H),(0,-1,0),(s_,0,0),8,.018,.008,seed=6+s_) for s_ in(-1,1)]; [screw(g,(s_*(W/2-.04),y,z),(0,-1,0),.007,'steel_worn') for s_ in(-1,1) for z in(1.0,1.42,1.85)]
    for z,r in((H+.012,.185),(2.62,.170)): g.lathe([(r,z-.012),(r,z+.012)],(0,.1,0),'steel_worn',14,cap=(1,1))
    label(g,-.55,.18,1.010,.0715,.10,.075,('FORMALIN','10 %'),.014,seed=2); label(g,-.36,.22,.99,.0512,.075,.055,('WATER',),.012,seed=3); q=random.Random(5); [blot(g,(.18+.24*math.cos(a),.05+.18*math.sin(a),.9252),(0,0,1),q.uniform(.02,.055),('flesh_dark','flesh_a','ink_coffee')[i%3],11,i,.8,.0004+.0002*i) for i,a in enumerate((.3,1.6,2.4,3.6,4.4,5.5))]
    [cable(g,[(.18+.14*math.cos(a),.05+.14*math.sin(a),1.09),(.18+.20*math.cos(a),.05+.17*math.sin(a),1.05),(.18+.21*math.cos(a+.1),.05+.18*math.sin(a+.1),.94),(.18+.33*math.cos(a+.25),.05+.26*math.sin(a+.25),.928)],.005,'flesh_dark',5,3) for a in(.5,2.5,3.5,5.3)]
    col('col_a',(W,D,H),(0,0,H/2)); done(g,'fume_hood',8000,views=('front','face'),shots=[shot('inside',(-.1,-1.5,1.45),(0,0,1.2))])
def shelf_unit():
    g=new(.45); W,D,H=1.2,.45,1.95; [g.box((.035,.035,H),(x*(W/2-.018),y*(D/2-.018),H/2),'steel_worn',cut=.5) for x in(-1,1) for y in(-1,1)]; Z=(.12,.58,1.04,1.50,1.93); [g.box((W,D,.028),(0,0,z),'steel_worn',b=.004,cut=.45) for z in Z]
    for s in(-1,1): g.pipe([(s*W/2,-D/2,.2),(s*W/2,D/2,1.8)],.006,'steel',4)
    q=random.Random(9); n_=j_=0; BOXES=(('film','1 - 40'),('lamps','red'),('forms',),('shoes','keep'),('SUBJECT 5','clothes'),('wax','drums'),('tapes','87'),('toys','sleep lab'))
    for z in Z[:4]:
        x=-W/2+.12
        while x<W/2-.12:
            t=q.random(); w=q.uniform(.10,.30)
            if t<.45 and x+w<W/2-.05: h=q.uniform(.12,.30); g.box((w,.30,h),(x+w/2-.05,.0,z+.014+h/2),'archive_carton',rot=(0,0,q.uniform(-.02,.02)),b=.003); s=hung(g,x+w/2-.05,z+.014+h*.55,-.1525,0,min(.13,w*.8),.052,None,int(x*50),.7); s.body(('paper_white','paper_old')[n_%2],2,1); t_=BOXES[n_%len(BOXES)]; n_+=1; [s.hand(l,0,.006-.021*i,min(.0140,min(.13,w*.8)*.9/(len(l)*.72)),'ink',align='C') for i,l in enumerate(t_)]; g.box((w+.003,.303,min(.035,h*.25)),(x+w/2-.05,0,z+.014+h-.012),'archive_lid_carton',b=.003); tape(g,(x+w/2-.05,-.1535,z+.014+h-.035),(1,0,0),(0,0,1),.040,.05); x+=w+.03
            elif t<.8: r=q.uniform(.05,.075); h=q.uniform(.18,.28); g.lathe([(r,0),(r,h),(r*.9,h+.01)],(x,-.05,z+.014),'glass',12); g.lathe([(r*.95,.004),(r*.95,h*.72)],(x,-.05,z+.014),'liquid_a',12,cap=(1,1)); g.lathe([(r*1.04,h),(r*1.04,h+.025)],(x,-.05,z+.014),'plastic_black',12,cap=(1,1)); label(g,x,-.05,z+.014+h*.42,r*1.01,r*1.35,.050,(('DAY 1','SMALL'),('DAY 9','GROWS'),('DAY 21','AWAKE'),('EMPTY',))[j_%4],.0125,seed=j_); j_+=1; [g.lathe([(0,.022),(.016,.014),(.022,0),(.012,-.016),(0,-.02)],(x+.3*r*math.cos(a),-.05+.3*r*math.sin(a),z+.014+h*(.18+.16*i)),('flesh_a','flesh_dark')[i%2],7) for i,a in enumerate((.4,2.6,4.4))]; x+=r*2+.05
            else: x+=.12
    for a in(-1,1):   # slotted posts, bolts, shelf cards
        for k in range(17): z=.08+.11*k; x=a*(W/2-.018); g.box((.008,.001,.034),(x,-D/2-.0004,z),'plastic_black')
        for z in Z: [screw(g,(a*(W/2-.018)+e*.0,-D/2-.0006,z+e*.012-.004),(0,-1,0),.0065,'steel_worn') for e in(0,)]; drip(g,(a*(W/2-.018)+.004,-D/2-.0008,z-.012),(0,-1,0),.06,.008,seed=int(z*50)+a)
    for z,t in zip(Z[:4],('LAMPS AND TAPES','SAMPLES 1986','SAMPLES 1987','CLOTHES')): card(g,-.36,z-.001,-D/2-.0145+.0140,.17,.021,t,None,'paper_old','ink',seed=int(z*9)); chips(g,(-W/2+.05,-D/2,z+.014),(W/2-.05,-D/2,z+.014),(0,-1,0),(0,0,1),4,.016,.004,'rust_spot',int(z*31))
    col('col_a',(W,D,H),(0,0,H/2)); done(g,'shelf_unit',7800,views=('front','face'))
def bookcase():
    g=new(.4); W,D,H=1.3,.34,2.0; [g.box((.03,D,H),(s*(W/2-.015),0,H/2),'wood',cut=.5) for s in(-1,1)]; g.box((W,.015,H),(0,D/2-.01,H/2),'wood_dark',cut=.6); Z=(.06,.44,.82,1.20,1.58,1.985); n_=0; SPINES=('SLEEP','LIGHT','DREAMS','VOICES','NIGHT 1 - 9','MOLD','ECHO','STATION','THE EAR','FEAR','LAMPS','REPORT 86','REPORT 87','CHILDREN','MEMORY'); [g.box((W-.02,D,.026),(0,0,z),'wood',cut=.5) for z in Z]; q=random.Random(12)
    for z in Z[:5]:
        x=-W/2+.05
        while x<W/2-.09:
            t=q.uniform(.022,.055); h=q.uniform(.21,.31)
            if q.random()<.08: x+=q.uniform(.05,.22); continue
            m=q.choice(('book_a','book_b','book_c','book_d','book_d','archive_carton')); lean=q.uniform(-.02,.02) if q.random()<.85 else .16; g.box((t,.22,h),(x+t/2,-.02,z+.014+h/2),m,rot=(0,lean,0)); zc=z+.014+h/2; up=lambda d:(x+t/2+d*math.sin(lean),-.1307,zc+d*math.cos(lean)); g.box((t*.80,.0008,h*.24),up(h*.20),('paper_old','ink','dial_face')[n_%3] if m!='ink' else 'paper_old',rot=(0,lean,0),skip='+y'); [g.box((t*.98,.0012,.0030),up(e),('brass','dial_face')[n_%2],rot=(0,lean,0),skip='+y') for e in(h*.38,-h*.36,-h*.40)[:1+(n_%3)//2]]
            if t>.033:   # the title runs up the spine
                S_=Sheet(g,(up(h*.20)[0],-.1313,up(h*.20)[2]),(math.sin(lean),0,math.cos(lean)),(-math.cos(lean),0,math.sin(lean)),h*.24,t*.8); S_.l=.0004; T_=SPINES[n_%len(SPINES)]; S_.type(T_,0,-t*.17,min(t*.36,h*.24*.9/(len(T_)*.80)),'ink' if n_%3!=1 else 'dial_face',mono=False,align='C',bold=.15,wob=0)
            if n_%5==0: g.box((t*.86,.20,.003),(x+t/2+h*.5*math.sin(lean),-.02,z+.014+h*math.cos(lean)*.5+h*.5+.0005),'paper_old',skip='-z') if lean<.05 else None
            n_+=1; x+=t+.003+abs(lean)*(.12 if abs(lean)<.05 else h*.95)
    for z,t in zip(Z[1:5],('REPORTS','THE MIND','PHYSICS','OLD LOGS')): holder(g,0,-D/2-.0005,z-.001,t,.10,.018,seed=int(z*9),m='brass')
    chips(g,(-W/2,-D/2,Z[5]+.013),(W/2,-D/2,Z[5]+.013),(0,-1,0),(0,0,1),7,.018,.002,'wood_pale',3); [chips(g,(s*W/2,-D/2,.05),(s*W/2,-D/2,H),(0,-1,0),(s,0,0),8,.016,.002,'wood_pale',5+s) for s in(-1,1)]
    s=Sheet(g,(.33,-.158,Z[2]+.055),(.98,-.2,0),(0,-.30,.95),.13,.10,None,3,.6); s.body('paper_yellow',2,2); s.hand('who moved\nthe red one?',-.055,.022,.0125,'ink_red'); [g.box((.20,.26,.012),(.38+.01*k,.0,H+.004+.012*k),('book_c','paper_old','book_a')[k],rot=(0,0,.15*k)) for k in range(3)]
    col('col_a',(W,D,H),(0,0,H/2)); done(g,'bookcase',9200,views=('front','face'),shots=[shot('spines',(.15,-.95,1.45),(.1,0,1.3))])
def cell():
    """The containment cell: a steel room with a thick window, like an altitude chamber. Front (window) -Y."""
    g=new(.7); W,D,H=3.6,3.2,2.75; ww,wh,wz=2.0,1.25,1.52; dx=-1.25; m='paint_sealed'
    us=spans(-W/2,W/2,.5,-ww/2+.35,ww/2+.35,dx-.42,dx+.42); vs=spans(0,H,.5,wz-wh/2,wz+wh/2,.12,2.05)
    inwin=lambda u,v:abs(u-.35)<ww/2 and abs(v-wz)<wh/2; indoor=lambda u,v:abs(u-dx)<.42 and .12<v<2.05
    g.plate(us,vs,lambda u,v:not inwin(u,v) and not indoor(u,v),lambda u,v,w:(u,-D/2+w,v),.16,m,'enamel','steel_worn')
    for s in(-1,1): g.box((.16,D-.32,H),(s*(W/2-.08),0,H/2),m,cut=.6); g.box((.01,D-.33,H-.1),(s*(W/2-.165),0,H/2),'enamel',cut=.6)
    g.box((W,.16,H),(0,D/2-.08,H/2),m,cut=.6); g.box((W-.33,.01,H-.1),(0,D/2-.165,H/2),'enamel',cut=.6); g.box((W,D,.12),(0,0,H+.06),m,cut=.8); g.box((W-.3,D-.3,.02),(0,0,.01),'steel_worn',cut=.6); g.box((W-.33,D-.33,.01),(0,0,H-.01),'enamel',cut=.6)
    for x in(-W/2,-.72,1.42,W/2): g.box((.12,.14,H+.1),(x,-D/2-.05,H/2),'steel_dark',b=.012,cut=.6)
    for s in(-1,1): [g.box((.14,.12,H+.1),(s*(W/2+.05),y,H/2),'steel_dark',b=.012,cut=.6) for y in(-.8,.2,1.2)]
    # window: heavy bolted frame, two panes
    F=.13; [g.box((ww+2*F,.10,F),(.35,-D/2-.03,wz+s*(wh/2+F/2)),'steel_worn',b=.012,cut=.5) for s in(-1,1)]; [g.box((F,.10,wh),(.35+s*(ww/2+F/2),-D/2-.03,wz),'steel_worn',b=.012,cut=.5) for s in(-1,1)]
    for i in range(12): [g.lathe([(.018,-.022),(.022,0)],(.35-ww/2+ww*i/11,-D/2-.08,wz+s*(wh/2+F/2)),'steel',6,'Y',cap=(1,0)) for s in(-1,1)]
    for i in range(6): [g.lathe([(.018,-.022),(.022,0)],(.35+s*(ww/2+F/2),-D/2-.08,wz-wh/2+.1+(wh-.2)*i/5),'steel',6,'Y',cap=(1,0)) for s in(-1,1)]
    g.box((ww,.02,wh),(.35,-D/2+.02,wz),'glass'); g.box((ww,.02,wh),(.35,-D/2+.12,wz),'glass')
    s=hung(g,.35,wz+wh/2+.27,-D/2-.0022,0,2.2,.2); s.head('ECHO  CELL 1',.12,0,-.045,'stripe_yellow_paint',.02); g.box((1.3,.004,.05),(.35,-D/2-.003,wz-wh/2-.2),'stripe_yellow_paint')
    # speaker below the window
    g.box((.24,.03,.16),(.35,-D/2-.02,wz-wh/2-.36),'steel_dark',b=.006); [g.box((.18,.004,.008),(.35,-D/2-.037,wz-wh/2-.41+.02*k),'plastic_black') for k in range(6)]
    # hatch with a wheel
    h=G(); h.box((.90,.12,1.99),(dx,-D/2-.05,1.085),m,b=.03,cut=.5); h.box((.70,.02,.75),(dx,-D/2-.115,1.55),m,b=.008); h.box((.70,.02,.75),(dx,-D/2-.115,.62),m,b=.008); [h.box((.16,.06,.05),(dx+.40,-D/2-.12,z),'steel_dark',b=.008) for z in(.35,1.09,1.83)]; [h.pipe([(dx-.47,-D/2-.06,z-.12),(dx-.47,-D/2-.06,z+.12)],.03,'steel_dark',8) for z in(.4,1.75)]; h.lathe([(.05,-.10),(.055,0)],(dx+.1,-D/2-.12,1.09),'steel_dark',12,'Y',cap=(1,0)); y_=-D/2-.1255
    [screw(h,(dx+a*.32,y_,c_+b*.33),(0,-1,0),.010,'steel_worn') for a in(-1,0,1) for b in(-1,1) for c_ in(1.55,.62)]; [chips(h,(dx+s*.45,-D/2-.11,.12),(dx+s*.45,-D/2-.11,2.05),(0,-1,0),(s,0,0),10,.024,.028,seed=8+s) for s in(-1,1)]; boxchips(h,(.70,.02,.75),(dx,-D/2-.115,.62),6,.022,.008,5); boxchips(h,(.70,.02,.75),(dx,-D/2-.115,1.55),5,.018,.008,9); streaks(h,dx-.3,dx+.3,1.17,y_-.0004,5,.20,.016,seed=9); s=hung(h,dx-.06,1.72,y_-.0002,0,.6,.3); s.type('1',-.18,-.07,.15,'stripe_yellow_paint',mono=False,align='C',bold=.16,wob=0); s=hung(h,dx+.10,1.77,y_-.0002); s.l=.0008; [s.type(t,-.10,.02-.034*i,.0165,'sticker_white_paint',mono=False,bold=.15,wob=0) for i,t in enumerate(('TURN THE WHEEL','LEFT TO CLOSE','TWO PEOPLE ONLY'))]; [blot(h,(dx+.1+.14*math.cos(a),y_-.0004,1.09+.2*math.sin(a)),(0,-1,0),r_,'bare_steel',10,int(a*9),.6) for a,r_ in((.2,.020),(1.2,.013),(3.4,.022))]; h.obj('hatch',(dx-.47,-D/2-.06,0))
    w=G(); c=(dx+.1,-D/2-.235,1.09); w.pipe([(c[0]+.17*math.cos(a),c[1],c[2]+.17*math.sin(a)) for a in[k*math.pi/12 for k in range(24)]],.016,'red_paint',7,closed=True); [w.pipe([(c[0],c[1]+.01,c[2]),(c[0]+.165*math.cos(a),c[1],c[2]+.165*math.sin(a))],.011,'red_paint',6) for a in(.5,2.6,4.7)]; w.lathe([(.034,-.02),(.034,.03)],c,'steel',12,'Y',cap=(1,1)); w.obj('wheel',c)
    # purge lever box to the right of the window
    bx=1.62; by=-D/2-.10; g.box((.24,.14,.62),(bx,by,1.18),'stripe_yellow_paint',b=.008); g.box((.18,.01,.09),(bx,by-.073,1.42),'plastic_black'); g.text('PURGE',.05,(bx,by-.0795,1.42),'enamel',depth=0,bold=.02); g.box((.05,.012,.34),(bx,by-.07,1.14),'plastic_black')
    l=G(); l.pipe([(bx,by-.06,1.28),(bx,by-.17,1.30)],.013,'steel',8); l.lathe([(.022,-.19),(.024,-.17),(.024,-.06),(.016,-.05)],(bx,by-.05,1.30),'red_paint',10,'Y',cap=(1,1)) if 0 else l.lathe([(.0,-.07),(.022,-.066),(.024,.066),(0,.07)],(bx,by-.19,1.30),'red_paint',10,'X'); l.obj('purge',(bx,by,1.28))
    [gauge(g,(-.62+.0,-D/2-.12+.02,z),.07) for z in()]; 
    for i,(x,z) in enumerate(((-.42,2.42),(-.16,2.42))): gauge(g,(x,-D/2-.005,z),.08); needle(f'needle_{i}',(x,-D/2-.005,z),.075,140)
    for (x,m2,r) in((-1.7,'red_paint',.045),(-1.55,'steel_worn',.03),(1.0,'steel_worn',.05),(1.25,'stripe_yellow_paint',.03)): g.pipe([(x,.4,H+.1),(x,.4,3.2),(x,D/2+.1,3.4)],r,m2,8)
    r=G(); r.lathe([(.05,0),(.05,.05),(.03,.075),(0,.08)],(dx,-D/2-.03,2.28),'lamp_red_glow',10); r.obj('lamp',(dx,-D/2-.03,2.28)); g.box((.14,.12,.03),(dx,-D/2-.03,2.265),'steel_dark')
    q=random.Random(6)
    for i in range(30):   # it grew in there too
        x=W/2-.2-q.random()**2*.9; y=D/2-.2-q.random()**2*.7; r_=.03+.05*q.random(); hh=.12+.35*q.random()*(1-abs(x-W/2)/1.2); g.pipe([(x,y,.02),(x+.03*q.random(),y,hh)],.007,'flesh_dark',4,cap=False); g.lathe([(0,r_*1.5),(r_*.8,r_),(r_,0),(r_*.6,-r_*.7),(0,-r_*.9)],(x,y,hh),'flesh_a' if i%2 else 'flesh_b',7)
    F_=-D/2; m2='steel_worn'
    # weld beads, runs under the bolts, chips on every edge people pass
    for x in(-W/2+.09,-.655,1.355,W/2-.09): cable(g,[(x+.004*math.sin(k*2.3),F_-.001,.1+k*.33) for k in range(9)],.0065,m,5,2)
    [drip(g,(.35-ww/2+ww*i/11,F_-.0012,wz-wh/2-F-.002),(0,-1,0),(.10,.22,.07,.16)[i%4],.016,seed=i) for i in range(12)]; [drip(g,(.35-ww/2+ww*i/11,F_-.0812,wz+wh/2+F/2-.02),(0,-1,0),.045,.010,seed=i+30) for i in range(12)]
    [chips(g,(.35-ww/2-F,F_-.08,z),(.35+ww/2+F,F_-.08,z),(0,-1,0),(0,0,-1),9,.020,.012,'bare_steel',int(z*9)) for z in(wz-wh/2-F,)]; [chips(g,(x+s*.06,F_-.12,.05),(x+s*.06,F_-.12,H),(0,-1,0),(s,0,0),8,.022,.012,seed=int(x*9)+s+20) for x in(-W/2,-.72,1.42,W/2) for s in(-1,1)]
    q=random.Random(17); [blot(g,(q.choice((q.uniform(-.6,1.3),q.uniform(-.6,1.3))),F_,q.uniform(.06,.42)),(0,-1,0),q.uniform(.02,.07),('rust_stain','rust_spot','steel_worn')[i%3],11,i,q.uniform(.5,1.2),.0009+.0001*i) for i in range(16)]; streaks(g,-.6,1.3,.75,F_-.0008,7,.35,.022,seed=3)
    card(g,.95,.36,F_-.0015,.52,.17,'DO NOT OPEN\nWHILE THE LAMP IS RED',None,'sticker_white_paint','ink_red',screws=1); card(g,-.03,.36,F_-.0015,.34,.10,'GLASS  2 x 40 MM\nINSPECTED  NOV 1987',.0165,'sticker_white_paint','ink',screws=1); card(g,.35,.36,F_-.0008,.24,.022,'SPEAK HERE',None,None,'sticker_white_paint')
    for i,t in enumerate(('PRESSURE','AIR')): card(g,(-.42,-.16)[i],2.312,F_-.0012,.13,.024,t,None,'sticker_white_paint','ink',seed=i); [screw(g,((-.42,-.16)[i]+a*.098,F_,2.42+b*.0),(0,-1,0),.007,m2) for a in(-1,1) for b in(0,)]
    # on the inner side of the glass: a palm with fingers that are too long, and breath
    s=hung(g,.86,1.47,F_+.0085,.12,.3,.4); s.l=.0004; s.fill([(.045*math.cos(k*.55)*(1+.12*math.sin(k*2)),.05*math.sin(k*.55)) for k in range(12)][:11],'print_light')
    for k,(u,v,L,a) in enumerate(((-.040,.045,.115,.20),(-.014,.052,.150,.05),(.013,.050,.142,-.06),(.038,.042,.112,-.20),(.050,-.005,.070,-.95))): c_,s_=math.sin(-a),math.cos(a); [s.fill([(u+c_*t0-s_*w0,v+s_*t0+c_*w0*0),(u+c_*t0+s_*w0,v+s_*t0),(u+c_*t1+s_*w0*.9,v+s_*t1),(u+c_*t1-s_*w0*.9,v+s_*t1)],'print_light') for t0,t1,w0 in((.004,L*.36,.0085),(L*.42,L*.68,.0078),(L*.73,L,.0070))]
    s=hung(g,.20,1.20,F_+.0085,-.04,.9,.2); s.l=.0004; s.hand('let me out  it is me  helen',-.42,.0,.046,'print_light')
    # pipes get flanges and tags; the hatch box gets a seal and a number
    for (x,mm,r) in((-1.7,'red_paint',.045),(-1.55,'steel_worn',.03),(1.0,'steel_worn',.05),(1.25,'stripe_yellow_paint',.03)): g.lathe([(r*1.9,H+.12),(r*1.9,H+.145),(r*1.1,H+.15)],(x,.4,0),'steel_dark',10,cap=(1,1)); g.lathe([(r*1.25,2.98),(r*1.25,3.04)],(x,.4,0),'steel_dark',10,cap=(1,1))
    [screw(g,(bx+a*.10,by-.07,z),(0,-1,0),.006,m2) for a in(-1,1) for z in(.90,1.465)]; boxchips(g,(.24,.14,.62),(bx,by,1.18),6,.014,.008,3); card(g,bx,.925,by-.0705,.17,.032,'BREAK THE SEAL FIRST',None,'sticker_white_paint','ink_red'); s=hung(g,bx,1.14,by-.0762,0,.05,.34); s.l=.0003; [s.rule(-.018,-.14+.028*k,.018,-.14+.028*k,.0012,'sticker_white_paint') for k in range(11)]; card(g,bx+.07,1.29,by-.0705,.07,.020,'SAFE',None,None,'ink'); card(g,bx+.07,.99,by-.0705,.07,.020,'BURN',None,None,'ink_red'); cable(g,[(bx-.03,by-.11,1.29),(bx-.075,by-.085,1.24),(bx-.08,by-.075,1.20)],.0015,'brass_bright',4,3); g.lathe([(.011,-.004),(.011,0)],(bx-.08,by-.075,1.19),'red_worn_paint',8,'Y',cap=(1,1))
    # tally marks scratched beside the hatch
    s=hung(g,-.655+.06,.0,F_,0,.1,.1) if 0 else hung(g,-.17,.62,F_-.0010,0,.4,.2); [s.ink([(-.15+.030*k+.012*j,.03-.004*(j%2)),(-.147+.030*k+.012*j,-.03+.003*(k%3))],.0022,'bare_steel') for k in range(0,8,2) for j in range(4)]; [s.ink([(-.158+.030*k,-.018),(-.105+.030*k,.016)],.0022,'bare_steel') for k in range(0,8,2)]
    marker('at_figure',(.35,-D/2+.62,.02)); marker('at_light',(.35,-.1,2.55)); marker('at_speaker',(.35,-D/2-.05,wz-wh/2-.36))
    for n_,s,a in(('w',(.16,D,H),(-W/2+.08,0,H/2)),('e',(.16,D,H),(W/2-.08,0,H/2)),('n',(W,.16,H),(0,D/2-.08,H/2)),('low',(W-.95,.22,.85),(.45,-D/2+.05,.425)),('pw',(.12,.24,H),(-.76,-D/2+.02,H/2)),('pe',(.62,.36,H),(1.6,-D/2-.02,H/2)),('hatch',(.95,.2,H),(dx,-D/2,H/2)),('sw',(.14,.2,H),(-W/2+.05,-D/2,H/2))): col('col_'+n_,s,a)
    done(g,'cell',14000,views=('front','face'),shots=[shot('window',(.55,-4.3,1.6),(.55,-1.6,1.5)),shot('hatch',(-.85,-4.0,1.6),(-1.1,-1.6,1.2))])
def sealed_door():
    g=new(.5); W,H=1.7,2.2; y=-.10; g.box((4.0,.10,.12),(.95,y-.06,H+.22),'steel_dark',b=.01,cut=.8); g.box((.10,.12,.10),(-1.0,y-.05,H+.22),'steel_dark')
    l=G(); y1=y-.12; l.box((W+.16,.14,H+.08),(0,y1,H/2+.05),'paint_sealed',b=.02,cut=.45); [l.box((W-.1,.03,.10),(0,y1-.08,z),'steel_worn',b=.01,cut=.5) for z in(.42,1.12,1.86)]; [l.box((.08,.03,H-.2),(s*(W/2-.10),y1-.08,H/2+.05),'steel_worn',b=.01,cut=.5) for s in(-1,1)]
    for i in range(8): [l.lathe([(.014,-.018),(.018,0)],(s*(W/2-.10),y1-.095,.2+.26*i),'steel',6,'Y',cap=(1,0)) for s in(-1,1)]
    l.box((.46,.02,.18),(0,y1-.075,1.60),'glass'); [l.box((.54,.04,.04),(0,y1-.08,1.60+s*.11),'steel_dark') for s in(-1,1)]; l.box((.46,.01,.18),(0,y1-.071,1.60),'plastic_black'); l.box((.30,.03,.05),(0,y1-.09,1.12),'plastic_black'); s=hung(l,0,.77,y1-.0705,0,.6,.5); s.type('1',0,-.17,.36,'stripe_yellow_paint',mono=False,align='C',bold=.16,wob=0); [l.lathe([(.06,-.02),(.06,.02)],(s*.6,y-.06,H+.17),'steel',12,'Y',cap=(1,1)) for s in(-1,1)]; [l.box((.06,.02,.16),(s*.6,y1-.03,H+.10),'steel_dark') for s in(-1,1)]; y2=y1-.0712
    card(l,0,1.785,y2,.62,.058,'AUTHORISED STAFF ONLY',None,'sticker_white_paint','ink_red',screws=1); card(l,-.44,.30,y2,.30,.075,'DOOR STAYS SHUT\nWHEN IT IS QUIET',None,'sticker_white_paint','ink',screws=1); s=hung(l,.42,1.44,y2-.0010,.05,.15,.21,corner(.15,.21,1,-1,.05,.02),4,.5); s.body(); s.head('CLOSED',.0165,0,.072,'ink_red',.013); s.type('BY ORDER OF DR A. VORNE\n18 NOVEMBER 1987',-.066,.048,.0046,gap=2); s.hand('IT KNOWS\nOUR NAMES',-.060,-.005,.0170,'ink_red',gap=1.7); [tape(l,(.42+a*.062,y2-.0022,1.44+.10),(1,0,.2*a),(-.2*a,0,1),.05,.018) for a in(-1,1)]
    [chips(l,(s_*(W+.16)/2,y1-.07,.03),(s_*(W+.16)/2,y1-.07,H+.08),(0,-1,0),(s_,0,0),11,.026,.018,seed=4+s_) for s_ in(-1,1)]; chips(l,(-W/2,y1-.07,.012),(W/2,y1-.07,.012),(0,-1,0),(0,0,-1),10,.030,.018,'rust_spot',3); streaks(l,-.7,.7,.36,y2,9,.20,.020,seed=5); streaks(l,-.7,.7,1.06,y2,6,.22,.016,seed=6); [drip(l,(s_*(W/2-.10),y1-.0956,.19+.26*i),(0,-1,0),.09,.012,seed=i+9*s_) for i in range(1,8,2) for s_ in(-1,1)]
    for k in range(5): l.quad((.18+.05*k,y2-.0006,.98-.01*k),(.183+.05*k,y2-.0006,.98-.01*k),(.24+.05*k,y2-.0006,.62-.015*k),(.234+.05*k,y2-.0006,.62-.015*k),'bare_steel')
    l.obj('leaf',(0,y1,0))
    px=-1.28; g.box((.22,.06,.34),(px,y-.03,1.30),'cab_grey',b=.008); g.box((.16,.004,.05),(px,y-.062,1.43),'plastic_black'); s=hung(g,px,1.43,y-.0641,0,.2,.05); s.type('KEY',0,-.013,.027,'enamel',mono=False,align='C',bold=.16,wob=0); [screw(g,(px+a*.097,y-.060,1.30+b*.155),(0,-1,0),.0055,'steel_worn') for a in(-1,1) for b in(-1,1)]; boxchips(g,(.22,.06,.34),(px,y-.03,1.30),5,.012,.008,2); card(g,px,1.185,y-.0605,.17,.036,'TURN ONCE.\nSTAND BACK.',None,'sticker_white_paint','ink'); [g.box((.050,.016,.022),(px,y-.010,z),'steel_worn',b=.003) for z in(1.62,2.1,2.5)]; g.lathe([(.034,-.004),(.034,0)],(px,y-.06,1.27),'steel_worn',14,'Y',cap=(1,0)); [blot(g,(px+.03*math.cos(a),y-.0606,1.27+.03*math.sin(a)),(0,-1,0),.010,'bare_steel',7,int(a*7),.5) for a in(.5,2,3.6)]; g.lathe([(.026,-.012),(.026,0)],(px,y-.06,1.27),'brass',12,'Y',cap=(1,0)); g.box((.005,.004,.024),(px,y-.073,1.27),'ink'); g.pipe([(px,y-.03,1.47),(px,y-.03,2.6)],.013,'steel_worn',6)
    r=G(); r.lathe([(0,-.018),(.012,-.014),(.014,0)],(px,y-.06,1.36),'lamp_red_glow',9,'Y'); r.obj('lamp',(px,y-.06,1.36)); marker('at_key',(px,y-.075,1.27)); col('col_leaf',(W+.16,.2,H),(0,y1,H/2)); done(g,'sealed_door',6500,views=('front','face'),shots=[shot('sign',(.2,-1.5,1.6),(.1,-.2,1.5)),shot('keybox',(-1.1,-.75,1.4),(-1.28,-.1,1.3))])
def lab_door():
    g=new(.4); W,H=1.02,2.08; l=G(); t=.045; zz=1.55; hw,hh=.15,.24
    us=spans(-W/2,W/2,.4,-hw,hw); vs=spans(.01,H,.45,zz-hh,zz+hh); l.plate(us,vs,lambda u,v:not(abs(u)<hw and abs(v-zz)<hh),lambda u,v,w:(u,-t/2+w,v),t,'paint_door','paint_door','paint_door'); l.box((2*hw,.006,2*hh),(0,0,zz),'glass'); [l.wire((-hw,.0,zz-hh+.08*k),(hw,.0,zz-hh+.08*k),.0012) for k in range(1,6)]; [l.wire((-hw+.075*k,.001,zz-hh),(-hw+.075*k,.001,zz+hh),.0012) for k in range(1,4)]
    for s in(-1,1): [l.box((2*hw+.05,.012,.03),(0,s*(t/2+.002),zz+q*(hh+.01)),'steel_worn') for q in(-1,1)]; [l.box((.03,.012,2*hh),(q*(hw+.01),s*(t/2+.002),zz),'steel_worn') for q in(-1,1)]; l.box((W-.08,.004,.26),(0,s*(t/2+.002),.17),'steel_worn',cut=.5); l.box((.07,.006,.24),(W/2-.09,s*(t/2+.003),1.06),'steel_worn',b=.002); l.pipe([(W/2-.09,s*(t/2),1.08),(W/2-.09,s*(t/2+.055),1.08),(W/2-.21,s*(t/2+.055),1.075)],.010,'steel',7)
    [l.pipe([(-W/2,-t/2-.006,z-.05),(-W/2,-t/2-.006,z+.05)],.012,'steel_worn',6) for z in(.25,1.05,1.85)]
    for s in(-1,1):   # both faces: screws, scuffs, worn edge at the handle, words on the push plate, a closer arm plate
        n=(0,s,0); Y=lambda e:s*(t/2+e); [screw(l,(W/2-.09+a*.024,Y(.0052),1.06+b*.108),n,.0032,'steel') for a in(-1,1) for b in(-1,1)]; [screw(l,(a*(W/2-.07),Y(.004),.17+b*.11),n,.0036,'steel') for a in(-1,0,1) for b in(-1,1)]; [screw(l,(a*(hw+.012),Y(.008),zz+b*(hh+.01)),n,.0034,'steel') for a in(-1,1) for b in(-1,1)]
        S_=Sheet(l,(W/2-.09,Y(.0062),1.145),(-s,0,0),(0,0,1),.07,.05); S_.l=.0004; S_.type('PUSH',0,0,.0125,'ink',mono=False,align='C',bold=.15,wob=0); l.lathe([(.013,.004),(.013,.012),(.010,.014)] if s>0 else [(.010,-.014),(.013,-.012),(.013,-.004)],(W/2-.09,s*t/2,.985),'brass',9,'Y',cap=(1,1)); l.box((.003,.002,.013),(W/2-.09,Y(.0148),.982),'black_crackle')
        [chips(l,(a*W/2,s*t/2,.35),(a*W/2,s*t/2,1.9),n,(a,0,0),7 if a>0 else 4,.016,.002,('wood_pale','bare_steel')[a<0],3+s+a) for a in(-1,1)]; q=random.Random(5+s)
        for k in range(7): x=q.uniform(-.40,.30); z=q.choice((.36,.74,.80,.84))+q.uniform(-.03,.03); L=q.uniform(.06,.22); l.quad(*[(x_,Y(.0007),z_) for x_,z_ in((x,z),(x+L,z+q.uniform(-.01,.01)),(x+L*.9,z+.008),(x+.01,z+.005))][::(1 if s<0 else -1)],('bare_steel','ink_shoe','print_mid')[k%3])
        [drip(l,(x,Y(.0072),.285),n,.05,.010,seed=int(x*30)) for x in(-.3,.12)]
    [l.lathe([(.007,z-.062),(.007,z+.062)],(-W/2,-t/2-.006,0),'steel_worn',6,cap=(1,1)) for z in(.25,1.05,1.85)]; l.obj('leaf',(-W/2,0,0)); done(G(),'lab_door',2200,views=('front','back'),shots=[shot('push',(.55,-.75,1.25),(.35,0,1.1))])
def lift_doors():
    g=new(.4)
    for s,n in((-1,'door_l'),(1,'door_r')):
        l=G(); W=.96; l.box((W,.04,2.13),(s*W/2,0,1.075),'steel_worn',b=.004,cut=.45); [l.box((W-.14,.006,.012),(s*W/2,q*.022,.3+.3*k),'steel_dark') for k in range(6) for q in(-1,1)]; l.box((.03,.05,2.1),(s*.015,0,1.06),'rubber'); q_=random.Random(3 if s<0 else 8)
        for q in(-1,1):
            nn=(0,q,0); Y=q*.0206
            for k in range(9): x=s*q_.uniform(.12,.85); z=q_.choice((.42,.82,.90,1.02))+q_.uniform(-.03,.03); L=q_.uniform(.08,.30)*s; l.quad(*[(a,Y,b) for a,b in((x-L/2,z),(x+L/2,z+q_.uniform(-.012,.012)),(x+L/2*.9,z+.007),(x-L/2,z+.004))][::(1 if (s*q)<0 else -1)],('bare_steel','ink_shoe','bare_steel')[k%3])
            card_=Sheet(l,(s*.34,Y+q*.0004,1.65),(-q,0,0),(0,0,1),.24,.10,None,4,.6); card_.body('sticker_white_paint',2,1); [card_.type(t,0,.014-.034*i,.0165,'ink_red' if i==0 else 'ink',mono=False,align='C',bold=.15,wob=0) for i,t in enumerate(('KEEP HANDS CLEAR','DOORS CLOSE FAST'))] if q<0 or 1 else None
            chips(l,(s*.032,q*.02,.1),(s*.032,q*.02,2.05),nn,(-s,0,0),7,.014,.004,'rust_spot',5+q); [drip(l,(s*x,Y,z),nn,.12,.012,seed=int(x*77)) for x,z in((.25,.29),(.6,.59),(.45,.29),(.8,1.19))]
        l.obj(n,(0,0,0))
    done(G(),'lab_lift_doors',2700,views=('front','face'))
def tube_lamp():
    g=new(.3); L=1.24; g.box((.16,L,.055),(0,0,-.03),'enamel',b=.008,cut=.5); [g.box((.20,L,.006),(s*.075,0,-.075),'enamel',rot=(0,s*.55,0),cut=.5) for s in(-1,1)]; [g.box((.12,.03,.045),(0,s*(L/2-.02),-.08),'enamel') for s in(-1,1)]; t=G(); [t.lathe([(.013,-L/2+.03),(.013,L/2-.03)],(s*.032,0,-.085),'tube_glow',8,'Y') for s in(-1,1)]; t.obj('tube')
    for s in(-1,1): [g.box((.022,.014,.034),(a*.032,s*(L/2-.034),-.083),'sticker_white_paint',b=.002) for a in(-1,1)]; [g.lathe([(.0136,-.012),(.0136,.012)],(a*.032,s*(L/2-.052),-.085),'chrome_bright',8,'Y') for a in(-1,1)]; [screw(g,(a*.055,s*(L/2-.10),-.0575),(0,0,-1),.004,'steel') for a in(-1,1)]
    g.lathe([(.0095,-.060),(.0105,-.058),(.0105,-.075),(.008,-.078)][::-1],(0,.30,-.02),'cream',9,cap=(1,1)); [g.lathe([(.006,-.012),(.006,0)],(0,s*.42,0),'steel_worn',6,cap=(1,1)) for s in(-1,1)]; q=random.Random(5); [blot(g,(s_*.100,q.uniform(-.55,.55),-.0925),(s_*-.52,0,-.85),q.uniform(.004,.010),'ink_shoe',7,i,.7,.0030) for i,s_ in enumerate((-1,1,-1,1,1,-1))]
    aged(lambda p,nn,su,c: lerp(c,(c[0]*.55,c[1]*.42,c[2]*.24),max(0,min(.7,(abs(p.y)-.50)*6*(.6+nz(p.x*20,p.y*9))))) if su==8 and abs(p.y)>.5 else None); marker('at_light',(0,0,-.2)); done(g,'tube_lamp',1300,ground=False,views=('low','front'))
def red_lamp():
    g=new(.2); g.box((.16,.05,.22),(0,-.025,0),'cab_grey',b=.01); g.lathe([(.062,-.03),(.068,0)],(0,-.05,.0),'steel_dark',12,'Y',cap=(1,0)); b=G(); b.lathe([(0,-.085),(.03,-.078),(.048,-.05),(.05,-.0)],(0,-.075,0),'lamp_red_glow',12,'Y'); b.obj('bulb'); [g.pipe([(.062*math.cos(a),-.075,.062*math.sin(a)),(.055*math.cos(a),-.14,.055*math.sin(a)),(0,-.172,0)],.005,'steel',5) for a in[k*math.pi/3 for k in range(6)]]; g.lathe([(.06,-.115),(.064,-.115),(.064,-.107),(.06,-.107)],(0,0,0),'steel',12,'Y'); [screw(g,(a*.066,-.050,b*.096),(0,-1,0),.0052,'steel') for a in(-1,1) for b in(-1,1)]; boxchips(g,(.16,.05,.22),(0,-.025,0),4,.010,.010,4); card(g,0,-.086,-.0505,.112,.020,'KEEP OUT WHEN LIT',None,'sticker_white_paint','ink_red'); g.lathe([(.013,.108),(.013,.130),(.009,.134)],(0,-.025,0),'steel_worn',8,cap=(1,1)); cable(g,[(0,-.025,.13),(0,-.020,.17),(.0,-.004,.20)],.005,'rubber',6,3); g.lathe([(.0555,-.100),(.0585,-.100),(.0585,-.093),(.0555,-.093)],(0,0,0),'steel',12,'Y'); [drip(g,(x,-.0508,-.045),(0,-1,0),.05,.008,seed=int(x*99)) for x in(-.05,.055)]; marker('at_light',(0,-.25,0)); done(g,'red_lamp',1300,ground=False,views=('front','face'))
def lantern():
    g=new(.2); g.lathe([(.075,0),(.085,.01),(.085,.05),(.05,.075),(.035,.085)],(0,0,0),'red_paint',14,cap=(1,0)); g.lathe([(.040,.09),(.058,.14),(.058,.18),(.036,.235)],(0,0,0),'glass',14); g.lathe([(.038,.235),(.052,.245),(.03,.29),(.022,.30)],(0,0,0),'red_paint',12,cap=(0,1)); f=G(); f.lathe([(.0,.10),(.012,.115),(.010,.145),(.0,.185)],(0,0,0),'lamp_amber_glow',8); f.obj('flame')
    [cable(g,[(s*.075,0,.03),(s*.085,0,.12),(s*.07,0,.25),(s*.035,0,.275)],.006,'steel_worn',6,3) for s in(-1,1)]; cable(g,[(-.085,0,.20),(-.086,0,.27),(-.062,0,.345),(0,0,.385),(.062,0,.345),(.086,0,.27),(.085,0,.20)],.0033,'steel',5,3); g.lathe([(.0855,.030),(.0875,.032),(.0875,.037),(.0855,.039)],(0,0,0),'red_paint',16); g.lathe([(.034,.084),(.040,.088),(.040,.094),(.034,.098)],(0,0,0),'brass',14); g.lathe([(.013,.092),(.013,.104),(.009,.106)],(0,0,0),'brass',10,cap=(0,1)); g.pipe([(.03,0,.090),(.072,0,.086)],.0028,'brass',6); g.lathe([(.011,-.003),(.011,.003)],(.074,0,.086),'brass',10,'X',cap=(1,1)); g.lathe([(.015,.050),(.015,.066),(.012,.069)],(-.048,-.030,0),'brass',10,cap=(1,1)); [g.pipe([(.062*math.cos(a),.062*math.sin(a),z) for a in[k*math.pi/8 for k in range(16)]],.0016,'steel_worn',4,closed=True) for z in(.130,.185)]; [g.pipe([(.036*math.cos(a),.036*math.sin(a),.095),(.062*math.cos(a),.062*math.sin(a),.130),(.062*math.cos(a),.062*math.sin(a),.185),(.040*math.cos(a),.040*math.sin(a),.238)],.0014,'steel_worn',4,cap=False) for a in(.785,2.356,3.927,5.498)]; [g.box((.008,.002,.010),(.041*math.cos(a),.041*math.sin(a),.262),'black_crackle',rot=(0,0,a+1.571)) for a in[k*math.pi/4 for k in range(8)]]
    q=random.Random(4); [blot(g,(.0865*math.cos(a),.0865*math.sin(a),z),(math.cos(a),math.sin(a),0),q.uniform(.004,.009),('bare_steel','rust_spot')[i%2],7,i,.7,.0014) for i,(a,z) in enumerate([(q.uniform(-3,.2),q.choice((.013,.045,.034))) for _ in range(9)])]; label(g,0,0,.022,.0862,.055,.012,('ASHMOOR STATION',),.0055,'brass',-.0,2,.4,nu=5); [blot(g,(.0445*math.cos(a),.0445*math.sin(a),.222),(math.cos(a),math.sin(a),.3),.012,'ink_stain',9,int(a*5),.8,.0005) for a in(-1.2,-2.2,.6)]; marker('at_light',(0,0,.16)); marker('at_grip',(0,0,.385)); done(g,'lantern',2400)
def desk_lamp():
    g=new(.2); g.lathe([(.085,0),(.09,.012),(.06,.03),(.015,.035)],(0,0,0),'cab_green',14,cap=(1,1)); cable(g,[(0,0,.03),(.018,.018,.13),(.022,.020,.24),(-.005,-.010,.37),(-.05,-.10,.42)],.007,'brass',8,4); g.lathe([(.025,.075),(.05,.06),(.085,-.03),(.082,-.03),(.045,.05)],(-.055,-.13,.38),'cab_green',14); b=G(); b.lathe([(0,-.022),(.022,-.01),(.022,.015),(.01,.04)],(-.055,-.13,.375),'lamp_amber_glow',9); b.obj('bulb'); g.lathe([(.020,.034),(.020,.042),(.010,.046)],(0,0,0),'brass',10,cap=(0,1)); g.lathe([(.011,-.012),(.011,.012)],(-.05,-.10,.42),'brass',9,'X',cap=(1,1)); [g.lathe([(.007,-.006),(.007,.004)],(-.05+s*.016,-.10,.42),'brass_bright',7,'X',cap=(1,1)) for s in(-1,1)]; g.lathe([(.007,.030),(.0065,.040),(0,.041)],(.045,-.030,-.010),'cream',9); g.lathe([(.0835,-.0315),(.0862,-.030),(.0862,-.026),(.084,-.024)],(-.055,-.13,.38),'brass',16); g.lathe([(.024,.074),(.018,.082),(0,.084)],(-.055,-.13,.38),'cab_green',12); [g.box((.012,.002,.004),(-.055+.040*math.cos(a),-.13+.040*math.sin(a),.4465),'black_crackle',rot=(0,.9,a)) for a in[k*math.pi/4 for k in range(8)]] if 0 else None
    cable(g,[(0,.075,.012),(.02,.105,.004),(.07,.115,.004),(.11,.08,.004)],.0030,'rubber',6,4); q=random.Random(6); [blot(g,(.0885*math.cos(a),.0885*math.sin(a),.007),(math.cos(a),math.sin(a),0),.007,'bare_steel',7,i,.6,.0010) for i,a in enumerate((-1.2,-2.4,.3,-.4))]; [blot(g,(-.055+.0845*math.cos(a),-.13+.0845*math.sin(a),.358),(math.cos(a),math.sin(a),.4),.008,'bare_steel',7,i,.7,.0012) for i,a in enumerate((-1.0,-2.0,2.6))]; marker('at_light',(-.055,-.13,.33)); done(g,'desk_lamp',1600)
def logbook():
    """Night log lying open: cloth boards, sewn pages, a pen, entries that get shorter."""
    g=new(.12,dust=.12,low=0); g.box((.30,.22,.004),(0,0,.002),'book_d',b=.001,cut=.1); [g.box((.012,.222,.0052),(s*.143,0,.0026),'leather') for s in(-1,1)]
    for s in(-1,1):   # two swollen halves of paper
        rows=[]
        for i in range(8): t=i/7; x=s*(.002+.140*t); z=.006+.0215*(1-(1-min(1,t*3.2))**2)*(1-.32*t**2); rows.append([(x,y,z) for y in(-.103,.103)])
        g.strip(rows if s<0 else rows[::-1],'paper_old',True) if 0 else g.strip([r[::1] for r in (rows[::-1] if s<0 else rows)],'paper_old',True); e=rows[-1]; Q=[(e[0][0],-.103,.004),(e[0][0],.103,.004),e[1],e[0]]; g.add(Q if s>0 else Q[::-1],[(0,1,2,3)],'paper_dark')
        for y in(-1,1): P=[r[0 if y<0 else 1] for r in rows]; [g.add(([(a[0],a[1],.004),(b[0],b[1],.004),b,a])[::(1 if (s*y)<0 else -1)],[(0,1,2,3)],'paper_dark') for a,b in zip(P,P[1:])]
    H_=lambda x:.006+.0215*(1-(1-min(1,(abs(x)-.002)/.140*3.2))**2)*(1-.32*((abs(x)-.002)/.140)**2)
    L=flat(g,-.072,0,0,0,.134,.200,lambda u,v:H_(u-.072)+.0006,3,.35); R=flat(g,.072,0,0,0,.134,.200,lambda u,v:H_(u+.072)+.0006,5,.35)
    for S_ in(L,R): S_.body('paper_white',8,2); S_.l=.0006; [S_.rule(-.060,.066-.0128*k,.060,.066-.0128*k,.0003,'ink_line') for k in range(13)]; S_.ink([(-.040,.090),(-.040,-.094)],.0004,'ink_red')
    L.type('NIGHT LOG',-.060,.080,.0066,bold=.15); L.type('NOV 1987',.022,.080,.0050)
    for k,(a,b) in enumerate((('22:00','all asleep'),('23:10','lamp 4 is out'),('23:40','new bulb'),('00:30','8 chairs'),('01:15','8 chairs'),('01:50','a voice, room 2'),('02:05','room 2 is empty'),('02:20','7 chairs'),('02:40','who took it?'),('02:55','oakes says: count'),('03:00','again. 7.'))): L.hand(a,-.0610,.0695-.0128*k,.0060,'ink_blue'); L.hand(b,-.036,.0695-.0128*k,.0066,'ink_blue')
    for k,(a,b) in enumerate((('03:05','it sat down'),('03:08','it has my coat'),('03:12','it has my voice'),('03:20',''))): R.hand(a,-.0610,.0695-.0128*k,.0060,'ink_blue'); R.hand(b,-.036,.0695-.0128*k,.0074,'ink_blue')
    R.hand('do not',-.050,-.002,.0170,'ink_red',rot=-.10); R.hand('answer it',-.045,-.031,.0170,'ink_red',rot=-.10); R.ring(.028,-.068,.026,.0022); g.pipe([(.030,-.098,.0315),(.118,-.055,.0300)],.0036,'bakelite_plastic',7); g.pipe([(.030,-.098,.0315),(.0225,-.1017,.0305)],.0032,'brass',7,r2=.0006); g.pipe([(.088,-.071,.0350),(.114,-.0585,.0342)],.0010,'brass',4); g.box((.008,.07,.0006),(.006,-.120,.0020),'card_red',rot=(0,0,.12)); done(g,'logbook',3600,views=('front','desk'))
def key_board():
    g=new(.15,low=0); g.box((.42,.016,.30),(0,-.008,0),'wood',b=.003,cut=.15); [g.box((.42,.006,.012),(0,-.018,s*.144),'wood',b=.002) for s in(-1,1)]; [g.box((.012,.006,.276),(s*.204,-.018,0),'wood',b=.002) for s in(-1,1)]; [screw(g,(a*.19,-.016,b*.12),(0,-1,0),.0045,'brass') for a in(-1,1) for b in(-1,1)]
    L=('LAB','STORE','ROOF','CONTAINMENT'); s=hung(g,0,.121,-.0162,0,.2,.03); s.type('KEYS   SIGN THE BOOK',0,-.006,.0095,'sticker_white_paint',mono=False,align='C',wob=0,bold=.15)
    for k in range(4):
        x=-.15+.10*k; g.lathe([(.007,-.0185),(.007,-.016)],(x,0,.03),'brass',9,'Y',cap=(1,0)); g.pipe([(x,-.017,.03),(x,-.034,.029),(x,-.044,.032),(x,-.049,.041)],.0022,'brass',6)
        [g.box((.094,.003,.0016),(x,-.0172,.085+a*.0125),'brass') for a in(-1,1)]; [g.box((.0016,.003,.0266),(x+a*.0465,-.0172,.085),'brass') for a in(-1,1)]; c=hung(g,x,.085,-.0168,0,.091,.024,old=.7,seed=k); c.body('paper_white',3,1); c.type(L[k],0,-.0042,.0084 if k<3 else .0080,'ink',mono=False,align='C',wob=.05,bold=.16,wide=.80 if k<3 else .72)
        if k in(0,1):   # small keys on rings with a paper tag
            y=-.046; g.pipe([(x+.012*math.cos(a),y,.020+.012*math.sin(a)) for a in[j*math.pi/6 for j in range(12)]],.0011,'steel_worn',4,closed=True); g.lathe([(.004,-.001),(.0105,-.001),(.0105,.001),(.004,.001),(.004,-.001)],(x,y,-.001),'steel_worn',12,'Y'); g.box((.0052,.002,.040),(x,y,-.030),'steel_worn'); [g.box((.004,.002,.0045),(x+.0045,y,-.034-.006*i),'steel_worn') for i in range(3)]
        if k==3: [blot(g,(x+q_,-.0162,z_),(0,-1,0),r_,'sticker_white_paint' if 0 else 'wood_pale',8,i) for i,(q_,z_,r_) in enumerate(((.004,.004,.007),(-.006,-.012,.005)))]   # the varnish is worn off where this key hung
    marker('at_key',(.15,-.046,.018)); done(g,'key_board',2000,wall=True,views=('front','face'),shots=[shot('text',(.12,-.30,.12),(.09,0,.06))])
def key():
    """An old lever-lock key with a small red fibre tag on a split ring."""
    g=new(.1,dust=0,low=0); m='brass'; g.pipe([(.0145*math.cos(a)*1.15,0,.0145*math.sin(a)*.95) for a in[j*math.pi/9 for j in range(18)]],.0032,m,7,closed=True); g.lathe([(.0036,-.0165),(.0058,-.0175),(.0058,-.0195),(.0040,-.0205),(.0052,-.0225),(.0052,-.0245),(.0036,-.0255),(.0036,-.070),(.0028,-.072)][::-1],(0,0,0),m,10,cap=(1,0))
    for z,h,w in((-.0665,.0045,.013),(-.0585,.0080,.010),(-.0505,.0045,.013)): g.box((w,.0026,h),(w/2+.002,0,z),m,b=.0004)
    g.box((.0045,.0026,.021),(.0045,0,-.0585),m); g.pipe([(-.016+.009*math.cos(a),.0048*math.sin(a),-.0060+.009*math.sin(a)) for a in[j*math.pi/6 for j in range(12)]],.0009,'steel_worn',5,closed=True)
    a=.42; T=hung(g,-.0264,-.0251,-.0040,-a,.0165,.034,old=0); H=[(-.0082,-.015),(-.0062,-.017),(.0062,-.017),(.0082,-.015),(.0082,.012),(.0045,.017),(-.0045,.017),(-.0082,.012)]; f=[T.P(u,v,0) for u,v in H]; k=[T.P(u,v,-.0014) for u,v in H]; n=len(H); g.add(f+k,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)],'red_paint'); T.ink([(.0021*math.cos(j*math.pi/4),.0128+.0021*math.sin(j*math.pi/4)) for j in range(9)],.0010,'brass'); T.type('CELL',0,.0030,.0040,'sticker_white_paint',align='C',wob=0,bold=.17); T.type('1',0,-.0085,.0085,'sticker_white_paint',align='C',wob=0,bold=.15); done(g,'key_vorne',1100,ground=False,views=('front','face'))
def wall_map():
    """Framed floor plan under old varnish: rooms, doors, a red pin for the visitor."""
    import json; g=new(.15,low=0); P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'plan.json'))); W,H=1.3,1.46; F=.032
    g.box((W-.01,.008,H-.01),(0,-.004,0),'wood_dark'); [g.box((W,.024,F),(0,-.012,s*(H/2-F/2)),'wood_dark',b=.005) for s in(-1,1)]; [g.box((F,.024,H-2*F),(s*(W/2-F/2),-.012,0),'wood_dark',b=.005) for s in(-1,1)]; [screw(g,(a*(W/2-F/2),-.024,b*(H/2-F/2)),(0,-1,0),.007,'brass') for a in(-1,1) for b in(-1,1)]
    S=hung(g,0,0,-.0092,0,W-2*F+.006,H-2*F+.006,seed=2,old=.55); S.body('paper_old',10,12); s=.0235; ox,oz=0,-22.0; f=lambda x,z:((x-ox)*s,-(z-oz)*s-.05); hw,hh=W/2-F,H/2-F
    N={'night':('NIGHT DESK',),'power':('POWER',),'prep':('PREPARATION',),'sleep':('SLEEP','LABORATORY'),'office':('DIRECTOR','DR A. VORNE'),'store':('COLD','STORE'),'contain':('CONTAINMENT',)}
    for r in P['rooms']:
        (a,b),(c,d)=f(r['x0'],r['z1']),f(r['x1'],r['z0']); fill={'power':'paper_yellow','contain':'card_red','sleep':'paper_blue','prep':'paper_green','store':'paper_pink','office':'paper_white','night':'paper_white'}.get(r['id'],'paper_white'); S.rect(a,b,c,d,fill,.0004); S.frame(a,b,c,d,.0052,'ink')
        if r['id']=='contain': [S.ink([(a+.012,b+.02+.05*k),(a+.05,b+.058+.05*k)],.004,'paper_pink',.0008) for k in range(6)]; [S.ink([(c-.05,b+.02+.05*k),(c-.012,b+.058+.05*k)],.004,'paper_pink',.0008) for k in range(6)]
        if r['id'] in N:
            L=N[r['id']]; sz=.0165 if r['id'] not in('power','night','office') else .0125
            for i,t in enumerate(L): S.l=.0012; S.type(t,(a+c)/2,(b+d)/2+(len(L)-1)*sz*.8-i*sz*1.6-sz/2,sz if t!='DR A. VORNE' else .0098,'ink' if r['id']!='contain' else 'paper_white',mono=False,align='C',wob=0,bold=.15,wide=.78 if r['id']!='power' else .72); S.l=.0004
    S.l=.0009
    for d in P['doors']:
        x,z=f(d['x'],d['z']); w=d['w']*s/2; (S.rect(x-w,z-.0042,x+w,z+.0042,'paper_white') if d['axis']=='x' else S.rect(x-.0042,z-w,x+.0042,z+w,'paper_white'))
        if d['kind']=='leaf': S.l=.0012; k=[(w*2*math.cos(t),w*2*math.sin(t)) for t in(0,.5,1.,1.4)]; S.ink([(x-w+a,z+b) for a,b in k]+[(x-w,z)] if d['axis']=='x' else [(x+b,z-w+a) for a,b in k]+[(x,z-w)],.0012,'ink_soft'); S.l=.0009
    for w in P['windows']: x,z=f(w['x'],w['z']); S.rect(x-.0012,z-w['w']*s/2,x+.0012,z+w['w']*s/2,'paper_blue')
    S.l=.0012
    S.head('LEVEL 1   LABORATORIES',.050,0,hh-.062,'ink',.012,res=2); S.type('ASHMOOR STATION    SAFETY PLAN 3    REVISED MAY 1986',0,hh-.118,.0125,'ink_soft',align='C'); S.rule(-hw+.05,hh-.135,hw-.05,hh-.135,.0016)
    x,z=f(0,1.4); S.type('LIFT',x,z-.006,.0125,mono=False,align='C',bold=.15,wob=0); x,z=f(0,-45.5); S.type('SERVICE\nLIFT',x,z+.004,.0085,mono=False,align='C',bold=.15,wob=0,wide=.7)
    y0=-hh+.10; S.type('YELLOW  POWER',-hw+.075,y0+.10,.012); S.type('BLUE    SLEEP LABORATORY',-hw+.075,y0+.075,.012); S.type('RED     CONTAINMENT',-hw+.075,y0+.05,.012); S.type('GREEN   PREPARATION',-hw+.075,y0+.025,.012); [S.rect(-hw+.040,y0+.0985-.025*i,-hw+.064,y0+.1135-.025*i,m) for i,m in enumerate(('paper_yellow','paper_blue','card_red','paper_green'))]; S.type('IN CASE OF ALARM WALK TO THE LIFT. DO NOT RUN.\nDO NOT SPEAK.',-hw+.040,y0-.035,.0125,'ink_red')
    [S.ink([(hw-.12,y0+a),(hw-.12,y0+b)],.0022,'ink') for a,b in((.0,.09),)]; S.fill([(hw-.132,y0+.07),(hw-.120,y0+.066),(hw-.120,y0+.105)],'ink'); S.type('N',hw-.12,y0+.113,.018,mono=False,align='C',bold=.14); [S.rect(hw-.26+.0235*2.5*i,y0-.038,hw-.26+.0235*2.5*(i+1),y0-.030,('ink','paper_white')[i%2]) for i in range(2)]; S.frame(hw-.26,y0-.038,hw-.26+.1175,y0-.030,.001); S.type('0      5 M',hw-.263,y0-.025,.0095)
    x,z=f(-6.6,-2.6); g.lathe([(.0,-.012),(.007,-.010),(.0085,-.005),(.006,0)],(x,-.0105,z),'red_paint',10,'Y'); S.type('YOU ARE HERE',x-.012,z-.030,.0118,'ink_red',mono=False,align='R',bold=.16,wob=0) if 0 else S.type('YOU ARE\nHERE',x-.045,z+.004,.0135,'ink_red',mono=False,align='R',bold=.16,wob=0)
    S.ink([(x-.040,z+.002),(x-.012,z)],.0016,'ink_red'); S.ring(.45,-.30,.040,.0045,k=26,a1=5.4); [S.fill([(hw-.03+.02*a-.0,-.2-.03*k),(hw-.03+.02*a+.012,-.2-.03*k-.004),(hw-.03+.02*a+.004,-.21-.03*k-.006)],'ink_coffee_thin') for a,k in((0,0),(.5,1.4),(-.4,2.2))]
    done(g,'wall_map',6000,wall=True,views=('face',),shots=[shot('close',(-.05,-.75,.18),(-.05,0,.14)),shot('low',(-.2,-.8,-.45),(-.2,0,-.45))])
def wall_phone():
    g=new(.15); g.box((.22,.07,.30),(0,-.035,0),'cab_grey',b=.01); [g.box((.13,.004,.007),(0,-.072,.10-.016*k),'plastic_black') for k in range(5)]; g.lathe([(.02,-.012),(.022,0)],(.05,-.07,-.08),'red_paint',10,'Y',cap=(1,0)); card(g,-.045,-.080,-.0705,.09,.03,'LIFT',None,'paper_old','ink',screws=0); [screw(g,(a*.095,-.070,b*.135),(0,-1,0),.0045,'steel') for a in(-1,1) for b in(-1,1)]; boxchips(g,(.22,.07,.30),(0,-.035,0),5,.011,.010,3); g.box((.155,.003,.095),(0,-.0705,.068),'steel_worn',b=.001); [screw(g,(a*.070,-.0722,.068+b*.040),(0,-1,0),.003,'steel') for a in(-1,1) for b in(-1,1)]; card(g,0,.0,-.0705,.150,.022,'PRESS AND SPEAK',None,'sticker_white_paint','ink'); card(g,.052,-.118,-.0702,.070,.016,'CALL',None,None,'sticker_white_paint'); g.lathe([(.031,-.003),(.031,0)],(.05,-.07,-.08),'steel_worn',14,'Y',cap=(1,0)); [g.box((.044,.014,.018),(0,-.010,z),'steel_worn',b=.003) for z in(.36,.75,1.1)]; g.lathe([(.017,.148),(.017,.166)],(0,-.03,0),'steel_worn',8,cap=(1,1)); blot(g,(.052,-.0702,-.045),(0,-1,0),.026,'ink_shoe',11,2,1.2,.0004); drip(g,(-.06,-.0708,-.135),(0,-1,0),.02,.006,seed=2); s=hung(g,.02,.104,-.0742,.06,.10,.028,None,3,.6); s.body('tape_clear_paper',2,1); s.hand('it answers first',-.046,-.004,.0078,'ink_red'); g.pipe([(0,-.03,.15),(0,-.03,1.2)],.011,'steel_worn',6); l=G(); l.lathe([(0,-.016),(.012,-.012),(.014,0)],(-.06,-.07,-.125),'lamp_amber_glow',8,'Y'); l.obj('lamp'); done(g,'wall_phone',1800,ground=False,views=('front',),shots=[shot('close',(.12,-.62,.05),(0,0,-.0))])
A=[breaker_panel,hospital_bed,eeg,fume_hood,shelf_unit,bookcase]; B=[cell,sealed_door,lab_door,lift_doors,tube_lamp,red_lamp,lantern,desk_lamp,logbook,key_board,key,wall_map,wall_phone]
run({'A':A,'B':B}.get(os.environ.get('PART'),A+B))
