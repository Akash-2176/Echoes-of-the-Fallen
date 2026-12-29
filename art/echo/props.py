"""The Echo: things out of Maren's memory. A kitchen of a small American house about 1960, a family photograph, a clock, and what the Archivist kept.
References (looked at or read only, nothing copied): long-case clocks AM 1974.79 and AM 2375 on commons.wikimedia.org (CC BY 4.0; hood with arched top and pillars, long narrow door, plinth on bracket feet);
from general knowledge: chrome and laminate dinette tables of the 1950s, enamel gas ranges of about 1955 with a back panel and clock, four-drawer steel filing cabinets, American six panel doors, wooden match boxes 53 x 36 x 15 mm."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','wards')); from _wards import *
add_cols([('range_white_plastic','D8D5C8','gloss'),('kettle_ink','41614F','gloss'),('formica_dial','C9C3A8','gloss'),('formica_edge_dial','A6584B','gloss'),('dresser_plastic','C6C2AC','gloss'),('door_white_plastic','D3D0C4','gloss'),('curtain_a_fabric','C9A15F','matte'),('curtain_b_fabric','B4703F','matte'),('sky_a_glow','6E7FA0','glow'),('sky_b_glow','B08C9A','glow'),('sky_c_glow','E09A78','glow'),('sky_d_glow','FFB26A','glow'),('sky_e_glow','FFD090','glow'),('hill_ink','3A2E33','matte'),('hill_b_ink','6A4A46','matte'),('milk_ink','E8E4D8','gloss'),('terra_clay','9A5638','matte'),('leaf_a_needle','4E6B45','matte'),('leaf_b_needle','7A7A44','matte'),('match_red_ink','A03328','matte'),('match_box_paper','C9A860','matte'),('match_blue_paper','2F4F74','matte'),('void_ink','0C0A09','matte'),('cab_olive_paint','6B7060','gloss'),('cab_tan_paint','9A8F78','gloss'),('cab_grey_paint','7C8584','gloss')])

# ---------------------------------------------------------------- desk, tower, door, matches
def _loose(g,x,y,z,a,seed,w=.21,h=.297,m='paper_white',curl=.02,lines=8,tilt=0.):
    """One sheet with typed lines (dashes far down, words on top)."""
    q=random.Random(seed); s=Sheet(g,(x,y,z),(math.cos(a),math.sin(a),0),(-math.sin(a)*math.cos(tilt),math.cos(a)*math.cos(tilt),math.sin(tilt)),w,h,corner(w,h,q.choice((-1,1)),q.choice((-1,1)),.09,curl),seed,.5); s.body(m,3,4)
    for k in range(lines): v=h*.36-k*h*.085; s.rule(-w*.40,v,-w*.40+w*.8*q.uniform(.5,1),v,.0016,'ink_soft')
    return s
def archive_desk():
    """Nine drawers, a green top nobody has seen for years: files, boxes, ledgers and loose paper up to the chin of whoever sits behind it (behind = +y)."""
    g=new(.55,dust=.22); L,D,H=4.2,1.4,.80; q=random.Random(21); f=(0,-1,0)
    for s in(-1,1):   # two pedestals with panels, a modesty board between them
        x=s*(L/2-.62); g.box((1.14,D-.16,H-.13),(x,0,.08+(H-.13)/2),'mahogany_wood',cut=.7); g.box((1.18,D-.12,.08),(x,0,.04),'walnut_wood',b=.012,cut=.7)
        for i in(-1,0,1): g.box((.34,.014,H-.26),(x+i*.37,-D/2+.074,.40),'mahogany_wood',b=.006); g.box((.25,.012,H-.36),(x+i*.37,-D/2+.066,.40),'walnut_wood',b=.004)
        for i in range(3): z=.20+.20*i; g.box((1.02,.020,.18),(x,D/2-.076,z),'mahogany_wood',b=.004); [g.pipe(fillet([(x+k*.28-.04,D/2-.066,z),(x+k*.28-.04,D/2-.045,z-.004),(x+k*.28+.04,D/2-.045,z-.004),(x+k*.28+.04,D/2-.066,z)],.01),.004,'brass',5) for k in(-1,1)]
    g.box((L-2.3,.022,H-.16),(0,-D/2+.12,.10+(H-.16)/2),'mahogany_wood',cut=.7); g.box((L,D,.045),(0,0,H-.0225),'mahogany_wood',b=.010,cut=.7); g.box((L-.24,D-.22,.003),(0,0,H+.0012),'leather_green',cut=.7); chips(g,(-L/2,-D/2,H),(L/2,-D/2,H),f,(0,0,1),9,.03,.010,'wood_pale',2)
    # one table of heights so that nothing lies inside something else
    cells={}; Z=H+.003
    def stack(x,y,n,kind,a=0.,sd=1,w=.24,h=.32):
        r=random.Random(sd); z=Z
        for i in range(n):
            if kind=='folder': t=r.uniform(.012,.030); m=('folder_card','paper_brown','card_grey','card_green','folder_card')[r.randrange(5)]; g.box((w,h,t*.8),(x+r.uniform(-.014,.014)+.0025*i*math.sin(sd),y+r.uniform(-.014,.014),z+t/2),m,rot=(0,0,a+r.uniform(-.10,.10)),skip='-z'); (g.box((w-.012,h-.012,t*.35),(x,y,z+t*.5),'paper_white',rot=(0,0,a+r.uniform(-.14,.14)),skip='-z+z') if r.random()<.5 else None)
            elif kind=='book': t=r.uniform(.030,.055); m=('leather_brown','leather_green','leather_black','leather_wine','book_b')[r.randrange(5)]; k=G(); k.box((w,h,t),(0,0,t/2),m,skip='-z'); a_,b_=.004,t-.004; e_=.0004; k.quad((-w/2+.006,-h/2-e_,a_),(w/2-.002,-h/2-e_,a_),(w/2-.002,-h/2-e_,b_),(-w/2+.006,-h/2-e_,b_),'paper_old'); k.quad((w/2+e_,-h/2+.002,a_),(w/2+e_,h/2-.002,a_),(w/2+e_,h/2-.002,b_),(w/2+e_,-h/2+.002,b_),'paper_old'); put(g,k,turned((x+r.uniform(-.010,.010),y+r.uniform(-.010,.010),z),a+r.uniform(-.10,.10)+(math.pi/2 if 0 else 0)))
            else: t=r.uniform(.004,.009); g.box((w*.88,h*.93,t-.0005),(x+r.uniform(-.012,.012),y+r.uniform(-.012,.012),z+t/2),('paper_white','paper_old','paper_white','paper_yellow','paper_blue')[r.randrange(5)],rot=(0,0,a+r.uniform(-.12,.12)),skip='-z')
            z+=t
        return z
    def carton(x,y,z,a,words,sd,W=.40,D_=.31,Hh=.25,lid=True):
        k=G(); k.box((W,D_,Hh),(0,0,Hh/2),'archive_carton',b=.003,skip='-z' if lid else '-z+z'); k.box((W+.012,D_+.012,.05),(0,0,Hh-.020),'archive_lid_carton',b=.003) if lid else [k.box((W-.03,.004,Hh*.93),(0,-D_/2+.03+.024*i,Hh*.53),('folder_card','paper_white','card_grey')[i%3],rot=(-.06,0,0)) for i in range(int(D_/.026))]; k.box((.09,.002,.028),(0,-D_/2-.0004,Hh*.67),'black_crackle'); card(k,0,Hh*.36,-D_/2-.0008,.25,.085,words,None,'paper_white',seed=sd,old=.25); put(g,k,turned((x,y,z),a)); return z+Hh
    # back rows (towards the visitor -y the paper leaves a gap in the middle, where two hands could lie)
    for i,x in enumerate((-1.92,-1.62,-1.32,-1.02,1.02,1.32,1.62,1.92)): n=q.randrange(14,27); stack(x,-.46+q.uniform(-.03,.03),n,('folder','book','sheet','folder')[(i*3)%4],q.uniform(-.15,.15),i+40) if i not in(1,5) else None
    zc=carton(-1.60,-.47,Z,.06,'ABEL, RUTH\n1926 -',3); carton(-1.63,-.46,zc+.006,-.09,'MARSH, HELEN\n1978 -',4); carton(1.33,-.46,Z,-.05,'COLE, THOMAS\n1923 - 1987',5); carton(1.98-.05,.42,Z,.12,'NOT SENT',6,lid=False)
    for i,(x,y) in enumerate(((-1.93,.02),(-1.62,.05),(-1.28,.08),(-.98,-.02),(-1.85,.45),(-1.50,.46),(-1.14,.47),(-.80,.46),(.98,.0),(1.30,.06),(1.62,.02),(1.93,-.04),(.84,.46),(1.18,.46),(1.52,.46))): stack(x,y,q.randrange(11,27),('sheet','folder','book','folder','sheet')[(i*2)%5],q.uniform(-.2,.2),i+70)
    for i,(x,y) in enumerate(((-.66,-.50),(.70,-.52),(-.62,.10),(.62,.12))): stack(x,y,(7,12,4,5)[i],('book','folder','book','folder')[i],(.1,-.18,.3,-.2)[i],i+90)
    # the middle: the open ledger and what he used last
    k=G(); a,b=openbook(k,.27,.37,'leather_black',.028,7,'red_worn_paint','paper_old')
    for s in(a,b): s.rule(-.122,.150,.122,.150,.0009,'ink'); [s.rule(-.122,.150-.0165*i,.122,.150-.0165*i,.0003,'ink_line') for i in range(1,19)]; s.rule(-.050 if s is a else -.060,.150,-.050 if s is a else -.060,-.150,.0004,'ink_red')
    a.type('KEPT',0,.158,.0125,'ink',mono=False,align='C',bold=.14); b.type('KEPT',0,.158,.0125,'ink',mono=False,align='C',bold=.14)
    for i,(d,t) in enumerate((('19 Oct','a child\'s left shoe'),('2 Nov','the smell of rain'),('2 Nov','R. Abel, her laugh'),('14 Nov','the name of a dog'),('14 Nov','C. Reedish, his hands'),('19 Nov','03:20'),('19 Nov','03:20'),('19 Nov','03:20'),('','it is always 03:20'))): a.hand(d,-.120,.1375-.0165*i,.0078,'ink',bold=.10,slant=.3) if d else None; a.hand(t,-.044,.1375-.0165*i,.0092,'ink',bold=.10,slant=.3)
    for i,t in enumerate(('a car with one lamp','six photographs','the way up','a father\'s chair','','and you.')): b.hand(t,-.052,.1375-.0165*i,.0092,'ink',bold=.10,slant=.3) if t else None
    put(g,k,turned((.02,-.22,Z),.05)); k=G(); k.lathe([(.034,0),(.036,.006),(.032,.040),(.016,.046),(.016,.055),(.012,.055),(.012,.030),(0,.030)],(0,0,0),'glass_dark_ink',12,cap=(1,0)); k.box((.13,.09,.012),(0,0,-.006),'oak_dark_wood',b=.004); put(g,k,turned((.40,-.05,Z+.012),.2)); k=G(); k.pipe([(0,0,0),(.05,.03,.09),(.09,.05,.20)],.0022,'butt_paper',5); k.strip([[(.05+.045*t+.014*math.sin(t*2.6)*s_,.03+.02*t-.010*math.sin(t*2.6)*s_,.09+.13*t) for s_ in(-1.4,0,.9)] for t in[i/6 for i in range(7)]],'fluff_paper'); put(g,k,turned((.40,-.05,Z+.045),.6))
    # loose sheets on top, over the edge and on the floor in front
    for i,(x,y,z,a_) in enumerate(((-.42,-.38,Z+.001,.3),(-.36,.18,Z+.001,-.5),(.42,-.40,Z+.001,-.3),(.30,.30,Z+.001,.8),(-.10,.42,Z+.001,.1),(-.18,.33,Z+.003,-.35))): _loose(g,x,y,z,a_,i+3,curl=.012)
    for i,(x,a_,m) in enumerate(((-.95,.12,'paper_old'),(.35,-.10,'paper_white'),(1.15,.2,'paper_white'),(-.25,.05,'paper_yellow'))):   # hang over the front edge
        w,h=.21,.30; c,s_=math.cos(a_),math.sin(a_); P=[(-.17,.002),(-.06,.003),(-.002,.0025),(.010,-.012),(.016,-.06),(.012+.01*i,-.15)]; g.strip([[(x+c*u-s_*(-v)*.3,-D/2-v,Z+z_) for u in(-w/2,0,w/2)] for v,z_ in P][::-1],m)
    for i in range(11): x=q.uniform(-1.9,1.9); _loose(g,x,-D/2-q.uniform(.10,.55),.004+.0016*i,q.uniform(-1.5,1.5),i+30,m=('paper_white','paper_old','paper_blue')[i%3],curl=.03,lines=5)
    crumple(g,.72,-D/2-.32,.036,.038,4); crumple(g,-1.45,-D/2-.20,.030,.032,5,'paper_yellow')
    k=G(); k.box((.62,.018,.10),(0,0,.05),'oak_dark_wood',b=.004,rot=(-.2,0,0)); s=Sheet(k,(0,-.0095,.052),(1,0,0),(0,.2,1),.58,.09); s.l=.0008; s.type('NOTHING IS LOST',0,-.017,.036,'butt_paper',mono=False,align='C',bold=.13,wob=0); k.box((.62,.05,.010),(0,.012,.005),'oak_dark_wood'); put(g,k,turned((.0,-.60,Z),0.))
    marker('at_ledger',(.02,-.22,Z+.05)); col('col_a',(L,D,.95),(0,0,.475)); done(g,'archive_desk',19000,views=('front','face'),shots=[shot('ledger',(.05,-1.05,1.75),(.05,-.2,.85)),shot('left',(-1.4,-1.9,1.5),(-1.3,-.3,.85))])
def _cabinet(g,M,m,labels,open_=(),sd=1,n=4,W=.46,D=.66):
    """Four-drawer steel filing cabinet, open drawers with folders in them."""
    k=G(); H=1.34 if n==4 else .72; q=random.Random(sd); dh=(H-.07)/n; k.box((W,D-.02,H),(0,.01,H/2),m,b=.004,cut=.7); k.box((W-.03,.004,H-.05),(0,-D/2+.018,H/2+.01),'steel_dark')
    for i in range(n):
        z=.045+dh*(i+.5); o=dict(open_).get(i,0.); y=-D/2+.010-o; k.box((W-.035,.022,dh-.016),(0,y,z),m,b=.004); k.box((.13,.018,.012),(0,y-.020,z-.01),'steel_worn',b=.003); [k.box((.012,.014,.012),(a*.055,y-.014,z-.01),'steel_worn') for a in(-1,1)]; holder(k,0,y-.011,z+.055,labels[i%len(labels)],.085,.034,seed=sd+i); k.lathe([(.007,-.004),(.007,0)],(W*.36,y-.011,z+dh*.32),'brass',7,'Y',cap=(1,0)) if i==n-1 else None
        if o:   # the box of the drawer and what is in it
            [k.box((.004,o,dh*.62),(a*(W/2-.03),y+.011+o/2,z-.03),m) for a in(-1,1)]; k.box((W-.06,o,.004),(0,y+.011+o/2,z-dh*.36),'steel_dark')
            for j in range(int(o/.022)): h_=dh*.62*q.uniform(.86,1.08); k.box((W-.09,.003+.004*q.random(),h_),(q.uniform(-.006,.006),y+.024+.022*j,z-dh*.35+h_/2),('folder_card','paper_white','folder_card','card_grey','paper_old')[q.randrange(5)],rot=(q.uniform(-.13,.03),0,0),skip='-z')
    boxchips(k,(W,D-.02,H),(0,.01,H/2),6,.022,.004,sd,m='bare_steel'); q2=random.Random(sd); [k.quad(*[(x+a,-D/2-.0019-dict(open_).get(0,0)*0,z+b) for a,b in((0,0),(.10,.02),(.10,.024),(0,.006))],'ink_shoe') for x,z in((q2.uniform(-.2,.05),q2.uniform(.1,.3)),)] if not dict(open_).get(0) else None; put(g,k,M); return H
def cabinet_tower():
    """Filing cabinets piled up to five metres, each a little further out than the one below; drawers slid open, paper comes down."""
    g=new(.6,dust=.18); Y_=(('1924','1925','1926','1927'),('A - C','D - G','H - L','M - P'),('REGRETS','REASONS','PROMISES','ANSWERS'),('1987','1987','1987','1987'),('COLE','COLE','COLE','COLE')); z=0.; x=y=0.; tx=ty=0.
    S=[((-.26,.0),'cab_olive_paint',Y_[0],[(2,.22)],.03,0.,4),((.27,.03),'cab_grey_paint',Y_[1],[(3,.34)],-.04,0.,4),((0.02,.02),'cab_tan_paint',Y_[3],[(1,.40),(3,.12)],.12,.030,4),((.09,.0),'cab_grey_paint',Y_[2],[(0,.18),(2,.45)],-.16,.055,4),((.17,-.02),'cab_olive_paint',Y_[4],[(0,.30)],.22,.085,2)]
    base=1.34; h=[0,0,base,base+1.35,base+2.70]
    for i,((dx,dy),m,lab,op,a,lean,n) in enumerate(S): M=Matrix.Translation((dx,dy,h[i]+(.006 if i>1 else 0)))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(lean,4,'Y')@Matrix.Rotation(.010*i,4,'X'); _cabinet(g,M,m,lab,op,i+3,n)
    g.box((.56,.60,.05),(.10,.02,h[2]-.0+.0),'oak_dark_wood') if 0 else None
    # books pushed under the low corners so that it does not fall (they are what holds it)
    for (x,y,zz,a,n) in((.205,-.18,h[2]+.0,.2,1),(.23,.15,h[2],.1,1),(.27,-.12,h[3]-.012,.4,2),(.30,.12,h[3]-.012,-.1,2),(.34,-.10,h[4]-.018,.3,3),(.36,.12,h[4]-.018,.1,3)):
        for j in range(n): g.box((.15,.20,.017),(x+.02*j,y,zz+.010+.0175*j),('leather_wine','leather_green','leather_brown')[(j+n)%3],rot=(0,.03*n,a+.2*j),b=.002)
    zt=h[4]+.74; k=G(); k.box((.40,.31,.24),(0,0,.12),'archive_carton',b=.003); k.box((.412,.322,.05),(0,0,.22),'archive_lid_carton',b=.003); card(k,0,.09,-.1558,.20,.05,'MAREN, 9',None,'paper_old',seed=2); put(g,k,turned((.20,.0,zt),.3,-.0,.08)); [g.box((.22,.30,.012),(.19+.01*i,.02,zt+.262+.0125*i),('folder_card','paper_old','card_grey')[i%3],rot=(0,.08,.3+.2*i)) for i in range(5)]
    q=random.Random(6)
    for (x,y,z0,a) in((.10,-.75,h[3]+.70,.2),(-.05,-.66,h[2]+.40,-.3),(.36,-.50,h[1]+1.16,.1),(.22,-.52,h[4]+.10,.4)):   # sheets that hang out of the drawers
        w=.20; c,s_=math.cos(a),math.sin(a); P=[(.08,.03),(.0,.035),(-.012,.02),(-.018,-.06),(-.010,-.18),(-.03,-.26)]; g.strip([[(x+c*u-s_*v*0,y+v+s_*u,z0+zz) for u in(-w/2,0,w/2)] for v,zz in P][::-1],('paper_white','paper_old','paper_blue')[q.randrange(3)])
    for i in range(12): a=q.uniform(0,6.28); r=q.uniform(.45,.95); _loose(g,.1+r*math.cos(a)*.9,-.30-abs(r*math.sin(a))*.7,.004+.0015*i,q.uniform(-2,2),i+8,m=('paper_white','paper_old','paper_yellow')[i%3],curl=.04,lines=4)
    col('col_a',(1.0,.70,2.7),(0,.02,1.35)); done(g,'cabinet_tower',16000,views=('front','face'),shots=[shot('mid',(.9,-2.4,2.2),(.05,0,2.3))])
def door_alone():
    """A house door in its frame, standing by itself: six panels, white paint gone yellow, a brass knob, light behind it."""
    g=new(.4,dust=.12,low=.15); W,H,t=.93,2.03,.042; l=G(); s=.105; joinery(l,W,H,t,[(-W/2+s,-.045,1.60,H-s,'panel'),(.045,W/2-s,1.60,H-s,'panel'),(-W/2+s,-.045,.93,1.51,'panel'),(.045,W/2-s,.93,1.51,'panel'),(-W/2+s,-.045,.20,.78,'panel'),(.045,W/2-s,.20,.78,'panel')],'door_white_plastic',cut=.5,z0=.012)
    doorknob(l,W/2-.062,.98,t); hinges(l,W,t,(.25,1.02,1.80),'brass'); [chips(l,(a*W/2,y*t/2,.1),(a*W/2,y*t/2,1.95),(0,y,0),(a,0,0),6,.015,.002,'wood_pale',a+y+4) for a in(-1,1) for y in(-1,1)]; q=random.Random(5); [scuffs(l,q,5,-.3,.2,(.15,.22,.86),y*t/2,y) for y in(-1,1)]
    # height marks of a growing child, pencil on the white paint
    s_=hung(l,-W/2+.052,1.06,-t/2-.0004,0,.10,1.2); s_.l=.0003
    for z,tx in((.96,'4'),(1.03,'5'),(1.09,'6'),(1.155,'7'),(1.21,'8'),(1.265,'9')): v=z-1.06; s_.ink([(-.040,v),(.012,v+.001)],.0014,'ink_soft'); s_.hand(tx,.020,v-.005,.0125,'ink_soft',bold=.10,wob=.5)
    s_.hand('M.',-.038,.225,.0135,'ink_soft',bold=.10)
    m='door_white_plastic'; ow,oh=.97,2.052   # frame: jambs with a stop, architrave, head, threshold
    for a in(-1,1): g.box((.032,.13,oh),(a*(ow/2+.004),0,oh/2),m,cut=.7); g.box((.014,.030,oh-.02),(a*(ow/2-.018),.040,oh/2),m,cut=.7); [g.box((.075,.018,oh+.06),(a*(ow/2+.040),y*.070,(oh+.06)/2),m,b=.004,cut=.7) for y in(-1,1)]; g.box((.095,.022,.16),(a*(ow/2+.044),-.072,.08),m,b=.004)
    g.box((ow+.07,.13,.032),(0,0,oh+.014),m); g.box((ow-.02,.030,.014),(0,.040,oh-.008),m); [g.box((ow+.20,.024,.10),(0,y*.072,oh+.075),m,b=.005) for y in(-1,1)]; g.box((ow+.24,.17,.020),(0,0,oh+.134),m,b=.006); g.box((ow+.02,.14,.022),(0,0,.006),'oak_wood',b=.005)
    aged(lambda p,n,su,c: lerp(c,(c[0]*.80,c[1]*.68,c[2]*.46),max(0,min(.7,.35+nz(p.x*2,p.z*2)*.6))) if su==19 else None); L=G(); L.quad((-ow/2+.02,.052,.017),(ow/2-.02,.052,.017),(ow/2-.02,.052,oh),(-ow/2+.02,.052,oh),'white_glow'); part(L,'light',(0,.052,oh/2)); part(l,'leaf',(-W/2,0,0))
    marker('at_light',(0,.3,1.2)); col('col_l',(.12,.17,2.1),(-(ow/2+.04),0,1.05)); col('col_r',(.12,.17,2.1),(ow/2+.04,0,1.05)); done(g,'door_alone',7000,views=('front','back'),shots=[shot('marks',(-.30,-.80,1.15),(-.33,0,1.12))])
def matches():
    """Wooden match box, half open; one burnt match beside it."""
    g=new(.05,low=0,dust=.12); L,W,H,t=.053,.036,.0155,.0009
    g.box((L,W,t),(0,0,t/2),'match_box_paper'); g.box((L,W,t),(0,0,H-t/2),'match_box_paper'); [g.box((L,t,H-2*t),(0,s*(W/2-t/2),H/2),'match_box_paper') for s in(-1,1)]; [g.box((L-.003,.0003,H-.004),(0,s*(W/2+.0001),H/2),'wax_brown_ink') for s in(-1,1)]; ox=.027; [g.quad((x,-W/2-.00035,.004),(x+.010,-W/2-.00035,.0055),(x+.010,-W/2-.00035,.0060),(x,-W/2-.00035,.0045),'butt_paper') for x in(-.018,-.004,.009)]
    k=.0008; w=W-2*t-.0008; h=H-2*t-.0010; g.box((L,w,k),(ox,0,t+k/2+.0003),'pine_wood'); [g.box((L,k,h),(ox,s*(w/2-k/2),t+h/2),'pine_wood') for s in(-1,1)]; [g.box((k,w,h),(ox+s*(L/2-k/2),0,t+h/2),'pine_wood') for s in(-1,1)]
    q=random.Random(4)
    for i in range(16): y=-w/2+.0035+(w-.007)*(i%8)/7; z=t+.0024+.0028*(i//8)+q.uniform(0,.0008); a=q.uniform(-.03,.03); m_=G(); m_.box((.0445,.0019,.0019),(0,0,0),'pine_wood',skip=''); m_.lathe([(0,.0205),(.0014,.0210),(.0017,.0228),(.0012,.0246),(0,.0250)],(0,0,0),'match_red_ink',6,'X'); put(g,m_,turned((ox+q.uniform(-.0015,.0005),y,z),a))
    s=flat(g,0,0,H,0,L,W,None,3,.6); s.l=.0002; s.rect(-L/2+.0015,-W/2+.0015,L/2-.0015,W/2-.0015,'match_blue_paper',.0002); s.l=.0004; s.frame(-L/2+.003,-W/2+.003,L/2-.003,W/2-.003,.0004,'match_box_paper'); s.type('SAFETY',-.0195,.0060,.0058,'paper_white',mono=False,bold=.16,wob=0); s.type('MATCHES',-.0195,-.0025,.0058,'paper_white',mono=False,bold=.16,wob=0); s.type('KEEP DRY',-.0195,-.0110,.0032,'match_box_paper',mono=False,bold=.15,wob=0)
    s.fill([(.017,-.011),(.0205,-.007),(.0195,-.001),(.0165,.008),(.0155,.002),(.0135,-.001),(.0130,-.007)],'sticker_yellow_paint',.0004); s.fill([(.0170,-.010),(.0188,-.007),(.0168,.001),(.0150,-.006)],'match_red_ink',.0006); tape(g,(-L/2+.0025,-W/2+.004,H+.0008),(1,0,0),(0,1,0),.004,.007,'match_box_paper')
    m_=G(); m_.box((.028,.0019,.0019),(-.006,0,.001),'pine_wood'); m_.pipe([(.008,0,.001),(.016,.0006,.0016),(.024,.0002,.0028)],.0010,'smoke_ink',5); put(g,m_,turned((.004,-.034,0),.35)); done(g,'matches',1500,ground=True,views=('desk','front'))

# ---------------------------------------------------------------- the family
def photo_family():
    """Framed colour print 40 x 30, about 1957, gone red with the years: father, mother, a girl of nine before a white house. `girl` looks out of the picture; `girl_turned` is the same girl from behind."""
    g=new(.10,dust=.10,low=0); W,H,F=.40,.30,.026; g.box((W-.01,.010,H-.01),(0,-.006,0),'walnut_wood')
    for s in(-1,1):   # moulded frame, mitred
        for (a,b) in(((-W/2,s*H/2),(W/2,s*H/2)),((s*W/2,-H/2),(s*W/2,H/2))):
            hz=a[1]==b[1]; o=lambda p,d,y:((p[0]-math.copysign(d,p[0]),y,p[1]-math.copysign(d,p[1]))); rows=[[o(a,d,y),o(b,d,y)] for d,y in((0,-.001),(0,-.014),(.004,-.019),(.012,-.021),(.018,-.016),(F-.003,-.015),(F,-.011))]; g.strip(rows if (s<0)==hz else [r[::-1] for r in rows],'walnut_wood'); r2=[[o(a,d,y-.0006),o(b,d,y-.0006)] for d,y in((F-.0045,-.015),(F-.0005,-.0125))]; g.strip(r2 if (s<0)==hz else [r[::-1] for r in r2],'gold_brass')
    y0=-.0112; m=hung(g,0,0,y0,0,W-2*F+.004,H-2*F+.004,None,3,.35); m.body('paper_white'); w,h=.306,.206; s=hung(g,0,0,y0-.0004,0,w,h,None,2,.1); s.l=.0003
    def fade(c,k=1.): lu=.30*c[0]+.56*c[1]+.14*c[2]; c=[.62*a+.38*b for a,b in zip((lu*1.10,lu*.95,lu*.72),c)]; return (min(1,(.045+c[0]*.97)*k),(.034+c[1]*.93)*k,(.024+c[2]*.84)*k)   # an old print: most of the colour is gone, the rest leans to brown
    grain=lambda u,v:1+.10*(nz(u*900,v*900)); FX=lambda f:lambda u,v:fade(f(u,v),1-.35*(abs(u)/(w/2))**4-.25*(abs(v)/(h/2))**4)
    def bg(u,v):
        hz=-.012+.004*math.sin(u*30)
        if v>hz: t=(v-hz)/(h/2-hz); return (.50-.16*t+.10*nz(u*20,v*30),.60-.10*t+.08*nz(u*20,v*30),.70+.02*t)
        return (.20+.10*nz(u*90,v*160),.30+.12*nz(u*70,v*150),.09)
    grid(s,-w/2,-h/2,w/2,h/2,16,12,FX(bg)); P_=lambda ps,c,l:poly(s,ps,fade(c),l); L=.0006
    # the house: clapboard, porch, a window, a door; a tree at the right
    P_([(-w/2,-.020),(.050,-.020),(.050,.062),(-w/2,.062)],(.74,.73,.68),L); [pline(s,[(-w/2,-.014+.0085*k),(.050,-.014+.0085*k)],.0007,fade((.52,.52,.50)),L+.0002) for k in range(9)]; P_([(-w/2,.060),(.062,.060),(.030,.1025),(-w/2,.1025)],(.20,.13,.11),L+.0002); P_([(-.135,.004),(-.105,.004),(-.105,.046),(-.135,.046)],(.10,.13,.16),L+.0003); [pline(s,q_,.0016,fade((.82,.81,.76)),L+.0005) for q_ in([(-.135,.004),(-.105,.004),(-.105,.046),(-.135,.046),(-.135,.004)],[(-.12,.004),(-.12,.046)],[(-.135,.025),(-.105,.025)])]; P_([(-.016,-.020),(.014,-.020),(.014,.046),(-.016,.046)],(.24,.09,.07),L+.0003); P_([(.012,.012),(.0135,.012),(.0135,.0145),(.012,.0145)],(.8,.6,.2),L+.0005)
    P_([(.105,-.024),(.114,-.024),(.112,.05),(.107,.05)],(.12,.08,.05),L); [blob(s,[(cx+r*math.cos(a)*(1+.16*nz(a*3,cx*90)),cy+r*.8*math.sin(a)*(1+.16*nz(a*3,cy*90))) for a in[k*.4488 for k in range(14)]],FX(lambda u,v:(.13+.10*nz(u*110,v*110),.21+.13*nz(u*110,v*110),.07)),None,2,L+.0002+.0002*i) for i,(cx,cy,r) in enumerate(((.110,.070,.034),(.134,.058,.020),(.088,.058,.020)))]
    skin=(.72,.50,.37)
    def lit(u,cx,sw): x=(u-cx)/sw; return max(.10,1.24-.36*x-.62*max(0,x)**2-.55*max(0,-x-.70))   # the sun stands on the left
    def torso(t,cx,top,sw,bot,c,l,fold=.2,waist=None,hem=1.0):
        a=sw/.040; H=[(.90 if waist is None else hem,None)]+([(.86,-.060)] if waist is None else [(waist+(hem-waist)*.55,(bot-top)/a*.80),(waist,(bot-top)/a*.62)])+[(.90,-.036),(.94,-.022),(.84,-.0115),(.62,-.0060),(.40,-.0025),(.18,.0015)]; O=[(cx-sw*x,bot if y is None else top+y*a) for x,y in H]+[(cx+sw*x,bot if y is None else top+y*a) for x,y in H[::-1]]
        blob(t,O,lambda u,v:fade(tuple(x*grain(u,v)*(lit(u,cx,sw)+fold*nz(u*190,v*60,cx*9)-.30*max(0,1-(top-v)/.010)*(abs(u-cx)<.013)-(.22*math.exp(-((v-(top+(bot-top)*.62))/.004)**2) if waist else 0)) for x in c)),(cx,(top+bot)/2),7,l)
    def arm(t,cx,top,sw,bot,e,c,l,out=1.20,wide=.36,cuff=None,skin_=None):
        """Sleeve from the shoulder down, e = side; below `cuff` the bare arm."""
        a=sw/.040; X=lambda v:.80+(out-wide*.5-.80)*min(1,max(0,(top-.012*a-v)/(top-.012*a-bot))); W_=lambda v:wide*(1.05-.22*min(1,max(0,(top-v)/(top-bot)))); vs=[bot+(top-.034*a-bot)*k/5 for k in range(6)]
        def sleeve(vs,c,w,cap,l):
            O=[(cx+e*sw*(X(v)+W_(v)*w*.5),v) for v in vs]+([(cx+e*sw*1.08,top-.022*a),(cx+e*sw*.99,top-.0135*a),(cx+e*sw*.84,top-.0085*a),(cx+e*sw*.70,top-.0085*a),(cx+e*sw*.62,top-.020*a)] if cap else [])+[(cx+e*sw*(X(v)-W_(v)*w*.5),v) for v in vs[::-1]]
            def cl(u,v): x=(abs(u-cx)/sw-X(v))/(W_(v)*w*.5)*e; k=1.10-.34*x-.40*max(0,x)**2-.30*max(0,-e*x-.55)-(.18 if e>0 else 0); return fade(tuple(q*grain(u,v)*max(.12,k+.16*nz(u*200,v*70,e)) for q in c))
            blob(t,O,cl,None,4,l)
        if cuff is None: sleeve(vs,c,1.,True,l)
        else: sleeve([bot+(top-cuff-bot)*k/4 for k in range(5)],skin_,.74,False,l); sleeve([top-cuff,top-cuff+.004,top-.034*a] if cuff>.040*a else [top-cuff],c,1.12,True,l+.0003)
    # father: shirt, tie, cardigan
    fx,fy=-.056,.046; R=.0172; l=L+.0012; fc=fy; fy+=.0080; [arm(s,fx,fy-.028,.040,-h/2,e,(.19,.23,.20),l-.0003 if e<0 else l+.0001) for e in(-1,1)]; torso(s,fx,fy-.028,.040,-h/2,(.20,.24,.21),l); P_([(fx-.0125,fy-.028),(fx+.0125,fy-.028),(fx+.003,fy-.080),(fx-.003,fy-.080)],(.78,.77,.72),l+.0002); P_([(fx-.0032,fy-.032),(fx+.0032,fy-.032),(fx+.0042,fy-.066),(fx,fy-.073),(fx-.0042,fy-.066)],(.30,.10,.09),l+.0004); P_([(fx-.0078,fy-.034),(fx+.0078,fy-.034),(fx+.0072,fy-.012),(fx-.0072,fy-.012)],tuple(x*.62 for x in skin),l+.0005); [P_([(fx+e*.0125,fy-.0275),(fx+e*.0075,fy-.0245),(fx,fy-.0335),(fx+e*.0062,fy-.0405)],(.84,.83,.78),l+.0007) for e in(-1,1)]; [P_([(fx+.0055*0-.0030,fy-.085-.012*k),(fx-.0010,fy-.085-.012*k),(fx-.0010,fy-.083-.012*k),(fx-.0030,fy-.083-.012*k)],(.08,.06,.05),l+.0004) for k in range(4)]; fy=fc; s.l=l+.0009; sk=tuple(fade(skin)); face(s,fx,fy+.004,R,sk,fade((.12,.08,.055)),'side',.30,.8,det=1.,esc=.80)
    # mother: blue dress, waved hair
    mx,my=.060,.030; l=L+.0014; mc=my; my+=.0080; [arm(s,mx,my-.026,.034,-h/2,e,(.24,.34,.48),l+.0001,1.24,.32,.040,tuple(x*.95 for x in skin)) for e in(-1,1)]; torso(s,mx,my-.026,.034,-h/2,(.24,.34,.48),l,.24,.66,1.02); P_([(mx-.0215,-.0478),(mx+.0215,-.0478),(mx+.0218,-.0520),(mx-.0218,-.0520)],(.12,.15,.20),l+.0002); P_([(mx-.0068,my-.032),(mx+.0068,my-.032),(mx+.0060,my-.010),(mx-.0060,my-.010)],tuple(x*.66 for x in skin),l+.0004); P_([(mx-.0110,my-.0262),(mx+.0110,my-.0262),(mx,my-.0420)],tuple(x*.92 for x in skin),l+.0003); [P_([(mx+e*.0140,my-.0255),(mx+e*.0085,my-.0240),(mx,my-.0425),(mx+e*.0068,my-.0460)],(.80,.79,.74),l+.0005) for e in(-1,1)]; [P_([(mx+.0045*math.cos(a)*.4+(-.012+.004*k),my-.0300-.0045*math.sin(k*.52)*1.6+.0016*math.sin(a)) for a in[j*1.05 for j in range(6)]],(.86,.84,.78),l+.0008) for k in range(7)]; my=mc; s.l=l+.0009; face(s,mx,my+.004,.0158,fade((.76,.54,.42)),fade((.24,.12,.06)),'wave',.12,1.,det=1.,esc=.82)
    m.l=.0006; m.type('JULY 1957',w/2-.002,-h/2-.0135,.0075,'ink_soft',align='R',bold=.13)
    lh=L+.0066; P_([(-.041,-.069),(-.031,-.074),(-.0205,-.0545),(-.0285,-.0495)],(.17,.21,.18),lh-.0006); P_([(-.0290,-.0502),(-.0205,-.0552),(-.0185,-.0520),(-.0270,-.0470)],(.80,.79,.74),lh-.0003); blob(s,smooth_closed([(-.0268,-.0480),(-.0190,-.0530),(-.0120,-.0500),(-.0085,-.0455),(-.0125,-.0425),(-.0190,-.0405),(-.0255,-.0425)],2),lambda u,v:fade(tuple(x*(1.08+18*(u+.018)*-1) for x in skin)),None,2,lh); [pline(s,[(-.0175+.0004*k,-.0438-.0022*k),(-.0092+.0006*k,-.0452-.0016*k)],.0005,fade(tuple(x*.5 for x in skin)),lh+.0003) for k in range(4)]
    # the girl, two ways; her hand is in her father's
    gx,gy=.004,-.022; D=(.62,.17,.15)
    for nm,back in(('girl',0),('girl_turned',1)):
        n=G(); t=hung(n,0,0,y0-.0004,0,w,h,None,2,.1); l=L+.0046; [arm(t,gx,gy-.0165,.0255,-h/2,e,D,l+.0001,1.28,.34,.020,tuple(x*.98 for x in skin)) for e in(-1,1)]; torso(t,gx,gy-.0165,.0255,-h/2,D,l,.22,.70,1.20); fd=lambda ps,c,k:poly(t,ps,fade(c),k)
        [pline(t,[(gx-.0178,gy-.0165-(.103+gy-.0165)*.62+k),(gx+.0178,gy-.0165-(.103+gy-.0165)*.62+k)],.0009,fade((.80,.74,.66)),l+.0003) for k in(0,-.0035)]
        if not back:
            fd([(gx-.0058,gy+.0062-.030),(gx+.0058,gy+.0062-.030),(gx+.0050,gy+.0062-.010),(gx-.0050,gy+.0062-.010)],tuple(x*.62 for x in skin),l+.0003); [fd([(gx+e*.0140,gy+.0062-.0240),(gx+e*.0058,gy+.0062-.0205),(gx,gy+.0062-.0290),(gx+e*.0070,gy+.0062-.0345)],(.86,.84,.78),l+.0004) for e in(-1,1)]; t.l=l+.0007; face(t,gx,gy+.002,.0150,fade((.80,.57,.44)),fade((.13,.075,.045)),'bob',0.,.9,det=1.,esc=.82); fd([(gx+.0085,gy+.0195),(gx+.0150,gy+.0235),(gx+.0160,gy+.0165),(gx+.0095,gy+.0175)],(.75,.72,.66),l+.0030); fd([(gx+.0085,gy+.0195),(gx+.0035,gy+.0245),(gx+.0015,gy+.0185),(gx+.0080,gy+.0172)],(.75,.72,.66),l+.0030)
        else:   # from behind: the parting runs down the back of the head, buttons down the dress, a bow at the waist
            fd([(gx-.0058,gy+.0062-.030),(gx+.0058,gy+.0062-.030),(gx+.0050,gy+.0062-.010),(gx-.0050,gy+.0062-.010)],tuple(x*.50 for x in skin),l+.0003); [fd([(gx+e*.0150,gy+.0062-.0235),(gx+e*.0045,gy+.0062-.0205),(gx+e*.0006,gy+.0062-.0235),(gx+e*.0008,gy+.0062-.0315),(gx+e*.0090,gy+.0062-.0335)],(.84,.82,.76),l+.0004) for e in(-1,1)]; [fd([(gx+.0011*math.cos(a),gy+.0062-.0385-.0085*k+.0011*math.sin(a)) for a in[j*1.05 for j in range(6)]],(.88,.86,.80),l+.0005) for k in range(5)]; R=.0150; F=lambda x,y:(gx+x*R,gy+.002+y*R)
            hc=(.13,.075,.045); O=smooth_closed([F(*p) for p in((-1.18,-.95),(-1.30,.1),(-1.18,1.0),(-.55,1.60),(.55,1.60),(1.18,1.0),(1.30,.1),(1.18,-.95),(.55,-1.12),(-.55,-1.12))],3); blob(t,O,lambda u,v:fade(tuple(x*(.60+.95*max(0,math.exp(-(((u-gx)/R+.35)/.45)**2-(((v-gy)/R-.75)/.45)**2))+.35*nz((u-gx)*420,v*40)-.25*max(0,(u-gx)/R-.2)) for x in hc)),(gx,gy+.006),6,l+.0008); [pline(t,[F(x*.35,1.45),F(x*.85,.6),F(x*1.0,-.2),F(x*.95,-1.02)],.00045,fade(tuple(q_*1.7 for q_ in hc)),l+.0012) for x in(-.95,-.6,-.28,.05,.36,.68,.98)]; [fd([(gx+e*.001,gy-.0660),(gx+e*.0120,gy-.0600),(gx+e*.0125,gy-.0715)],(.80,.74,.66),l+.0007) for e in(-1,1)]; fd([(gx-.0022,gy-.0635),(gx+.0022,gy-.0635),(gx+.0022,gy-.0685),(gx-.0022,gy-.0685)],(.70,.64,.56),l+.0009)
        part(n,nm)
    chips(g,(-W/2,-.014,H/2),(W/2,-.014,H/2),(0,-1,0),(0,0,1),4,.008,.002,'wood_pale',1); show_only('girl' if os.environ.get('TURN') else 'girl_turned'); done(g,'photo_family',9500,wall=True,views=('face','front'),shots=[shot('close',(0,-.30,-.01),(0,0,-.01))])

# ---------------------------------------------------------------- the clock
def clock_tall():
    """Long-case clock, 2.0 m: plinth on bracket feet, narrow trunk with a glazed door (pendulum and weights), hood with pillars and an arched top. Hands: rotation 0 is twelve o'clock."""
    g=new(.35,dust=.22); m='mahogany_wood'; md='walnut_wood'; q=random.Random(4)
    for x in(-1,1):   # feet
        g.box((.10,.022,.07),(x*.185,-.128,.035),m,b=.006); g.box((.022,.09,.07),(x*.224,-.09,.035),m,b=.006); g.box((.03,.03,.07),(x*.21,.11,.035),m)
    g.box((.48,.27,.020),(0,0,.080),m,b=.006); g.box((.45,.25,.37),(0,0,.275),m,b=.004,cut=.5); g.box((.34,.010,.27),(0,-.128,.275),md,b=.004); [g.box((.36,.014,.018),(0,-.128,.275+s*.14),m,b=.004) for s in(-1,1)]; [g.box((.018,.014,.28),(s*.175,-.128,.275),m,b=.004) for s in(-1,1)]; g.box((.42,.245,.022),(0,0,.470),m,b=.008); g.box((.38,.225,.018),(0,0,.490),m,b=.006)
    # trunk: a box open at the front, door frame with glass
    z0,z1=.50,1.36; zc,h=(z0+z1)/2,z1-z0; [g.box((.018,.20,h),(s*.151,0,zc),m,cut=.6) for s in(-1,1)]; g.box((.30,.012,h),(0,.094,zc),md,cut=.6); [g.box((.045,.020,h),(s*.1375,-.092,zc),m,b=.003,cut=.6) for s in(-1,1)]; g.box((.23,.020,.07),(0,-.092,z0+.035),m,b=.003); g.box((.23,.020,.06),(0,-.092,z1-.03),m,b=.003)
    dz0,dz1=z0+.075,z1-.065; [g.box((.036,.018,dz1-dz0),(s*.094,-.103,(dz0+dz1)/2),m,b=.004,cut=.6) for s in(-1,1)]; [g.box((.152,.018,.040),(0,-.103,z),m,b=.004) for z in(dz0+.02,dz1-.02)]; g.lathe([(.008,-.004),(.011,0)],(.094,-.112,.98),'brass',10,'Y',cap=(1,0)); g.box((.003,.001,.010),(.094,-.1165,.979),'black_crackle'); [g.lathe([(.005,z-.022),(.005,z+.022)],(-.114,-.108,0),'brass',7,cap=(1,1)) for z in(dz0+.08,dz1-.08)]
    [g.lathe([(.013,z0+.06),(.0155,z0+.075),(.0125,z0+.085),(.0125,z1-.085),(.0155,z1-.075),(.013,z1-.06)],(s*.156,-.096,0),md,9,cap=(1,1)) for s in(-1,1)]
    # weights on their lines
    for x,zt in((-.052,.88),(.052,1.02)): g.pipe([(x,.030,z1),(x,.030,zt+.13)],.0012,'steel_worn',4); g.lathe([(0,zt-.13),(.021,zt-.127),(.0225,zt-.12),(.0225,zt+.08),(.018,zt+.092),(.005,zt+.10),(.005,zt+.13)],(x,.030,0),'brass',14)
    # hood
    g.box((.40,.235,.020),(0,0,1.370),m,b=.007); g.box((.46,.26,.022),(0,0,1.392),m,b=.008); hz0,hz1=1.403,1.815; hc=(hz0+hz1)/2; hh=hz1-hz0; [g.box((.018,.225,hh),(s*.196,.0,hc),m) for s in(-1,1)]; g.box((.38,.012,hh+.05),(0,.106,hc+.02),md); fy=-.108
    cz=1.600; R=.142
    ar=lambda x:hz1+.055*math.cos(math.pi*x/.42)**1 if abs(x)<.21 else hz1   # arched front
    X=[-.200+.40*i/20 for i in range(21)]
    # face frame with a round opening
    O=[]; I=[]
    for i in range(40): a=2*math.pi*i/40+math.pi/4; c,s=math.cos(a),math.sin(a); I.append((R*c,fy,cz+R*s)); k=1/max(abs(c),abs(s)); px,pz=.170*k*c,.170*k*s; O.append((px,fy,cz+pz))
    g.strip([O+[O[0]],I+[I[0]]],m); g.strip([[(x,y+.0,z) for x,y,z in I+[I[0]]],[(x*.965,y+.022,cz+(z-cz)*.965) for x,y,z in I+[I[0]]]],'gold_brass')
    g.quad((-.20,fy,hz0),(.20,fy,hz0),(.20,fy,cz-.170),(-.20,fy,cz-.170),m); [g.quad((min(s*.17,s*.2),fy,cz-.17),(max(s*.17,s*.2),fy,cz-.17),(max(s*.17,s*.2),fy,cz+.17),(min(s*.17,s*.2),fy,cz+.17),m) for s in(-1,1)]; g.strip([[(x,fy,cz+.17) for x in X],[(x,fy,ar(x)+.03) for x in X]],m)
    prof=[(-.012,0),(-.012,.018),(-.030,.030),(-.034,.050),(-.020,.056),(.12,.056)]; g.strip([[(x*(.205-min(d,0))/.2,fy+d,ar(x)+.02+z) for x in X] for d,z in prof],md); [g.strip([[(s*(.205-d*(1 if d<0 else 0)),y,hz1+.02+z) for y in(fy+min(d,0),.112)][::s] for d,z in prof[:5]],md) for s in(-1,1)]; g.strip([[(x,.112,hz0) for x in X],[(x,.112,ar(x)+.076) for x in X]][::-1],md); g.strip([[(x,fy+.118,ar(x)+.076) for x in X],[(x,.112,ar(x)+.076) for x in X]],md)
    [g.lathe([(.017,hz0),(.017,hz0+.014),(.0125,hz0+.022),(.0135,hz0+.05),(.0115,hz1-.045),(.0170,hz1-.030),(.0170,hz1-.005)],(s*.190,fy-.018,0),md,10,cap=(1,1)) for s in(-1,1)]; g.lathe([(.010,0),(.018,.008),(.024,.026),(.018,.044),(.006,.052),(.004,.072),(0,.078)],(0,-.09,ar(0)+.072),'gold_brass',11,cap=(1,0)); [g.lathe([(.008,0),(.014,.006),(.019,.020),(.013,.034),(0,.046)],(s*.185,-.09,hz1+.074),'gold_brass',10,cap=(1,0)) for s in(-1,1)]
    # dial
    dy=fy+.022; k=hung(g,0,cz,dy-.0,0,.27,.27); g.lathe([(0,0),(.02,0),(.08,0),(.139,0)],(0,dy,cz),'china_dial',40,'Y'); k.l=.0008; g.lathe([(R*.965,-.0005),(R*.93,-.0005)][::1],(0,dy,cz),'gold_brass',40,'Y')
    def arc(r,t,mm): k.ink([(r*math.cos(2*math.pi*j/48),r*math.sin(2*math.pi*j/48)) for j in range(49)],t,mm)
    arc(.122,.0010,'ink'); arc(.115,.0008,'ink'); arc(.078,.0009,'ink'); [k.ink([(.115*math.cos(a),.115*math.sin(a)),(.122*math.cos(a),.122*math.sin(a))],.0011 if j%5 else .0030,'ink') for j,a in enumerate([j*math.pi/30 for j in range(60)])]
    for i,t in enumerate('XII I II III IIII V VI VII VIII IX X XI'.split()):   # Roman numerals, feet to the middle
        a=math.pi/2-i*math.pi/6; ux,uy=math.cos(a),math.sin(a); tx_,ty=uy,-ux; wd={'I':.0060,'V':.0125,'X':.0125}; tot=sum(wd[c] for c in t); u=-tot/2; Pt=lambda u_,r:(ux*r+tx_*u_,uy*r+ty*u_)
        for c in t:
            w=wd[c]; r0,r1=.083,.110
            if c=='I': k.ink([Pt(u+w/2,r0),Pt(u+w/2,r1)],.0026,'ink')
            elif c=='V': k.ink([Pt(u+.0015,r1),Pt(u+w/2,r0)],.0030,'ink'); k.ink([Pt(u+w/2,r0),Pt(u+w-.0015,r1)],.0014,'ink')
            else: k.ink([Pt(u+.0015,r1),Pt(u+w-.0015,r0)],.0030,'ink'); k.ink([Pt(u+.0015,r0),Pt(u+w-.0015,r1)],.0014,'ink')
            u+=w
        k.ink([Pt(-tot/2,.110),Pt(tot/2,.110)],.0009,'ink'); k.ink([Pt(-tot/2,.083),Pt(tot/2,.083)],.0009,'ink')
    k.type('T. COLE',0,-.048,.0085,'ink',mono=False,align='C',bold=.12,wob=0); k.type('MENDED 1962',0,-.060,.0048,'ink_soft',mono=False,align='C',bold=.13,wob=0); [k.ink([(.009*j*s,.040+.010*math.sin(j)),(.009*(j+1)*s,.040+.010*math.sin(j+1))],.0012,'china_gold_ink') for j in range(5) for s in(-1,1)]; g.lathe([(.0035,-.0010),(.0028,-.006)][::-1],(.050,dy,cz-.030),'ink_soft',8,'Y',cap=(1,0)); g.lathe([(.0035,-.0010),(.0028,-.006)][::-1],(-.050,dy,cz-.030),'ink_soft',8,'Y',cap=(1,0))
    def hand_(L_,w,y,nm,spade):
        n=G(); P=[(-.0022*w,-.018),(.0022*w,-.018),(.0016*w,L_*.52)]+([(.0090,L_*.62),(.0085,L_*.72),(.0015,L_*.80)] if spade else [(.0048,L_*.60),(.0010,L_*.70)])+[(0,L_)]; P=P+[(-a,b) for a,b in P[-2:1:-1]]; N=len(P); n.add([(a,y,cz+b) for a,b in P]+[(a,y+.0014,cz+b) for a,b in P],[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(i,i+N,(i+1)%N+N,(i+1)%N) for i in range(N)],'ink'); n.lathe([(.0075,-.0012),(.0085,.0014)] if 1 else 0,(0,y,cz),'ink',12,'Y',cap=(1,0)); part(n,nm,(0,y,cz))
    hand_(.072,1.3,dy-.0050,'hand_h',True); hand_(.112,1.,dy-.0085,'hand_m',False); g.lathe([(.0035,-.0125),(.0045,-.010),(.0045,0)],(0,dy,cz),'gold_brass',9,'Y',cap=(1,0))
    # pendulum, hangs from inside the hood
    py=-.045; pz=1.46; n=G(); n.box((.010,.0015,.60),(0,py,pz-.30),'oak_wood'); n.lathe([(0,-.016),(.030,-.0135),(.050,-.005),(.053,0),(.050,.005),(.030,.0135),(0,.016)],(0,py,pz-.64),'brass_bright',24,'Y'); n.box((.012,.003,.10),(0,py,pz-.64),'brass'); n.lathe([(.007,pz-.715),(.007,pz-.703)],(0,py,0),'brass',8,cap=(1,1)); part(n,'pendulum',(0,py,pz))
    aged(lambda p,nn,su,c: lerp(c,(c[0]*1.6,c[1]*1.4,c[2]*1.2),max(0,min(.45,.7*math.exp(-((p.x-.094)/.05)**2-((p.z-.98)/.12)**2)))) if su==5 and p.y<-.09 else None); chips(g,(-.225,-.125,.10),(-.225,-.125,.44),(0,-1,0),(-1,0,0),5,.012,.004,'wood_pale',2); [scuffs(g,q,4,-.2,.1,(.12,.20),-.125,-1,('wood_pale','wood_dark'))]
    marker('at_dial',(0,fy-.02,cz)); col('col_a',(.48,.28,1.95),(0,0,.975)); done(g,'clock_tall',11000,views=('front','face'),shots=[shot('dial',(.12,-.62,1.68),(0,0,1.62)),shot('trunk',(.15,-.85,1.05),(0,0,.95))])

