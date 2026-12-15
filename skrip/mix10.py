import sys; sys.path.insert(0,"/home/claude/work")
import numpy as np, soundfile as sf, scipy.signal as sg
from tl10 import VO, DUR10
SR=48000; DUR=DUR10
V='/home/claude/work/v10/'
WHO=dict(t1='t',t2='t',t3='t',t4='t',j1='j',n1='n')
from tl10 import DRAFTS,SEND,REPLY,SPLIT
n=int(SR*DUR); t=np.arange(n)/SR
stems={k:np.zeros(n,np.float32) for k in 'ntj'}
for k,t0 in VO.items():
    y,r=sf.read(V+k+'.wav',dtype='float32'); assert r==SR
    i=int(t0*SR); stems[WHO[k]][i:i+len(y)]+=y[:n-i]
rng=np.random.default_rng(10)
sfx=np.zeros(n,np.float32)
def add(arr,t0,x):
    i=int(t0*SR); e=min(n,i+len(x)); 
    if e>i: arr[i:e]+=x[:e-i].astype(np.float32)
def bell(t0,a=.35):
    for f,dl in ((880,0),(1318.5,.09)):
        m=int(.5*SR); q=np.arange(m)/SR; add(sfx,t0+dl,(np.sin(2*np.pi*f*q)+.3*np.sin(2*np.pi*2*f*q))*np.exp(-q*9)*a)
def click(t0,a=.12,f=1800):
    m=int(.02*SR); q=np.arange(m)/SR; add(sfx,t0,(rng.standard_normal(m)*.5+np.sin(2*np.pi*f*q))*np.exp(-q*220)*a)
def thump(t0,a=.3):
    m=int(.22*SR); q=np.arange(m)/SR; add(sfx,t0,np.sin(2*np.pi*(70-30*q)*q)*np.exp(-q*18)*a)
bell(.3,.42); bell(REPLY,.38); bell(SEND+.25,.2)
for st,dur,ds,dd,txt in DRAFTS:
    for ts in np.linspace(st,st+dur,len(txt),endpoint=False): click(ts+rng.random()*.03,.1,1500+rng.random()*600)
    if ds is not None:
        for ts in np.linspace(ds,ds+dd,max(4,len(txt)//2),endpoint=False): click(ts,.1,1100)
# whoosh kirim
m=int(.35*SR); q=np.arange(m)/SR; add(sfx,SEND,sg.lfilter(*sg.butter(2,[800/(SR/2),5000/(SR/2)],'band'),rng.standard_normal(m))*np.sin(np.pi*q/.35)*.35)
# jantung berdebar makin cepat 5.6-14.4
ts=5.6; gap=.9
while ts<14.4: thump(ts,.22); thump(ts+.18,.14); ts+=gap; gap=max(.45,gap*.93)
# kaget saat "Oke." pertama (impak)
m=int(.35*SR); q=np.arange(m)/SR; add(sfx,.3,np.sin(2*np.pi*(120-60*q)*q)*np.exp(-q*10)*.4)
# musik: drone tegang 5.6-14.6, lalu marimba ringan 17.6-akhir
mus=np.zeros(n,np.float32)
i0,i1=int(5.6*SR),int(14.6*SR); q=np.arange(i1-i0)/SR
trem=0.6+0.4*np.sin(2*np.pi*(2+.5*q)*q)
mus[i0:i1]+=(np.sin(2*np.pi*110*q)+.5*np.sin(2*np.pi*164.8*q))*trem*np.minimum(1,q/1.5)*np.minimum(1,(i1-i0-np.arange(i1-i0))/SR/.8)*.06
def note(f,t0,d=.4,a=.15):
    i=int(t0*SR); mm=int(d*SR); qq=np.arange(mm)/SR
    w=(np.sin(2*np.pi*f*qq)+.35*np.sin(2*np.pi*2*f*qq)+.12*np.sin(2*np.pi*3.01*f*qq))*np.exp(-qq*8)*a
    e=min(mm,n-i); mus[i:i+e]+=w[:e].astype(np.float32)
scale=[261.63,293.66,329.63,392.0,440.0,523.25]; pat=[0,2,4,2,3,5,4,2,1,3,5,3,2,4,3,1]
bpm=104; beat=60/bpm; k=0
while k*beat/2<DUR:
    tt=k*beat/2
    if tt>=SPLIT: note(scale[pat[k%16]],tt)
    k+=1
vox=sum(np.abs(stems[k]) for k in stems)
env=np.convolve(vox,np.ones(int(.08*SR))/int(.08*SR),'same'); env=np.clip(env*8,0,1)
mus=mus*(1-.6*env)*.9
cr=np.zeros(n,np.float32)
mix=mus+sfx+cr+stems['n']+stems['t']+stems['j']
mix=np.tanh(mix*1.1)/1.1*.9
sf.write('/home/claude/work/mix10.wav',mix,SR); np.savez('/home/claude/work/stems10.npz',**stems)
print(len(mix)/SR,float(np.abs(mix).max()))
