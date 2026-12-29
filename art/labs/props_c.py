"""Paper, print and signs of the Labs. Every word can be read; dates fit together: the last night is Thursday 19 November 1987, 03:20.
Wall things: back at y=0, centre at the origin. Table things stand on z=0."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from _lab import *
def pile(g,x,y,n,w=.21,h=.297,a=0.,seed=1,t=.004,z=0.,m=('paper_white','paper_old','paper_white','paper_blue')):
    """A loose stack; returns the height."""
    q=random.Random(seed)
    for i in range(n):
        d=t*q.uniform(.5,1.3); g.box((w,h,d-.0003),(x+q.uniform(-.006,.006),y+q.uniform(-.006,.006),z+d/2),m[i%len(m)],rot=(0,0,a+q.uniform(-.09,.09)),skip='-z'); z+=d
    return z
def clip(s,u,v,m='steel_worn'):
    P=[(-.0035,-.018),(-.0035,.006),(-.0018,.0085),(.0018,.0085),(.0035,.006),(.0035,-.020),(.0018,-.0225),(-.0012,-.0225),(-.0024,-.020),(-.0024,.001),(-.001,.003),(.001,.003),(.0024,.001),(.0024,-.014)]; s.g.pipe([s.P(u+a,v+b,.0012) for a,b in P],.0006,m,4)
def pin(g,x,z,m,y=-.012): g.lathe([(0,-.011),(.0035,-.010),(.0038,-.007),(.0022,-.005),(.0045,-.001),(.0045,0)],(x,y,z),m,7,'Y')
def stamp(s,t,u,v,size,rot=.12,m='ink_stamp',w=None):
    W=size*.8*len(t)*.98; s.type(t,u-W/2*math.cos(rot),v-W/2*math.sin(rot),size,m,bold=.17,rot=rot,wob=.05); c,sn=math.cos(rot),math.sin(rot); f=lambda a,b:(u+a*c-b*sn,v+a*sn+b*c); s.ink([f(-W/2-size*.6,-size*.6),f(W/2+size*.4,-size*.6),f(W/2+size*.4,size*1.6),f(-W/2-size*.6,size*1.6),f(-W/2-size*.6,-size*.6)],size*.14,m)
def waves(kind,n,q):
    """Real shapes of the sleeping brain, about ten seconds: list of heights, -1..1 is 100 microvolts."""
    out=[]; ph=[q.random()*6.28 for _ in range(12)]
    for i in range(n):
        t=10*i/n; s=lambda f,k:math.sin(2*math.pi*f*t+ph[k]+1.1*math.sin(t*1.3+k)); r=q.uniform(-1,1)
        if kind=='awake': y=.10*r+.10*s(9.5,0)*(1 if t>4.5 else .25)+.05*s(17,1)
        elif kind=='s1': y=.13*s(5.2,0)+.08*s(6.7,1)+.05*r+(.40*math.exp(-((t-6.8)/.09)**2)-.22*math.exp(-((t-7.02)/.12)**2))
        elif kind=='s2':
            y=.14*s(3.4,0)+.09*s(5.3,1)+.04*r
            for c in(2.2,7.6): y+=.33*math.sin(2*math.pi*13*t)*math.exp(-((t-c)/.42)**2)         # sleep spindle
            y+=.95*math.exp(-((t-4.75)/.10)**2)-.80*math.exp(-((t-5.10)/.22)**2)                  # K-complex
        elif kind=='s3': y=.38*s(1.5,0)*(.6+.4*s(.23,3))+.18*s(3.1,1)+.07*r
        elif kind=='s4': y=.62*s(.85,0)+.26*s(1.6,1)+.05*r
        else: y=.10*s(6,0)+.08*r+(.20*(2*((t*2.7)%1)-1) if 3<t<5.4 else .05*s(11,2))               # REM with saw teeth
        out.append(y)
    return out
def trace(s,u0,u1,v,ys,amp,t=.0008,m='ink'):
    n=len(ys); s.ink([(u0+(u1-u0)*i/(n-1),v+y*amp) for i,y in enumerate(ys)],t,m)

def calendar_wall():
    """November 1987 began on a Sunday. Crossed out up to the 18th; the 19th has a red ring."""
    import datetime; assert datetime.date(1987,11,1).weekday()==6
    g=new(.12,low=0); W,H=.34,.56; q=random.Random(4); cl=lambda u,v:.045*max(0,((u-W/2)-(v+H/2)*.9+.115)/.115)**1.7+.004*(1-(v+H/2)/H)
    for k in range(3): Sheet(g,(0,-.0012-.0006*k,-.0),(1,0,0),(0,0,1),W-.002*k,H-.002-.003*k,None,k,.5).body('paper_old',2,2)
    s=Sheet(g,(0,-.0036,0),(1,0,0),(0,0,1),W,H,cl,3,.45); s.body('paper_white',12,16); top=H/2
    # the picture: a lake in the mountains in autumn, printed in flat colours
    a,b,c,d=-W/2+.012,W/2-.012,.045,top-.034; f=lambda u,v:(a+(b-a)*max(0,min(1,u)),c+(d-c)*v); s.rect(a,c,b,d,'print_sky',.0003); s.l=.0005; s.fill([f(*p) for p in((0,.80),(.28,.88),(.6,.83),(1,.91),(1,1),(0,1))],'print_white')
    s.l=.0007; s.fill([f(.68+.055*math.cos(k*.6283),.80+.075*math.sin(k*.6283)) for k in range(10)],'print_light')
    s.l=.0009; s.fill([f(*p) for p in((0,.42),(0,.62),(.10,.70),(.19,.63),(.33,.82),(.45,.66),(.55,.71),(.70,.60),(.84,.72),(1,.62),(1,.42))],'print_hill_far'); s.l=.0011; s.fill([f(*p) for p in((.285,.755),(.33,.82),(.385,.745),(.355,.755),(.335,.735),(.31,.765))],'print_white')
    s.l=.0013; s.fill([f(*p) for p in((0,.36),(0,.52),(.16,.56),(.36,.47),(.58,.53),(.80,.46),(1,.55),(1,.36))],'print_hill'); s.l=.0015; s.fill([f(*p) for p in((0,.0),(0,.37),(.4,.35),(1,.38),(1,0))],'print_sky')
    s.l=.0017; [s.fill([f(x,y),f(x+w,y),f(x+w*.9,y+.012),f(x+.02,y+.012)],'print_white') for x,y,w in((.42,.27,.30),(.52,.21,.18),(.30,.15,.22),(.62,.31,.2))]
    s.fill([f(*p) for p in((0,0),(0,.16),(.14,.13),(.34,.04),(.42,0))],'print_tree'); s.fill([f(*p) for p in((1,0),(1,.20),(.88,.15),(.74,.05),(.66,0))],'print_tree')
    s.l=.0021
    for x,y,h in((.05,.12,.50),(.13,.10,.40),(.21,.07,.30),(.94,.16,.52),(.86,.12,.38)):
        for k in range(4): z=y+h*(.16+.21*k); w=.075*(1-.21*k)*h/.4; s.fill([f(x-w,z),f(x+w,z),f(x,z+h*.36)],'print_tree')
    s.l=.0025; s.rect(*f(.66,.355),*f(.73,.42),'print_dark'); s.fill([f(.65,.42),f(.74,.42),f(.72,.47),f(.67,.47)],'ink_red'); s.rect(*f(.69,.355),*f(.70,.39),'paper_yellow'); s.l=.0004
    g.box((W+.004,.010,.020),(0,-.005,top-.006),'steel_worn',b=.002); g.pipe([(-.03,-.004,top+.003),(0,-.002,top+.028),(.03,-.004,top+.003)],.0012,'steel_worn',5); g.lathe([(.005,-.012),(.005,-.010),(.0018,-.009),(.0018,0)],(0,0,top+.0265),'steel',8,'Y',cap=(1,0))
    s.head('NOVEMBER',.034,-.045,.012,'ink',.012); s.head('1987',.034,.118,.012,'ink_red',.012); s.rule(-W/2+.012,-.009,W/2-.012,-.009,.001,'ink')
    cw=(W-.024)/7; ch=.0425; x0=-W/2+.012; y0=-.026
    for i,n in enumerate(('SUN','MON','TUE','WED','THU','FRI','SAT')): s.type(n,x0+cw*(i+.5),-.0215,.0072,'ink_red' if i==0 else 'ink',align='C',bold=.15,wob=0)
    for r in range(6): s.rule(x0,y0-ch*r,x0+7*cw,y0-ch*r,.0006,'ink_soft')
    for k in range(8): s.rule(x0+cw*k,y0,x0+cw*k,y0-ch*5,.0006,'ink_soft')
    for day in range(1,31):
        i=day-1; cx,cy=x0+cw*(i%7),y0-ch*(i//7); s.type(str(day),cx+.004,cy-.0165,.0125,'ink_red' if i%7==0 else 'ink',mono=False,bold=.15,wob=0)
        if day<=18: j=lambda:q.uniform(-.0025,.0025); s.l=.0007; s.ink([(cx+.004+j(),cy-.005+j()),(cx+cw*.55+j(),cy-ch*.55+j()),(cx+cw-.005+j(),cy-ch+.006+j())],.0011,'ink_blue'); s.ink([(cx+cw-.006+j(),cy-.005+j()),(cx+cw*.5+j(),cy-ch*.5+j()),(cx+.005+j(),cy-ch+.006+j())],.0011,'ink_blue'); s.l=.0004
    c19=(x0+cw*4.5,y0-ch*2.5); s.l=.0009; s.ink([(c19[0]+(.0232+.0011*k/6)*math.cos(.9+k*.449),c19[1]+(.0215+.0010*k/6)*math.sin(.9+k*.449)) for k in range(17)],.0016,'ink_red'); s.l=.0005
    s.hand('no. 7',c19[0]-.0155,c19[1]-.0145,.0085,'ink_red',bold=.13); s.hand('film',x0+cw*2+.004,y0-ch*.5-.017,.0075); s.hand('home',x0+cw*5+.003,y0-ch*3+.0055,.0075); s.hand('lamps',x0+cw+.002,y0-ch*4+.006,.007); 
    s.type('KEEP THIS MONTH TIDY. TURN OUT THE LIGHT.',-W/2+.014,-H/2+.0125,.0045,'ink_soft'); done(g,'calendar_wall',6000,wall=True,views=('face','front'),shots=[shot('close',(.05,-.42,-.12),(.02,0,-.13))])

def rota(s,u,v): return s.table(u,v,(.040,.034,.034,.034,.034),[('NIGHT','DESK','SLEEP','POWER','CELL'),('MON 16','HARLAN','PENN','OAKES','OAKES'),('TUE 17','HARLAN','PENN','OAKES','-'),('WED 18','PENN','HARLAN','OAKES','-'),('THU 19','HARLAN','HARLAN','OAKES','VORNE'),('FRI 20','','','','')],.0085,.0040)
def papers_a():
    """The night report and the inventory that does not add up."""
    g=new(.12,low=0); z=pile(g,-.17,.02,7,a=.10,seed=2); s=flat(g,-.17,.02,z+.0006,.10,curl=corner(.21,.297,1,1,.09,.022),seed=1); s.body(); u=-.088
    s.head('ASHMOOR STATION',.0125,0,.122,'ink',.012); s.type('SLEEP LABORATORY    NIGHT REPORT',0,.108,.0044,align='C',bold=.14); s.rule(-.09,.102,.09,.102)
    s.type('DATE 17 NOV 1987\nSUBJECT 7',u,.091,.0042); s.type('NIGHT 30\nT. HARLAN',.028,.091,.0042); s.rule(-.09,.077,.09,.077)
    s.type('23:10 LIGHTS OUT. SHE IS CALM.\n00:45 STAGE 4. NO MOVEMENT.\n02:30 REM. SHE TALKS IN HER SLEEP.\n      THE VOICE COMES FROM THE CELL.\n03:20 ALL PENS STOP FOR 40 SECONDS.\n03:21 PENS START AGAIN. WE COUNT\n      ONE HEART TOO MANY.',u,.062,.0045,gap=2.0)
    s.hand('Told Dr Vorne. He only smiled.   T.H.',u,-.018,.0068); s.rule(u,-.040,.09,-.040); s.type('NEXT NIGHT  WED 18 NOV',u,-.052,.0042); [s.rule(u,-.066-.012*k,.088,-.066-.012*k,.0003,'ink_line') for k in range(5)]
    b=flat(g,.075,-.02,.0008,-.16,seed=5,old=.4); b.body('paper_old'); b.head('INVENTORY',.013,0,.118,'ink',.012); b.type('PREPARATION ROOM     OCTOBER 1987',0,.103,.0042,align='C')
    e=b.table(-.088,.092,(.076,.050,.050),[('ITEM','ORDERED','COUNTED'),('STOOLS','6','7'),('CHAIRS','4','5'),('TROLLEYS','2','2'),('GAS BOTTLES','3','4'),('LAMPS','9','9')],.0115,.0048,hand=(2,)); b.ink([(.049+.012*math.cos(k*.55),e+.051+.009*math.sin(k*.55)) for k in range(13)],.0009,'ink_red'); b.hand('who brings them in?',-.02,e-.018,.0085,'ink_red',rot=.06); b.hand('count again, with the camera',-.085,e-.040,.0075); b.ring(.045,-.095,.038,.0040,a0=.5,a1=6.4)
    c=flat(g,.225,.055,.0018,.32,.148,.21,curl=lambda u,v:.030*max(0,-v/.105)**2.2,seed=7,old=.3); c.body('paper_blue'); c.head('NIGHT ROTA',.010,0,.088,'ink',.012); c.type('16 - 20 NOVEMBER',0,.076,.0040,align='C')
    c.table(-.066,.068,(.029,.0265,.0265,.0265,.0235),[('','DESK','SLEEP','POWER','CELL'),('MON','HARLAN','PENN','OAKES','-'),('TUE','HARLAN','PENN','OAKES','-'),('WED','PENN','HARLAN','OAKES','-'),('THU','HARLAN','HARLAN','OAKES','VORNE'),('FRI','','','','')],.0095,.0036)
    g.pipe([(.13,-.155,.004),(.27,-.115,.004)],.0036,'stripe_yellow_paint',6); g.pipe([(.27,-.115,.004),(.281,-.1118,.004)],.0036,'print_skin',6,r2=.0006); done(g,'papers_a',6500,views=('desk','front'),shots=[shot('close',(-.17,-.20,.34),(-.17,.03,0))])
def papers_b():
    """Memos of the director, a strip from the pen writer, a coffee ring, a paper clip."""
    g=new(.12,low=0); z=pile(g,.12,.01,5,a=-.07,seed=6); s=flat(g,.12,.01,z+.0006,-.07,curl=corner(.21,.297,-1,-1,.08,.024),seed=3); s.body(); u=-.086
    s.head('MEMORANDUM',.0165,0,.118,'ink',.014); s.type('FROM  DR A. VORNE, DIRECTOR\nTO    ALL NIGHT STAFF\nDATE  2 NOVEMBER 1987',u,.098,.0044,gap=1.9); s.rule(u,.077,.088,.077,.0006)
    s.type('1  DO NOT GIVE IT A NAME.\n2  DO NOT ANSWER WHEN IT USES\n   YOUR OWN VOICE.\n3  TAKE A PHOTOGRAPH OF EVERY ROOM\n   BEFORE YOU SIT DOWN IN IT.\n4  THE SEALED DOOR STAYS SEALED.',u,.060,.0049,gap=2.05); s.hand('A. Vorne',.018,-.022,.013,'ink_blue',bold=.08,slant=.35); s.rule(.012,-.027,.086,-.027,.0004)
    s.hand('and who gave it Helen\'s voice?',-.08,-.055,.0072,'ink',rot=.05); s.ring(-.03,-.098,.037,.0042,a0=2.,a1=7.6); [blot(g,s.P(.028+.012*k,-.088-.009*k),(0,0,1),.0022-.0004*k,'ink_coffee',7,k,lift=.0005) for k in range(3)]; clip(s,-.072,.144)
    b=flat(g,-.115,.045,.0008,.13,seed=9,old=.45); b.body('paper_old'); b.head('ORDER FORM',.0125,-.03,.122,'ink',.012); b.type('NO. 0412',.052,.120,.0045,'ink_red')
    b.table(-.09,.106,(.106,.030,.044),[('GOODS','NO.','PRICE'),('PHOTO FILM, 36 EXP.','40','96.00'),('GLASS, 40 MM, 2 SHEETS','2','810.00'),('RED LAMPS','12','54.00'),('LEATHER STRAPS','8','31.60')],.0095,.0040); b.hand('approved   A.V.',.004,.034,.0095); stamp(b,'PAID',.055,-.005,.011,.18)
    r=Sheet(g,(-.03,-.150,.0022),(math.cos(-.10),math.sin(-.10),0),(-math.sin(-.10),math.cos(-.10),0),.44,.105,lambda u,v:.020*max(0,(u-.10)/.12)**2+.0015*(1-math.cos(u*42)),11,.25); r.body('paper_white',16,2); q=random.Random(3)
    [r.rule(-.22+.0275*k,-.05,-.22+.0275*k,.05,.0003,'paper_pink') for k in range(17)]
    for i,k in enumerate(('s2','s4','s1')):
        y=waves(k,84,q); y=[v*(0 if 48<j<61 else 1) for j,v in enumerate(y)]; trace(r,-.205,.215,.030-.030*i,y,.013,.0007)
    r.type('03:20',.045,-.046,.0055,'ink_red',bold=.14); r.hand('nothing. 40 s',.075,-.046,.0062,'ink_red'); done(g,'papers_b',6000,views=('desk','front'),shots=[shot('close',(.10,-.22,.33),(.10,.0,0))])
def papers_c():
    """The order to send the girl home, refused; an open folder."""
    g=new(.12,low=0); g.box((.235,.315,.0016),(-.13,0,.0008),'card_blue',rot=(0,0,.05)); g.box((.235,.315,.0016),(.105,-.012,.0012),'card_blue',rot=(.0,0,.05)); g.box((.07,.018,.0014),(.165,.147,.0012),'card_blue',rot=(0,0,.05)); z=pile(g,-.13,0,4,a=.03,seed=8,z=.0018,t=.0022); s=flat(g,-.13,0,z+.0005,.04,seed=4); s.body(); u=-.086
    s.head('TRANSFER ORDER',.0145,0,.118,'ink',.013); s.type('SUBJECT   7\nNAME      HELEN MARSH\nAGE       9 YEARS\nSTAYING   SINCE 19 OCTOBER 1987',u,.096,.0046,gap=1.9); s.rule(u,.066,.088,.066,.0005)
    s.type('THE CHILD IS WELL AND ASKS EVERY\nDAY WHEN SHE MAY GO HOME. I ASK\nTHAT SHE TRAVELS ON FRIDAY\n20 NOVEMBER, IN THE MORNING.',u,.050,.0048,gap=2.0); s.hand('Tess Harlan',-.082,-.006,.0105,'ink_blue',bold=.09); s.type('NIGHT TECHNICIAN',u,-.018,.0038,'ink_soft'); stamp(s,'REFUSED',.030,-.062,.0145,.16,'ink_red'); s.hand('after the 19th.  V.',-.075,-.112,.0085,'ink')
    p=flat(g,.105,.0,.0030,-.02,.17,.225,seed=6,old=.55); p.body('paper_yellow'); [p.rule(-.082,.085-.0125*k,.082,.085-.0125*k,.0003,'ink_line') for k in range(15)]; p.rule(-.062,.112,-.062,-.112,.0003,'ink_red')
    p.hand('Things Helen asked for:',-.058,.0875,.0072); p.hand('- a blue blanket\n- the lamp left on\n- crayons\n- somebody to stop the\n  other girl copying her',-.056,.0625,.0072,gap=1.735); p.hand('There is no other girl.',-.058,-.026,.0076,'ink_red'); clip(p,.055,.108)
    c=flat(g,.255,-.075,.0034,-.42,.105,.148,curl=lambda u,v:.012*(abs(u)/.05)**2,seed=2,old=.2); c.body('paper_white',6,4); c.hand('Tess,\nshe drew on\nthe wall again.\nPlease leave it.\nL. Penn',-.043,.048,.0078,'ink_green',gap=1.9); done(g,'papers_c',6000,views=('desk','front'),shots=[shot('close',(-.12,-.24,.32),(-.12,0,0))])
def papers_floor():
    """Sheets on the floor; a boot went over one of them."""
    g=new(.12,low=0); q=random.Random(5); crumple=lambda k,sd:(lambda u,v:k*(.5+nz(u*13+sd,v*11,sd))+.006*max(0,abs(u)*9-.5)**2)
    for i,(x,y,a,m) in enumerate(((-.42,.18,.5,'paper_old'),(.34,.26,-1.1,'paper_white'),(.05,-.34,2.4,'paper_blue'),(-.30,-.28,-.25,'paper_white'),(.46,-.16,.85,'paper_old'))):
        s=flat(g,x,y,.002,a,curl=crumple(.012,i*3.),seed=i,old=.55); s.body(m,6,7); s.l=.0008
        if i==0: s.head('EVACUATION PLAN',.0125,0,.115,'ink',.012); s.type('1  LEAVE EVERYTHING.\n2  WALK TO THE LIFT.\n3  DO NOT SPEAK TO ANYBODY YOU MEET.\n4  LOCK THE CELL. LOSE THE KEY.',-.088,.088,.0047,gap=2.1); s.table(-.088,.03,(.09,.085),[('ROOM','LAST PERSON OUT'),('NIGHT DESK',''),('SLEEP LAB',''),('CONTAINMENT','')],.011,.0043)
        if i==1:
            s.type('PAGE 3 OF 3',-.088,.125,.0042); s.type('THE SUBJECT SLEEPS ON THIS SIDE OF\nTHE GLASS. ON THE OTHER SIDE THE\nROOM IS EMPTY. BOTH MICROPHONES\nHEAR SOMEBODY BREATHE.',-.088,.10,.0047,gap=2.); s.type('A. VORNE',.03,.05,.0045)
            # print of a boot sole: heel, sole with bars
            c,sn=math.cos(.35),math.sin(.35); f=lambda a,b:(a*c-b*sn+.005,a*sn+b*c-.012)
            for k in range(13):
                v=-.125+.0205*k; w=.036 if k<4 else .0 if k==4 else .030+.018*math.sin((k-4)/8.6*math.pi) if k<13 else .02
                if w: [s.fill([f(sd*.003,v),f(sd*w,v+.004),f(sd*w*.97,v+.0165),f(sd*.003,v+.0125)][::sd],'ink_shoe',.0014) for sd in(-1,1) if q.random()<.93]
        if i==2: s.head('LIFT  OUT OF USE',.014,0,.04,'ink_red',.012); s.type('USE THE SERVICE LIFT.\nKEY AT THE NIGHT DESK.',0,.012,.0055,align='C',gap=2.)
        if i==3: s.table(-.09,.125,(.036,.036,.036,.036,.036),[('TIME','PULSE','TEMP','STAGE','NAME')]+[(t,str(p),e,st,'TH') for t,p,e,st in(('23:30',78,'36.8','1'),('00:30',70,'36.6','3'),('01:30',64,'36.4','4'),('02:30',88,'36.5','REM'),('03:20',0,'36.5','-'),('03:21',152,'36.5','-'))],.0105,.0040,hand=(1,2,3,4)); s.hand('two at once?',-.02,.030,.0085,'ink_red')
        if i==4: s.hand('Dear Maren,\n\nyou were right to leave.\nIt has learned my voice now,\nand it is patient. I will write\nagain when I am sure that it\nis me who writes.\n\n              A. Vorne',-.085,.10,.0082,gap=1.75)
    for x,y,r in((.12,.05,.030),(-.08,-.10,.022)):   # crumpled balls
        V=[];n=7
        for i in range(6):
            for j in range(n): t=math.pi*i/5; p=2*math.pi*j/n+i*.5; k=r*q.uniform(.72,1.1); V.append((x+k*math.sin(t)*math.cos(p),y+k*math.sin(t)*math.sin(p),r*.85+k*math.cos(t)*.85))
        g.add(V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)[::-1] for i in range(5) for j in range(n)],'paper_white')
    done(g,'papers_floor',6500,views=('desk','front'),shots=[shot('shoe',(.34,-.12,.45),(.34,.24,0))])

def photo(s,u,v,w=.13,h=.088,scratch=True):
    """Group picture as a print of flat greys: five people before the lift house; one face scratched away."""
    s.rect(u-w/2,v-h/2,u+w/2,v+h/2,'print_white',.0006); a,b,c,d=u-w/2+.005,u+w/2-.005,v-h/2+.005,v+h/2-.005; s.rect(a,c,b,d,'print_light',.0009); f=lambda x,y:(a+(b-a)*x,c+(d-c)*y); s.l=.0012
    s.fill([f(0,0),f(1,0),f(1,.30),f(0,.26)],'print_mid'); s.fill([f(.12,.25),f(.88,.25),f(.88,.92),f(.12,.92)],'print_mid'); s.l=.0014; s.fill([f(.38,.25),f(.62,.25),f(.62,.78),f(.38,.78)],'print_dark'); s.rect(*f(.2,.82),*f(.8,.88),'print_light')
    for i,(x,hh,coat) in enumerate(((.14,.60,1),(.32,.66,1),(.50,.74,0),(.68,.64,1),(.86,.58,1))):
        y=.06+.03*(i%2); s.l=.0016; m='print_white' if coat else 'print_dark'; s.fill([f(x-.035,y),f(x+.035,y),f(x+.03,y+hh*.3),f(x-.03,y+hh*.3)],'print_dark'); s.l=.0018; s.fill([f(x-.062,y+hh*.18),f(x+.062,y+hh*.18),f(x+.070,y+hh*.62),f(x+.045,y+hh*.74),f(x-.045,y+hh*.74),f(x-.070,y+hh*.62)],m); s.l=.0020
        s.fill([f(x+.034*math.cos(k*.785),y+hh*.865+.075*math.sin(k*.785)) for k in range(8)],'print_light'); s.l=.0022; s.fill([f(x+.036*math.cos(k*.628),y+hh*.885+.075*math.sin(k*.628)) for k in range(6)],'print_dark'); s.l=.0023
        if coat: s.ink([f(x,y+hh*.2),f(x,y+hh*.55),f(x-.022,y+hh*.73)],.0004,'print_mid'); s.ink([f(x,y+hh*.55),f(x+.022,y+hh*.73)],.0004,'print_mid')
        else: s.fill([f(x-.014,y+hh*.74),f(x+.014,y+hh*.74),f(x,y+hh*.52)],'print_white')
    if scratch:
        s.l=.0026; q=random.Random(2); x,y=.68,.08+.64*.87; s.ink([f(x+q.uniform(-.045,.045),y+q.uniform(-.10,.10)) for _ in range(16)],.0006,'paper_white')
    s.l=.0004
def notice_board():
    g=new(.12,low=0); W,H=1.2,.80; F=.028; g.box((W-.02,.010,H-.02),(0,-.005,0),'cork_carton',cut=.12); [g.box((W,.020,F),(0,-.010,s*(H/2-F/2)),'wood',b=.004) for s in(-1,1)]; [g.box((F,.020,H-2*F),(s*(W/2-F/2),-.010,0),'wood',b=.004) for s in(-1,1)]; [screw(g,(a*(W/2-F/2),-.020,b*(H/2-F/2)),(0,-1,0),.005,'brass') for a in(-1,1) for b in(-1,1)]
    q=random.Random(6); [blot(g,(q.uniform(-.55,.55),-.0101,q.uniform(-.36,.36)),(0,-1,0),q.uniform(.0018,.004),('print_dark','wood_pale')[k%2],6,k,lift=.0003) for k in range(46)]
    Y=-.0112; up=lambda w,h,k:(lambda u,v:k*max(0,(-v-h*.05)/(h*.55))**2)
    def S(x,z,a,w,h,m,k=.012,sd=1,old=.35,y=Y,pc='card_red'): s=hung(g,x,z,y,a,w,h,up(w,h,k),sd,old); s.body(m,4,6); p=s.P(0,h/2-.009); pin(g,p.x,p.z,pc,p.y+.0005); return s
    s=S(-.415,.135,.015,.250,.215,'paper_white',sd=1); s.head('NIGHT ROTA',.020,0,.078,'ink',.013); s.type('SLEEP LABORATORY   NOVEMBER',0,.062,.0055,align='C')
    s.table(-.113,.052,(.052,.0435,.0435,.0435,.0435),[('NIGHT','DESK','SLEEP','POWER','CELL'),('MON 16','HARLAN','PENN','OAKES','-'),('TUE 17','HARLAN','PENN','OAKES','-'),('WED 18','PENN','HARLAN','OAKES','-'),('THU 19','HARLAN','HARLAN','OAKES','VORNE'),('FRI 20','','','','')],.0170,.0062); s.hand('swap with me?  L.',-.05,-.095,.0088,'ink_green'); s.ink([(-.062,-.021),(-.02,-.024),(.05,-.021),(.105,-.023)],.0011,'ink_red')
    s=S(-.09,.17,-.03,.19,.255,'paper_yellow',.016,2,pc='brass_bright'); s.head('BEFORE YOU SIT',.0175,0,.088,'ink',.013); s.rule(-.082,.074,.082,.074,.0009,'ink'); s.type('COUNT THE CHAIRS.\nCOUNT THEM AGAIN.\nIF THERE IS ONE MORE,\nLEAVE THE ROOM.\nWALK. DO NOT RUN.',0,.050,.0074,align='C',gap=2.05,bold=.14); s.type('SAFETY OFFICER  R. OAKES',0,-.040,.0050,align='C'); s.hand('not funny!',-.06,-.078,.0125,'ink_blue',rot=.12); s.hand('not a joke. R.',-.045,-.104,.0105,'ink_red',rot=.05)
    s=S(.175,.215,.045,.172,.135,'paper_white',.004,3,old=.5); photo(s,0,.004,.156,.106); s.type('ASHMOOR, SUMMER 1986',0,-.0605,.0056,'ink_soft',align='C')
    # a child's picture: the sun, a house, two people
    s=S(.44,.155,-.05,.235,.175,'paper_white',.020,4,old=.2,pc='card_green'); C=lambda P,m,t=.0026:s.ink(P,t,m); C([(-.10,-.052),(-.03,-.056),(.05,-.050),(.108,-.055)],'wax_green_ink',.004); C([(-.08,-.05),(-.082,.012),(-.02,.014),(-.018,-.052)],'wax_brown_ink'); C([(-.09,.010),(-.05,.050),(-.010,.012),(-.09,.010)],'wax_red_ink'); C([(-.058,-.05),(-.058,-.022),(-.042,-.022),(-.042,-.05)],'wax_blue_ink'); C([(.080+.016*math.cos(k*.7),.055+.016*math.sin(k*.7)) for k in range(10)],'wax_yellow_ink',.004); [C([(.080+.022*math.cos(k*.9),.055+.022*math.sin(k*.9)),(.080+.032*math.cos(k*.9),.055+.032*math.sin(k*.9))],'wax_yellow_ink') for k in range(7)]
    for x,h,m in((.030,.055,'wax_blue_ink'),(.068,.040,'wax_red_ink')): y=-.05; C([(x+.0085*math.cos(k*.7),y+h+.0085*math.sin(k*.7)) for k in range(10)],m); C([(x,y+h-.009),(x,y+h*.35),(x-.008,y)],m); C([(x,y+h*.35),(x+.008,y)],m); C([(x-.013,y+h*.52),(x,y+h*.70),(x+.014,y+h*.55)],m)
    s.hand('for Tess from Helen',-.095,-.079,.0095,'wax_brown_ink',bold=.14,slant=0,wob=1.1)
    s=S(-.44,-.205,-.02,.21,.16,'paper_green',.010,5); s.head('CANTEEN',.0165,0,.050,'ink',.013); s.type('MON  PEA SOUP, BREAD\nTUE  FISH, POTATOES\nWED  PEA SOUP AGAIN\nTHU  MEAT PIE\nFRI  CLOSED',-.085,.026,.0068,gap=2.05)
    s=S(-.19,-.17,.06,.13,.13,'paper_pink',.018,6,pc='steel_worn'); s.hand('LOST\nmy voice, on\nMonday night.\nIf you hear it,\ndo not answer.\nL. Penn',-.052,.034,.0092,'ink',gap=1.75)
    s=S(.055,-.13,-.02,.21,.297,'paper_white',.022,7,pc='card_blue'); s.head('TO ALL STAFF',.0165,0,.110,'ink',.013); s.type('THE STATION CLOSES ON\nFRIDAY 20 NOVEMBER 1987.',0,.088,.0062,align='C',gap=1.9,bold=.14); s.rule(-.09,.066,.09,.066); s.type('HAND IN YOUR KEYS AT THE NIGHT\nDESK. TAKE NO PAPERS WITH YOU.\nTHE LAST CAR LEAVES AT 08:00.\n\nWHAT IS IN THE CELL STAYS IN THE\nCELL.',-.088,.048,.0055,gap=2.1); s.hand('A. Vorne',.015,-.075,.013,'ink_blue',bold=.08,slant=.35); s.type('DIRECTOR',.020,-.088,.0042,'ink_soft')
    s=S(.255,-.09,.03,.125,.09,'paper_white',.006,8); s.head('LIFT',.017,0,.012,'ink_red',.013); s.type('MAX. 4 PERSONS\nOR 300 KG',0,-.006,.0062,align='C',gap=1.9)
    s=S(.45,-.14,-.035,.20,.275,'paper_blue',.030,9,old=.3); s.head('FIRE',.028,0,.088,'ink_red',.013); s.type('1  RAISE THE ALARM.\n2  CLOSE THE DOOR.\n3  GO TO THE LIFT.\n4  WAIT AT THE GATE.',-.082,.060,.0070,gap=2.3); s.rule(-.082,-.022,.082,-.022); s.type('GAS STOPS BY ITSELF.\nHOLD YOUR BREATH.',-.082,-.040,.0062,gap=2.)
    s=hung(g,.27,-.27,Y,.10,.118,.072,None,12,.6); s.body('paper_yellow'); s.hand('Found: one\nchild\'s shoe, left.\nNight desk.',-.052,.010,.0082,gap=1.65); p=s.P(0,.029); pin(g,p.x,p.z,'card_red',p.y)
    [pin(g,x,z,m,-.010) for x,z,m in((.30,.02,'card_blue'),(-.30,-.33,'card_red'),(-.02,-.34,'brass_bright'),(.56,.30,'card_green'))]; t=hung(g,-.30,-.335,Y,.3,.030,.022,None,3,.6); t.body('paper_white',1,1)   # a torn-off corner still under its pin
    done(g,'notice_board',12000,wall=True,views=('face','front'),shots=[shot('left',(-.33,-.72,.05),(-.33,0,.05)),shot('right',(.3,-.72,.05),(.3,0,.05))])
def clipboard_chart():
    g=new(.10,low=0); W,H=.24,.345; g.box((W,.004,H),(0,-.002,0),'wood_dark',b=.0012); [chips(g,(sx*W/2,-.004,-.16),(sx*W/2,-.004,.15),(0,-1,0),(sx,0,0),4,.008,.0012,'wood_pale',seed=sx+2) for sx in(-1,1)]
    g.box((.115,.007,.026),(0,-.0075,H/2-.022),'steel_worn',b=.002); g.pipe([(-.045,-.012,H/2-.012),(-.045,-.017,H/2+.004),(.045,-.017,H/2+.004),(.045,-.012,H/2-.012)],.0022,'steel_worn',6); g.pipe([(-.05,-.011,H/2-.012),(.05,-.011,H/2-.012)],.0045,'steel_worn',8); [g.lathe([(.004,-.0125),(.004,-.011)],(x,0,H/2-.027),'steel',7,'Y',cap=(1,0)) for x in(-.045,.045)]
    for k in range(3): hung(g,.002*k-.002,-.018-.001*k,-.0046-.0004*k,.012*(k-1),.21,.29,None,k,.4).body('paper_old',2,2)
    s=hung(g,0,-.018,-.0062,0,.21,.29,corner(.21,.29,1,-1,.07,.018),4,.3); s.body('paper_white'); s.head('SUBJECT 7',.021,-.036,.109,'ink',.014); s.type('ASHMOOR STATION\nSLEEP LABORATORY',.034,.112,.0040,'ink_soft',gap=1.9); s.rule(-.095,.094,.095,.094,.0008,'ink')
    s.type('NAME\nAGE\nBED',-.092,.083,.0044,gap=2.1); s.hand('Helen Marsh\n9\n2, next to the window',-.066,.0828,.0068,gap=1.36,bold=.11); s.rule(-.095,.058,.095,.058)
    # pulse of the last nights, as a line over a grid
    x0,y0,w,h=-.075,-.030,.165,.072; [s.rule(x0,y0+h*k/6,x0+w,y0+h*k/6,.0003,'ink_line') for k in range(7)]; [s.rule(x0+w*k/11,y0,x0+w*k/11,y0+h,.0003,'ink_line') for k in range(12)]; [s.type(str(40+20*k),x0-.004,y0+h*k/6-.0018,.0040,align='R') for k in range(0,7,2)]; [s.type(str(9+k),x0+w*k/11,y0-.0072,.0038,align='C') for k in range(0,11)]
    s.type('PULSE',-.0925,y0+h+.0075,.0038); P=[72,70,74,71,69,76,74,82,95,118,152]; s.l=.0007; s.ink([(x0+w*k/11,y0+h*(p-40)/120) for k,p in enumerate(P)],.0011,'ink_red'); [s.ring(x0+w*k/11,y0+h*(p-40)/120,.0008,.0010,'ink_red',k=5,a1=6.28,l=.0008) for k,p in enumerate(P)]; s.l=.0004
    s.hand('Sleeps well with the lamp on.\nTalks, but her lips do not move.\n18 Nov: asked me which of us\nis Tess. We laughed.',-.090,-.056,.0074,gap=1.9); s.hand('T. Harlan',.032,-.127,.0088,'ink_blue',bold=.09)
    cable(g,[(-.10,-.004,H/2-.03),(-.128,-.006,.08),(-.120,-.006,-.02)],.0011,'coat_fabric',4); g.pipe([(-.120,-.007,-.02),(-.116,-.007,-.135)],.0036,'bakelite_plastic',7); g.pipe([(-.116,-.007,-.135),(-.1155,-.007,-.146)],.0036,'brass_bright',7,r2=.0008)
    done(g,'clipboard_chart',4500,wall=True,views=('face','front'),shots=[shot('close',(0,-.36,.0),(0,0,.0))])
def poster_safety():
    """A printed poster of the seventies: a finger on the lips."""
    g=new(.12,low=0); W,H=.50,.70; s=hung(g,0,0,-.0012,.006,W,H,lambda u,v:.032*max(0,(u-v-.44)/.16)**2+.0012*max(0,-v-.12)*(1+nz(u*8,v*8)),5,.65); s.body('paper_white',12,14); f=lambda u,v:(u*W/2,v*H/2); s.rect(-W/2+.018,-.105,W/2-.018,H/2-.018,'card_green',.0006); s.l=.0010
    s.fill([(.005+.150*math.cos(k*.2618),.125+.150*math.sin(k*.2618)) for k in range(24)],'paper_yellow')   # the moon behind the head
    s.l=.0014; head=[(-.105,-.105),(-.095,-.06),(-.050,-.035),(-.048,.010),(-.074,.045),(-.082,.10),(-.070,.158),(-.030,.192),(.025,.196),(.066,.172),(.084,.135),(.086,.112),(.080,.098),(.105,.062),(.088,.054),(.092,.042),(.084,.032),(.090,.020),(.082,-.004),(.050,-.010),(.040,-.036),(.10,-.066),(.125,-.105)]; s.fill(head,'print_dark')
    s.l=.0018; s.fill([(-.034,.090),(-.036,.108),(-.024,.120),(-.010,.112),(-.012,.092),(-.022,.082)],'card_green'); s.ink([(.050,.108),(.062,.112),(.076,.108)],.0032,'paper_yellow')   # ear, closed eye
    s.l=.0022; s.fill([(.094,-.105),(.150,-.105),(.150,-.052),(.139,-.030),(.105,-.026),(.092,-.044)],'paper_yellow'); s.fill([(.1035,-.030),(.1185,-.030),(.1170,.052),(.1110,.061),(.1045,.052)],'paper_yellow'); [s.rule(.108+.0125*k,-.066,.106+.0125*k,-.030,.0018,'print_dark') for k in range(1,4)]
    s.l=.0010; s.type('z',-.150,.150,.050,'paper_yellow',mono=False,bold=.13,wob=0); s.type('z',-.185,.205,.036,'paper_yellow',mono=False,bold=.13,wob=0); s.type('z',-.205,.250,.026,'paper_yellow',mono=False,bold=.13,wob=0); s.l=.0005
    s.head('QUIET.',.082,0,-.143,'ink',.014,res=2); s.head('SOMEBODY IS ASLEEP',.0345,0,-.196,'ink',.012,res=2); s.rule(-W/2+.03,-.222,W/2-.03,-.222,.0016,'ink')
    s.type('WEAR SOFT SHOES.  CLOSE DOORS BY HAND.\nWEAR YOUR COAT.   WASH YOUR HANDS.\nREPORT EVERY LAMP THAT FAILS.',-.219,-.245,.0138,gap=1.85,bold=.14); s.type('ASHMOOR STATION  SAFETY OFFICE  NO. 14',0,-H/2+.012,.0065,'ink_soft',align='C')
    for a,b,r in((-1,1,.7),(1,1,-.75),(-1,-1,-.7)): p=s.P(a*(W/2-.012),b*(H/2-.012),.0012); c,sn=math.cos(r),math.sin(r); tape(g,p,(c,0,sn),(-sn,0,c),.060,.019)
    [s.rule(-W/2,v,W/2,v,.0007,'paper_dark') for v in(.117,-.117)]; s.rule(0,-H/2,0,H/2,.0007,'paper_dark')   # it was folded once
    done(g,'poster_safety',3500,wall=True,views=('face','front'))
def poster_eeg():
    """Stages of sleep, ten seconds of each, with the shapes a pen writer really draws."""
    g=new(.12,low=0); W,H=.62,.84; [g.pipe([(-W/2-.012,-.010,z),(W/2+.012,-.010,z)],.009,'wood_dark',8) for z in(H/2,-H/2)]; [g.lathe([(.0,-.012),(.011,-.008),(.012,.004),(.008,.010)],(sx*(W/2+.018),-.010,z),'wood_dark',8,'X') for sx in(-1,1) for z in(H/2,-H/2)]; cable(g,[(-.22,-.008,H/2+.006),(0,-.004,H/2+.058),(.22,-.008,H/2+.006)],.0014,'coat_fabric',4); g.lathe([(.005,-.012),(.0022,-.010),(.0022,0)],(0,0,H/2+.056),'steel',7,'Y',cap=(1,0))
    s=hung(g,0,0,-.010,0,W,H,lambda u,v:-.004+.0028*math.sin(v*6+1),6,.75); s.body('paper_old',8,14); s.head('STAGES OF SLEEP',.043,0,.368,'ink',.013,res=2); s.type('WHAT THE PENS DRAW IN TEN SECONDS',0,.332,.0105,'ink_soft',align='C',bold=.13); s.rule(-W/2+.03,.320,W/2-.03,.320,.0014,'ink')
    q=random.Random(8); L=(('AWAKE','awake','EYES CLOSED: ALPHA WAVES, 8 TO 12 A SECOND',.062,'ink'),('STAGE 1','s1','THE MIND DRIFTS. SLOW EYES.',.050,'ink'),('STAGE 2','s2','SPINDLES, AND ONE LARGE K-COMPLEX',.027,'ink'),('STAGE 3','s3','SLOW WAVES BEGIN',.040,'ink'),('STAGE 4','s4','DEEPEST SLEEP. HARD TO WAKE.',.028,'ink'),('REM','rem','DREAMS. THE BODY CANNOT MOVE.',.075,'ink_red'))
    for i,(a,k,t,amp,m) in enumerate(L):
        v=.268-.079*i; s.rect(-W/2+.03,v-.030,W/2-.03,v+.030,'paper_white',.0004); s.l=.0008; [s.rule(-.165+.0445*j,v-.030,-.165+.0445*j,v+.030,.0004,'paper_pink') for j in range(11)]; s.l=.0011; s.type(a,-.272,v+.004,.0135,m,mono=False,bold=.16,wob=0); trace(s,-.165,.275,v,waves(k,150,q),amp,.0012,m); s.l=.0005; s.type(t,-.165,v-.0415,.0066,'ink_soft',bold=.13)
    x0,x1,y0=-.165,.275,-.352; s.type('ONE NIGHT',-.272,-.231,.0100,'ink',mono=False,bold=.16,wob=0); St=['AWAKE','REM','1','2','3','4']; [s.type(n,x0-.008,y0+.100-.0195*k,.0072,align='R') for k,n in enumerate(St)]; [s.rule(x0,y0+.1035-.0195*k,x1,y0+.1035-.0195*k,.0004,'ink_line') for k in range(6)]
    N=[(0,0),(.25,2),(.4,3),(.7,4),(1.,5),(1.7,3),(1.85,1),(2.05,3),(2.3,4),(2.6,5),(3.1,3),(3.3,1),(3.65,2),(3.8,3),(4.5,4),(4.8,3),(5.,1),(5.5,3),(6.2,1),(6.8,2),(7.,0),(7.3,3),(7.5,1),(8,0)]; P=[]
    for (a,k),(b,_) in zip(N,N[1:]): P+= [(x0+(x1-x0)*a/8,y0+.1035-.0195*k),(x0+(x1-x0)*b/8,y0+.1035-.0195*k)]
    s.l=.0009; s.ink(P,.0018,'ink'); [s.type(str((23+k)%24)+':00',x0+(x1-x0)*k/8,y0-.012,.0060,align='C') for k in range(0,9,2)]; u=x0+(x1-x0)*4.33/8; s.ink([(u,y0-.002),(u,y0+.112)],.0016,'ink_red'); s.hand('03:20 every night',u+.006,y0+.0925+.003,.0098,'ink_red')
    [s.fill([(sx*W/2,.30),(sx*W/2,.30-l),(sx*(W/2-.008*k),.30-l*.45)][::sx],'print_dark',.0003) for sx,l,k in((1,.05,1),(1,.09,.7))]; done(g,'poster_eeg',6000,wall=True,views=('face',),shots=[shot('close',(-.05,-.62,.14),(-.05,0,.14))])

def sign_exit():
    """Lit box over the lift, dark now: sheet steel case, green glass, one corner broken."""
    g=new(.12); W,H,D=.42,.20,.075; g.box((W,D-.012,H),(0,-(D-.012)/2,0),'grey_hammer_paint',b=.005); F=.014; [g.box((W,.014,F),(0,-D+.007,s*(H/2-F/2)),'grey_hammer_paint',b=.003) for s in(-1,1)]; [g.box((F,.014,H-2*F),(s*(W/2-F/2),-D+.007,0),'grey_hammer_paint',b=.003) for s in(-1,1)]; [screw(g,(a*(W/2-F/2),-D,b*(H/2-F/2)),(0,-1,0),.0045,'steel_worn') for a in(-1,1) for b in(-1,1)]
    hw,hh=W/2-F,H/2-F; y=-D+.005; pane=[(-hw,-hh),(hw,-hh),(hw,hh-.050),(hw-.030,hh-.038),(hw-.046,hh-.012),(hw-.070,hh),(-hw,hh)]; g.add([(x,y,z) for x,z in pane],[tuple(range(7))],'exit_green_paint'); g.quad((hw-.075,y+.012,hh-.055),(hw,y+.012,hh-.055),(hw,y+.012,hh),(hw-.075,y+.012,hh),'plastic_black'); g.pipe([(hw-.060,y+.006,hh-.020),(hw-.004,y+.006,hh-.020)],.006,'tube_off_glass',7)
    s=hung(g,-.030,0,y,0,.3,.15); s.l=.0008; s.head('EXIT',.118,0,-.002,'exit_glow_off',.022,res=2); x=hw-.052; g.add([(x-.022,y-.0008,-.030),(x+.004,y-.0008,-.030),(x+.004,y-.0008,-.046),(x+.034,y-.0008,-.020),(x+.004,y-.0008,.006),(x+.004,y-.0008,-.010),(x-.022,y-.0008,-.010)],[tuple(range(7))],'exit_glow_off')
    for P in([(hw-.030,hh-.038),(hw-.060,.02),(hw-.105,-.012)],[(hw-.046,hh-.012),(hw-.12,hh-.030)],[(hw,hh-.050),(hw-.03,-.005)]): s2=hung(g,0,0,y,0,.3,.2); s2.l=.0012; s2.ink(P,.0009,'black_crackle')
    boxchips(g,(W,D,H),(0,-D/2,0),5,.010,.004,3); g.pipe([(W/2-.07,-.03,H/2),(W/2-.07,-.03,H/2+.05),(W/2-.07,-.004,H/2+.07)],.008,'steel_worn',7); [drip(g,(x,-D-.0004,-H/2+.013),(0,-1,0),.012,.004,seed=k) for k,x in enumerate((-.12,.05,.13))]; [blot(g,(-.13+.02*k,-.02,-H/2-.0),(0,0,-1),.012,'rust_spot',7,k) for k in range(2)]
    done(g,'sign_exit',1800,wall=True,views=('front','face'))
def sign_containment():
    """Enamelled steel plate, shot-blasted by eleven years: chips to the rust at the holes."""
    g=new(.12,low=0); W,H=.72,.46; g.box((W,.004,H),(0,-.006,0),'sticker_yellow_paint',b=.0015,cut=.12); s=hung(g,0,0,-.0082,0,W,H); s.l=.0006; bar=.052
    s.rect(-W/2+.012,H/2-.012-bar,W/2-.012,H/2-.012,'black_crackle',.0004); s.rect(-W/2+.012,-H/2+.012,W/2-.012,-H/2+.012+bar,'black_crackle',.0004); s.l=.0009
    for sd in(-1,1):
        v0=(H/2-.012-bar) if sd>0 else (-H/2+.012)
        for k in range(9): u=-W/2+.030+.078*k; s.fill([(u,v0),(u+.034,v0),(min(W/2-.012,u+.034+bar*.7),v0+bar),(min(W/2-.012,u+bar*.7),v0+bar)],'sticker_yellow_paint')
    s.l=.0006; s.head('CONTAINMENT',.083,0,.088,'black_crackle',.018,res=2); s.head('NO ENTRY WITHOUT THE DIRECTOR',.0275,0,.024,'black_crackle',.016); s.type('KEEP THE DOOR CLOSED.  KEEP YOUR VOICE DOWN.',0,-.018,.0130,'black_crackle',align='C',bold=.15,wob=0); s.type('IF THE LAMP IS RED, DO NOT ANSWER.',0,-.046,.0130,'black_crackle',align='C',bold=.15,wob=0)
    s.head('LEVEL 1',.034,-.24,-.108,'black_crackle',.016); s.head('CELL 1',.034,.25,-.108,'black_crackle',.016) ; s.fill([(.0,-.074),(-.042,-.140),(.042,-.140)],'black_crackle'); s.l=.0010; s.fill([(.0,-.087),(-.030,-.133),(.030,-.133)],'sticker_yellow_paint'); s.l=.0014; s.fill([(-.0045,-.100),(-.0030,-.119),(.0030,-.119),(.0045,-.100)],'black_crackle'); s.rect(-.0032,-.129,.0032,-.123,'black_crackle')
    q=random.Random(4)
    for a in(-1,1):
        for b in(-1,1):
            x,z=a*(W/2-.024),b*(H/2-.038); blot(g,(x,-.0095,z),(0,-1,0),.013,'rust_spot',10,int(a+2*b+5),lift=.0012); blot(g,(x,-.0095,z),(0,-1,0),.009,'bare_steel',9,int(a+2*b+15),lift=.0016); screw(g,(x,-.0108,z),(0,-1,0),.0065,'steel_worn'); drip(g,(x,-.0095,z-.008),(0,-1,0),q.uniform(.05,.11) if b>0 else .022,.008,seed=int(a*2+b)+5,lift=.0013)
    [blot(g,(x,-.0095,z),(0,-1,0),r,m,9,k,1.2,l) for k,(x,z,r,m,l) in enumerate(((.20,.17,.014,'rust_spot',.0014),(.20,.17,.0095,'bare_steel',.0018),(-.30,-.03,.011,'rust_spot',.0012),(-.30,-.03,.007,'bare_steel',.0016),(.33,.02,.008,'rust_spot',.0012)))]; boxchips(g,(W,.004,H),(0,-.006,0),9,.010,.0015,2,edges='tfflfrbf',m='rust_spot')
    done(g,'sign_containment',3000,wall=True,views=('face','front'))
PLATES=(('plate_prep','PREPARATION','LAB COATS ONLY'),('plate_sleep','SLEEP LABORATORY','SILENCE AFTER 22:00'),('plate_night','NIGHT DESK','RING ONCE'),('plate_power','POWER','DANGER  380 V'),('plate_office','DR A. VORNE','DIRECTOR'),('plate_store','COLD STORE','KEEP CLOSED'))
def door_plates():
    """Six separate nodes, each centred on its own origin; they are only spread out here so that they can be seen side by side."""
    new(.12,low=0); W,H=.30,.075
    for i,(n,a,b) in enumerate(PLATES):
        o=(0,0,.3-.12*i); g=G(); x,y,z=o; q=random.Random(i); g.box((W,.004,H),(x,-.002,z),'brass_bright' if n=='plate_office' else 'black_crackle',b=.0014); s=hung(g,x,z,-.0042,0,W,H); tm='ink' if n=='plate_office' else 'sticker_white_paint'
        s.type(a,0,.0005,.0190 if len(a)<13 else .0165,tm,mono=False,align='C',wob=0,bold=.15,wide=.86); s.type(b,0,-.0235,.0082,tm if n!='plate_power' else 'sticker_yellow_paint',align='C',wob=0,bold=.15); s.frame(-W/2+.006,-H/2+.006,W/2-.006,H/2-.006,.0010,tm)
        [screw(g,(x+c*(W/2-.0135),-.004,z),(0,-1,0),.0042,'brass' if n!='plate_store' or c<0 else 'rust_spot') for c in(-1,1)]; chips(g,(-W/2,-.004,z+H/2),(W/2,-.004,z+H/2),(0,0,1),(0,-1,0),3,.006,.0014,seed=i); s.l=.0007; [s.rule(u,v,u+q.uniform(.01,.04),v+q.uniform(-.012,.012),.0003,'print_mid') for u,v in((q.uniform(-.13,.1),q.uniform(-.028,.028)) for _ in range(4))]; g.obj(n,o)
    done(G(),'door_plates',4500,wall=True,views=('face',),shots=[shot('close',(0,-.42,.18),(0,0,.18))])

def wax(s,P,t,m,q,gap=.05,passes=1):
    """A crayon line on plaster: it wobbles, gets thin, and skips where the wall is rough."""
    for k in range(passes):
        L=[]; o=t*.5*k
        for a,b in zip(P,P[1:]):
            n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/.016)); L+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
        L.append(P[-1]); L=[(a+q.uniform(-1,1)*t*.22+o,b+q.uniform(-1,1)*t*.22-o) for a,b in L]; run=[]
        for p in L+[None]:
            if p is None or q.random()<gap:
                if len(run)>1:
                    A,B=ribbon(run,t); A=[c+(a-c)*w for a,c,w in ((a,(a+b)/2,q.uniform(.45,1.25)) for a,b in zip(A,B))]; n=len(A); s.g.add([s.P(p_.x,p_.y,s.l) for p_ in B]+[s.P(p_.x,p_.y,s.l) for p_ in A],[(i,i+1,n+i+1,n+i) for i in range(n-1)],m)
                run=[]
            if p: run.append(p)
    s.l+=.00006
def hatch(s,x0,y0,x1,y1,n,t,m,q,gap=.06,lean=.3):
    """Filling in: to and fro."""
    P=[]
    for i in range(n+1): y=y0+(y1-y0)*i/n; a,b=x0+q.uniform(-1,1)*t,x1+q.uniform(-1,1)*t; P+=[(a,y),(b,y+(y1-y0)/n*.6)] if i%2 else [(b,y),(a,y+(y1-y0)/n*.6)]
    wax(s,P,t,m,q,gap)
def ringp(x,y,rx,ry,q,k=14,a=.4,over=2): return [(x+rx*math.cos(a+2*math.pi*i/k)*(1+q.uniform(-.07,.07)),y+ry*math.sin(a+2*math.pi*i/k)*(1+q.uniform(-.07,.07))) for i in range(k+over)]
def _wall(): g=new(.1,dust=0,low=0); s=hung(g,0,0,-.0004,0,.9,.7); s.l=.0003; return g,s
def drawing_a():
    """A house, a sun, and something at the edge that is far too tall."""
    g,s=_wall(); q=random.Random(1); w=lambda P,m,t=.0075,gap=.05,k=1:wax(s,P,t,m,q,gap,k)
    w([(-.44,-.275),(-.25,-.285),(-.05,-.275),(.15,-.287),(.33,-.278),(.44,-.284)],'wax_green_ink',.009,.04,2); [w([(x,-.278),(x+q.uniform(-.012,.012),-.278+q.uniform(.02,.04))],'wax_green_ink',.006) for x in[-.42+.047*i for i in range(18)]]
    w([(-.33,-.27),(-.335,-.03),(-.055,-.025),(-.05,-.275),(-.33,-.27)],'wax_brown_ink',.008,.04); w([(-.37,-.032),(-.195,.125),(-.018,-.028),(-.37,-.032)],'wax_red_ink',.0085,.04); hatch(s,-.265,.0,-.125,.065,5,.007,'wax_red_ink',q,.12); w([(-.10,.06),(-.10,.135),(-.068,.135),(-.068,.035)],'wax_brown_ink'); w([(-.085,.145),(-.07,.170),(-.095,.190),(-.065,.215),(-.09,.245)],'wax_blue_ink',.005,.1)
    w([(-.215,-.27),(-.215,-.15),(-.150,-.15),(-.150,-.27)],'wax_blue_ink'); w(ringp(-.164,-.21,.006,.006,q,6),'wax_yellow_ink',.005)
    for x in(-.297,-.118): w([(x,-.145),(x,-.075),(x+.048,-.075),(x+.048,-.145),(x,-.145)],'wax_blue_ink',.006); w([(x+.024,-.145),(x+.024,-.075)],'wax_blue_ink',.005); w([(x,-.11),(x+.048,-.11)],'wax_blue_ink',.005)
    hatch(s,-.294,-.142,-.252,-.078,4,.006,'wax_yellow_ink',q,.1)   # one window is lit
    w(ringp(.05,.235,.052,.050,q,16),'wax_yellow_ink',.0085,.04,2); hatch(s,.018,.205,.082,.265,6,.007,'wax_yellow_ink',q,.1); [w([(.05+.070*math.cos(a),.235+.068*math.sin(a)),(.05+q.uniform(.10,.125)*math.cos(a),.235+q.uniform(.10,.12)*math.sin(a))],'wax_yellow_ink',.007) for a in[k*.698 for k in range(9)]]
    x=.325; b='wax_black_ink'; w(ringp(x,.285,.020,.032,q,12),b,.008,.03,2); hatch(s,x-.012,.262,x+.012,.308,5,.008,b,q,.03); w([(x,.252),(x-.004,.12),(x+.003,-.02)],b,.014,.02,3); hatch(s,x-.022,-.02,x+.020,.225,13,.008,b,q,.04)   # neck, body
    w([(x-.010,.0),(x-.022,-.14),(x-.020,-.278)],b,.010,.03,2); w([(x+.008,.0),(x+.022,-.13),(x+.030,-.280)],b,.010,.03,2); w([(x-.018,.215),(x-.055,.10),(x-.070,-.06),(x-.082,-.16)],b,.008,.03,2); w([(x+.018,.215),(x+.050,.09),(x+.060,-.07),(x+.066,-.175)],b,.008,.03,2)
    [w([(x-.082,-.16),(x-.082+d,-.205)],b,.0045) for d in(-.018,-.006,.007,.019)]; [w([(x+.066,-.175),(x+.066+d,-.220)],b,.0045) for d in(-.018,-.006,.007,.019)]
    s.type('HOME',-.385,.275,.050,'wax_blue_ink',mono=False,wob=.9,bold=.13); done(g,'drawing_a',5000,wall=True,views=('face',),shots=[shot('close',(.25,-.6,.05),(.25,0,.05))])
def drawing_b():
    """Chairs and stools in a row. One of them looks back."""
    g,s=_wall(); q=random.Random(2); w=lambda P,m,t=.0075,gap=.05,k=1:wax(s,P,t,m,q,gap,k); w([(-.44,-.225),(-.2,-.232),(.05,-.224),(.25,-.233),(.44,-.226)],'wax_brown_ink',.008,.05)
    def chair_(x,m,h=.17): w([(x-.045,-.222),(x-.043,-.222+h*.52),(x+.043,-.222+h*.50),(x+.046,-.225)],m); w([(x-.043,-.222+h*.52),(x-.047,-.222+h*1.5),(x+.034,-.222+h*1.53),(x+.040,-.222+h*.55)],m); hatch(s,x-.040,-.222+h*1.12,x+.030,-.222+h*1.42,4,.007,m,q,.1); w([(x-.020,-.222+h*.5),(x-.021,-.19)],m,.0055); w([(x+.020,-.222+h*.5),(x+.022,-.19)],m,.0055)
    def stool_(x,m,h=.17): w(ringp(x,-.222+h,.050,.013,q,12),m,.007,.03,2); [w([(x+d*.5,-.222+h-.012),(x+d,-.224)],m,.0065) for d in(-.045,-.013,.018,.046)]; w([(x-.038,-.160),(x+.036,-.163)],m,.005)
    chair_(-.365,'wax_blue_ink'); stool_(-.225,'wax_brown_ink'); chair_(-.085,'wax_red_ink'); stool_(.345+.02,'wax_brown_ink',.155)
    x=.155; r='wax_red_ink'; b='wax_black_ink'; w([(x-.055,-.222),(x-.060,-.09),(x-.075,.03),(x-.050,.12),(x,.150),(x+.052,.115),(x+.074,.02),(x+.060,-.10),(x+.056,-.224)],r,.009,.03,2)   # nearly a chair
    w([(x-.060,-.095),(x+.060,-.092)],r,.008); [w([(x+d,-.10),(x+d*1.25+q.uniform(-.01,.01),-.16),(x+d*1.1,-.222)],b,.005) for d in(-.040,-.022,-.004,.014,.032)]; hatch(s,x-.052,-.080,x+.052,.10,11,.0075,r,q,.10)
    for i,(a,c,R) in enumerate(((x-.026,.052,.019),(x+.024,.056,.021))): w(ringp(a,c,R,R*1.08,q,12),b,.0065,.0,2); w(ringp(a+.004,c-.003,.0055,.0065,q,6),b,.008,.0,2)
    [w([(x+.085*math.cos(a),.03+.13*math.sin(a)),(x+.115*math.cos(a),.03+.165*math.sin(a))],b,.005,.1) for a in(.15,.75,1.35,1.8,2.4,2.95)]
    [s.type(str(i+1),x_-.018,.215+.006*(i%2),.056,'wax_blue_ink',mono=False,wob=.8,bold=.12) for i,x_ in enumerate((-.365,-.225,-.085,.155,.365))]; s.l+=.0001; w([(.118,.200),(.205,.290)],r,.009,.03,2); w([(.205,.202),(.118,.286)],r,.009,.03,2); done(g,'drawing_b',5000,wall=True,views=('face',),shots=[shot('close',(.12,-.6,.0),(.12,0,.0))])
def drawing_c():
    """Two girls, the same in everything, hand in hand through a line like a mirror."""
    g,s=_wall(); q=random.Random(3); w=lambda P,m,t=.0075,gap=.05,k=1:wax(s,P,t,m,q,gap,k); w([(-.42,-.272),(-.2,-.280),(-.02,-.274)],'wax_green_ink',.009,.05,2); w([(.02,-.274),(.2,-.280),(.42,-.272)],'wax_green_ink',.009,.05,2)
    def girl(x,f,m,sd):
        X=lambda P:[(x+f*a,b) for a,b in P]; w([(x+f*.052*math.cos(.4+k*.449),.135+.056*math.sin(.4+k*.449)) for k in range(16)],'wax_brown_ink',.007,.03)
        w(X([(-.050,.150),(-.072,.10),(-.066,.055)]),'wax_yellow_ink',.010,.03,2); w(X([(.050,.150),(.072,.10),(.066,.055)]),'wax_yellow_ink',.010,.03,2); w(X([(-.050,.150),(-.03,.197),(.0,.205),(.032,.196),(.050,.150)]),'wax_yellow_ink',.012,.03,2); [w(X([(a,.165),(a*1.1,.195)]),'wax_yellow_ink',.008) for a in(-.028,-.010,.010,.028)]
        [w(ringp(x+a,.142,.0045,.006,q,6),'wax_blue_ink',.0065,0) for a in(-.019,.019)]; w(X([(-.017,.107),(-.004,.100),(.016,.108)]),'wax_red_ink',.006,0)
        w(X([(-.008,.078),(-.030,.070),(-.078,-.120),(.078,-.120),(.030,.070),(.008,.078)]),m,.0085,.03); hatch(s,x-.050,-.108,x+.050,.050,11,.0075,m,q,.10); w(X([(-.028,-.122),(-.028,-.262),(-.050,-.268)]),'wax_brown_ink',.0075); w(X([(.028,-.122),(.028,-.262),(.050,-.268)]),'wax_brown_ink',.0075)
        w(X([(.034,.055),(.095,-.010),(.150,-.030)]),'wax_brown_ink',.0075); w(X([(-.034,.055),(-.082,.0),(-.105,-.050)]),'wax_brown_ink',.0075); [w(X([(-.105,-.050),(-.105-d,-.070)]),'wax_brown_ink',.0045) for d in(-.008,.002,.012)]
    girl(-.185,1,'wax_red_ink',1); girl(.185,-1,'wax_red_ink',2)
    w([(.0,-.31),(.004,-.16),(-.003,-.06)],'wax_blue_ink',.009,.03,2); w([(-.003,.01),(.004,.14),(.0,.32)],'wax_blue_ink',.009,.03,2); [w([(sx*.018,y),(sx*.045,y+.020)],'wax_blue_ink',.005,.05) for sx in(-1,1) for y in(.22,.25,-.22)]; w([(-.040,-.034),(-.016,-.028),(.016,-.030),(.040,-.034)],'wax_brown_ink',.012,0,2)
    s.type('ME',-.235,.245,.048,'wax_blue_ink',mono=False,wob=.8,bold=.13); s.type('ME',.145,.245,.048,'wax_black_ink',mono=False,wob=.8,bold=.13); done(g,'drawing_c',5000,wall=True,views=('face',),shots=[shot('close',(-.1,-.6,.05),(-.1,0,.05))])
T=[calendar_wall,papers_a,papers_b,papers_c,papers_floor,notice_board,clipboard_chart,poster_safety,poster_eeg,sign_exit,sign_containment,door_plates,drawing_a,drawing_b,drawing_c]
if __name__=='__main__': run(T)