# ---------------------------------------------------------------- the kitchen
def home_table():
    """Chrome and laminate kitchen table of the 1950s, laid for three. The plate at the front is turned over."""
    g=new(.3,dust=.06,low=.05); W,D,Z=1.22,.80,.755; m='chrome_bright'
    O=rloop(W,D,.09,Z,k=6); g.add(O,[tuple(range(len(O)))],'formica_dial'); g.strip([[(x,y,z-.030) for x,y,z in O],[(x,y,z-.024) for x,y,z in O]],'formica_edge_dial',False,True); ring=lambda e,z:[(x*(1+e/(W/2)),y*(1+e/(D/2)),z) for x,y,_ in O]; g.strip([ring(0,Z-.034),ring(.004,Z-.034),ring(.004,Z-.027),ring(.001,Z-.025),ring(.004,Z-.023),ring(.004,Z-.013),ring(.001,Z-.011),ring(.004,Z-.009),ring(.004,Z-.001),ring(0,Z+.0008),ring(-.004,Z)],m,False,True); g.add([(x,y,Z-.034) for x,y,z in O],[tuple(range(len(O)))[::-1]],'wood_dark')
    s=flat(g,0,0,Z,0,W-.06,D-.06); s.l=.0004; q=random.Random(6)   # the little broken lines of the pattern
    for _ in range(70): u,v,a=q.uniform(-.55,.55),q.uniform(-.35,.35),q.uniform(0,6.28); s.ink([(u,v),(u+.022*math.cos(a),v+.022*math.sin(a))],.0022,('formica_edge_dial','china_dial','china_blue_ink')[_%3])
    for x in(-1,1):
        for y in(-1,1): g.pipe(fillet([(x*(W/2-.14),y*(D/2-.12),Z-.05),(x*(W/2-.08),y*(D/2-.07),Z-.14),(x*(W/2-.045),y*(D/2-.045),.02)],.06),.0145,m,9); g.lathe([(.017,0),(.020,.004),(.018,.03)],(x*(W/2-.045),y*(D/2-.045),0),'rubber',9,cap=(1,1))
        g.box((.03,D-.30,.045),(x*(W/2-.15),0,Z-.058),'formica_edge_dial')
    [g.box((W-.32,.022,.045),(0,y*(D/2-.13),Z-.058),'formica_edge_dial') for y in(-1,1)]; z=Z+.0012
    def place(x,y,a,flip=False,cup_=True,sm=1.):
        k=G(); k.box((.40,.29,.0015),(0,0,.0008),'curtain_a_fabric'); [k.box((.40,.006,.0006),(0,e*.125,.0018),'cloth_red_fabric') for e in(-1,1)]; dish(k,0,.0,.0018,.118*sm,rim='china_gold_ink',flip=flip); cutlery(k,-.150,0,.0018,'fork',0,L=.18*sm); cutlery(k,.145,0,.0018,'knife',0,L=.185*sm); cutlery(k,.168,.0,.0018,'spoon',0,L=.155*sm); 
        if cup_: cup(k,.150,.175,-.0,rim='china_gold_ink',a=-.5,tea='wax_brown_ink' if cup_==2 else None,h=.060)
        else: tumbler(k,.150,.165,0,.030,.10); k.lathe([(.0262,.012),(.0272,.050),(0,.050)],(.150,.165,0),'milk_ink',12)
        put(g,k,turned((x,y,z),a))
    place(-.0,-.245,0,True); place(-.03,.245,math.pi,cup_=2); place(-.43,.0,-math.pi/2,cup_=False,sm=.92)
    # the middle of the table: jug, salt and pepper, butter, a bowl with two apples; on the empty side a newspaper with the crossword and a pencil
    g.lathe([(.040,0),(.043,.004),(.052,.05),(.045,.10),(.036,.135),(.041,.160),(.038,.160),(.033,.135),(.042,.10),(.048,.05),(0,.012)],(.08,.03,z),'milk_ink',18,cap=(1,0)); cable(g,[(.119,.03,z+.145),(.158,.03,z+.135),(.158,.03,z+.075),(.128,.03,z+.050)],.0055,'milk_ink',6,4); g.lathe([(.0525,.046),(.0525,.052)],(.08,.03,z),'china_blue_ink',18)
    for x,c in((-.03,'S'),(-.065,'P')): g.lathe([(.017,0),(.018,.004),(.013,.045),(.013,.050)],(x,.055,z),'jar_flint_glass',10,cap=(1,1)); g.lathe([(.0145,.048),(.0145,.058),(.009,.066),(0,.067)],(x,.055,z),m,10); card(g,x,z+.022,.055-.0165,.012,.014,c,.007,'paper_white',seed=1)
    k=G(); k.box((.16,.095,.007),(0,0,.0035),'china_dial',b=.002); k.box((.085,.042,.028),(-.012,0,.021),'paper_yellow',b=.003); put(g,k,turned((.24,-.055,z),.25)); cutlery(g,.305,-.045,z+.008,'knife',.35,L=.16)
    k=G(); k.box((.29,.20,.006),(0,0,.003),'paper_old',b=.001); s=flat(k,0,0,.0062,0,.29,.20,None,3,.7); s.l=.0003; s.head('THE VALLEY NEWS',.026,0,.080,'ink',.012); s.rule(-.138,.066,.138,.066,.0010,'ink'); s.type('SNOW EXPECTED',-.136,.050,.0085,'ink',mono=False,bold=.15,wob=0); s.type('STATION WILL OPEN IN SPRING',-.136,.037,.0052,'ink',mono=False,bold=.13,wob=0)
    [s.rule(-.136,.026-.006*i,-.136+.12*q.uniform(.8,1),.026-.006*i,.0014,'print_mid') for i in range(18)]; B=['11010111','10011001','11100111','01111010','11011111','10110011']; cs=.0165
    for r,row in enumerate(B):
        for c,v in enumerate(row): u0,v0=.000+cs*c,.040-cs*r; s.rect(u0,v0-cs,u0+cs,v0,'paper_white' if v=='1' else 'ink',.0005); s.l=.0007; s.frame(u0,v0-cs,u0+cs,v0,.0006,'ink'); 
    s.l=.0009; [s.hand(ch,.000+cs*c+.0045,.040-cs*4-.0125,.0095,'ink_blue',bold=.12,slant=.05) for c,ch in enumerate('CL')]; [s.hand(ch,.000+cs*c+.0045,.040-cs*4-.0125,.0095,'ink_blue',bold=.12,slant=.05) for c,ch in((3,'O'),(4,'C'),(5,'K'))]; put(g,k,turned((.435,.10,z),-1.25)); k=G(); k.pipe([(0,-.075,.0042),(0,.070,.0042)],.0038,'sticker_yellow_paint',6); k.lathe([(.0036,-.075),(.0008,-.088)],(0,0,.0042),'pine_wood',6,'Y'); k.lathe([(.0040,.070),(.0040,.078)],(0,0,.0042),'match_red_ink',6,'Y',cap=(1,1)); put(g,k,turned((.36,.22,z+.0065),.6))
    marker('at_plate',(0,-.245,z+.03)); col('col_a',(W,D,Z),(0,0,Z/2)); done(g,'home_table',13000,views=('front',),shots=[shot('top',(.05,-1.0,1.65),(0,0,.76))])
