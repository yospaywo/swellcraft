# Email-friendly animated GIF: a short slideshow of phone screens (static slides compress far better than scrolling)
import json, sys
from PIL import Image
OFF=json.load(open('/tmp/offsets.json'))
NAMES=dict(__import__('json').load(open('/tmp/gifnames.json')),**{'ag-products-wholesalers':'AG Products Wholesalers','eleanors-cut-inn':'Eleanors Cut Inn','go-glam-hair':'Go Glam Hair','buys-plumbers':'Buys Plumbers','euroworx':'Euroworx','images-1':'Images 1'})
W,H=360,780
for s in (sys.argv[1:] or OFF):
    full=Image.open(f'/home/claude/vid/{s}-full.png').convert('RGB'); bar=Image.open(f'/home/claude/vid/{s}-bar.png').convert('RGB')
    def slide(y):
        y=max(0,min(y,full.height-1688)); im=full.crop((0,y,780,y+1688)); im.paste(bar,(0,1688-bar.height)); return im
    o=OFF[s]
    seq=[(slide(0),3500),(slide(o['work']),2200),(slide(o['svc']),2200),(slide(o['rev']),2800),(slide(o['find']),2200),
         (Image.open(f'/home/claude/vid/{s}-demo1.png').convert('RGB'),3500)]
    frames=[im.resize((W,H),Image.LANCZOS).quantize(colors=160,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG) for im,_ in seq]
    out=f'/home/claude/send/{NAMES[s]} - website preview.gif'
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=[d for _,d in seq],loop=0,optimize=True)
    import os; print(s, round(os.path.getsize(out)/1e6,2),'MB')
