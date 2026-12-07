"""Bang Tegar #7 - Pura-Pura Tidak Takut Jarum Suntik.
Karakter, wajah, bubble, card: fungsi ASLI dari Bang-Tegar-Studio (branch cadangan), diambil apa adanya
lewat ast (tanpa disalin ulang / diubah). Koreografi dan timeline dari scene.py terlampir."""
import ast, math, sys, io, os, asyncio, subprocess
import numpy as np, soundfile as sf
SRC = '/home/claude/laki/src'          # symlink -> bang-tegar-studio/src
sys.path.insert(0, SRC)
import char, anim
from char import *
from anim import ss, kf, pop, bump, FY, K, text, sparkle, HTML

FPS = 30; DUR = 31.0; N = int(round(DUR * FPS))
WAV = '/home/claude/work/mix7.wav'
OUT = '/home/claude/work/out/'
os.makedirs(OUT, exist_ok=True)

# ---- fungsi asli dari anim2.py / anim3.py (diambil dengan ast, tidak diubah) ----
def grab(path, names):
    src = open(path).read(); tree = ast.parse(src); out = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name in names: out.append(ast.get_source_segment(src, n))
        elif isinstance(n, ast.Assign) and any(getattr(t, 'id', None) in names for t in n.targets): out.append(ast.get_source_segment(src, n))
    return '\n'.join(out)

NS = {k: v for k, v in vars(char).items() if not k.startswith('__')}
NS.update({k: getattr(anim, k) for k in ('ss', 'kf', 'pop', 'bump', 'rot', 'loc', 'K', 'FY', 'text', 'sparkle', 'character', 'headx')})
NS.update(math=math, anim=anim, char=char)
# teks dialog (id, awal, durasi) -> dipakai bubble() asli
AT = dict(n0=0.2,b1=5.6,d1=7.7,b1b=8.7,l1a=10.6,d2=12.2,b2=13.0,d3=14.6,l1b=15.8,l2=20.4,b3=22.7,l3=24.9,d4=26.2)
D = dict(n0=4.46,b1=1.71,d1=.67,b1b=1.04,l1a=.74,d2=.72,b2=1.31,d3=.76,l1b=.74,l2=2.03,b3=1.33,l3=1.02,d4=.65)
NS.update(AT=AT, D=D)
exec(grab(f'{SRC}/anim2.py', ['on', 'bubble', 'card', 'rays', 'zoom']), NS)
exec(grab(f'{SRC}/anim3.py', ['SHADOW', 'man', 'emak', 'pill']), NS)
bubble, card, rays, zoom, man, emak, pill = (NS[k] for k in ('bubble', 'card', 'rays', 'zoom', 'man', 'emak', 'pill'))


# ---- stem suara per karakter untuk sinkron mulut ----
_st = np.load('/home/claude/work/stems7.npz'); _h = 48000 // FPS
def _env(a):
    r = np.array([np.sqrt(np.mean(a[i:i + _h] ** 2)) for i in range(0, len(a) - _h, _h)])
    p = max(np.percentile(r[r > 0.004], 92) if (r > 0.004).any() else 1, 1e-3)
    return np.clip((r - 0.01) / (p - 0.01), 0, 1)
ENV = {k: _env(_st[k]) for k in 'ntdl'}
def lvl(who, t):
    i = int(t * FPS)
    if i >= len(ENV[who]): return None
    v = float(ENV[who][i]); return v if v > .05 else None

ease = lambda x: x * x * (3 - 2 * x)
prog = lambda t, a, b: max(0.0, min(1.0, (t - a) / (b - a)))
FLOOR = 1500

def recolor(s, m):
    for a, b in m.items(): s = s.replace(a, b)
    return s

def tegar(x, y, ex, t, **kw):
    char.TALK[0] = lvl('t', t)
    return man(x, y, ex, **kw)

def dito(x, y, ex, t, sc=.5, **kw):      # Tegar asli, palet diganti (baju kuning, celana merah, rambut cokelat)
    char.TALK[0] = lvl('d', t)
    return recolor(man(x, y, ex, sc=sc, **kw), {SHIRT: '#ffd23f', PANT: '#e2463c', HAIR: '#7a4a22'})

NURSE = {'#8e5bb5': '#4fb3a6', '#ff8fb3': '#ffffff', '#6b341c': '#ffffff', '#c9822f': '#cfe8ff', '#ffd23f': '#ffffff',
         '#ff9db0': '#cdeee9', '#5a2d82': '#2f7f75', '#e2463c': '#e8f1f6'}
