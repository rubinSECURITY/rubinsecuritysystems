import json,numpy as np,scipy.io.wavfile as wf
from scipy.signal import butter,sosfilt
sr=48000;S=json.load(open('sched.json'));END=S['END'];N=int(END*sr)+sr
rng=np.random.default_rng(5)
def rd(p):
    r,x=wf.read(p);x=x.astype(np.float32);x/= (32768 if x.dtype!=np.float32 and np.abs(x).max()>2 else 1);return x
def load(p):
    r,x=wf.read(p)
    if x.dtype==np.int16:x=x/32768.
    return x.astype(np.float64)
vo_src=load('vo_proc.wav')
MJ=json.load(open('music.json'));mus=load(MJ['file'])[int(MJ['off']*sr):]
def flt(x,kind,f,o=4):return sosfilt(butter(o,f,kind,fs=sr,output='sos'),x,axis=0)
# phone-speaker friendly: lift mids/highs (+9 dB above ~300 Hz), tame sub bass
if MJ.get('eq',True):
    hi=flt(mus,'highpass',300,2);mus=flt(mus,'highpass',45,2)+hi*(10**(9/20)-1)
MUS_AUDIBLE_TARGET=None
VO=np.zeros((N,2));SFX=np.zeros((N,2))
for v in S['vo']:
    a,b=int(v['src0']*sr),int(v['src1']*sr);seg=vo_src[a:b].copy();f=int(.012*sr)
    seg[:f]*=np.linspace(0,1,f)[:,None];seg[-f:]*=np.linspace(1,0,f)[:,None]
    t0=int(v['t0']*sr);VO[t0:t0+len(seg)]+=seg
def put(sig,t,g=1.,pan=0.):
    i=int(t*sr);sig=np.asarray(sig)
    if sig.ndim==1:
        l=np.cos((pan+1)*np.pi/4);r=np.sin((pan+1)*np.pi/4);sig=np.stack([sig*l*1.414,sig*r*1.414],1)
    n=min(len(sig),N-i)
    if n>0:SFX[i:i+n]+=sig[:n]*g
