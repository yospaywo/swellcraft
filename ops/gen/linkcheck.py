import re, json, glob, urllib.parse, subprocess
B={b["slug"]:b for b in json.load(open("gen/businesses.json"))}
bad=0
for slug,b in B.items():
    h=open(f"previews/{slug}/index.html").read()
    links=sorted(set(re.findall(r'href="([^"]+)"',h)))
    print("==",slug)
    for l in links:
        l=l.replace("&amp;","&")
        if l.startswith("https://fonts"): continue
        ok=True; note=""
        if l.startswith("tel:"):
            ok = l=="tel:"+b["tel"]; note=l
        elif "wa.me/" in l:
            num=l.split("wa.me/")[1].split("?")[0]; ok = num==b["wa"] and num.startswith("27") and len(num)==11
            note=f"WhatsApp {num} msg='{urllib.parse.unquote(l.split('text=')[1]) if 'text=' in l else ''}'"
        elif l.startswith("mailto:"):
            ok = l=="mailto:"+b.get("email",""); note=l
        elif "google.com/maps/dir" in l:
            ok = b["place_id"] in l; note="Directions to "+b["place_id"]
        elif "google.com/maps/search" in l:
            ok = b["place_id"] in l; note="Google listing "+b["place_id"]
        elif l=="logo.png" or l.endswith(".png"): note="file"
        elif l=="#work" and 'id="work"' in h: note="jumps to Our work photos"
        else: note="OTHER"; ok=False
        if not ok: bad+=1
        print(("  OK  " if ok else "  !!  ")+note)
print("problems:",bad)
