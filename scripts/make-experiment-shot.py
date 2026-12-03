import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=sys.argv[1]
W,H=1080,1920
bg=Image.new('RGB',(W,H),(243,236,226))
# soft vertical gradient
g=Image.new('RGB',(1,H))
for y in range(H):
    t=y/H; g.putpixel((0,y),(int(246-10*t),int(240-12*t),int(231-14*t)))
bg=g.resize((W,H))
d=ImageDraw.Draw(bg)
serif=ImageFont.truetype('/System/Library/Fonts/NewYork.ttf',96)
try: serif.set_variation_by_axes([96,600])
except Exception as e: pass
sans=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',44,index=0)
brown=(52,33,22); soft=(120,92,72)
lines=['A fidget button','for restless hands']
y=120
for l in lines:
    w=d.textlength(l,font=serif); d.text(((W-w)/2,y),l,font=serif,fill=brown); y+=118
y+=26
sub='+ brown, pink & white noise for sleep'
w=d.textlength(sub,font=sans); d.text(((W-w)/2,y),sub,font=sans,fill=soft); y+=62
sub2='Offline  ·  No ads  ·  No account'
s2=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',36,index=0)
w=d.textlength(sub2,font=s2); d.text(((W-w)/2,y),sub2,font=s2,fill=(150,122,100))
# phone screen
shot=Image.open(f'{D}/s1.png').convert('RGB').crop((72,0,1008,1880))
sw=660; sh=int(shot.height*sw/shot.width)
shot=shot.resize((sw,sh),Image.LANCZOS)
x=(W-sw)//2; top=y+90
r=54
mask=Image.new('L',(sw,sh),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,sw,sh],r,fill=255)
shadow=Image.new('RGBA',(W,H),(0,0,0,0))
ImageDraw.Draw(shadow).rounded_rectangle([x,top+24,x+sw,top+sh+24],r,fill=(80,50,30,90))
shadow=shadow.filter(ImageFilter.GaussianBlur(36))
bg=bg.convert('RGBA'); bg.alpha_composite(shadow)
frame=Image.new('RGBA',(sw+24,sh+24),(0,0,0,0))
ImageDraw.Draw(frame).rounded_rectangle([0,0,sw+23,sh+23],r+12,fill=(255,252,247,255))
bg.alpha_composite(frame,(x-12,top-12))
bg.paste(shot,(x,top),mask)
bg.convert('RGB').save(f'{D}/variant-B-01.png')
print('ok', top+sh)
