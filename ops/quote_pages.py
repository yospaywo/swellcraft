"""Builds the homeowner quote pages: public/<slug>/index.html.
Each page's form posts the request to /api/lead (Worker + D1); WhatsApp is the fallback."""
import html, json, pathlib

WA = "27723605873"
ROOT = pathlib.Path(__file__).resolve().parent.parent / "public"

PAGES = {
    "solar": dict(
        trade="solar installer", title="Solar quotes", h1="Get a solar quote from one vetted local installer",
        lead="Tell us about your home and your electricity bill. We check a few details on WhatsApp and book you a free site visit and quote with one local solar installer. Your details go to one company only, so no flood of sales calls.",
        need_label="What do you need?",
        needs=["Solar panels with battery backup", "Battery or inverter backup only", "Add panels to an existing system", "Not sure yet"],
        extra=("Monthly electricity bill", ["Under R1,500", "R1,500 to R3,000", "R3,000 to R5,000", "Over R5,000"]),
        guide=["Usually a 3 to 6 kW system with a battery, often from about R65,000 to R100,000 installed.",
               "Usually a 5 to 6 kW hybrid system with a battery, often about R95,000 to R120,000 installed.",
               "Usually an 8 to 10 kW system with a bigger battery, often about R125,000 to R175,000 installed.",
               "Usually a 10 kW or larger system, often from about R185,000 installed."],
        guide_note="Rough guide from South African installers' published 2026 home prices, including VAT. Your installer gives you the exact quote after checking your roof and usage. Many offer finance.",
        accent="#f5a400", art="sun",
        note="Free, no obligation. By sending, you agree that Swellcraft may WhatsApp you to check a few details and book a free site visit with one local solar installer, that we pass your details to that one installer so they can quote you, and that we may check in with you afterwards about how it went.",
        okmsg="We'll WhatsApp you shortly to book a free site visit with one local solar installer.",
        okmsg_js="Thanks {nm}. We'll WhatsApp you on {ph} shortly to book a free site visit with one local solar installer. Please keep your phone close.",
        points=["One installer only, no flood of sales calls", "Free price guide from your bill (in the form)", "Battery backup for outages"]),
    "waterproofing": dict(
        trade="waterproofing company", title="Waterproofing quotes", h1="Leaking roof? Get a waterproofing quote",
        lead="Tell us where the water is coming in. A local waterproofing company contacts you with a quote.",
        need_label="Where is the problem?",
        needs=["Roof leak", "Flat roof or concrete slab", "Balcony or deck", "Damp walls", "Not sure yet"],
        extra=("Roughly how big is the area?", ["Under 30 m²", "30 to 100 m²", "Over 100 m²", "Not sure"]),
        accent="#1f7ae0", art="drop",
        points=["Roofs, slabs, balconies and walls", "Damp and leak repairs", "Company quotes you directly"]),
    "painting": dict(
        trade="painting and roofing company", title="Painting and roofing quotes", h1="Painting or a new roof? Get a quote",
        lead="Tell us what needs doing. One local painting and roofing company contacts you with a quote. Your details go to one company only, so no flood of sales calls.",
        need_label="What do you need?",
        needs=["Exterior house painting", "Interior painting", "New roof or roof replacement", "Asbestos roof encapsulation", "Roof painting or coating", "Not sure yet"],
        extra=("Rough budget", ["Under R10,000", "R10,000 to R30,000", "R30,000 to R80,000", "Over R80,000", "Not sure yet"]),
        accent="#c2410c", art="drop",
        points=["One company only, no flood of sales calls", "Painting, roofs and asbestos encapsulation", "Company quotes you directly"]),
    "kitchens": dict(
        trade="kitchen and bathroom renovator", title="Kitchen and bathroom renovation quotes", h1="Renovating your kitchen or bathroom?",
        lead="Tell us what you have in mind. A local renovation company contacts you with a quote.",
        need_label="What are you renovating?",
        needs=["Full kitchen renovation", "New kitchen cupboards or countertops", "Bathroom renovation", "Kitchen and bathroom", "Built-in cupboards"],
        extra=("Rough budget", ["Under R50,000", "R50,000 to R100,000", "R100,000 to R200,000", "Over R200,000", "Not sure yet"]),
        accent="#2e8b6a", art="kitchen",
        points=["Kitchens, bathrooms and cupboards", "Design to installation", "Renovator quotes you directly"]),
}
CITIES = ["Johannesburg", "Pretoria", "Cape Town", "Gqeberha (Port Elizabeth)", "Durban", "Other"]
OWN = ["Yes, I own it", "No, I rent", "It's a business property"]
WHEN = ["As soon as possible", "Within a month", "In 1 to 3 months", "Just getting prices"]

