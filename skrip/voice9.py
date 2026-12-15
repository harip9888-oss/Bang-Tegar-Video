import numpy as np, soundfile as sf, subprocess, json
from supertonic import TTS
tts=TTS(model='supertonic-3',auto_download=True)
V='/home/claude/work/v9/'
L=[
('j1','M2',1.05,1.05,'Waduh, Gar! Maaf! Aku ganti ya?'),
('t1','M1',0.92,1.0,'Santai, Mas. Cuma motor.'),
('j2','M2',1.0,1.05,'Beneran? Ini dalam lho.'),
('t2','M1',0.88,1.0,'Malah bagus. Ada motifnya.'),
('t3','M1',0.85,1.0,'Maafin aku ya... gengsiku kemahalan.'),
('j3','M2',1.0,1.05,'Gar, gantinya masih mau, lho.'),
('t4','M1',0.82,1.0,'Nggak usah, Mas.'),
('n1','M5',1.0,1.0,'Ikhlas di mulut gampang. Di cat motor, susah.'),
]
dur={}
for i,v,spd,pf,txt in L:
    st=tts.get_voice_style(voice_name=v)
    wav,_=tts.synthesize(txt,voice_style=st,lang='id',speed=spd/pf,total_steps=12)
    x=wav[0].astype(np.float32); sr=tts.sample_rate
    sf.write(V+i+'.raw.wav',x,sr)
    flt=f'asetrate={int(sr*pf)},aresample=48000' if pf!=1 else 'aresample=48000'
    subprocess.run(['ffmpeg','-v','error','-y','-i',V+i+'.raw.wav','-af',flt,V+i+'.res.wav'],check=True)
    y,r=sf.read(V+i+'.res.wav',dtype='float32')
    idx=np.nonzero(np.abs(y)>0.015)[0]; y=y[max(idx[0]-int(.02*r),0):idx[-1]+int(.08*r)]
    y=y*(0.13/np.sqrt(np.mean(y[np.abs(y)>.015]**2))); y=np.tanh(y*1.1)/1.1
    sf.write(V+i+'.wav',y,r); dur[i]=round(len(y)/r,2); print(i,dur[i],txt)
json.dump(dur,open(V+'dur.json','w'))
