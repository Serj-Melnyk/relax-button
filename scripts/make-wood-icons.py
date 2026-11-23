"""Build the "wooden button" app icons (variant C, chosen 2026-11-23).

The wooden disc in its stone ring is cut from the day Home photo
(assets/home-backgrounds/pause-day.webp, disc centre 589,783, ring radius 258)
and placed on a warm sand gradient with a soft shadow.

Usage (from repo root):
    python3 -I scripts/make-wood-icons.py OUT_DIR          # previews only
    python3 -I scripts/make-wood-icons.py OUT_DIR apply    # overwrite app icons
"apply" writes android mipmaps (legacy, round, adaptive foreground),
release/google-play/icon-512.png, the iOS 1024 icon and site/favicon.png.
The adaptive background is android/app/src/main/res/drawable/ic_launcher_background.xml
(same gradient, edited by hand).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
APPLY = len(sys.argv) > 2 and sys.argv[2] == 'apply'
os.makedirs(OUT, exist_ok=True)

TOP = (222, 200, 170)     # #DEC8AA
BOTTOM = (196, 168, 132)  # #C4A884
CX, CY, R = 589, 783, 258
RING_FRAC = 0.80          # ring diameter / visible icon width

photo = Image.open('assets/home-backgrounds/pause-day.webp').convert('RGB')
H = R + 6
ring = photo.crop((CX - H, CY - H, CX + H, CY + H)).convert('RGBA')
n = ring.width * 4
mask = Image.new('L', (n, n), 0)
off = (H - R) * 4
ImageDraw.Draw(mask).ellipse((off, off, n - 1 - off, n - 1 - off), fill=255)
ring.putalpha(mask.resize(ring.size, Image.LANCZOS))


def button_layer(size, visible):
    """Transparent layer: ring + shadow, ring = RING_FRAC of `visible` px, centred."""
    layer = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    dia = round(visible * RING_FRAC * H / R)
    btn = ring.resize((dia, dia), Image.LANCZOS)
    o = ((size - dia) // 2, (size - dia) // 2)
    shadow = Image.new('RGBA', btn.size, (90, 62, 36, 0))
    shadow.putalpha(btn.split()[3].point(lambda v: int(v * 0.32)))
    sh = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    sh.paste(shadow, (o[0] + round(visible * 0.018), o[1] + round(visible * 0.03)), shadow)
    sh = sh.filter(ImageFilter.GaussianBlur(visible * 0.03))
    layer = Image.alpha_composite(layer, sh)
    layer.alpha_composite(btn, o)
    return layer


def gradient(size):
    g = np.linspace(0, 1, size)[:, None, None]
    arr = np.array(TOP) * (1 - g) + np.array(BOTTOM) * g
    return Image.fromarray((arr * np.ones((size, size, 3))).astype(np.uint8)).convert('RGBA')


def full(size):
    """Square icon edge to edge (Play / iOS / favicon)."""
    return Image.alpha_composite(gradient(size), button_layer(size, size))


def masked(size, shape, margin=0.08):
    """Legacy launcher icon: rounded square or circle with a transparent margin."""
    inner = round(size * (1 - 2 * margin))
    icon = full(inner)
    k = inner * 4
    m = Image.new('L', (k, k), 0)
    d = ImageDraw.Draw(m)
    if shape == 'circle':
        d.ellipse((0, 0, k - 1, k - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, k - 1, k - 1), radius=round(k * 0.22), fill=255)
    icon.putalpha(m.resize((inner, inner), Image.LANCZOS))
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(icon, ((size - inner) // 2,) * 2, icon)
    return out


res = 'android/app/src/main/res'
for dens in ('mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi'):
    legacy = Image.open(f'{res}/mipmap-{dens}/ic_launcher.png').width
    fg = Image.open(f'{res}/mipmap-{dens}/ic_launcher_foreground.png').width
    files = {
        'ic_launcher': masked(legacy, 'square'),
        'ic_launcher_round': masked(legacy, 'circle'),
        # 108dp canvas, the launcher shows the middle 72dp
        'ic_launcher_foreground': button_layer(fg, round(fg * 72 / 108)),
    }
    for name, im in files.items():
        im.save(f'{res}/mipmap-{dens}/{name}.png' if APPLY else f'{OUT}/{dens}-{name}.png')

targets = {
    'release/google-play/icon-512.png': (512, 'RGB'),
    'ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png': (1024, 'RGB'),
    'site/favicon.png': (512, 'RGBA'),
}
for path, (size, mode) in targets.items():
    im = full(size).convert(mode)
    im.save(path if APPLY else f'{OUT}/{os.path.basename(path)}')

# Preview of the adaptive icon in common launcher masks
fg = button_layer(432, 288)
adaptive = Image.alpha_composite(gradient(432), fg).crop((72, 72, 360, 360))
sheet = Image.new('RGB', (3 * 220 + 20, 240), (40, 40, 44))
for i, shape in enumerate(('circle', 'squircle', 'square')):
    k = 288 * 4
    m = Image.new('L', (k, k), 0)
    d = ImageDraw.Draw(m)
    if shape == 'circle':
        d.ellipse((0, 0, k - 1, k - 1), fill=255)
    elif shape == 'squircle':
        d.rounded_rectangle((0, 0, k - 1, k - 1), radius=round(k * 0.32), fill=255)
    else:
        d.rounded_rectangle((0, 0, k - 1, k - 1), radius=round(k * 0.08), fill=255)
    tile = adaptive.copy()
    tile.putalpha(m.resize((288, 288), Image.LANCZOS))
    tile = tile.resize((200, 200), Image.LANCZOS)
    sheet.paste(tile, (20 + i * 220, 20), tile)
sheet.save(f'{OUT}/adaptive-masks.png')
print('applied' if APPLY else 'preview', OUT)
