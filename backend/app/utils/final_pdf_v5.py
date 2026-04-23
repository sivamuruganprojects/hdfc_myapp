"""
HDFC Bank Statement - Complete PDF
- Header: Platypus table rendered via drawOn onto canvas each page
- Footer: canvas draw pinned to page bottom
- Transactions: logic from transaction_table.py — per-page split with closed BOX borders
"""

import io, os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate,
    Table, TableStyle, Paragraph, Spacer, Image, PageBreak
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.pdfgen import canvas as rl_canvas

PAGE_W, PAGE_H = A4
L_MARGIN  = 7 * mm
R_MARGIN  = 3 * mm
SUMMARY_W = 578.27   # fixed — keeps summary box at its current width regardless of margins
USABLE_W  = PAGE_W - L_MARGIN - R_MARGIN
BLACK     = colors.black

# Transaction table colors (from transaction_table.py)
HDR_BG  = colors.HexColor("#C5E0F5")   # light blue header
ROW_BG  = colors.HexColor("#e7ffff")   # very light blue all rows
BORDER  = colors.HexColor("#5a5f5e")   # medium blue border
HDR_TX  = colors.HexColor("#1F3864")   # dark navy header text

# Footer colors
DARK_BLUE   = colors.HexColor("#040083")
MEDIUM_BLUE = colors.HexColor("#0070C0")

# Logo embedded as base64 — no external file needed, works anywhere
import base64 as _b64, tempfile as _tmp
_LOGO_B64 = "/9j/4AAQSkZJRgABAQEAYABgAAD/4QLaRXhpZgAATU0AKgAAAAgABAE7AAIAAAAFAAABSodpAAQAAAABAAABUJydAAEAAAAKAAACyOocAAcAAAEMAAAAPgAAAAAc6gAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAREVMTAAAAAWQAwACAAAAFAAAAp6QBAACAAAAFAAAArKSkQACAAAAAzU3AACSkgACAAAAAzU3AADqHAAHAAABDAAAAZIAAAAAHOoAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADIwMjY6MDI6MTggMTI6NTA6MDYAMjAyNjowMjoxOCAxMjo1MDowNgAAAEQARQBMAEwAAAD/4QQXaHR0cDovL25zLmFkb2JlLmNvbS94YXAvMS4wLwA8P3hwYWNrZXQgYmVnaW49J++7vycgaWQ9J1c1TTBNcENlaGlIenJlU3pOVGN6a2M5ZCc/Pg0KPHg6eG1wbWV0YSB4bWxuczp4PSJhZG9iZTpuczptZXRhLyI+PHJkZjpSREYgeG1sbnM6cmRmPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5LzAyLzIyLXJkZi1zeW50YXgtbnMjIj48cmRmOkRlc2NyaXB0aW9uIHJkZjphYm91dD0idXVpZDpmYWY1YmRkNS1iYTNkLTExZGEtYWQzMS1kMzNkNzUxODJmMWIiIHhtbG5zOmRjPSJodHRwOi8vcHVybC5vcmcvZGMvZWxlbWVudHMvMS4xLyIvPjxyZGY6RGVzY3JpcHRpb24gcmRmOmFib3V0PSJ1dWlkOmZhZjViZGQ1LWJhM2QtMTFkYS1hZDMxLWQzM2Q3NTE4MmYxYiIgeG1sbnM6eG1wPSJodHRwOi8vbnMuYWRvYmUuY29tL3hhcC8xLjAvIj48eG1wOkNyZWF0ZURhdGU+MjAyNi0wMi0xOFQxMjo1MDowNi41NzM8L3htcDpDcmVhdGVEYXRlPjwvcmRmOkRlc2NyaXB0aW9uPjxyZGY6RGVzY3JpcHRpb24gcmRmOmFib3V0PSJ1dWlkOmZhZjViZGQ1LWJhM2QtMTFkYS1hZDMxLWQzM2Q3NTE4MmYxYiIgeG1sbnM6ZGM9Imh0dHA6Ly9wdXJsLm9yZy9kYy9lbGVtZW50cy8xLjEvIj48ZGM6Y3JlYXRvcj48cmRmOlNlcSB4bWxuczpyZGY9Imh0dHA6Ly93d3cudzMub3JnLzE5OTkvMDIvMjItcmRmLXN5bnRheC1ucyMiPjxyZGY6bGk+REVMTDwvcmRmOmxpPjwvcmRmOlNlcT4NCgkJCTwvZGM6Y3JlYXRvcj48L3JkZjpEZXNjcmlwdGlvbj48L3JkZjpSREY+PC94OnhtcG1ldGE+DQogICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgCiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAKICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgPD94cGFja2V0IGVuZD0ndyc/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"
_logo_tmp = _tmp.NamedTemporaryFile(suffix='.jpg', delete=False)
_logo_tmp.write(_b64.b64decode(_LOGO_B64))
_logo_tmp.close()
LOGO_PATH = _logo_tmp.name