def home_dresser():
    """Painted kitchen dresser 1.2 x 1.95: cupboard with two doors, two drawers, open shelves with plates on edge, cups on hooks."""
    g=new(.4,dust=.12); W,D=1.20,.46; m='dresser_plastic'; H1=.88; g.box((W-.04,D-.06,.07),(0,.01,.035),'wood_dark'); g.box((W,D,.80-.07),(0,.005,.07+.365),m,cut=.6); g.box((W+.04,D+.04,.032),(0,-.005,H1-.05),'oak_wood',b=.006,cut=.6); Z=H1-.034
    f=-D/2+.005
    for s in(-1,1):
        k=G(); joinery(k,.55,.60,.020,[(-.275+.065,.275-.065,.065+.02,.60-.065,'panel')],m,z0=.02,back=False,inset=.008); put(g,k,turned((s*.285,f-.010,.075),0)); g.lathe([(.0,-.030),(.013,-.027),(.015,-.020),(.006,-.012),(.006,0)],(s*.045,f-.020,.44),'brass',10,'Y'); hinges_=[(s*.555,z) for z in(.17,.58)]; [g.lathe([(.005,z-.022),(.005,z+.022)],(x,f-.018,0),'brass',7,cap=(1,1)) for x,z in hinges_]; drawer(g,s*.285,f-.012,.755,.55,.115,m,'brass'); chips(g,(s*.285-.27,f-.021,.813),(s*.285+.27,f-.021,.813),(0,-1,0),(0,0,1),4,.012,.004,'wood_pale',s+3)
        chips(g,(s*.018,f-.020,.12),(s*.018,f-.020,.64),(0,-1,0),(-s,0,0),5,.012,.002,'wood_pale',s+8); blot(g,(s*.07,f-.0202,.45),(0,-1,0),.045,'cream_dark_paint',10,3+s,1.5)
    y1=.225; sd=.25; ZT=1.93; [g.box((.022,sd,ZT-Z),(s*(W/2-.011),y1-sd/2,(ZT+Z)/2),m,b=.003,cut=.6) for s in(-1,1)]; [g.box((W/7-.004,.012,ZT-Z),(-W/2+W/7*(i+.5),y1-.006,(ZT+Z)/2),m) for i in range(7)]; g.box((W+.05,sd+.04,.028),(0,y1-sd/2-.01,ZT),m,b=.008); g.box((W-.04,.020,.075),(0,y1-sd+.010,ZT-.050),m,b=.004)
    SH=(1.22,1.55); 
    for z in SH: g.box((W-.044,sd-.02,.020),(0,y1-sd/2+.005,z),m,b=.003,cut=.6); g.box((W-.044,.010,.012),(0,y1-.085,z+.016),m)
    q=random.Random(9)
    for z,r,xs,rim in((SH[0]+.010,.118,(-.43,-.16,.11,.40),'china_blue_ink'),(SH[1]+.010,.100,(-.44,-.22,.0,.23),'china_blue_ink')):   # plates lean against the back; one place is empty
        for i,x in enumerate(xs):
            if (z>1.5 and i==2): continue
            k=G(); dish(k,0,0,0,r,rim=rim,n=20); [k.add([(r*.50*math.cos(a+o),r*.50*math.sin(a+o),.0063) for o in(-.12,0,.12)]+[(r*.36*math.cos(a),r*.36*math.sin(a),.0063)],[(0,1,2,3)],'china_blue_ink') for a in[j*.785 for j in range(8)]]; put(g,k,Matrix.Translation((x,y1-.070,z+r*.985))@Matrix.Rotation(math.pi/2-.20,4,'X')@Matrix.Rotation(q.random(),4,'Z'))
    g.lathe([(.034,0),(.040,.006),(.050,.045),(.046,.085),(.030,.105),(.030,.112),(.010,.118),(.012,.128),(0,.134)],(.45,y1-.13,SH[1]+.010),'china_dial',16,cap=(1,0)); cable(g,[(.495,y1-.13,SH[1]+.055),(.545,y1-.14,SH[1]+.075),(.560,y1-.145,SH[1]+.105)],.0075,'china_dial',7,4)
    for i,x in enumerate((-.44,-.29,-.14,.01,.16,.31,.46)):   # cups on hooks under the upper shelf; one hook is empty
        g.pipe(fillet([(x,y1-sd+.045,SH[1]-.010),(x,y1-sd+.045,SH[1]-.030),(x,y1-sd+.030,SH[1]-.034),(x,y1-sd+.028,SH[1]-.020)],.008),.0018,'brass',5)
        if i==4: continue
        k=G(); cup(k,0,0,0,.036,.058,a=math.pi/2,saucer=False); put(g,k,Matrix.Translation((x,y1-sd+.045-.006,SH[1]-.030-.052))@Matrix.Rotation(-1.15+q.uniform(-.12,.12),4,'X')@Matrix.Rotation(q.uniform(-.2,.2),4,'Y')@Matrix.Translation((0,-.050,-.030)))
    # on the top: tins, a biscuit jar, a letter behind it, a small radio-shaped bread bin
    for x,r,h,t,mm in((-.47,.052,.15,'FLOUR','cream_dark_paint'),(-.345,.046,.125,'SUGAR','cream_dark_paint'),(-.235,.040,.10,'TEA','cream_dark_paint')): g.lathe([(r,0),(r,h*.80)],(x,.10,Z),mm,16,cap=(1,1)); g.lathe([(r*1.03,h*.78),(r*1.03,h*.95),(r*.9,h),(0,h)],(x,.10,Z),'red_worn_paint',16); label(g,x,.10,Z+h*.42,r,r*1.5,h*.26,(t,),.017,'paper_white',seed=2)
    k=G(); s_=.40; pr=[(-.12,0),(.12,0),(.12,.10),(.08,.165),(-.02,.185),(-.09,.15),(-.12,.08)]; V=[(x,y,z) for x in(-s_/2,s_/2) for y,z in pr]; n=7; k.add(V,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'enamel'); k.box((.12,.016,.016),(0,-.115,.075),'plastic_black',b=.004); s=Sheet(k,(0,-.1062,.115),(1,0,0),(0,.42,1),.2,.05); s.l=.0008; s.type('BREAD',0,-.011,.024,'red_worn_paint',mono=False,align='C',bold=.15,wob=0); put(g,k,turned((.25,.07,Z),0)); s=hung(g,.02,Z+.075,y1-.030,.06,.105,.145,None,4,.5); s.body('paper_white'); s.hand('Back late.\nDo not wait\nfor me.\n      T.',-.044,.040,.0125,'ink_blue',gap=1.9)
    streaks(g,-.5,.5,.70,f-.0006,3,.08,.010,'ink_stain',3); col('col_a',(W+.04,D+.04,.88),(0,0,.44)); col('col_b',(W,.27,1.94),(0,.10,.97)); done(g,'home_dresser',13500,views=('front','face'),shots=[shot('plates',(.35,-1.0,1.55),(.0,0,1.40))])
