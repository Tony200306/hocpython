"""Sinh Giao_trinh_va_bai_tap.pdf từ content.js (reportlab, theo .claude/skills/pdf/SKILL.md).

Chạy: .venv/bin/python make_pdf.py   (cần node để đọc content.js)
"""
import json
import re
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Flowable, KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph,
                                Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = Path(__file__).parent
OUT = HERE.parent / "Giao_trinh_va_bai_tap.pdf"
C = json.loads(subprocess.check_output(["node", "-e", "process.stdout.write(JSON.stringify(require('./content.js')))"], cwd=HERE))

FONTS = Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("Sans", FONTS / "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", FONTS / "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Mono", "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans", boldItalic="Sans-Bold")

INK, ACCENT = colors.HexColor("#1F2A30"), colors.HexColor("#0B5C6B")
CODE_BG, HEAD_BG, BORDER = colors.HexColor("#F1F4F5"), colors.HexColor("#DCEBEE"), colors.HexColor("#B8C7CB")

body = ParagraphStyle("body", fontName="Sans", fontSize=10, leading=14, textColor=INK, spaceAfter=4)
cell = ParagraphStyle("cell", parent=body, fontSize=9, leading=12, spaceAfter=0)
h1 = ParagraphStyle("h1", parent=body, fontName="Sans-Bold", fontSize=17, leading=22, textColor=ACCENT, spaceBefore=4, spaceAfter=10, keepWithNext=1)
h2 = ParagraphStyle("h2", parent=body, fontName="Sans-Bold", fontSize=12, leading=16, spaceBefore=8, spaceAfter=5, keepWithNext=1)
code_st = ParagraphStyle("code", fontName="Mono", fontSize=8.8, leading=12, textColor=INK)


