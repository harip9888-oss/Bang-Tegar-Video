"""Bang Tegar #8 - Pura-Pura Bisa Main Gitar.
Karakter, wajah, bubble, card: fungsi ASLI dari Bang-Tegar-Studio (branch cadangan), diambil apa adanya
lewat ast (tanpa disalin ulang / diubah). Koreografi dan timeline dari scene.py terlampir."""
import ast, math, sys, io, os, asyncio, subprocess
import numpy as np, soundfile as sf
SRC = '/home/claude/laki/src'          # symlink -> bang-tegar-studio/src
sys.path.insert(0, SRC)
import char, anim
from char import *
from anim import ss, kf, pop, bump, FY, K, text, sparkle, HTML

FPS = 30; DUR = 32.5; N = int(round(DUR * FPS))
WAV = '/home/claude/work/mix8.wav'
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
AT = dict(t1=6.0,r1=12.6,r2=16.0,r3=25.4,t2=27.2)
D = dict(t1=1.11,r1=1.03,r2=.68,r3=1.54,t2=2.01)
NS.update(AT=AT, D=D)
exec(grab(f'{SRC}/anim2.py', ['on', 'bubble', 'card', 'rays', 'zoom']), NS)
exec(grab(f'{SRC}/anim3.py', ['SHADOW', 'man', 'emak', 'pill']), NS)
bubble, card, rays, zoom, man, emak, pill = (NS[k] for k in ('bubble', 'card', 'rays', 'zoom', 'man', 'emak', 'pill'))

# ---- stem suara per karakter untuk sinkron mulut ----
_st = np.load('/home/claude/work/stems8.npz'); _h = 48000 // FPS
def _env(a):
    r = np.array([np.sqrt(np.mean(a[i:i + _h] ** 2)) for i in range(0, len(a) - _h, _h)])
    p = max(np.percentile(r[r > 0.004], 92) if (r > 0.004).any() else 1, 1e-3)
    return np.clip((r - 0.01) / (p - 0.01), 0, 1)
ENV = {k: _env(_st[k]) for k in 'ntr'}
def lvl(who, t):
    i = int(t * FPS)
    if i >= len(ENV[who]): return None
    v = float(ENV[who][i]); return v if v > .05 else None

ease = lambda x: x * x * (3 - 2 * x)
prog = lambda t, a, b: max(0.0, min(1.0, (t - a) / (b - a)))
FLOOR = 1500
RADIO_ON, RADIO_OFF = 10.0, 23.0

def recolor(s, m):
    for a, b in m.items(): s = s.replace(a, b)
    return s

# ---------- tokoh ----------
GX, GS = 640, .8                      # posisi dan skala Tegar (duduk)
def gl_pts(t):
    """titik tangan (koordinat lokal Tegar): tangan kiri di leher gitar, kanan memetik"""
    fing = 10.0 <= t < RADIO_OFF + 2.0
    u = -250 + (95 * math.sin(t * 7.3) + 45 * math.sin(t * 13.1) if fing else 0)
    ang = math.radians(18)
    hl = (60 + u * math.cos(ang), -390 + u * math.sin(ang))
    strum = 6.0 <= t < 25.0
    amp = 44 if t >= 16.7 else 30
    dy = amp * math.sin(t * (16 if t >= 16.7 else 12)) if strum else 0
    hr = (78, -372 + dy)
    return hl, hr

def guitar_svg(t):
    s = '<g transform="translate(60 -390) rotate(18)">'
    s += P('M-210 -8Q-190 -64 -110 -60Q-60 -58 -30 -92Q40 -128 130 -112Q200 -96 200 0Q200 96 130 112Q40 128 -30 92Q-60 58 -110 60Q-190 64 -210 8Z', '#d9923a', 10)
    s += P('M-540 -20H-190V20H-540Z', '#7a4a22', 9) + P('M-612 -30H-540V30H-612Z', '#3a2418', 9)
    for fx in (-480, -420, -365, -315, -270): s += L(f'M{fx} -20V20', 5, '#e8d9b0')
    for yy in (-12, -4, 4, 12): s += L(f'M-600 {yy}H150', 2.5, '#f3ecd6')
    s += C(40, 0, 44, '#3a2418', 8) + P('M96 -34H122V34H96Z', '#3a2418', 6)
    for k in range(3): s += C(-590 + 20 * k, -42 + 0, 8, '#e8d9b0', 3) if False else ''
    return s + '</g>'