# Header layout widths
COL1_W  = 90*mm + 20
COL2_W  = 8*mm
COL3_W  = USABLE_W - COL1_W - COL2_W
LABEL_W = 26*mm
VALUE_W = COL3_W - LABEL_W

# Transaction column widths (from transaction_table.py)
T_DATE = 39.6      # 14.0mm  — Date
T_CHQ  = 102.0     # reduced by 3pts from 105
T_VDT  = 43.6      # 15.4mm  — Value Dt
T_WD   = 67.4      # 23.8mm  — Withdrawal Amt.
T_DEP  = 67.4      # 23.8mm  — Deposit Amt.
T_BAL  = 73.3      # 29.4mm  — Closing Balance (matches original HDFC)
T_NARR = USABLE_W - T_DATE - T_CHQ - T_VDT - T_WD - T_DEP - T_BAL  # fills remaining (+10pts)
COL_W  = [T_DATE, T_NARR, T_CHQ, T_VDT, T_WD, T_DEP, T_BAL]

FOOTER_H = 60.0   # exact footer content height, no extra bottom margin

# ---------------------------------------------------------------------------
# Statement period & summary data
# ---------------------------------------------------------------------------
STATEMENT_PERIOD = ("01/04/2024", "31/03/2025")

SUMMARY_DATA = {
    "opening_balance":        24.54,
    "dr_count":               44,
    "cr_count":               34,
    "total_debits":           197803.69,
    "total_credits":          201272.54,
    "closing_balance":        3493.39,
    "generated_on":           "26-SEP-2025 17:15:25",
    "generated_by":           "251850705",
    "requesting_branch_code": "1097",
}

ACCOUNT_DETAILS = [
    ("Account Branch", "R.K.SALAI"),
    ("Address",        "HDFC BANK LTD"),
    ("",               "DOOR NO 39, 23 1ST FLOOR"),
    ("",               "DR RADHAKRISHNAN SALAI"),
    ("City",           "CHENNAI"),
    ("State",          "TAMIL NADU"),
    ("Phone no.",      "18002600/18001600"),
    ("OD Limit",       "0               Currency : INR"),
    ("Email",          "JOTHIMALAR1227@GMAIL.COM"),
    ("Cust ID",        "251850705"),
    ("Account No",     "50100648615067   SALARY FAMILY GROUP"),
    ("A/C Open Date",  "08/09/2023"),
    ("Account Status", "Regular"),
    ("RTGS/NEFT IFSC", "HDFC0001097            MICR : 600240053"),
    ("Branch Code",    "1097"),
    ("Account Type",   "SAVINGS A/C - RESIDENT (100)"),
]