def md(text):
    """'**đậm**' và '`code`' -> markup của reportlab."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part:
            continue
        bold = part.startswith("**") and part.endswith("**")
        inner = part[2:-2] if bold else part
        pieces = []
        for p in re.split(r"(`[^`]+`)", inner):
            if p.startswith("`") and p.endswith("`") and len(p) > 1:
                pieces.append(f'<font name="Mono" backColor="#F1F4F5">{escape(p[1:-1])}</font>')
            elif p:
                pieces.append(escape(p))
        s = "".join(pieces)
        out.append(f"<b>{s}</b>" if bold else s)
    return "".join(out)


class CodeBox(Flowable):
    """Khối code có nền xám (Preformatted tự nó không vẽ backColor)."""
    PAD = 5

    def __init__(self, src):
        super().__init__()
        self.pre = Preformatted(src, code_st)

    def wrap(self, aw, ah):
        _, h = self.pre.wrap(aw - 2 * self.PAD, ah)
        self.width, self.height = aw, h + 2 * self.PAD
        return self.width, self.height

    def draw(self):
        self.canv.setFillColor(CODE_BG)
        self.canv.roundRect(0, 0, self.width, self.height, 3, stroke=0, fill=1)
        self.pre.drawOn(self.canv, self.PAD, self.PAD)


def code(src, lead=()):
    """Không cắt khối code qua hai trang; tiêu đề/câu dẫn ngay trước (nếu có) đi cùng trang với code."""
    return KeepTogether(list(lead) + [Spacer(1, 2), CodeBox(src), Spacer(1, 8)])


def table(t):
    header, rows = t["header"], t["rows"]
    n = len(header)
    width = A4[0] - 4 * cm
    pct = t.get("widths") or [100 / n] * n
    data = [[Paragraph(f"<b>{md(h)}</b>", cell) for h in header]] + [[Paragraph(md(c) or "&nbsp;", cell) for c in r] for r in rows]
    tb = Table(data, colWidths=[width * p / 100 for p in pct], repeatRows=1)
    tb.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER), ("BACKGROUND", (0, 0), (-1, 0), HEAD_BG),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return [tb, Spacer(1, 8)]


def bullets(items, symbol="•"):
    return ListFlowable([ListItem(Paragraph(md(t), body), leftIndent=16, value=symbol) for t in items],
                        bulletType="bullet", start=symbol, leftIndent=16, bulletFontName="Sans", bulletFontSize=10)


def blocks(lst):
    out = []
    for i, b in enumerate(lst):
        nxt = lst[i + 1] if i + 1 < len(lst) else {}
        if "code" in b and out and getattr(out[-1], "_dan_code", False):
            # KeepTogether không nhận keepWithNext của tiêu đề, nên gom luôn tiêu đề đứng ngay trước câu dẫn
            n_lead = 2 if len(out) > 1 and getattr(out[-2], "_tieu_de", False) else 1
            lead = out[-n_lead:]
            del out[-n_lead:]
            out.append(code(b["code"], lead=lead))
        elif "p" in b:
            out.append(Paragraph(md(b["p"]), body))
            out[-1]._dan_code = "code" in nxt
        elif "h" in b:
            out.append(Paragraph(md(b["h"]), h2))
            out[-1]._tieu_de = True
        elif "code" in b:
            out.append(code(b["code"]))
        elif "table" in b:
            out += table(b["table"])
        elif "ul" in b:
            out.append(bullets(b["ul"]))
        elif "check" in b:
            out.append(bullets(b["check"], "☐"))
        elif "ol" in b:
            items = []
            for it in b["ol"]:
                if isinstance(it, str):
                    items.append(ListItem(Paragraph(md(it), body), leftIndent=20))
                else:
                    items.append(ListItem([Paragraph(md(it["t"]), body), code(it["code"])], leftIndent=20))
            out.append(ListFlowable(items, bulletType="1", bulletFormat="%s.", leftIndent=20, bulletFontName="Sans", bulletFontSize=10))
    return out


def on_page(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont("Sans", 7.5)
    canvas.setFillColor(colors.HexColor("#7A8A8F"))
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 1.2 * cm, f"{C['title']} — Đếm và xóa chữ số")
    canvas.drawCentredString(A4[0] / 2, 1.1 * cm, f"Trang {doc.page}")
    canvas.restoreState()


story = [
    Spacer(1, 7 * cm),
    Paragraph(escape(C["title"]), ParagraphStyle("t", parent=h1, fontSize=30, leading=36)),
    Paragraph(escape(C["subtitle"]), ParagraphStyle("st", parent=body, fontSize=15, leading=20, spaceAfter=24)),
    Paragraph("Tài liệu giáo viên · 10 buổi × 120 phút · Phiếu bài tập, bảng test và đáp án",
              ParagraphStyle("m", parent=body, textColor=colors.HexColor("#55666B"))),
    PageBreak(),
    Paragraph("Tổng quan khóa học", h1),
    Paragraph(md("Đề cuối khóa (đã sửa điều kiện thành 0 <= d <= 9)"), h2), bullets(C["de"]),
    Paragraph("Lộ trình 10 buổi", h2), *table({"header": ["Buổi", "Chủ đề", "Sản phẩm nối tới đề"], "widths": [10, 45, 45], "rows": C["roadmap"]}),
    Paragraph(md("Khung thời gian chung (buổi 1–9)"), h2), *table({"header": ["Thời gian", "Hoạt động"], "widths": [20, 80], "rows": [r[:2] for r in C["timing"]]}),
    Paragraph("Ký hiệu trong phiếu bài tập", h2), bullets(C["legend"]),
]
for s in C["sessions"]:
    story += [PageBreak(), Paragraph(md(f"Buổi {s['n']}: {s['title']}"), h1), Paragraph(md(f"**Mục tiêu:** {s['goal']}"), body)]
    story += blocks(s["blocks"])
story += [PageBreak(), Paragraph("Đáp án gợi ý cho giáo viên", h1), *blocks(C["dapAn"])]

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                        title=C["title"], subject=C["subtitle"], author="Giáo trình Python")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("Wrote", OUT)