def hands_on_top(t):
    hl, hr = gl_pts(t)
    s = ''
    for h, sg in ((hl, -1), (hr, 1)):
        s += C(h[0], h[1], 36, SKIN) + L(f'M{h[0] + (-14 if sg > 0 else 14)} {h[1] - 14}q{10 if sg > 0 else -10} 12 0 28', 5)
    return s

def glasses_svg(t, sq, tilt):
    g = ''
    for x in (-68, 68): g += P(f'M{x-50} -40H{x+50}V8Q{x+50} 32 {x} 32Q{x-50} 32 {x-50} 8Z', '#1b1b2b', 8)
    g += L('M-18 -22H18', 8) + L('M-118 -30L-168 -40M118 -30L168 -40', 8)
    g += L('M-92 -26L-60 -26M44 -26L76 -26', 5, '#7aa6ff')
    return f'<g transform="translate(0 {sq}) translate(0 -690) rotate({tilt} 0 160)"><g transform="translate(0 -8)">{g}</g></g>'

def tegar8(t):
    char.TALK[0] = lvl('t', t)
    if t < 9.0: ex = 'tenang'
    elif t < 16.7: ex = 'kedip'
    elif t < RADIO_OFF: ex = 'bangga'
    elif t < 25.0: ex = 'kedip'
    elif t < 27.0: ex = 'beku'
    elif t < 29.4: ex = 'berat'
    else: ex = 'tenang'
    tilt = 13 * math.sin(t * 6.4) if 16.7 <= t < RADIO_OFF else (4 * math.sin(t * 4) if 9.0 <= t < 16.7 else 0)
    if 25.0 <= t < 29.4: tilt = -4
    sq = 4 * abs(math.sin(t * 6.4)) if 16.7 <= t < RADIO_OFF else 0
    hl, hr = gl_pts(t)
    s = man(GX, FLOOR, ex, sc=GS, sq=sq, tilt=tilt, look=(-8 if t >= 25.0 else 8), hl=hl, hr=hr, bl=60, br=70)
    # gitar dan tangan di atas badan
    s += f'<g transform="translate({GX} {FLOOR}) scale({GS})">' + guitar_svg(t) + hands_on_top(t)
    if 5.4 <= t < 24.9: s += glasses_svg(t, sq, tilt)
    s += '</g>'
    if t >= 24.9 and t < 25.9:
        u = (t - 24.9) / .9
        s += f'<g transform="translate({GX - 8 - 90 * u:.0f} {FLOOR - GS * 700 + 1050 * u * u:.0f}) rotate({150 * u:.0f}) scale({GS})">' + glasses_svg(t, 0, 0).replace('translate(0 0) translate(0 -690) rotate(0 0 160)', 'translate(0 0)') + '</g>'
    if 25.0 <= t < 29.4:
        for i in range(3):
            u = (t * 1.3 + i / 3) % 1
            s += drop(GX + (-1) ** i * (GS * (190 + 26 * i)), FLOOR - GS * 700 + GS * (-80 + 100 * u), 1.0 * GS * (1 - u * .5))
    return s

def pakrt_x(t):
    if t < 11.3: return 1330
    if t < 12.4: return 1330 + (935 - 1330) * ease(prog(t, 11.3, 12.4))
    if t < 19.5: return 935
    if t < 22.5: return 935 + (340 - 935) * ease(prog(t, 19.5, 22.5))
    return 340
def pakrt_walking(t): return 11.3 <= t < 12.4 or 19.5 <= t < 22.5

