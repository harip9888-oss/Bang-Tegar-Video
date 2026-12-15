"""Bang Tegar #9 - Pura-Pura Ikhlas Motor Digores.
Karakter, wajah, bubble, card: fungsi ASLI dari Bang-Tegar-Studio (branch cadangan), diambil apa adanya
lewat ast (tanpa disalin ulang / diubah). Koreografi dan timeline dari scene.py terlampir."""
import ast, math, sys, io, os, asyncio, subprocess
import numpy as np, soundfile as sf
SRC = '/home/claude/laki/src'          # symlink -> bang-tegar-studio/src
sys.path.insert(0, SRC)
import char, anim
from char import *
from anim import ss, kf, pop, bump, FY, K, text, sparkle, HTML

FPS = 30; DUR = 27.5; N = int(round(DUR * FPS))
WAV = '/home/claude/work/mix9.wav'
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
AT = dict(j1=3.5,t1=6.1,j2=8.4,t2=10.0,t3=13.5,j3=18.3,t4=21.3)
D = dict(j1=2.32,t1=1.63,j2=1.29,t2=2.09,t3=2.8,j3=1.46,t4=1.02)
NS.update(AT=AT, D=D)
exec(grab(f'{SRC}/anim2.py', ['on', 'bubble', 'card', 'rays', 'zoom']), NS)
exec(grab(f'{SRC}/anim3.py', ['SHADOW', 'man', 'emak', 'pill']), NS)
bubble, card, rays, zoom, man, emak, pill = (NS[k] for k in ('bubble', 'card', 'rays', 'zoom', 'man', 'emak', 'pill'))

# ---- stem suara untuk sinkron mulut ----
_st = np.load('/home/claude/work/stems9.npz'); _h = 48000 // FPS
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
FLOOR = 1500
SWITCH = 12.85            # pindah ke halaman balik pagar
MXA = 500                 # posisi motor di jalan
def recolor(s, m):
    for a, b in m.items(): s = s.replace(a, b)
    return s

# ---------- motor, sepeda ----------
def motor(x, y, sp=0, tag=0):
    s = f'<g transform="translate({x} {y})"><ellipse cx="0" cy="8" rx="320" ry="22" fill="#000" opacity=".2"/>'
    for wx in (-180, 190):
        s += C(wx, -88, 88, '#2a2a2a', 10) + C(wx, -88, 50, '#aab4bd', 8) + C(wx, -88, 12, '#2a2a2a', 0)
        for k in range(6):
            a = k * math.pi / 3; s += L(f'M{wx + 14 * math.cos(a):.0f} {-88 + 14 * math.sin(a):.0f}L{wx + 46 * math.cos(a):.0f} {-88 + 46 * math.sin(a):.0f}', 4, '#6e7780')
    s += P('M-190 -100L-100 -140L-60 -110', '#2a2a2a', 0) if False else ''
    s += P('M-210 -108Q-190 -150 -120 -150L-110 -122H-200Z', '#d63447', 9)           # spakbor belakang
    s += P('M-70 -210H140V-128Q70 -100 -70 -128Z', '#6e7780', 9)                     # mesin
    s += L('M-90 -120Q-150 -100 -250 -118', 16, '#8d96a0')                           # knalpot
    s += P('M-30 -262Q50 -312 160 -262L182 -208H-44Z', '#d63447', 10)                # tangki
    s += P('M-200 -232Q-130 -262 -48 -240V-205H-200Z', '#2a1a16', 9)                 # jok
    s += L('M196 -88L160 -270', 16) + L('M160 -276H98', 13) + P('M170 -288Q214 -300 218 -262Q196 -246 168 -256Z', '#fff3a0', 8)
    s += P('M150 -118Q214 -140 238 -104L222 -92Q176 -104 150 -96Z', '#d63447', 8)    # spakbor depan
    s += L('M-40 -262Q40 -290 150 -262', 6, '#ff8a96')                               # kilau
    if sp > 0:
        e = -20 + 160 * sp
        s += L(f'M-20 -228L{e:.0f} -231', 9, '#f4f4f4') + L(f'M-14 -222L{e - 12:.0f} -224', 4, '#ffd0d6')
    if tag > 0:
        p = pop(tag, 0, .3) if False else tag
        s += f'<g transform="translate(60 -420) rotate(-4) scale({p})">' + P('M-190 -42H190V42H-190Z', '#fff8ea', 8) + L('M0 40L38 108L-30 44', 8) + f'<text y="14" font-family="F" font-size="33" fill="#d63447" text-anchor="middle">BARU LUNAS KEMARIN</text></g>'
    return s + '</g>'

