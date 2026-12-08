import numpy as np, soundfile as sf, subprocess, json
from supertonic import TTS
tts=TTS(model='supertonic-3',auto_download=True)
V='/home/claude/work/v8/'
L=[
('n0','M5',1.1,1.0,'Laki-laki sejati bisa main gitar. Kalau tidak bisa, pura-pura saja.'),
('t1','M1',1.0,1.0,'Ini lagu ciptaanku.'),
('r1','M3',0.95,0.92,'Wah, Tegar jago juga.'),
('r2','M3',1.0,0.92,'Lagi, Gar!'),
('r3','M3',0.95,0.92,'Itu radionya Pak Rudi, Gar.'),
('t2','M1',0.9,1.0,'Ini... aransemen sunyi, Pak.'),
('n1','M5',1.0,1.0,'Kalau musiknya berhenti, bohongnya kedengaran.'),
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