PAK = {SHIRT: '#8a7f5e', PANT: '#2f4a38', SKIN: '#c98a5e', SHADE: '#a96f48', HAIR: '#3b3b3b'}
def pakrt(t, sc=.88):
    x = pakrt_x(t)
    if x > 1250: return '', None
    char.TALK[0] = lvl('r', t)
    walking = pakrt_walking(t)
    if 12.4 <= t < 15.0 or 16.0 <= t < 19.0: ex = 'bangga'
    elif t >= 25.0 and t < 26.0: ex = 'beku'
    else: ex = 'tenang'
    reach = prog(t, 22.2, 22.9) * (1 - prog(t, 23.3, 23.9))
    hl = (-138 + (-230 - -138) * reach, -318 + (-400 - -318) * reach)
    flash = t < 25.0
    hr = (150, -430) if flash else (138, -318)
    bob = abs(math.sin(t * 9)) * 12 if walking else 0
    s = recolor(man(x, FLOOR - bob, ex, sc=sc, look=(-8 if t > 19.5 else 6), hl=hl, hr=hr, bl=60, br=60, tilt=(2 * math.sin(t * 7) if walking else 0)), PAK)
    # peci + kumis (koordinat kepala Pak RT)
    hx, hy = x, FLOOR - bob
    acc = '<g transform="translate(0 -690)">' + P('M-165 -100L-148 -270Q0 -300 148 -270L165 -100Q0 -128 -165 -100Z', '#141414', 9) + P('M-50 84Q-25 64 0 80Q25 64 50 84Q25 100 0 90Q-25 100 -50 84Z', '#2a1a16', 6) + '</g>'
    # senter di tangan kanan + sinar
    fx_, fy_ = hx + sc * 150, hy + sc * -430
    beam = ''
    if flash:
        tx, ty = (GX + 10, FLOOR - 560) if t < 19.5 else ((GX + 10, FLOOR - 560) if t < 22.0 else (190, FLOOR - 380))
        tgt_x, tgt_y = (110, FLOOR - 330) if 22.0 <= t < 25.0 else (GX + 30, FLOOR - 560)
        beam = f'<path d="M{fx_ - 20:.0f} {fy_:.0f}L{tgt_x - 120:.0f} {tgt_y - 120:.0f}L{tgt_x + 120:.0f} {tgt_y + 150:.0f}Z" fill="#fff7b0" opacity=".16"/>'
    lamp = ''
    if flash: lamp = f'<g transform="translate({fx_:.0f} {fy_:.0f}) rotate(-70)">' + P('M-26 -22H26V22H-26Z', '#4a4a55', 7) + P('M26 -30H52V30H26Z', '#ffe36b', 7) + '</g>'
    body_ = s[:-4] + f'<g transform="translate({x} {FLOOR - bob}) scale({sc})">{acc}</g></g>' if False else s
    return beam, body_ + f'<g transform="translate({x} {FLOOR - bob}) scale({sc})">{acc}</g>' + lamp

def hand_flashlight_fix(): return ''

# ---------- latar pos ronda ----------
def note_sym(x, y, s=1, col='#ffe36b'):
    return f'<g transform="translate({x} {y}) scale({s})">' + C(0, 0, 14, col, 5) + L('M14 0V-52Q34 -44 40 -30', 6) + '</g>'

def radio_svg(t):
    on = RADIO_ON <= t < RADIO_OFF
    s = L('M80 1122L38 1040', 7) + C(38, 1040, 8, '#d63447', 4)
    s += P('M50 1242V1137Q50 1122 65 1122H175Q190 1122 190 1137V1242Z', '#8a5a34', 9)
    s += C(92, 1186, 30, '#f1dfae', 6) + L('M76 1186H108M92 1170V1202', 3, '#8a5a34') + P('M132 1142H176V1166H132Z', '#222', 5)
    s += C(150, 1216, 9, '#ffe36b' if on else '#555', 4) + C(174, 1216, 9, '#d63447', 4)
    if on:
        for i in range(3):
            u = (t * .9 + i / 3) % 1
            s += f'<g opacity="{(1 - u) * .95:.2f}">' + note_sym(130 + 50 * math.sin(u * 5 + i) + 40 * u, 1090 - 330 * u, .9, '#ffe36b') + '</g>'
    return s