def bike(tipx, y):
    s = f'<g transform="translate({tipx - 90} {y - 228})">'
    # koordinat relatif batang setang: (0,0); roda depan pusat (20,148); roda belakang (-300,148)
    for cx_, cy_ in ((20, 148), (-300, 148)):
        s += C(cx_, cy_, 80, 'none', 9)
        s += C(cx_, cy_, 80, 'none', 0) + L(f'M{cx_ - 80} {cy_}H{cx_ + 80}M{cx_} {cy_ - 80}V{cy_ + 80}', 3, '#9aa4ad')
    s += L('M20 148L-20 40L-130 -4L-300 148', 10, '#2f6fd0') + L('M-20 40L-60 148H-300', 10, '#2f6fd0') + L('M-130 -4L-60 148', 10, '#2f6fd0')
    s += L('M-20 40L10 -10L0 0', 10, '#2f6fd0') + L('M0 0H90', 13) + C(90, 0, 11, '#222', 0)       # setang menghadap kanan, ujungnya di (90,0)
    s += P('M-170 -24H-90L-84 -8H-176Z', '#222', 7) + L('M-130 -8V-4', 8)                         # sadel
    s += C(-60, 148, 20, '#9aa4ad', 6)
    return s + '</g>'

def tip_x(t):
    if t < .3: return MXA - 250 + 230 * ease(t / .3)
    if t < 2.0: return MXA - 20 + 160 * prog(t, .3, 2.0)
    if t < 2.8: return MXA + 140
    if t < 3.5: return MXA + 140 + (370 - (MXA + 140)) * ease(prog(t, 2.8, 3.5))
    return 370

# ---------- tokoh ----------
def tears(x, y, sc, t, n=2, size=1.0):
    s = ''
    for side in (-1, 1):
        for i in range(n):
            u = (t * 1.2 + i / n + (.3 if side > 0 else 0)) % 1
            s += drop(x + side * 84 * sc + side * 8 * u, y - 690 * sc + 40 * sc * u * 4.0, size * sc * .62 * (1 - u * .35))
    return s

def tegar9(x, y, t, ex, **kw):
    char.TALK[0] = lvl('t', t)
    return man(x, y, ex, **kw)

JOKO = {SHIRT: '#4a8fd6', PANT: '#5b4a3a', SKIN: '#b9764a', SHADE: '#9c6038', HAIR: '#1d1d1d', 'url(#kotak)': '#2f6fa8'}
def joko(x, y, t, ex, sc=.8, **kw):
    char.TALK[0] = lvl('j', t)
    s = recolor(man(x, y, ex, sc=sc, **kw), JOKO)
    cap = '<g transform="translate(0 -690)">' + P('M-178 -60Q-172 -232 0 -242Q172 -232 178 -60Q50 -96 -178 -60Z', '#d63447', 9) + P('M96 -92H262L238 -62H96Z', '#a32030', 8) + C(0, -240, 12, '#a32030', 5) + '</g>'
    return s + f'<g transform="translate({x} {y}) scale({sc})">{cap}</g>'

# ---------- latar ----------
def sky(t):
    s = '<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb061"/><stop offset=".55" stop-color="#ffd9a0"/><stop offset="1" stop-color="#fff0cf"/></linearGradient></defs>'
    s += '<rect width="1080" height="1920" fill="url(#sk)"/>' + C(840, 330, 110, '#fff7d6', 0) + f'<circle cx="840" cy="330" r="190" fill="#fff0b0" opacity=".35"/>'
    for k, (cx_, cy_, w) in enumerate(((120, 220, 190), (560, 140, 240), (930, 560, 170))):
        dx = (t * 6 + k * 90) % 40
        s += f'<ellipse cx="{cx_ + dx:.0f}" cy="{cy_}" rx="{w}" ry="38" fill="#fff" opacity=".75"/><ellipse cx="{cx_ + 70 + dx:.0f}" cy="{cy_ - 26}" rx="{w * .55:.0f}" ry="34" fill="#fff" opacity=".75"/>'
    return s