TRANSACTIONS = [
    ("08/04/24", "IMPS-409910714919-SI CREVA CAPITAL SERVI CES PRIVATE LIMITED-YESB-XXXXXXXXXXX1176 -KISSHT FUND TRANSFER", "0000409910714919", "08/04/24", None,      12313.54, 12338.08),
    ("09/04/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000007747", "09/04/24", 10000.00, None,      2338.08),
    ("09/04/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000007750", "09/04/24",  2300.00, None,        38.08),
    ("01/07/24", "INTEREST PAID TILL 30-JUN-2024",                                 "000000000000000",  "30/06/24", None,        1.00,      39.08),
    ("08/07/24", "IMPS-419020956999-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000419020956999", "08/07/24", None,       10.00,      49.08),
    ("08/07/24", "IMPS-419020970856-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000419020970856", "08/07/24", None,     4952.00,    5001.08),
    ("08/07/24", "IMPS-419020978047-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000419020978047", "08/07/24", None,    21000.00,   26001.08),
    ("08/07/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000002595", "08/07/24", 10000.00, None,      16001.08),
    ("08/07/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000002596", "08/07/24", 10000.00, None,       6001.08),
    ("08/07/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000002599", "08/07/24",  5000.00, None,       1001.08),
    ("08/07/24", "IMPS-419021040811-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000419021040811", "08/07/24", None,     2000.00,    3001.08),
    ("09/07/24", "ATW-419188XXXXXX4112-S1ANCN42-CHENNAI",                          "0000000000007749", "09/07/24",  2000.00, None,       1001.08),
    ("22/07/24", "IMPS-420415942817-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000420415942817", "22/07/24", None,     1000.00,    2001.08),
    ("22/07/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000005311", "22/07/24",  1000.00, None,       1001.08),
    ("28/07/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000006470", "28/07/24",  1000.00, None,          1.08),
    ("03/08/24", "IMPS-421617555121-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000421617555121", "03/08/24", None,      200.00,      201.08),
    ("03/08/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000007634", "03/08/24",   200.00, None,           1.08),
    ("07/08/24", "IMPS-422010566709-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000422010566709", "07/08/24", None,    25000.00,   25001.08),
    ("07/08/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000008464", "07/08/24", 15000.00, None,      10001.08),
    ("07/08/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000008466", "07/08/24", 10000.00, None,          1.08),
    ("15/08/24", "IMPS-422814422680-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000422814422680", "15/08/24", None,     1000.00,    1001.08),
    ("15/08/24", "NWD-419188XXXXXX4112-NMAD0290-MADURAI",                          "0000422814006612", "15/08/24",  1000.00, None,          1.08),
    ("07/09/24", "IMPS-425113108516-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000425113108516", "07/09/24", None,    25000.00,   25001.08),
    ("07/09/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000004665", "07/09/24", 10000.00, None,      15001.08),
    ("07/09/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000004666", "07/09/24", 10000.00, None,       5001.08),
    ("07/09/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000004667", "07/09/24",  5000.00, None,          1.08),
    ("01/10/24", "INTEREST PAID TILL 30-SEP-2024",                                 "000000000000000",  "30/09/24", None,        2.00,       3.08),
    ("02/10/24", "IMPS-427620760306-KOTAK MAHINDRA BANK-KKBK-XXXXXXXXXX6022",      "0000427620760306", "02/10/24", None,        1.00,       4.08),
    ("04/10/24", "IMPS-427816511804-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000427816511804", "04/10/24", None,     2000.00,    2004.08),
    ("04/10/24", "NWD-419188XXXXXX4112-6BPBBANN-CHENNAI",                          "0000427816020258", "04/10/24",  2000.00, None,          4.08),
    ("05/10/24", "IMPS-427922283684-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000427922283684", "05/10/24", None,    15000.00,   15004.08),
    ("05/10/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000001205", "05/10/24", 10000.00, None,       5004.08),
    ("05/10/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000001206", "05/10/24",  5000.00, None,          4.08),
    ("06/10/24", "IMPS-428018725529-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000428018725529", "06/10/24", None,    15000.00,   15004.08),
    ("06/10/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000001453", "06/10/24", 10000.00, None,       5004.08),
    ("06/10/24", "ATW-419188XXXXXX4112-S1ACCN27-CHENNAI",                          "0000000000001454", "06/10/24",  5000.00, None,          4.08),
    ("26/10/24", "IMPS-430022139333-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000430022139333", "26/10/24", None,     4000.00,    4004.08),
    ("31/10/24", "ATW-419188XXXXXX4112-P1ENCN19-TIRUVALLUR",                       "0000000000004903", "31/10/24",  2000.00, None,       2004.08),
    ("31/10/24", "CASH DEPOSIT-419188XXXXXX4112-MADHAVARAM",                       "0000000000006190", "31/10/24", None,     1200.00,    3204.08),
    ("31/10/24", "IMPS-430521294753-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000430521294753", "31/10/24", None,      700.00,    3904.08),
    ("02/11/24", "IMPS-430710073176-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000430710073176", "02/11/24", None,       50.00,    4054.08),
    ("02/11/24", "ACH D-KMBLDRAOPERATIONS-RC613-1055300",                          "0000000638928529", "02/11/24",  3084.00, None,        970.08),
    ("07/11/24", "IMPS-431222325999-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000431222325999", "07/11/24", None,    15000.00,   15070.08),
    ("07/11/24", "NWD-419188XXXXXX4112-RH246801-CHENNAI",                          "0000431222018131", "07/11/24", 10000.00, None,       5070.08),
    ("09/11/24", "IMPS-431415937799-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000431415937799", "09/11/24", None,    27500.00,   27570.08),
    ("13/11/24", "CHQ PAID-MICR CTS-RK-SHRIRAM CHITS IPL",                        "0000000000000001", "13/11/24", 27200.00, None,        370.08),
    ("27/11/24", "IMPS-433213435269-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000433213435269", "27/11/24", None,     3500.00,    3865.94),
    ("02/12/24", "ACH D-KMBLDRAOPERATIONS-RC613-1902937",                          "0000001725239733", "02/12/24",  3084.00, None,        781.94),
    ("15/12/24", "IMPS-435016732042-SIVAMURUGAN B-ICIC-XXXXX3479-MOBILE DUE",      "0000435016732042", "15/12/24", None,     3500.00,    4281.94),
    ("29/12/24", "IMPS-436418785307-SIVAMURUGAN B-ICIC-XXXXX3479-ME",              "0000436418785307", "29/12/24", None,     5800.00,   10081.94),
]

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
def S(name, fs=8, fn="Times-Roman", al=TA_LEFT, tc=BLACK, ld=None):
    return ParagraphStyle(name, fontSize=fs, fontName=fn,
                          alignment=al, textColor=tc, leading=ld or fs*1.4)