def home_stove():
    """Enamel gas range about 1955: 0.76 wide, four burners with iron grates, oven and grill door, back panel with a clock that stands at 03:20, a kettle."""
    g=new(.4,dust=.12); W,D,H=.76,.64,.92; e='range_white_plastic'; q=random.Random(5); f=-D/2; g.box((W-.06,D-.08,.09),(0,.02,.045),'steel_dark'); g.box((W,D-.03,H-.12),(0,.015,.09+(H-.12)/2),e,b=.006,cut=.6)
    # top: pressed sheet with a raised rim, black spots where it chipped
    g.box((W+.01,D,.030),(0,0,H-.015),e,b=.010); 
    for x,y,r in((-.19,-.15,.075),(.19,-.15,.090),(-.19,.13,.090),(.19,.13,.075)):
        g.lathe([(r*1.45,.0008),(r*1.32,-.0005),(0,-.0005)],(x,y,H+.0014),'steel_dark',20); g.lathe([(r*.52,.002),(r*.55,.012),(r*.50,.018),(r*.30,.020),(0,.020)],(x,y,H),'iron_steel',14); [g.box((.0040,.0030,.004),(x+r*.555*math.cos(a),y+r*.555*math.sin(a),H+.0095),'black_crackle',rot=(0,0,a)) for a in[k*math.pi/5 for k in range(10)]]
        g.pipe([(x+r*1.38*math.cos(a),y+r*1.38*math.sin(a),H+.028) for a in[2*math.pi*k/16 for k in range(16)]],.0052,'iron_steel',5,closed=True)
        for k in range(4): a=k*math.pi/2+.785; c,s=math.cos(a),math.sin(a); g.box((r*1.0,.008,.010),(x+c*r*.90,y+s*r*.90,H+.0285),'iron_steel',rot=(0,0,a),b=.0015); g.box((.010,.010,.028),(x+c*r*1.38,y+s*r*1.38,H+.014),'iron_steel')
    # front panel with five knobs, doors
    g.box((W-.01,.030,.105),(0,f+.002,H-.085),e,b=.008); K=(-.30,-.19,0,.19,.30)
    for i,x in enumerate(K): r=.022 if i!=2 else .028; z=H-.085; g.lathe([(r*1.25,-.002),(r*1.25,0)],(x,f-.013,z),'chrome_bright',16,'Y',cap=(1,0)); g.lathe([(r*.72,-.030),(r,-.026),(r,-.003)],(x,f-.013,z),'bakelite_ink',14,'Y',cap=(1,0)); g.box((r*.42,.010,r*1.9),(x,f-.045,z),'bakelite_ink',b=.002,rot=(0,(0,.0,.9,0,0)[i],0)); g.box((.0022,.001,r*.6),(x,f-.0508,z+r*.5),'china_dial'); s=hung(g,x,z,f-.0132,0,.09,.1); s.type('OFF',0,r*1.45,.0055,'ink_red',mono=False,align='C',bold=.15,wob=0)
    z0,z1=.215,.755; zc=(z0+z1)/2; g.box((W-.05,.040,z1-z0),(0,f-.002,zc),e,b=.012,cut=.5); g.box((.40,.006,.22),(0,f-.0225,zc+.03),'chrome_bright',b=.002); g.box((.37,.004,.19),(0,f-.0245,zc+.03),'screen_glass'); [g.pipe([(-.18,f-.0270+.0,zc-.04+.045*k),(.18,f-.0270,zc-.04+.045*k)],.0015,'steel_worn',4) for k in range(4)]; g.pipe(fillet([(-.27,f-.020,z1-.052),(-.27,f-.062,z1-.052),(.27,f-.062,z1-.052),(.27,f-.020,z1-.052)],.02),.010,'chrome_bright',9)
    g.box((W-.05,.036,.105),(0,f-.001,.150),e,b=.010); g.pipe(fillet([(-.13,f-.018,.158),(-.13,f-.044,.158),(.13,f-.044,.158),(.13,f-.018,.158)],.015),.007,'chrome_bright',8); [g.box((W-.05,.004,.006),(0,f+.014,z),'black_crackle') for z in(.2075,.762)]
    # back panel with clock and two shakers
    g.box((W,.070,.235),(0,D/2-.040,H+.115),e,b=.014); g.box((W-.10,.006,.10),(0,D/2-.077,H+.135),'chrome_bright',b=.002); g.box((W-.13,.004,.080),(0,D/2-.0795,H+.135),'formica_dial'); cy=D/2-.082; g.lathe([(.050,-.004),(.055,0)],(0,cy,H+.135),'chrome_bright',22,'Y'); g.lathe([(.050,-.002),(0,-.002)][::-1],(0,cy,H+.135),'china_dial',22,'Y'); s=hung(g,0,H+.135,cy-.0025,0,.1,.1); s.l=.0002; [s.type(str((i-1)%12+1),.038*math.sin(i*math.pi/6)+.0006,.038*math.cos(i*math.pi/6)-.0035,.0068,'ink',mono=False,align='C',bold=.14,wob=0) for i in range(12)]; s.l=.0006
    for a,L,t in((math.pi/2-(3+20/60)*math.pi/6,.022,.0026),(math.pi/2-20*math.pi/30,.032,.0016)): s.ink([(0,0),(L*math.cos(a),L*math.sin(a))],t,'ink'); 
    for x,t in((-.24,'SALT'),(.24,'PEPPER')): g.lathe([(.022,0),(.024,.006),(.021,.060),(.023,.064),(.019,.082),(0,.085)],(x,D/2-.045,H+.2325),'milk_ink',12,cap=(1,0)); label(g,x,D/2-.045,H+.265,.0225,.034,.016,(t,),.008,'paper_white',seed=1)
    # kettle on the big burner, a cloth over the oven rail
    kx,ky,kz=.19,-.15,H+.034; g.lathe([(.082,0),(.094,.006),(.098,.03),(.088,.075),(.060,.108),(.036,.118),(.036,.122),(.030,.130),(0,.133)],(kx,ky,kz),'kettle_ink',22,cap=(1,0)); g.lathe([(0,.155),(.010,.150),(.011,.140),(.005,.132)][::-1],(kx,ky,kz),'bakelite_ink',9); [g.pipe([(kx+.080*math.cos(2.4),ky+.080*math.sin(2.4),kz+.050),(kx+.125*math.cos(2.4),ky+.125*math.sin(2.4),kz+.085),(kx+.150*math.cos(2.4),ky+.150*math.sin(2.4),kz+.120)],.015,'kettle_ink',8,r2=.009)]; P=[(kx+.075*math.cos(2.4)*c,ky+.075*math.sin(2.4)*c,kz+.115+h) for c,h in((1.,-.02),(1.05,.06),(.6,.115),(-.6,.115),(-1.05,.06),(-1.,-.02))]; g.pipe(fillet(P,.03),.0055,'steel_worn',6); g.pipe(P[2:4],.011,'bakelite_ink',8)
    for a,zz,m_,sg in((-.205,.0,'cloth_white_fabric',1),): 
        rows=[]; 
        for v,(dy,dz) in enumerate(((.010,-.20),(.012,-.10),(.013,-.01),(0.,.0125),(-.0125,0),(-.016,-.06),(-.018,-.16),(-.016,-.27),(-.018,-.33))): rows.append([(a+.075*(u-1)*(1+.0*v)+.003*math.sin(v+u),f-.062+dy+.004*math.sin(u*2.2+v*.4)*(v not in(2,3,4)),z1-.052+dz) for u in[i/3 for i in range(7)]])
        g.strip(rows,m_,True); [g.strip([[(x,y-.0012,z+dz) for x,y,z in [tuple((rows[7][i][j]*(1-t)+rows[6][i][j]*t) for j in range(3)) for i in range(7)]] for dz,t in((0,t0),(0,t0+.10))],'cloth_red_fabric') for t0 in(.15,.40,.65)]
    [blot(g,(x,y,H+.0002),(0,0,1),r,'black_crackle',8,i,1.,.0006) for i,(x,y,r) in enumerate(((-.33,-.29,.012),(.35,.02,.008),(.02,-.25,.006)))]; [drip(g,(x,f-.0225,z1-.02),(0,-1,0),.10,.010,'ink_coffee',i) for i,x in enumerate((-.32,.31))]; chips(g,(-W/2+.03,f-.022,z0+.01),(W/2-.03,f-.022,z0+.01),(0,-1,0),(0,0,-1),4,.015,.006,'steel_dark',3)
    col('col_a',(W,D+.05,H+.03),(0,0,(H+.03)/2)); col('col_b',(W,.09,1.18),(0,D/2-.04,.59)); done(g,'home_stove',13000,views=('front','face'),shots=[shot('top',(.35,-1.0,1.75),(0,0,.95))])
