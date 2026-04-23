"""
HDFC Bank Statement PDF Generator
Design  : final_pdf_v5.py  (approved layout — Times fonts, exact column widths,
                             closed-box borders, per-page row packing, footer)
Data    : dynamic from generate_statement_pdf() caller
"""

import io, os
from datetime import datetime
from decimal import Decimal

from reportlab.lib               import colors
from reportlab.lib.pagesizes     import A4
from reportlab.lib.units         import mm
from reportlab.lib.styles        import ParagraphStyle
from reportlab.lib.enums         import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.platypus          import (
    BaseDocTemplate, Frame, PageTemplate,
    Table, TableStyle, Paragraph, Spacer, Image, PageBreak
)
from reportlab.pdfgen            import canvas as rl_canvas

# Import for PDF encryption/password protection
try:
    from reportlab.lib.pdfencrypt import StandardEncryption
    PDF_ENCRYPTION_AVAILABLE = True
except ImportError:
    PDF_ENCRYPTION_AVAILABLE = False
    print("Warning: PDF encryption not available. Install reportlab with encryption support.")

# ── Page geometry (from final_pdf_v5) ─────────────────────────────────────────
PAGE_W, PAGE_H = A4
L_MARGIN  = 7 * mm
R_MARGIN  = 3 * mm
SUMMARY_W = 578.27
USABLE_W  = PAGE_W - L_MARGIN - R_MARGIN
FOOTER_H  = 60.0

# ── Colors (from final_pdf_v5) ─────────────────────────────────────────────────
BLACK       = colors.black
HDR_BG      = colors.HexColor("#C5E0F5")
ROW_BG      = colors.HexColor("#e7ffff")
BORDER      = colors.HexColor("#5a5f5e")
DARK_BLUE   = colors.HexColor("#040083")
MEDIUM_BLUE = colors.HexColor("#0070C0")

# ── Header column widths (from final_pdf_v5) ───────────────────────────────────
COL1_W  = 90 * mm + 20
COL2_W  = 8  * mm
COL3_W  = USABLE_W - COL1_W - COL2_W
LABEL_W = 26 * mm
VALUE_W = COL3_W - LABEL_W

# ── Transaction column widths (from final_pdf_v5) ─────────────────────────────
T_DATE = 39.6
T_CHQ  = 102.0
T_VDT  = 43.6
T_WD   = 67.4
T_DEP  = 67.4
T_BAL  = 73.3
T_NARR = USABLE_W - T_DATE - T_CHQ - T_VDT - T_WD - T_DEP - T_BAL
COL_W  = [T_DATE, T_NARR, T_CHQ, T_VDT, T_WD, T_DEP, T_BAL]

# ── Logo path — use pdf_logo.png from same directory ─────────────────────────
LOGO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pdf_logo.png')


# ── Paragraph style helper ─────────────────────────────────────────────────────
def S(name, fs=8, fn="Times-Roman", al=TA_LEFT, tc=BLACK, ld=None):
    return ParagraphStyle(name, fontSize=fs, fontName=fn,
                          alignment=al, textColor=tc, leading=ld or fs * 1.4)

sNom = S("sNom", fs=8)

# Transaction table paragraph styles
sTH  = ParagraphStyle("sTH",  fontSize=7, fontName="Times-Bold",  alignment=TA_CENTER, textColor=BLACK, leading=9)
sTHR = ParagraphStyle("sTHR", fontSize=7, fontName="Times-Bold",  alignment=TA_RIGHT,  textColor=BLACK, leading=9)
sTD  = ParagraphStyle("sTD",  fontSize=7, fontName="Times-Roman", alignment=TA_LEFT,   textColor=BLACK, leading=13)
sTDM = ParagraphStyle("sTDM", fontSize=7, fontName="Times-Roman", alignment=TA_LEFT,   textColor=BLACK, leading=14)
sTDC = ParagraphStyle("sTDC", fontSize=7, fontName="Times-Roman", alignment=TA_CENTER, textColor=BLACK, leading=9)
sTDR = ParagraphStyle("sTDR", fontSize=7, fontName="Times-Roman", alignment=TA_RIGHT,  textColor=BLACK, leading=9)


