"""Bang Tegar #6 - Pura-Pura Berani.
Karakter, wajah, bubble, card: fungsi ASLI dari Bang-Tegar-Studio (branch cadangan), diambil apa adanya
lewat ast (tanpa disalin ulang / diubah). Koreografi dan timeline dari scene.py terlampir."""
import ast, math, sys, io, os, asyncio, subprocess
import numpy as np, soundfile as sf
SRC = '/home/claude/laki/src'          # symlink -> bang-tegar-studio/src
sys.path.insert(0, SRC)
import char, anim
from char import *
from anim import ss, kf, pop, bump, FY, K, text, sparkle, HTML

FPS = 30; DUR = 36.0; N = int(round(DUR * FPS))
WAV = '/home/claude/work/mix.wav'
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
AT = dict(b1=6.4, b2=12.9, b3=17.9, e1=25.8, b4=28.0)
D = dict(b1=2.9, b2=1.5, b3=1.35, e1=1.9, b4=4.4)
NS.update(AT=AT, D=D)
exec(grab(f'{SRC}/anim2.py', ['on', 'bubble', 'card', 'rays', 'zoom']), NS)
exec(grab(f'{SRC}/anim3.py', ['SHADOW', 'man', 'emak', 'pill']), NS)
bubble, card, rays, zoom, man, emak, pill = (NS[k] for k in ('bubble', 'card', 'rays', 'zoom', 'man', 'emak', 'pill'))

# ---- amplop suara untuk sinkron mulut (hanya di jendela ucapan karakter) ----
_x, _sr = sf.read(WAV); _h = _sr // FPS
_r = np.array([np.sqrt(np.mean(_x[i:i + _h] ** 2)) for i in range(0, len(_x) - _h, _h)])
_fl = 0.012; _p = np.percentile(_r, 92)
ENV = np.clip((_r - _fl) / (_p - _fl), 0, 1)
def level(t, k):
    if AT[k] <= t < AT[k] + D[k]:
        i = int(t * FPS); return float(ENV[min(i, len(ENV) - 1)])
    return None

def tegar_talk(t):
    for k in ('b1', 'b2', 'b4'):
        v = level(t, k)
        if v is not None: return v
    return None

# ---- timeline (scene.py) ----
T = dict(klek=11.8, tok1=15.8, tok2=16.7, door=21.2, clang=(22.0, 22.25, 22.5, 22.75), scream=23.0,
         hop_down=26.8, hug=28.0, selamat=32.4, nxt=33.9, wipe=35.3)
FLOOR = 1300
ease = lambda x: x * x * (3 - 2 * x)
prog = lambda t, a, b: max(0.0, min(1.0, (t - a) / (b - a)))

# ---------------- latar (gaya seri: garis OL, warna datar) ----------------
def room6(door=0.0):
    s = '<rect width="1080" height="1920" fill="#f4d8a8"/>'
    for x in range(0, 1080, 120): s += f'<rect x="{x}" y="0" width="46" height="{FLOOR}" fill="#fff" opacity=".18"/>'
    # jendela malam + bingkai foto (seperti kamar episode 2)
    s += f'<g stroke="{OL}" stroke-width="8"><rect x="450" y="560" width="250" height="260" rx="14" fill="#34406e"/><path d="M575 560V820M450 690H700" fill="none"/></g>'
    s += C(640, 630, 34, '#fff3b0', 0)
    s += P('M444 540Q490 650 462 780L436 860V540Z', '#3d9a8b', 8) + P('M706 540Q660 650 688 780L714 860V540Z', '#3d9a8b', 8)
    # lemari
    s += P(f'M740 700H1040V{FLOOR}H740Z', '#9a6a3c', 10) + P(f'M760 720H885V{FLOOR-30}H760Z', '#b98550', 8) + P(f'M895 720H1020V{FLOOR-30}H895Z', '#b98550', 8)
    s += C(868, 1010, 12, '#ffd23f', 6) + C(912, 1010, 12, '#ffd23f', 6)
    s += P('M728 690H1052V730H728Z', '#7d5230', 9)
    # pintu
    s += P(f'M20 480H400V{FLOOR}H20Z', '#6b4326', 10)
    if door > 0:
        s += f'<rect x="38" y="500" width="344" height="{FLOOR-500}" fill="#ffe9a8" opacity="{door:.2f}"/>'
        w = 344 * (1 - .82 * door)
        s += P(f'M38 500L{38+w:.0f} 520V{FLOOR-20}L38 {FLOOR}Z', '#8a5a34', 9)
    else:
        s += P(f'M38 500H382V{FLOOR-0}H38Z', '#8a5a34', 7) + C(345, 930, 16, '#ffd23f', 7)
        s += L(f'M60 560H360M60 900H360', 6, '#6b4326')
    # lantai
    s += f'<rect x="0" y="{FLOOR}" width="1080" height="{1920-FLOOR}" fill="#c98f5e"/>' + L(f'M0 {FLOOR}H1080', 9)
    for y in (FLOOR + 105, FLOOR + 245, FLOOR + 380, FLOOR + 540): s += L(f'M0 {y}H1080', 5, '#a5703f')
    return s

