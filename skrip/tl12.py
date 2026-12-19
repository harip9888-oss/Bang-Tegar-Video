import json
D=json.load(open('/home/claude/laki/voice12/dur.json'))
AT={'t1':.3,'t2':9.4,'t3':12.3,'g1':13.9,'e1':18.0,'b2':19.55,'e2':20.6,'e3':22.65,'e4':25.85,'b3':27.6}
DUR=round(AT['b3']+D['b3']+.9,2)
for a,b in zip(list(AT),list(AT)[1:]): assert AT[a]+D[a]<=AT[b]+.02,(a,b,AT[a]+D[a])
# event times shared by picture and sound
STAND=15.8; FOOT=16.0; DOOR=17.4; EMIN=17.6; BLK=22.35; EMOUT=25.95; DOORC=27.0
