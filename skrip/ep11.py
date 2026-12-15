import sys; sys.path.insert(0,"/home/claude/work")
"""Bang Tegar #11 - Emak Pura-Pura Tidak Khawatir.
Karakter, wajah, bubble, card: fungsi ASLI dari Bang-Tegar-Studio (branch cadangan), diambil apa adanya
lewat ast (tanpa disalin ulang / diubah). Koreografi dan timeline dari scene.py terlampir."""
import ast, math, sys, io, os, asyncio, subprocess
import numpy as np, soundfile as sf
SRC = '/home/claude/laki/src'          # symlink -> bang-tegar-studio/src
sys.path.insert(0, SRC)
import char, anim
from char import *
from anim import ss, kf, pop, bump, FY, K, text, sparkle, HTML

FPS = 30; DUR = 28.0; N = int(round(DUR * FPS))
WAV = '/home/claude/work/mix11.wav'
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
AT = dict(e1=.4,e2=4.2,e3=11.2,t1=14.5,e4=16.6,t2=19.1,e5=20.3,e6=22.3)
D = dict(e1=2.97,e2=2.82,e3=2.95,t1=1.72,e4=2.15,t2=.93,e5=.79,e6=.85)
NS.update(AT=AT, D=D)
exec(grab(f'{SRC}/anim2.py', ['on', 'bubble', 'card', 'rays', 'zoom']), NS)
exec(grab(f'{SRC}/anim3.py', ['SHADOW', 'man', 'emak', 'pill']), NS)
bubble, card, rays, zoom, man, emak, pill = (NS[k] for k in ('bubble', 'card', 'rays', 'zoom', 'man', 'emak', 'pill'))

from tl11 import WALKS, TEG_IN, PHONE, CLOCK
_st = np.load('/home/claude/work/stems11.npz'); _h = 48000 // FPS
def _env(a):
    r = np.array([np.sqrt(np.mean(a[i:i + _h] ** 2)) for i in range(0, len(a) - _h, _h)])
    p = max(np.percentile(r[r > 0.004], 92) if (r > 0.004).any() else 1, 1e-3)
    return np.clip((r - 0.01) / (p - 0.01), 0, 1)
ENV = {k: _env(_st[k]) for k in 'ntj'}
def lvl(who, t):
    i = int(t * FPS)
    if i >= len(ENV[who]): return None
    v = float(ENV[who][i]); return v if v > .05 else None
ease = lambda x: x * x * (3 - 2 * x)
prog = lambda t, a, b: max(0.0, min(1.0, (t - a) / (b - a)))
FLOOR = 1650
HOME, GATE_X = 400, 610
NASI = {'#6b341c': '#ffffff', '#c9822f': '#f1e6c8'}
def recolor(s, m):
    for a, b in m.items(): s = s.replace(a, b)
    return s

def emak_x(t):
    x = HOME
    for i, (a, b) in enumerate(WALKS):
        if t >= b: x = GATE_X if i % 2 == 0 else HOME
        elif t >= a:
            u = ease(prog(t, a, b)); return (HOME + (GATE_X - HOME) * u) if i % 2 == 0 else (GATE_X + (HOME - GATE_X) * u)
    return x
def emak_flip(t):                     # menghadap gerbang (kanan) = True
    for i, (a, b) in enumerate(WALKS):
        if a <= t < b: return i % 2 == 0
    if t < WALKS[0][0]: return True
    if t < TEG_IN[0] + .4: return True
    return False
def emak11(t):
    x = emak_x(t); walking = any(a <= t < b for a, b in WALKS)
    hop = 14 * abs(math.sin(t * 11)) if walking else 0
    if PHONE <= t < PHONE + .35: hop = 60 * math.sin(math.pi * (t - PHONE) / .35)
    s = recolor(emak(x, FLOOR - hop, t, lvl('j', t), .85), NASI)
    if emak_flip(t): s = f'<g transform="translate({x:.1f} 0) scale(-1 1) translate({-x:.1f} 0)">{s}</g>'
    return s, x

def tegar_x(t):
    a, b = TEG_IN
    if t < a: return 1250
    return 800 + 450 * (1 - ease(prog(t, a + .2, b + .3)))
def tegar11(t):
    x = tegar_x(t)
    if t < TEG_IN[0] - .1: return ''
    walking = TEG_IN[0] <= t < TEG_IN[1] + .3
    hop = 10 * abs(math.sin(t * 10)) if walking else 0
    if t < 16.6: ex = 'berat'
    elif t < 19.1: ex = 'tenang'
    elif t < PHONE: ex = 'bangga'
    else: ex = 'bangga'
    char.TALK[0] = lvl('t', t)
    return man(x, FLOOR - hop, ex, sc=.7, look=-8, lean=(-4 if ex == 'berat' else 0))

