"""
Generates the 7 test invoices for the Intelligent Invoice Processing project.
Run:  python GenerateInvoices.py   (needs: pip install reportlab pillow)
Output: PDFs are written to ../Data/Input
"""
import os, random
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data", "Input")
os.makedirs(OUT, exist_ok=True)
W, H = A4
BILL_TO = ["Acme Procurement Ltd", "12 Market Road", "Ibadan, Oyo State"]

def money(v): return f"{v:,.2f}"
def d_iso(s): return s                                   # 2026-11-02
def d_long(s): return datetime.strptime(s, "%Y-%m-%d").strftime("%d %b %Y")   # 02 Nov 2026

# ---------- Layout A: clean, labelled ("structured") ----------
def layout_a(fn, inv):
    c = canvas.Canvas(os.path.join(OUT, fn), pagesize=A4)
    y = H - 60
    c.setFont("Helvetica-Bold", 22); c.drawString(50, y, "INVOICE")
    y -= 30; c.setFont("Helvetica-Bold", 12); c.drawString(50, y, inv["supplier"])
    c.setFont("Helvetica", 10)
    y -= 14; c.drawString(50, y, inv["address"])
    y -= 30
    rows = [("Invoice Number:", inv["number"]), ("Supplier:", inv["supplier"]),
            ("Tax ID:", inv["taxid"]), ("Invoice Date:", d_iso(inv["date"])),
            ("Due Date:", d_iso(inv["due"])), ("PO Number:", inv["po"]),
            ("Currency:", inv["cur"])]
    for k, v in rows:
        c.setFont("Helvetica-Bold", 10); c.drawString(50, y, k)
        c.setFont("Helvetica", 10); c.drawString(160, y, v); y -= 16
    y -= 10; c.setFont("Helvetica-Bold", 10); c.drawString(50, y, "Bill To:")
    c.setFont("Helvetica", 10)
    for line in BILL_TO:
        y -= 14; c.drawString(50, y, line)
    y -= 30
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Description"); c.drawString(330, y, "Qty"); c.drawString(400, y, "Unit Price"); c.drawString(490, y, "Amount")
    c.line(50, y - 4, 545, y - 4); c.setFont("Helvetica", 10)
    for desc, q, p in inv["items"]:
        y -= 18
        c.drawString(50, y, desc); c.drawString(330, y, str(q)); c.drawString(400, y, money(p)); c.drawString(490, y, money(q * p))
    y -= 30
    for k, v in [("Subtotal:", inv["sub"]), ("Tax:", inv["tax"]), ("Total:", inv["total"])]:
        c.setFont("Helvetica-Bold", 10); c.drawString(400, y, k)
        c.setFont("Helvetica", 10); c.drawString(470, y, money(v)); y -= 16
    c.setFont("Helvetica", 8); c.drawString(50, 40, "Payment terms: net 30 days. Thank you for your business.")
    c.save()

# ---------- Layout B: looser wording ("semi-structured") ----------
def layout_b(fn, inv):
    c = canvas.Canvas(os.path.join(OUT, fn), pagesize=A4)
    y = H - 60
    c.setFont("Helvetica-Bold", 20); c.drawString(50, y, "TAX INVOICE")
    y -= 30; c.setFont("Helvetica", 10)
    if inv["supplier"]:
        c.setFont("Helvetica-Bold", 12); c.drawString(50, y, inv["supplier"]); c.setFont("Helvetica", 10)
        y -= 14; c.drawString(50, y, inv["address"])
        if inv["taxid"]:
            y -= 14; c.drawString(50, y, "TIN: " + inv["taxid"])
    else:
        y -= 28   # supplier block intentionally left empty
    y -= 28
    c.drawString(50, y, "Invoice No. " + inv["number"])
    y -= 15; c.drawString(50, y, "Date of Issue: " + d_long(inv["date"]))
    y -= 15; c.drawString(50, y, "Payment due by " + d_long(inv["due"]))
    y -= 15; c.drawString(50, y, "Your PO ref: " + inv["po"] if inv["po"] else "")
    y -= 25; c.setFont("Helvetica-Bold", 10); c.drawString(50, y, "Billed to")
    c.setFont("Helvetica", 10)
    for line in BILL_TO:
        y -= 14; c.drawString(50, y, line)
    y -= 30
    c.setFont("Helvetica-Bold", 10); c.drawString(50, y, "Items"); c.line(50, y - 4, 545, y - 4)
    c.setFont("Helvetica", 10)
    for desc, q, p in inv["items"]:
        y -= 18; c.drawString(50, y, f"{desc}  ({q} x {money(p)})"); c.drawString(450, y, f"{inv['cur']} {money(q * p)}")
    y -= 30
    c.drawString(330, y, "Net amount"); c.drawString(450, y, f"{inv['cur']} {money(inv['sub'])}")
    y -= 16; c.drawString(330, y, "VAT (7.5%)"); c.drawString(450, y, f"{inv['cur']} {money(inv['tax'])}")
    y -= 16; c.setFont("Helvetica-Bold", 10)
    c.drawString(330, y, "Amount Due"); c.drawString(450, y, f"{inv['cur']} {money(inv['total'])}")
    c.save()

