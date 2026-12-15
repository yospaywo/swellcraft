set -e
cd /home/claude
S="superior-roofing"
curl -s -o /dev/null localhost:8765/ || (cd previews && nohup python3 -m http.server 8765 >/dev/null 2>&1 &) ; sleep 2
python3 gen/capture.py $S
python3 - <<'PY'
from PIL import Image; import numpy as np
for s in "superior-roofing".split():
    a=np.asarray(Image.open(f'vid/{s}-map.png').convert('RGB')).astype(int); print(s,'grey',round(float((np.abs(a-[229,228,224]).sum(2)<8).mean()),3))
PY
python3 gen/demo.py
python3 - <<'PY'
import json
from PIL import Image
B={b['slug']:b['name'] for b in json.load(open('gen/businesses.json'))}
for s in "superior-roofing".split():
    Image.open(f'vid/{s}-hero-x3.png').convert('RGB').save(f'send/{B[s]} - website preview.jpg',quality=88)
PY
cd vid
for s in $S; do
 n=$(python3 -c "import json;print({b['slug']:b['name'] for b in json.load(open('../gen/businesses.json'))}['$s'])")
 H=$(python3 -c "from PIL import Image;print(Image.open('$s-full.png').size[1])"); D=$(python3 -c "print(round(2+($H-1688)/560+1.5,2))")
 ffmpeg -y -v error -loop 1 -framerate 30 -t $D -i $s-full.png -i $s-bar.png -filter_complex "[0]crop=780:1688:0:'min(max(0,(t-2)*560),ih-1688)'[c];[c][1]overlay=0:1570,scale=720:1558,format=yuv420p" -r 30 -c:v libx264 -preset veryfast -crf 26 $s-p1.mp4
 ffmpeg -y -v error -f concat -safe 0 -i $s-demo.txt -vf "scale=720:1558,format=yuv420p" -r 30 -c:v libx264 -preset veryfast -crf 26 $s-p2.mp4
 printf "file '$s-p1.mp4'\nfile '$s-p2.mp4'\n" > $s-all.txt
 ffmpeg -y -v error -f concat -safe 0 -i $s-all.txt -c copy "../send/$n - website video.mp4"
 echo done $s
done
