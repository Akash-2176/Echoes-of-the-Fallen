# The buildings of Areas 3, 4 and 5 from their ground plans (art/wards, art/core, art/echo: plan.json). ONLY=wards_shell|core_shell|echo_shell sh art/build.sh deep/shell
# One object per room ("room_<id>"), so what is out of view is not drawn. SHOTS=a,b picks the preview pictures.
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from _deepkit import *
HALF=dict(cm=('conc_white_a','conc_white_b'))
LIFT=dict(low='sheet_lift',hl=1.0,up=('sheet_lift',),floor=('plain',('steel_dark',),.6),ceil='flat',cm=('steel',),dirt=.7)
PRIVATE=dict(low=('wood_rich_a','wood_rich_b','wood_rich_a','wood_rich_c'),hl=2.1,up=('conc_cream_b','conc_cream_a'),floor=('plain',('carpet_a','carpet_b','carpet_a'),.9),ceil='flat',cm=('conc_cream_a','conc_cream_b'),skirt='wood_rich_b',dado=None,step=.45,dirt=.8)

def panels(S,rid,h=2.1,w=.84,m=('wood_rich_a','wood_rich_b','wood_rich_c'),rows=((.24,.92),(1.04,1.96)),cap='wood_rich_b'):
    """Raised wooden panelling: stiles, rails, fields, a shelf moulding on top."""
    g=S.O[rid]; q=S.q
    for sd in 'nsew':
        W=S.W(rid,sd)
        for a,b in S.free(rid,sd,0,h,.075,.2):
            n=max(1,round((b-a)/w)); d=(b-a)/n
            for v0,v1 in((.12,rows[0][0]),*[(rows[i][1],rows[i+1][0]) for i in range(len(rows)-1)],(rows[-1][1],h)): slab(g,*W,a,b,v0,v1,0,.022,m[1])
            for i in range(n+1): u=a+i*d; slab(g,*W,max(a,u-.05),min(b,u+.05),rows[0][0],rows[-1][1],0,.024,m[1],b=.004)
            for i in range(n):
                for v0,v1 in rows: slab(g,*W,a+i*d+.085,a+(i+1)*d-.085,v0+.045,v1-.045,0,.016,m[0] if q.random()<.7 else m[2],b=.012)
            slab(g,*W,a,b,h,h+.035,0,.05,cap,b=.008)

# =================================================================== Area 3
NW=(((-.40,.04,.21,.30,'paper_white',.02,(('VISITING','h',.022),('SUNDAY   14:00 - 15:00\nNOT BEHIND THE\nBLUE LINE.\nNOBODY CAME IN\nOCTOBER.','t',.0088))),(-.10,.08,.21,.28,'paper_old',-.03,(('MEALS','h',.024),('07:00   PORRIDGE\n12:00   SOUP\n18:00   BREAD, TEA','t',.0092))),(.19,-.05,.21,.29,'paper_green',.03,(('NIGHT ROUND','h',.020),('22:00  LAMPS\n00:00  LAMPS\n02:00  LAMPS\n04:00  LAMPS','t',.0095),('02:00 is the last one','r',.012))),(.47,.10,.15,.11,'paper_yellow',-.05,(('have you seen\nmy slippers?','b',.013),))),
    ((-.42,.02,.21,.30,'paper_white',-.02,(('BATHS','h',.026),('MON  WED  FRI\nTWO AT A TIME.\nSTAY WITH THEM.','t',.0090))),(-.12,.06,.21,.29,'paper_blue',.03,(('TO ALL NURSES','h',.018),('IF A PATIENT WAVES\nFROM THE FAR END OF\nTHE HALL, CHECK THE\nBED FIRST.','t',.0088),('L.P.','b',.016))),(.19,.03,.21,.30,'paper_old',-.03,(('CHAPEL','h',.024),('OPEN DAY AND NIGHT.\nPLEASE PUT OUT\nTHE CANDLES.','t',.0092),('please do not','r',.015))),(.46,-.08,.17,.13,'paper_pink',.04,(('draughts today\nat four','b',.014),))))
def lightwindow(S,rid,sd,u,v0=.80,w=1.05,h=2.05,seed=1,lost=.12):
    """A window onto nothing: a painted view on opal glass, with dead tubes behind it. Below ground nobody would have seen the sky."""
    g=S.O[rid]; W=S.W(rid,sd); q=random.Random(seed); fr='wood_white'; nu,nv=2,5
    for k in(-1,1): slab(g,*W,u+k*w/2-.045,u+k*w/2+.045,v0-.04,v0+h+.04,0,.07,fr)
    for v in(v0,v0+h): slab(g,*W,u-w/2,u+w/2,v-.045,v+.045,0,.07,fr)
    slab(g,*W,u-w/2-.09,u+w/2+.09,v0-.085,v0-.045,0,.15,fr,b=.008); wquad(g,W,[(u-w/2,v0),(u+w/2,v0),(u+w/2,v0+h),(u-w/2,v0+h)],'void',.004)
    for k in(-.3,.0,.3): g.pipe([pt(*W,u+k*w,v0+.1,.016),pt(*W,u+k*w,v0+h-.1,.016)],.013,'tube_off_glass',6)
    slab(g,*W,u-.014,u+.014,v0,v0+h,.03,.062,fr,b=.004)
    for j in range(1,nv): slab(g,*W,u-w/2,u+w/2,v0+h*j/nv-.012,v0+h*j/nv+.012,.03,.060,fr,b=.004)
    for i in range(nu):
        for j in range(nv):
            a,b=u-w/2+w*i/nu+.012,u-w/2+w*(i+1)/nu-.012; c,d=v0+h*j/nv+.010,v0+h*(j+1)/nv-.010
            if q.random()<lost:   # broken pane
                e=q.uniform(.25,.6); wquad(g,W,[(a,c),(b,c),(b,c+(d-c)*e*.4),(a+(b-a)*.45,c+(d-c)*e*.25),(a,c+(d-c)*e)],'opal_glass_b',.040); continue
            m=('opal_glass_d','opal_glass_c','opal_glass_b','opal_glass_a','opal_glass_a')[j]; wquad(g,W,[(a,c),(b,c),(b,d),(a,d)],m,.040)
            if j==1: hh=lambda x:.32+.30*nz(x*2.2,seed*1.7); n=5; ps=[(a+(b-a)*k/n,c+(d-c)*hh(a+(b-a)*k/n)) for k in range(n+1)]; [wquad(g,W,[(p[0],c),(r[0],c),r,p],'opal_glass_d',.0412) for p,r in zip(ps,ps[1:])]
def ironcolumn(S,rid,x,z,r=.075):
    g=S.O[rid]; h=S.R[rid]['h']; g.lathe([(r*2.0,0),(r*2.0,.05),(r*1.5,.09),(r*1.5,.16),(r*1.05,.24),(r,.30),(r*.92,h-.62),(r*1.25,h-.60),(r*1.25,h-.54),(r*.95,h-.50),(r*1.1,h-.36),(r*1.9,h-.16),(r*2.3,h-.12),(r*2.3,h)],(x,y_(z),0),'iron_col',10); S.col('column',(.24,.24,h),(x,y_(z),h/2))
    for k in range(5): a=S.q.random()*6.28; blot(g,(x+math.cos(a)*r*.985,y_(z)+math.sin(a)*r*.985,S.q.uniform(.4,2.2)),(math.cos(a),math.sin(a),0),S.q.uniform(.012,.03),'rust_spot',7,k,1.6,.003)
def pads(S,rid,torn,text,seed):
    """Quilted canvas on all walls; what was left in it."""
    g=S.O[rid]; q=random.Random(seed); rows=((.10,.80),(.83,1.53),(1.56,2.26)); spots=[]
    for sd in 'nsew':
        W=S.W(rid,sd)
        for a,b in S.free(rid,sd,0,2.2,.09,.2):
            n=max(1,round((b-a)/.58)); d=(b-a)/n
            slab(g,*W,a,b,.02,.09,0,.06,'canvas_floor_leather',b=.012,cut=1.2); slab(g,*W,a,b,2.27,2.33,0,.05,'wood_frame',b=.006,cut=1.4)
            for i in range(n):
                for v0,v1 in rows:
                    u0,u1=a+i*d+.010,a+(i+1)*d-.010; m=q.choice(('canvas_fabric_a','canvas_fabric_a','canvas_fabric_b','canvas_fabric_c')); N=4; sag=q.uniform(.75,1.15); R=[]
                    for j in range(N+1):
                        row=[]
                        for k in range(N+1):
                            s,t=k/N*2-1,j/N*2-1; e=(1-abs(s)**3.2)*(1-abs(t)**3.2); f=(.012+.060*sag*max(0,e)**.6); f-=.022*max(0,1-math.hypot(s,t)/.45); row.append(pt(*W,u0+(u1-u0)*(s+1)/2,v0+(v1-v0)*(t+1)/2,max(.006,f)))
                        R.append(row)
                    V=[p for r in R for p in r]; F=[]; inn=Vector(W[2])
                    for j in range(N):
                        for k in range(N):
                            f=(j*(N+1)+k,j*(N+1)+k+1,(j+1)*(N+1)+k+1,(j+1)*(N+1)+k); nn=(Vector(V[f[1]])-Vector(V[f[0]])).cross(Vector(V[f[3]])-Vector(V[f[0]])); F.append(f if nn.dot(inn)>0 else f[::-1])
                    g.add(V,F,m,True); blot(g,pt(*W,(u0+u1)/2,(v0+v1)/2,.050*sag),W[2],.014,'strap_leather',5,1,1.,.003); spots.append((W,(u0+u1)/2,(v0+v1)/2,u1-u0,v1-v0))
                    if q.random()<.25: blot(g,pt(*W,u0+(u1-u0)*q.uniform(.3,.7),v0+(v1-v0)*q.uniform(.3,.7),.070*sag),W[2],q.uniform(.05,.13),'canvas_stain_fabric',13,int(q.random()*99),.8,.003)
    mid=[p for p in spots if .9<p[2]<1.5]
    for W,u,v,w,h in q.sample(mid,min(5,len(mid))):   # nails: four or five lines close together
        a=q.uniform(-.25,.25); n=q.choice((4,5,4)); L=q.uniform(.14,.30); u0=u-.09
        for k in range(n): x=u0+k*.024; wquad(g,W,[(x-.003,v+L/2-.012*k),(x+.003,v+L/2-.012*k),(x+a*L+.0015,v-L/2+.01*q.random()),(x+a*L-.0015,v-L/2)],'ink_scratch',.074)
    for W,u,v,w,h in q.sample([p for p in spots if p[2]<1.5 and p not in mid[:1]],torn):   # torn open, wool comes out
        blot(g,pt(*W,u,v,.069),W[2],.15,'ink_scratch',11,seed,1.35,.004)
        for k in range(9): c=pt(*W,u+q.uniform(-.09,.09),v+q.uniform(-.17,.13),q.uniform(.062,.09)); r=q.uniform(.03,.065); g.lathe([(0,-r*.7),(r,-r*.1),(r*.75,r*.5),(0,r*.7)],c,'wool_stuffing',5)
        for k in range(4): c=pt(*W,u+q.uniform(-.25,.25),0,q.uniform(.1,.4)); r=q.uniform(.02,.05); g.lathe([(r,0),(r*.8,r*.5),(0,r*.75)],c,'wool_stuffing',6)
    if text: W,u,v,w,h=max(mid,key=lambda p:abs(p[0][2][0])*2-abs(p[1]-(S.R[rid]['z0']+S.R[rid]['z1'])/2)); S_=wsheet(g,W,u,v,w,h,.077,0,seed); [S_.hand(t,0,.12-.10*i,.045,'ink_scratch',align='C',bold=.13) for i,t in enumerate(text)]
