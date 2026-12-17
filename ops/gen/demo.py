import json, textwrap
from PIL import Image, ImageDraw, ImageFont
B=json.load(open('gen/businesses.json'))
FB=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",50)
FR=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",38)
W,H=780,1688
def caption(im,title,body,y=760):
    im=im.convert("RGBA"); ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    lines=textwrap.wrap(body,27); h=110+len(lines)*52
    d.rounded_rectangle((40,y,W-40,y+h),34,fill=(17,17,17,232))
    d.text((80,y+36),title,font=FB,fill=(255,215,106))
    for i,l in enumerate(lines): d.text((80,y+110+i*52-10),l,font=FR,fill=(255,255,255))
    return Image.alpha_composite(im,ov)
def ring(im,cx):
    im=im.convert("RGBA"); ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    cy=H-56
    for r,a in [(92,90),(80,200)]: d.ellipse((cx-r*1.35,cy-r*0.75,cx+r*1.35,cy+r*0.75),outline=(255,60,60,a),width=10)
    return Image.alpha_composite(im,ov)
import sys
if sys.argv[1:]: B=[b for b in B if b['slug'] in sys.argv[1:]]
for b in B:
    s=b['slug']; hero=Image.open(f"vid/{s}-hero.png").convert("RGBA")
    f=[]
    f.append((caption(ring(hero,130),"Tap Call",f"Phones {b['name']} on {b['phone']} straight away."),3.2))
    f.append((caption(ring(hero,390),"Tap WhatsApp",f"Opens a WhatsApp chat with {b['name']}, with the message already typed: “{b['wa_text']}”"),4.2))
    f.append((caption(ring(hero,650),"Tap Directions","Opens Google Maps with a route from wherever the customer is."),2.6))
    import os
    if os.path.exists(f"vid/{s}-dir.png"):
        dr=Image.open(f"vid/{s}-dir.png").convert("RGBA")
        f.append((caption(dr,"Google Maps route",f"Example: from Cape Road to {b['name']}.",y=1180),3.6))
    lst=[]
    for i,(im,d) in enumerate(f):
        p=f"vid/{s}-demo{i}.png"; im.convert("RGB").save(p); lst.append(f"file '{s}-demo{i}.png'\nduration {d}")
    lst.append(f"file '{s}-demo{len(f)-1}.png'")
    open(f"vid/{s}-demo.txt","w").write("\n".join(lst)+"\n")
print("demo frames ok")
