from lib import *
T=lambda x:x
def dist(x,lpf,t=1.8,wet=-7): return room(lp(x,lpf,2),t,wet,lpf*.8,True,.03)
# --- typing: single strokes of a real mechanical keyboard
K=sorted(glob.glob('../sound-src/kb/keypress-*.wav')); E=[]
for f in K:
    x=mono(load(f)); x=trim(hp(x,60),-38,.002,.03); E.append((float(np.sqrt((x**2).mean())),len(x)/SR,x))
print('keys',[(round(db(a)),round(b,3)) for a,b,_ in E])
for i,(a,b,x) in enumerate(E[:14]): save(f'key_{i+1}',norm(fade(x[:int(.2*SR)],.0005,.03),-6),64)
for i,(a,b,x) in enumerate(E[14:17]): save(f'key_space_{i+1}',norm(fade(lp(rate(x,.72),6500,2)[:int(.24*SR)],.0005,.04),-5),64)
r=mix(.42,(rate(E[20][2],.66),0,0),(rate(E[21][2],.85),.055,-5),(rate(E[22][2],.6),.11,-9)); save('key_return',norm(fade(r,.0005,.1),-4),64)
# --- animals, far away in the forest
o=lambda a,b:fade(bp(gate(src('aporee_54452*/*.mp3',a,b),26,pc=30,k=2.2),520,2100,6),.08,.2)
save('owl_1',norm(dist(mix(3.4,(o(31.9,33.6),0,0),(o(36.5,38.4),1.5,-3)),1700),-7,-24),72)
save('owl_2',norm(dist(o(51.4,53.9),1700),-7,-24),72); save('owl_3',norm(dist(mix(4.2,(o(76.0,77.6),0,0),(o(80.9,83.4),1.7,-2)),1600),-7,-24),72)
q=lambda a,b:fade(hp(gate(src('nps-yell-sounds-raven/*.mp3',a,b),20,pc=15),300),.02,.08)
save('raven_1',norm(dist(q(3.85,6.0),3200),-7,-22),72); save('raven_2',norm(dist(q(6.5,8.9),3000),-7,-22),72)
w=src('nps-yell-sounds-wolves/*.mp3',3.3,8.6); w=gate(bp(w,300,1300,6),30,pc=35,k=3); w=fade(w,.15,1.4)
save('wolf_1',norm(dist(mix(8.5,(w,0,0,-.3),(rate(w,.86),1.4,-5,.5),(rate(w,1.12),2.6,-8,-.7)),1200,2.6,-5),-7,-22),80)
save('wolf_2',norm(dist(mix(7,(rate(w,.93),0,0,.2)),1100,2.6,-4),-7,-23),80)
# --- weather
s=src('aporee_21474*/*.wav',3,34,mono=False); s=hp(s,110); s=steady(s,1.2,.75); s2=src('aporee_34636*/*.mp3',20,51,mono=False); s2=steady(hp(s2,300),1.2,.8)
m=min(len(s),len(s2)); st=level(s[:m],-20)+level(lp(s2[:m],6500,2),-27); L=st if st.ndim==1 else st[:,0]; st=np.stack([L*.9+L[::-1]*.25,L[::-1]*.9+L*.25],1); y=loop(st,24,3,.5); save('storm',norm(y,-5,-19),96,24)
def dump(sd,n=1.5):
    g=np.random.default_rng(sd); t=np.arange(int(n*SR))/SR; e=np.minimum(1,t/.06)*np.exp(-t/.22)+.5*np.exp(-((t-.42)/.07)**2); z=bp(g.standard_normal((len(t),1)),250,3600,2)*e[:,None]
    c=src('oga-42-snow*/**/*.mp3',0,1.2) if glob.glob('../sound-src/oga-42-snow*/**/*.mp3',recursive=True) else mono(load(F('oga-walking-on-snow-sound/SnowWalk.ogg'),t=1.2))
    return mix(n+.4,(norm(z,-3),0,0),(norm(rate(trim(c),.6),-3),.36,-4),(norm(lp(g.standard_normal((int(.12*SR),1)),140)*np.exp(-np.arange(int(.12*SR))/SR/.03)[:,None],-3),.42,-3))
