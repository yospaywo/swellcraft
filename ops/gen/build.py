import re
import sys; sys.path.insert(0,"/home/claude/gen"); from icons import pick, svg
import json, os, shutil, urllib.parse, html

OUT = "/home/claude/previews"
SITE = "https://ds-previews.netlify.app"  # rename if Netlify name differs

B = json.load(open("/home/claude/gen/businesses.json"))

def wa(num, text=""):
    u = f"https://wa.me/{num}"
    return u + ("?text=" + urllib.parse.quote(text) if text else "")

TPL = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} | {area}</title>
<meta name="description" content="{tagline}">
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family={fontq}:wght@400;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{--a:{accent};--d:{dark};--l:{light};--t:#1d1d1f}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:Inter,system-ui,sans-serif;color:var(--t);background:#fff;line-height:1.6}}
h1,h2,h3{{font-family:'{font}',serif;line-height:1.15}}
a{{color:inherit}}
.bar{{background:#111;color:#fff;font-size:13px;text-align:center;padding:8px 12px}}
.bar b{{color:#ffd76a}}
nav{{display:flex;justify-content:space-between;align-items:center;padding:16px 6vw;background:#fff;position:sticky;top:0;z-index:5;border-bottom:1px solid #eee}}
.logo{{font-family:'{font}',serif;font-weight:700;font-size:20px;color:var(--d)}}
.btn{{display:inline-flex;align-items:center;gap:8px;background:var(--a);color:#fff;text-decoration:none;font-weight:600;padding:12px 20px;border-radius:999px;font-size:15px}}
.btn.ghost{{background:transparent;border:2px solid #fff}}
.hero{{background:linear-gradient(100deg,var(--d) 30%,rgba(0,0,0,.45)),var(--hbg) center/cover,var(--d);color:#fff;padding:56px 6vw 64px;display:grid;grid-template-columns:1.4fr 1fr;gap:40px;align-items:center}}
.hc{{background:#fff;color:var(--t);border-radius:20px;padding:28px}}
.hc h3{{color:var(--d);font-size:22px;margin-bottom:12px}}
.hc div{{padding:10px 0;border-bottom:1px solid #eee;font-size:15px}}
.hc div:last-child{{border:0}}
.hc span{{display:block;font-size:12px;color:#777;text-transform:uppercase;letter-spacing:.08em}}
@media(max-width:800px){{.hero{{grid-template-columns:1fr}}}}
.hero .k{{text-transform:uppercase;letter-spacing:.14em;font-size:12px;opacity:.8;margin-bottom:14px}}
.hero h1{{font-size:clamp(34px,6vw,60px);max-width:16ch;margin-bottom:18px}}
.hero p{{font-size:18px;max-width:46ch;opacity:.9;margin-bottom:28px}}
.hero .row{{display:flex;gap:12px;flex-wrap:wrap}}
.chips{{display:flex;gap:10px;flex-wrap:wrap;margin-top:34px}}
.chip{{background:rgba(255,255,255,.12);padding:6px 14px;border-radius:999px;font-size:14px}}
section{{padding:64px 6vw}}
section h2{{font-size:clamp(26px,4vw,38px);margin-bottom:8px;color:var(--d)}}
.sub{{color:#555;margin-bottom:32px;max-width:60ch}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px}}
.card{{background:var(--l);border-radius:16px;padding:24px}}
.card .i{{width:52px;height:52px;border-radius:14px;background:var(--a);color:#fff;display:grid;place-items:center;margin-bottom:14px}}
.card h3{{font-size:20px;margin-bottom:6px}}
.card p{{color:#444;font-size:15px}}
.alt{{background:var(--l)}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:28px;align-items:start}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:16px;overflow:hidden}}
td{{padding:12px 18px;border-bottom:1px solid #eee}} td:last-child{{text-align:right;font-weight:500}}
.map{{width:100%;height:300px;border:0;border-radius:16px}}
.faq details{{background:#fff;border-radius:14px;padding:16px 20px;margin-bottom:10px}}
.faq summary{{font-weight:600;cursor:pointer;min-height:28px}}
.faq p{{margin-top:8px;color:#444}}
.row2{{display:flex;gap:12px;flex-wrap:wrap;margin-top:18px}}
.btn.out{{background:#fff;color:var(--a);border:2px solid var(--a)}}
.rev{{border:2px dashed var(--a);border-radius:16px;padding:28px;text-align:center;color:#444}}
.cta{{background:var(--a);color:#fff;text-align:center}}
.cta h2{{color:#fff}} .cta p{{opacity:.9;margin:8px 0 24px}}
.cta .btn{{background:#fff;color:var(--a)}}
footer{{padding:28px 6vw;font-size:13px;color:#666;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}
.fab{{position:fixed;right:18px;bottom:18px;background:#25D366;color:#fff;width:58px;height:58px;border-radius:50%;display:grid;place-items:center;box-shadow:0 6px 18px rgba(0,0,0,.25);text-decoration:none;font-size:26px;z-index:9}}
.revlink{{display:inline-block;margin-top:18px;color:#fff;font-weight:600;text-decoration:underline;text-underline-offset:4px}}
.hw{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;counter-reset:s}}
.hw div{{background:#fff;border-radius:14px;padding:20px;font-weight:600;font-size:17px}}
.hw .si{{display:grid;place-items:center;width:52px;height:52px;border-radius:14px;background:var(--a);color:#fff;margin-bottom:12px}}
.hw small{{display:block;font-size:12px;letter-spacing:.06em;color:#888;font-weight:600;margin-bottom:4px}}
.pr td:last-child{{color:#999;font-style:italic}}
.tpill{{display:inline-flex;align-items:center;gap:8px;background:#fff;color:#222;text-decoration:none;border-radius:999px;padding:7px 14px 7px 10px;font-size:14px;font-weight:600;margin-bottom:16px;box-shadow:0 4px 14px rgba(0,0,0,.2)}} .tpill .stars{{font-size:17px;letter-spacing:1px}} .tpill small{{font-weight:500;color:#555;font-size:13px}}
.hq{{margin:22px 0 0;background:rgba(255,255,255,.12);border-left:4px solid #f5a623;border-radius:12px;padding:12px 16px;max-width:46ch;backdrop-filter:blur(4px)}} .hq blockquote{{margin:0 0 6px;font-size:16px;font-style:italic}} .hq figcaption{{font-size:13px;opacity:.85}}
.hstrip{{display:flex;gap:8px;margin-top:20px}} .hstrip a{{flex:1;max-width:92px}} .hstrip img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:12px;border:2px solid rgba(255,255,255,.7);display:block}}
@media(max-width:700px){{.hero{{padding:28px 5vw 34px;background:linear-gradient(180deg,rgba(0,0,0,.35),var(--d) 70%),var(--hbg) top/cover,var(--d)}} .hero h1{{font-size:32px;margin-bottom:12px}} .hero p{{font-size:16px;margin-bottom:18px}} .chips{{margin-top:22px}}}}
.mbar{{display:none}}
@media(max-width:700px){{.mbar{{display:grid;grid-template-columns:1fr 1fr 1fr;position:fixed;left:0;right:0;bottom:0;z-index:10;background:#fff;border-top:1px solid #ddd}}.mbar a{{text-align:center;padding:16px 0;font-weight:600;text-decoration:none;color:var(--d)}}.mbar a:nth-child(2){{background:#25D366;color:#063}}.fab{{display:none}}body{{padding-bottom:56px}}}}
.revs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin:8px 0 24px}}
.revs figure{{background:var(--l);border-radius:16px;padding:22px;margin:0}}
.revs blockquote{{margin:0 0 12px;font-size:16px;color:#333}}
.revs figcaption{{display:flex;gap:12px;align-items:center;color:var(--d)}} .revs figcaption b{{font-weight:600}} .revs figcaption span{{display:block;font-weight:400;font-size:13px;color:#777}}
.av{{font-style:normal;width:40px;height:40px;border-radius:50%;background:var(--a);color:#fff;display:grid;place-items:center;font-weight:700;flex:none}}
.rate{{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:6px 0 22px}} .rate b{{font-size:34px;color:var(--d)}} .stars{{font-size:24px;letter-spacing:2px;line-height:1}} .sb{{position:relative;display:inline-block;color:#ddd}} .sf{{position:absolute;left:0;top:0;overflow:hidden;white-space:nowrap;color:#f5a623}} .rate > span:last-child{{color:#555}}
.card.ph{{padding:0;overflow:hidden;display:flex;flex-direction:column}}
.pimg{{position:relative;height:170px;background-size:cover;background-position:center}}
.pimg.noimg{{background:var(--d);display:grid;place-items:center}} .pimg.noimg .i.big{{width:auto;height:auto;background:none;color:#fff;margin:0}}
.pimg .i{{position:absolute;left:16px;bottom:-24px;margin:0;box-shadow:0 0 0 4px var(--l)}}
.pimg.noimg .i{{position:static;box-shadow:none}}
.pb{{padding:34px 22px 22px}}
.ex{{position:absolute;right:8px;top:8px;background:rgba(0,0,0,.55);color:#fff;font-size:11px;padding:3px 8px;border-radius:999px}}
.gal{{padding-bottom:30px}}
.gg{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}}
.gg figure{{margin:0;border-radius:14px;overflow:hidden;background:var(--l)}} .gg img{{width:100%;aspect-ratio:1;object-fit:cover;display:block}} .gg figcaption{{font-size:13px;padding:8px 10px;color:#444}}
.chk{{padding-left:20px;color:#444}} .chk li{{margin:6px 0}}
.own{{background:#fffbe8;border-top:4px solid #ffd76a}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}}
.steps div{{background:#fff;border-radius:14px;padding:18px;font-size:15px;color:#444}}
.steps b{{display:block;color:#111;margin-bottom:6px;font-size:16px}}
.logo img{{height:60px;width:auto;display:block}}
@media(max-width:600px){{nav .btn{{display:none}}}}
</style></head><body>
<div class="bar">Free preview made for <b>{name}</b> by Swellcraft. Not live yet. Wording and photos can all be changed.</div>
<nav><div class="logo">{logo_html}</div><a class="btn" href="{wa}">{cta_short}</a></nav>
<header class="hero" style="--hbg:url(img/{hero_img}.jpg)"><div>
<a class="tpill" href="{greviews}"><span class="stars" aria-hidden="true">{stars}</span>{rating} <small>from {rating_count} Google reviews</small></a>
<h1>{headline}</h1>
<p>{tagline}</p>
<div class="row"><a class="btn" href="{wa}">{cta}</a><a class="btn ghost" href="tel:{tel}">Call {phone}</a></div>
<div class="hstrip">{hstrip}</div>
<figure class="hq"><blockquote>&ldquo;{hq}&rdquo;</blockquote><figcaption>{hqn} · Google review</figcaption></figure>
<div class="chips">{chips}</div></div>
<aside class="hc"><h3>Get in touch</h3><div><span>Call</span>{phone}{extra}</div><div><span>Address</span>{address}</div><div><span>Hours</span>{hours_short}</div></aside>
</header>
<section class="gal" id="work"><h2>Our work</h2><div class="gg">{gallery}</div></section>
<section><h2>{svc_title}</h2><p class="sub">{svc_sub}</p><div class="grid">{cards}</div></section>
<section class="alt"><h2>How it works</h2><div class="hw">{steps}</div></section>
<section><h2>Prices</h2><p class="sub">{prices_sub}</p><table class="pr">{prices}</table></section>
<section class="alt"><div class="two">
<div><h2>Find us</h2><p class="sub">{address}</p><iframe class="map" loading="lazy" src="https://maps.google.com/maps?q={mapq}&output=embed"></iframe><div class="row2"><a class="btn" href="{dirs}">Get directions</a></div></div>
<div><h2>Hours</h2><p class="sub">{hours_note}</p><table>{hours}</table></div>
</div></section>
<section><h2>What customers say</h2><div class="rate"><b>{rating}</b><span class="stars" aria-label="{rating} out of 5">{stars}</span><span>from {rating_count} Google reviews</span></div><div class="revs">{revs}</div>
<a class="btn" href="{greviews}">Read all our reviews on Google</a></section>
<section class="alt"><h2>Quick answers</h2><p class="sub">Can't find what you need? Send us a WhatsApp.</p><div class="faq">{faq}</div>
<div class="row2"><a class="btn" href="{wa}">Ask us on WhatsApp</a>{email_btn}</div></section>
<section class="cta"><h2>{final_h}</h2><p>{final_p}</p><a class="btn" href="{wa}">{cta}</a></section>
<section class="own"><h2>For {name}: how this works</h2><p class="sub">This section is only for you and won't be on the live site.</p>
<div class="steps"><div><b>1. Look first, free</b>You're looking at it. No cost, no obligation.</div>
<div><b>2. Live within 48 hours</b>On your own domain, with hosting and updates included.</div>
<div><b>3. R299 a month for 12 months</b>Usually R799. After 12 months it's R799 a month. No contract, cancel anytime.</div></div>
<p class="sub" style="margin-top:14px">Want more customers from Google too? Website + Google Ads management is R1,999 a month, with your ad budget paid straight to Google.</p>
<h3 style="margin:28px 0 10px">Please check these details</h3><p class="sub" style="margin-bottom:10px">I took everything on this page from your own listings. Where they disagree or I couldn't find something, tell me the right answer:</p><ul class="chk">{checks}</ul>
<h3 style="margin:28px 0 10px">Optional extra: instant price estimator</h3><p class="sub">Customers see your prices straight away and get an estimate without waiting for a quote. Send me your price list and I'll add it. I won't guess prices.</p>
<p class="sub" style="margin-top:22px">Swellcraft · WhatsApp 072 360 5873 · hello.swellcraft@gmail.com</p></section>
<footer><span>&copy; 2026 {name} · {area}</span><span>Website by Swellcraft</span></footer>
<div class="mbar"><a href="tel:{tel}">Call</a><a href="{wa}">WhatsApp</a><a href="{dirs}">Directions</a></div>
<a class="fab" href="{wa}" aria-label="WhatsApp us"><svg width="30" height="30" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg></a>
</body></html>"""


EVENTS=[('href="tel:','call'),('href="https://wa.me/','whatsapp'),('href="mailto:','email'),('href="https://www.google.com/maps/dir/','directions'),('href="https://www.google.com/maps/search/','reviews')]
STATS="https://ds-site-stats.netlify.app"
def track(page,b):
    for pre,name in EVENTS: page=page.replace(pre,f'data-track="{name}" '+pre)
    # counting only switches on for live sites (set "live": true once the site is on the client's own domain
    # and the domain is added to the stats project's sites.mjs)
    if b.get("live"): page=page.replace("</head>",f'<script defer src="{STATS}/t.js" data-site="{b["slug"]}"></script></head>',1)
    return page
os.makedirs(OUT, exist_ok=True)
for b in B:
    w = wa(b["wa"], b["wa_text"])
    cards = "".join((f'<div class="card ph"><div class="pimg" style="background-image:url(img/{b["svc_img"][t]}.jpg)">'+('<span class="ex">Example photo</span>' if b["svc_img"][t][:2] in ("s_","p_","a_") else "")+f'<span class="i">{svg(pick(t))}</span></div><div class="pb">' if t in b.get("svc_img",{}) else f'<div class="card ph"><div class="pimg noimg"><span class="i big">{svg(pick(t),56)}</span></div><div class="pb">')+f'<h3>{html.escape(t)}</h3><p>{html.escape(d)}</p></div></div>' for i,(t,d) in enumerate(b["services"]))
    hours = "".join(f"<tr><td>{d}</td><td>{h}</td></tr>" for d,h in b["hours"])
    chips = "".join(f'<span class="chip">{html.escape(c)}</span>' for c in b["chips"])
    page = TPL.format(name=html.escape(b["name"]), area=", ".join(b["address"].split(", ")[-2:]), wa=w, tel=b["tel"],
        phone=b["phone"], chips=chips, cards=cards, hours=hours, mapq=urllib.parse.quote(b["name"]+", "+b["address"]), gallery="".join(f'<figure><img src="img/{n}.jpg" alt="{html.escape(c)}" loading="lazy"><figcaption>{html.escape(c)}</figcaption></figure>' for n,c in b.get("gallery",[])), steps="".join(f"<div><span class='si'>{svg(ic,28)}</span><small>Step {n+1}</small>{html.escape(x)}</div>" for n,(x,ic) in enumerate(zip(b["steps"],b["steps_icons"]))), prices=("".join(f"<tr><td>{html.escape(t)}</td><td style='color:var(--d);font-style:normal;font-weight:600'>{html.escape(v)}</td></tr>" for t,v in b["price_rows"]) if b.get("price_rows") else "".join(f"<tr><td>{html.escape(t)}</td><td>Your price</td></tr>" for t,_ in b["services"])), prices_sub=html.escape(b.get("prices_sub","Your prices go here, so customers know what they'll pay before they even message you.")), revs="".join(f"<figure><blockquote>&ldquo;{html.escape(t)}&rdquo;</blockquote><figcaption><i class='av'>{html.escape(n[0])}</i><b>{html.escape(n)}<span>Google review</span></b></figcaption></figure>" for t,n in b["reviews"]), rating=b["rating"], rating_count=b["rating_count"], stars=f'<span class="sb">&#9733;&#9733;&#9733;&#9733;&#9733;<span class="sf" style="width:{float(b["rating"])/5*100:.0f}%">&#9733;&#9733;&#9733;&#9733;&#9733;</span></span>', dirs="https://www.google.com/maps/dir/?api=1&destination="+urllib.parse.quote(b["name"]+", "+b["address"])+"&destination_place_id="+b["place_id"], checks="".join(f"<li><b>{html.escape(f[0])}</b> (source: {html.escape(f[1])})</li>" for f in b["facts"] if f[2]=="check"), greviews="https://www.google.com/maps/search/?api=1&query="+urllib.parse.quote(b["name"]+", "+b["address"])+"&query_place_id="+b["place_id"], faq="".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q,a in b["faq"]), email_btn=(f'<a class="btn out" href="mailto:{b["email"]}">Email {b["email"]}</a>' if b.get("email") else ""),
        address=html.escape(b["address"]), extra=("<br>"+html.escape(b["extra_contact"]) if b.get("extra_contact") else ""), logo_html=(f'<img src="logo.png" alt="{html.escape(b["name"])}">' if b.get("logo") else html.escape(b["name"])), hours_short=html.escape(b["hours"][0][0]+": "+b["hours"][0][1]), hero_img=b["hero_img"], hq=html.escape(b["hero_quote"][0]), hqn=html.escape(b["hero_quote"][1]), hstrip="".join(f'<a href="#work"><img src="img/{n}.jpg" alt="{html.escape(c)}"></a>' for n,c in b["gallery"][:4]), font=b["font"], fontq=b["font"].replace(" ","+"),
        **{k:b[k] for k in ["accent","dark","light","kicker","headline","tagline","cta","cta_short","svc_title","svc_sub","hours_note","final_h","final_p"]})
    if not b.get("gallery"):
        page=re.sub(r'<section class="gal" id="work">.*?</section>','',page,flags=re.S)
        page=page.replace('<div class="hstrip"></div>','')
    d = os.path.join(OUT, b["slug"]); os.makedirs(d, exist_ok=True)
    open(os.path.join(d,"index.html"),"w").write(track(page,b))
    if b.get("logo"): shutil.copy("/home/claude/gen/assets/"+b["logo"], os.path.join(d,"logo.png"))

# simple index (not linked anywhere)
open(os.path.join(OUT,"index.html"),"w").write("<!DOCTYPE html><title>Previews</title><meta name=robots content=noindex><p>Nothing here.</p>")
print("built", [b["slug"] for b in B])
