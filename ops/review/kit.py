import qrcode, cairocffi as cairo, io, math, sys
from PIL import Image
NAME=sys.argv[1]; PID=sys.argv[2]; ACC=tuple(float(x) for x in sys.argv[3].split(",")) if len(sys.argv)>3 else (0.05,0.38,0.75)
URL=f"https://search.google.com/local/writereview?placeid={PID}"
q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=20,border=2); q.add_data(URL); q.make()
qimg=q.make_image(fill_color="black",back_color="white").convert('RGB'); qimg.save('qr.png')
def star(c,x,y,r,col):
    c.save(); c.translate(x,y); c.move_to(0,-r)
    for i in range(1,10):
        a=i*math.pi/5; rr=r if i%2==0 else r*0.45; c.line_to(rr*math.sin(a),-rr*math.cos(a))
    c.close_path(); c.set_source_rgb(*col); c.fill(); c.restore()
def text(c,t,size,y,W,bold=True,col=(0.1,0.1,0.12)):
    c.select_font_face("Poppins",0,1 if bold else 0); c.set_font_size(size); c.set_source_rgb(*col)
    xb,yb,w,h,_,_=c.text_extents(t)
    while w>W-90 and size>20:
        size-=2; c.set_font_size(size); xb,yb,w,h,_,_=c.text_extents(t)
    c.move_to((W-w)/2-xb,y); c.show_text(t)
def paste_qr(c,x,y,s):
    im=Image.open('qr.png').resize((s,s),Image.NEAREST); b=io.BytesIO(); im.save(b,'PNG'); b.seek(0)
    surf=cairo.ImageSurface.create_from_png(b); c.set_source_surface(surf,x,y); c.paint()
# A6 card 1240x1748 (300 dpi)
W,H=1240,1748; sf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(sf)
c.set_source_rgb(1,1,1); c.paint(); c.set_source_rgb(*ACC); c.rectangle(0,0,W,300); c.fill()
text(c,NAME,92,180,W,col=(1,1,1))
text(c,"Happy with our work?",86,470,W)
text(c,"Please leave us a Google review",52,560,W,False,(0.3,0.3,0.35))
for i in range(5): star(c,W/2-240+i*120,680,48,(0.98,0.74,0.05))
paste_qr(c,(W-760)//2,780,760)
text(c,"Scan with your phone camera",50,1620,W,False,(0.3,0.3,0.35))
text(c,"It takes 30 seconds. Thank you!",50,1690,W,False,(0.3,0.3,0.35))
sf.write_to_png(f'{NAME} - review card A6.png')
# round sticker 1000x1000
S=1000; sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S); c=cairo.Context(sf)
c.arc(S/2,S/2,S/2,0,2*math.pi); c.set_source_rgb(*ACC); c.fill(); c.arc(S/2,S/2,S/2-40,0,2*math.pi); c.set_source_rgb(1,1,1); c.fill()
text(c,"Rate us on Google",64,190,S,col=ACC)
for i in range(5): star(c,S/2-160+i*80,250,30,(0.98,0.74,0.05))
paste_qr(c,(S-520)//2,300,520)
text(c,NAME,56,900,S)
sf.write_to_png(f'{NAME} - review sticker.png')
print(URL)