def nurse(x, y, t, sc=.92):              # Emak asli (fungsi emak), palet diganti + topi perawat, panci rendang jadi nampan kapas
    s = recolor(emak(x, y, t, lvl('l', t), sc), NURSE)
    cap = P('M-125 -735Q-118 -868 0 -874Q118 -868 125 -735Q60 -790 0 -784Q-60 -790 -125 -735Z', '#fff', 9) + L('M0 -850V-800M-25 -825H25', 11, '#e2463c')
    return s[:-4] + cap + '</g>'

def fan7(t, x, y):
    s = L(f'M{x} 0V{y-30}', 10) + C(x, y, 34, '#cfd8de', 8)
    a = t * 9
    for k in range(3):
        d = a + k * math.tau / 3
        s += f'<g transform="translate({x} {y}) rotate({math.degrees(d):.1f})">' + P('M30 -14Q150 -30 230 -4Q150 22 30 14Z', '#fff8ea', 8) + '</g>'
    return s

def room7(t):
    s = '<rect width="1080" height="1920" fill="#d4ece5"/>'
    for x in range(0, 1080, 135): s += f'<rect x="{x}" y="0" width="52" height="{FLOOR-90}" fill="#fff" opacity=".28"/>'
    s += f'<rect x="0" y="{FLOOR-90}" width="1080" height="{1920-FLOOR+90}" fill="#e9dcc3"/>' + L(f'M0 {FLOOR-90}H1080', 9)
    for yy in (FLOOR + 30, FLOOR + 190, FLOOR + 370): s += L(f'M0 {yy}H1080', 5, '#c9b88f')
    for xx in range(60, 1080, 180): s += L(f'M{xx} {FLOOR-90}L{xx-70+ (xx-540)/6:.0f} 1920', 4, '#c9b88f')
    # papan nama dan poster (tanpa saran medis)
    s += P('M330 320H750V430H330Z', '#2f8f6b', 9) + f'<text x="540" y="398" font-family="F" font-size="62" fill="#fff" text-anchor="middle">PUSKESMAS</text>'
    s += P('M60 560H260V860H60Z', '#fff8ea', 9) + C(160, 640, 46, '#9fdcff', 7) + L('M120 640q40 36 80 0', 7) + P('M95 760H225V800H95Z', '#ffd23f', 6)
    s += P('M800 520H1010V860H800Z', '#fff8ea', 9) + L('M830 580H980M830 640H960M830 700H980M830 760H940', 9, '#9fb8b0')
    s += fan7(t, 300, 215)
    return s

def sofa_back():
    return P(f'M20 {FLOOR-520}H590V{FLOOR-250}H20Z', '#2f7fa8', 10) + P(f'M20 {FLOOR-520}H590V{FLOOR-480}H20Z', '#4a9bc4', 8)
def sofa_front():
    s = P(f'M0 {FLOOR-262}H612V{FLOOR-70}H0Z', '#3b8fbf', 10) + L(f'M306 {FLOOR-262}V{FLOOR-70}', 7) + P(f'M-8 {FLOOR-300}H34V{FLOOR-70}H-8Z', '#2f7fa8', 8) + P(f'M578 {FLOOR-300}H620V{FLOOR-70}H578Z', '#2f7fa8', 8)
    return s
def desk():
    return P(f'M660 {FLOOR-300}H1080V{FLOOR-60}H660Z', '#c98f5e', 10) + P(f'M640 {FLOOR-320}H1080V{FLOOR-290}H640Z', '#a5703f', 9) + L(f'M870 {FLOOR-300}V{FLOOR-60}', 7)

def burst7(x, y, t, a, txt, col='#ffd23f', size=120, ang=-8):
    if not (a <= t < a + .55): return ''
    p = pop(t, a, .15); s = ''
    for k in range(10):
        d = k * math.tau / 10; r = 40 + 130 * ease(prog(t, a, a + .3))
        s += L(f'M{x + r * .7 * math.cos(d):.0f} {y + r * .7 * math.sin(d):.0f}L{x + r * math.cos(d):.0f} {y + r * math.sin(d):.0f}', 12, '#fff')
    return s + text(x, y - 150, txt, size, col, sc=p, ang=ang)

def sweat(x, y, sc, t, k=3):
    s = ''
    for i in range(k):
        u = (t * 1.3 + i / k) % 1
        s += drop(x + (-1) ** i * (sc * (190 + 28 * i)), y + sc * (-80 + 100 * u), 1.0 * sc * (1 - u * .5))
    return s

