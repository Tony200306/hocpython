"""Sinh Khung_chuong_trinh.pdf (bản tóm tắt khung 10 buổi) từ content.js.

Chạy: .venv/bin/python make_khung.py   (cần node để đọc content.js)
"""
import json
import re
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

HERE = Path(__file__).parent
OUT = HERE.parent / "Khung_chuong_trinh.pdf"
C = json.loads(subprocess.check_output(["node", "-e", "process.stdout.write(JSON.stringify(require('./content.js')))"], cwd=HERE))

FONTS = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("Sans", FONTS / "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", FONTS / "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Mono", "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans", boldItalic="Sans-Bold")

INK, ACCENT, MUTED = colors.HexColor("#1F2A30"), colors.HexColor("#0B5C6B"), colors.HexColor("#55666B")
HEAD_BG, BORDER = colors.HexColor("#DCEBEE"), colors.HexColor("#B8C7CB")
PHASE_BG = {"nen": colors.HexColor("#EEF6F6"), "sp": colors.HexColor("#FFF6DC"), "on": colors.HexColor("#E6F0F6")}

body = ParagraphStyle("body", fontName="Sans", fontSize=10, leading=14, textColor=INK, spaceAfter=4)
cell = ParagraphStyle("cell", parent=body, fontSize=8.8, leading=11.2, spaceAfter=0)
h1 = ParagraphStyle("h1", parent=body, fontName="Sans-Bold", fontSize=20, leading=25, textColor=ACCENT, spaceAfter=2)
W = A4[0] - 3.6 * cm


def md(text):
    """'**đậm**' và '`code`' -> markup của reportlab."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*)", text):
        bold = part.startswith("**") and part.endswith("**")
        inner = part[2:-2] if bold else part
        s = "".join(f'<font name="Mono">{escape(p[1:-1])}</font>' if p.startswith("`") and p.endswith("`") and len(p) > 1 else escape(p)
                    for p in re.split(r"(`[^`]+`)", inner))
        out.append(f"<b>{s}</b>" if bold else s)
    return "".join(out)


def bang(header, rows, widths, style=()):
    data = [[Paragraph(f"<b>{md(h)}</b>", cell) for h in header]] + \
           [[Paragraph(md(c), cell) if isinstance(c, str) else c for c in r] for r in rows]
    tb = Table(data, colWidths=[W * p / 100 for p in widths], repeatRows=1)
    tb.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER), ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5), *style]))
    return tb


def muc_tieu(s):
    # Buổi 10: bỏ câu dẫn sang bảng thời gian riêng của phiếu chi tiết
    return re.sub(r"\s*Buổi này dùng khung thời gian riêng:?$", "", s["goal"])


# Ba giai đoạn: nền tảng → xây sản phẩm (sanPham) → ôn tập (onTap)
san_pham, on_tap = set(C["sanPham"]), set(C["onTap"])
giai_doan = [("nen", "Giai đoạn 1 · Nền tảng: biến, rẽ nhánh, vòng lặp, chuỗi", [s for s in C["sessions"] if s["n"] not in san_pham | on_tap]),
             ("sp", "Giai đoạn 2 · Xây sản phẩm: Hàm 1 → Hàm 2 → menu → ghép và kiểm thử", [s for s in C["sessions"] if s["n"] in san_pham]),
             ("on", "Giai đoạn 3 · Ôn tập: không dạy kiến thức mới", [s for s in C["sessions"] if s["n"] in on_tap])]

rows, style = [], []
for key, ten, ss in giai_doan:
    r = len(rows) + 1
    rows.append([Paragraph(f"<b>{escape(ten)} (buổi {ss[0]['n']}–{ss[-1]['n']})</b>", cell), "", ""])
    style += [("SPAN", (0, r), (-1, r)), ("BACKGROUND", (0, r), (-1, r), PHASE_BG[key])]
    for s in ss:
        rows.append([Paragraph(f"<b>{s['n']}</b>", cell), Paragraph(f"<b>{md(s['title'])}</b>", cell),
                     muc_tieu(s)])

story = [
    Paragraph("Khung chương trình Python 10 buổi", ParagraphStyle("h1b", parent=h1, spaceAfter=10)),
    bang(["Buổi", "Chủ đề", "Mục tiêu"], rows, [7, 28, 65], style),
]


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Sans", 7.5)
    canvas.setFillColor(colors.HexColor("#7A8A8F"))
    canvas.drawCentredString(A4[0] / 2, 0.8 * cm, f"Khung chương trình · Trang {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.3 * cm, bottomMargin=1.4 * cm,
                        title="Khung chương trình Python 10 buổi", subject=C["subtitle"], author="Giáo trình Python")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("Wrote", OUT)
