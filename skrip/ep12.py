import math, sys, asyncio, subprocess, os, io
import numpy as np, soundfile as sf
from playwright.async_api import async_playwright
sys.path.insert(0,'/home/claude/laki/src')
import char, anim
from char import *
from anim import ss,kf,pop,bump,FY,text,sparkle,HTML
from tl12 import *
O='/home/claude/laki/out/'; FPS=30; N=int(round(DUR*FPS))
ENV={}
for k in AT:
    x,sr=sf.read(f'/home/claude/laki/voice12/{k}.wav'); h=sr//FPS
    r=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x),h)]); ENV[k]=np.clip(r/(np.percentile(r,90)+1e-9),0,1)
def level(t,*ids):
    for k in ids:
        i=int((t-AT[k])*FPS)
        if t>=AT[k] and i<len(ENV[k]): return float(ENV[k][i])
    return None
def on(t,k,tail=.25): return AT[k]<=t<AT[k]+D[k]+tail
def bubble(t,k,x,y,lines,tx,ty,size=62,col=OL,tail=.3,fill='#fff'):
    if not on(t,k,tail): return ''
    p=pop(t,AT[k],.22); w=max(len(l) for l in lines)*size*.56+90; h=len(lines)*size*1.15+70
    dx=max(-w/2+60,min(w/2-60,tx-x))
    by=h/2-6 if ty>y else -h/2+6
    s=f'<g transform="translate({x} {y}) scale({p})">'
    s+=f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="52" fill="{fill}" stroke="{OL}" stroke-width="10"/>'
    s+=f'<path d="M{dx-38} {by}L{tx-x} {ty-y}L{dx+38} {by}" fill="{fill}" stroke="{OL}" stroke-width="10" stroke-linejoin="round"/><path d="M{dx-31} {by+(-7 if ty>y else 7)}H{dx+31}" stroke="{fill}" stroke-width="14"/>'
    for i,l in enumerate(lines): s+=f'<text x="0" y="{-h/2+35+size*.9+i*size*1.15}" font-family="F" font-size="{size}" fill="{col}" text-anchor="middle">{l}</text>'
    return s+'</g>'
def zoom(c,z,fx,fy,jx=0,jy=0): return f'<g transform="translate({fx*(1-z)+jx} {fy*(1-z)+jy}) scale({z})">{c}</g>'
SHADOW='<ellipse cx="0" cy="4" rx="230" ry="30" fill="#000" opacity=".16"/>'
def man(cx,y=FY,ex='tenang',look=8,hl=(-138,-318),hr=(138,-318),bl=150,br=150,sq=0,lean=0,tilt=0,sc=.82,ang=0,shadow=True):
    p=dict(sq=sq,lean=lean,tilt=tilt,ex=ex,look=look,thumb=False,front=(False,False),hl=hl,hr=hr,bl=bl,br=br)
    s=anim.character(p)
    if not shadow or ang: s=s.replace(SHADOW,'')
    return f'<g transform="translate({cx} {y}) rotate({ang}) scale({sc})">{s}</g>'