ART = {
 "sun": '<circle cx="250" cy="90" r="46" fill="#ffd34d"/><g stroke="#ffd34d" stroke-width="8" stroke-linecap="round"><path d="M250 18v-14M250 176v-14M178 90h-14M336 90h-14M199 39l-10-10M311 151l10 10M301 39l10-10M189 151l10-10"/></g><path d="M40 300l70-110h220l70 110z" fill="#163a5f"/><g stroke="#5b8bbf" stroke-width="3"><path d="M110 245h260M88 280h304M147 190l-35 110M220 190l-12 110M293 190l12 110M366 190l35 110"/></g>',
 "drop": '<path d="M60 170l180-120 180 120z" fill="#8a4b2a"/><rect x="95" y="170" width="290" height="140" fill="#e9e4dc"/><rect x="215" y="225" width="50" height="85" fill="#8a4b2a"/><path d="M330 95c0 0-28 34-28 52a28 28 0 0 0 56 0c0-18-28-52-28-52z" fill="#1f7ae0"/><path d="M362 175c0 0-16 20-16 30a16 16 0 0 0 32 0c0-10-16-30-16-30z" fill="#1f7ae0" opacity=".7"/>',
 "kitchen": '<rect x="40" y="60" width="400" height="80" rx="6" fill="#cfe3d9"/><g fill="#2e8b6a"><rect x="55" y="72" width="80" height="56" rx="4"/><rect x="145" y="72" width="80" height="56" rx="4"/><rect x="255" y="72" width="80" height="56" rx="4"/><rect x="345" y="72" width="80" height="56" rx="4"/></g><rect x="30" y="190" width="420" height="16" fill="#3b3b3b"/><g fill="#2e8b6a"><rect x="40" y="206" width="125" height="100"/><rect x="175" y="206" width="125" height="100"/><rect x="310" y="206" width="130" height="100"/></g><g fill="#cfe3d9"><rect x="95" y="240" width="16" height="4"/><rect x="230" y="240" width="16" height="4"/><rect x="368" y="240" width="16" height="4"/></g><path d="M215 190v-30a14 14 0 0 1 28 0" stroke="#3b3b3b" stroke-width="6" fill="none"/>',
}

def opts(xs):
    return "".join(f"<option>{html.escape(x)}</option>" for x in xs)