for i in(1,2): save(f'snow_fall_{i}',norm(fade(room(dump(i),.4,-16),.01,.3),-6,-22),64)
l=mono(load(F('oga-different-steps*/leaves01.ogg'))); l2=mono(load(F('oga-different-steps*/leaves02.ogg'))); print('leaves',len(l)/SR,len(l2)/SR)
rd=src('aporee_50463*/*.mp3',30,60); rd=hp(rd,900)
save('rustle_1',norm(fade(trim(hp(l,300))[:int(.9*SR)],.02,.3),-7,-24),64); save('rustle_2',norm(fade(trim(hp(l2,300))[:int(.9*SR)],.02,.3),-7,-24),64); save('rustle_3',norm(fade(rd[int(4*SR):int(5.6*SR)],.4,.7),-7,-24),64)
# --- machines
a=src('SSE_Library_ELECTRICITY/*Huge_hiss*',.15,2.6); h=src('SSE_Library_ELECTRICITY/*Huge_hiss*',2.85,4.4); z=src('SSE_Library_ELECTRICITY/*Electrical_arcing_and*',15.2,16.4)
save('sparks_1',norm(fade(hp(h,250)[:int(.75*SR)],.001,.4),-4,-18),72)
pop=lambda x,ts:mix(ts[-1]+.3,*[(fade(x[int(k*.13*SR):int((k*.13+.09)*SR)],.0005,.05),t,-2*k) for k,t in enumerate(ts)])
save('sparks_2',norm(pop(hp(a,250),[0,.07,.21,.26,.48]),-4,-19),72); save('sparks_3',norm(pop(hp(z,250),[0,.11,.16,.38]),-4,-19),72)
g=src('SSE_Library_MOTORS/*Large_industrial*',0,14); e=np.sqrt(uniform_filter1d((g**2).mean(1),int(.1*SR))); print('gen env',[round(db(v)) for v in e[::int(.5*SR)]])
d=src('GOLD_TAPE_40*/G40-14*',0,3); d=hp(d,45); k=[]
for i,(t,g_) in enumerate(((0,0),(.34,-2),(.62,-4),(1.05,-1),(1.24,-3),(1.4,-1),(1.53,0),(1.65,0))): k.append((fade(rate(d[int((.3+.21*i)*SR):int((.3+.21*i+.19)*SR)],.72+.04*i),.012,.11),t,g_))
save('generator_cough',norm(room(mix(2.1,*k),.5,-14),-3,-15),80)
b=src('GOLD_TAPE_32*/G32-17*',.5,2.0); b=fade(bp(b,250,3800),.006,.03); bz=np.concatenate([fade(b[:int(.42*SR)],.006,.03),np.zeros((int(.16*SR),1)),fade(b[int(.5*SR):int(.92*SR)],.006,.03)]); save('phone_ring',norm(bz,-6,-18),64)
c=mono(load(F('oga-mechanical-sounds/lightclunk1.wav'))); c2=mono(load(F('oga-mechanical-sounds/lightclunk2.wav'))); save('phone_pick',norm(fade(mix(.5,(trim(c),0,0),(trim(c2),.13,-4)),.001,.1),-5),64)
P=[mono(load(F(f'oga-10-clicks-and-switches/click.{i}.ogg'))) for i in(3,7,9)]; q=[trim(p) for p in P]; rt=trim(mono(load(F('oga-mechanical-sounds/rattle1.wav'))))[:int(.5*SR)]
save('film_load',norm(fade(mix(2.1,(q[0],0,0),(rate(q[1],.8),.28,-3),(norm(rt,-6),.5,-9),(trim(c2),.92,-6),(norm(rt,-6),1.15,-11),(q[2],1.55,-2),(rate(q[0],.7),1.78,0)),.001,.15),-5,-20),72)
# --- the trench
I=[mono(load(f)) for f in sorted(glob.glob('../sound-src/oga-ice-break*/*.ogg'))]
for i in(0,1): save(f'ice_{i+1}',norm(fade(room(lp(trim(I[i])[:int(1.1*SR)],7000,2),.6,-12),.001,.4),-5,-20),72)
t=np.arange(int(.35*SR))/SR; th=(np.sin(2*np.pi*(62*t-40*t**2))*np.exp(-t/.07))[:,None]; save('fall_thud',norm(room(mix(1.6,(th,0,0),(norm(dump(5,1.0),-3),0,-3),(trim(I[2])[:int(.8*SR)],.05,-14)),.5,-13),-3,-15),80)
M=[mono(load(F(f'oga-100-cc0-metal*/{n}.ogg'))) for n in('metal_spring_01','metal_sheet_03','metal_spring_02')]
save('fence_1',norm(fade(mix(1.3,(trim(M[0])[:int(.7*SR)],0,0),(rate(trim(M[2]),1.2)[:int(.5*SR)],.22,-6)),.002,.4),-6,-22),64); save('fence_2',norm(fade(mix(1.3,(rate(trim(M[2]),.9)[:int(.8*SR)],0,0),(trim(M[0])[:int(.5*SR)],.3,-7)),.002,.4),-6,-22),64)
print(json.dumps(LOOPS))