def wards():
    LK={'lift':LIFT,'wardhall':dict(low='mortar_sea',hl=1.4,up=('conc_white_a','conc_white_b'),floor=('plain',('rub_lino_a','rub_lino_b','rub_lino_c'),.8),ceil='plaster',skirt='trim_sea',dado='mortar_sea_dark',path=(.27,.215,.15),dirt=1.0),
     'dorm':dict(low='mortar_dorm',hl=1.15,up=('conc_grey_a','conc_grey_b'),floor=('check',('rub_dorm_a','rub_dorm_b'),.6),ceil='plaster',skirt='trim_dark',dado='trim_dark'),
     'dayroom':dict(low='mortar_day',hl=.95,up=('conc_yellow_a','conc_yellow_b'),floor=('parquet',('wood_pq_a','wood_pq_b','wood_pq_c'),.49),ceil='board',skirt='wood_panel_b',dado='wood_panel_b',path=(.36,.25,.14)),
     'bath':dict(low='tile_white',hl=2.1,up=('conc_grey_a','conc_grey_b'),floor=('plain',('tile_floor_a','tile_floor_b','tile_floor_a'),.9),ceil='plaster',skirt='tile_edge',dado='tile_edge'),
     'chapel':dict(low='wood_panel_b',hl=1.2,up=('conc_cream_a','conc_chapel'),floor=('planks',('wood_floor_a','wood_floor_b','wood_floor_c'),.17),ceil='flat',cm=('conc_cream_a','conc_cream_b'),skirt=None,dado=None,dirt=.8),
     'treat':dict(low='tile_treat',hl=1.65,up=('conc_grey_a','conc_grey_b'),floor=('plain',('terr_dark','terr_dark','terr_b'),.6),ceil='board',skirt='trim_dark',dado='trim_sea'),
     'padded':dict(low='canvas_floor_leather',hl=2.3,up=('conc_grey_b','conc_grey_a'),floor=('plain',('canvas_floor_leather',),.8),ceil='flat',cm=('conc_grey_a','conc_grey_b')),
     'child':dict(low=('paper_child_a','paper_child_a','paper_child_b'),hl=2.35,up=('conc_white_a','conc_white_b'),floor=('plain',('rub_child_a','rub_child_b','rub_child_a'),.6),ceil='plaster',skirt='wood_white',dado='wood_white',step=.53,dirt=.8),
     'office':dict(low='mortar_office',hl=1.05,up=('conc_cream_a','conc_cream_b'),floor=('check',('terr_dark','terr_b'),.6),ceil='board',skirt='trim_dark',dado='trim_dark'),
     'nurse':dict(low='mortar_nurse',hl=1.25,up=('conc_cream_a','conc_cream_b'),floor=('plain',('terr_c','terr_a','terr_a'),.6),ceil='board',skirt='wood_white',dado='wood_white',dirt=.7),'private':PRIVATE}
    S=Shell('wards',LK,31); S.bare(); O=S.O; q=S.q
    for d in S.P['doors']: S.doorframe(d,'steel_dark' if d['id']=='lift' else 'steel_worn' if d['kind']=='cell' else 'wood_rich_b' if d['id']=='private' else 'wood_panel_b' if d['id'] in('chapel','day_s','day_e') else 'wood_white')
    for w in S.P['windows']: S.window(w,'wood_white',3 if w['id']=='nurse' else 2,'wood_panel_b')
    halls=('entry','south','west','east','north')
    # handrail along every hall wall, on brackets, worn bright by eleven thousand walks to the bath
    for rid in halls:
        g=O[rid]
        for sd in 'nsew':
            W=S.W(rid,sd)
            for a,b in S.free(rid,sd,.7,.95,.16,.5):
                n=max(1,round((b-a-.2)/1.3)); g.pipe([pt(*W,a,.86,.03),pt(*W,a+.05,.86,.075),*[pt(*W,a+.1+(b-a-.2)*i/n,.86,.075) for i in range(n+1)],pt(*W,b-.05,.86,.075),pt(*W,b,.86,.03)],.024,'wood_panel_a',6)
                for i in range(n+1): u=a+.1+(b-a-.2)*i/n; g.pipe([pt(*W,u,.79,.0),pt(*W,u,.79,.06),pt(*W,u,.845,.075)],.009,'iron_dark',3,cap=False); slab(g,*W,u-.022,u+.022,.755,.825,0,.006,'iron_dark')
    # heating and water pipes below the ceiling, all the way round
    for rid,sd,u0,u1 in(('west','w',-32.9,-10.3),('east','e',-32.9,-10.3),('north','n',-13.9,13.9),('south','s',-13.9,-4.2),('south','s',4.2,13.9)):
        W=S.W(rid,sd); S.pipe_run(rid,*W,u0,u1,2.78,.055,'paint_grey',.13); S.pipe_run(rid,*W,u0,u1,2.66,.028,'mortar_sea_dark',.09,n=6)
    for sd,k in(('w',-1),('e',1)): S.pipe_run('entry',*S.W('entry',sd),-7.0,-.1,2.78,.055,'paint_grey',.13)
    for rid,sd,u in(('entry','w',-4.4),('entry','e',-4.4),('south','s',-9.2),('south','s',9.2),('west','e',-15.0),('west','e',-29.0),('east','w',-13.6),('east','w',-24.6),('north','n',-7.4),('north','n',7.4)): S.radiator(rid,S.W(rid,sd),u)
    # words on the walls
    W=S.W('entry','w'); g=O['entry']; wtext(g,W,'LEVEL 2',.30,-1.75,2.12,'mortar_sea_dark'); wtext(g,W,'WARDS',.15,-1.75,1.82,'mortar_sea_dark')
    W=S.W('south','n'); g=O['south']
    wtext(g,W,'DORMITORY',.20,-1.75,1.98,'mortar_sea_dark'); arrow(g,W,-2.88,1.98,.38,-1,'mortar_sea_dark'); wtext(g,W,'DAY ROOM',.20,1.70,1.98,'mortar_sea_dark'); arrow(g,W,2.72,1.98,.38,1,'mortar_sea_dark'); wtext(g,W,'CELLS',.15,-1.38,1.68,'mortar_sea_dark'); wtext(g,W,'NURSES',.15,1.50,1.68,'mortar_sea_dark')
    W=S.W('west','e'); g=O['west']; wtext(g,W,'BATHS',.14,-22.8,1.95,'mortar_sea_dark'); W=S.W('east','w'); wtext(O['east'],W,'TREATMENT',.14,-26.4,1.95,'mortar_sea_dark'); W=S.W('north','s'); wtext(O['north'],W,'CHAPEL',.15,-1.75,1.95,'mortar_sea_dark')
    S.board('entry',S.W('entry','e'),-1.9,NW[0],1); S.board('west',S.W('west','w'),-24.6,NW[1],2)
    S.extinguisher('south',S.W('south','n'),-9.6); S.extinguisher('north',S.W('north','n'),4.6)
    for rid,sd,u in(('entry','w',-6.2),('south','n',-3.6),('south','n',3.6),('west','e',-13.0),('east','w',-15.6),('east','w',-21.8),('north','s',-6.0),('north','s',6.0),('west','e',-20.2)): S.conduit(rid,S.W(rid,sd),u,1.45,2.6)
    # a blue line on the floor: patients stay behind it
    for rid,z0,z1 in(('entry',-7.15,-.05),): 
        for k in range(12): a=-3.9+.65*k; face(g:=O[rid],[(a+.01,y_(-1.42),.0036),(a+.64,y_(-1.42),.0036),(a+.64,y_(-1.34),.0036),(a+.01,y_(-1.34),.0036)],'paint_line_blue',(0,0,1)) if q.random()>.12 else None
    # dormitory: iron columns, beams, dead windows
    for x in(-7.4,-3.6):
        for z in(-13.8,-17.6): ironcolumn(S,'dorm',x,z)
    for x in(-7.4,-3.6): O['dorm'].box((.20,10.8,.22),(x,y_(-15.8),3.29),'iron_col',b=.01,cut=1.2,skip='-y+y+z')
    for z in(-13.8,-17.6): O['dorm'].box((10.7,.14,.12),(-5.45,y_(z),3.34),'iron_col',cut=1.2,skip='-x+x+z')
    for i,u in enumerate((-12.6,-15.8,-19.0)): lightwindow(S,'dorm','e',u,seed=i+3); 
    for i,u in enumerate((-8.9,-5.45,-2.0)): lightwindow(S,'dorm','n',u,seed=i+9,lost=.2 if i==1 else .08); S.radiator('dorm',S.W('dorm','n'),u,10,.52)
    for x0,x1,z in((-10.4,-7.9,-12.7),(-10.4,-7.9,-15.4),(-3.1,-.5,-14.2),(-3.1,-.5,-17.4)):   # curtain rails between the beds
        g=O['dorm']; g.pipe([(x0,y_(z),2.35),(x1,y_(z),2.35)],.012,'steel_rail',6); [g.pipe([(x,y_(z),2.35),(x,y_(z),3.4)],.006,'steel_rail',4) for x in(x0+.05,(x0+x1)/2,x1-.05)]; e=q.choice((x0,x1-.5)); n=9
        R=[[(e+.5*k/n+.02*math.sin(j),y_(z)+.045*math.sin(k*2.3+j*.3)*(1+.3*j),2.34-(1.5+.12*nz(k*.7,z))*j/4) for k in range(n+1)] for j in range(5)]; g.strip(R,'sheet_fabric',True); g.strip([[(p[0],p[1]+.004,p[2]) for p in r] for r in R[::-1]],'sheet_fabric',True)
    # day room: a painted lake somebody loved, faded; hatch to nowhere
    W=S.W('day','n'); g=O['day']; u0,u1,v0,v1=2.2,7.4,1.05,2.95; k_=right(W); fx=lambda t:(u0+(u1-u0)*t if k_>0 else u1-(u1-u0)*t)
    def paint(ps,m,w): wquad(g,W,[(fx(a),v0+(v1-v0)*b) for a,b in ps],m,w)
    n=12
    for i in range(n): a,b=i/n,(i+1)/n; paint([(a,.50),(b,.50),(b,.98+.02*nz(b*5)),(a,.98+.02*nz(a*5))],'paper_m_sky' if False else 'print_sky',.0030); paint([(a,.02),(b,.02),(b,.50),(a,.50)],'print_hill_far',.0030)
    def hills(f,base,m,w): 
        for i in range(24): a,b=i/24,(i+1)/24; paint([(a,base),(b,base),(b,f(b)),(a,f(a))],m,w)
    hills(lambda t:.62+.13*nz(t*3.1,2.)+.05*nz(t*9,1.),.49,'print_hill',.0036); hills(lambda t:.53+.05*nz(t*7,5.)+.03*nz(t*19,3.),.46,'print_tree',.0042)
    for a,b,c in((.30,.36,.10),(.55,.28,.16),(.42,.20,.12),(.66,.40,.07),(.22,.26,.06)): paint([(a,b),(a+c,b),(a+c*.96,b+.012),(a+.01,b+.012)],'print_white',.0040)
    paint([(.70,.24),(.80,.24),(.785,.18),(.715,.18)],'print_dark',.0046); paint([(.748,.25),(.756,.25),(.756,.42),(.748,.42)],'print_dark',.0046)   # a boat without anybody in it
    for i in range(9): t=.03+.012*i+.02*q.random(); hh=.30+.22*q.random(); paint([(t-.018,.03),(t+.018,.03),(t,.03+hh)],'print_tree',.0050); t=.97-.012*i-.02*q.random(); paint([(t-.02,.03),(t+.02,.03),(t,.03+hh*.9)],'print_tree',.0052)
    for i in range(16): s=(fx(q.uniform(.05,.95)),v0+(v1-v0)*q.uniform(.08,.92)); blot(g,pt(*W,*s),W[2],q.uniform(.03,.17),q.choice(('conc_yellow_a','conc_yellow_b')),11,i*7,.8,.0062)
    for a,b in((u0-.03,u1+.03),): [slab(g,*W,a,b,v-.02,v+.02,0,.014,'wood_panel_b',cut=1.2) for v in(v0,v1)]; [slab(g,*W,u-.02,u+.02,v0,v1,0,.014,'wood_panel_b',cut=1.) for u in(a,b)]
    W=S.W('day','w'); lightwindow(S,'day','w',-13.0,seed=21); lightwindow(S,'day','w',-16.4,seed=22); [S.radiator('day',W,u,10,.52) for u in(-13.0,-16.4)]
    # bath: drains, shower pipes, a rail for the curtains
    g=O['bath']
    for x,z in((-8.9,-24.6),(-6.0,-27.2),(-8.9,-30.0)):
        blot(g,(x,y_(z),0),(0,0,1),.55,'terr_stain',15,int(z*-9),1,.0022); g.lathe([(.13,.006),(.115,.008),(.105,.004),(0,.0042)][::-1],(x,y_(z),0),'steel_worn',16); [g.box((.17-.05*abs(k),.009,.003),(x,y_(z)+k*.028,.0065),'ink_dark') for k in range(-3,4)]
    W=S.W('bath','n'); S.pipe_run('bath',*W,-10.6,-4.3,2.32,.032,'steel_worn',.08)
    for i in range(5): u=-10.0+1.3*i; g.pipe([pt(*W,u,2.32,.08),pt(*W,u,2.40,.12),pt(*W,u,2.42,.30),pt(*W,u,2.34,.38)],.013,'steel_worn',6); g.lathe([(.018,.06),(.055,.0),(.05,-.012),(0,-.012)][::-1],pt(*W,u,2.28,.39),'steel_worn',12); g.pipe([pt(*W,u,1.15,.03),pt(*W,u,2.32,.08)],.012,'steel_worn',6); [g.lathe([(.034,-.012),(.034,.012)],pt(*W,u+d,1.12,.07),m_,8,'Y',cap=(1,1)) for d,m_ in((-.07,'card_blue'),(.07,'card_red'))]; slab(g,*W,u-.11,u+.11,1.10,1.14,.0,.05,'steel_worn',b=.006); drip(g,pt(*W,u+.02,1.09,.0),W[2],q.uniform(.4,.9),.05,'rust_stain',i,.003)
    W=S.W('bath','e'); S.pipe_run('bath',*W,-32.6,-21.6,2.62,.05,'paint_grey',.12); lightwindow(S,'bath','s',-6.2,1.0,.9,1.55,31,.25)
    # chapel: panelling, roof beams, the blind window, a runner between the benches
    panels(S,'chapel',1.2,.80,('wood_panel_a','wood_panel_b','wood_panel_a'),((.22,1.06),),'wood_panel_b'); g=O['chapel']; h=4.4
    for z in(-31.4,-29.0,-26.6,-24.2,-22.2):
        g.box((7.8,.20,.26),(0,y_(z),h-.13),'wood_beam',b=.012,cut=1.1,skip='-x+x+z')
        for k in(-1,1): g.pipe([(k*3.88,y_(z),h-1.25),(k*3.72,y_(z),h-1.15),(k*3.1,y_(z),h-.50),(k*2.55,y_(z),h-.24)],.07,'wood_beam',6,smooth=False); g.box((.16,.20,1.4),(k*3.82,y_(z),h-.75),'wood_beam',b=.01,cut=1.); g.box((.24,.26,.14),(k*3.79,y_(z),h-1.50),'wood_beam',b=.02)
    for x in(-2.4,-.8,.8,2.4): g.box((.11,11.4,.12),(x,y_(-27.1),h-.06),'wood_beam',cut=1.4,skip='-y+y+z')
    W=S.W('chapel','s'); c=(0,2.75); R=.74
    P=lambda r,a,w:pt(*W,c[0]+r*math.cos(a),c[1]+r*math.sin(a),w)
    n=28
    for i in range(n):   # stone ring, set in
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
        for r0,r1,w0,w1,m in((R+.16,R+.13,.0,.05,'conc_grey_b'),(R+.13,R+.02,.05,.05,'conc_grey_a'),(R+.02,R,.05,.012,'conc_grey_b')): face(g,[P(r0,a,w0),P(r0,b,w0),P(r1,b,w1),P(r1,a,w1)],m,tuple(Vector(W[2])*.7+(Vector(P(1,(a+b)/2,0))-Vector(P(0,0,0)))*(.5 if r0>R+.14 else -.5 if r0<R+.1 else 0)))
        face(g,[P(R,a,.010),P(R,b,.010),P(0,0,.010)],'void',W[2])
    for i in range(8):
        a=2*math.pi*(i+.5)/8; m=('blind_glass_a','blind_glass_c','blind_glass_a','blind_glass_d','blind_glass_a','blind_glass_b','blind_glass_a','blind_glass_c')[i]
        ps=[(R*.30*math.cos(a+t)+0,R*.30*math.sin(a+t)) for t in(-.32,.32)]+[(R*r*math.cos(a+t),R*r*math.sin(a+t)) for r,t in((.72,.34),(.90,.20),(.95,0),(.90,-.20),(.72,-.34))]
        if i!=5: wquad(g,W,[(c[0]+x,c[1]+v) for x,v in ps],m,.018)
        g.pipe([P(.20,a+.39,.022),P(R,a+.39,.022)],.016,'iron_dark',4)
    blot(g,P(0,0,.018),W[2],.17,'blind_glass_d',12,3,1.); g.pipe([P(.20,2*math.pi*k/16,.022) for k in range(16)],.016,'iron_dark',4,closed=True)
    wquad(g,W,[(-.055,1.30),(.055,1.30),(.055,1.95),(-.055,1.95)],'conc_white_a',.0032); wquad(g,W,[(-.22,1.68),(.22,1.68),(.22,1.78),(-.22,1.78)],'conc_white_a',.0036)   # the pale place where a cross hung
    for i in range(9): z0=-32.3+1.0*i; face(g,[(-.55,y_(z0),.005),(.55,y_(z0),.005),(.55,y_(z0+1.0),.005),(-.55,y_(z0+1.0),.005)],'carpet_aisle',(0,0,1)); [face(g,[(k*.50-.025,y_(z0),.0062),(k*.50+.025,y_(z0),.0062),(k*.50+.025,y_(z0+1.),.0062),(k*.50-.025,y_(z0+1.),.0062)],'carpet_edge',(0,0,1)) for k in(-1,1)]
    face(g,[(-2.6,y_(-23.2),.0),(2.6,y_(-23.2),.0),(2.6,y_(-23.2),.14),(-2.6,y_(-23.2),.14)],'wood_panel_b',(0,1,0)); 
    g.box((5.2,1.78,.14),(0,y_(-22.31),.07),'wood_floor_c',b=.01,cut=.9,skip='-z-y'); S.col('step',(5.2,1.8,.14),(0,y_(-22.3),.07))
    for sd,k in(('w',-1),('e',1)):   # lamp brackets without lamps, prayer boards
        W=S.W('chapel',sd)
        for z in(-30.2,-27.8,-25.4): g.pipe([pt(*W,z,2.1,0),pt(*W,z,2.05,.12),pt(*W,z,2.15,.22),pt(*W,z,2.24,.22)],.011,'brass',6); g.lathe([(.015,0),(.05,.02),(.055,.035)],pt(*W,z,2.22,.22),'brass',6); drip(g,pt(*W,z,2.0,0),W[2],.4,.05,'conc_wet',int(-z),.003)
    # treatment: ceiling track with a hook, a row of sockets, a lead curtain rail
    g=O['treat']; h=3.2; 
    for x in(6.4,8.6): g.box((.06,10.6,.05),(x,y_(-27.1),h-.03),'steel_rail',cut=1.6,skip='+z')
    g.box((2.5,.12,.08),(7.45,y_(-26.2),h-.09),'steel_dark',b=.01); g.pipe([(7.6,y_(-26.2),h-.1),(7.6,y_(-26.2),2.35)],.012,'steel',6); g.pipe([(7.6+.05*math.cos(a/8*5),y_(-26.2),2.30+.05*math.sin(a/8*5)) for a in range(8)],.012,'steel',6)
    W=S.W('treat','n')
    for i in range(7): u=4.7+.9*i; slab(g,*W,u-.09,u+.09,1.16,1.30,0,.03,'bakelite_plastic',b=.006); [blot(g,pt(*W,u+k*.035,1.23,.03),W[2],.014,'brass',8,1,1.,.002) for k in(-1,1)]
    slab(g,*W,4.4,10.4,1.34,1.40,0,.05,'steel_dark',b=.006,cut=1.4); W=S.W('treat','s'); lightwindow(S,'treat','s',7.4,1.0,1.4,1.7,41,.1)
    W=S.W('treat','w'); slab(g,*W,-25.3,-23.7,1.75,2.45,0,.05,'opal_glass_a',b=.004); [slab(g,*W,a,b,c_,d,0,.07,'steel_dark',b=.006,cut=.8) for a,b,c_,d in((-25.36,-23.64,1.70,1.75),(-25.36,-23.64,2.45,2.50),(-25.36,-25.3,1.75,2.45),(-23.7,-23.64,1.75,2.45))]   # viewer for pictures of heads
    for k in range(3):
        u=-25.02+.52*k; wquad(g,W,[(u-.20,1.82),(u+.20,1.82),(u+.20,2.38),(u-.20,2.38)],'ink_dark',.0525); blot(g,pt(*W,u,2.13,.0525),W[2],.155,'opal_glass_b',14,k+2,1.2,.001); blot(g,pt(*W,u,2.15,.0525),W[2],.13,'opal_glass_d',14,k+2,1.2,.002); blot(g,pt(*W,u+.02,2.17,.0525),W[2],(.05,.05,.085)[k],'ink_dark',9,k,1.,.003)
    # isolation cells
    pads(S,'cell_1',1,None,5); pads(S,'cell_2',2,('it has','my voice'),6); pads(S,'cell_3',1,None,8)
    for rid in('cell_1','cell_2','cell_3'):
        r=S.R[rid]; g=O[rid]; x,z=(r['x0']+r['x1'])/2,(r['z0']+r['z1'])/2; g.lathe([(.16,0),(.16,-.04),(.13,-.10),(.0,-.12)][::-1],(x,y_(z),2.7),'opal_glass_b',12); [g.pipe([(x+.17*math.cos(a),y_(z)+.17*math.sin(a),2.7),(x+.15*math.cos(a),y_(z)+.15*math.sin(a),2.57),(x,y_(z),2.55)],.006,'iron_dark',4) for a in(0,1.05,2.1,3.14,4.19,5.24)]; S.floorstains(rid,4,'ink_stain',.25)
        for i in range(1,4): face(g,[(r['x0'],y_(r['z0']+.85*i-.008),.002),(r['x1'],y_(r['z0']+.85*i-.008),.002),(r['x1'],y_(r['z0']+.85*i+.008),.002),(r['x0'],y_(r['z0']+.85*i+.008),.002)],'ink_seam',(0,0,1))
    # Helen's room: stars on the paper, half of it torn down
    rid='helen'; g=O[rid]
    for sd in 'nsew':
        W=S.W(rid,sd)
        for a,b in S.free(rid,sd,.2,2.2,.12,.3):
            for i in range(int((b-a)/.31)):
                for j in range(7):
                    u=a+.12+i*.31+(.155 if j%2 else 0); v=.26+j*.30
                    if u>b-.05: continue
                    r=.020+.010*((i*7+j*3)%3)/2; t=.3*((i*5+j)%4); wquad(g,W,[(u+(r if k%2==0 else r*.45)*math.cos(t+k*math.pi/4),v+(r if k%2==0 else r*.45)*math.sin(t+k*math.pi/4)) for k in range(8)],'paper_child_star',.0022)
            for k in range(max(1,int((b-a)/.95))):   # torn strips: ragged upright shapes, the paper hangs down in a tongue
                u=q.uniform(a+.2,b-.25); w=q.uniform(.22,.62); t0=2.33; L=q.uniform(.5,1.9); n=7
                if u+w>b: w=b-u-.02
                e=[(u+.05*q.random(),u+w-.05*q.random()) for _ in range(n)]; e[-1]=(u+w*.12,u+w*.85)
                for i in range(n-1): va,vb=t0-L*i/(n-1),t0-L*(i+1)/(n-1); wquad(g,W,[(e[i+1][0]-.012,vb),(e[i+1][1]+.012,vb),(e[i][1]+.012,va),(e[i][0]-.012,va)],'paper_child_back',.0030); wquad(g,W,[(e[i+1][0],vb),(e[i+1][1],vb),(e[i][1],va),(e[i][0],va)],'conc_cream_wet' if q.random()<.3 else 'conc_cream_b',.0040)
                x0_,x1_=e[-1]; T_=[[pt(*W,x0_-.012*i-.01,t0-L+.01-dv*min(L,.8),dw),pt(*W,x1_+.012*i+.01,t0-L+.01-dv*min(L,.8)*1.12,dw*1.2)] for i,(dv,dw) in enumerate(((0,.005),(-.05,.05),(.02,.095),(.18,.10),(.40,.075),(.52,.09)))]; g.strip(T_,'paper_child_back'); g.strip([[p for p in r][::-1] for r in T_],'paper_child_a')
    for i in range(14): r=S.R[rid]; x,z=q.uniform(r['x0']+.2,r['x1']-.2),q.choice((r['z0']+q.uniform(.1,.5),r['z1']-q.uniform(.1,.5))); a=q.random()*6.28; S_=flat(g,x,y_(z),.006+.0006*i,a,q.uniform(.08,.2),q.uniform(.12,.4),seed=i,curl=corner(.12,.2,1,1,.12,.03)); S_.body(q.choice(('paper_child_back','paper_child_a')),2,2)
    # nurses, records, Vorne
    g=O['nurse']; W=S.W('nurse','n'); lightwindow(S,'nurse','e',-20.6,1.0,1.3,1.35,51,.0); W=S.W('nurse','s'); slab(g,*W,15.4,17.2,1.42,1.55,0,.12,'wood_white',b=.006); [slab(g,*W,15.55+.3*k,15.60+.3*k,1.34,1.42,.03,.09,'brass') for k in range(6)]
    g=O['records']; W=S.W('records','e'); [slab(g,*W,-16.6,-10.8,v,v+.03,0,.03,'steel_dark',cut=1.4) for v in(1.9,2.3)]; S.pipe_run('records',*S.W('records','n'),14.4,19.8,2.5,.05,'paint_grey',.1)
    panels(S,'private'); g=O['private']; r=S.R['private']
    for sd in 'nsew': W=S.W('private',sd); a,b=S.span('private',sd); slab(g,*W,a,b,2.86,3.0,0,.12,'conc_cream_a',b=.04,cut=1.5); slab(g,*W,a,b,2.80,2.86,0,.05,'conc_cream_b',b=.01,cut=1.5)
    g.lathe([(.55,0),(.52,-.03),(.36,-.035),(.33,-.06),(.12,-.07),(.0,-.09)][::-1],(0,y_(-40.6),3.0),'conc_cream_a',20); a,b,c_,d=-3.7,3.7,-44.2,-37.0
    for x0,x1,z0,z1 in((a,b,c_,c_+.16),(a,b,d-.16,d),(a,a+.16,c_,d),(b-.16,b,c_,d)): face(g,[(x0,y_(z0),.003),(x1,y_(z0),.003),(x1,y_(z1),.003),(x0,y_(z1),.003)],'carpet_edge',(0,0,1))
    # the years
    for rid,n in(('entry',14),('south',30),('west',26),('east',26),('north',28),('dorm',18),('day',18),('treat',22),('records',10),('nurse',10),('bath',10),('lift',8),('helen',6)): S.scuffs(rid,n)
    for rid,n in(('entry',5),('south',9),('west',9),('east',7),('north',9),('dorm',8),('day',6),('bath',9),('chapel',5),('treat',6),('records',3)): S.runs(rid,n,'conc_cream_wet' if rid not in('bath','treat') else 'conc_wet')
    for rid,n in(('entry',4),('south',8),('west',8),('east',8),('north',8),('dorm',7),('day',6),('bath',6),('chapel',5),('treat',5),('records',3),('nurse',2)): S.cracks(rid,n)
    for rid,n in(('entry',1),('south',4),('west',4),('east',3),('north',4),('dorm',3),('day',2),('bath',2)): S.holesinplaster(rid,n)
    for rid in halls: S.cracks(rid,3,.2,'mortar_sea_dark')
    S.badtiles('bath',12,7); S.badtiles('treat',6,4)
    for rid,n,m in(('entry',4,'ink_shoe'),('south',7,'ink_shoe'),('west',6,'ink_shoe'),('east',6,'ink_shoe'),('north',7,'ink_shoe'),('dorm',7,'ink_shoe'),('day',6,'ink_stain'),('treat',6,'terr_stain'),('records',3,'terr_stain'),('nurse',3,'terr_stain'),('chapel',3,'ink_dark'),('private',5,'ink_dark')): S.floorstains(rid,n,m)
    for rid,n in(('entry',3),('south',7),('west',6),('east',8),('north',5),('day',5),('dorm',5),('records',16),('nurse',7),('treat',4),('private',4)): S.papers(rid,n)
    S.wheels('entry',[(.5+.2*math.sin(k*.5),-.8-.6*k) for k in range(11)]); S.wheels('south',[(-10+.6*k,-8.9+.2*math.sin(k*.4)) for k in range(34)]); S.wheels('east',[(12.4+.15*math.sin(k*.5),-10.4-.6*k) for k in range(30)]); S.wheels('west',[(-12.6+.15*math.sin(k*.4),-11-.6*k) for k in range(28)]); S.wheels('treat',[(10.6-.5*k,-28+.10*k) for k in range(6)])
    S.rings(); S.lift_buttons('lift',S.W('lift','e'),.7)
    S.finish('wards_shell',[('entry',(0,-.4,1.6),(-1.2,7.6,1.35),18),('south',(-2,8.4,1.6),(9,9.2,1.3)),('west',(-12.3,12,1.6),(-12.6,22,1.3)),('dorm',(-1.2,11.4,1.6),(-7,18.5,1.5),18),('day',(9.8,11.6,1.65),(3.2,20.5,1.45),18),('bath',(-10,22.3,1.6),(-6.5,31,1.3),18),('chapel',(0,32.3,1.65),(0,22,2.0),18),('treat',(10.2,31.8,1.65),(5.5,24,1.5),18),('cell',(-14.6,17.9,1.6),(-17.6,16.6,1.2),16),('helen',(-14.7,27.2,1.55),(-18.5,31.5,1.3),18),('nurse',(14.8,23.4,1.6),(18.8,18,1.3),18),('private',(0,37,1.6),(-2.4,44,1.5),18)])