sNom = S("sNom", fs=8)

# Transaction table styles — exact from transaction_table.py
sTH  = ParagraphStyle("sTH",  fontSize=7, fontName="Times-Bold",  alignment=TA_CENTER, textColor=BLACK,  leading=9)
sTHR = ParagraphStyle("sTHR", fontSize=7, fontName="Times-Bold",  alignment=TA_RIGHT,  textColor=BLACK,  leading=9)
sTD  = ParagraphStyle("sTD",  fontSize=7, fontName="Times-Roman", alignment=TA_LEFT,   textColor=BLACK,  leading=13)
sTDM = ParagraphStyle("sTDM", fontSize=7, fontName="Times-Roman", alignment=TA_LEFT,   textColor=BLACK,  leading=14)
sTDC = ParagraphStyle("sTDC", fontSize=7, fontName="Times-Roman", alignment=TA_CENTER, textColor=BLACK,  leading=9)
sTDR = ParagraphStyle("sTDR", fontSize=7, fontName="Times-Roman", alignment=TA_RIGHT,  textColor=BLACK,  leading=9)

# ---------------------------------------------------------------------------
# INR formatter
# ---------------------------------------------------------------------------
def fmt_inr(amount):
    if amount is None: return ""
    negative = amount < 0
    amount = abs(amount)
    paise  = round((amount - int(amount)) * 100)
    rupees = int(amount)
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
# HEADER — exact original Platypus table structure
# ===========================================================================
def build_account_details_tbl():
    COLON_W = 6
    LBL_W   = 56   # wide enough for "RTGS/NEFT IFSC" to fit on single line
    rows = []
    for i, (label, value) in enumerate(ACCOUNT_DETAILS):
        fs  = 7.0   # all rows 7.0pt (uniform +0.5pt increase)
        ld  = 9.0
        sCol     = ParagraphStyle(f"col{i}", fontSize=fs, fontName="Times-Roman",
                              alignment=TA_LEFT, leading=ld)
        sVal     = S(f"val{i}",  fs=fs, fn="Times-Roman", ld=ld)
        sLbl_row = S(f"lbl{i}",  fs=fs, fn="Times-Roman", ld=ld)
        rows.append([
            Paragraph(label,              sLbl_row),
            Paragraph(":" if label else "", sCol),
            Paragraph(value,              sVal),
        ])
    tbl = Table(rows, colWidths=[LBL_W, COLON_W, VALUE_W])
    tbl.setStyle(TableStyle([
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
    ]))
    return tbl

