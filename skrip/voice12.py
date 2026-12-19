import numpy as np, soundfile as sf, subprocess, json
from supertonic import TTS
tts=TTS(model='supertonic-3',model_dir='/home/claude/tts_dl/st3',auto_download=False)
V='/home/claude/laki/voice12/'
L=[
('t1','M1',1.05,1.05,'Laki-laki sejati tidak takut apa pun!'),
('t2','M1',.82,.98,'Sebenarnya... aku takut gagal.'),
('t3','M1',.82,.98,'Takut ngecewain Emak.'),
('e1','F2',1.0,1.0,'Emak dengar. Dari tangga.'),
('b2','M1',.95,1.0,'Dengar apa, Mak?'),
('e2','F2',.95,1.0,'Yang kamu bilang ke bintang-bintang.'),
('g1','M1',.9,1.0,'Debu. Atapnya banyak debu.'),
('e3','F2',.95,1.0,'Emak juga takut, Nak. Tiap kamu pulang malam.'),
('e4','F2',1.05,1.0,'Udah, turun. Nasinya dingin.'),
('b3','M1',.85,.98,'Laki-laki sejati... boleh takut apa saja.'),
]
import os
dur=json.load(open(V+'dur.json')) if os.path.exists(V+'dur.json') else {}
ONLY={'g1','e3','e4'}
for i,v,spd,pf,txt in L:
    if i not in ONLY: continue
    wav,_=tts.synthesize(txt,voice_style=tts.get_voice_style(voice_name=v),lang='id',speed=spd/pf,total_steps=12)
    x=wav[0].astype(np.float32); sr=tts.sample_rate
    sf.write(V+i+'.raw.wav',x,sr)
    flt=f'asetrate={int(sr*pf)},aresample=48000' if pf!=1 else 'aresample=48000'
    subprocess.run(['ffmpeg','-v','error','-y','-i',V+i+'.raw.wav','-af',flt,V+i+'.res.wav'],check=True)
    y,r=sf.read(V+i+'.res.wav',dtype='float32')
    idx=np.nonzero(np.abs(y)>0.015)[0]; y=y[max(idx[0]-int(.02*r),0):idx[-1]+int(.08*r)]
    y=y*(0.13/np.sqrt(np.mean(y[np.abs(y)>.015]**2))); y=np.tanh(y*1.1)/1.1
    sf.write(V+i+'.wav',y,r); dur[i]=round(len(y)/r,2); print(i,dur[i],txt)
json.dump(dur,open(V+'dur.json','w'))