def page(slug, p):
    e = html.escape
    extra_label, extra_opts = p["extra"]
    pts = "".join(f"<li>{e(x)}</li>" for x in p["points"])
    cfg = json.dumps({"wa": WA, "topic": p["title"], "trade": p["trade"], "guide": p.get("guide", []), "okjs": p.get("okmsg_js", ""), "book": bool(p.get("okmsg_js"))})
    guide_html = ""
    if p.get("guide"):
        guide_html = (f'  <div id="guide" aria-live="polite" style="background:#fff;border:1px solid var(--line);border-left:4px solid var(--a);border-radius:10px;padding:12px 14px">'
                      f'<b style="font-size:14px">Price guide</b><p id="gtext" style="margin:4px 0 6px">{e(p["guide"][0])}</p>'
                      f'<p class="note">{e(p["guide_note"])}</p></div>\n')
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(p['title'])} | Swellcraft</title>
<meta name="description" content="{e(p['lead'])}">
<link rel="icon" href="/favicon.ico">
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18064316067"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','AW-18064316067');</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;800&family=Inter:wght@400;600&display=swap">
<style>
:root{{--a:{p['accent']};--ink:#111827;--soft:#f4f5f2;--line:#dcdfd8}}
[hidden]{{display:none!important}}*{{box-sizing:border-box;min-width:0}}body{{margin:0;font:16px/1.55 Inter,system-ui,sans-serif;color:var(--ink);background:#fff}}
h1,h2{{font-family:Archivo,system-ui,sans-serif;line-height:1.08;margin:0 0 .4em}}h1{{font-size:clamp(32px,5.5vw,52px);font-weight:800}}h2{{font-size:clamp(24px,3.5vw,32px)}}
.w{{max-width:1120px;margin:0 auto;padding:0 18px}}
header{{border-bottom:1px solid var(--line)}}header .w{{display:flex;justify-content:space-between;align-items:center;padding-block:14px;font-family:Archivo,sans-serif;font-weight:800}}
header span{{color:var(--a)}}
.hero{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:36px;align-items:start;padding-block:36px 48px}}
.hero p{{font-size:18px;margin:0 0 16px}}.hero ul{{padding-left:20px;margin:0 0 18px}}.hero svg{{width:100%;height:auto;max-height:300px;margin-top:10px}}
form{{background:var(--soft);border:1px solid var(--line);border-radius:14px;padding:22px;display:grid;gap:14px}}
label{{display:grid;gap:6px;font-weight:600;font-size:14px}}
select,input{{font:16px Inter,sans-serif;min-height:48px;padding:0 12px;border-radius:10px;border:1px solid #c9ccc4;background:#fff;color:var(--ink)}}
button{{min-height:52px;border:0;border-radius:12px;background:#1faa59;color:#fff;font:600 17px Inter,sans-serif;cursor:pointer}}
button:focus-visible,select:focus-visible,input:focus-visible{{outline:3px solid #2b6cff;outline-offset:2px}}
.err{{color:#b42318;font-size:14px;min-height:1em}}.note{{font-size:13px;color:#4b5563;margin:0}}
.steps{{background:var(--ink);color:#f3f4f6;padding-block:44px}}.steps ol{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;padding:0;margin:18px 0 0;list-style:none}}
.steps b{{display:block;color:var(--a);font-family:Archivo,sans-serif;font-size:20px;margin-bottom:4px}}
footer{{padding-block:26px;font-size:14px;color:#4b5563}}
@media(max-width:820px){{.hero{{grid-template-columns:1fr}}.hero svg{{display:none}}.steps ol{{grid-template-columns:1fr}}}}
</style></head><body>
<header><div class="w"><b>Swell<span>craft</span></b><a href="https://wa.me/{WA}" style="font:600 15px Inter,sans-serif;color:inherit">WhatsApp 072 360 5873</a></div></header>
<main class="w hero">
 <div>
  <h1>{e(p['h1'])}</h1>
  <p>{e(p['lead'])}</p>
  <ul>{pts}</ul>
  <svg viewBox="0 0 480 320" role="img" aria-label="Illustration">{ART[p['art']]}</svg>
 </div>
 <form id="f" novalidate>
  <label>{e(p['need_label'])}<select id="need">{opts(p['needs'])}</select></label>
  <label>{e(extra_label)}<select id="extra">{opts(extra_opts)}</select></label>
{guide_html}  <label>Do you own the property?<select id="own">{opts(OWN)}</select></label>
  <label>City<select id="city">{opts(CITIES)}</select></label>
  <label>Suburb<input id="sub" autocomplete="address-level3" placeholder="Walmer"></label>
  <label>When do you need it?<select id="when">{opts(WHEN)}</select></label>
  <label>Your name<input id="nm" autocomplete="given-name" placeholder="Thandi"></label>
  <label>Mobile number<input id="ph" type="tel" inputmode="tel" autocomplete="tel" placeholder="082 123 4567"></label>
  <input id="hp" name="company" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;height:0;width:0;opacity:0">
  <div class="err" id="err" role="alert"></div>
  <button type="submit" id="go">Get my free quote</button>
  <p class="note">{e(p.get('note') or ("Free, no obligation. By sending, you agree that we pass your details to one local " + p['trade'] + " so they can contact you with a quote, and that Swellcraft may check in with you afterwards about how it went."))}</p>
 </form>
 <div id="ok" hidden style="background:var(--soft);border:1px solid var(--line);border-radius:14px;padding:22px">
  <h2>Thanks, we've got it.</h2>
  <p id="okmsg">{e(p.get('okmsg') or ("A local " + p['trade'] + " will contact you shortly with a quote."))}</p>
  <a id="wago" hidden href="#" style="display:flex;align-items:center;justify-content:center;min-height:52px;border-radius:12px;background:#1faa59;color:#fff;font:600 17px Inter,sans-serif;text-decoration:none;margin:4px 0 12px">WhatsApp the installer now</a>
  <p class="note">Questions? WhatsApp us on 072 360 5873.</p>
 </div>
</main>
<section class="steps"><div class="w">
 <h2>How it works</h2>
 <ol><li><b>Send your request</b>It takes a minute and costs nothing.</li>
 <li><b>We pass it on</b>Your request goes to one local {e(p['trade'])}.</li>
 <li><b>They quote you</b>They contact you, quote and do the work. You deal with them directly.</li></ol>
</div></section>
<footer><div class="w">Swellcraft is a free referral service. We pass your request to one local {e(p['trade'])}, who contacts you with a quote. WhatsApp 072 360 5873 · hello.swellcraft@gmail.com</div></footer>
<script>
{{
const C={cfg};
const $=id=>document.getElementById(id);
try{{const q=new URLSearchParams(location.search),g=q.get('gclid')||q.get('gbraid')||q.get('wbraid');if(g)sessionStorage.setItem('gclid',g)}}catch(e){{}}
const normPhone=v=>{{let d=v.replace(/[^0-9+]/g,'');if(d.startsWith('+27'))d='0'+d.slice(3);else if(d.startsWith('27')&&d.length===11)d='0'+d.slice(2);return d}};
$('f').addEventListener('submit',async ev=>{{
 ev.preventDefault();
 const sub=$('sub').value.trim(),nm=$('nm').value.trim(),ph=normPhone($('ph').value);
 if(!sub||!nm){{$('err').textContent='Add your suburb and name first.';return;}}
 if(!/^0[6-8][0-9]{{8}}$/.test(ph)){{$('err').textContent='Add a valid mobile number, like 082 123 4567.';return;}}
 $('err').textContent='';$('go').disabled=true;$('go').textContent='Sending...';
 const lead={{topic:C.topic,need:$('need').value,extra:$('extra').value,city:$('city').value,suburb:sub,timing:$('when').value,owner:$('own').value,name:nm,phone:ph,company:$('hp').value,page:location.pathname,gclid:(()=>{{try{{return sessionStorage.getItem('gclid')||''}}catch(e){{return ''}}}})()}};
 try{{
  const r=await fetch('/api/lead',{{method:'POST',headers:{{'content-type':'application/json'}},body:JSON.stringify(lead)}});
  if(!r.ok)throw new Error('bad');
  const res=await r.json().catch(()=>({{}}));
  try{{if(window.gtag){{gtag('event','generate_lead',{{topic:C.topic}});gtag('event','conversion',{{send_to:'AW-18064316067/9A5WCKPcndAdEKOt3qVD',value:350.0,currency:'ZAR',transaction_id:String(res.id||'')}})}}}}catch(e){{}}
  $('f').hidden=true;$('ok').hidden=false;
  if(C.book){{
   $('okmsg').textContent=C.okjs.replace('{{nm}}',nm).replace('{{ph}}',ph);
  }}else if(res.installer&&res.installer.wa){{
   const m=`Hi ${{res.installer.name}}, I'd like a quote (Swellcraft ref #${{res.id}}).\\nNeed: ${{lead.need}}\\nDetails: ${{lead.extra}}\\nArea: ${{sub}}, ${{lead.city}}\\nWhen: ${{lead.timing}}\\nName: ${{nm}}`;
   $('okmsg').textContent=`Thanks ${{nm}}. Your request is with ${{res.installer.name}}, a local ${{C.trade}}. Tap below to send it to them on WhatsApp now for the fastest quote. They'll also contact you on ${{ph}}.`;
   const a=$('wago');a.href=`https://wa.me/${{res.installer.wa}}?text=${{encodeURIComponent(m)}}`;a.textContent=`WhatsApp ${{res.installer.name}} now`;a.hidden=false;
  }}else{{
   $('okmsg').textContent=`Thanks ${{nm}}. A local ${{C.trade}} will contact you on ${{ph}} shortly with a quote. Please keep your phone close.`;
  }}
  $('ok').scrollIntoView({{block:'center'}});
 }}catch(e){{
  const t=`Hi, I'd like a quote (${{C.topic}}).\\nNeed: ${{lead.need}}\\nDetails: ${{lead.extra}}\\nArea: ${{sub}}, ${{lead.city}}\\nOwner: ${{lead.owner}}\\nWhen: ${{lead.timing}}\\nName: ${{nm}}\\nNumber: ${{ph}}`;
  location.href=`https://wa.me/${{C.wa}}?text=${{encodeURIComponent(t)}}`;
 }}
}});
if(C.guide.length){{const u=()=>{{$('gtext').textContent=C.guide[$('extra').selectedIndex]||''}};$('extra').addEventListener('change',u);u();}}
['sub','nm','ph'].forEach(id=>$(id).addEventListener('input',()=>$('err').textContent=''));
}}
</script>
</body></html>
"""

for slug, p in PAGES.items():
    d = ROOT / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page(slug, p), encoding="utf-8")
    print("wrote", d / "index.html")
