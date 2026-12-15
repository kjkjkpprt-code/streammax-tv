import os, re, glob, subprocess, sys
subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pillow', '-q'])
from PIL import Image, ImageDraw, ImageFont

INK = (14, 13, 12, 255)
CR = (244, 235, 221, 255)
RES = 'android/app/src/main/res'

def logo(img, w, fg, bg):
    """Desenha a marca (linhas de velocidade + play) centralizada, ocupando a largura w."""
    S = 4
    big = Image.new('RGBA', (img.width * S, img.height * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    s = w * S / 200.0
    ox = (big.width - 200 * s) / 2
    oy = (big.height - 160 * s) / 2
    P = lambda x, y: (ox + x * s, oy + y * s)
    lw = int(9 * s)
    for x1, y, x2 in [(34, 34, 88), (6, 57, 88), (26, 80, 88), (6, 103, 88), (34, 126, 88)]:
        d.line([P(x1, y), P(x2, y)], fill=fg, width=lw)
        for x in (x1, x2):
            cx, cy = P(x, y); r = lw / 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fg)
    tri = [P(100, 18), P(184, 80), P(100, 142)]
    d.polygon(tri, fill=fg)
    d.line(tri + [tri[0]], fill=fg, width=int(16 * s), joint='curve')
    for cx, cy in tri:
        r = 8 * s; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fg)
    inner = [P(114, 52), P(150, 80), P(114, 108)]
    d.polygon(inner, fill=bg)
    d.line(inner + [inner[0]], fill=bg, width=int(8 * s), joint='curve')
    for cx, cy in inner:
        r = 4 * s; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    big = big.resize(img.size, Image.LANCZOS)
    img.alpha_composite(big)

def icon(n, adaptive=False):
    img = Image.new('RGBA', (n, n), (0, 0, 0, 0) if adaptive else CR)
    logo(img, n * (0.40 if adaptive else 0.62), INK, CR)
    return img

# ---- manifesto ----
p = 'android/app/src/main/AndroidManifest.xml'
s = open(p, encoding='utf-8').read()
s = s.replace('<application',
  '<uses-feature android:name="android.software.leanback" android:required="false" />\n'
  '    <uses-feature android:name="android.hardware.touchscreen" android:required="false" />\n'
  '    <application', 1)
s = s.replace('android:allowBackup="true"',
  'android:allowBackup="true"\n        android:usesCleartextTraffic="true"\n        android:banner="@drawable/banner"', 1)
s = re.sub(r'<activity\b', '<activity android:screenOrientation="sensorLandscape"', s, 1)
s = s.replace('<category android:name="android.intent.category.LAUNCHER" />',
  '<category android:name="android.intent.category.LAUNCHER" />\n'
  '                <category android:name="android.intent.category.LEANBACK_LAUNCHER" />', 1)
open(p, 'w', encoding='utf-8').write(s)

# ---- icones ----
for dens, size in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
    d = f'{RES}/mipmap-{dens}'
    if not os.path.isdir(d): continue
    icon(size).save(f'{d}/ic_launcher.png'); icon(size).save(f'{d}/ic_launcher_round.png')
    icon(size * 108 // 48, True).save(f'{d}/ic_launcher_foreground.png')
bg = f'{RES}/values/ic_launcher_background.xml'
open(bg, 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#F4EBDD</color>\n</resources>\n')

# ---- banner da TV (320x180) ----
os.makedirs(f'{RES}/drawable', exist_ok=True)
b = Image.new('RGBA', (1280, 720), CR)
lg = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); logo(lg, 400, INK, CR)
b.alpha_composite(lg.crop((-60, 40, 1220, 760)) if False else lg, (-250, -30))
try: f = ImageFont.load_default(size=120)
except TypeError: f = ImageFont.load_default()
ImageDraw.Draw(b).text((560, 300), 'Stream Max', fill=INK, font=f)
b.resize((320, 180), Image.LANCZOS).convert('RGB').save(f'{RES}/drawable/banner.png')

# ---- tela de abertura nativa (sem logo do Capacitor) ----
sp = Image.new('RGBA', (1920, 1080), CR); logo(sp, 520, INK, CR)
sp = sp.convert('RGB')
for f_ in glob.glob(f'{RES}/drawable*/splash.png'):
    sp.save(f_)
print('android ok')
  