def build_customer_box_tbl():
    PAD_LEFT = 3*mm
    logo = Image(LOGO_PATH, width=42*mm, height=13*mm) if os.path.exists(LOGO_PATH) \
           else Paragraph("HDFC BANK", S("logo", fs=12, fn="Helvetica-Bold"))
    logo_tbl = Table([[logo]], colWidths=[COL1_W])
    logo_tbl.setStyle(TableStyle([
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 4),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
    ]))
    box_lines = [
        "MS    PONMALAR K",
        "D 323 AMARPRAKASH TEMPLE WAVES",
        "KUNDRATHUR ROAD THIRUMUDI VAKKAM",
        ".",
        "KANCHEEPURAM 600044",
        "TAMIL NADU",
        "",
        "JOINT HOLDERS :",
    ]
    box_rows = [[Paragraph(t, S(f"br{i}", fs=7.5, fn="Times-Roman"))]
                for i, t in enumerate(box_lines)]
    box_tbl = Table(box_rows, colWidths=[COL1_W])
    box_tbl.setStyle(TableStyle([
        ("BOX",           (0,0),(-1,-1), 1.0, BLACK),
        ("TOPPADDING",    (0,0),(-1,-1), 2.4),
        ("BOTTOMPADDING", (0,0),(-1,-1), 2.4),
        ("LEFTPADDING",   (0,0),(-1,-1), PAD_LEFT),
        ("RIGHTPADDING",  (0,0),(-1,-1), 2),
        ("TOPPADDING",    (0,0),(0, 0),  5),    # space above MS PONMALAR K
        ("BOTTOMPADDING", (0,0),(0, 0),  0),    # tighter gap below MS PONMALAR K
        ("TOPPADDING",    (0,6),(0, 7),  2),
        ("BOTTOMPADDING", (0,6),(0, 7),  2),
        ("BOTTOMPADDING", (0,7),(0, 7),  16),   # 2 line space after JOINT HOLDERS
    ]))
    combined = Table([[logo_tbl],[box_tbl]], colWidths=[COL1_W])
    combined.setStyle(TableStyle([
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
    ]))
    return combined

def build_nomination_tbl():
    rows = [
        [Paragraph("Nomination :  Registered", S("nom2", fs=8, fn="Times-Roman"))],
        [Spacer(1, 5)],
        [Paragraph("Statement From" + "\xa0"*2 + ":" + "\xa0"*2 + "01/04/2024" + "\xa0"*13 + "To" + "\xa0"*2 + ":" + "\xa0"*2 + "31/03/2025",
                   S("stmt2", fs=8, fn="Times-Roman"))],
    ]
    tbl = Table(rows, colWidths=[COL1_W])
    tbl.setStyle(TableStyle([
        ("TOPPADDING",    (0,0),(-1,-1), 3),
        ("BOTTOMPADDING", (0,0),(-1,-1), 3),
        ("LEFTPADDING",   (0,0),(-1,-1), 10),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
    ]))
    return tbl

def build_full_header_tbl(page_num):
    row1 = Table([[
        Paragraph(f"Page No .: {page_num}", S("pn", fs=7, fn="Times-Roman", al=TA_RIGHT)),
        Paragraph("Statement of account",   S("sa", fs=7, fn="Times-Roman", al=TA_RIGHT)),
    ]], colWidths=[USABLE_W/2, USABLE_W/2])
    row1.setStyle(TableStyle([
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 6),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (1,0),(1, 0),  55),
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
        ("ALIGN",         (0,0),(0, 0),  "RIGHT"),
    ]))
    row2 = Table([[
        build_customer_box_tbl(),
        Paragraph("", sNom),
        build_account_details_tbl(),
    ]], colWidths=[COL1_W, COL2_W, COL3_W])
    row2.setStyle(TableStyle([
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
        ("VALIGN",        (2,0),(2, 0),  "BOTTOM"),   # Account Type aligns with box bottom
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
    ]))
    row3 = Table([[
        build_nomination_tbl(),
        Paragraph("", sNom),
        Paragraph("", sNom),
    ]], colWidths=[COL1_W, COL2_W, COL3_W])
    row3.setStyle(TableStyle([
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
    ]))
    header = Table([[row1],[row2],[row3]], colWidths=[USABLE_W])
    header.setStyle(TableStyle([
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
    ]))
    return header

def measure_header_height():
    buf = io.BytesIO()
    c   = rl_canvas.Canvas(buf, pagesize=A4)
    tbl = build_full_header_tbl(1)
    _, h = tbl.wrapOn(c, USABLE_W, PAGE_H)
    return h

