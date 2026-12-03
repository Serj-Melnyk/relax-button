import sys
from PIL import Image, ImageDraw, ImageFont
D=sys.argv[1]; W,H=1024,500
bg=Image.new('RGB',(W,H))
for x in range(W):
    t=x/W
    for y in (0,):
        pass
g=Image.new('RGB',(W,1))
for x in range(W):
    t=x/W; g.putpixel((x,0),(int(247-6*t),int(241-8*t),int(232-10*t)))
bg=g.resize((W,H))
# scene from screenshot
shot=Image.open(f'{D}/s1.png').convert('RGB')
scene=shot.crop((300,270,1008,820))  # 758x600
sh=H; sw=int(scene.width*sh/scene.height)
scene=scene.resize((sw,sh),Image.LANCZOS)
x0=W-sw
# horizontal fade mask on left part of scene
mask=Image.new('L',(sw,sh),255)
fade=150
md=mask.load()
for x in range(fade):
    a=int(255*(x/fade)**1.6)
    for y in range(sh): md[x,y]=a
bg.paste(scene,(x0,0),mask)
d=ImageDraw.Draw(bg)
serif=ImageFont.truetype('/System/Library/Fonts/NewYork.ttf',66)
try: serif.set_variation_by_axes([72,620])
except Exception: pass
small=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',26,index=0)
sub=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',25,index=0)
brown=(52,33,22); soft=(120,92,72)
d.text((64,58),'FIDGET: ASMR & PINK NOISE',font=small,fill=(150,110,80))
y=98
for l in ['Press.','Listen.','Exhale.']:
    d.text((60,y),l,font=serif,fill=brown); y+=76
y+=16
for l in ['ASMR fidget button','+ pink & brown noise']:
    d.text((64,y),l,font=sub,fill=soft); y+=34
bg.save(f'{D}/feature-graphic-2026-12.png')
print('ok')
