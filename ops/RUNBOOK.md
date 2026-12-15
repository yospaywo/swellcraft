# Swellcraft daily outreach runbook

Owner: Daniel Schroeder (Swellcraft, WhatsApp 072 360 5873, hello.swellcraft@gmail.com), Gqeberha, Africa/Johannesburg.
Goal: 20–40 NEW high-probability local businesses contacted every weekday, replies handled, conversions flagged to Daniel.

## Setup in a fresh session
```
git clone https://github.com/yospaywo/swellcraft /home/claude/swellcraft   # (or use the attached repo)
mkdir -p /home/claude/{gen,gifgen,review,previews,vid,send,photos,leads,stock}
cp -r ops/gen/* /home/claude/gen/; cp ops/gifgen/* /home/claude/gifgen/; cp ops/review/kit.py /home/claude/review/kit2.py
cp ops/scripts/dl.sh /home/claude/dl.sh; cp ops/scripts/{heroonly.py,offs.py,render4.sh} /tmp/; cp ops/leads/* /home/claude/leads/; cp ops/stock/* /home/claude/stock/
cp ops/gifgen/gifnames.json /tmp/gifnames.json; echo '{}' > /tmp/offsets.json
pip install playwright qrcode cairocffi opencv-python-headless --break-system-packages; python3 -m playwright install chromium
cd /home/claude/previews && nohup python3 -m http.server 8765 &
```
At the end of every run, copy back updated `gen/businesses.json` and `leads/*.json` into `ops/` and push (never push secrets).

## Tracker
Claude Docs workbook: container 45133810-7659-43db-9b01-6d32659a655a, node 0f4ced1f-73f6, sheet "Prospects".
Read first (readCells) to know who was ever contacted. Append new rows at the bottom. NEVER contact anyone already in the tracker
unless they replied (then it's a conversation). Do-not-contact list is in the tracker (status "No / dead").

## Rules (non-negotiable)
- POPIA s69: one first approach per business, ONE channel (WhatsApp OR email). No follow-ups to non-repliers. Identify as Swellcraft + 072 360 5873. Stop if asked.
- CPA: send only Mon–Fri 09:00–17:00 SAST, never on SA public holidays (16 Dec, 25 Dec, 26 Dec, 1 Jan, 21 Mar, Good Friday, Family Day, 27 Apr, 1 May, 16 Jun, 9 Aug, 24 Sep).
- WhatsApp: only a cellphone the business itself publishes (own site, Facebook WhatsApp button, Google listing). Max ~20 WhatsApps/day, 2–3 min apart. Check chat history first.
- Every claim checked: rating/count/newest review from Google Maps today; reviews quoted word for word, named "First L."; photos from their own listing; no guessed prices.
- Do-not-contact: EP Electro Products, Eleanor's Cut Inn, Gerald Schmidt Plumbers, Craig's Auto Electrical, Claws & Paws Grooming Parlour.

## Offers
- Website: 12-month special R299/month (usually R799), then R799. No contract, cancel anytime. Live within 48 hours on own domain.
- Review Booster (business HAS a site but stale/few Google reviews): R199/month — card + sticker (QR to writereview?placeid=), review link on invoices/email signature, one-tap post-job message, monthly count.

## Lead finding
places_search (6–10 trade queries per area: Gqeberha, Kariega, Despatch, Jeffreys Bay, East London) → keep cellphone + ≥10 reviews →
Google Maps check per place (website link, newest review via Sort → Newest, phone) → Facebook page (WhatsApp button number, email).
Website lead = no site / Facebook-only / dead site, with a review in the last ~3 months. Review Booster lead = has site, newest review 6+ months old.

## Build (website lead)
Add entry to gen/businesses.json (see existing entries), download listing photos with dl.sh, copy into previews/<slug>/img,
`python3 gen/build.py`, `python3 gen/linkcheck.py` (must say problems: 0), render with /tmp/render4.sh (set S=slug) →
send/<Name> - website preview.jpg + website video.mp4. Email GIF: offs.py + gifgen/make_gif.py.
Review Booster: `python3 review/kit2.py "<Name>" <place_id> r,g,b` and verify QR with cv2.

## Sending (only after Daniel approves the day's batch in chat)
WhatsApp Web in Daniel's Chrome: open https://web.whatsapp.com/send?phone=27XXXXXXXXX&text=<urlencoded>, wait for Attach button,
check #main [role=row] history (ignore encryption/Meta notices), patch HTMLInputElement.prototype.click for file inputs, click
Attach → "Photos & videos", file_upload the picture + video (or card + sticker) to the new hidden multiple file input,
the message carries over as caption, click send (bottom-right), verify chat list shows "1 photo, 1 video". 2–3 min between.
Email: Gmail connector (hello.swellcraft@gmail.com) create_draft with inline cid images, then send_message(draftId).