SPOON = ('<g transform="translate({x} {y}) rotate({a})">'
         + P('M-9 -150H9V4H-9Z', '#b5651d', 6) + f'<ellipse cx="0" cy="-170" rx="30" ry="40" fill="#b5651d" stroke="{OL}" stroke-width="6"/></g>')

def emak_knock(x, y, t, talk, sc, knock=None):
    s = emak(x, y, t, talk, sc)
    if knock is not None:     # sendok kayu menghantam tutup panci (ikut transformasi Emak)
        a = -35 + 40 * knock
        s = s[:-4] + SPOON.format(x=70, y=-395 + 28 * knock, a=a) + '</g>'
    return s

def pot_props():             # panci rendang (sama dengan yang dibawa Emak) - dipakai Tegar saat memeluk
    s = ''
    for rx, ry in [(-70, -362), (0, -378), (68, -360), (-30, -345), (38, -346)]:
        s += P(f'M{rx-38} {ry}q8-34 40-28t36 28q-14 28-40 22t-36-22Z', '#6b341c', 6) + C(rx - 6, ry - 8, 6, '#c9822f', 0)
    s += P('M-135 -345H135L112 -215Q0 -190 -112 -215Z', '#aebcc6', 9) + L('M-120 -318H120', 8, '#e8f1f6')
    return s

def syringe():
    s = P('M-40 -60H150V60H-40Z', '#f6f3ec', 9) + P('M150 -20H250V20H150Z', '#cfd8de', 8) + L('M250 0H350', 10)
    s += P('M-40 -90H-10V90H-40Z', '#8f9ca6', 8) + L('M-110 0H-40', 14) + L('M-130 -60V60', 14)
    s += f'<rect x="0" y="-30" width="120" height="60" fill="#e2463c" stroke="{OL}" stroke-width="6"/>'
    return s

def drops_at(x, y, sc, t):
    s = ''
    for k in range(3):
        u = (t * 1.3 + k / 3) % 1
        s += drop(x + (-1) ** k * (sc * (210 + 30 * k)), y + sc * (-70 + 90 * u), 1.0 * sc * (1 - u * .5))
    return s

def slash(t, a):
    if a < t < a + .6:
        x = kf(t, [(a, 1080), (a + .17, -100), (a + .24, -100), (a + .45, -1400)])
        return f'<path d="M{x+100} 0H{x+1180}L{x+1080} 1920H{x}Z" fill="#ffd23f"/>'
    return ''