# ---------- Layout C: image only, simulates a poor scan ----------
def layout_scan(fn, inv):
    random.seed(7)
    img = Image.new("L", (1240, 1754), 245)
    dr = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
        fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    except Exception:
        f = fb = ImageFont.load_default()
    y = 120
    dr.text((100, y), "INVOICE", font=fb, fill=40); y += 90
    for line in [inv["supplier"], "Invoice Number: " + inv["number"], "Tax ID: " + inv["taxid"],
                 "Invoice Date: " + inv["date"], "Due Date: " + inv["due"], "PO Number: " + inv["po"],
                 "Currency: " + inv["cur"], "", "Subtotal: " + money(inv["sub"]),
                 "Tax: " + money(inv["tax"]), "Total: " + money(inv["total"])]:
        dr.text((100, y), line, font=f, fill=50); y += 50
    for _ in range(9000):   # speckle noise
        x, yy = random.randint(0, 1239), random.randint(0, 1753)
        dr.point((x, yy), fill=random.randint(60, 200))
    img = img.rotate(2.2, resample=Image.BICUBIC, fillcolor=245).filter(ImageFilter.GaussianBlur(2.2))
    tmp = os.path.join(OUT, "_scan_tmp.png"); img.save(tmp)
    c = canvas.Canvas(os.path.join(OUT, fn), pagesize=A4)
    c.drawImage(ImageReader(tmp), 0, 0, width=W, height=H)
    c.save(); os.remove(tmp)

def inv(number, supplier, taxid, date, due, po, cur, items, address="", tax_override=None, total_override=None):
    sub = round(sum(q * p for _, q, p in items), 2)
    tax = round(sub * 0.075, 2) if tax_override is None else tax_override
    total = round(sub + tax, 2) if total_override is None else total_override
    return dict(number=number, supplier=supplier, taxid=taxid, date=date, due=due, po=po, cur=cur,
                items=items, address=address, sub=sub, tax=tax, total=total)

# 1 valid (also the original for #4)
i1 = inv("INV-2026-0101", "Northwind Office Supplies Ltd", "TIN-1001-NW", "2026-11-02", "2026-12-02", "PO-55001", "USD",
         [("A4 Paper (box)", 10, 25.00), ("Printer toner", 5, 120.00)], "45 Commerce Way, Lagos")
layout_a("INV_01_valid.pdf", i1)

# 2 missing supplier name and tax ID
i2 = inv("INV-2026-0102", "", "", "2026-11-05", "2026-12-05", "PO-55002", "USD",
         [("Courier services, October", 1, 840.00)])
layout_b("INV_02_missing_supplier.pdf", i2)

# 3 wrong total (should be 2,580.00, document says 2,680.00)
i3 = inv("BL-88231", "Bright Logistics Co", "TIN-2002-BL", "2026-11-08", "2026-12-08", "PO-55003", "USD",
         [("Freight Lagos to Ibadan", 4, 600.00)], "7 Dock Street, Lagos", total_override=2680.00)
layout_a("INV_03_wrong_total.pdf", i3)

# 4 duplicate of #1: same supplier + invoice number, different layout
layout_b("INV_04_duplicate.pdf", i1)

# 5 invalid date: due date is before invoice date
i5 = inv("ST-4471", "Savanna Tech Solutions", "TIN-3003-ST", "2026-11-20", "2026-10-20", "PO-55005", "NGN",
         [("Network installation", 2, 150000.00)], "18 Innovation Hub, Ibadan")
layout_a("INV_05_invalid_date.pdf", i5)

# 6 unreadable: image only
i6 = inv("HPM-2290", "Harbor Print & Media", "TIN-4004-HP", "2026-11-12", "2026-12-12", "PO-55006", "EUR",
         [("Brochure printing", 500, 1.20)])
layout_scan("INV_06_unreadable.pdf", i6)

# 7 inconsistent supplier: correct name, wrong Tax ID (reference says TIN-5005-MC)
i7 = inv("MCS-1187", "Meridian Cleaning Services", "TIN-9999-XX", "2026-11-15", "2026-12-15", "PO-55007", "GBP",
         [("Office cleaning, November", 1, 960.00)], "3 Park Lane, Abuja")
layout_b("INV_07_inconsistent_supplier.pdf", i7)
print("Done:", sorted(os.listdir(OUT)))
