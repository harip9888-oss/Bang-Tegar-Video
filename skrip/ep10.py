import sys; sys.path.insert(0,"/home/claude/work")
"""Bang Tegar #10 - Pura-Pura Tidak Baper.
Karakter, wajah, bubble, card: fungsi ASLI dari Bang-Tegar-Studio (branch cadangan), diambil apa adanya
lewat ast (tanpa disalin ulang / diubah). Koreografi dan timeline dari scene.py terlampir."""
import ast, math, sys, io, os, asyncio, subprocess
import numpy as np, soundfile as sf
SRC = '/home/claude/laki/src'          # symlink -> bang-tegar-studio/src
sys.path.insert(0, SRC)
import char, anim
from char import *
from anim import ss, kf, pop, bump, FY, K, text, sparkle, HTML

FPS = 30; DUR = 25.5; N = int(round(DUR * FPS))
WAV = '/home/claude/work/mix10.wav'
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
AT = dict(t1=1.5,t2=3.6,t3=10.6,t4=14.3,j1=18.0)
D = dict(t1=.86,t2=1.72,t3=2.93,t4=.5,j1=2.33)
NS.update(AT=AT, D=D)
exec(grab(f'{SRC}/anim2.py', ['on', 'bubble', 'card', 'rays', 'zoom']), NS)
exec(grab(f'{SRC}/anim3.py', ['SHADOW', 'man', 'emak', 'pill']), NS)
bubble, card, rays, zoom, man, emak, pill = (NS[k] for k in ('bubble', 'card', 'rays', 'zoom', 'man', 'emak', 'pill'))

from tl10 import DRAFTS, SEND, REPLY, SPLIT
_st = np.load('/home/claude/work/stems10.npz'); _h = 48000 // FPS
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
FLOOR = 1730
def recolor(s, m):
    for a, b in m.items(): s = s.replace(a, b)
    return s
DIMAS = {SHIRT: '#3d9a6a', PANT: '#2f3e63', SKIN: '#d9955f', SHADE: '#bd7a45', HAIR: '#2a1a16', 'url(#kotak)': '#2a7a52'}

def tegar(x, y, t, ex, **kw):
    char.TALK[0] = lvl('t', t); return man(x, y, ex, **kw)
def dimas(x, y, t, ex, **kw):
    char.TALK[0] = lvl('j', t); return recolor(man(x, y, ex, **kw), DIMAS)