def night(t):
    s = '<defs><linearGradient id="ns" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121a38"/><stop offset="1" stop-color="#2d3b6b"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#ns)"/>'
    for k in range(26):
        xx = (k * 173) % 1080; yy = 120 + (k * 97) % 700
        s += C(xx, yy, 3 + (k % 3), '#fff6c8', 0)
    s += C(930, 300, 80, '#fff3b0', 0) + '<circle cx="930" cy="300" r="140" fill="#fff3b0" opacity=".12"/>'
    return s
def house(t):
    s = P(f'M-40 700L300 500L640 700Z', '#7a3a3a', 9) + f'<rect x="-10" y="700" width="640" height="{FLOOR-700}" fill="#d8c8a6" stroke="{OL}" stroke-width="9"/>'
    s += P(f'M30 {FLOOR-520}H250V{FLOOR}H30Z', '#7a4a22', 9) + C(220, FLOOR - 250, 12, '#ffd23f', 3)
    s += P(f'M350 {FLOOR-560}H540V{FLOOR-340}H350Z', '#35466e', 9) + L(f'M445 {FLOOR-560}V{FLOOR-340}M350 {FLOOR-450}H540', 6)
    # lampu teras
    s += L('M300 700V800', 6) + C(300, 830, 34, '#fff3b0', 8) + f'<circle cx="300" cy="830" r="190" fill="#ffe9a0" opacity=".16"/>'
    for k in range(3):
        a = t * (2.4 + k * .5) + k * 2; s += C(300 + 90 * math.cos(a), 830 + 60 * math.sin(a * 1.3), 7, '#f3ead0', 3)
    return s
def ground():
    s = f'<rect x="0" y="{FLOOR}" width="1080" height="{1920-FLOOR}" fill="#6e5e4d"/>' + L(f'M0 {FLOOR}H1080', 9)
    for xx in range(0, 1100, 120): s += L(f'M{xx} {FLOOR}L{xx - 40} 1920', 5, '#5a4c3f')
    for yy in (FLOOR + 110, FLOOR + 220): s += L(f'M0 {yy}H1080', 5, '#5a4c3f')
    return s
def gate(t, front=False):
    a, b = TEG_IN
    open_u = ease(prog(t, a, a + .6))
    sx = 1 - .85 * open_u
    s = f'<g transform="translate(1030 0) scale({sx:.3f} 1) translate(-1030 0)">'
    s += f'<rect x="650" y="{FLOOR-470}" width="380" height="{470}" fill="none" stroke="{OL}" stroke-width="12"/>'
    for xx in range(690, 1030, 40): s += L(f'M{xx} {FLOOR-470}V{FLOOR}', 8, '#2a2f3f')
    s += L(f'M650 {FLOOR-300}H1030', 10, '#2a2f3f')
    s += '</g>'
    s += L(f'M640 {FLOOR-520}V{FLOOR}', 22, '#3a3f52') + L(f'M1040 {FLOOR-520}V{FLOOR}', 22, '#3a3f52')
    return s
def street_lamp():
    return L(f'M990 {FLOOR-560}V{FLOOR-1000}', 14, '#2a2f3f') + P(f'M930 {FLOOR-1000}H1050V{FLOOR-980}H930Z', '#2a2f3f', 7) + f'<circle cx="990" cy="{FLOOR-965}" r="150" fill="#ffe9a0" opacity=".13"/>' + C(990, FLOOR - 975, 22, '#fff3b0', 4)
def stool_phone(t):
    top = FLOOR - 230
    s = L(f'M60 {top+20}L40 {FLOOR}M170 {top+20}L190 {FLOOR}M95 {top+20}L90 {FLOOR}M135 {top+20}L140 {FLOOR}', 12, '#9a2f2f')
    s += P(f'M30 {top}H200V{top+28}H30Z', '#ee6a6a', 9)
    on = t >= PHONE
    ph = P(f'M52 {top-100}H178L186 {top-4}H44Z', '#1b1b2b' if not on else '#7ad7ff', 8)
    s += ph
    if on:
        s += f'<circle cx="115" cy="{top-50}" r="{120 + 12 * math.sin(t * 20):.0f}" fill="#7ad7ff" opacity=".22"/>' + L(f'M75 {top-62}H155M75 {top-40}H140', 7, '#fff')
    else:
        s += L(f'M70 {top-70}H120', 5, '#3a3f52')
    return s