def lamp8(t):
    flick = .85 + .1 * math.sin(t * 17) * .3
    return L('M980 540V640', 7) + P('M955 640H1005L995 675H965Z', '#6b4a2e', 7) + C(980, 700, 32, '#ffe36b', 7) + f'<circle cx="980" cy="700" r="520" fill="url(#glow)" opacity="{flick:.2f}"/>'

def bg8(t):
    s = '<defs><radialGradient id="glow"><stop offset="0" stop-color="#ffe9a6" stop-opacity=".55"/><stop offset="1" stop-color="#ffe9a6" stop-opacity="0"/></radialGradient></defs>'
    s += '<rect width="1080" height="1920" fill="#0f1a3a"/><rect y="700" width="1080" height="1220" fill="#1c2a55"/>'
    rng = np.random.default_rng(3)
    for k in range(34):
        x, y = rng.uniform(0, 1080), rng.uniform(40, 520); tw = .5 + .5 * math.sin(t * 2 + k)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{2 + 2 * (k % 3 == 0)}" fill="#fff" opacity="{.4 + .5 * tw:.2f}"/>'
    s += C(880, 150, 70, '#fff3c4', 0) + C(905, 135, 62, '#0f1a3a', 0)
    s += f'<rect x="0" y="{FLOOR-90}" width="1080" height="{1920-FLOOR+90}" fill="#2d4a3a"/>' + L(f'M0 {FLOOR-90}H1080', 9)
    for yy in (FLOOR + 40, FLOOR + 210, FLOOR + 400): s += L(f'M0 {yy}H1080', 5, '#244034')
    s += P(f'M0 540H1080V{FLOOR-90}H0Z', '#5b3d27', 0) + L('M0 540H1080', 9)
    for xx in range(-400, 1500, 90): s += L(f'M{xx} 540L{xx+420} {FLOOR-90}', 4, '#4a3020')
    for xx in range(-400, 1500, 90): s += L(f'M{xx+420} 540L{xx} {FLOOR-90}', 4, '#4a3020')
    s += P('M-20 560L90 300H990L1100 560Z', '#4a2f22', 10)
    for k in range(1, 6): s += L(f'M{90 - 22 * k + 18 * k} {300 + 52 * k}H{990 + 22 * k - 18 * k}', 5, '#2f1c14')
    s += P('M0 300V1500H44V300Z', '#3d2616', 9) + P('M1036 300V1500H1080V300Z', '#3d2616', 9)
    s += radio_svg(t)
    s += P(f'M215 540H285V{FLOOR-90}H215Z', '#3d2616', 9)                  # tiang menutupi radio
    s += lamp8(t)
    s += sticky(t, 5.0, 635, 'LANGKAH 1', ['Pegang', 'seperti pro'], -3)
    s += sticky(t, 9.0, 775, 'LANGKAH 2', ['Pejamkan mata,', 'biar menghayati'], 2)
    s += sticky(t, 15.0, 915, 'LANGKAH 3', ['Jangan berhenti', 'kalau diminta'], -2)
    return s

def bench_front():
    s = P(f'M40 {FLOOR-258}H830V{FLOOR-205}H40Z', '#b78b52', 10) + P(f'M40 {FLOOR-205}H830V{FLOOR-60}H40Z', '#9a6f3c', 10)
    for xx in range(120, 830, 120): s += L(f'M{xx} {FLOOR-205}V{FLOOR-60}', 6, '#7a5328')
    return s

def burst8(x, y, t, a, txt, col='#ff6b57', size=110, ang=-8):
    if not (a <= t < a + .6): return ''
    p = pop(t, a, .15); s = ''
    for k in range(10):
        d = k * math.tau / 10; r = 40 + 130 * ease(prog(t, a, a + .3))
        s += L(f'M{x + r * .7 * math.cos(d):.0f} {y + r * .7 * math.sin(d):.0f}L{x + r * math.cos(d):.0f} {y + r * math.sin(d):.0f}', 12, '#fff')
    return s + text(x, y - 150, txt, size, col, sc=p, ang=ang)

