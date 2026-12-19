"""Personalised one-page Google Ads opportunity report for a dental practice.

Usage: python3 ops/dental_report.py report.json out.png
report.json fields (all filled from real checks by the outreach task):
  practice, area, city, rating, reviews,
  advertising: true/false (Ads Transparency Center check for their domain/name),
  competitors: ["Practice A", ...]   (practices seen advertising for these searches, may be empty),
  keywords: [{"term": "dental implants", "searches": "1K - 10K", "cpc_low": 5.26, "cpc_high": 44.73}, ...]
            (Google Keyword Planner, location = their city, last 12 months),
  budget: monthly ad budget to model in rand (default 3000),
  data_date: "Dec 2026"
Numbers in the "what R3,000 could bring" box are clearly labelled estimates.
"""
import html, json, sys, pathlib

CONV_LOW, CONV_HIGH = 0.05, 0.10      # click -> enquiry (estimate; dental benchmarks ~5-11%)
BOOK = 0.4                            # enquiry -> booked consult (estimate)


def money(x):
    return "R{:,.0f}".format(x)


def build(d):
    e = html.escape
    kws = d["keywords"]
    budget = d.get("budget", 3000)
    lows = [k["cpc_low"] for k in kws if k.get("cpc_low")]
    highs = [k["cpc_high"] for k in kws if k.get("cpc_high")]
    avg_cpc = (sum(lows) / len(lows) + sum(highs) / len(highs)) / 2 if lows and highs else 25
    clicks = budget / avg_cpc
    enq_lo, enq_hi = clicks * CONV_LOW, clicks * CONV_HIGH
    rows = "".join(
        f"<tr><td>{e(k['term'])}</td><td>{e(k['searches'])}</td><td>{money(k['cpc_low'])} - {money(k['cpc_high'])}</td></tr>"
        for k in kws)
    if d.get("advertising"):
        status = "You already run Google Ads. We'll show you where the budget leaks and what a new patient really costs."
    else:
        status = "We found no Google Ads for your practice, so people searching for these treatments right now don't see you at the top of Google."
    comp = ", ".join(e(c) for c in d.get("competitors", [])[:4]) or "few or none (low competition, so clicks are cheap)"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{{margin:0;font:15px/1.45 Inter,system-ui,sans-serif;color:#111827;background:#fff;width:820px}}
.w{{padding:34px 40px}} h1{{font:800 26px/1.15 Archivo,system-ui,sans-serif;margin:0 0 4px}}
.sub{{color:#4b5563;margin:0 0 18px}} .tag{{display:inline-block;background:#0f766e;color:#fff;border-radius:6px;padding:3px 9px;font-weight:600;font-size:12px;margin-bottom:10px}}
table{{width:100%;border-collapse:collapse;margin:8px 0 16px}} td,th{{text-align:left;padding:8px 10px;border-bottom:1px solid #e5e7eb}} th{{font-size:12px;color:#6b7280;text-transform:uppercase}}
.box{{background:#f0fdfa;border:1px solid #99f6e4;border-radius:12px;padding:16px 18px;margin:14px 0}}
.big{{font:800 22px Archivo,system-ui,sans-serif;color:#0f766e}} .note{{font-size:12px;color:#6b7280}}
.offer{{background:#111827;color:#f9fafb;border-radius:12px;padding:16px 18px}} .offer b{{color:#5eead4}}
</style></head><body><div class="w">
<span class="tag">Free Google Ads check</span>
<h1>{e(d['practice'])}</h1>
<p class="sub">{e(d['area'])}, {e(d['city'])} &middot; {d['rating']} stars ({d['reviews']} Google reviews)</p>
<p><b>{status}</b></p>
<p>What people in {e(d['city'])} search for each month, and what Google charges per click right now:</p>
<table><tr><th>Search</th><th>Searches a month</th><th>Cost per click</th></tr>{rows}</table>
<p>Practices advertising on these searches: {comp}.</p>
<div class="box"><div>What a {money(budget)}/month ad budget could bring (estimate):</div>
<div class="big">about {clicks:,.0f} clicks &rarr; {enq_lo:,.0f} to {enq_hi:,.0f} patient enquiries a month</div>
<div class="note">Estimate from Google's click prices above, assuming 5-10% of clicks enquire (typical for dental ads). Real results are measured and reported every week. A single implant patient is typically worth far more than a month's ad budget.</div></div>
<div class="offer"><b>Free 30-day pilot.</b> We set up and run your Google Ads for implants and veneers at no charge for 30 days. You pay Google directly for the ads and keep full ownership of your account. Weekly WhatsApp report: enquiries, cost per enquiry, what we changed. After 30 days, continue only if the numbers are good: <b>R3,500/month</b>, month to month, no contract.</div>
<p class="note">Data: Google Keyword Planner and Google Ads Transparency Center, {e(d.get('data_date',''))}. Swellcraft &middot; WhatsApp 072 360 5873 &middot; hello.swellcraft@gmail.com</p>
</div></body></html>"""


def main():
    d = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2])
    page = out.with_suffix(".html")
    page.write_text(build(d), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 820, "height": 600}, device_scale_factor=2)
        pg.goto(page.resolve().as_uri())
        pg.screenshot(path=str(out), full_page=True)
        b.close()
    print("wrote", out)


if __name__ == "__main__":
    main()