# ===========================================================================
# FOOTER
# ===========================================================================
def draw_footer(c):
    x = L_MARGIN
    y = 1*mm
    c.setFont("Times-Roman", 6.5); c.setFillColor(BLACK)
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
    c.setFont("Times-Roman", 7); c.setFillColor(colors.HexColor("#0201fc"))
    c.drawString(x, y,
        "*Closing balance includes funds earmarked for hold and uncleared funds")
    y += 8
    c.setFont("Times-Bold", 8); c.setFillColor(colors.HexColor("#0201fc"))
    c.setStrokeColor(colors.HexColor("#0201fc"))
    c.setLineWidth(0.4)
    c.drawString(x, y, "HDFC BANK LIMITED")
    # draw again slightly offset for extra weight
    c.drawString(x + 0.3, y, "HDFC BANK LIMITED")

# ===========================================================================
# TRANSACTION TABLE — logic from transaction_table.py
# ===========================================================================
def txn_header_row():
    return [
        Paragraph("Date",            sTH),
        Paragraph("Narration",       sTH),
        Paragraph("Chq./Ref.No.",    sTH),
        Paragraph("Value Dt",        sTH),
        Paragraph("Withdrawal Amt.", sTHR),
        Paragraph("Deposit Amt.",    sTH),
        Paragraph("Closing Balance", sTH),
    ]

def make_row(date, narr, chq, vdt, wd, dep, bal):
    narr_style = sTDM if len(narr) > 40 else sTD
    return [
        Paragraph(date,         sTDC),
        Paragraph(narr,         narr_style),
        Paragraph(chq,          sTDR),
        Paragraph(vdt,          sTDC),
        Paragraph(fmt_inr(wd),  sTDR),
        Paragraph(fmt_inr(dep), sTDR),
        Paragraph(fmt_inr(bal), sTDR),
    ]

def make_table(rows, frame_h, dummy_canvas, is_last_page, has_header=True):
    """
    Exact make_table() from transaction_table.py — same colors, same border style.
    On non-last pages: distribute remaining gap as equal extra BOTTOMPADDING
    across ALL data rows so the table stretches to fill the frame perfectly
    without any single row looking bloated.
    """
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
            ("LEFTPADDING",   (1, data_start), (1,  -1), 0),   # Narration: no left gap
            ("RIGHTPADDING",  (0, data_start), (-1, -1), 3),
            ("RIGHTPADDING",  (2, data_start), (2,  -1), 4),   # Chq/Ref: 4pt space after last char
            ("VALIGN",        (0, data_start), (-1, -1), "TOP"),
            ("BOX",           (0, 0), (-1, -1), 0.5, colors.HexColor("#5a5f5e")),
            ("LINEAFTER",     (0, 0), (-2, -1), 0.5, colors.HexColor("#5a5f5e")),
        ]
        tbl.setStyle(TableStyle(style))
        return tbl

    if is_last_page:
        return build(0)

    # Step 1: measure current height with base padding
    tbl = build(0)
    _, tbl_h = tbl.wrapOn(None, USABLE_W, frame_h)
    gap = frame_h - tbl_h

    if gap <= 0 or len(rows) <= 1:
        return tbl

    # Step 2: distribute gap equally across all data rows
    n_data_rows = len(rows) - (1 if has_header else 0)
    extra_per_row = gap / n_data_rows

    # Step 3: rebuild with distributed padding and fine-tune remainder
    tbl = build(extra_per_row)
    _, tbl_h2 = tbl.wrapOn(None, USABLE_W, frame_h)
    remainder = frame_h - tbl_h2

    # Step 4: add any tiny remainder to last row only
    if remainder > 0.01:
        last = len(rows) - 1
        tbl.setStyle(TableStyle([
            ("BOTTOMPADDING", (0, last), (-1, last), 3 + extra_per_row + remainder),
        ]))
    return tbl