T=lambda d:np.arange(int(d*sr))/sr
def noise(d):return rng.standard_normal(int(d*sr))
def env(d,a=.005,k=8):t=T(d);return np.minimum(1,t/a)*np.exp(-t*k)
def boom(d=1.6,f0=120,f1=38):t=T(d);f=f1+(f0-f1)*np.exp(-t*6);return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*2.6)*np.minimum(1,t/.004)
def click(g=1,hp=2000):return flt(noise(.03),'highpass',hp)*env(.03,.0005,180)*g
def zap(d=.35,seed=0):
    t=T(d);r=np.random.default_rng(seed);f=900+700*np.sin(2*np.pi*37*t)+r.standard_normal(len(t))*300
    s=np.sign(np.sin(2*np.pi*np.cumsum(f)/sr))*.5+flt(r.standard_normal(len(t)),'bandpass',[1500,7000])*.8
    gate=(r.random(len(t)//400+1)>.35).repeat(400)[:len(t)]
    return flt(s*gate,'highpass',300)*env(d,.002,6)
def crackle(d,dens=60,seed=1):
    r=np.random.default_rng(seed);out=np.zeros(int(d*sr))
    for _ in range(int(d*dens)):
        i=r.integers(0,len(out)-800);out[i:i+800]+=flt(r.standard_normal(800),'highpass',3000)*np.exp(-np.arange(800)/80)*r.random()
    return out
def whoosh(d=.5,up=True):
    t=T(d);n=noise(d);x=t/d;fc=(400+5000*(x if up else 1-x))
    out=np.zeros_like(n)
    for k in range(6):
        b=flt(n,'bandpass',[200+k*700,600+k*900]);w=np.exp(-((fc-(400+k*900))/1200)**2);out+=b*w
    return out*np.sin(np.pi*x)**1.5
def riser(d=1.0):
    t=T(d);x=t/d;f=200*np.exp(np.log(12)*x**2)
    return (np.sin(2*np.pi*np.cumsum(f)/sr)*.4+flt(noise(d),'highpass',2000)*x*.6)*x**2
def bell(f,d=2.5):t=T(d);return sum(np.sin(2*np.pi*f*m*t)*a*np.exp(-t*k) for m,a,k in [(1,1,2),(2.76,.4,4),(5.4,.2,7)])*np.minimum(1,t/.002)
def hum_down(d=.9):t=T(d);f=110*np.exp(-t*2);return (np.sin(2*np.pi*np.cumsum(f)/sr)+.4*np.sin(2*np.pi*np.cumsum(2*f)/sr))*np.exp(-t*2.5)
def grinder(d):t=T(d);f=2600+200*np.sin(t*20);return (np.sin(2*np.pi*np.cumsum(f)/sr)*.3+flt(noise(d),'bandpass',[2000,9000])*.7)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)
def blip(f,d=.08):t=T(d);return np.sin(2*np.pi*f*t)*env(d,.002,40)
sc={s[0]:(s[1],s[2]) for s in S['scenes']}
o0=S['vo'][0]['t0']-S['vo'][0]['src0']
# --- hook
K=S['k'];tA,tB,tC=K['hA'],K['hB'],K['hC']
put(click(1.5,800)+0,tA+.25,.9);put(boom(.6,90,40),tA+.28,.7);put(zap(.6,1),tA+.3,.45,.3);put(crackle(.6,90,2),tA+.3,.6)
for j in range(4):put(zap(.25,10+j),tB+.1+j*.22,.35,(-.3 if j%2 else .3))
put(crackle(.9,70,3),tB+.05,.5)
put(hum_down(1.0),tC+.4,.6);put(click(1,600),tC+.45,.5);put(click(1,600),tC+.6,.4);put(click(1,600),tC+.75,.4)
# --- brand: switch click, riser, impact
s0=sc['brand'][0];hit=S['logo_hit']
put(click(2,500),s0+.3,1.0);put(boom(.25,200,90),s0+.3,.4)
put(riser(hit-(s0+.3)),s0+.3,.55);put(crackle(hit-s0-.3,120,4),s0+.3,.35)
put(boom(2.2,140,34),hit,1.0);put(flt(noise(1.2),'highpass',1500)*env(1.2,.002,4),hit,.35);put(zap(.5,7),hit,.35)
for i,f in enumerate([880,1320,1760,2640]):put(bell(f),hit+.02+i*.05,.12,(i-1.5)/2)
# --- scene transitions: whoosh + zap
for k in ['fault','outlet','lights','boiler','panel','net','area']:
    a=sc[k][0];put(whoosh(.45),a-.2,.35);put(zap(.18,len(k)*7),a,.22)
# per scene
a=sc['fault'][0];put(crackle(1.6,40,6),a+.2,.25);put(bell(1568,1.5)+bell(2093,1.5)*.6,a+1.75,.18)
a=sc['outlet'][0];put(grinder(.7),a+.2,.18);put(click(2,400),a+1.75,.6);put(boom(.3,180,80),a+1.75,.35);put(click(1.5,800),a+2.45,.5)
a=sc['lights'][0]
for i in range(2):put(click(1.4,1500),a+1.0+i*.25,.5);put(bell(1046*(1.25**i),1.2),a+1.0+i*.25,.08)
a=sc['boiler'][0];put(click(1,3000),a+.9,.5)
for i in range(3):put(blip(1500+i*400),a+1.0+i*.12,.15)
a=sc['panel'][0]
for i in range(14):put(click(.7,2500),a+.8+i*.07,.35,(i%7-3)/4)
put(click(1.5,1500),a+2.0,.5);put(bell(1318,1.8)+bell(1975,1.8)*.7,a+2.3,.16)
a=sc['net'][0]
for i in range(10):put(blip(2000+(i%4)*300,.05),a+.4+i*.17,.10,(i%3-1)/2)
a=sc['area'][0];o8=S['vo'][8]['t0']-S['vo'][8]['src0'];put(boom(.4,110,60),a+1.2,.6);put(click(2,300),a+1.2,.5)
for ts in [K['p0'],K['p1'],K['p2'],K['p2']+.25,K['p2']+.5]:put(blip(1200,.12),ts,.15)
# outro
a=sc['outro'][0];ho=S['outro_hit'];put(whoosh(ho-a+.1),a,.3);put(click(2.5,300),ho,1.);put(boom(2.6,150,32),ho,1.0);put(zap(.7,33),ho,.4);put(crackle(.6,150,9),ho,.4)
for i,f in enumerate([659,988,1318,1976,2637]):put(bell(f,3),ho+.03+i*.06,.11,(i-2)/2)
o9=S['vo'][9]['t0']-S['vo'][9]['src0']
for g in [K['g0'],K['g1'],K['g2']]:
    for j in range(3):put(blip(1800+j*200,.04),g+j*.12,.07)
# --- music: muffled in hook, opens at logo hit
M=np.zeros((N,2));m=mus[:N] if len(mus)>=N else np.pad(mus,((0,N-len(mus)),(0,0)));M[:len(m)]=m
lp=flt(M,'lowpass',350,2);tt=np.arange(N)/sr
mixk=np.clip((tt-(hit-0.6))/0.6,0,1)[:,None]   # filter opens during riser
gk=np.where(tt<hit,0.55,1.0)[:,None]
if not MJ.get('muffle',True):mixk=np.ones_like(mixk);gk=np.ones_like(gk)
M=(lp*(1-mixk)+M*mixk)*gk
# gasp dip before hit
dip=1-0.6*np.exp(-((tt-(hit-.08))/.06)**2);M*=dip[:,None]
M*=np.clip((END-.2-tt)/2.5,0,1)[:,None]   # outro fade
M*=np.clip(tt/0.4,0,1)[:,None]
# --- ducking envelope from VO
e=np.abs(VO).max(1);win=int(.02*sr);e=np.convolve(e,np.ones(win)/win,'same')
on=(e>0.01).astype(float)
# attack 40ms release 350ms smoothing
from scipy.signal import lfilter
from scipy.ndimage import maximum_filter1d
hold=maximum_filter1d(on,int(.25*sr))
a_=1-np.exp(-1/(.07*sr));duck=lfilter([a_],[1,a_-1],hold)
# music ducked by ~13 dB under voice, sfx by ~6 dB
mg=10**(-7.5*duck/20);sg=10**(-6*duck/20)
vb=flt(VO,'highpass',300,2);mb=flt(M,'highpass',300,2)
rr=lambda s:np.sqrt((s**2).mean()+1e-12)
vlev=rr(vb[np.abs(VO).max(1)>.02]);mlev=rr(mb[int(hit*sr):int((END-3)*sr)])
MUS_BASE=vlev/mlev*10**(4.0/20)   # between lines: music ~1.5 dB under voice (audible band); under voice: ~7.5 dB under
# dynamic EQ: carve 1-4 kHz out of the music while the narrator speaks, so the voice stays clear
mid=flt(M,'bandpass',[1000,4000],2);carve=(1-10**(-6*duck/20))[:,None]
M=M-mid*carve
out=VO*1.0+M*(MUS_BASE*mg)[:,None]+SFX*(0.55*sg)[:,None]
out=flt(out,'highpass',28,2)
out=out[:int(END*sr)]
pk=np.abs(out).max();out=out/pk*.93;out=np.tanh(out*1.05)/np.tanh(1.05)*.93
wf.write('mix.wav',sr,(out*32767).astype(np.int16))
# also stems for QA
def rms(x):return np.sqrt((x**2).mean()+1e-12)
vo=VO[:int(END*sr)];mm=(M*(MUS_BASE*mg)[:,None])[:int(END*sr)]
spk=vo.max(1)!=0
print('MUS_BASE %.2f'%MUS_BASE);print('VO rms dB %.1f, music under VO dB %.1f, music w/o VO dB %.1f'%(20*np.log10(rms(vo[np.abs(vo).max(1)>.02])),20*np.log10(rms(mm[duck[:len(mm)]>.9])),20*np.log10(rms(mm[duck[:len(mm)]<.05]))))
hop=sr//2;0 and print(' '.join('%.2f'%rms(out[i:i+hop]) for i in range(0,len(out)-hop,hop)))

print('audible band (>300Hz): VO %.1f dB, music under VO %.1f dB, music between %.1f dB'%(20*np.log10(rr(flt(vo,'highpass',300,2)[np.abs(vo).max(1)>.02])),20*np.log10(rr(flt(mm,'highpass',300,2)[duck[:len(mm)]>.9])),20*np.log10(rr(flt(mm,'highpass',300,2)[duck[:len(mm)]<.05]))))