def house(x, y, w, h, col, roof):
    s = P(f'M{x} {y}H{x + w}V{y + h}H{x}Z', col, 9) + P(f'M{x - 30} {y}L{x + w / 2} {y - 130}L{x + w + 30} {y}Z', roof, 9)
    s += P(f'M{x + 40} {y + 70}H{x + 130}V{y + 170}H{x + 40}Z', '#9fdcff', 7) + P(f'M{x + w - 140} {y + 110}H{x + w - 50}V{y + h}H{x + w - 140}Z', '#7a4a22', 7)
    return s

def bgA(t):
    s = sky(t)
    s += house(-60, 840, 430, 440, '#f4d9a8', '#c8503e') + house(520, 780, 400, 500, '#cfe6c8', '#a53f3a') + house(920, 880, 330, 400, '#f1c8c8', '#7a4a22')
    s += f'<rect x="0" y="{FLOOR-220}" width="1080" height="{1920-FLOOR+220}" fill="#9aa29a"/>'
    s += f'<rect x="0" y="{FLOOR-220}" width="1080" height="46" fill="#b9c3a8"/>' + L(f'M0 {FLOOR-174}H1080', 9)
    for xx in range(40, 1080, 200): s += P(f'M{xx} {FLOOR+120}H{xx + 110}V{FLOOR+140}H{xx}Z', '#f5efe0', 0)
    s += f'<rect x="0" y="{FLOOR+250}" width="1080" height="{1920-FLOOR-250}" fill="#7f877f"/>' if False else ''
    for yy, w in ((FLOOR - 110, 3), (FLOOR + 260, 4)): s += L(f'M0 {yy}H1080', w, '#8a927f')
    # pohon kecil
    s += L('M1010 1250V1300', 14, '#6b4a2e') + C(1010, 1190, 70, '#4f9a5a', 9)
    return s

def bgB(t):
    s = sky(t)
    s += P(f'M0 760H1080V{FLOOR-140}H0Z', '#f1c8c8', 0) + L('M0 760H1080', 9)
    for xx in range(0, 1080, 180): s += P(f'M{xx + 40} 900H{xx + 140}V1020H{xx + 40}Z', '#9fdcff', 7)
    s += f'<rect x="0" y="{FLOOR-140}" width="1080" height="{1920-FLOOR+140}" fill="#6fae64"/>' + L(f'M0 {FLOOR-140}H1080', 9)
    for k in range(18): s += L(f'M{40 + k * 60} {FLOOR+60 + (k % 3) * 70}l10 -18M{50 + k * 60} {FLOOR+60 + (k % 3) * 70}l-8 -16', 5, '#4f9a5a')
    return s

def fenceB():
    top = FLOOR - 410
    s = f'<rect x="0" y="{top}" width="1080" height="{410 - 20}" fill="#b78b52"/>'
    for xx in range(0, 1100, 90): s += P(f'M{xx} {top + 22}L{xx + 40} {top - 8}L{xx + 80} {top + 22}V{FLOOR - 20}H{xx}Z', '#c79b5e', 9)
    s += L(f'M0 {top + 120}H1080M0 {FLOOR - 140}H1080', 9, '#8a5f2f')
    return s

