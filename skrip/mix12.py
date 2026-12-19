import numpy as np, wave, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from tl12 import *
SR=48000; N=int(SR*DUR); fx=np.zeros(N); mus=np.zeros(N); vox=np.zeros(N); rng=np.random.default_rng(31)
def T(d): return np.arange(int(SR*d))/SR
def add(t0,x,g=1.0,bus=None):
    b=fx if bus is None else bus; i=int(t0*SR); n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
def env(x,a=.005,r=.03):
    n=len(x); e=np.ones(n); na=min(int(a*SR),n); nr=min(int(r*SR),n); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return x*e
def hz(m): return 440*2**((m-69)/12)
def pluck(m,d=.35):
    t=T(d); f=hz(m); return env(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+5*k))/k for k in (1,2,3,4)))
def bell(m,d=.9):
    t=T(d); f=hz(m); return env(np.sin(2*np.pi*f*t)*np.exp(-t*5)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9))
def brass(m,d):
    t=T(d); f=hz(m)*(1+.006*np.sin(2*np.pi*6*t)); p=2*np.pi*np.cumsum(f)/SR
    return env(sum(np.sin(k*p)/k for k in range(1,9)),.025,.12)
def pad(m,d):
    t=T(d); p=2*np.pi*hz(m)*t; return env(np.sin(p)+.5*np.sin(p*1.004)+.2*np.sin(2*p),min(.25,d/3),min(.35,d/3))
def tone(f,decay=0,saw=False):
    p=2*np.pi*np.cumsum(f)/SR; t=np.arange(len(f))/SR
    x=sum(np.sin(k*p)/k for k in range(1,9)) if saw else np.sin(p)
    return env(x*np.exp(-t*decay),.008,.04)
def sw(a,b,d,**k): return tone(np.linspace(a,b,int(SR*d)),**k)
def noise(d,lo,hi): return sosfilt(butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),rng.standard_normal(int(SR*d)))
def hit(d,lo,hi,decay): return env(noise(d,lo,hi)*np.exp(-T(d)*decay),.002,.02)
def boom(t0,g=1.0): add(t0,sw(130,35,.7,decay=5),.85*g); add(t0,hit(.5,60,900,9),.5*g); add(t0,hit(.7,3000,12000,7),.12*g)
def whoosh(t0,d=.4,g=.4):
    x=noise(d,300,4000); add(t0,x*np.sin(np.linspace(0,np.pi,len(x)))**2,g)
def scratch(t0):
    d=.32; t=T(d); add(t0,env(noise(d,500,5500)*np.abs(np.sin(2*np.pi*(5+10*t/d)*t)),.002,.03),.7)
def violin(t0,m,d,g):
    t=T(d); f=hz(m)*(1+.012*np.sin(2*np.pi*5.8*t)); p=2*np.pi*np.cumsum(f)/SR
    add(t0,env(sum(np.sin(k*p)/k**1.3 for k in range(1,7)),.09,.15),g,mus)
def buzz(t0,d,g,f0=590):
    t=T(d); f=f0*(1+.07*np.sin(2*np.pi*7*t)+.04*np.sin(2*np.pi*13*t)); p=2*np.pi*np.cumsum(f)/SR
    a=.35+.65*np.linspace(0,1,len(t))
    add(t0,env(sum(np.sin(k*p)/k for k in range(1,12))*a*(.8+.2*np.sin(2*np.pi*31*t)),.05,.04),g)
def snore(t0):
    d=.8; t=T(d); add(t0,env(noise(d,70,420)*(.5+.5*np.sin(2*np.pi*28*t))*np.sin(np.pi*t/d),.05,.1),.55)
