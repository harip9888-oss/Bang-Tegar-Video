import sys; sys.path.insert(0,"/home/claude/work")
import numpy as np, soundfile as sf, scipy.signal as sg
from tl9 import VO, DUR9
SR=48000; DUR=DUR9
V='/home/claude/work/v9/'
WHO=dict(j1='j',t1='t',j2='j',t2='t',t3='t',j3='j',t4='t',n1='n')
n=int(SR*DUR); t=np.arange(n)/SR
stems={k:np.zeros(n,np.float32) for k in 'ntj'}
for k,t0 in VO.items():
    y,r=sf.read(V+k+'.wav',dtype='float32'); assert r==SR
    i=int(t0*SR); stems[WHO[k]][i:i+len(y)]+=y[:n-i]
rng=np.random.default_rng(9)
sfx=np.zeros(n,np.float32)
def add(arr,t0,x):
    i=int(t0*SR); e=min(n,i+len(x)); 
    if e>i: arr[i:e]+=x[:e-i].astype(np.float32)
# SREEET: gesekan logam, desis naik lalu turun, 0.3-2.0
m=int(1.75*SR); q=np.arange(m)/SR
noise=rng.standard_normal(m); b,a=sg.butter(2,[1800/(SR/2),7500/(SR/2)],'band'); nz=sg.lfilter(b,a,noise)
amp=np.sin(np.pi*np.clip(q/1.75,0,1))**.6*(0.7+0.3*np.sin(2*np.pi*23*q))
tone=np.sin(2*np.pi*(2400+700*q/1.75)*q)*.25
add(sfx,0.3,(nz*amp*.55+tone*amp*.35))
# klik logam akhir
add(sfx,2.05,(rng.standard_normal(int(.05*SR))*np.exp(-np.arange(int(.05*SR))/(SR*.01))*.3))
def pok(t0,a=.3,f0=300,d=.16):
    m=int(d*SR); q=np.arange(m)/SR; add(sfx,t0,np.sin(2*np.pi*(f0-400*q)*q)*np.exp(-q*22)*a)
# sepeda ditarik mundur (roda berdetak)
for ts in np.arange(2.8,3.5,.07): add(sfx,ts,rng.standard_normal(int(.012*SR))*.06)
# dorong motor (langkah + roda)
for ts in np.arange(12.9,13.5,.22): pok(ts,.25,240)
# isak: pulsa napas bernada, dua fase
def sob(a,b,gain):
    ts=a
    while ts<b:
        m=int(.34*SR); q=np.arange(m)/SR
        f=(330+90*np.sin(q*9))*(1-.25*q/.34)
        w=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q/.34)**1.5*(0.7+0.3*np.sin(2*np.pi*34*q))
        nz2=sg.lfilter(*sg.butter(2,[500/(SR/2),2500/(SR/2)],'band'),rng.standard_normal(m))*.35*np.sin(np.pi*q/.34)
        add(sfx,ts,(w*.5+nz2)*gain); ts+=.5+.07*rng.random()
    return
sob(16.35,18.25,.16); sob(22.35,23.75,.24); sob(12.95,13.45,.0)
# sedot ingus kecil
def snif(t0): 
    m=int(.18*SR); q=np.arange(m)/SR; add(sfx,t0,sg.lfilter(*sg.butter(2,[1200/(SR/2),4000/(SR/2)],'band'),rng.standard_normal(m))*np.sin(np.pi*q/.18)*.12)
snif(19.95); snif(20.85)
# musik sore: marimba pentatonik lembut; berhenti saat goresan (0.3-2.6), kembali pelan, hilang saat j3
mus=np.zeros(n,np.float32); bpm=96; beat=60/bpm
scale=[261.63,293.66,329.63,392.0,440.0,523.25]; pat=[0,2,4,2,3,5,4,2,1,3,5,3,2,4,3,1]
def note(f,t0,d=.4,a=.16):
    i=int(t0*SR); m=int(d*SR); q=np.arange(m)/SR
    w=(np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*2*f*q)+.12*np.sin(2*np.pi*3.01*f*q))*np.exp(-q*8)*a
    e=min(m,n-i); mus[i:i+e]+=w[:e].astype(np.float32)
k=0
while k*beat/2<DUR:
    tt=k*beat/2
    if tt<.25 or (2.7<=tt<12.6) or tt>=23.6: note(scale[pat[k%16]],tt)
    k+=1
# bagian sedih: pad rendah, nada minor lambat (13.0-20.0)
for j,tt in enumerate(np.arange(13.1,20.5,1.1)): note([220,196,174.6,196,220,164.8,174.6][j%7],tt,1.0,.12)
vox=sum(np.abs(stems[k]) for k in stems)
env=np.convolve(vox,np.ones(int(.08*SR))/int(.08*SR),'same'); env=np.clip(env*8,0,1)
mus=mus*(1-.6*env)*.9
# jangkrik sore pelan
cr=np.zeros(n,np.float32)
for ts in np.arange(3.0,DUR-.4,.6):
    m=int(.3*SR); q=np.arange(m)/SR; add(cr,ts,np.sin(2*np.pi*4200*q)*(0.5+0.5*np.sin(2*np.pi*26*q))*np.sin(np.pi*q/.3)*.02)
mix=mus+sfx+cr+stems['n']+stems['t']+stems['j']
mix=np.tanh(mix*1.1)/1.1*.9
sf.write('/home/claude/work/mix9.wav',mix,SR); np.savez('/home/claude/work/stems9.npz',**stems)
print(len(mix)/SR,float(np.abs(mix).max()))