def emak(x,y,t,talk,sc=1.0,blanket=True):
    s=f'<g transform="translate({x} {y+5*math.sin(t*4)}) scale({sc})">'
    for sg in (-1,1): s+=limb((50*sg,-130),(55*sg,-70),(58*sg,-20),40,SKIN)+P(f'M{58*sg-48} -8q48 -30 96 0q-48 24 -96 0Z','#e2463c',7)
    s+=P('M-105 -490Q0 -540 105 -490Q150 -330 205 -90Q0 -45 -205 -90Q-150 -330 -105 -490Z','#8e5bb5',9)
    for fx,fy,c in [(-110,-190,'#ffd23f'),(0,-140,'#ff9db0'),(115,-200,'#fff'),(-70,-410,'#fff'),(80,-420,'#ffd23f'),(-140,-100,'#fff'),(135,-105,'#ff9db0'),(5,-455,'#ff9db0')]:
        for a in range(5): s+=C(fx+17*math.cos(a*math.tau/5),fy+17*math.sin(a*math.tau/5),13,c,0)
        s+=C(fx,fy,9,'#5a2d82',0)
    # head with curlers
    s+=C(0,-770,88,HAIR,9)+C(0,-640,160,HAIR,9)
    s+=f'<ellipse cx="0" cy="-615" rx="130" ry="138" fill="{SKIN}" stroke="{OL}" stroke-width="9"/>'
    s+=P('M-140 -640Q-130 -775 0 -770Q130 -775 140 -640Q100 -715 20 -705Q-60 -690 -140 -640Z',HAIR,8)
    for cx,cy,a in [(-85,-760,-35),(0,-790,0),(85,-760,35)]: s+=f'<g transform="translate({cx} {cy}) rotate({a})"><rect x="-42" y="-24" width="84" height="48" rx="22" fill="#ff8fb3" stroke="{OL}" stroke-width="7"/>'+L('M-18 -22V22M10 -22V22',6,'#fff')+'</g>'
    for sg in (-1,1):
        s+=C(sg*135,-575,16,'#ffd23f',6)
        s+=f'<ellipse cx="{sg*50}" cy="-625" rx="28" ry="20" fill="#fff" stroke="{OL}" stroke-width="6"/>'+C(sg*50-10,-621,10,OL,0)+L(f'M{sg*50-32} -638H{sg*50+32}',9)+L(f'M{sg*18} -672Q{sg*52} -695 {sg*88} -668',9)
        s+=f'<ellipse cx="{sg*85}" cy="-570" rx="26" ry="15" fill="#e47d68" opacity=".5"/>'
    s+=L('M-8 -605q-18 32 14 32',7)
    if talk is not None and talk>.15: s+=f'<ellipse cx="0" cy="{-530+6*talk}" rx="{26+14*talk}" ry="{8+26*talk}" fill="#8c1f2c" stroke="#d63447" stroke-width="10"/>'
    else: s+=P('M-42 -540Q-20 -555 0 -542Q20 -555 42 -540Q0 -498 -42 -540Z','#d63447',6)
    # folded blanket instead of the pot
    for sg in (-1,1): s+=limb((105*sg,-455),(215*sg,-340),(128*sg,-285),44,SKIN)
    if blanket:
        s+=P('M-150 -360H150L135 -225H-135Z','#e8845a',9)+L('M-150 -330H150M-142 -290H142M-136 -255H136',6,'#ffd9b8')+L('M-60 -360V-225M10 -360V-225M80 -360V-225',5,'#c9633c')
    for sg in (-1,1): s+=C(128*sg,-285,34,SKIN)
    return s+'</g>'

TX=380; TSC=.86; EY=FY-30; ES=.9
import random
_r=random.Random(12)
STARS=[(_r.randint(20,1060),_r.randint(40,900),_r.uniform(2,6),_r.uniform(0,6.28)) for _ in range(70)]
BLD=[]; x=-20
while x<1100:
    w=_r.randint(90,190); h=_r.randint(260,640); BLD.append((x,w,h,[(_r.random()<.45) for _ in range(40)])); x+=w-8