# ---------------- frame ----------------
def frame(t):
    char.TALK[0] = tegar_talk(t)
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'
    if t < 6.0:                                   # --- judul
        c = rays(t, '#3a1d4e', '#52286b', 540, 1100)
        puff = ease(prog(t, 0.6, 1.3)); br = .015 * math.sin(t * 4)
        ex = 'kedip' if 3.9 < t < 4.0 else ('bangga' if t > 4.6 else 'tenang')
        c += man(540, 1860, ex, sc=1.0 + .05 * puff + br, tilt=-3 * puff, lean=-4 * puff, shadow=False)
        s += c
        b = 1 + .09 * bump(t, .05, .45)
        s += text(540, 190, 'TUTORIAL JADI LAKI-LAKI #6', 70, '#ffd23f', sc=b) + text(540, 355, 'PURA-PURA', 152, sc=b) + text(540, 525, 'BERANI', 186, '#ff6b57', sc=b)
        if t < 3.2: s += pill(t, .4, 700, 'Laki-laki sejati tidak takut apa pun.', 44)
        else: s += pill(t, 3.2, 700, 'Setidaknya harus terlihat begitu.', 48)
    elif t < 9.6:                                 # --- langkah 1: busungkan dada
        puff = ease(prog(t, 6.1, 6.8))
        ex = 'beku' if 8.5 < t < 9.0 else 'tenang'
        c = room6()
        c += man(540 + 2 * math.sin(t * 40) * (t > 7.6), FY, ex, sc=.86 + .05 * puff, lean=-5 * puff, tilt=-3 * puff,
                 sq=(6 * abs(math.sin(t * 19)) if t > 7.6 else 0), look=8)
        if t > 8.4: c += drops_at(540, FY - .86 * 690, .86, t)
        s += c + card(t, 6.0, 'LANGKAH 1', ['Busungkan dada'])
        if 6.1 < t < 6.9: s += text(820, 900, 'HUP!', 130, '#ffd23f', sc=pop(t, 6.1, .2), ang=10)
        s += bubble(t, 'b1', 540, 560, ['Aku. Tidak.', 'Takut.'], 540, 800, 72)
    elif t < T['klek']:                           # --- langkah 2: masuk ruangan
        wx = -150 + (540 + 150) * ease(prog(t, 9.7, 11.6))
        walking = t < 11.6
        c = room6()
        c += man(wx, FY - (abs(math.sin(t * 14)) * 14 if walking else 0), 'tenang', sc=.86, look=14 if walking else 0,
                 sq=(5 * abs(math.sin(t * 20))), tilt=(2 * math.sin(t * 7)))
        s += c + card(t, 9.6, 'LANGKAH 2', ['Masuk ruangan gelap', 'sendirian'])
    elif t < T['door']:                           # --- gelap: hanya mata yang terlihat
        z = 1 + 1.4 * ease(prog(t, 12.4, 15.2))
        sc = .86; cx, cy = 540, FY
        ex = 'tenang' if t < 14.4 else ('beku' if t < 15.8 else 'panik')
        shake = (2.5 * math.sin(t * 70)) if t > 15.8 else 0
        look = 10 * math.sin(t * 3) if t < 14.4 else 0
        c = room6() + man(cx + shake, cy, ex, look=look, sc=sc, sq=(6 * abs(math.sin(t * 38)) if t > 12 else 0))
        # lubang pada kegelapan tepat di mata asli (mata dari head() asli, bukan gambar ulang)
        hy = cy + sc * (-690 + (6 * abs(math.sin(t * 38)) if t > 12 else 0))
        holes = ''
        for sgn in (-1, 1):
            hx = cx + shake + sc * 68 * sgn
            if ex == 'tenang': holes += f'<ellipse cx="{hx:.1f}" cy="{hy + sc * -8:.1f}" rx="{sc * 38.8:.1f}" ry="{sc * 34.8:.1f}" fill="#000"/>'
            else: holes += f'<circle cx="{hx:.1f}" cy="{hy + sc * -12:.1f}" r="{sc * 44.3:.1f}" fill="#000"/>'
        mask = f'<mask id="gm" maskUnits="userSpaceOnUse" x="-3000" y="-3000" width="8000" height="8000"><rect x="-3000" y="-3000" width="8000" height="8000" fill="#fff"/>{holes}</mask>'
        c += f'<defs>{mask}</defs><rect x="-3000" y="-3000" width="8000" height="8000" fill="#000" opacity=".985" mask="url(#gm)"/>'
        if t > 15.8: c += drops_at(cx + shake, hy, sc, t).replace('<g ', '<g opacity=".85" ')
        s += zoom(c, z, 540, hy - 12 * sc)
        if t < 12.7: s += text(540, 700, 'KLEK!', 190, '#ffd23f', sc=pop(t, T['klek'], .22), ang=-6)
        if 15.4 < t: s += card(t, 15.4, 'LANGKAH 3', ['Ada suara? Jangan lari'])
        if T['tok1'] < t < 18.6: s += text(330, 860, 'TOK', 230, '#ffd23f', sc=pop(t, T['tok1'], .2), ang=-8)
        if T['tok2'] < t < 18.6: s += text(740, 1130, 'TOK', 230, '#ff8a75', sc=pop(t, T['tok2'], .2), ang=7)
        s += bubble(t, 'b2', 540, 520, ['Cuma gelap kok.'], 540, 780, 72, fill='#fff')
        if 17.9 < t < 19.3: s += pill(t, 17.9, 1650, 'Tahan. Jangan menjerit.')
    else:                                         # --- Emak, panci, lemari
        dopen = ease(prog(t, 21.2, 21.7)); light = ease(prog(t, 21.3, 21.8))
        ex_ = 210 if t < 24.4 else 210 + (520 - 210) * ease(prog(t, 24.4, 25.9))
        knock = None
        for ct in T['clang']:
            if ct <= t < ct + .22: knock = math.sin((t - ct) / .22 * math.pi)
        talk_e = level(t, 'e1')
        c = room6(dopen)
        if t < T['hug'] or t >= T['selamat']: pass
        c += emak_knock(ex_, FY - 170, t, talk_e, .98, knock)
        # Tegar
        if t < T['scream']:
            c += man(540, FY, 'beku', sc=.86, sq=6 * abs(math.sin(t * 38)), look=0)
        elif t < 23.9:
            u = ease(prog(t, T['scream'], 23.9))
            x = 540 + (890 - 540) * u; y = FY + (700 - FY) * u - 160 * math.sin(u * math.pi); scl = .86 + (.5 - .86) * u
            c += man(x, y, 'panik', sc=scl, hl=(-250, -640), hr=(250, -640), shadow=False, tilt=6 * math.sin(t * 40))
        elif t < T['hop_down']:
            c += man(890, 700, 'panik' if t < 25.4 else 'beku', sc=.5, hl=(-250, -640) if t < 24.8 else (-138, -318), hr=(250, -640) if t < 24.8 else (138, -318),
                     sq=10 * abs(math.sin(t * 30)), shadow=False)
        elif t < T['hug']:
            u = ease(prog(t, 26.8, 27.9)); x = 890 + (840 - 890) * u; y = 700 + (FY - 700) * u - 130 * math.sin(u * math.pi); scl = .5 + (.86 - .5) * u
            c += man(x, y, 'berat' if u < .9 else 'tenang', sc=scl, hl=(-250, -640), hr=(250, -640), shadow=False)
        else:
            # memeluk panci Emak: tangan depan (front) melingkari panci
            p = dict(sq=0, lean=-10, tilt=-5, ex='bangga' if t > 30 else 'tenang', look=-12, thumb=False, front=(True, True),
                     hl=(-215, -560), hr=(-120, -470), bl=120, br=120)
            c += f'<g transform="translate(840 {FY}) scale(.86)">{anim.character(p)}</g>'
        if t < T['clang'][0] + .4: pass
        for i, ct in enumerate(T['clang']):
            if ct <= t < ct + .3: c += text(300 + (i % 2) * 80, 600 - (i % 2) * 70, 'TENG!', 140, '#ffd23f', sc=pop(t, ct, .15), ang=-8 + 10 * (i % 2))
        if T['scream'] <= t < 24.6: c += text(540, 500, 'AAAAAA!', 190, '#ff6b57', sc=pop(t, T['scream'], .2), ang=-4)
        dk = 1 - light
        if dk > .01: c += f'<rect width="1080" height="1920" fill="#000" opacity="{.985 * dk:.3f}"/>'
        s += c
        if 25.8 <= t < 27.7: s += bubble(t, 'e1', 360, 520, ['Katanya', 'tidak takut?'], 400, 760, 72, fill='#fff3f8', tail=.1)
        elif 28.0 <= t < 32.4: s += bubble(t, 'b4', 540, 500, ['Aku tidak takut gelap, Mak.', 'Aku takut rendangnya habis.'], 840, 740, 58)
        if t >= T['selamat']:
            if t < T['nxt']:
                b = rays(t, '#ffb067', '#ffc98a', 540, 1100)
                b += man(540, 1860, 'bangga', sc=1.0, shadow=False, tilt=-4 + 2 * math.sin(t * 7))
                for k in range(8): b += sparkle(150 + 110 * k + 20 * math.sin(t * 5 + k), 1000 + 70 * math.sin(t * 6 + k * 1.7), max(0, math.sin(t * 7 + k * 1.9)) * 1.5)
                s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">' + b + card(t, T['selamat'], 'SELAMAT!', ['Kamu lulus', 'Tutorial #6'], '#8be07a')
            else:
                b = rays(t * .5, '#3a1d4e', '#52286b', 540, 1100)
                b += man(400, 1860, 'beku', sc=1.15, shadow=False, tilt=-6, sq=3 * math.sin(t * 20))
                ph = pop(t, 34.2, .35)
                b += f'<g transform="translate(790 1220) rotate(-18) scale({ph * 1.0})">{syringe()}</g>'
                s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">' + b + card(t, T['nxt'], 'BERIKUTNYA', ['Pura-pura tidak takut', 'jarum suntik'], '#b9a6ff')
    s += slash(t, T['wipe'])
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
            sh.save(OUT + 'sheet6.png')
        else:
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', WAV,
                                   '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
                                   '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                   '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-movflags', '+faststart', OUT + 'ep6.tmp.mp4'], stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(await shot(i / FPS, type='jpeg', quality=92))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(OUT + 'ep6.tmp.mp4', OUT + 'bang-tegar-ep6-berani.mp4'); print('rendered')
        await b.close()

if __name__ == '__main__':
    asyncio.run(render([float(a) for a in sys.argv[1:]] or None))
