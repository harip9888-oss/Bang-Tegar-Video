import numpy as np, soundfile as sf, subprocess, json
from supertonic import TTS
tts=TTS(model='supertonic-3',auto_download=True)
V='/home/claude/work/v11/'
L=[
('e1','F3',1.0,1.0,'Siapa nungguin? Emak lagi ngangetin nasi.'),
('e2','F3',1.0,1.0,'Emak nggak khawatir. Cuma ngecek gerbang.'),
('e3','F3',1.0,1.0,'Oh, sudah pulang? Emak nggak nungguin, lho.'),
('t1','M1',0.95,1.0,'Maaf telat, Mak. Ban bocor.'),
('e4','F3',1.0,1.0,'Nasi sisa kok. Makan aja.'),
('t2','M1',0.9,1.0,'Masih panas, Mak.'),
('e5','F3',1.05,1.0,'Kebetulan.'),
('e6','F3',1.1,1.0,'Itu kepencet.'),
('n1','M5',0.95,1.0,'Marahnya pura-pura. Nasinya yang beneran.'),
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
