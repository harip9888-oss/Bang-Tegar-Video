import numpy as np, soundfile as sf, subprocess, json
from supertonic import TTS
tts=TTS(model='supertonic-3',auto_download=True)
print(tts.voice_style_names if hasattr(tts,'voice_style_names') else '')
V='/home/claude/work/v7/'
L=[
('n0','M5',1.1,1.0,'Laki-laki sejati tidak takut jarum. Kecuali jarumnya menuju lengannya.'),
('b1','M1',1.0,1.0,'Tenang, Dik. Cuma digigit semut.'),
('d1','F4',1.05,1.3,'Kakak gemetar.'),
('b1b','M1',1.0,1.0,'Ini getaran semangat.'),
('l1','F3',1.05,1.0,'Berikutnya!'),
('d2','F4',1.1,1.3,'Aku duluan!'),
('d3','F4',1.1,1.3,'Sudah! Hehe.'),
('b2','M1',0.9,0.95,'Satu. Dua. Tiga.'),
('l2','F3',1.0,1.0,'Bang, itu baru kapas alkohol.'),
('b3','M1',1.0,1.0,'Aku tahu. Pemanasan.'),
('l3','F3',1.05,1.0,'Nah. Sudah, Bang.'),
('d4','F4',1.1,1.3,'Abang berani!'),
]
dur={}
for i,v,spd,pf,txt in L:
    try: st=tts.get_voice_style(voice_name=v)
    except Exception as e: print('no voice',v,e); raise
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