def sticky(t, a, y, head, lines, tilt):
    p = pop(t, a, .3)
    if p <= 0: return ''
    s = f'<g transform="translate(190 {y}) rotate({tilt}) scale({p})">' + P('M-160 -60H160V60H-160Z', '#ffe36b', 8) + C(0, -60, 12, '#d63447', 5)
    s += f'<text y="-20" font-family="F" font-size="26" fill="#d63447" text-anchor="middle">{head}</text>'
    for i, l in enumerate(lines): s += f'<text y="{16 + 36 * i}" font-family="F" font-size="30" fill="{OL}" text-anchor="middle">{l}</text>'
    return s + '</g>'

def frame(t):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'
    c = bg8(t) + tegar8(t) + bench_front()
    beam, pk = pakrt(t)
    c += beam + pk if pk else ''
    c += burst8(120, 1130, t, RADIO_OFF, 'KLIK!', '#ffd23f', 100)
    # kamera
    z, fx, fy = 1.0, 540, 960
    if t < 5.2: z = 1.5 - .5 * ease(prog(t, 3.8, 5.2)); fx, fy = 560, 1080
    elif 23.2 <= t < 26.2: z = 1 + .2 * ease(prog(t, 23.2, 24.2)) * (1 - ease(prog(t, 25.2, 26.2))); fx, fy = 450, 1100
    elif t >= 29.4: z = 1 + .12 * ease(prog(t, 29.4, 31))
    s += zoom(c, z, fx, fy)
    # judul hook
    if t < 5.0:
        pp = 1 - ease(prog(t, 4.5, 5.0))
        s += f'<g opacity="{pp:.2f}">' + text(540, 215, 'TUTORIAL JADI LAKI-LAKI #8', 58, '#ffd23f', sc=1 + .08 * bump(t, .05, .45)) + text(540, 400, 'PURA-PURA BISA', 82, sc=1 + .07 * bump(t, .05, .45)) + text(540, 560, 'MAIN GITAR', 150, '#ff6b57', sc=1 + .07 * bump(t, .15, .45)) + '</g>'
        s += pill(t, .4, 1750, 'Laki-laki sejati bisa main gitar.', 46) if t < 2.6 else pill(t, 2.6, 1750, 'Kalau tidak bisa, pura-pura saja.', 46)
    # dialog
    s += bubble(t, 't1', 700, 560, ['Ini lagu', 'ciptaanku.'], GX + 20, 880, 64)
    s += bubble(t, 'r1', 700, 540, ['Wah, Tegar', 'jago juga.'], 880, 860, 62, fill='#e6f3e0')
    s += bubble(t, 'r2', 740, 540, ['Lagi, Gar!'], 890, 860, 70, fill='#e6f3e0')
    s += bubble(t, 'r3', 640, 520, ['Itu radionya', 'Pak Rudi, Gar.'], 400, 1120, 62, fill='#e6f3e0')
    s += bubble(t, 't2', 600, 520, ['Ini... aransemen', 'sunyi, Pak.'], GX + 30, 880, 60)
    if 23.4 <= t < 25.0: s += pill(t, 23.4, 1560, '(hening)', 48)
    if t >= 29.5: s += pill(t, 29.5, 1650, 'Kalau musiknya berhenti,', 44) + (pill(t, 30.4, 1790, 'bohongnya kedengaran.', 44) if t >= 30.4 else '')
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
            sh.save(OUT + 'sheet8.png')
        else:
            ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', WAV,
                                   '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
                                   '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                   '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-movflags', '+faststart', OUT + 'ep8.tmp.mp4'], stdin=subprocess.PIPE)
            for i in range(N): ff.stdin.write(await shot(i / FPS, type='jpeg', quality=92))
            ff.stdin.close(); assert ff.wait() == 0; os.replace(OUT + 'ep8.tmp.mp4', OUT + 'bang-tegar-ep8-gitar.mp4'); print('rendered')
        await b.close()

if __name__ == '__main__':
    asyncio.run(render([float(a) for a in sys.argv[1:]] or None))