# ── INR formatter ──────────────────────────────────────────────────────────────
def fmt_inr(amount):
    """Format number as Indian currency string e.g. 1,23,456.78"""
    if amount is None:
        return ""
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return ""
    negative = amount < 0
    amount   = abs(amount)
    paise    = round((amount - int(amount)) * 100)
    rupees   = int(amount)
    s = str(rupees)
    if len(s) <= 3:
        grouped = s
    else:
        last3 = s[-3:]
        rest  = s[:-3]
        parts = []
        while rest:
            parts.append(rest[-2:])
            rest = rest[:-2]
        parts.reverse()
        grouped = ",".join(p for p in parts if p) + "," + last3
    return f"{'-' if negative else ''}{grouped}.{paise:02d}"


# ===========================================================================
# HEADER BUILDERS  (design from final_pdf_v5, data injected dynamically)
# ===========================================================================

def _build_account_details_tbl(account_details):
    """Right-side account details table. account_details = list of (label, value)."""
    COLON_W = 6
    LBL_W   = 56
    rows = []
    for i, (label, value) in enumerate(account_details):
        fs  = 7.0
        ld  = 9.0
        sL = ParagraphStyle(f"lbl{i}", fontSize=fs, fontName="Times-Roman", alignment=TA_LEFT, leading=ld)
        sC = ParagraphStyle(f"col{i}", fontSize=fs, fontName="Times-Roman", alignment=TA_LEFT, leading=ld)
        sV = ParagraphStyle(f"val{i}", fontSize=fs, fontName="Times-Roman", alignment=TA_LEFT, leading=ld)
        rows.append([
            Paragraph(label,                    sL),
            Paragraph(":" if label else "",     sC),
            Paragraph(str(value),               sV),
        ])
    tbl = Table(rows, colWidths=[LBL_W, COLON_W, VALUE_W])
    tbl.setStyle(TableStyle([
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    return tbl


def _build_customer_box_tbl(box_lines):
    """Left-side customer address box with logo above it."""
    PAD_LEFT = 3 * mm
    logo = (Image(LOGO_PATH, width=42 * mm, height=13 * mm)
            if os.path.exists(LOGO_PATH)
            else Paragraph("HDFC BANK", S("logo", fs=12, fn="Helvetica-Bold")))
    logo_tbl = Table([[logo]], colWidths=[COL1_W])
    logo_tbl.setStyle(TableStyle([
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
    ]))

    box_rows = [[Paragraph(t, S(f"br{i}", fs=7.5, fn="Times-Roman"))]
                for i, t in enumerate(box_lines)]
    box_tbl = Table(box_rows, colWidths=[COL1_W])
    box_tbl.setStyle(TableStyle([
        ("BOX",           (0, 0), (-1, -1), 1.0, BLACK),
        ("TOPPADDING",    (0, 0), (-1, -1), 2.4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
        ("LEFTPADDING",   (0, 0), (-1, -1), PAD_LEFT),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 2),
        ("TOPPADDING",    (0, 0), (0,  0),  5),
        ("BOTTOMPADDING", (0, 0), (0,  0),  0),
        ("TOPPADDING",    (0, 6), (0,  7),  2),
        ("BOTTOMPADDING", (0, 6), (0,  7),  2),
        ("BOTTOMPADDING", (0, 7), (0,  7),  16),
    ]))
    combined = Table([[logo_tbl], [box_tbl]], colWidths=[COL1_W])
    combined.setStyle(TableStyle([
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
    ]))
    return combined


def _build_nomination_tbl(start_date, end_date):
    rows = [
        [Paragraph("Nomination :  Registered", S("nom2", fs=8, fn="Times-Roman"))],
        [Spacer(1, 5)],
        [Paragraph(
            "Statement From" + "\xa0" * 2 + ":" + "\xa0" * 2
            + start_date + "\xa0" * 13 + "To" + "\xa0" * 2 + ":" + "\xa0" * 2 + end_date,
            S("stmt2", fs=8, fn="Times-Roman"))],
    ]
    tbl = Table(rows, colWidths=[COL1_W])
    tbl.setStyle(TableStyle([
        ("TOPPADDING",    (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
    ]))
    return tbl


def _build_full_header_tbl(page_num, box_lines, account_details, start_date, end_date):
    row1 = Table([[
        Paragraph(f"Page No .: {page_num}", S("pn", fs=7, fn="Times-Roman", al=TA_RIGHT)),
        Paragraph("Statement of account",   S("sa", fs=7, fn="Times-Roman", al=TA_RIGHT)),
    ]], colWidths=[USABLE_W / 2, USABLE_W / 2])
    row1.setStyle(TableStyle([
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (1, 0), (1,  0),  55),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("ALIGN",         (0, 0), (0,  0),  "RIGHT"),
    ]))
    row2 = Table([[
        _build_customer_box_tbl(box_lines),
        Paragraph("", sNom),
        _build_account_details_tbl(account_details),
    ]], colWidths=[COL1_W, COL2_W, COL3_W])
    row2.setStyle(TableStyle([
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("VALIGN",        (2, 0), (2,  0),  "BOTTOM"),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
    ]))
    row3 = Table([[
        _build_nomination_tbl(start_date, end_date),
        Paragraph("", sNom),
        Paragraph("", sNom),
    ]], colWidths=[COL1_W, COL2_W, COL3_W])
    row3.setStyle(TableStyle([
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
    ]))
    header = Table([[row1], [row2], [row3]], colWidths=[USABLE_W])
    header.setStyle(TableStyle([
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    return header


def _measure_header_height(box_lines, account_details, start_date, end_date):
    buf = io.BytesIO()
    c   = rl_canvas.Canvas(buf, pagesize=A4)
    tbl = _build_full_header_tbl(1, box_lines, account_details, start_date, end_date)
    _, h = tbl.wrapOn(c, USABLE_W, PAGE_H)
    return h


# ===========================================================================
# FOOTER  (from final_pdf_v5)
# ===========================================================================
def _draw_footer(c):
    x = L_MARGIN
    y = 1 * mm
    c.setFont("Times-Roman", 6.5)
    c.setFillColor(BLACK)
    c.drawString(x, y,
        "Registered Office Address: HDFC Bank House,Senapati Bapat Marg,Lower Parel,Mumbai 400013")
    y += 7
    c.drawString(x, y,
        "HDFC Bank GSTIN number details are available at "
        "https://www.hdfcbank.com/personal/making-payments/online-tax-payment/goods-and-service-tax.")
    y += 7
    c.setFont("Times-Bold", 6.5)
    c.drawString(x, y, "State account branch GSTN:33AAACH2702H1Z7")
    y += 7
    c.setFont("Times-Roman", 6.5)
    c.drawString(x, y, "this statement.")
    y += 7
    c.drawString(x, y,
        "Contents of this statement will be considered correct if no error is reported within 30 days of "
        "receipt of statement.The address on this statement is that on record with the Bank as at the day of requesting")
    y += 7
    c.setFont("Times-Roman", 7)
    c.setFillColor(colors.HexColor("#0201fc"))
    c.drawString(x, y, "*Closing balance includes funds earmarked for hold and uncleared funds")
    y += 8
    c.setFont("Times-Bold", 8)
    c.setFillColor(colors.HexColor("#0201fc"))
    c.setStrokeColor(colors.HexColor("#0201fc"))
    c.setLineWidth(0.4)
    c.drawString(x, y, "HDFC BANK LIMITED")
    c.drawString(x + 0.3, y, "HDFC BANK LIMITED")


# ===========================================================================
# TRANSACTION TABLE  (from final_pdf_v5)
# ===========================================================================
def _txn_header_row():
    return [
        Paragraph("Date",            sTH),
        Paragraph("Narration",       sTH),
        Paragraph("Chq./Ref.No.",    sTH),
        Paragraph("Value Dt",        sTH),
        Paragraph("Withdrawal Amt.", sTHR),
        Paragraph("Deposit Amt.",    sTH),
        Paragraph("Closing Balance", sTH),
    ]


def _make_row(date, narr, chq, vdt, wd, dep, bal):
    narr_style = sTDM if len(str(narr)) > 40 else sTD
    return [
        Paragraph(str(date),        sTDC),
        Paragraph(str(narr),        narr_style),
        Paragraph(str(chq),         sTDR),
        Paragraph(str(vdt),         sTDC),
        Paragraph(fmt_inr(wd),      sTDR),
        Paragraph(fmt_inr(dep),     sTDR),
        Paragraph(fmt_inr(bal),     sTDR),
    ]


def _make_table(rows, frame_h, dummy_canvas, is_last_page, has_header=True):
    def build(extra_per_row=0):
        tbl = Table(rows, colWidths=COL_W)
        bp = 3 + extra_per_row
        style = []
        if has_header:
            style += [
                ("BACKGROUND",    (0, 0), (-1,  0), colors.HexColor("#e7ffff")),
                ("FONTNAME",      (0, 0), (-1,  0), "Times-Bold"),
                ("FONTSIZE",      (0, 0), (-1,  0), 7),
                ("TEXTCOLOR",     (0, 0), (-1,  0), colors.black),
                ("TOPPADDING",    (0, 0), (-1,  0), 3),
                ("BOTTOMPADDING", (0, 0), (-1,  0), 3),
                ("LEFTPADDING",   (0, 0), (-1,  0), 3),
                ("RIGHTPADDING",  (0, 0), (-1,  0), 3),
                ("VALIGN",        (0, 0), (-1,  0), "MIDDLE"),
                ("LINEBELOW",     (0, 0), (-1,  0), 0.5, colors.HexColor("#5a5f5e")),
            ]
            data_start = 1
        else:
            data_start = 0
        style += [
            ("BACKGROUND",    (0, data_start), (-1, -1), colors.HexColor("#e7ffff")),
            ("FONTNAME",      (0, data_start), (-1, -1), "Times-Roman"),
            ("FONTSIZE",      (0, data_start), (-1, -1), 7),
            ("TOPPADDING",    (0, data_start), (-1, -1), 3),
            ("BOTTOMPADDING", (0, data_start), (-1, -1), bp),
            ("LEFTPADDING",   (0, data_start), (-1, -1), 3),
            ("LEFTPADDING",   (1, data_start), (1,  -1), 0),
            ("RIGHTPADDING",  (0, data_start), (-1, -1), 3),
            ("RIGHTPADDING",  (2, data_start), (2,  -1), 4),
            ("VALIGN",        (0, data_start), (-1, -1), "TOP"),
            ("BOX",           (0, 0), (-1, -1), 0.5, colors.HexColor("#5a5f5e")),
            ("LINEAFTER",     (0, 0), (-2, -1), 0.5, colors.HexColor("#5a5f5e")),
        ]
        tbl.setStyle(TableStyle(style))
        return tbl

    if is_last_page:
        return build(0)

    tbl = build(0)
    _, tbl_h = tbl.wrapOn(None, USABLE_W, frame_h)
    gap = frame_h - tbl_h
    if gap <= 0 or len(rows) <= 1:
        return tbl
    n_data = len(rows) - (1 if has_header else 0)
    extra  = gap / n_data
    tbl    = build(extra)
    _, tbl_h2 = tbl.wrapOn(None, USABLE_W, frame_h)
    remainder = frame_h - tbl_h2
    if remainder > 0.01:
        last = len(rows) - 1
        tbl.setStyle(TableStyle([
            ("BOTTOMPADDING", (0, last), (-1, last), 3 + extra + remainder),
        ]))
    return tbl


def _build_txn_pages(txn_rows_data, frame_h):
    """Pack transaction rows per page using cumulative table measurement."""
    header_row = _txn_header_row()
    all_data   = [_make_row(*r) for r in txn_rows_data]

    pages = []
    i          = 0
    first_page = True
    while i < len(all_data):
        rows_so_far = [header_row] if first_page else []
        while i < len(all_data):
            test_rows = rows_so_far + [all_data[i]]
            t = Table(test_rows, colWidths=COL_W)
            t.wrapOn(None, USABLE_W, frame_h)
            if t._height > frame_h:
                break
            rows_so_far = test_rows
            i += 1
        if not rows_so_far:
            # safety: force at least one row to avoid infinite loop
            rows_so_far = ([header_row] if first_page else []) + [all_data[i]]
            i += 1
        pages.append(rows_so_far)
        first_page = False

    buf   = io.BytesIO()
    dummy = rl_canvas.Canvas(buf, pagesize=A4)
    story = []
    for p_idx, page_rows in enumerate(pages):
        is_last = (p_idx == len(pages) - 1)
        has_hdr = (p_idx == 0)
        tbl = _make_table(page_rows, frame_h, dummy, is_last, has_header=has_hdr)
        story.append(tbl)
        if not is_last:
            story.append(PageBreak())
    return story


# ===========================================================================
# SUMMARY SECTION  (design from final_pdf_v5, data dynamic)
# ===========================================================================
def _build_summary_section(summary_data):
    sBase = lambda name, fs, fn, tc, ld=None: ParagraphStyle(
        name, fontSize=fs, fontName=fn, textColor=tc, leading=ld or fs * 1.4)

    d = summary_data
    elems = []
    elems.append(Spacer(1, 5 * mm))
    elems.append(Paragraph(
        "STATEMENT SUMMARY  :-",
        sBase("sumhd", 8, "Times-Bold", BLACK, 12)))
    elems.append(Spacer(1, 3 * mm))

    INNER_PAD     = 6
    ORIG_COL_W    = 85.04
    REST_COL      = ORIG_COL_W
    CONTENT_W_SUM = SUMMARY_W - 2 * INNER_PAD
    FIRST_COL     = CONTENT_W_SUM - REST_COL * 5

    sHB  = ParagraphStyle("smHdr",  fontSize=7, fontName="Times-Bold",   alignment=TA_CENTER, textColor=BLACK, leading=10)
    sDC  = ParagraphStyle("smDatC", fontSize=7, fontName="Times-Roman",  alignment=TA_CENTER, textColor=BLACK, leading=10)
    sMB  = ParagraphStyle("smMeta", fontSize=7.5, fontName="Times-Bold", alignment=TA_CENTER, textColor=BLACK, leading=11)
    sDisc = ParagraphStyle("smDisc", fontSize=7.5, fontName="Times-Roman", alignment=TA_LEFT, textColor=BLACK, leading=13)

    sum_tbl = Table([
        [Paragraph("Opening Balance", sHB),
         Paragraph("Dr Count",        sHB),
         Paragraph("Cr Count",        sHB),
         Paragraph("Debits",          sHB),
         Paragraph("Credits",         sHB),
         Paragraph("Closing Bal",     sHB)],
        [Paragraph(fmt_inr(d["opening_balance"]),  sDC),
         Paragraph(str(d["dr_count"]),             sDC),
         Paragraph(str(d["cr_count"]),             sDC),
         Paragraph(fmt_inr(d["total_debits"]),     sDC),
         Paragraph(fmt_inr(d["total_credits"]),    sDC),
         Paragraph(fmt_inr(d["closing_balance"]),  sDC)],
    ], colWidths=[FIRST_COL] + [REST_COL] * 5)
    sum_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), colors.white),
        ("TOPPADDING",    (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("LEFTPADDING",   (0, 0), (0,  -1), 88),
        ("LEFTPADDING",   (1, 0), (1,  -1), 20),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
    ]))

    meta_tbl = Table([[
        Paragraph(f"Generated On: {d['generated_on']}",               sMB),
        Paragraph(f"Generated By: {d['generated_by']}",               sMB),
        Paragraph(f"Requesting Branch Code: {d['requesting_branch_code']}", sMB),
    ]], colWidths=[ORIG_COL_W * 2] * 3)
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), colors.white),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 3),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 3),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
    ]))

    RIGHT_COL = 146
    LEFT_COL  = CONTENT_W_SUM - RIGHT_COL
    disc_tbl = Table([[
        Paragraph("", sDisc),
        Paragraph("This is a computer generated statement and does<br/>not require signature.", sDisc),
    ]], colWidths=[LEFT_COL, RIGHT_COL])
    disc_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), colors.white),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))

    LIGHT_GREY = colors.HexColor("#dddddd")
    outer = Table([
        [sum_tbl],
        [Spacer(1, 4 * mm)],
        [meta_tbl],
        [Spacer(1, 110)],
        [disc_tbl],
    ], colWidths=[SUMMARY_W])
    outer.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), colors.white),
        ("BOX",           (0, 0), (-1, -1), 0.5, LIGHT_GREY),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), INNER_PAD),
        ("LEFTPADDING",   (0, 0), (-1, -1), INNER_PAD),
        ("RIGHTPADDING",  (0, 0), (-1, -1), INNER_PAD),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    elems.append(outer)
    return elems