def clock_label(t):
    lab = CLOCK[0][1]
    for ct, tx_ in CLOCK:
        if t >= ct: lab, c0 = tx_, ct
    sc = max(.01, pop(t, c0, .2)) if c0 > 0 else 1
    return f'<g transform="translate(540 205) scale({sc:.3f}) translate(-540 -205)"><rect x="350" y="150" width="380" height="110" rx="55" fill="#10262b" opacity=".95"/><text x="540" y="233" font-family="F" font-size="84" fill="#ffd23f" text-anchor="middle">{lab}</text></g>'
def card11(t):
    if t < PHONE: return ''
    sc = max(.01, pop(t, PHONE, .25)); sh = 5 * math.sin(t * 40) if t < PHONE + 1.2 else 0
    s = f'<g transform="translate({540 + sh:.1f} 560) scale({sc:.3f})">'
    s += f'<rect x="-380" y="-170" width="760" height="340" rx="46" fill="#fff" stroke="{OL}" stroke-width="9"/>'
    s += f'<text x="0" y="-95" font-family="F" font-size="40" fill="#d63447" text-anchor="middle">PANGGILAN TAK TERJAWAB</text>'
    s += f'<text x="0" y="30" font-family="F" font-size="130" fill="#1b1b2b" text-anchor="middle">14x</text>'
    s += f'<text x="0" y="120" font-family="F" font-size="56" fill="#2f6fa8" text-anchor="middle">Tegar (Anakku)</text></g>'
    return s

def frame(t):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'
    c = night(t) + street_lamp() + house(t) + ground() + stool_phone(t)
    c += gate(t)
    em, ex = emak11(t)
    c += em + tegar11(t)
    z, fx, fy = 1.0, 540, 900
    if t < .8: z = 1 + .06 * (1 - prog(t, 0, .8))
    s += zoom(c, z, fx, fy, 0, 0)
    if t >= 1.8: s += f'<g opacity="{min(1, (t - 1.8) / .4):.2f}"><rect x="270" y="52" width="540" height="64" rx="32" fill="#10262b" opacity=".92"/><text x="540" y="97" font-family="F" font-size="34" fill="#ffd23f" text-anchor="middle">TUTORIAL JADI LAKI-LAKI #11</text></g>'
    s += clock_label(t)
    s += card11(t)
    bx = max(300, min(ex, 760)); by = 760
    s += bubble(t, 'e1', bx, by, ['Siapa nungguin?', 'Emak lagi', 'ngangetin nasi.'], ex, 935, 52, fill='#ffe8f2')
    s += bubble(t, 'e2', bx, by, ['Emak nggak khawatir.', 'Cuma ngecek gerbang.'], ex, 935, 48, fill='#ffe8f2')
    s += bubble(t, 'e3', bx, by, ['Oh, sudah pulang?', 'Emak nggak', 'nungguin, lho.'], ex, 935, 52, fill='#ffe8f2')
    s += bubble(t, 'e4', bx, by, ['Nasi sisa kok.', 'Makan aja.'], ex, 935, 56, fill='#ffe8f2')
    s += bubble(t, 'e5', bx, by + 40, ['Kebetulan.'], ex, 935, 70, fill='#ffe8f2')
    s += bubble(t, 'e6', bx, by + 40, ['Itu kepencet.'], ex, 935, 62, fill='#ffe8f2')
    s += bubble(t, 't1', 790, 930, ['Maaf telat, Mak.', 'Ban bocor.'], 800, 1040, 52)
    s += bubble(t, 't2', 790, 930, ['Masih panas, Mak.'], 800, 1040, 52)
    if t >= 24.0: s += pill(t, 24.0, 1740, 'Marahnya pura-pura. Nasinya yang beneran.', 38)
    if t >= 25.8: s += pill(t, 25.8, 1850, 'Emak kamu tipe marah atau pura-pura cuek?', 36, '#d63447')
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
            sh.save(OUT + 'sheet11.png')
        else:
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', WAV,
                                   '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
                                   '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                   '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-movflags', '+faststart', OUT + 'ep11.tmp.mp4'], stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(await shot(i / FPS, type='jpeg', quality=92))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(OUT + 'ep11.tmp.mp4', OUT + 'bang-tegar-ep11-emak.mp4'); print('rendered')
        await b.close()

if __name__ == '__main__':
    asyncio.run(render([float(a) for a in sys.argv[1:]] or None))
