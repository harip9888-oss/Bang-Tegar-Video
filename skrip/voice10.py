import numpy as np, soundfile as sf, subprocess, json
from supertonic import TTS
tts=TTS(model='supertonic-3',auto_download=True)
V='/home/claude/work/v10/'
L=[
('t1','M1',0.9,1.0,'Oke... doang?'),
('t2','M1',0.85,1.0,'Santai. Aku nggak baper.'),
('t3','M1',0.98,1.0,'Tenang, Gar. Nggak baper. Nggak baper.'),
('t4','M1',0.8,1.0,'Oke.'),
('j1','M2',1.0,1.05,'Lho? Kok dia balas oke juga? Marah ya?'),
('n1','M5',1.0,1.0,'Dua-duanya pura-pura nggak baper.'),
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