def home_window():
    """Sash window 1.10 x 1.35 with evening light: frame and sill, thin curtains on a brass rod, a plant that nobody watered. Back at y 0, origin in the middle."""
    g=new(.25,dust=.12,low=0); W,H=.90,1.10; m='door_white_plastic'; [g.box((.085,.024,H+.17),(s*(W/2+.0425),-.012,0),m,b=.004,cut=.6) for s in(-1,1)]; g.box((W+.24,.030,.105),(0,-.015,H/2+.060),m,b=.005); g.box((W+.27,.050,.022),(0,-.020,H/2+.122),m,b=.006); g.box((W+.26,.130,.028),(0,-.065,-H/2-.004),m,b=.006); g.box((W+.16,.022,.085),(0,-.011,-H/2-.060),m,b=.005)
    [g.box((.030,.022,H),(s*(W/2-.015),-.008,0),m,cut=.6) for s in(-1,1)]
    for z0,z1,y in((0,H/2,-.006),(-H/2+.01,.030,-.014)): zc=(z0+z1)/2; h=z1-z0; [g.box((.045,.014,h),(s*(W/2-.050),y,zc),m,b=.003) for s in(-1,1)]; [g.box((W-.09,.014,.042),(0,y,z),m,b=.003) for z in(z0+.021,z1-.021)]; g.box((.020,.012,h-.06),(0,y,zc),m,b=.003)
    g.lathe([(.016,-.006),(.018,0)],(0,-.021,.022),'brass',12,'Y',cap=(1,0)); g.box((.045,.010,.010),(.012,-.030,.024),'brass',b=.003); chips(g,(-W/2-.10,-.13,-H/2+.010),(W/2+.10,-.13,-H/2+.010),(0,-1,0),(0,0,1),8,.018,.006,'wood_pale',2); aged(lambda p,n,su,c: lerp(c,(c[0]*.70,c[1]*.56,c[2]*.36),max(0,min(.7,.25+.8*nz(p.x*4,p.z*4)+(.35 if p.z<-H/2+.05 else 0)))) if su==19 else None)
    # the light outside: a low sun behind hills, seen through old panes
    P=G(); X0,X1=-W/2+.03,W/2-.03; B=[(-H/2,'sky_e_glow'),(-.30,'sky_e_glow'),(-.16,'sky_d_glow'),(.02,'sky_c_glow'),(.22,'sky_b_glow'),(.42,'sky_a_glow'),(H/2,None)]; [P.quad((X0,-.0010,a),(X1,-.0010,a),(X1,-.0010,b),(X0,-.0010,b),c) for (a,c),(b,_) in zip(B,B[1:])]
    s=hung(P,0,0,-.0012,0,W,H); s.l=.0004; s.fill([(-.14+.052*math.cos(a),-.255+.052*math.sin(a)) for a in[k*.3142 for k in range(20)]],'flame_core_glow'); s.l=.0008; hl=lambda f,mm,l:s.g.strip([[s.P(X0+(X1-X0)*i/24,-H/2+.01,l) for i in range(25)],[s.P(X0+(X1-X0)*i/24,f(i/24),l) for i in range(25)]],mm); hl(lambda t:-.27+.045*math.sin(t*5+1)+.02*math.sin(t*13),'hill_b_ink',.0008); hl(lambda t:-.36+.05*math.sin(t*4+4)+.012*math.sin(t*23),'hill_ink',.0012)
    s.l=.0015; [s.fill([(x-.020*k,-.36+h_),(x+.020*k,-.36+h_),(x,-.36+h_+.12*k)],'hill_ink') for x,k,h_ in((.18,1.,.00),(.215,.8,.0),(.29,1.2,-.01),(-.33,.9,.01))]; s.rect(.055,-.385,.058,-.30,'hill_ink'); s.fill([(.02,-.385),(.09,-.385),(.09,-.350),(.055,-.325),(.02,-.350)],'hill_ink'); s.rect(.040,-.372,.050,-.358,'flame_core_glow',.0019); part(P,'pane',(0,0,0))
    # curtains, drawn to the sides
    zt=H/2+.045; g.pipe([(-W/2-.14,-.075,zt),(W/2+.14,-.075,zt)],.007,'brass',8); [g.lathe([(0,-.020),(.013,-.012),(.013,.004),(.007,.010)],(s*(W/2+.15),-.075,zt),'brass',9,'X') for s in(-1,1)]; [g.pipe([(s*(W/2+.10),-.024,zt),(s*(W/2+.10),-.075,zt)],.005,'brass',6) for s in(-1,1)]
    for s in(-1,1):
        rows=[]
        for j in range(12):
            t=j/11; z=zt+.012-t*1.20; pinch=1-.52*math.exp(-((t-.62)/.17)**2); r=[]
            for i in range(29): u=i/28; x=s*(W/2+.105-(u*.33*pinch)); r.append((x,-.075-.004-(.017+.010*t)*math.sin(u*2*math.pi*6.5+.5*math.sin(t*3))*(.55+.45*pinch),z+.010*math.sin(u*9)*(t==1)))
            rows.append(r)
        g.strip(rows[::-1] if s<0 else [r[::-1] for r in rows[::-1]],'curtain_a_fabric',True); g.strip([[(x,y-.0012,z) for x,y,z in rows[-1]],[(x,y-.0012,z) for x,y,z in rows[-2]]] if s<0 else [[(x,y-.0012,z) for x,y,z in rows[-1]][::-1],[(x,y-.0012,z) for x,y,z in rows[-2]][::-1]],'curtain_b_fabric',True); zz=zt+.012-.62*1.2; band(g,[(s*(W/2+.125),-.052,zz+.01),(s*(W/2+.115),-.112,zz-.004),(s*(W/2+.02),-.115,zz-.010),(s*(W/2-.075),-.075,zz+.004),(s*(W/2-.06),-.040,zz+.008)][::s],(0,0,.030),.003,'curtain_b_fabric',True)
    # pot on the sill
    px=.20; zz=-H/2+.010; g.lathe([(.030,0),(.040,.058),(.045,.058),(.045,.072),(.040,.072),(.037,.062),(0,.060)],(px,-.085,zz),'terra_clay',14,cap=(1,0)); g.lathe([(.047,0),(.052,.010),(.049,.010),(.044,.004)],(px,-.085,zz),'terra_clay',14,cap=(1,0)); g.lathe([(.0385,.0635),(0,.0660)],(px,-.085,zz),'earth',12); q=random.Random(3)
    for i in range(9): a=i*.70; L=q.uniform(.05,.10); lean=q.uniform(.5,1.2); c,s_=math.cos(a),math.sin(a)*.55; P0=V3((px+c*.006,-.085+s_*.006,zz+.065)); P1=P0+V3((c*L*.35*lean,s_*L*.35*lean,L*.95)); P2=P1+V3((c*L*.42*lean,s_*L*.42*lean,-L*.30*lean)); g.pipe([P0,P1,P2],.0012,'leaf_b_needle',4); d=(P2-P1).normalized(); w=d.cross(V3((0,0,1))).normalized()*.013; T=P2+d*.045+V3((0,0,-.018)); g.add([P2,P2+(T-P2)*.45+w,T,P2+(T-P2)*.45-w,P2+(T-P2)*.45+V3((0,0,.004))],[(0,3,4),(0,4,1),(4,3,2),(4,2,1)],('leaf_a_needle','leaf_b_needle')[i%2])
    [g.add([(px+.09+.05*i,-.09+.02*i,zz+.0005),(px+.105+.05*i,-.097+.02*i,zz+.004),(px+.125+.05*i,-.086+.02*i,zz+.0005),(px+.106+.05*i,-.080+.02*i,zz+.002)],[(0,1,2,3)],'leaf_b_needle') for i in range(2)]
    marker('at_light',(0,-.25,.0)); done(g,'home_window',8500,wall=True,views=('face','front'))
run([archive_desk,cabinet_tower,door_alone,matches,photo_family,clock_tall,home_table,home_dresser,home_stove,home_window])