# 0: hook (0-2.9) bright, fast
whoosh(0.0,.3,.5)
for m in (45,52,57): add(.25,brass(m,.7),.06,mus)
add(.25,hit(.15,60,400,20),.5,mus); add(.3,bell(93,.5),.18)
# 1: list (3.0-8.6) sneaky groove, pops deflate
for i in range(40):
    t0=2.9+i*.19
    if t0>8.55: break
    if i%2==0: add(t0,pluck([45,48,52,51][(i//2)%4],.3),.19,mus)
    if i%4==3: add(t0,pluck([69,72,76,75][(i//4)%4],.2),.09,mus)
    add(t0,hit(.03,6000,12000,120),.05,mus)
for t0 in (3.1,4.6,6.1): add(t0,sw(700,180,.3,decay=5),.35); add(t0,hit(.12,100,500,25),.45)
# tape stop at 8.6
add(8.6,sw(600,80,.6,decay=3),.2,mus)
# 2: quiet (8.9-16): wind + faint stars
w=noise(7.2,180,900)*(.55+.45*np.sin(2*np.pi*.35*T(7.2)))
add(8.8,env(w,.8,.8),.05,mus)
for t0,m in ((10.0,96),(11.4,100),(12.9,98)): add(t0,bell(m,1.1),.04)
add(9.3,pad(45,6.0),.035,mus); add(9.3,pad(52,6.0),.025,mus)
# the dust gag: sniff + tiny boing
add(AT['g1']+.35,whoosh(AT['g1']+.35,.15,.25) if False else np.zeros(1),0); whoosh(AT['g1']+.35,.15,.25)
add(AT['g1']+D['g1']+.05,sw(300,700,.12,decay=12),.3); add(AT['g1']+D['g1']+.2,sw(700,420,.14,decay=12),.25)
# footsteps up the stairs
for i,t0 in enumerate((FOOT,FOOT+.45,FOOT+.9,FOOT+1.3)): add(t0,hit(.15,70,500,22+i),.6+.06*i)
add(DOOR-.05,sw(220,300,.35,decay=2),.12); add(DOOR+.05,hit(.2,300,1600,18),.2)
# 3: Emak in: warm pads
add(EMIN,pad(57,4.2),.05,mus); add(EMIN,pad(64,4.2),.04,mus)
for t0 in (EMIN+.25,EMIN+.6,EMIN+.95): add(t0,hit(.1,90,400,30),.3)
# blanket moment
whoosh(BLK-.05,.35,.3); add(BLK+.05,bell(88,.8),.12)
# 4: Emak's confession: soft arpeggio
for i,m in enumerate((60,64,67,72,67,64,62,65,69,74)):
    t0=AT['e3']+.1+i*.31
    if t0>AT['e3']+D['e3']: break
    add(t0,pluck(m,.6),.07,mus)
add(AT['e3'],pad(48,3.4),.04,mus); add(AT['e3'],pad(55,3.4),.03,mus)
# Emak leaves, door closes
for i in range(3): add(EMOUT+i*.35,hit(.12,90,400,28),.35)
add(DOORC,hit(.25,80,600,16),.5); add(DOORC+.05,hit(.12,600,2400,40),.25)
# 5: final line + loop bell
add(AT['b3']-.1,pad(60,3.8),.05,mus); add(AT['b3']-.1,pad(67,3.8),.04,mus)
add(DUR-.7,bell(84,.6),.22); add(DUR-.55,bell(91,.8),.2); whoosh(DUR-.5,.45,.3)
# voices
def load(k):
    x,r=sf.read(f'/home/claude/laki/voice12/{k}.wav'); assert r==SR; return x
def echo(x,taps):
    y=np.concatenate([x,np.zeros(int(.35*SR))])
    for d,g in taps:
        i=int(d*SR); y[i:i+len(x)]+=x*g
    return y
for k,t0 in AT.items():
    x=load(k)
    if k in('e1','e2','e3','e4'): x=echo(x,[(.045,.15),(.11,.08)])
    if k in('t2','t3','g1'): x=echo(x,[(.18,.12),(.34,.06)])
    add(t0,x,1.0,vox)
level=uniform_filter1d(maximum_filter1d(np.abs(vox),int(.12*SR)),int(.08*SR))
duck=1-.6*np.clip(level/.12,0,1)
vox*=0.8/np.abs(vox).max()
bg=mus*duck*.8+fx*(.45+.55*duck)*.55
out=np.tanh(vox*1.15+bg)
out*=0.89/np.abs(out).max()
n=int(.02*SR); out[-n:]*=np.linspace(1,0,n)
sf.write('/home/claude/laki/out/audio12.wav',out,SR,subtype='PCM_16')
m=level>.05; print('voice/bg dB',round(20*np.log10(np.sqrt(np.mean(vox[m]**2))/np.sqrt(np.mean(bg[m]**2))),1), 'dur',len(out)/SR)