DX_SIT, DX_STOOL = 500, 650
def dito_x(t):
    if t < 11.0: return DX_SIT
    if t < 12.0: return DX_SIT + (DX_STOOL - DX_SIT) * ease(prog(t, 11.0, 12.0))
    if t < 15.3: return DX_STOOL
    if t < 16.5: return DX_STOOL + (110 - DX_STOOL) * ease(prog(t, 15.3, 16.5))
    return 110
def dito_seated(t): return t < 11.0 or t >= 16.5
def tegar_x(t):
    if t < 16.3: return 230
    if t < 17.8: return 230 + (660 - 230) * ease(prog(t, 16.3, 17.8))
    return 660
def tegar_seated(t): return t < 16.3

def frame(t):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'
    c = room7(t) + sofa_back()
    # ---- Tegar duduk (di belakang bagian depan sofa)
    sq_t = 6 * abs(math.sin(t * 19)) if t > 7.2 else 0
    if t < 5.0: ex = 'tenang'
    elif t < 8.9: ex = 'tenang' if t < 8.2 else 'beku'
    elif t < 12.2: ex = 'tenang'
    elif t < 15.8: ex = 'berat'
    elif t < 16.3: ex = 'panik'
    else: ex = 'tenang'
    puff = ease(prog(t, 5.6, 6.3)) * (1 - prog(t, 8.2, 8.9))
    seated_t = tegar_seated(t)
    if seated_t:
        c += tegar(230, FLOOR, ex, t, sc=.86, lean=-5 * puff, tilt=-3 * puff, sq=sq_t, look=(10 if t > 12.2 else 6))
    # ---- Dito
    ditoy = FLOOR - (abs(math.sin(t * 14)) * 12 if (11.0 < t < 12.0 or 15.3 < t < 16.5) else 0)
    dex = 'tenang'
    if 13.2 <= t < 15.0: dex = 'kedip'
    elif t >= 15.0: dex = 'bangga'
    if dito_seated(t): c += dito(dito_x(t), FLOOR, dex, t, sc=.5)
    c += sofa_front()
    # ---- perawat + meja
    c += nurse(900, FLOOR - 170, t)
    c += desk()
    if not dito_seated(t): c += dito(dito_x(t), ditoy + 10, dex, t, sc=.5)
    if not seated_t:
        x = tegar_x(t)
        walking = 16.3 <= t < 17.8
        exs = ex
        if 17.8 <= t < 20.4: exs = 'tenang' if t < 19.0 else 'berat'
        elif 20.4 <= t < 22.7: exs = 'beku'
        elif 22.7 <= t < 24.2: exs = 'tenang'
        elif 24.2 <= t < 24.95: exs = 'berat'
        elif 24.95 <= t < 26.3: exs = 'beku'
        elif t >= 26.3: exs = 'bangga'
        trem = 5 * abs(math.sin(t * 22)) if 17.8 <= t < 26.3 else (3 * abs(math.sin(t * 16)) if t >= 26.3 else 0)
        c += tegar(x, FLOOR - (abs(math.sin(t * 14)) * 14 if walking else 0), exs, t, sc=.84, sq=trem, look=(-8 if not walking else 12), tilt=(2 * math.sin(t * 7) if walking else 0))
        if 18.8 < t < 26.3: c += sweat(x, FLOOR, .84, t)
        # kapas alkohol: bola kapas mengusap lengan Tegar
        if 18.0 <= t < 20.4:
            cx_ = x - 105 + 10 * math.sin(t * 9); cy_ = FLOOR - 255 + 8 * math.cos(t * 9)
            c += C(cx_, cy_, 26, '#fff', 7)
        if t >= 27.2:
            c += f'<g transform="translate({x - 150:.0f} {FLOOR - 265}) rotate(-10) scale({pop(t, 27.2, .25)})">' + P('M-80 -36H80V36H-80Z', '#ffd23f', 7) + f'<text y="8" font-family="F" font-size="21" fill="{OL}" text-anchor="middle">PASIEN BERANI</text></g>'
    # stiker Dito saat menempel
    if t >= 12.9 and t < 13.2: pass
    # ---- efek
    c += burst7(DX_STOOL + 20, FLOOR - 330, t, 13.3, 'CRET!', size=100)
    c += burst7(700, FLOOR - 330, t, 24.3, 'CRET!', col='#ff6b57', size=120)
    if 20.4 <= t < 21.4: c += text(540, 760, 'KAPAS!', 170, '#ffd23f', sc=pop(t, 20.4, .2), ang=-6)
    # kamera: dekat di awal (lengan Tegar), zoom ke wajah saat mata terpejam, zoom penutup
    z, fx, fy = 1.0, 540, 960
    if t < 5.4:
        z = 1.9 + .04 * t - .94 * ease(prog(t, 4.4, 5.4)); fx, fy = 40, 1000
    elif 24.0 <= t < 26.4:
        z = 1 + .35 * ease(prog(t, 24.0, 24.6)); fx, fy = 660, FLOOR - 560
    elif t >= 27.6:
        z = 1 + .55 * ease(prog(t, 27.6, 28.6)); fx, fy = 660, FLOOR - 520
    s += zoom(c, z, fx, fy)
    # ---- teks / kartu / dialog
    if t < 5.0:
        pp = 1 - ease(prog(t, 4.5, 5.0))
        s += f'<g opacity="{pp:.2f}">' + text(540, 215, 'TUTORIAL JADI LAKI-LAKI #7', 58, '#ffd23f', sc=1 + .08 * bump(t, .05, .45)) + text(540, 400, 'PURA-PURA TIDAK TAKUT', 74, sc=1 + .07 * bump(t, .05, .45)) + text(540, 560, 'JARUM SUNTIK', 140, '#ff6b57', sc=1 + .07 * bump(t, .15, .45)) + '</g>'
        s += pill(t, .4, 1750, 'Laki-laki sejati tidak takut jarum.', 46) if t < 2.6 else pill(t, 2.6, 1750, 'Kecuali jarumnya menuju lengannya.', 46)
    if 5.0 <= t < 9.9: s += card(t, 5.0, 'LANGKAH 1', ['Jadilah teladan'])
    if 10.0 <= t < 15.7: s += card(t, 10.0, 'LANGKAH 2', ['Jangan lihat jarumnya'])
    s += bubble(t, 'b1', 420, 610, ['Tenang, Dik.', 'Cuma digigit semut.'], 230, 790, 64)
    s += bubble(t, 'd1', 740, 880, ['Kakak gemetar.'], 520, 1110, 58, fill='#fff9d6')
    s += bubble(t, 'b1b', 440, 610, ['Ini getaran semangat.'], 230, 790, 62)
    s += bubble(t, 'l1a', 700, 640, ['Berikutnya!'], 880, 760, 70, fill='#e6fbf6')
    s += bubble(t, 'd2', 660, 900, ['Aku duluan!'], 650, 1100, 62, fill='#fff9d6')
    s += bubble(t, 'b2', 420, 610, ['Satu. Dua. Tiga.'], 230, 790, 66)
    s += bubble(t, 'd3', 660, 900, ['Sudah! Hehe.'], 650, 1100, 62, fill='#fff9d6')
    s += bubble(t, 'l1b', 700, 640, ['Berikutnya!'], 880, 760, 70, fill='#e6fbf6')
    s += bubble(t, 'l2', 600, 540, ['Bang, itu baru', 'kapas alkohol.'], 880, 700, 64, fill='#e6fbf6')
    s += bubble(t, 'b3', 560, 600, ['Aku tahu.', 'Pemanasan.'], 640, 840, 66)
    s += bubble(t, 'l3', 700, 580, ['Nah. Sudah, Bang.'], 880, 740, 64, fill='#e6fbf6')
    s += bubble(t, 'd4', 330, 760, ['Abang berani!'], 470, 1120, 62, fill='#fff9d6') if False else ''
    if 26.2 <= t < 27.5: s += bubble(t, 'd4', 330, 860, ['Abang berani!'], 130, 1080, 62, fill='#fff9d6')
    if t >= 28.4: s += pill(t, 28.4, 1560, 'Takutnya lebih lama dari jarumnya.', 46)
    return s + '</svg>'

async def render(only=None):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        await pg.set_content(HTML); await pg.evaluate('document.fonts.load("40px F")')
        async def shot(t, **kw):
            await pg.evaluate('s=>{document.getElementById("r").innerHTML=s}', frame(t)); return await pg.screenshot(**kw)
        if only:
            from PIL import Image
            ims = [Image.open(io.BytesIO(await shot(float(a)))).resize((360, 640), Image.LANCZOS) for a in only]
            sh = Image.new('RGB', (1440, 640 * ((len(ims) + 3) // 4)))
            for i, im in enumerate(ims): sh.paste(im, ((i % 4) * 360, (i // 4) * 640))
            sh.save(OUT + 'sheet7.png')
        else:
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', WAV,
                                   '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
                                   '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                   '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-movflags', '+faststart', OUT + 'ep7.tmp.mp4'], stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(await shot(i / FPS, type='jpeg', quality=92))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(OUT + 'ep7.tmp.mp4', OUT + 'bang-tegar-ep7-jarum.mp4'); print('rendered')
        await b.close()

if __name__ == '__main__':
    asyncio.run(render([float(a) for a in sys.argv[1:]] or None))