def build_stmt_summary_section():
    """
    Inline 'STATEMENT SUMMARY :-' block appended in the story after the last
    transaction table, matching the reference layout.
    All summary content sits inside a single outer bordered box.
    """
    sBase = lambda name, fs, fn, tc, ld=None: ParagraphStyle(
        name, fontSize=fs, fontName=fn, textColor=tc, leading=ld or fs*1.4)

    d = SUMMARY_DATA

    elems = []
    elems.append(Spacer(1, 5*mm))

    # Heading (outside the border box)
    elems.append(Paragraph(
        "STATEMENT SUMMARY  :-",
        sBase("sumhd", 8, "Times-Bold", BLACK, 12)))
    elems.append(Spacer(1, 3*mm))

    # ── inner content ──────────────────────────────────────────────────────
    INNER_PAD  = 6
    INNER_W    = SUMMARY_W                   # outer box spans pinned summary width
    CONTENT_W  = INNER_W - 2 * INNER_PAD    # usable width inside padded cell

    # 1) Stats table — no internal borders, white background
    sHB  = ParagraphStyle("smHdr",  fontSize=7, fontName="Times-Bold",
                          alignment=TA_CENTER, textColor=BLACK, leading=10)
    sHBR = ParagraphStyle("smHdrR", fontSize=7, fontName="Times-Bold",
                          alignment=TA_RIGHT,  textColor=BLACK, leading=10)
    sDR  = ParagraphStyle("smDatR", fontSize=7, fontName="Times-Roman",
                          alignment=TA_RIGHT,  textColor=BLACK, leading=10)
    sDC  = ParagraphStyle("smDatC", fontSize=7, fontName="Times-Roman",
                          alignment=TA_CENTER, textColor=BLACK, leading=10)

    # First col wider to fit "Opening Balance" + 80pt left padding on single line
    ORIG_COL_W = 85.04
    REST_COL   = ORIG_COL_W   # keep the 5 right columns at original width
    CONTENT_W_SUM = SUMMARY_W - 2 * INNER_PAD   # usable width inside outer box
    FIRST_COL  = CONTENT_W_SUM - REST_COL * 5   # first col fills remaining space
    sum_tbl = Table([
        [Paragraph("Opening Balance", sHB),
         Paragraph("Dr Count",        sHB),
         Paragraph("Cr Count",        sHB),
         Paragraph("Debits",          sHB),
         Paragraph("Credits",         sHB),
         Paragraph("Closing Bal",     sHB)],
        [Paragraph(fmt_inr(d["opening_balance"]), sDC),
         Paragraph(str(d["dr_count"]),             sDC),
         Paragraph(str(d["cr_count"]),             sDC),
         Paragraph(fmt_inr(d["total_debits"]),     sDC),
         Paragraph(fmt_inr(d["total_credits"]),    sDC),
         Paragraph(fmt_inr(d["closing_balance"]),  sDC)],
    ], colWidths=[FIRST_COL] + [REST_COL]*5)
    sum_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,-1), colors.white),
        ("FONTSIZE",      (0,0),(-1,-1), 7),
        ("TOPPADDING",    (0,0),(-1,-1), 1),
        ("BOTTOMPADDING", (0,0),(-1,-1), 1),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
        ("LEFTPADDING",   (0,0),(0,-1),  88),
        ("LEFTPADDING",   (1,0),(1,-1),  20),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
    ]))

    # 2) Metadata row — bold, center aligned, 3 columns
    sMB = ParagraphStyle("smMetaBold", fontSize=7.5, fontName="Times-Bold",
                         alignment=TA_CENTER, textColor=BLACK, leading=11)
    meta_tbl = Table([[
        Paragraph(f"Generated On: {d['generated_on']}",                      sMB),
        Paragraph(f"Generated By: {d['generated_by']}",                      sMB),
        Paragraph(f"Requesting Branch Code: {d['requesting_branch_code']}",  sMB),
    ]], colWidths=[ORIG_COL_W*2]*3)
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,-1), colors.white),
        ("TOPPADDING",    (0,0),(-1,-1), 5),
        ("BOTTOMPADDING", (0,0),(-1,-1), 5),
        ("LEFTPADDING",   (0,0),(-1,-1), 3),
        ("RIGHTPADDING",  (0,0),(-1,-1), 3),
        ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
    ]))

    # 3) Disclaimer — right-side flush to right border of summary table
    sDisc     = ParagraphStyle("smDisc", fontSize=7.5, fontName="Times-Roman",
                               alignment=TA_LEFT, textColor=BLACK, leading=13)
    RIGHT_COL = 146
    LEFT_COL  = CONTENT_W_SUM - RIGHT_COL
    disc_tbl = Table([[
        Paragraph("", sDisc),
        Paragraph("This is a computer generated statement and does<br/>not require signature.", sDisc),
    ]], colWidths=[LEFT_COL, RIGHT_COL])
    disc_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,-1), colors.white),
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), 0),
        ("LEFTPADDING",   (0,0),(-1,-1), 0),
        ("RIGHTPADDING",  (0,0),(-1,-1), 0),
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
    ]))

    # ── outer border box wrapping all three sections ───────────────────────
    LIGHT_GREY = colors.HexColor("#dddddd")
    outer = Table([
        [sum_tbl],
        [Spacer(1, 4*mm)],
        [meta_tbl],
        [Spacer(1, 110)],
        [disc_tbl],
    ], colWidths=[SUMMARY_W])
    outer.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,-1), colors.white),
        ("BOX",           (0,0),(-1,-1), 0.5, LIGHT_GREY),
        ("TOPPADDING",    (0,0),(-1,-1), 0),
        ("BOTTOMPADDING", (0,0),(-1,-1), INNER_PAD),
        ("LEFTPADDING",   (0,0),(-1,-1), INNER_PAD),
        ("RIGHTPADDING",  (0,0),(-1,-1), INNER_PAD),
        ("VALIGN",        (0,0),(-1,-1), "TOP"),
    ]))
    elems.append(outer)

    return elems