# ===========================================================================
# PAGE CALLBACK
# ===========================================================================
class _PageDrawer:
    def __init__(self, header_h, box_lines, account_details, start_date, end_date):
        self.page_num       = 0
        self.header_h       = header_h
        self.box_lines      = box_lines
        self.account_details = account_details
        self.start_date     = start_date
        self.end_date       = end_date

    def __call__(self, canvas, doc):
        self.page_num += 1
        canvas.saveState()
        _draw_footer(canvas)
        tbl = _build_full_header_tbl(
            self.page_num,
            self.box_lines,
            self.account_details,
            self.start_date,
            self.end_date,
        )
        tbl.wrapOn(canvas, USABLE_W, PAGE_H)
        tbl.drawOn(canvas, L_MARGIN, PAGE_H - 10 * mm - self.header_h)
        canvas.restoreState()


# ===========================================================================
# PUBLIC API  — drop-in replacement for the old generate_statement_pdf()
# ===========================================================================
def generate_statement_pdf(account_info, transactions, start_date, end_date, opening_balance=0):
    """
    Generate an HDFC-style bank statement PDF.

    Parameters
    ----------
    account_info : dict
        Keys used: name, address_line1, address_line2, city, state, pincode,
                   branch, email, customer_id, account_number, open_date
    transactions : list[dict]
        Each dict: transaction_date (datetime or str), description,
                   reference_id, debit_amount, credit_amount
    start_date   : str  e.g. "01/04/2024"
    end_date     : str  e.g. "31/03/2025"
    opening_balance : float

    Returns
    -------
    (BytesIO, filename_str)
    """
    ai = account_info

    # ── Build customer address box lines ──────────────────────────────────
    title    = "MR" if not ai.get('name', '').upper().startswith(('MS', 'MRS')) else "MS"
    box_lines = [
        f"{title}    {ai.get('name', '').upper()}",
        ai.get('address_line1', ''),
        ai.get('address_line2', ''),
        ".",
        f"{ai.get('city','').upper()} {ai.get('pincode','')}",
        ai.get('state', '').upper(),
        "",
        "JOINT HOLDERS :",
    ]

    # ── Build account details rows ────────────────────────────────────────
    acc_num = str(ai.get('account_number', ''))
    account_details = [
        ("Account Branch", ai.get('branch', 'R.K.SALAI')),
        ("Address",        "HDFC BANK LTD"),
        ("",               "DOOR NO 39, 23 1ST FLOOR"),
        ("",               "DR RADHAKRISHNAN SALAI"),
        ("City",           ai.get('city', 'CHENNAI')),
        ("State",          ai.get('state', 'TAMIL NADU')),
        ("Phone no.",      "18002600/18001600"),
        ("OD Limit",       "0               Currency : INR"),
        ("Email",          ai.get('email', '').upper()),
        ("Cust ID",        str(ai.get('customer_id', ''))),
        ("Account No",     f"{acc_num}   SALARY FAMILY GROUP"),
        ("A/C Open Date",  ai.get('open_date', '')),
        ("Account Status", "Regular"),
        ("RTGS/NEFT IFSC", "HDFC0001097            MICR : 600240053"),
        ("Branch Code",    "1097"),
        ("Account Type",   "SAVINGS A/C - RESIDENT (100)"),
    ]

    # ── Convert transactions → tuple rows for the table ──────────────────
    running_bal = float(opening_balance)
    txn_rows    = []
    dr_count    = 0
    cr_count    = 0
    total_deb   = 0.0
    total_crd   = 0.0

    for t in transactions:
        dt = t.get('transaction_date', '')
        if isinstance(dt, datetime):
            date_str = dt.strftime('%d/%m/%y')
        elif isinstance(dt, str) and len(dt) >= 10:
            try:
                date_str = datetime.strptime(dt[:10], '%Y-%m-%d').strftime('%d/%m/%y')
            except ValueError:
                date_str = dt[:8]
        else:
            date_str = str(dt)

        deb = float(t.get('debit_amount',  0) or 0)
        crd = float(t.get('credit_amount', 0) or 0)
        running_bal += crd - deb
        total_deb   += deb
        total_crd   += crd
        if deb > 0:
            dr_count += 1
        if crd > 0:
            cr_count += 1

        txn_rows.append((
            date_str,
            t.get('description', ''),
            t.get('reference_id', '') or '',
            date_str,                          # Value Dt = transaction date
            deb if deb else None,
            crd if crd else None,
            round(running_bal, 2),
        ))

    closing_balance = running_bal

    # ── Summary data ──────────────────────────────────────────────────────
    summary_data = {
        "opening_balance":        float(opening_balance),
        "dr_count":               dr_count,
        "cr_count":               cr_count,
        "total_debits":           total_deb,
        "total_credits":          total_crd,
        "closing_balance":        round(closing_balance, 2),
        "generated_on":           datetime.now().strftime('%d-%b-%Y %H:%M:%S').upper(),
        "generated_by":           str(ai.get('customer_id', '')),
        "requesting_branch_code": "1097",
    }

    # ── Measure header height ─────────────────────────────────────────────
    header_h  = _measure_header_height(box_lines, account_details, start_date, end_date)
    frame_bot = FOOTER_H
    frame_top = PAGE_H - 10 * mm - header_h
    frame_h   = frame_top - frame_bot

    # ── Build story ───────────────────────────────────────────────────────
    story = _build_txn_pages(txn_rows, frame_h)
    story += _build_summary_section(summary_data)

    # ── Assemble document ─────────────────────────────────────────────────
    frame  = Frame(
        L_MARGIN, frame_bot,
        USABLE_W, frame_h,
        leftPadding=0, rightPadding=0,
        topPadding=0,  bottomPadding=0,
        id="body", showBoundary=0,
    )
    drawer = _PageDrawer(header_h, box_lines, account_details, start_date, end_date)
    tmpl   = PageTemplate(id="main", frames=[frame], onPage=drawer)

    acc_last4 = acc_num[-4:] if len(acc_num) >= 4 else acc_num
    filename  = f"Acct_Statement_XXXXXXXX{acc_last4}_{datetime.now().strftime('%d%m%Y')}.pdf"

    buf = io.BytesIO()
    
    # Create document with password protection using customer ID
    customer_id = str(ai.get('customer_id', ''))
    
    if PDF_ENCRYPTION_AVAILABLE and customer_id:
        # Create password-protected PDF using customer ID as password
        doc = BaseDocTemplate(
            buf, pagesize=A4,
            leftMargin=L_MARGIN, rightMargin=R_MARGIN,
            topMargin=0, bottomMargin=0,
            title=filename,
            author="HDFC Bank Limited",
            subject="Account Statement",
            encrypt=StandardEncryption(customer_id, canPrint=1, canModify=0, canCopy=0, canAnnotate=0)
        )
        print(f"🔒 PDF password protected with customer ID: {customer_id}")
    else:
        # Fallback to non-encrypted PDF
        doc = BaseDocTemplate(
            buf, pagesize=A4,
            leftMargin=L_MARGIN, rightMargin=R_MARGIN,
            topMargin=0, bottomMargin=0,
            title=filename,
            author="HDFC Bank Limited",
            subject="Account Statement",
        )
        if not PDF_ENCRYPTION_AVAILABLE:
            print("⚠️  PDF encryption not available - PDF will not be password protected")
        else:
            print("⚠️  No customer ID provided - PDF will not be password protected")
    
    doc.addPageTemplates([tmpl])
    doc.build(story)
    buf.seek(0)
    return buf, filename