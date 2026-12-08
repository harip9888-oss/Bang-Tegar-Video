import numpy as np, soundfile as sf
SR=48000; DUR=32.5
V='/home/claude/work/v8/'
VO=dict(n0=0.2,t1=6.0,r1=12.6,r2=16.0,r3=25.4,t2=27.2,n1=29.5)
WHO=dict(n0='n',t1='t',r1='r',r2='r',r3='r',t2='t',n1='n')
n=int(SR*DUR); t=np.arange(n)/SR
stems={k:np.zeros(n,np.float32) for k in 'ntr'}
for k,t0 in VO.items():
    y,r=sf.read(V+k+'.wav',dtype='float32'); assert r==SR
    i=int(t0*SR); stems[WHO[k]][i:i+len(y)]+=y[:n-i]
rng=np.random.default_rng(8)
def ks(f,d,a=.5):                       # senar petik (Karplus-Strong), dibuat sendiri
    m=int(d*SR); L=int(SR/f); buf=rng.uniform(-1,1,L).astype(np.float32); out=np.zeros(m,np.float32)
    for i in range(m):
        out[i]=buf[i%L]; buf[i%L]=.4985*(buf[i%L]+buf[(i+1)%L])
    return out*a
# gitar dari radio: arpeggio lembut 10.0-23.0 lalu disaring seperti speaker radio kecil
RADIO_ON,RADIO_OFF=10.0,23.0
gtr=np.zeros(n,np.float32)
ch=[[110,164.8,220,277.2,329.6],[98,146.8,196,246.9,293.7],[87.3,130.8,174.6,220,261.6],[98,146.8,196,246.9,293.7]]
bpm=100; step=60/bpm/2; k=0; tt=RADIO_ON
while tt<RADIO_OFF-.05:
    c=ch[(k//8)%4]; seq=[0,2,3,4,3,2,1,2]; f=c[seq[k%8]]
    s=ks(f,.9,.55); i=int(tt*SR); e=min(n,i+len(s)); gtr[i:e]+=s[:e-i]
    if k%8==0:
        for j,idx in enumerate((0,1,2)): 
            s=ks(c[idx]/2*2,1.0,.3); i2=int((tt+.012*j)*SR); e=min(n,i2+len(s)); gtr[i2:e]+=s[:e-i2]
    tt+=step; k+=1
# potong keras saat radio mati (klik)
gtr[int(RADIO_OFF*SR):]=0
# filter radio: bandpass sederhana + desis
import scipy.signal as sg
b,a=sg.butter(3,[300/(SR/2),3400/(SR/2)],'band'); gtr=sg.lfilter(b,a,gtr).astype(np.float32)*2.2
hiss=(rng.standard_normal(n)*.006).astype(np.float32); hiss=sg.lfilter(*sg.butter(2,[1500/(SR/2),6000/(SR/2)],'band'),hiss).astype(np.float32)
hiss[:int(RADIO_ON*SR)]=0; hiss[int(RADIO_OFF*SR):]=0
# kentang kecil: klik mati
sfx=np.zeros(n,np.float32)
def click(t0,a=.6):
    i=int(t0*SR); m=int(.06*SR); x=rng.standard_normal(m)*np.exp(-np.arange(m)/(SR*.006)); x=np.diff(x,prepend=0)
    tt_=np.arange(m)/SR; sfx[i:i+m]+=(x*a*.5+np.sin(2*np.pi*1400*tt_)*np.exp(-tt_*120)*a*.5).astype(np.float32)[:min(m,n-i)]
click(RADIO_OFF); click(RADIO_ON-.05,.3)
def pok(t0,a=.35,f0=300):
    i=int(t0*SR); m=int(.16*SR); q=np.arange(m)/SR; sfx[i:i+m]+=(np.sin(2*np.pi*(f0-400*q)*q)*np.exp(-q*22)*a).astype(np.float32)
for ts in np.arange(11.45,12.3,.28): pok(ts,.25,260)           # langkah Pak RT datang
for ts in np.arange(19.6,22.4,.32): pok(ts,.25,260)            # langkah ke radio
pok(25.0,.4,500); pok(25.7,.0)
# petikan gitar tanpa suara radio (senar kosong tipis): tek-tek
for ts in np.arange(RADIO_OFF+.15,25.0,.24):
    i=int(ts*SR); m=int(.03*SR); x=(rng.standard_normal(m)*np.exp(-np.arange(m)/(SR*.008))*.05).astype(np.float32); sfx[i:i+m]+=x[:min(m,n-i)]
# kacamata jatuh
pok(25.55,.3,700)
# jangkrik: nyaring pelan, hilang agar hening terasa lalu kembali
cr=np.zeros(n,np.float32)
for ts in np.arange(0,n/SR,.55):
    m=int(.32*SR); q=np.arange(m)/SR
    if ts<RADIO_ON-.2 or ts>RADIO_OFF+.1:
        v=np.sin(2*np.pi*4300*q)*(0.5+0.5*np.sin(2*np.pi*28*q))*np.sin(np.pi*q/.32)*.03
        i=int(ts*SR); cr[i:i+m]+=v.astype(np.float32)[:min(m,n-i)]
# marimba ringan di bagian pembuka dan penutup saja
mus=np.zeros(n,np.float32); bpm_m=126; beat=60/bpm_m
scale=[261.63,293.66,329.63,392.0,440.0,523.25]; pat=[0,2,4,2,3,5,4,2,1,3,5,3,2,4,3,1]
def note(f,t0,d=.35,a=.2):
    i=int(t0*SR); m=int(d*SR); q=np.arange(m)/SR
    w=(np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*2*f*q)+.12*np.sin(2*np.pi*3.01*f*q))*np.exp(-q*9)*a
    w=w.astype(np.float32); e=min(m,n-i); mus[i:i+e]+=w[:e]
k=0
while k*beat/2<DUR:
    tt2=k*beat/2
    if tt2<RADIO_ON-.4 or tt2>29.3: note(scale[pat[k%16]],tt2); 
    k+=1
vox=sum(np.abs(stems[k]) for k in stems)
env=np.convolve(vox,np.ones(int(.08*SR))/int(.08*SR),'same'); env=np.clip(env*8,0,1)
mus=mus*(1-.6*env)*.85; gtr_m=gtr*(1-.3*env)
mix=mus+gtr_m+hiss+sfx+cr+stems['n']+stems['t']+stems['r']
mix=np.tanh(mix*1.1)/1.1*.9
sf.write('/home/claude/work/mix8.wav',mix,SR)
np.savez('/home/claude/work/stems8.npz',**stems)
print(len(mix)/SR,float(np.abs(mix).max()))
# periksa hening setelah radio mati
seg=mix[int(23.1*SR):int(24.9*SR)]; print('rms hening',float(np.sqrt(np.mean(seg**2))),'rms radio',float(np.sqrt(np.mean(mix[int(14*SR):int(16*SR)]**2))))
