import sys; sys.path.insert(0,"/home/claude/work")
import numpy as np, soundfile as sf, scipy.signal as sg
from tl11 import VO, DUR11, WALKS, TEG_IN, PHONE, CLOCK
SR=48000; DUR=DUR11; V='/home/claude/work/v11/'
WHO=dict(e1='j',e2='j',e3='j',e4='j',e5='j',e6='j',t1='t',t2='t',n1='n')
n=int(SR*DUR)
stems={k:np.zeros(n,np.float32) for k in 'ntj'}
for k,t0 in VO.items():
    y,r=sf.read(V+k+'.wav',dtype='float32'); assert r==SR
    i=int(t0*SR); stems[WHO[k]][i:i+len(y)]+=y[:n-i]
rng=np.random.default_rng(11)
sfx=np.zeros(n,np.float32); mus=np.zeros(n,np.float32)
def add(arr,t0,x):
    i=int(t0*SR); e=min(n,i+len(x))
    if e>i: arr[i:e]+=x[:e-i].astype(np.float32)
def slap(t0,a=.22):
    m=int(.07*SR); q=np.arange(m)/SR; add(sfx,t0,(rng.standard_normal(m)*.6+np.sin(2*np.pi*260*q))*np.exp(-q*70)*a)
def bell(t0,a=.3):
    m=int(.5*SR); q=np.arange(m)/SR; add(sfx,t0,(np.sin(2*np.pi*988*q)+.3*np.sin(2*np.pi*1976*q))*np.exp(-q*9)*a)
# jangkrik malam terus-menerus
cr=np.zeros(n,np.float32)
for ts in np.arange(.2,DUR-.4,.55):
    m=int(.32*SR); q=np.arange(m)/SR; add(cr,ts,np.sin(2*np.pi*4300*q)*(0.5+0.5*np.sin(2*np.pi*28*q))*np.sin(np.pi*q/.32)*.03)
# langkah sandal Emak
for a,b in WALKS:
    for ts in np.arange(a,b,.22): slap(ts)
# bunyi jam berganti
for ct,_lbl in CLOCK[1:]: bell(ct)
# pagar berderit
a,b=TEG_IN; m=int(.7*SR); q=np.arange(m)/SR
f=900+500*np.sin(2*np.pi*3*q)*np.exp(-q*2)+300*q; sq=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.08
add(sfx,a,sq*np.sin(np.pi*q/.7)**.5)
for ts in np.arange(a+.3,b,.25): slap(ts,.2)
# HP getar: 4 denyut
for k in range(4):
    ts=PHONE+k*.28; m=int(.2*SR); q=np.arange(m)/SR; add(sfx,ts,np.sign(np.sin(2*np.pi*140*q))*.12*np.sin(np.pi*q/.2))
bell(PHONE,.25); bell(PHONE+.12,.2)
# gebrakan telapak di meja saat 'kepencet'
m=int(.15*SR); q=np.arange(m)/SR; add(sfx,22.15,np.sin(2*np.pi*(120-40*q)*q)*np.exp(-q*25)*.5)
# musik hangat marimba mulai 14.5
def note(f,t0,d=.4,a=.14):
    i=int(t0*SR); mm=int(d*SR); qq=np.arange(mm)/SR
    w=(np.sin(2*np.pi*f*qq)+.35*np.sin(2*np.pi*2*f*qq)+.12*np.sin(2*np.pi*3.01*f*qq))*np.exp(-qq*8)*a
    e=min(mm,n-i); mus[i:i+e]+=w[:e].astype(np.float32)
scale=[261.63,293.66,329.63,392.0,440.0,523.25]; pat=[0,2,4,2,3,5,4,2,1,3,5,3,2,4,3,1]
beat=60/88; k=0
while k*beat/2<DUR:
    tt=k*beat/2
    if tt>=14.4: note(scale[pat[k%16]],tt)
    k+=1
vox=sum(np.abs(stems[k]) for k in stems)
env=np.convolve(vox,np.ones(int(.08*SR))/int(.08*SR),'same'); env=np.clip(env*8,0,1)
mus=mus*(1-.6*env)*.9
mix=mus+sfx+cr+stems['n']+stems['t']+stems['j']
mix=np.tanh(mix*1.1)/1.1*.9
sf.write('/home/claude/work/mix11.wav',mix,SR); np.savez('/home/claude/work/stems11.npz',**stems)
print(len(mix)/SR,float(np.abs(mix).max()))
