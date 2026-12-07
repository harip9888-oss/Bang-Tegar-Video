import numpy as np, soundfile as sf, json
SR=48000; DUR=31.0
V='/home/claude/work/v7/'
VO=dict(n0=0.2,b1=5.6,d1=7.7,b1b=8.7,l1a=10.6,d2=12.2,b2=13.0,d3=14.6,l1b=15.8,l2=20.4,b3=22.7,l3=24.9,d4=26.2)
SRCF=dict(l1a='l1',l1b='l1')
WHO=dict(n0='n',b1='t',d1='d',b1b='t',l1a='l',d2='d',b2='t',d3='d',l1b='l',l2='l',b3='t',l3='l',d4='d')
n=int(SR*DUR)
stems={k:np.zeros(n,np.float32) for k in 'ntdl'}
for k,t0 in VO.items():
    y,r=sf.read(V+SRCF.get(k,k)+'.wav',dtype='float32'); assert r==SR
    i=int(t0*SR); stems[WHO[k]][i:i+len(y)]+=y[:n-i]
rng=np.random.default_rng(7)
t=np.arange(n)/SR
# musik: marimba pentatonik 126 bpm, dibuat sendiri
mus=np.zeros(n,np.float32); bpm=126; beat=60/bpm
scale=[261.63,293.66,329.63,392.0,440.0,523.25]
pat=[0,2,4,2,3,5,4,2, 1,3,5,3,2,4,3,1]
def note(f,t0,d=0.35,a=.22):
    i=int(t0*SR); m=int(d*SR); tt=np.arange(m)/SR
    w=(np.sin(2*np.pi*f*tt)+.35*np.sin(2*np.pi*2*f*tt)+.12*np.sin(2*np.pi*3.01*f*tt))*np.exp(-tt*9)*a
    mus[i:i+m]+=w[:max(0,min(m,n-i))].astype(np.float32)[:min(m,n-i)]
k=0
while k*beat/2<DUR:
    tt=k*beat/2; note(scale[pat[k%16]],tt)
    if k%2==0: note(scale[pat[k%16]]/2,tt,.5,.3)
    k+=1
gain=np.ones(n,np.float32)
def duck(a,b,g=0.0,fade=.15):
    for i in range(int(a*SR),int(b*SR)):
        if i>=n: break
        x=min(1,(i/SR-a)/fade, (b-i/SR)/fade) if fade>0 else 1
        gain[i]=min(gain[i],1-(1-g)*max(0,min(1,x)))
duck(12.8,15.8,0.0); duck(18.0,24.3,0.12); duck(27.0,27.3,.6)
# lagu naik lagi dengan lembut dan turun lebih rendah di bawah dialog
vox=sum(np.abs(stems[k]) for k in stems)
env=np.convolve(vox,np.ones(int(.08*SR))/int(.08*SR),'same'); env=np.clip(env*8,0,1)
mus=mus*gain*(1-.55*env)*0.9
# kipas langit-langit + tik
hum=(np.sin(2*np.pi*70*t)*(0.5+0.5*np.sin(2*np.pi*3.2*t)))*0.012
sfx=np.zeros(n,np.float32)
def burst(t0,d=.14,a=.5):
    i=int(t0*SR); m=int(d*SR); x=rng.standard_normal(m)*np.exp(-np.arange(m)/(SR*.03)); x=np.diff(x,prepend=0)
    sfx[i:i+m]+=(x*a*.6).astype(np.float32)
    tt=np.arange(m)/SR; sfx[i:i+m]+=(np.sin(2*np.pi*1900*tt)*np.exp(-tt*40)*a*.4).astype(np.float32)
burst(13.35); burst(24.3,.16,.6)
def pok(t0):
    i=int(t0*SR); m=int(.2*SR); tt=np.arange(m)/SR; sfx[i:i+m]+=(np.sin(2*np.pi*(320-500*tt)*tt)*np.exp(-tt*18)*.5).astype(np.float32)
pok(27.25); pok(20.45)
# tik keheningan
for a,b in ((12.8,15.8),(18.0,24.3)):
    tk=a
    while tk<b: pok(tk); tk+=.5; sfx[int(tk*SR)-1:int(tk*SR)+1]+=0
mix=mus+hum.astype(np.float32)+sfx+stems['n']+stems['t']+stems['d']+stems['l']
mix=np.tanh(mix*1.1)/1.1*.9
sf.write('/home/claude/work/mix7.wav',mix,SR)
np.savez('/home/claude/work/stems7.npz',**stems)
print(len(mix)/SR, float(np.abs(mix).max()))