# =================================================================== Area 4
def ringpt(r,a,z,c=(0,20)): return (c[0]+r*math.cos(a),c[1]+r*math.sin(a),z)     # a = -90 degrees is the south, where the bridge lands
def railing(S,g,r,gap,sign_,z=0.,n=44):
    """Round railing with an opening of +-gap metres at the south; sign_: which side the kick plate is on."""
    e=math.asin(gap/r); A=[-math.pi/2+e+(2*math.pi-2*e)*i/n for i in range(n+1)]; m='steel_rail'
    for h,rr in((1.05,.024),(.72,.014),(.40,.014)): g.pipe([ringpt(r,a,h) for a in A],rr,m,6)
    for i in range(0,n+1,2): p=ringpt(r,A[i],0); g.pipe([p,(p[0],p[1],1.05)],.021,m,6,cap=False); g.lathe([(.055,.0),(.055,.012),(.022,.014)],p,'steel_dark',7)
    g.strip([[ringpt(r,a,.0) for a in A],[ringpt(r,a,.11) for a in A]],'steel_plate_a'); g.strip([[ringpt(r-.006,a,.11) for a in A],[ringpt(r-.006,a,.0) for a in A]],'steel_plate_a')
    for i in range(0,n,2): a=(A[i]+A[i+2])/2; L=2*r*math.sin((A[i+2]-A[i])/2)+.04; p=ringpt(r,a,.55); S.col('rail',(.07,L,1.1),p,a)
    return A
