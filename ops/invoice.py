"""Swellcraft weekly lead invoice -> PDF.

usage: python3 ops/invoice.py --client mikkel --no SC-2026-001 --leads leads.json \
           --payment payment.txt --out SC-2026-001.pdf [--from 2026-12-14 --to 2026-12-20]

leads.json: list of {"id","delivered_at","topic","suburb","city","billable"} from D1.
payment.txt: Daniel's own banking details, read at run time from his Gmail draft
"Swellcraft payment details". Never commit it (this repo is public).
Homeowner names and numbers are deliberately left off the invoice.
"""
import argparse, json, pathlib, datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAVY = colors.HexColor("#0b2545")

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--client", required=True); a.add_argument("--no", required=True)
    a.add_argument("--leads", required=True); a.add_argument("--payment", required=True)
    a.add_argument("--out", required=True); a.add_argument("--from", dest="start"); a.add_argument("--to", dest="end")
    o = a.parse_args()
    cfg = json.loads((ROOT / "ops/clients.json").read_text())
    client = next(c for c in cfg["clients"] if c["id"] == o.client)
    price = client.get("lead_fee", cfg["price_zar_per_lead"]); inst_fee = client.get("install_fee", 0)
    leads = json.loads(pathlib.Path(o.leads).read_text())
    pay = pathlib.Path(o.payment).read_text().strip()

    ss = getSampleStyleSheet()
    h = ParagraphStyle("h", parent=ss["Title"], textColor=NAVY, alignment=0, fontSize=22)
    n = ParagraphStyle("n", parent=ss["Normal"], fontSize=10, leading=14)
    cell = ParagraphStyle("c", parent=n, fontSize=9, leading=11)
    small = ParagraphStyle("s", parent=n, fontSize=8.5, textColor=colors.HexColor("#4b5563"))
    story = []
    logo = ROOT / "brand/swellcraft-logo.png"
    if logo.exists():
        img = Image(str(logo), width=24*mm, height=24*mm, kind="proportional"); img.hAlign = "LEFT"; story.append(img)
    story += [Paragraph("Invoice", h),
              Paragraph(f"<b>Invoice no:</b> {o.no}<br/><b>Date:</b> {datetime.date.today():%d %b %Y}"
                        + (f"<br/><b>Period:</b> {o.start} to {o.end}" if o.start else ""), n),
              Spacer(1, 6),
              Paragraph(f"<b>From:</b> Swellcraft (Daniel Schroeder) · WhatsApp 072 360 5873 · hello.swellcraft@gmail.com", n),
              Paragraph(f"<b>To:</b> {client['business']}", n), Spacer(1, 10)]

    rows = [["Ref", "Delivered", "Enquiry", "Area", "Amount"]]
    total = 0
    for l in sorted([x for x in leads if not x.get("installed_at")], key=lambda x: x["delivered_at"]):
        amt = price if int(l.get("billable", 1)) else 0
        total += amt
        rows.append([f"#{l['id']}", l["delivered_at"][:10], Paragraph(l["topic"].replace(" quotes", ""), cell), Paragraph(f"{l.get('suburb','')}, {l.get('city','')}", cell),
                     f"R{amt:,}" if amt else "Free (first enquiry)"])
    for l in [x for x in leads if x.get("installed_at")]:
        total += inst_fee
        rows.append([f"#{l['id']}", l["installed_at"][:10], Paragraph("Installation completed (success fee)", cell),
                     Paragraph(f"{l.get('suburb','')}, {l.get('city','')}", cell), f"R{inst_fee:,}"])
    rows.append(["", "", "", "Total due", f"R{total:,}"])
    t = Table(rows, colWidths=[16*mm, 24*mm, 58*mm, 44*mm, 34*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 9), ("GRID", (0, 0), (-1, -2), 0.4, colors.HexColor("#c9ccc4")),
        ("FONTNAME", (3, -1), (-1, -1), "Helvetica-Bold"), ("ALIGN", (-1, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story += [t, Spacer(1, 12),
              Paragraph(f"R{price} per checked homeowner enquiry" + (f", plus R{inst_fee:,} per enquiry that became an installation" if inst_fee else ", no commission on jobs") + ". No contract. "
                        "Fake, wrong-number or out-of-area enquiries reported within 48 hours are replaced free.", small),
              Spacer(1, 10), Paragraph("<b>Payment (EFT)</b>", n),
              Paragraph(pay.replace("\n", "<br/>"), n),
              Paragraph(f"Please use <b>{o.no}</b> as the payment reference. Payment due within 7 days.", n),
              Spacer(1, 8), Paragraph("Not a VAT invoice. Swellcraft is not VAT registered.", small)]
    SimpleDocTemplate(o.out, pagesize=A4, leftMargin=16*mm, rightMargin=16*mm, topMargin=14*mm, bottomMargin=14*mm,
                      title=f"Swellcraft invoice {o.no}").build(story)
    print(o.out, "total", total)

if __name__ == "__main__":
    main()