DEFS2='''<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1330"/><stop offset=".62" stop-color="#26357a"/><stop offset="1" stop-color="#7a5e93"/></linearGradient>
<radialGradient id="gl"><stop offset="0" stop-color="#ffb347" stop-opacity=".75"/><stop offset=".45" stop-color="#ff9a3c" stop-opacity=".25"/><stop offset="1" stop-color="#ff9a3c" stop-opacity="0"/></radialGradient></defs>'''
def lerp(a,b,u): return a+(b-a)*u
def lerp2(a,b,u): return (lerp(a[0],b[0],u),lerp(a[1],b[1],u))
def city(t):
    s=f'<rect width="1080" height="1920" fill="url(#sk)"/>'
    for (x,y,r,ph) in STARS: s+=f'<circle cx="{x}" cy="{y}" r="{r*(.55+.45*math.sin(t*2.2+ph))*.5:.2f}" fill="#fff" opacity=".9"/>'
    s+=C(870,430,92,'#fff3c8',0)+C(842,405,18,'#e8d9a8',0)+C(895,455,12,'#e8d9a8',0)+f'<circle cx="870" cy="430" r="190" fill="#fff3c8" opacity=".08"/>'
    base=FY-170
    for (x,w,h,wins) in BLD:
        s+=f'<rect x="{x}" y="{base-h}" width="{w}" height="{h+10}" fill="#18214a"/>'
        for i,on_ in enumerate(wins):
            cx=x+14+(i%5)*((w-28)/5); cy=base-h+24+(i//5)*52
            if cy<base-40 and on_: s+=f'<rect x="{cx:.0f}" y="{cy:.0f}" width="14" height="22" fill="#ffd77a" opacity=".85"/>'
    return s
def roof():
    s=f'<rect y="{FY-170}" width="1080" height="90" fill="#2c3868" stroke="{OL}" stroke-width="8"/>'+f'<rect y="{FY-90}" width="1080" height="{1920-FY+90}" fill="#222b55"/>'
    for y in (FY+40,FY+190,FY+360): s+=L(f'M0 {y}H1080',5,'#323f74')
    s+=L(f'M0 {FY-90}H1080',8)
    return s
def lamp(t):
    gx,gy=120,FY-760
    f=.9+.1*math.sin(t*9)
    s=f'<circle cx="{gx}" cy="{gy}" r="520" fill="url(#gl)" opacity="{f:.2f}"/>'
    s+=P(f'M104 {FY-90}V{gy}Q104 {gy-40} 150 {gy-40}H210V{gy-18}H150Q126 {gy-18} 126 {gy}V{FY-90}Z','#39406a',8)+P(f'M170 {gy-40}H250Q260 {gy-40} 255 {gy-12}H178Z','#ffcf70',7)
    return s
def hut(t):
    o=ss(t,DOOR,DOOR+.35)*(1 if t<DOORC else 1-ss(t,DOORC,DOORC+.35))
    s=P(f'M780 {FY-90}V{FY-560}H1100V{FY-90}Z','#3a4678',9)+P(f'M760 {FY-560}H1100V{FY-610}H775Z','#2a3360',9)
    s+=f'<rect x="850" y="{FY-440}" width="160" height="350" fill="#ffcf70" stroke="{OL}" stroke-width="8"/>'
    s+=L(f'M850 {FY-90}h160',8)
    if o<.98:
        w=160*(1-o*.92)
        s+=P(f'M850 {FY-440}h{w}V{FY-90}H850Z','#5a4a8e',8)+C(850+w-22,FY-260,9,'#ffd23f',4)
    return s
def pose_hook(): return dict(hl=(-250,-450),hr=(250,-450),lean=-3,tilt=-5,look=0,sq=0,ex='bangga')
def tegar_pose(t):
    H=pose_hook()
    hips=dict(hl=(-138,-318),hr=(138,-318),lean=0,tilt=0,look=0,sq=0,ex='tenang')
    if t<3.0: p=dict(H)
    elif t<8.7:
        u=ss(t,3.0,3.5); n=sum(1 for a in (3.1,4.6,6.1) if t>a)
        p=dict(hl=lerp2(H['hl'],hips['hl'],u),hr=lerp2(H['hr'],hips['hr'],u),lean=lerp(-3,2,u),tilt=lerp(-5,5,u),look=0,sq=16*n,ex='beku')
        if any(a<=t<a+.25 for a in (3.1,4.6,6.1)): p['ex']='berat'
    elif t<STAND-.25:
        u=ss(t,8.7,9.3)
        p=dict(hl=hips['hl'],hr=hips['hr'],lean=lerp(2,6,u),tilt=lerp(5,9,u),look=-14*u,sq=lerp(48,150,u),ex='beku')
        if AT['g1']-.2<t<AT['g1']+D['g1']+.15:   # the "debu" gag: wipes eyes with the hand
            p['hr']=(62+22*math.sin(t*15),-560); p['ex']='kedip' if t<AT['g1']+1.0 else 'tenang'; p['look']=0; p['tilt']=2
    elif t<STAND+.3:
        u=ss(t,STAND-.25,STAND); p=dict(hl=hips['hl'],hr=hips['hr'],lean=0,tilt=0,look=16,sq=150*(1-u),ex='panik')
    elif t<AT['b2']: p=dict(hips,look=16,ex='tenang',tilt=-3)
    elif t<AT['e2']: p=dict(hips,look=14,ex='panik')
    elif t<AT['e3']+D['e3']-.3: p=dict(hips,look=14,ex='beku')
    elif t<AT['b3']: p=dict(hips,look=12,ex='kedip' if t<AT['e4'] else 'tenang',tilt=-3)
    else: p=dict(hips,look=10,ex='tenang')
    w=ss(t,DUR-.5,DUR-.1)
    if w>0:
        p['hl']=lerp2(p['hl'],H['hl'],w); p['hr']=lerp2(p['hr'],H['hr'],w); p['lean']=lerp(p['lean'],H['lean'],w); p['tilt']=lerp(p['tilt'],H['tilt'],w); p['sq']=lerp(p['sq'],0,w)
        if w>.5: p['ex']='bangga'
    return p
def sweat(t):
    s=''
    sit=8.7<t<STAND-.25 and not (AT['g1']-.2<t<AT['g1']+D['g1']+.15)
    if sit or AT['b2']<t<AT['e2']:
        for k in range(2):
            u=(t*1.2+k*.5)%1; s+=drop(TX+(-150 if k else 150)*TSC,FY-900*TSC+200*u+(150 if sit else 0),1.1*(1-u*.4))
    return s
def blanket_on(t):
    if t<BLK: return ''
    w=ss(t,DUR-.5,DUR-.1); a=1-w
    if a<=.02: return ''
    p=pop(t,BLK,.3)
    return f'<g opacity="{a:.2f}" transform="translate({TX} {FY}) scale({TSC*p})">'+P('M-150 -560Q0 -610 150 -560L185 -300L112 -285L104 -430Q0 -385 -104 -430L-112 -285L-185 -300Z','#e8845a',9)+L('M-160 -500Q-120 -490 -105 -470M160 -500Q120 -490 105 -470M-175 -400L-110 -385M175 -400L110 -385',6,'#ffd9b8')+L('M-120 -535L-150 -310M120 -535L150 -310',5,'#c9633c')+'</g>'
def emak_state(t):
    if t<EMIN or t>DOORC+.4: return None
    if t<EMIN+.9: return lerp(960,720,ss(t,EMIN,EMIN+.9))
    if t<EMOUT: return 720-60*ss(t,AT['e2'],AT['e2']+.9)
    return lerp(660,960,ss(t,EMOUT,EMOUT+.9))
def frame(t):
    t=min(t,DUR-1/FPS/2)
    char.TALK[0]=level(t,'t1','t2','t3','g1','b2','b3')
    p=tegar_pose(t)
    c=city(t)+roof()+lamp(t)+hut(t)
    c+=man(TX,FY,p['ex'],look=p['look'],hl=p['hl'],hr=p['hr'],sq=p['sq'],lean=p['lean'],tilt=p['tilt'],sc=TSC,shadow=False)
    c+=blanket_on(t)+sweat(t)
    ex=emak_state(t)
    if ex is not None: c+=emak(ex,EY,t,level(t,'e1','e2','e3','e4'),ES,blanket=t<BLK)
    if 8.9<t<STAND+1: c+=f'<rect width="1080" height="1920" fill="#050a22" opacity="{.18*ss(t,8.9,9.6)*(1-ss(t,STAND-.8,STAND+.9)):.2f}"/>'
    z=1+kf(t,[(0,0),(1.3,.07),(3.0,0),(8.8,0),(11.8,.3),(STAND-.2,.3),(STAND+.9,0),(DUR,0)])
    fx,fy=(TX,1150)
    jx=14*math.sin(t*90)*(1-ss(t,.3,.7)) if .3<t<.7 else 0
    s='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'+DEFS2+zoom(c,z,fx,fy,jx,0)
    w=ss(t,DUR-.5,DUR-.1)
    if t<3.2: s+=f'<g opacity="{1-ss(t,2.6,3.2):.2f}">'+text(540,170,'TUTORIAL JADI LAKI-LAKI #12',60,'#ffd23f',sc=pop(t,.1,.3))+'</g>'
    fade=1-ss(t,8.3,8.8)
    if t<8.9:
        s+=f'<g opacity="{fade:.2f}">'+text(540,330,'GELAP',150,'#ffd23f',sc=pop(t,3.1,.25),ang=-6)+text(540,510,'JARUM',150,'#9fdcff',sc=pop(t,4.6,.25),ang=5)+text(540,680,'DIBALAS "OKE"',104,'#ff9db0',sc=pop(t,6.1,.25),ang=-3)+'</g>'
    hy=FY-690*TSC+p['sq']
    s+=bubble(t,'t1',540,420,['Laki-laki sejati','tidak takut apa pun!'],TX+80,hy-190,64)
    s+=bubble(t,'t2',540,520,['Sebenarnya...','aku takut gagal.'],TX,hy-60,66,tail=.2)
    s+=bubble(t,'t3',540,520,['Takut ngecewain','Emak.'],TX,hy-60,66,tail=.2)
    s+=bubble(t,'g1',540,520,['Debu. Atapnya','banyak debu.'],TX,hy-60,66,tail=.2)
    s+=bubble(t,'e1',690,470,['Emak dengar.','Dari tangga.'],660,FY-640*ES-60,62,fill='#fff3f8',tail=.2)
    s+=bubble(t,'b2',400,520,['Dengar apa,','Mak?'],TX,hy-190,66)
    s+=bubble(t,'e2',700,470,['Yang kamu bilang','ke bintang-bintang.'],660,FY-640*ES-60,58,fill='#fff3f8',tail=.2)
    s+=bubble(t,'e3',640,450,['Emak juga takut, Nak.','Tiap kamu pulang malam.'],660,FY-640*ES-60,60,fill='#fff3f8',tail=.2)
    s+=bubble(t,'e4',700,470,['Udah, turun.','Nasinya dingin.'],660,FY-640*ES-60,62,fill='#fff3f8',tail=.2)
    s+=bubble(t,'b3',540,520,['Laki-laki sejati...','boleh takut apa saja.'],TX+60,hy-190,64)
    if AT['b3']+.1<t:
        pp=pop(t,AT['b3']+.1,.3)*(1-w)
        if pp>.02: s+=f'<g transform="translate(540 1680) scale({pp})"><rect x="-470" y="-100" width="940" height="200" rx="60" fill="#10262b" opacity=".93"/><text y="-12" font-family="F" font-size="56" fill="#fff" text-anchor="middle">Kamu lebih sering</text><text y="58" font-family="F" font-size="56" fill="#ffd23f" text-anchor="middle">pura-pura kuat (A) atau cuek (B)?</text></g>'
    return s+'</svg>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.set_content(HTML); await pg.evaluate('document.fonts.load("40px F")')
        async def shot(t,**kw):
            await pg.evaluate('s=>{document.getElementById("r").innerHTML=s}',frame(t)); return await pg.screenshot(**kw)
        if len(sys.argv)>1:
            from PIL import Image
            ims=[Image.open(io.BytesIO(await shot(float(a)))).resize((360,640),Image.LANCZOS) for a in sys.argv[1:]]
            sh=Image.new('RGB',(1440,640*((len(ims)+3)//4)))
            for i,im in enumerate(ims): sh.paste(im,((i%4)*360,(i//4)*640))
            sh.save(O+'sheet12.png')
        else:
            ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-vf','scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','18','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',O+'ep12.tmp.mp4'],stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(await shot(i/FPS,type='jpeg',quality=92))
            ff.stdin.close(); assert ff.wait()==0; os.replace(O+'ep12.tmp.mp4',O+'ep12v.mp4'); print('rendered')
        await b.close()
if __name__=='__main__': asyncio.run(main())