# ---------- layar HP ----------
PX0, PX1, PY0, PY1 = 210, 870, 150, 990
def rr(x, y, w, h, fill, r=26, sw=7, stroke=None):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke or OL}" stroke-width="{sw}"/>'
def tx(x, y, s, size, fill='#1b1b2b', anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="F" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{s}</text>'
def msg(t, t0, x, y, w, h, lines, size, fill, tfill='#1b1b2b'):
    if t < t0: return ''
    sc = max(.01, pop(t, t0, .22)); cx = x + (w if fill == '#c9f2b8' else 0)
    s = f'<g transform="translate({cx} {y + h}) scale({sc}) translate({-cx} {-(y + h)})">' + rr(x, y, w, h, fill, 24, 6)
    for i, ln in enumerate(lines): s += tx(x + 22, y + 22 + size + i * (size + 7), ln, size, tfill)
    return s + '</g>'
def draft_text(t):
    for st, dur, ds, dd, s in DRAFTS:
        if st <= t < st + dur: return s[:max(1, int(len(s) * (t - st) / dur) + 1)]
        end = ds if ds is not None else SEND
        if st + dur <= t < end: return s
        if ds is not None and ds <= t < ds + dd: return s[:int(len(s) * (1 - (t - ds) / dd))]
    return ''
def dimas_typing(t):
    return (15.45 <= t < REPLY - .05) or (18.3 <= t < 18.9) or (19.3 <= t < 19.8) or (20.2 <= t < 20.6)
def phone(t):
    s = rr(PX0, PY0, PX1 - PX0, PY1 - PY0, '#2a2a3a', 70, 9) + rr(PX0 + 22, PY0 + 40, PX1 - PX0 - 44, PY1 - PY0 - 80, '#e9f0f7', 34, 5)
    s += f'<rect x="{PX0 + 24}" y="{PY0 + 42}" width="{PX1 - PX0 - 48}" height="104" rx="30" fill="#2f6fa8"/>'
    s += C(PX0 + 80, PY0 + 94, 36, '#d9955f', 5) + P(f'M{PX0 + 46} {PY0 + 82}Q{PX0 + 80} {PY0 + 40} {PX0 + 114} {PY0 + 82}Q{PX0 + 80} {PY0 + 66} {PX0 + 46} {PY0 + 82}Z', '#2a1a16', 4)
    s += tx(PX0 + 132, PY0 + 90, 'Dimas', 40, '#fff')
    typing = dimas_typing(t)
    s += tx(PX0 + 132, PY0 + 128, 'mengetik...' if typing else 'online', 25, '#bfe7ff' if typing else '#9fd9a8')
    s += msg(t, -1, 300, 314, 530, 206, ['Dim! Aku lolos seleksi', 'futsal kampung! Latihan', 'dua jam. Besok nonton', 'ya, jangan telat!'], 36, '#c9f2b8')
    s += msg(t, .3, 250, 542, 210, 88, ['Oke.'], 48, '#fff')
    s += msg(t, SEND + .2, 620, 652, 210, 88, ['Oke.'], 48, '#c9f2b8')
    s += msg(t, REPLY, 250, 762, 190, 88, ['Oke'], 48, '#fff')
    # kolom input
    s += rr(PX0 + 40, 900, 470, 62, '#fff', 31, 5)
    d = draft_text(t)
    blink = int(t * 2.5) % 2 == 0
    if d or (SEND - .4 > t):
        s += tx(PX0 + 66, 946, d + ('|' if blink else ''), 36)
    else:
        s += tx(PX0 + 66, 944, 'Ketik pesan', 32, '#9aa4ad')
    hot = SEND - .25 <= t < SEND + .15
    s += C(PX1 - 100, 931, 34 * (1.2 if hot else 1), '#3d9a6a', 5) + P(f'M{PX1 - 114} {915}L{PX1 - 80} {931}L{PX1 - 114} {947}L{PX1 - 108} {931}Z', '#fff', 3)
    return s

# ---------- latar ----------
def room(t):
    s = '<rect width="1080" height="1920" fill="#2b2f55"/>'
    s += f'<rect x="0" y="0" width="1080" height="{FLOOR-170}" fill="#3a4580"/>'
    s += C(110, 1170, 70, '#fff3b0', 0) + f'<circle cx="110" cy="1170" r="120" fill="#fff3b0" opacity=".12"/>'
    for k, (xx, yy) in enumerate(((820, 1100), (940, 1180), (700, 1210), (990, 1060))): s += C(xx, yy, 5, '#fff3b0', 0)
    s += f'<rect x="0" y="{FLOOR-170}" width="1080" height="{1920-FLOOR+170}" fill="#8a5a3a"/>' + L(f'M0 {FLOOR-170}H1080', 9)
    return s
def split_panel(t):
    if t < SPLIT: return '', 0
    u = ease(prog(t, SPLIT, SPLIT + .45)); x0 = 540 + 540 * (1 - u)
    s = f'<g><polygon points="{x0 + 24:.0f},1000 1080,1000 1080,1920 {x0 - 24:.0f},1920" fill="#2f6f6a"/>'
    s += f'<rect x="{x0 + 10:.0f}" y="{FLOOR-170}" width="{1080 - x0 - 10:.0f}" height="{1920 - FLOOR + 170}" fill="#6b7a5e"/>'
    s += L(f'M{x0 + 24:.0f} 1000L{x0 - 24:.0f} 1920', 12, '#fff') + '</g>'
    # sofa Dimas
    s += P(f'M{x0 + 150:.0f} 1480H1100V1700H{x0 + 150:.0f}Z', '#e08a5a', 9) + P(f'M{x0 + 130:.0f} 1560H1100V1720H{x0 + 130:.0f}Z', '#f2a272', 9)
    return s, x0

def frame(t):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'
    c = room(t)
    pnl, x0 = split_panel(t)
    c += pnl
    c += phone(t)
    # Tegar
    TX = 300
    if t < .3: tex = 'bangga'
    elif t < 3.6: tex = 'beku'
    elif t < 5.6: tex = 'bangga'
    elif t < 10.6: tex = 'panik'
    elif t < 13.6: tex = 'tenang'
    elif t < REPLY: tex = 'bangga'
    elif t < 18.0: tex = 'beku'
    elif t < 20.3: tex = 'panik'
    else: tex = 'kedip' if int(t * 2) % 2 == 0 else 'tenang'
    trem = 0
    if 3.6 <= t < 5.4: trem = 3 * abs(math.sin(t * 22))
    elif 5.6 <= t < 10.6: trem = (3 + 4 * prog(t, 5.6, 10.0)) * abs(math.sin(t * 19))
    elif t >= 18.0 and t < 20.3: trem = 3 * abs(math.sin(t * 17))
    typ = 4 * math.sin(t * 26) if (5.6 <= t < 10.0 or 13.6 <= t < 14.2) else 0
    hl = (-105, -440 + typ); hr = (105, -440 - typ)
    lean = -3 + (3 * math.sin(t * 2.2) if 10.6 <= t < 13.6 else 0)
    c += tegar(TX, FLOOR, t, tex, sc=.7, sq=trem, lean=lean, look=8, hl=hl, hr=hr, bl=70, br=70)
    if 5.6 <= t < 10.6:
        for i in range(2):
            u = (t * 1.1 + i * .5) % 1; c += drop(TX + 100, FLOOR - 560 + 60 * u, .45 * (1 - u * .3))
    # Dimas (muncul setelah pembagi layar)
    if t >= SPLIT:
        dx = 800 + (x0 - 540) * (1.0)
        dex = 'tenang' if t < 18.0 else ('panik' if t < 20.3 else 'beku')
        dtrem = 3 * abs(math.sin(t * 18)) if 18.0 <= t < 20.3 else 0
        dt = 4 * math.sin(t * 24) if (18.3 <= t < 18.9 or 19.3 <= t < 19.8) else 0
        c += dimas(dx, FLOOR - 60, t, dex, sc=.7, sq=dtrem, look=-8, hl=(-105, -440 + dt), hr=(105, -440 - dt), bl=70, br=70)
        if 18.0 <= t < 20.3: c += drop(dx - 100, FLOOR - 60 - 560 + 60 * ((t * 1.3) % 1), .45)
    # kamera: dorongan kecil saat hook
    z, fx, fy = 1.0, 540, 560
    if .3 <= t < 1.6: z = 1 + .09 * ease(prog(t, .3, .6)) * (1 - ease(prog(t, 1.2, 1.6)))
    s += zoom(c, z, fx, fy, 0, 0)
    if .3 <= t < 1.7:
        wob = 1 + .05 * math.sin(t * 30)
        s += text(540, 820, 'OKE.', 250, '#ffd23f', sc=pop(t, .3, .2) * wob, ang=-5)
    if t >= 1.8: s += f'<g opacity="{min(1, (t - 1.8) / .4):.2f}"><rect x="270" y="52" width="540" height="64" rx="32" fill="#10262b" opacity=".92"/><text x="540" y="97" font-family="F" font-size="34" fill="#ffd23f" text-anchor="middle">TUTORIAL JADI LAKI-LAKI #10</text></g>'
    # penghitung hapus
    n_del = sum(1 for st, dur, ds, dd, _ in DRAFTS if ds is not None and t >= ds + dd)
    if n_del and t < SEND:
        s += f'<g transform="translate(790 1085) rotate(4)">' + rr(-170, -34, 340, 68, '#d63447', 34, 6) + tx(0, 14, f'DIHAPUS {n_del}x', 40, '#fff', 'middle') + '</g>'
    s += bubble(t, 't1', 300, 1050, ['Oke... doang?'], 300, 1150, 56)
    s += bubble(t, 't2', 300, 1050, ['Santai. Aku', 'nggak baper.'], 300, 1150, 54)
    s += bubble(t, 't3', 300, 1050, ['Tenang, Gar.', 'Nggak baper.'], 300, 1150, 54)
    s += bubble(t, 't4', 300, 1050, ['Oke.'], 300, 1150, 66)
    s += bubble(t, 'j1', 770, 1060, ['Lho? Kok dia balas', 'oke juga? Marah ya?'], 800, 1160, 44, fill='#e8f2ff')
    if t >= 20.9: s += pill(t, 20.9, 1795, 'Dua-duanya pura-pura nggak baper.', 38)
    if t >= 23.0: s += pill(t, 23.0, 1880, "Balas 'oke' balik atau tanya 'kenapa'?", 36, '#d63447')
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
            sh.save(OUT + 'sheet10.png')
        else:
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', WAV,
                                   '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
                                   '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                   '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-movflags', '+faststart', OUT + 'ep10.tmp.mp4'], stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(await shot(i / FPS, type='jpeg', quality=92))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(OUT + 'ep10.tmp.mp4', OUT + 'bang-tegar-ep10-oke.mp4'); print('rendered')
        await b.close()

if __name__ == '__main__':
    asyncio.run(render([float(a) for a in sys.argv[1:]] or None))