def person_outline():   # a grown person with the arms close to the body, 1.75 high, middle at 0
    R=[(.0,1.75),(.055,1.74),(.092,1.69),(.10,1.62),(.085,1.55),(.055,1.51),(.055,1.47),(.17,1.43),(.225,1.37),(.245,1.20),(.265,1.0),(.27,.80),(.245,.76),(.215,.85),(.20,1.02),(.175,.95),(.185,.80),(.165,.45),(.125,.10),(.15,.02),(.05,.0),(.045,.45),(.012,.76)]
    return R+[(-x,v) for x,v in R[1:]][::-1]
def core():
    CON=('conc_raw_a','conc_raw_b')
    LK={'lift':LIFT,'plant':dict(low='mortar_plant',hl=1.3,up=('conc_a','conc_b'),floor=('plain',('conc_floor_a','conc_floor_b','conc_floor_c'),.9),ceil='flat',cm=('conc_a','conc_b','conc_c'),skirt='trim_dark',dado='trim_dark'),
     'corehall':dict(low='conc_raw_b',hl=.44,up=('conc_raw_a','conc_raw_c'),floor=None,ceil='flat',cm=('conc_raw_b','conc_raw_a'),skirt=None,dado=None,step=1.3,dirt=.6),
     'cabin':dict(low='mortar_cabin',hl=1.0,up=('board_panel_a','board_panel_b'),floor=('plain',('rub_cabin_a','rub_cabin_b'),.6),ceil='board',skirt='trim_dark',dado='steel_rail',step=.6,dirt=.8),
     'pump':dict(low='mortar_pump',hl=1.9,up=('conc_a','conc_c'),floor=('plain',('conc_floor_b','conc_floor_a','conc_floor_c'),1.0),ceil='flat',cm=('conc_c','conc_a'),skirt='trim_dark',dado='trim_sea'),
     'cast':dict(low='conc_dust_b',hl=1.4,up=('conc_dust_a','conc_dust_b'),floor=('plain',('conc_dust_b','conc_dust_a','conc_dust_c'),.8),ceil='flat',cm=('conc_dust_b','conc_dust_c'),skirt=None,dado=None,dirt=.55),
     'tunnel':dict(low=('mortar_brick_a','mortar_brick_b','mortar_brick_c'),hl=2.0,up=('mortar_brick_b','mortar_brick_a'),floor=('plain',('conc_floor_b','conc_floor_a'),.75),ceil='flat',cm=('conc_raw_b','conc_raw_a'),skirt=None,dado=None,step=.5),'private':PRIVATE}; LK['gas']=dict(LK['pump'],low='mortar_gas',hl=1.4,dado='trim_dark')
    S=Shell('core',LK,41); S.bare(); O=S.O; q=S.q; H=S.R['hall']; g=O['hall']; pit=S.P['pit']; C=(pit['x'],y_(pit['z'])); R0,R1,D=pit['r'],pit['island'],pit['deep']
    for d in S.P['doors']: S.doorframe(d,'wood_rich_b' if d['id']=='study' else 'steel_dark',.09 if d['w']>1.2 else .075)
    S.window(S.P['windows'][0],'steel_dark',4)
    # ---- the hall floor: concrete round a square of steel plates, and in it the hole
    Q=7.2; xs=spans(H['x0'],H['x1'],1.3,-Q,Q); zs=spans(H['z0'],H['z1'],1.3,pit['z']-Q,pit['z']+Q)
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            if abs((xs[i]+xs[i+1])/2)<Q and abs((zs[j]+zs[j+1])/2-pit['z'])<Q: continue
            S.cell(g,H,xs[i],xs[i+1],zs[j],zs[j+1],('conc_floor_a','conc_floor_b','conc_floor_c')[q.choice((0,0,0,1,1,2))])
    for k in range(1,9): v=pit['z']-Q-(k-4)*0; 
    def joint(x0,z0,x1,z1,w=.012): dx,dz=(w,0) if abs(x1-x0)<.01 else (0,w); face(g,[(x0-dx,y_(z0-dz),.0016),(x0+dx,y_(z0+dz),.0016),(x1+dx,y_(z1+dz),.0016),(x1-dx,y_(z1-dz),.0016)],'ink_seam',(0,0,1))
    for x in(-10.4,10.4): joint(x,H['z0'],x,H['z1'])
    for z in(-31.4,-9.4): joint(H['x0'],z,H['x1'],z)
    for x in(-5.2,0,5.2): joint(x,H['z0'],x,-27.3); joint(x,-12.7,x,H['z1'])
    n=64; A=[2*math.pi*i/n for i in range(n+1)]; sq=lambda a:Q/max(abs(math.cos(a)),abs(math.sin(a)))
    for i in range(n):
        a,b=A[i],A[i+1]; m=('steel_plate_a','steel_plate_b','steel_plate_c','steel_plate_a')[(i//4*3+i//8)%4]
        for r0,r1 in((R0-.02,lambda a:6.9),(6.9,sq)):
            f=lambda r,a:ringpt(r(a) if callable(r) else r,a,.004); face(g,[f(r0,a),f(r1,a),f(r1,b),f(r0,b)],m,(0,0,1))
        if i%4==0:   # seam, bolts and a chequered tread
            u=Vector((math.cos(a),math.sin(a),0)); t=Vector((-u.y,u.x,0))*.006; p,r=Vector(ringpt(R0,a,.0052)),Vector(ringpt(sq(a),a,.0052)); face(g,[p-t,p+t,r+t,r-t],'ink_seam',(0,0,1))
            for rr in(6.6,7.05): [screw(g,ringpt(rr,a+s*.02,.004),(0,0,1),.016,'steel_worn',h=.006) for s in(-1,1)]
        if i%2==0 and abs(((a+math.pi/2+math.pi)%(2*math.pi))-math.pi)>.2: f=lambda r,a:ringpt(r,a,.0062); face(g,[f(6.42,a),f(6.56,a+.03),f(6.56,a+.06),f(6.42,a+.03)],'paint_line_yellow',(0,0,1)) if q.random()>.15 else None
    for s in(-1,1): face(g,[(s*Q-.02,C[1]-Q,.0058),(s*Q+.02,C[1]-Q,.0058),(s*Q+.02,C[1]+Q,.0058),(s*Q-.02,C[1]+Q,.0058)],'ink_seam',(0,0,1)); face(g,[(-Q,C[1]+s*Q-.02,.0058),(Q,C[1]+s*Q-.02,.0058),(Q,C[1]+s*Q+.02,.0058),(-Q,C[1]+s*Q+.02,.0058)],'ink_seam',(0,0,1))
    # ---- the pit
    p=G(); GL=7.4; n=56; A=[2*math.pi*i/n for i in range(n+1)]; ZW=[0,-.32,-1.6,-3.2,-5.0,-6.2,-GL]
    p.strip([[ringpt(R0,a,.004) for a in A],[ringpt(R0,a,-.32) for a in A]][::-1],'steel_plate_b'); 
    for z0,z1 in zip(ZW[1:],ZW[2:]):
        for i in range(n): m='conc_raw_a' if (i//4+int(z0*-1))%3 else 'conc_raw_b'; face(p,[ringpt(R0+.03,A[i],z0),ringpt(R0+.03,A[i+1],z0),ringpt(R0+.03,A[i+1],z1),ringpt(R0+.03,A[i],z1)],m,(C[0]-ringpt(1,A[i],0)[0],C[1]-ringpt(1,A[i],0)[1],0))
        for i in range(0,n,2): m='conc_raw_b' if (i//8)%2 else 'conc_raw_c'; face(p,[ringpt(R1,A[i],z0),ringpt(R1,A[i+2],z0),ringpt(R1,A[i+2],z1),ringpt(R1,A[i],z1)],m,(math.cos(A[i]),math.sin(A[i]),0))
    face_i=[ringpt(R1,a,0) for a in A[:-1]]; m0=28
    for i in range(m0): a,b=2*math.pi*i/m0,2*math.pi*(i+1)/m0; [face(p,[ringpt(r0,a,.004),ringpt(r1,a,.004),ringpt(r1,b,.004),ringpt(r0,b,.004)] if r0 else [(*C,.004),ringpt(r1,a,.004),ringpt(r1,b,.004)],('steel_plate_a','steel_plate_c','steel_plate_b')[(i//7+k)%3],(0,0,1)) for k,(r0,r1) in enumerate(((0,1.3),(1.3,2.35),(2.35,R1)))]
    for k in range(8): a=math.pi/4*k; u=Vector((math.cos(a),math.sin(a),0)); t=Vector((-u.y,u.x,0))*.005; face(p,[Vector(ringpt(.05,a,.0055))-t,Vector(ringpt(.05,a,.0055))+t,Vector(ringpt(R1,a,.0055))+t,Vector(ringpt(R1,a,.0055))-t],'ink_seam',(0,0,1))
    p.strip([[ringpt(R1+.03,a,-.30) for a in A],[ringpt(R1+.03,a,.004) for a in A],[ringpt(R1-.05,a,.0045) for a in A]],'steel_plate_b')
    p.strip([[ringpt(R1,a,-.30) for a in A],[ringpt(R1+.03,a,-.30) for a in A]],'steel_plate_b')
    for z in(-1.6,-3.2,-5.0,-GL,-9.8,-12.2):   # steel hoops hold the shaft
        p.pipe([ringpt(R0-.05,a,z) for a in A[:-1]],.085,'iron_dark',4,closed=True,smooth=False); p.pipe([ringpt(R1+.05,a,z) for a in A[:-1:2]],.07,'iron_dark',4,closed=True,smooth=False)
    for i in range(16):   # concrete ribs
        a=2*math.pi*(i+.5)/16; w=.030
        for r0,rm in((R0+.05,R0-.26),): V=[ringpt(r,b,z) for z in(-.34,-D) for r,b in((r0,a-w),(rm,a-w),(rm,a+w),(r0,a+w))]; p.add(V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(0,3,2,1)][0:3]+[(0,3,2,1)],'conc_raw_b')
    for i,(a,r,m) in enumerate(((.35,.11,'zinc_duct'),(.42,.07,'paint_grey'),(1.9,.16,'paint_duct'),(2.0,.06,'steel_worn'),(3.5,.11,'zinc_duct'),(3.6,.09,'paint_grey'),(4.35,.05,'rubber'),(4.39,.05,'rubber'),(4.43,.05,'rubber'),(5.6,.16,'paint_duct'),(5.75,.07,'steel_worn'))): p.pipe([ringpt(R0-.30,a,.0-.35),ringpt(R0-.30,a,-D)],r,m,8,cap=False)
    a=.95; e=Vector((-math.sin(a),math.cos(a),0))*.22; b0,b1=Vector(ringpt(R0-.16,a,0)),Vector(ringpt(R0-.16,a,-D))   # a ladder that nobody comes up
    for s in(-1,1): p.pipe([b0+e*s+Vector((0,0,-.3)),b1+e*s],.022,'steel_rail',5)
    for k in range(38): z=-.45-.36*k; p.pipe([b0+e+Vector((0,0,z)),b0-e+Vector((0,0,z))],.012,'steel_rail',4,cap=False)
    for i in range(9):   # cables sag from the rim to the island
        a=.6+.75*i+.1*math.sin(i*3); z0,z1=-.9-.3*(i%3),-1.2-.45*(i%4); P0,P1=Vector(ringpt(R0-.02,a,z0)),Vector(ringpt(R1+.02,a+.12,z1))
        if abs((a%(2*math.pi))-1.5*math.pi)<.3: continue
        cable(p,[P0,P0.lerp(P1,.3)+Vector((0,0,-1.0)),P0.lerp(P1,.65)+Vector((0,0,-1.25)),P1],.045+.02*(i%2),'rubber',6,4)
    for k in range(5): a=.5+1.257*k; P0,P1=Vector(ringpt(R0,a,-11.2)),Vector(ringpt(R1,a,-11.2)); p.pipe([P0,P1],.13,'iron_dark',4,smooth=False)
    for i in range(22): a=q.random()*6.28; r_,z=(R0+.03,q.uniform(-7,-.6)) if q.random()<.7 else (R1,q.uniform(-7,-.6)); nn=(-math.cos(a),-math.sin(a),0) if r_>4 else (math.cos(a),math.sin(a),0); drip(p,ringpt(r_-(.02 if r_>4 else -.02),a,z),nn,q.uniform(.6,1.8),q.uniform(.08,.25),'conc_wet',i,.004)
    railing(S,p,6.7,.98,1); railing(S,p,2.52,.98,-1,n=24)
    for s in(-1,1):   # side rails at the landing, from the round rail to the edge
        for (y0,y1),nn in(((C[1]-6.63,C[1]-R0+.02),'out'),((C[1]-2.31,C[1]-R1+.02),'in')):
            for h_,rr in((1.05,.024),(.72,.014),(.40,.014)): p.pipe([(s*.98,y0,h_),(s*.98,y1,h_)],rr,'steel_rail',6)
            p.pipe([(s*.98,y1,0),(s*.98,y1,1.05)],.024,'steel_rail',6); S.col('rail',(.07,abs(y1-y0)+.05,1.1),(s*.98,(y0+y1)/2,.55))
    p.box((1.9,.30,.03),(0,C[1]-R0-.12,.012),'steel_plate_c',b=.006); O['pit']=p
    # the light from below: its own node, so that it can beat with the machine
    gl=G(); Zg=[-GL,-8.7,-10.0,-11.3,-12.7,-D]; n=40; A=[2*math.pi*i/n for i in range(n+1)]
    gl.strip([[ringpt(R0+.02,a,z) for a in A] for z in Zg][::-1],'pit_glow'); gl.strip([[ringpt(R1+.0,a,z) for a in A] for z in Zg],'pit_glow'); gl.strip([[ringpt(r,a,-D) for a in A] for r in(R0+.02,5.2,3.9,R1)],'pit_glow'); 
    base=common._paint
    def glow(objs,*a,**k):
        base(objs,*a,**k)
        for o in objs:
            if o.name!='glow_pit': continue
            me=o.data; ca=me.color_attributes['Color'].data
            for l in me.loops: z=me.vertices[l.vertex_index].co.z; r=math.hypot(me.vertices[l.vertex_index].co.x-C[0],me.vertices[l.vertex_index].co.y-C[1]); t=max(0,min(1,(-z-GL)/(D-GL))); f=t*t*(.55+.45*nz(me.vertices[l.vertex_index].co.x*.5,me.vertices[l.vertex_index].co.y*.5,z)); ca[l.index].color=(.80*f,.27*f*(.45+.55*t),.06*f*t,1)
    # ---- the hall walls: marks of the boards it was cast in, ribs, corbels, beams
    ribs={'e':(-7.4,-10.4,-16.2,-19.6,-23.0,-26.4,-32.4),'w':(-7.4,-10.0,-16.2,-19.6,-23.0,-26.4,-29.8),'n':(-9.8,-6.4,-3.0,3.0,6.4,9.8),'s':(-11.4,-4.0,4.0,7.6,11.2)}
    for sd in 'nsew':
        W=S.W('hall',sd); a0,b0_=S.span('hall',sd)
        for v in(1.2,2.4,3.6,4.8,6.0,7.2,8.4):
            for a,b in S.free('hall',sd,v-.05,v+.05,.1): wquad(g,W,[(a,v-.007),(b,v-.007),(b,v+.007),(a,v+.007)],'ink_seam',.003)
        for i in range(int((b0_-a0)/2.4)+1):
            u=a0+1.2+2.4*i
            if u>b0_-.2: continue
            lo=0 if any(a<u<b for a,b in S.free('hall',sd,0,3.4,.1)) else 3.6
            wquad(g,W,[(u-.007,lo),(u+.007,lo),(u+.007,9.5),(u-.007,9.5)],'ink_seam',.003)
            for j in range(8):
                for d in(-.6,.6):
                    v=.6+1.2*j
                    if v>lo and a0<u+d<b0_ and (i+j)%2==0 and (lo or any(a<u+d<b for a,b in S.free('hall',sd,0,3.4,.1))): blot(g,pt(*W,u+d,v),W[2],.028,'conc_dark',6,1,1.,.004)
        for u in ribs[sd]:
            slab(g,*W,u-.32,u+.32,0,9.5,0,.42,'conc_raw_c',b=.03,cut=1.6,skip='-z+z'); c0,c1=pt(*W,u-.32,0,0),pt(*W,u+.32,2.4,.42); S.col('rib',tuple(abs(x-y) for x,y in zip(c0,c1)),tuple((x+y)/2 for x,y in zip(c0,c1)))
            if sd in 'ew': slab(g,*W,u-.32,u+.32,6.75,7.25,.40,.85,'conc_raw_c',b=.03)
            chips(g,pt(*W,u-.30,.3,.42),pt(*W,u-.30,2.6,.42),W[2],(0,1,0) if sd in 'ew' else (-1,0,0),6,.05,.03,'conc_dust_b',int(abs(u)*7)+ord(sd))
            for k in range(2): drip(g,pt(*W,u+q.uniform(-.2,.2),q.uniform(3,7),.42),W[2],q.uniform(.8,2.2),q.uniform(.04,.12),'conc_wet',int(abs(u)*13)+k,.004)
    for z in(-10.4,-16.2,-23.0,-26.4,-30.6): g.box((26,.55,.75),(0,y_(z),9.5-.375),'conc_raw_c',b=.03,cut=2.6,skip='-x+x+z')
    # crane: rails on the corbels, a bridge of two girders at the far end, the hook over the north floor
    for s in(-1,1):
        X=s*12.3; g.box((.26,27.8,.05),(X,y_(-20.1),7.28),'steel_rail',cut=3); g.box((.05,27.8,.26),(X,y_(-20.1),7.43),'steel_rail',cut=3); g.box((.14,27.8,.05),(X,y_(-20.1),7.58),'steel_worn',cut=3)
        g.box((.45,2.3,.42),(X-s*.05,y_(-29.2),7.82),'paint_duct',b=.03); [g.lathe([(.17,-.05),(.17,.05)],(X,y_(-29.2+d),7.72),'steel_worn',12,'X',cap=(1,1)) for d in(-.8,.8)]
    for z in(-28.7,-29.7): g.box((24.4,.24,.62),(0,y_(z),8.18),'paint_duct',b=.02,cut=2.4); [g.box((.02,.26,.62),(-11.4+1.9*i,y_(z),8.18),'steel_dark') for i in range(13)]
    g.box((1.5,1.5,.5),(6.4,y_(-29.2),8.74),'paint_duct',b=.04); g.lathe([(.28,-.5),(.28,.5)],(6.4,y_(-29.2),8.95),'steel_dark',12,'X',cap=(1,1)); [g.wire((6.4+a,y_(-29.2),8.5),(6.4+a*.4,y_(-29.2),4.9),.012,'steel_dark') for a in(-.22,-.08,.08,.22)]
    g.box((.34,.20,.50),(6.4,y_(-29.2),4.70),'red_worn_paint',b=.04); g.pipe([(6.4+.17*math.cos(t)*1.,y_(-29.2),4.15+.17*math.sin(t)) for t in[1.57,.9,.2,-.5,-1.2,-1.9,-2.6,-3.2]]+[(6.4-.13,y_(-29.2),4.27)],.035,'steel_worn',7); g.pipe([(6.4,y_(-29.2),4.32),(6.4,y_(-29.2),4.5)],.04,'steel_worn',7)
    # big air ducts, trays full of cables, and the cables that go to the machine
    def duct(pts,r,m='zinc_duct',n=16):
        g.pipe(pts,r,m,n)
        for a,b in zip(pts,pts[1:]):
            a,b=Vector(a),Vector(b); L=(b-a).length; u=(b-a)/L
            for k in range(1,int(L/2.2)+1): c=a+u*(L*k/(int(L/2.2)+1)); g.pipe([c-u*.03,c+u*.03],r+.03,m,n)
    duct([(-9.0,y_(-6.3),6.3),(-9.0,y_(-8.6),6.3),(-9.0,y_(-32.0),6.3),(-9.0,y_(-33.9),6.3)],.52); duct([(12.95,y_(-31.0),5.7),(9.2,y_(-31.0),5.7),(-5.5,y_(-31.0),5.7),(-8.8,y_(-31.0),6.3)],.40); duct([(9.4,y_(-6.3),7.9),(9.4,y_(-27.0),7.9),(9.4,y_(-27.0),9.45)],.34,'paint_duct',12)
    for z in(-12,-18,-24.8): [g.wire((-9.0+s*.5,y_(z),6.5),(-9.0+s*.5,y_(z),9.5),.012,'steel_dark') for s in(-1,1)]; g.box((.16,.16,.14),(9.4,y_(z),8.4),'steel_dark'); g.wire((9.4,y_(z),8.2),(9.4,y_(z),9.5),.016,'steel_dark')
    for k in range(4): z=-10.5-6*k; g.box((.7,.5,.06),(-9.0,y_(z),5.76),'steel_dark'); [g.box((.66,.02,.05),(-9.0,y_(z)+.09*i,5.72),'steel_worn',rot=(.5,0,0)) for i in(-2,-1,0,1,2)]
    for sd,X,zz in(('e',12.35,4.55),('w',-12.35,4.75)):
        for s in(-1,1): g.box((.02,27.4,.10),(X+s*.24,y_(-20.1),zz),'steel_worn',cut=3.4)
        for i in range(36): g.box((.48,.03,.015),(X,y_(-6.8-.76*i),zz-.035),'steel_worn')
        for z in ribs[sd]: g.box((.62,.05,.05),(X,y_(z)+.0,zz-.07),'steel_dark')
        for k in range(7): g.pipe([(X-.18+k*.058+.015*math.sin(i*1.9+k),y_(-6.6-i*1.94),zz+.005+.012*math.sin(i*2.1+k*2)) for i in range(15)],(.028,.018,.024,.014,.03,.02,.024)[k],('rubber','rubber','paint_grey','rubber','rubber','steel_dark','rubber')[k],5,smooth=True)
    hub=(C[0],C[1],8.75); g.pipe([(hub[0]+1.25*math.cos(a),hub[1]+1.25*math.sin(a),hub[2]) for a in[2*math.pi*k/20 for k in range(20)]],.07,'steel_dark',6,closed=True); [g.wire((hub[0]+1.25*math.cos(a),hub[1]+1.25*math.sin(a),hub[2]),(hub[0]+1.6*math.cos(a),hub[1]+1.6*math.sin(a),9.5),.018,'steel_dark') for a in(.4,1.97,3.54,5.11)]
    for i,(X,z,y0) in enumerate(((12.3,-19.6,4.7),(12.3,-23,4.7),(-12.3,-19.6,4.9),(-12.3,-23,4.9),(12.3,-16.2,4.7),(-12.3,-16.2,4.9),(-6.4,-33.6,5.6),(3,-33.6,5.6))):
        P0=Vector((X*.98,y_(z),y0)); a=math.atan2(y_(z)-hub[1],X); P1=Vector((hub[0]+1.25*math.cos(a),hub[1]+1.25*math.sin(a),hub[2])); 
        for k in range(2): o=Vector((.0,.12*k,0)); cable(g,[P0+o,P0.lerp(P1,.33)+Vector((0,0,-.25-.2*(i%3)-.18*k)),P0.lerp(P1,.68)+Vector((0,0,-.55-.15*(i%2)-.12*k)),P1+o],.045-.012*k,'rubber',6,4)
    # a gallery high on the west wall, its ladder cut off
    W=S.W('hall','w'); g.box((1.0,13.2,.05),(-12.05,y_(-21.4),5.55),'steel_plate_b',cut=2); [g.pipe([(-11.58,y_(-14.9-.0),h),(-11.58,y_(-27.9),h)],r,'steel_rail',5) for h,r in((6.6,.022),(6.1,.014))]; [g.pipe([(-11.58,y_(-14.9-1.3*i),5.55),(-11.58,y_(-14.9-1.3*i),6.6)],.018,'steel_rail',5) for i in range(11)]
    for s in(-1,1): g.pipe([(-11.5,y_(-28.0)+s*.2,5.6),(-11.5,y_(-28.0)+s*.2,2.7+.25*s)],.022,'steel_rail',5)
    [g.pipe([(-11.5,y_(-28.0)-.2,5.4-.33*k),(-11.5,y_(-28.0)+.2,5.4-.33*k)],.013,'steel_rail',4) for k in range(8)]
    # words
    W=S.W('hall','n'); wtext(g,W,'CORE',1.5,0,5.0,'conc_dark',res=2); wtext(g,S.W('hall','e'),'PUMPS',.34,-13,2.95,'conc_dust_a'); wtext(g,S.W('hall','e'),'GAS',.34,-29.4,2.75,'conc_dust_a'); wtext(g,S.W('hall','w'),'CASTING',.34,-12.6,2.95,'conc_dust_a'); wtext(g,S.W('hall','w'),'TUNNEL',.26,-32.2,2.62,'conc_dust_a'); wtext(g,S.W('hall','s'),'CONTROL',.30,-7.6,2.62,'conc_dust_a'); wtext(g,S.W('hall','s'),'LIFT',.34,0,3.6,'conc_dust_a')
    slab(g,*W,-.42,.42,2.34,2.50,0,.02,'wood_rich_b'); wtext(g,W,'DR. A. VORNE',.085,0,2.42,'brass_bright',.0215)
    for i in range(14): u=-3.0+.45*i; ww=S.W('hall','s'); wquad(g,ww,[(u,3.22),(u+.22,3.22),(u+.34,3.40),(u+.12,3.40)],'paint_line_yellow' if u<2.7 else 'conc_dark',.004) if -3.0<u<2.7 else None
    # a drain across the south floor
    for x0,x1 in((-12.6,-3.4),(3.4,12.6)):
        face(g,[(x0,y_(-8.6),.0022),(x1,y_(-8.6),.0022),(x1,y_(-8.3),.0022),(x0,y_(-8.3),.0022)],'ink_dark',(0,0,1)); m=int((x1-x0)/.09); [face(g,[(x0+.09*i,y_(-8.6),.0042),(x0+.09*i+.035,y_(-8.6),.0042),(x0+.09*i+.035,y_(-8.3),.0042),(x0+.09*i,y_(-8.3),.0042)],'steel_worn',(0,0,1)) for i in range(m)]
    # ---- dock and store
    W=S.W('dock','w'); g=O['dock']; wtext(g,W,'LEVEL 3',.30,-4.6,2.15,'conc_dark'); W=S.W('dock','e'); S.extinguisher('dock',W,-4.9); S.conduit('dock',W,-1.2,1.45,3.1); wtext(g,W,'STAFF ONLY',.15,-4.6,2.35,'conc_dark')
    for sd in 'ew': S.pipe_run('dock',*S.W('dock',sd),-6.1,-.1,2.9,.07,'paint_grey',.16); [slab(g,*S.W('dock',sd),a,b,.28,.44,0,.05,'rubber',b=.01) for a,b in S.free('dock',sd,.2,.5,.15,.4)]
    for i in range(20): x=-2.95+.30*i; face(g,[(x,y_(-5.95),.003),(x+.15,y_(-5.95),.003),(x+.27,y_(-5.75),.003),(x+.12,y_(-5.75),.003)],'paint_line_yellow',(0,0,1)) if q.random()>.12 else None
    g=O['store']; [slab(g,*S.W('store','e'),-5.8,-.8,v,v+.03,0,.05,'steel_dark',cut=1.8) for v in(1.4,2.0)]; [g.pipe([pt(*S.W('store','e'),-5.5+.7*i,1.40,.04),pt(*S.W('store','e'),-5.5+.7*i,1.36,.12),pt(*S.W('store','e'),-5.5+.7*i,1.42,.15)],.008,'steel_worn',5) for i in range(7)]; W=S.W('store','n'); [cable(g,[pt(*W,u+.2*math.cos(t)*(1+.1*k),1.65+.26*math.sin(t),.05+.02*k) for t in[.7*j for j in range(10)]],.016,'rubber',5,2) for k,u in enumerate((5.0,7.4))]
    # ---- control cabin: perforated panels, and a picture of the whole plant in lamps and lines
    g=O['cabin']; W=S.W('cabin','w'); a,b=-5.4,-1.2; slab(g,*W,a,b,.95,2.35,0,.06,'cab_grey',b=.01); wquad(g,W,[(a+.06,1.01),(b-.06,1.01),(b-.06,2.29),(a+.06,2.29)],'dial_face',.0605); k_=right(W); U=lambda t:(a+b)/2+k_*t
    c=(U(.9),1.62)
    for r0,m in((.47,'ink_dark'),(.45,'dial_face'),(.21,'ink_dark'),(.19,'dial_face')): blot(g,pt(*W,*c),W[2],r0/.9,m,26,1,1.,.0615+.0004*(.5-r0)) if False else face(g,[pt(*W,c[0]+r0*math.cos(2*math.pi*k/28),c[1]+r0*math.sin(2*math.pi*k/28),{.47:.0615,.45:.0630,.21:.0645,.19:.0660}[r0]) for k in range(28)],m,W[2])
    def ln(ps,m,w=.035):
        for (u0,v0),(u1,v1) in zip(ps,ps[1:]): hx,hv=(0,w/2) if abs(v1-v0)<1e-4 else (w/2,0); wquad(g,W,[(min(u0,u1)-hx-(w/2 if hv else 0),min(v0,v1)-hv-(w/2 if hx else 0)),(max(u0,u1)+hx+(w/2 if hv else 0),min(v0,v1)-hv-(w/2 if hx else 0)),(max(u0,u1)+hx+(w/2 if hv else 0),max(v0,v1)+hv+(w/2 if hx else 0)),(min(u0,u1)-hx-(w/2 if hv else 0),max(v0,v1)+hv+(w/2 if hx else 0))],m,.0675)
    for v,m,x in((2.05,'card_red',-1.6),(1.62,'card_blue',-1.75),(1.20,'sticker_yellow_paint',-1.5)): ln([(U(x),v),(U(-.4),v),(U(-.4),1.62+(v-1.62)*.3),(U(.45),1.62+(v-1.62)*.3)],m); [face(g,[pt(*W,U(x_)+.045*math.cos(t),v+.045*math.sin(t),.0688) for t in[2*math.pi*k/10 for k in range(10)]],'ink_dark',W[2]) for x_ in(x,-.85)]; [g.pipe([pt(*W,U(x_),v,.06),pt(*W,U(x_),v,.075)],.022,'lamp_off_glass' if False else 'glass_dark_ink',8) for x_ in(x,-.85)]
    ln([(U(.9),1.41),(U(.9),1.15)],'ink_dark',.05); S_=wsheet(g,W,U(0),1.65,b-a,1.3,.069); [S_.type(t,x,v,.034,'ink',mono=False,align='C',bold=.15,wob=0) for t,x,v in(('VALVES',-1.2,.52),('BRIDGE',.9,-.60),('CORE',.9,-.012))]
    S.conduit('cabin',S.W('cabin','e'),-1.4,1.45,2.6); S.pipe_run('cabin',*S.W('cabin','s'),-10.8,-3.4,2.45,.03,'paint_grey',.08)
    for sd in 'sew':   # holes of the panels, in rows
        W=S.W('cabin',sd)
        for a,b in S.free('cabin',sd,1.1,2.4,.15,.5):
            if sd=='w': continue
            for i in range(int((b-a)/.60)): [wquad(g,W,[(u0-.008,v-.008),(u0+.008,v-.008),(u0+.008,v+.008),(u0-.008,v+.008)],'ink_dark',.003) for u0 in[a+.1+.6*i+.1*k for k in range(5)] for v in(1.2,1.35,1.5,1.65,1.8,1.95,2.1,2.25)]
    # ---- pumps and gas: pipes on the walls, a trench with a grating, a beam with a chain hoist
    for rid,x0,x1,z0,z1,h in(('pump',13.2,25,-19,-7.4,5.0),('gas',13.2,23,-33.6,-21.8,4.0)):
        g=O[rid]; zc=(z0+z1)/2; g.box((x1-x0,.18,.03),((x0+x1)/2,y_(zc),h-.02),'steel_dark',cut=2); g.box((x1-x0,.03,.28),((x0+x1)/2,y_(zc),h-.16),'paint_duct',cut=2); g.box((x1-x0,.18,.03),((x0+x1)/2,y_(zc),h-.31),'paint_duct',cut=2)
        for z in(z0+2.6,z1-2.6): g.box((x1-x0,.3,.34),((x0+x1)/2,y_(z),h-.17),'conc_c',b=.02,cut=2,skip='-x+x+z')
        T0=x0+1.4; face(g,[(T0,y_(z0+.95),.0022),(x1-.9,y_(z0+.95),.0022),(x1-.9,y_(z0+.55),.0022),(T0,y_(z0+.55),.0022)],'ink_dark',(0,0,1)); m=int((x1-.9-T0)/.11); [face(g,[(T0+.11*i,y_(z0+.95),.0044),(T0+.11*i+.04,y_(z0+.95),.0044),(T0+.11*i+.04,y_(z0+.55),.0044),(T0+.11*i,y_(z0+.55),.0044)],'steel_worn',(0,0,1)) for i in range(m)]
    g=O['pump']; X=20.5; g.box((.34,.42,.34),(X,y_(-13.2),4.45),'paint_duct',b=.04); 
    for k in range(20): t=k%2*math.pi/2; c=Vector((X+.05,y_(-13.2),4.2-.085*k)); u=Vector((math.cos(t),math.sin(t),0)); g.pipe([c+u*.022+Vector((0,0,.045)),c+u*.022-Vector((0,0,.045)),c-u*.022-Vector((0,0,.045)),c-u*.022+Vector((0,0,.045))],.007,'steel_worn',4,closed=True)
    W=S.W('pump','n')
    for v,r,m in((.75,.13,'paint_duct'),(1.25,.10,'paint_grey'),(3.1,.16,'zinc_duct')): S.pipe_run('pump',*W,13.5,24.8,v,r,m,r+.10,n=10)
    for u in(16.0,19.6,23.2): g.pipe([pt(*W,u,.75,.23),pt(*W,u,3.1,.26)],.07,'paint_grey',8); g.pipe([pt(*W,u,1.95,.23),pt(*W,u,2.05,.23)],.13,'steel_dark',10); c=Vector(pt(*W,u,2.0,.46)); g.pipe([c+Vector((.12*math.cos(t),0,.12*math.sin(t))) for t in[2*math.pi*k/12 for k in range(12)]],.012,'red_worn_paint',5,closed=True); g.pipe([pt(*W,u,2.0,.30),tuple(c)],.014,'steel_worn',5); [g.wire(c+Vector((.12*math.cos(t),0,.12*math.sin(t))),c-Vector((.12*math.cos(t),0,.12*math.sin(t))),.008,'red_worn_paint') for t in(.3,1.87)]; a,b=pt(*W,u-.15,0,0),pt(*W,u+.15,2.2,.45); 
    a,b=pt(*W,13.3,0,0),pt(*W,24.9,2.2,.38); S.col('pipes',tuple(abs(x-y) for x,y in zip(a,b)),tuple((x+y)/2 for x,y in zip(a,b)))
    W=S.W('pump','e'); slab(g,*W,-15.6,-11.2,1.2,2.5,0,.08,'cab_grey',b=.012); [gauge_at(g,W,-15.1+.62*i,2.12,.17,q.uniform(-40,220)) for i in range(7)]; [slab(g,*W,-15.25+.62*i,-14.95+.62*i,1.55,1.66,.08,.10,'dial_face') for i in range(7)]; [g.pipe([pt(*W,-15.1+.62*i,1.2,.04),pt(*W,-15.1+.62*i,.0,.04)],.014,'steel_worn',5) for i in range(7)]; wtext(g,S.W('pump','s'),'PUMPS RUN DAY AND NIGHT',.20,19.2,2.6,'conc_dark',res=1)
    g=O['gas']; W=S.W('gas','e')
    for i in range(9): u=-31.6+.95*i; g.pipe([pt(*W,u,0,.12),pt(*W,u,2.7,.12),pt(*W,u,2.9,.20)],.045,('paint_grey','steel_worn','paint_duct')[i%3],7); g.pipe([pt(*W,u,1.10,.12),pt(*W,u,1.22,.12)],.075,'brass',8); slab(g,*W,u-.10,u+.10,1.14,1.18,.19,.21,'iron_dark')
    S.pipe_run('gas',*W,-33.4,-22,2.95,.12,'zinc_duct',.22,n=10); a,b=pt(*W,-33.2,0,0),pt(*W,-23.6,2.2,.22); S.col('pipes',tuple(abs(x-y) for x,y in zip(a,b)),tuple((x+y)/2 for x,y in zip(a,b)))
    W=S.W('gas','n'); slab(g,*W,17.0,20.4,2.0,3.5,0,.05,'steel_dark'); [face(g,[pt(*W,17.05,2.05+.145*i,.055),pt(*W,20.35,2.05+.145*i,.055),pt(*W,20.35,2.16+.145*i,.13),pt(*W,17.05,2.16+.145*i,.13)],'zinc_duct',(0,-1,-.4)) for i in range(10)]; W=S.W('gas','w'); wtext(g,W,'NO OPEN FIRE',.26,-25.4,2.4,'paint_line_red'); W=S.W('gas','s'); wtext(g,W,'GAS',.7,18.2,2.7,'conc_dark')
    # ---- casting room: half moulds of people on the wall, plaster everywhere, bare feet that walked out
    g=O['cast']; W=S.W('cast','n'); Z=person_outline()
    for i,u in enumerate((-21.9,-20.7,-19.5,-18.3,-17.1)):
        slab(g,*W,u-.40,u+.40,.62,2.72,0,.13,'conc_white_a',b=.025,cut=.7); inset=[(u+x*1.05,.80+v*1.0) for x,v in Z]; wquad(g,W,inset,'conc_dust_b',.1320); wquad(g,W,[(u+x*.93,.83+v*.975) for x,v in Z],'conc_vest_a',.1335); [slab(g,*W,u+s*.30-.03,u+s*.30+.03,2.70,2.95,.02,.05,'iron_dark') for s in(-1,1)]
        if i==3: blot(g,pt(*W,u,1.75,.134),W[2],.5,'conc_lath',9,4,.35,.002)
    slab(g,*W,-22.6,-16.4,2.92,2.98,0,.08,'iron_dark'); wtext(g,W,'WET',.16,-15.2,2.2,'conc_lath',res=1)
    prints=[(-19.5+.02*k,-20.9+.62*k) if k<9 else (-19.35+.62*(k-8),-15.4+.33*(k-8)) for k in range(18)]
    for k,(x,z) in enumerate(prints):
        x2,z2=prints[min(k+1,17)] if k<17 else (x+.5,z+.2); d=Vector((x2-x,-(z2-z),0)).normalized(); sd=Vector((-d.y,d.x,0))*(.10 if k%2 else -.10); c=Vector((x,y_(z),0))+sd; ang=math.atan2(d.y,d.x); blot(g,c+d*.06,(0,0,1),.050,'conc_white_a',9,k,.8,.003,ang); blot(g,c-d*.075,(0,0,1),.034,'conc_white_a',8,k+40,.9,.003); [blot(g,c+d*(.125-.006*abs(j-1))+sd.normalized()*(-.030+.017*j),(0,0,1),.011,'conc_white_a',5,j,1.,.003) for j in range(5)]
    for i in range(40): r=S.R['cast']; x,z=q.uniform(r['x0']+.3,r['x1']-.3),q.uniform(r['z0']+.2,r['z0']+7); blot(g,(x,y_(z),0),(0,0,1),q.uniform(.03,.28)*(1 if q.random()<.4 else .4),'conc_white_a',11,i,q.uniform(.6,1),.0022)
    for i in range(26): w=S.places(S.R['cast'],.2,2.6,.2); w and [blot(g,pt(*w[0],w[1],w[2]),w[0][2],e:=q.uniform(.02,.10),'conc_white_a',9,i,q.uniform(.7,1.2),.003),drip(g,pt(*w[0],w[1],w[2]),w[0][2],q.uniform(.1,.5),e*.5,'conc_white_a',i,.0032)]
    for x in(-23.0,-19.6,-16.2): g.box((.09,13.6,.12),(x,y_(-14.8),3.94),'steel_dark',cut=2.6,skip='-y+y+z')
    for x,z,L in((-19.6,-18.4,1.5),(-19.6,-16.6,1.1),(-16.2,-17.2,1.7),(-23,-15.4,1.3)): g.wire((x,y_(z),3.9),(x,y_(z),3.9-L),.010,'steel_dark'); g.pipe([(x+.05*math.cos(t),y_(z),3.9-L-.05+.05*math.sin(t)) for t in[1.57,.7,-.2,-1.1,-2,-2.9]],.010,'steel_worn',5)
    S.pipe_run('cast',*S.W('cast','w'),-21.4,-8.2,2.9,.06,'paint_grey',.14)
    # ---- tunnel: rings, pipes on both sides, cages of dead lamps
    for rid,ax,L0,L1,sds in(('tun_a','z',-33.6,-22.0,('w','e')),('tun_b','x',-22.8,-13.4,('n','s'))):
        g=O[rid]; r=S.R[rid]
        for k,sd in enumerate(sds):
            W=S.W(rid,sd); lo,hi=(L0,L1) if not(rid=='tun_a' and sd=='e') else (-30.6,L1)
            for v,rr,m in(((2.25,.09,'zinc_duct'),(2.02,.05,'paint_grey'),(1.86,.03,'steel_worn')) if k==0 else ((2.28,.06,'paint_duct'),(2.10,.04,'rubber'),(2.0,.03,'rubber'))): S.pipe_run(rid,*W,lo,hi,v,rr,m,rr+.05,n=7,step=2.4)
        for i in range(int((L1-L0)/2.4)+1):
            t=L0+.9+2.4*i
            if t>L1: continue
            if ax=='z': g.box((2.96,.12,.10),((r['x0']+r['x1'])/2,y_(t),2.55),'iron_dark'); [g.box((.08,.12,2.6),(x,y_(t),1.3),'iron_dark') for x in((r['x0']+.04,r['x1']-.04) if t>-30.6 else (r['x0']+.04,))]
            else: g.box((.12,2.96,.10),(t,y_((r['z0']+r['z1'])/2),2.55),'iron_dark'); [g.box((.12,.08,2.6),(t,y_(z),1.3),'iron_dark') for z in((r['z0']+.04,r['z1']-.04))]
    for rid in('tun_a','tun_b'):   # brick courses, and the upright joints in patches where the soot came off
        for sd in 'nsew':
            W=S.W(rid,sd)
            for a,b in S.free(rid,sd,0,2.0,.10,.2):
                for k in range(1,34): wquad(O[rid],W,[(a,.077*k-.005),(b,.077*k-.005),(b,.077*k+.005),(a,.077*k+.005)],'ink_seam',.0025)
                for _ in range(int((b-a)*1.1)):
                    u,k0=a+q.uniform(.2,max(.3,b-a-1.2)),q.randrange(1,24)
                    for j in range(q.randrange(3,8)):
                        for i in range(q.randrange(2,5)): x=round(u/.225)*.225+.225*i+(.1125 if (k0+j)%2 else 0); a+.02<x<b-.02 and wquad(O[rid],W,[(x-.004,.077*(k0+j)),(x+.004,.077*(k0+j)),(x+.004,.077*(k0+j+1)),(x-.004,.077*(k0+j+1))],'ink_seam',.0026)
    W=S.W('tun_a','w'); g=O['tun_a']; S_=wsheet(g,W,-27.4,1.45,1.2,.6,.004); S_.hand('do not turn your back',-.5,.06,.075,'chalk_ink',bold=.10); W=S.W('tun_b','n'); S_=wsheet(O['tun_b'],W,-17.4,1.5,1.2,.6,.004); [S_.ink([(-.5+.06*i,.1),(-.49+.06*i,-.08)],.008,'chalk_ink') for i in range(4)]; S_.ink([(-.54,-.05),(-.26,.07)],.008,'chalk_ink'); [S_.ink([(-.14+.06*i,.1),(-.13+.06*i,-.08)],.008,'chalk_ink') for i in range(3)]
    # ---- study
    panels(S,'study'); g=O['study']
    for sd in 'nsew': W=S.W('study',sd); a,b=S.span('study',sd); slab(g,*W,a,b,2.86,3.0,0,.12,'conc_cream_a',b=.04,cut=1.8)
    for x0,x1,z0,z1 in((-4.2,4.2,-41.8,-41.64),(-4.2,4.2,-35.16,-35.0),(-4.2,-4.04,-41.8,-35),(4.04,4.2,-41.8,-35)): face(g,[(x0,y_(z0),.003),(x1,y_(z0),.003),(x1,y_(z1),.003),(x0,y_(z1),.003)],'carpet_edge',(0,0,1))
    # ---- the years
    for rid,n in(('hall',26),('dock',14),('store',10),('cabin',8),('pump',12),('gas',10),('lift',8)): S.scuffs(rid,n)
    S.runs('hall',30,'conc_wet',None,3.0); [S.runs(r_,n,'conc_wet') for r_,n in(('dock',5),('store',4),('pump',8),('gas',7),('tun_a',5),('tun_b',4))]
    for rid,n in(('dock',4),('store',4),('pump',6),('gas',6),('cast',5)): S.cracks(rid,n)
    S.cracks('hall',12,1.0,'conc_dark',.32,9,.007)
    for rid,n,m,b in(('hall',22,'conc_wet',.6),('hall',10,'conc_dark',.5),('dock',5,'conc_wet',.4),('store',4,'conc_wet',.4),('pump',9,'conc_dark',.7),('gas',6,'conc_wet',.5),('tun_a',5,'conc_dark',.4),('tun_b',4,'conc_dark',.4),('study',4,'ink_dark',.3)):
        if rid!='hall': S.floorstains(rid,n,m,b)
        else:
            for i in range(n):
                x,z=q.uniform(-12.4,12.4),q.uniform(-33.4,-6.8)
                if math.hypot(x,z+20)>10.2 or (abs(x)>7.6 or abs(z+20)>7.6): blot(O['hall'],(x,y_(z),0),(0,0,1),q.uniform(.1,b),m,13,int(q.random()*999),q.uniform(.5,1),.0026)
    for i in range(34):   # concrete that fell
        x,z=q.choice((-1,1))*q.uniform(8,12.4),q.uniform(-33.4,-7); S.crumb(O['hall'],x,z,q.uniform(.03,.16),None,'conc_raw_c')
    for rid,n in(('cabin',9),('study',6),('dock',3),('store',5)): S.papers(rid,n,('SHIFT LOG','PRESSURE','NIGHT 31','ORDERS'))
    S.wheels('dock',[(.6+.1*math.sin(k),-.4-.6*k) for k in range(10)]); S.rings(); S.lift_buttons('lift',S.W('lift','e'),.7)
    gl.obj('glow_pit'); common._paint=glow
    S.finish('core_shell',[('hall',(0,6.9,1.65),(-1,20,2.6),15),('hall2',(-11.5,32.2,1.65),(5,17,3.2),15),('pit',(4.6,14.9,1.65),(1.4,18.2,-8),20),('dock',(.3,.3,1.6),(-.4,7,1.5),16),('cabin',(-3.6,1.4,1.6),(-9.5,5,1.3),16),('pump',(14,17.6,1.65),(24,9.5,1.6),16),('gas',(14,23,1.65),(22,32.5,1.6),16),('cast',(-14,9.5,1.65),(-21,20.5,1.3),16),('tunnel',(-24.5,22.4,1.6),(-24.3,32,1.3),16),('study',(0,35.2,1.6),(-2.4,42,1.4),18)])
    common._paint=base
def gauge_at(g,W,u,v,r,ang):
    c=Vector(pt(*W,u,v,.08)); n=Vector(W[2]); e=Vector((0,0,1)).cross(n); z=Vector((0,0,1)); P=lambda t,rr,w:c+e*rr*math.cos(t)+z*rr*math.sin(t)+n*w
    k=16; A=[2*math.pi*i/k for i in range(k)]; g.strip([[P(t,r*1.08,0) for t in A],[P(t,r*1.08,.04) for t in A],[P(t,r*.96,.04) for t in A],[P(t,r*.94,.02) for t in A]],'steel_dark',True,True); g.add([P(t,r*.95,.02) for t in A],[tuple(range(k))],'dial_face')
    for i in range(9): t=math.radians(225-33.75*i); g.quad(P(t-.02,r*.74,.022),P(t+.02,r*.74,.022),P(t+.02,r*.90,.022),P(t-.02,r*.90,.022),'ink') if False else g.add([P(t-.03,r*.74,.022),P(t-.03,r*.90,.022),P(t+.03,r*.90,.022),P(t+.03,r*.74,.022)],[(0,1,2,3)][::1],'ink') 
    t=math.radians(ang); g.add([P(t-1.57,r*.05,.024),P(t,r*.80,.024),P(t+1.57,r*.05,.024)],[(0,1,2)],'ink_red'); g.add([P(a,r*.12,.026) for a in A[::2]],[tuple(range(8))],'black_crackle')
# =================================================================== Area 5
def echo():
    LK={'memory':dict(low='mint_even_ink',hl=1.30,up=('cream_even_ink',),floor=('plain',('terr_a',),.6),ceil='board_clean',skirt='trim_even_ink',dado='trim_even_ink',dirt=.06),
     'vest':dict(low='conc_vest_b',hl=1.2,up=('conc_vest_a','conc_vest_b'),floor=('plain',('conc_dark','conc_vest_a','conc_dark'),.75),ceil='flat',cm=('conc_vest_a','conc_vest_b'),skirt='iron_dark',dado=None,dirt=.8),
     'home':dict(low='mortar_home',hl=.92,up=(('paper_home_a','paper_home_b'),),floor=('check',('rub_home_a','rub_home_b'),.3),ceil='flat',cm=('conc_home_a','conc_home_b'),skirt='wood_white',dado='wood_white',step=.40,dirt=.40)}
    S=Shell('echo',LK,51); S.bare(skip=('vest_b',)); del S.O['vest_b']; O=S.O; q=S.q; D={d['id']:d for d in S.P['doors']}
    # the two small rooms are one mesh, set down twice: the frame belongs to it, and so does everything one can see from the door
    va=O['vest_a']; S.doorframe(D['in'],'paint_door',g=va); S.doorframe(D['home'],'wood_white'); S.origin['vest_a']=(0,-.2,0)
    S.window(S.P['windows'][0],'wood_white',2,'wood_white',g=O['home'])
    W=S.W('vest_a','s'); g=va; g.pipe([(0,y_(1.7),2.7),(0,y_(1.7),2.2)],.006,'rubber',4); g.lathe([(.0,.10),(.022,.09),(.026,.0),(.018,-.01)][::-1],(0,y_(1.7),2.12),'bakelite_plastic',8); g.lathe([(.016,0),(.032,-.04),(.030,-.07),(.0,-.095)][::-1],(0,y_(1.7),2.12),'tube_off_glass',8)
    S.pipe_run('vest_a','x',3.2,(0,1,0),-1.45,1.45,2.45,.04,'steel_dark',.10,step=1.5); S.conduit('vest_a',S.W('vest_a','n'),.95,1.35,2.7); 
    for k in range(3): slab(g,*W,-.62+.62*k-.015,-.62+.62*k+.015,1.58,1.66,0,.012,'iron_dark'); g.pipe([pt(*W,-.62+.62*k,1.60,.01),pt(*W,-.62+.62*k,1.57,.06),pt(*W,-.62+.62*k,1.62,.08)],.007,'iron_dark',5)
    slab(g,*W,-.95,.95,1.55,1.69,0,.008,'wood_beam'); S.cracks('vest_a',4); S.runs('vest_a',4,'conc_dark'); S.floorstains('vest_a',4,'ink_dark',.3); S.scuffs('vest_a',5); [S.crumb(g,q.uniform(-1.2,1.2),q.choice((.5,2.9)),q.uniform(.02,.06),None,'conc_vest_a') for _ in range(9)]
    base=common._paint
    def twice(objs,*a,**k):
        base(objs,*a,**k); o=bpy.data.objects['room_vest_a']; b=link(bpy.data.objects.new('room_vest_b',o.data)); b.location=(14.2,19.5,0); b.rotation_euler=(0,0,math.pi/2)
    # the corridor: everything that hung in the Laboratories and nothing that happened there
    a,b=O['hall_a'],O['hall_b']; W=S.W('hall_a','e'); wtext(a,W,'LEVEL 1',.30,-3.2,1.95,'trim_green',res=2); wtext(a,W,'LABORATORIES',.13,-3.2,1.68,'trim_green',res=2)
    S.pipe_run('hall_a','z',-1.5,(1,0,0),-.05,-20.95,2.50,.065,'pipe_even_ink',.22,hang=2.7); S.pipe_run('hall_a','z',-1.5,(1,0,0),-.05,-20.7,2.55,.035,'red_even_ink',.40,hang=2.7); S.pipe_run('hall_a','z',-1.5,(1,0,0),-.05,-20.9,2.33,.025,'brass',.10)
    S.pipe_run('hall_b','x',-21,(0,-1,0),-1.28,13.95,2.50,.065,'pipe_even_ink',.22,hang=2.7); S.pipe_run('hall_b','x',-21,(0,-1,0),-1.10,13.95,2.55,.035,'red_even_ink',.40,hang=2.7); S.pipe_run('hall_b','x',-21,(0,-1,0),-1.40,13.95,2.33,.025,'brass',.10)
    for rid in('hall_a','hall_b'):   # every tile alike: joints on an exact 15 cm grid
        for sd in 'nsew':
            W=S.W(rid,sd)
            for j in range(1,9):
                for u0,u1 in S.free(rid,sd,.15*j-.01,.15*j+.01,.05,.05): wquad(O[rid],W,[(u0-.05,.15*j-.0025),(u1+.05,.15*j-.0025),(u1+.05,.15*j+.0025),(u0-.05,.15*j+.0025)],'joint_even_ink',.0016)
            for u0,u1 in S.free(rid,sd,.0,1.0,.05,.05):
                for i in range(math.ceil(u0/.15),int(math.floor(u1/.15))+1): wquad(O[rid],W,[(.15*i-.0025,.12),(.15*i+.0025,.12),(.15*i+.0025,1.285),(.15*i-.0025,1.285)],'joint_even_ink',.0016)
    for s in(-1,1): a.box((.018,17.9,.07),(1.18+s*.16,9.0,2.47),'steel',cut=1.8)
    for i in range(36): a.box((.32,.022,.012),(1.18,.25+i*.5,2.445),'steel')
    for k,(m,r) in enumerate((('rubber',.02),('rubber',.016),('paint_blue',.012),('rubber',.018),('paint_grey',.014))): a.pipe([(1.06+k*.055,.05+17.9*i/6,2.475) for i in range(7)],r,m,5)
    def line(g,pts,m,w=.035):
        for (x0,z0),(x1,z1) in zip(pts,pts[1:]): dx,dz=(w,0) if abs(x1-x0)<.01 else (0,w); e=w*(1 if dx else 0); face(g,[(min(x0,x1)-w,y_(min(z0,z1)-w),.0035),(max(x0,x1)+w,y_(min(z0,z1)-w),.0035),(max(x0,x1)+w,y_(max(z0,z1)+w),.0035),(min(x0,x1)-w,y_(max(z0,z1)+w),.0035)],m,(0,0,1))
    for k,m in enumerate(('paint_line_yellow','paint_line_blue','paint_line_red')): x=1.02-.14*k; line(a,[(x,-.3),(x,-17.96)],m); line(b,[(x,-18.03),(x,-19.36-.14*k)],m); line(b,[(x+.071,-19.36-.14*k),(13.9,-19.36-.14*k)],m)
    # the kitchen: grooved boards below, paper with small flowers above
    g=O['home']; r=S.R['home']
    for sd in 'nsew':
        W=S.W('home',sd)
        for u0,u1 in S.free('home',sd,.12,.9,.08,.1):
            for i in range(1,int((u1-u0)/.115)): u=u0+.115*i; wquad(g,W,[(u-.003,.12),(u+.003,.12),(u+.003,.90),(u-.003,.90)],'conc_lath',.0022)
        for u0,u1 in S.free('home',sd,.95,2.5,.12,.15):
            for i in range(int((u1-u0)/.20)+1):
                for j in range(5):
                    u,v=u0+.10+.20*i,1.08+.31*j+(.155 if i%2 else 0)
                    if u>u1-.04 or v>2.42: continue
                    for s in(-1,1): wquad(g,W,[(u,v-.055),(u+s*.022,v-.030),(u+s*.016,v-.008),(u,v-.022)],'paper_home_leaf',.0022)
                    wquad(g,W,[(u+.019*math.cos(k*math.pi/3+.2*i),v+.012+.019*math.sin(k*math.pi/3+.2*i)) for k in range(6)],'paper_home_flower',.0024); wquad(g,W,[(u+.007*math.cos(k*math.pi/2),v+.012+.007*math.sin(k*math.pi/2)) for k in range(4)],'paper_home_a',.0032)
        W=S.W('home',sd); u0,u1=S.span('home',sd); slab(g,*W,u0,u1,2.52,2.60,0,.05,'wood_white',b=.012,cut=2)
    g.lathe([(.20,0),(.19,-.02),(.10,-.03),(.0,-.035)][::-1],(-5.15,y_(-9.6),2.6),'conc_home_a',14)
    for s in(-1,1):   # a short curtain at the window
        e0=-8+s*1.18; e1=-8+s*.62; n=8; R_=[[pt('z',-1.7,(-1,0,0),e0+(e1-e0)*i/n,2.16-(.95+.02*math.sin(i*2))*j/3,.10+.022*math.sin(i*2.1)*(1+.4*j)) for i in range(n+1)] for j in range(4)]; g.strip(R_,'linen_fabric',True); g.strip([[(p[0]+.004,p[1],p[2]) for p in r_] for r_ in R_[::-1]],'linen_fabric',True)
    g.pipe([pt('z',-1.7,(-1,0,0),-9.25,2.17,.10),pt('z',-1.7,(-1,0,0),-6.75,2.17,.10)],.010,'brass',6)
    # how tall the child was, on the door post: five pencil lines, then no more
    S_=Sheet(g,(-1.783,y_(-12.215),1.1),(0,1,0),(0,0,1),.08,1.1) if False else Sheet(g,pt('z',-1.7,(-1,0,0),-12.40,1.15,.0035),Vector((0,0,1)).cross(Vector((-1,0,0))),(0,0,1),.12,.8)
    for i,(v,t) in enumerate(((-.12,'5'),(-.05,'6'),(.02,'7'),(.075,'8'),(.135,'9'))): S_.ink([(-.045,v),(.02,v+.002)],.0022,'print_dark'); S_.hand(t,.028,v-.006,.018,'print_dark',bold=.12)
    S.scuffs('home',7); S.floorstains('home',3,'conc_lath',.10)
    common._paint=twice
    S.finish('echo_shell',[('hall',(0,.5,1.6),(.05,12,1.4),18),('corner',(-.9,17.2,1.6),(9,20,1.2),18),('vesta',(0,-.05,1.6),(0,-3,1.2),16),('vestb',(14.05,19.5,1.6),(17,19.5,1.2),16),('marks',(-3.0,12.4,1.45),(-1.7,12.3,1.15),35),('home',(-2.0,12.9,1.6),(-7.2,7.2,1.15),18),('home2',(-8.2,6.1,1.6),(-2.0,10.0,1.3),18)])
    common._paint=base
for f in(wards,)+tuple(globals()[k] for k in('core','echo') if k in globals()):
    if not ONLY or f.__name__+'_shell' in ONLY: f()
