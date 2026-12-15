#!/bin/bash
# usage: dl.sh slug path1 path2 ...
s=$1; shift; mkdir -p /home/claude/photos/$s; cd /home/claude/photos/$s; i=0
for u in "$@"; do i=$((i+1)); curl -s -o $i.jpg "https://lh3.googleusercontent.com/$u=w1200"; done
python3 - "$s" <<'P'
import sys,glob
from PIL import Image,ImageDraw
fs=sorted(glob.glob('*.jpg'),key=lambda f:int(f[:-4]));W=Image.new('RGB',(200*len(fs),290),'white');d=ImageDraw.Draw(W)
for k,f in enumerate(fs):
  try: im=Image.open(f);im.thumbnail((190,260));W.paste(im,(k*200,0));d.text((k*200+5,270),f+' %dx%d'%Image.open(f).size,fill='black')
  except Exception as e: d.text((k*200+5,100),f+' bad',fill='red')
W.save('/tmp/'+sys.argv[1]+'.jpg')
P
