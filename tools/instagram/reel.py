# Render a black and gold Instagram Reel (1080x1920, 30 fps) from a JSON timeline with PIL and ffmpeg.
# Usage: python3 reel.py reel.json out.mp4
# reel.json: {"duration": 11, "els": [ {"type": "label"|"text"|"chip"|"gold", "text": "..", "y": 300,
#   "size": 96, "t0": 0.0, "t1": 3.0, "serif": true, "color": "#F4EFE6", "strike": 2.0} ] }
# text: centered, \n for line breaks. chip: dark box with border. gold: filled gold box. label: small gold caps with rule.
# strike: time in seconds when a gold strike line is drawn through the text. Keep content above y=1350 (Instagram UI).
import json, sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BG = (10, 10, 10); GOLD = (194, 160, 106); GOLD2 = (220, 194, 144); INK = (244, 239, 230); MUTED = (169, 162, 150)

def ttf(name):
    out = os.path.join(tempfile.gettempdir(), name + '.ttf')
    if not os.path.exists(out):
        t = TTFont(os.path.join(HERE, 'fonts', name + '.woff2')); t.flavor = None; t.save(out)
    return out

SERIF = ttf('cormorant-garamond-latin-500-normal'); SANS = ttf('manrope-latin-500-normal')
_cache = {}
def font(serif, size):
    k = (serif, size)
    if k not in _cache: _cache[k] = ImageFont.truetype(SERIF if serif else SANS, size)
    return _cache[k]

def hexc(c): c = c.lstrip('#'); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def draw_el(img, e, t):
    t0, t1 = e['t0'], e.get('t1', 1e9)
    if t < t0 or t > t1 + 0.35: return
    a = ease((t - t0) / 0.4) * (1 - ease((t - t1) / 0.35) if t > t1 else 1)
    if a <= 0: return
    dy = int((1 - ease((t - t0) / 0.4)) * 36)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    typ = e.get('type', 'text'); y = e['y'] + dy
    if typ == 'dot':  # gold dot falls from y0 to y within 0.7 s, small bounce
        p = max(0.0, min(1.0, (t - t0) / 0.7)); yy = e['y0'] + (e['y'] - e['y0']) * p * p
        if p >= 1: yy = e['y'] - abs(__import__('math').sin(min(1.0, (t - t0 - 0.7) / 0.35) * 3.1416)) * 40
        r = e.get('r', 34); cx = W / 2 + e.get('dx', 0)
        d.ellipse([cx - r, yy - r, cx + r, yy + r], fill=GOLD2 + (255,)); y = None
    elif typ == 'rule':  # thin horizontal line
        w = e.get('w', 520); d.line([((W - w) / 2, e['y']), ((W + w) / 2, e['y'])], fill=(80, 74, 66), width=3)
    elif typ == 'label':
        f = font(False, 30); txt = e['text'].upper()
        w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=GOLD)
        d.line([(W / 2 - 60, y + 54), (W / 2 + 60, y + 54)], fill=GOLD, width=2)
    elif typ in ('chip', 'gold'):
        f = font(False, e.get('size', 50)); txt = e['text']
        bb = d.textbbox((0, 0), txt, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pw, ph = 48, 34; bw = max(tw + 2 * pw, e.get('minw', 0)); x = (W - bw) / 2 + e.get('dx', 0)
        box = [x, y, x + bw, y + th + 2 * ph]
        if typ == 'gold':
            d.rounded_rectangle(box, 14, fill=GOLD2 + (255,)); col = (14, 12, 10)
        else:
            d.rounded_rectangle(box, 14, fill=(28, 26, 24, 255), outline=(80, 74, 66), width=3); col = INK
        d.text((x + (bw - tw) / 2 - bb[0], y + ph - bb[1]), txt, font=f, fill=col)
    else:
        f = font(e.get('serif', True), e.get('size', 96)); col = hexc(e['color']) if 'color' in e else INK
        lh = int(e.get('size', 96) * 1.15)
        for i, line in enumerate(e['text'].split('\n')):
            w = d.textlength(line, font=f); x = (W - w) / 2; ly = y + i * lh
            d.text((x, ly), line, font=f, fill=col)
            if 'strike' in e and t >= e['strike']:
                p = ease((t - e['strike']) / 0.5); my = ly + lh * 0.55
                d.line([(x - 10, my), (x - 10 + (w + 20) * p, my)], fill=GOLD, width=7)
    if a < 1:
        alpha = layer.split()[3].point(lambda v: int(v * a)); layer.putalpha(alpha)
    img.alpha_composite(layer)

def main(spec_path, out):
    spec = json.load(open(spec_path)); dur = spec.get('duration', 11)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-t', str(dur), '-shortest',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
           '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(dur * FPS)):
        t = k / FPS; img = Image.new('RGBA', (W, H), BG + (255,))
        for e in spec['els']: draw_el(img, e, t)
        p.stdin.write(img.convert('RGB').tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
