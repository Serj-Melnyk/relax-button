"""First Play phone screenshot with a caption, per language.
Usage: python3 -I make-first-screenshot.py <source-screenshot.png> <out-dir>"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
F = '/System/Library/Fonts/'
SERIF, SANS, SANS_IDX = F + 'NewYork.ttf', F + 'Avenir Next.ttc', 0
CYR_SANS, CYR_IDX = F + 'HelveticaNeue.ttc', 10
JA_SERIF, JA_SANS = F + 'ヒラギノ明朝 ProN.ttc', F + 'ヒラギノ角ゴシック W5.ttc'
TEXT = {
  'en': (['A fidget button', 'for restless hands'], '+ brown, pink & white noise for sleep', 'Offline  ·  No ads  ·  No account'),
  'uk': (['Фіджет-кнопка', 'для неспокійних рук'], '+ коричневий, рожевий і білий шум для сну', 'Офлайн  ·  Без реклами  ·  Без акаунта'),
  'es': (['Un botón antiestrés', 'para manos inquietas'], '+ ruido marrón, rosa y blanco para dormir', 'Sin conexión  ·  Sin anuncios  ·  Sin cuenta'),
  'fr': (['Un bouton fidget', 'pour mains agitées'], '+ bruit brun, rose et blanc pour dormir', 'Hors ligne  ·  Sans pub  ·  Sans compte'),
  'de': (['Ein Fidget-Button', 'für unruhige Hände'], '+ braunes, rosa & weißes Rauschen zum Schlafen', 'Offline  ·  Keine Werbung  ·  Kein Konto'),
  'pt': (['Um botão fidget', 'para mãos inquietas'], '+ ruído marrom, rosa e branco para dormir', 'Offline  ·  Sem anúncios  ·  Sem conta'),
  'ja': (['落ち着かない手のための', 'フィジェットボタン'], '＋ 眠りのためのブラウン・ピンク・ホワイトノイズ', 'オフライン ・ 広告なし ・ アカウント不要'),
}
def fit(path, text, size, maxw, idx=0, var=None):
    while True:
        f = ImageFont.truetype(path, size, index=idx)
        if var:
            try: f.set_variation_by_axes([size, var])
            except Exception: pass
        if ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f) <= maxw or size < 20: return f
        size -= 2
def make(lang):
    W, H = 1080, 1920
    g = Image.new('RGB', (1, H))
    for y in range(H):
        t = y / H; g.putpixel((0, y), (int(246 - 10 * t), int(240 - 12 * t), int(231 - 14 * t)))
    bg = g.resize((W, H)); d = ImageDraw.Draw(bg)
    head, sub, sub2 = TEXT[lang]
    ja, cyr = lang == 'ja', lang == 'uk'
    hs, hidx = (JA_SERIF, 2) if ja else (SERIF, 0)
    ss, sidx = (JA_SANS, 0) if ja else ((CYR_SANS, CYR_IDX) if cyr else (SANS, SANS_IDX))
    longest = max(head, key=len)
    serif = fit(hs, longest, 84 if ja else 96, 960, idx=hidx, var=None if ja else 600)
    brown, soft = (52, 33, 22), (120, 92, 72)
    y = 120
    for l in head:
        w = d.textlength(l, font=serif); d.text(((W - w) / 2, y), l, font=serif, fill=brown); y += int(serif.size * 1.23)
    y += 26
    f1 = fit(ss, sub, 44, 980, idx=sidx); w = d.textlength(sub, font=f1); d.text(((W - w) / 2, y), sub, font=f1, fill=soft); y += 62
    f2 = fit(ss, sub2, 36, 980, idx=sidx); w = d.textlength(sub2, font=f2); d.text(((W - w) / 2, y), sub2, font=f2, fill=(150, 122, 100))
    shot = Image.open(SRC).convert('RGB').crop((72, 0, 1008, 1880))
    sw = 660; sh = int(shot.height * sw / shot.width); shot = shot.resize((sw, sh), Image.LANCZOS)
    x = (W - sw) // 2; top = y + 90; r = 54
    if top + sh > H - 30:
        sh2 = H - 30 - top; shot = shot.crop((0, 0, sw, sh2)); sh = sh2
    mask = Image.new('L', (sw, sh), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw, sh], r, fill=255)
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([x, top + 24, x + sw, top + sh + 24], r, fill=(80, 50, 30, 90))
    bg = bg.convert('RGBA'); bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(36)))
    frame = Image.new('RGBA', (sw + 24, sh + 24), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle([0, 0, sw + 23, sh + 23], r + 12, fill=(255, 252, 247, 255))
    bg.alpha_composite(frame, (x - 12, top - 12)); bg.paste(shot, (x, top), mask)
    bg.convert('RGB').save(f'{OUT}/first-screenshot-{lang}.png'); print(lang, top + sh)
for lang in (sys.argv[3:] or TEXT): make(lang)
