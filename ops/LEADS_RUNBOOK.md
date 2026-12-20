# Swellcraft lead machine: runbook

This repo is PUBLIC. Never commit homeowner details, bank details, ID numbers or invoices. Leads and invoices live in Cloudflare D1.

## How it fits together
1. Google Ads sends homeowners to `/solar/`, `/kitchens/`, `/waterproofing/` on swellcraft.schroederdaniel806.workers.dev.
2. The form POSTs to `/api/lead` (src/worker.js), which stores the lead in D1 database **swellcraft-leads** (id `dfe8d580-fa4f-4f10-beb8-3e1f2e277e55`), table `leads`. If the API fails, the page falls back to opening WhatsApp to 072 360 5873.
3. The **dispatch** scheduled task (5x a day) sends new leads to the matching client and logs them.
4. The **Friday invoice** scheduled task bills each active client for the week.
5. Clients, their areas, topics and status: `ops/clients.json`.

## Owner rules (Daniel)
- Offer: first enquiry free. After it, the client decides. Then each client's `lead_fee` per checked enquiry plus `install_fee` per enquiry that becomes a job (clients.json). New clients default to R350 + R3,000; Mikkel is on R900 per enquiry.
- Terms sent to every install_fee client must include: "We check in with homeowners after a few weeks to make sure they were looked after."
- Ask every new client which jobs they want most and what a won job is worth to them; set their topics/areas/minimum bill from that. We guarantee the enquiry (real homeowner, owns the home, in their area, their job type), never the sale.
- Stop-loss: if a campaign's cost per lead is above that client's lead_fee after ~R1,000 spend, pause it and tell Daniel. No contract, stop any time, fake / wrong-number / out-of-area enquiries reported within 48h are replaced free. Weekly EFT invoice.
- No prepaid bundles until a client has had several paid enquiries and is happy. Only then offer one (e.g. 5 enquiries at R4,000), never before.
- Messages go out as Daniel, short and human. If someone sincerely asks whether they're talking to a bot, don't deny it; hand over to Daniel.
- Daniel only does sign-ins and money. Never type bank or card numbers, never enter passwords, never raise ad budgets or change bidding without Daniel's yes in chat.

## Client statuses (in clients.json)
waiting → trial → active → (paused | ended). See `statuses` in clients.json. Only `trial` and `active` clients get leads and live ads.

## Instant hand-over (speed to lead)
Contacting a lead within 5 minutes beats 30 minutes many times over, so speed is our main quality edge over shared-lead sites.
- D1 table `routes` (topic, city, client_id, client_name, wa, active, min_owner). When a client goes `trial` or `active`, insert/activate their route(s); when `waiting`/`paused`/`ended`, set active=0. Only one active route per topic+city.
- On submit, if a route matches (and the homeowner owns the home when min_owner=1), the Worker tags the lead with that client and the thank-you screen shows a one-tap "WhatsApp <client> now" button with the request and Swellcraft ref #id pre-filled. First contact happens in seconds, and the ref proves the enquiry came from us.
- The dispatch task still delivers every lead to the client (backup + record). Leads with `client` already set go to that client.
- Tell every new client: answer Swellcraft enquiries within 5 minutes where possible; it decides whether they win the job.

## Dispatch procedure
1. Query: `SELECT * FROM leads WHERE status='new' ORDER BY id`.
2. Quality check each lead. Solar leads must be owners (`owner` starts with "Yes"); renters are not billable (send only if the client wants them, billable=0). Mark `status='rejected'` with a note if: name/suburb is gibberish or a test, number is not a valid SA mobile, same number already delivered in the last 30 days for that topic, or obviously not a homeowner (job seeker, supplier, student).
3. Route: find the client whose `topics` contains the lead's topic and whose `cities` contains the lead's city, status `trial` or `active`. Only one client per lead, ever (exclusive).
   - No matching client: `status='unmatched'`. Tell Daniel (these can be sold to a new client later).
   - Client `waiting`/`paused`: leave `status='held'` and tell Daniel.
4. Send to the client (their WhatsApp group if listed, otherwise their direct WhatsApp), e.g.:
   `New enquiry #<id> (<topic without "quotes">)` / Name / Number / Area: suburb, city / Needs: need / Details: extra / When: timing / `Please contact them as soon as you can, ideally within the hour.`
   Use shift+Enter for new lines in WhatsApp Web, Enter sends. Do not start lines with "1." (WhatsApp auto-numbers).
5. Log: `UPDATE leads SET status='delivered', client=?, delivered_at=datetime('now'), billable=? WHERE id=?`. billable=0 for the client's first (free) enquiry, otherwise 1 for `active` clients.
6. After a `trial` client's free enquiry: pause their Google Ads campaign, ask them a day later how it went and whether they want more at R900 each. YES → status `active`, unpause. NO → polite thanks, status `ended`. Commit the clients.json change.
7. Installs: every 2 weeks ask each client with install_fee > 0 which enquiries became jobs. ALSO check with the homeowner directly (clients are told this up front): about 3 weeks and again about 8 weeks after delivery, WhatsApp the homeowner once, short and friendly, as Swellcraft: "Hi <name>, Daniel from Swellcraft. You asked for a <solar> quote in <month>. Did <client> look after you, and did you go ahead with the installation? Just reply yes or no. Thanks!" Reply STOP → never message again. If a homeowner says they went ahead with that client but the client didn't report it, raise it politely with the client, and tell Daniel. Never message a homeowner more than twice. Record what they said in the lead's notes; set `installed_at` on those leads (they are billed on the next Friday invoice, `install_invoice_no`).
8. Replies from clients: "invalid/fake/wrong number/out of area" within 48h → `billable=0, notes='replaced'`, and the next matching lead is free for them. Client asks to pause → status `paused`, pause campaign.