# ---------- adegan ----------
def sceneA(t):
    c = bgA(t)
    tg = (1.0 if t < 2.0 else 1.0) 
    sp = prog(tip_x(t), MXA - 20, MXA + 140) if t < 2.8 else 1.0
    tag = ease(prog(t, 8.5, 8.9)) * (1 - prog(t, 11.6, 12.1))
    c += motor(MXA, FLOOR, 0, tag)
    tx = tip_x(t); jx = tx - 200
    c += bike(tx, FLOOR)
    scr = ''
    if sp > 0 and t >= .3:
        e_ = MXA - 20 + 160 * sp
        scr = L(f'M{MXA - 20} {FLOOR - 228}L{e_:.0f} {FLOOR - 231}', 22, '#8a1226') + L(f'M{MXA - 20} {FLOOR - 228}L{e_:.0f} {FLOOR - 231}', 12, '#fff') + L(f'M{MXA - 8} {FLOOR - 219}L{e_ - 14:.0f} {FLOOR - 222}', 5, '#ffd0d6')
    jex = 'panik' if 3.5 <= t < 5.9 else ('tenang' if t < 3.5 else 'tenang')
    if t < 3.5: jex = 'beku'
    if t >= 2.7:
        jxd = jx - 160 * (1 - ease(prog(t, 2.7, 3.2))) if t < 3.2 else jx
        c += joko(jxd, FLOOR, t, jex, sq=(3 * abs(math.sin(t * 20)) if 3.5 <= t < 5.9 else 0), look=(8 if t > 3.5 else 0))
    else:
        c += C(tx - 92, FLOOR - 232, 36, '#b9764a') + L(f'M{tx - 104} {FLOOR - 246}q10 12 0 28', 5)
    c += scr
    # Tegar
    if t < 2.4: tex = 'tenang'
    elif t < 5.9: tex = 'beku'
    elif t < 8.4: tex = 'bangga'
    elif t < 10.0: tex = 'bangga'
    elif t < SWITCH: tex = 'bangga'
    else: tex = 'berat'
    trem = 5 * abs(math.sin(t * 24)) if 2.4 <= t < 5.9 else (2.5 * abs(math.sin(t * 17)) if t >= 6.1 else 0)
    tgx = 905
    c += tegar9(tgx, FLOOR, t, tex, sc=.76, sq=trem, look=(-8))
    if t >= 6.0: c += tears(tgx, FLOOR, .76, t, 2, 1.0)
    if 2.4 <= t < 3.6: c += L(f'M{tgx - 195} {FLOOR - 640}l-30 -28M{tgx + 195} {FLOOR - 640}l30 -28', 9)
    return c

def hugpose(t):
    hl = (-250, -285); hr = (-140, -320)
    if 19.9 <= t < 21.3:
        u = ease(prog(t, 19.9, 20.4)) * (1 - ease(prog(t, 20.9, 21.3)))
        hr = (-140 + 440 * u, -320 - 120 * u)
    return hl, hr

def sceneB(t):
    c = bgB(t)
    ui = prog(t, SWITCH, 13.5)
    mxB = 330 + 570 * (1 - ease(ui)) if t < 13.5 else 330
    txB = 520 + 600 * (1 - ease(ui)) if t < 13.5 else 520
    # Mas Joko menyembul dari balik pagar
    pop_u = ease(prog(t, 18.0, 18.35)) * (1 - ease(prog(t, 22.9, 23.3)))
    jy = FLOOR + 330 * (1 - pop_u)
    c += joko(860, jy, t, ('tenang' if t < 22.0 else 'tenang'), sc=.8, look=-8) if pop_u > 0 else ''
    c += fenceB()
    c += motor(mxB, FLOOR, 1.0, 0)
    return c + tegar_front(txB, t)

def tegar_ex(t):
    if t < 19.8: return 'berat'
    if t < 21.3: return 'beku'
    return 'berat'
def tegar_hug(x, t):
    if t < 13.5: return ''
    return ''
def tegar_front(x, t):
    hl, hr = hugpose(t)
    sob_ = 5 * abs(math.sin(t * (13 if t < 22.3 else 19))) if t >= 13.5 else 0
    amp = 1.0 if t < 22.3 else 1.6
    tex = tegar_ex(t) if t >= 13.5 else 'tenang'
    if t < 13.5: tex = 'bangga'
    s = tegar9(x, FLOOR, t, tex, sc=.8, sq=sob_ * amp, lean=(-8 if t >= 13.5 and not (19.9 <= t < 21.3) else -3), look=(-8), hl=hl, hr=hr, bl=60, br=60, tilt=(4 * math.sin(t * 6) if t >= 13.5 else 0))
    if t >= 13.5 and tex != 'beku': s += tears(x - 20, FLOOR, .8, t, 3, 1.4 if t < 22.3 else 1.8)
    return s