def build_txn_pages(frame_h):
    """
    Cumulative measurement approach:
    Instead of summing individual row heights (which causes under-fill due to
    ReportLab inter-row spacing), we build the actual table incrementally and
    measure its REAL height after each row is added.
    This guarantees maximum rows fit per page with minimal empty space.
    """
    header_row = txn_header_row()
    all_data   = [make_row(*t) for t in TRANSACTIONS]

    # Pack rows per page using cumulative table measurement
    # Header only on page 1 — subsequent pages are data-only
    pages = []
    i = 0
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
        pages.append(rows_so_far)
        first_page = False

    # Build one complete closed-border table per page
    buf   = io.BytesIO()
    dummy = rl_canvas.Canvas(buf, pagesize=A4)
    story = []
    for p_idx, page_rows in enumerate(pages):
        is_last   = (p_idx == len(pages) - 1)
        has_hdr   = (p_idx == 0)
        tbl = make_table(page_rows, frame_h, dummy, is_last, has_header=has_hdr)
        story.append(tbl)
        if not is_last:
            story.append(PageBreak())

    # After the last transaction table: inline 'STATEMENT SUMMARY' block
    # (includes the summary table, metadata lines and disclaimer — no extra page)
    story.extend(build_stmt_summary_section())

    return story

# ===========================================================================
# PAGE CALLBACK
# ===========================================================================
class PageDrawer:
    def __init__(self, header_h):
        self.page_num = 0
        self.header_h = header_h

    def __call__(self, canvas, doc):
        self.page_num += 1
        canvas.saveState()
        draw_footer(canvas)
        tbl = build_full_header_tbl(self.page_num)
        tbl.wrapOn(canvas, USABLE_W, PAGE_H)
        tbl.drawOn(canvas, L_MARGIN, PAGE_H - 10*mm - self.header_h)
        canvas.restoreState()

# ===========================================================================
# GENERATE
# ===========================================================================
def generate():
    header_h  = measure_header_height()
    frame_bot = FOOTER_H
    frame_top = PAGE_H - 10*mm - header_h   # frame starts exactly at header bottom
    frame_h   = frame_top - frame_bot

    story = build_txn_pages(frame_h)

    frame = Frame(
        L_MARGIN, frame_bot,
        USABLE_W, frame_h,
        leftPadding=0, rightPadding=0,
        topPadding=0,  bottomPadding=0,
        id="body", showBoundary=0
    )
    drawer = PageDrawer(header_h)
    tmpl   = PageTemplate(id="main", frames=[frame], onPage=drawer)

    buf = io.BytesIO()
    doc = BaseDocTemplate(
        buf, pagesize=A4,
        leftMargin=L_MARGIN, rightMargin=R_MARGIN,
        topMargin=0, bottomMargin=0,
        title="Acct_Statement_XXXXXXXX5067_26092025",
        author="HDFC Bank Limited",
        subject="Account Statement",
    )
    doc.addPageTemplates([tmpl])
    doc.build(story)
    buf.seek(0)
    return buf.read()

if __name__ == "__main__":
    pdf = generate()
    out = "Acct_Statement_XXXXXXXX5067_26092025.pdf"
    with open(out, "wb") as f:
        f.write(pdf)
    print(f"✓ Saved: {out}  ({len(pdf):,} bytes)")