## Google Ads (account "SolarSync PE", ocid 8138373539)
- One Search campaign per client: their city, presence only, Search network only, phrase + exact keywords, Maximize clicks with a max CPC cap until conversion tracking is live.
- Negative keyword list "Swellcraft negatives" on every campaign: jobs, job, vacancy, vacancies, salary, career, learnership, internship, course, training, diy, how to, youtube, pdf, wikipedia, free solar panels, free installation, second hand, used, for sale, sell, gumtree, facebook marketplace, takealot, makro, builders warehouse, game, wholesale, supplier, suppliers, distributor, manufacturer, rental, rent, kit, kits, portable, camping, caravan, car, calculator, reddit, mybroadband, eskom tender, tender, government, rdp, municipality, school project, generator.
- Do NOT add "free", "quote" or "price" as negatives: "free solar quote" searches are buyers.
- Conversion = the `generate_lead` event (only fires after the API stored the lead). Primary action: "Quote form lead".
- Switch to **Maximize conversions** (no target) once a campaign has about 15 recorded conversions in 30 days and tracking has been verified against D1 counts. Add a Target CPA (start at the actual average CPA) only after about 30 more. Ask Daniel before switching.
- Budget rule: R150/day per client unless Daniel says otherwise. Raise only if cost per lead is under ~R350 and the client is `active` and wants more.

## Friday invoicing
1. For each `active` client: leads with `status='delivered'` and `invoice_no IS NULL` delivered before now.
2. If all are billable=0, no invoice; mark them `invoice_no='FREE'`.
3. Invoice number `SC-<year>-<3 digits>`, next after the highest in `invoices`.
4. Payment details: read Daniel's own Gmail draft "Swellcraft payment details" in his personal account schroederdaniel806@gmail.com (the "Gmail" connector). If it doesn't exist, make nothing and ask Daniel to create it. Never put these details in the repo.
5. `python3 ops/invoice.py --client <id> --no <no> --leads leads.json --payment payment.txt --out <no>.pdf --from <mon> --to <sun>` (outside the repo folder).
6. Send the PDF to the client on WhatsApp with a short note, insert into `invoices`, set `invoice_no` on the leads.
7. Unpaid after 7 days: polite reminder. Unpaid after 14 days: client `paused`, ads paused, tell Daniel. Mark paid only when the client sends proof of payment or Daniel confirms.

## Outreach message
Keep the first message short (the data favours roughly 50 to 125 words). v3 (from 18 Dec): free first enquiry + "small fee per enquiry, the bigger part only when you win the job"; exact figures (clients.json default_pricing) only after they reply. v2 stated R900 up front: 23 sent, 2 initial yeses, both turned away at the R900 terms. Track every day in ops/outreach/stats.csv.

## Follow-ups (decided 18 Dec)
- NEVER send a second cold message to a business that hasn't replied. POPIA s69(2) allows approaching a non-customer only once by electronic message, WhatsApp is testing a monthly cap on unanswered messages, and unanswered follow-ups are what get numbers reported.
- A business that replied with interest (a yes, a question, "let me check", an emoji) but then went quiet for 4+ days gets ONE short friendly check-in, e.g. "Hi <name>, just checking in on the free enquiry. Happy to start whenever suits you, now or in January." Never more than one nudge; log it in clients.json / the batch file.
- Automatic greetings and Meta AI auto-replies are not interest by themselves; a Meta AI reply that answers our offer specifically counts as interest.
- Reply speed matters: replies come within minutes, so answer the same day (morning run, plus the 17:47 evening replies run).

## Weekly review (Sunday evening run)
Compare stats.csv by message version, trade and city: contacted, replies, yeses, agreed. Recommend to Daniel what to do more of and what to drop. Change nothing yourself.

## Voice notes and calls (decided 20 Dec 2026, applies to every WhatsApp task)
- Voice notes: never ignore or guess. In WhatsApp Web, open the chat, find the voice note's audio element and fetch its blob in the page with JavaScript (fetch(audio.src) -> FileReader.readAsDataURL), return the base64 text, save it to a file in your workspace, then run `pip install --break-system-packages faster-whisper` (once) and `python3 ops/transcribe.py note.b64 --b64`. It handles English and Afrikaans. Answer the content of the note in writing, as you would a text. If you can't get the audio or the transcript is unclear, reply politely: "Sorry, I couldn't play your voice note properly here. Could you send it as a quick text?" Never invent what they said. Note in your report to Daniel that it was a voice note and what it said.
- Calls: we can't answer calls (Daniel takes no calls). When you see a missed voice or video call from a business in our records, reply within the same run: "Sorry I missed your call! I'm quickest on WhatsApp. What can I help with?" If someone insists on a phone call before deciding, tell Daniel at the top of your message (his brother may take it as an optional backup); never promise a call time yourself.
