"""Play feature graphic (1024x500) per language.
Usage: python3 -I make-feature-graphic.py <source-home-screenshot.png> <out-dir> [langs...]"""
import sys
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], sys.argv[2]
F = '/System/Library/Fonts/'
LAT = (F + 'NewYork.ttf', 0, F + 'Avenir Next.ttc', 0)
CYR = (F + 'NewYork.ttf', 0, F + 'HelveticaNeue.ttc', 10)
JA = (F + 'ヒラギノ明朝 ProN.ttc', 2, F + 'ヒラギノ角ゴシック W5.ttc', 0)
TEXT = {
  'en': ('FIDGET: ASMR & PINK NOISE', ['Press.', 'Listen.', 'Exhale.'], ['ASMR fidget button', '+ pink & brown noise'], LAT),
  'uk': ('FIDGET: ASMR І РОЖЕВИЙ ШУМ', ['Натисни.', 'Послухай.', 'Видихни.'], ['ASMR фіджет-кнопка', '+ рожевий і коричневий шум'], CYR),
  'es': ('FIDGET: ASMR Y RUIDO ROSA', ['Pulsa.', 'Escucha.', 'Respira.'], ['Botón antiestrés ASMR', '+ ruido rosa y marrón'], LAT),
  'fr': ('FIDGET : ASMR ET BRUIT ROSE', ['Appuie.', 'Écoute.', 'Respire.'], ['Bouton fidget ASMR', '+ bruit rose et brun'], LAT),
  'de': ('FIDGET: ASMR & PINK NOISE', ['Drücken.', 'Hören.', 'Durchatmen.'], ['ASMR-Fidget-Button', '+ rosa & braunes Rauschen'], LAT),
  'pt': ('FIDGET: ASMR E RUÍDO ROSA', ['Pressione.', 'Ouça.', 'Respire.'], ['Botão fidget ASMR', '+ ruído rosa e marrom'], LAT),
  'ja': ('FIDGET: ASMRとピンクノイズ', ['押す。', '聴く。', '整える。'], ['ASMRフィジェットボタン', '＋ ピンク・ブラウンノイズ'], JA),
}
def fit(path, idx, texts, size, maxw, var=None):
    m = ImageDraw.Draw(Image.new('L', (1, 1)))
    while True:
        f = ImageFont.truetype(path, size, index=idx)
        if var:
            try: f.set_variation_by_axes([size, var])
            except Exception: pass
        if all(m.textlength(t, font=f) <= maxw for t in texts) or size <= 14: return f
        size -= 1
def make(lang):
    W, H = 1024, 500
    g = Image.new('RGB', (W, 1))
    for x in range(W):
        t = x / W; g.putpixel((x, 0), (int(247 - 6 * t), int(241 - 8 * t), int(232 - 10 * t)))
    bg = g.resize((W, H))
    scene = Image.open(SRC).convert('RGB').crop((300, 270, 1008, 820))
    sw = int(scene.width * H / scene.height); scene = scene.resize((sw, H), Image.LANCZOS)
    mask = Image.new('L', (sw, H), 255); md = mask.load(); fade = 150
    # The stone ring (centre/radius in scaled scene px) stays fully opaque; the fade goes around it.
    cx, cy, r, soft = 216, 255, 192, 10
    for x in range(fade):
        a = int(255 * (x / fade) ** 1.6)
        for y in range(H):
            dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            ring = 255 if dist <= r else (0 if dist >= r + soft else int(255 * (r + soft - dist) / soft))
            md[x, y] = max(a, ring)
    bg.paste(scene, (W - sw, 0), mask)
    d = ImageDraw.Draw(bg)
    brand, head, sub, (hs, hidx, ss, sidx) = TEXT[lang]
    ja = lang == 'ja'
    small = fit(ss, sidx, [brand], 26, 330)
    serif = fit(hs, hidx, head, 66, 330, None if ja else 620)
    subf = fit(ss, sidx, sub, 25, 330)
    d.text((64, 58), brand, font=small, fill=(150, 110, 80))
    y = 98
    for l in head:
        d.text((60, y), l, font=serif, fill=(52, 33, 22)); y += int(serif.size * 1.15)
    y += 16
    for l in sub:
        d.text((64, y), l, font=subf, fill=(120, 92, 72)); y += int(subf.size * 1.36)
    bg.save(f'{OUT}/feature-graphic-{lang}.png'); print(lang, y)
for lang in (sys.argv[3:] or TEXT): make(lang)