def frame(t):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'
    c = sceneA(t) if t < SWITCH else sceneB(t)
    # transisi geser jingga
    if 12.5 <= t < 13.2:
        u = prog(t, 12.5, 13.2); x0 = 1080 * (1 - 2 * u) if u < .5 else -1080 * (2 * u - 1)
        c += f'<rect x="{x0:.0f}" y="0" width="1080" height="1920" fill="#ff9f43"/>' + f'<rect x="{x0 + (-40 if u < .5 else 1080):.0f}" y="0" width="40" height="1920" fill="#fff"/>'
    # kamera
    z, fx, fy, jx_, jy_ = 1.0, 540, 960, 0, 0
    if t < 3.4:
        u = ease(prog(t, 2.5, 3.4)); z = 2.4 - 1.4 * u
        px, py = MXA + 70 + (540 - (MXA + 70)) * u, FLOOR - 230 + (960 - (FLOOR - 230)) * u
        tx_, ty_ = 740 + (540 - 740) * u, 640 + (960 - 640) * u
        jx_, jy_ = tx_ - z * px - 540 * (1 - z), ty_ - z * py - 960 * (1 - z)
    elif 22.3 <= t < 23.9:
        z = 1 + .22 * ease(prog(t, 22.3, 22.9)); fx, fy = 520, FLOOR - 560
    elif t >= 23.9:
        z = 1.22 - .22 * ease(prog(t, 23.9, 24.6)); fx, fy = 520, FLOOR - 560
    if 2.4 <= t < 3.4: pass
    s += zoom(c, z, fx, fy, jx_, jy_)
    # efek teks
    if .3 <= t < 1.9: s += text(540, 520, 'SREEET!', 190, '#ff4d5e', sc=1 + .06 * bump(t, .3, .6), ang=-7) if False else ''
    if .2 <= t < 2.3:
        wob = 1 + .05 * math.sin(t * 30)
        s += text(540, 360, 'SREEEET!', 168, '#ffd23f', sc=pop(t, .2, .2) * wob, ang=-6)
    if 20.3 <= t < 21.0: s += text(540, 560, '...', 150, '#fff', sc=pop(t, 20.3, .2))
    # tag seri dan dialog
    if t >= 3.3: s += f'<g opacity="{min(1, (t - 3.3) / .4):.2f}"><rect x="270" y="70" width="540" height="64" rx="32" fill="#10262b" opacity=".92"/><text x="540" y="115" font-family="F" font-size="34" fill="#ffd23f" text-anchor="middle">TUTORIAL JADI LAKI-LAKI #9</text></g>'
    s += bubble(t, 'j1', 330, 650, ['Waduh, Gar! Maaf!', 'Aku ganti ya?'], 190, 800, 58, fill='#e8f2ff')
    s += bubble(t, 't1', 740, 640, ['Santai, Mas.', 'Cuma motor.'], 905, 820, 62)
    s += bubble(t, 'j2', 330, 650, ['Beneran?', 'Ini dalam lho.'], 190, 800, 60, fill='#e8f2ff')
    s += bubble(t, 't2', 720, 640, ['Malah bagus.', 'Ada motifnya.'], 905, 820, 62)
    s += bubble(t, 't3', 590, 620, ['Maafin aku ya...', 'gengsiku kemahalan.'], 520, 800, 60)
    s += bubble(t, 'j3', 760, 610, ['Gar, gantinya', 'masih mau, lho.'], 860, 790, 60, fill='#e8f2ff')
    s += bubble(t, 't4', 540, 620, ['Nggak usah, Mas.'], 520, 800, 66)
    if t >= 23.9:
        s += pill(t, 23.9, 1560, 'Ikhlas di mulut gampang.', 46) + (pill(t, 25.0, 1700, 'Di cat motor, susah.', 46) if t >= 25.0 else '')
    if t >= 25.6: s += pill(t, 25.6, 220, 'Tim ikhlas atau tim ganti rugi? Tulis di komentar', 38, '#d63447')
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
            sh.save(OUT + 'sheet9.png')
        else:
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', WAV,
                                   '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
                                   '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                   '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-movflags', '+faststart', OUT + 'ep9.tmp.mp4'], stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(await shot(i / FPS, type='jpeg', quality=92))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(OUT + 'ep9.tmp.mp4', OUT + 'bang-tegar-ep9-ikhlas.mp4'); print('rendered')
        await b.close()

if __name__ == '__main__':
    asyncio.run(render([float(a) for a in sys.argv[1:]] or None))
