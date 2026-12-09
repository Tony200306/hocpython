// Sinh Giao_trinh_va_bai_tap.docx từ content.js (theo hướng dẫn của .claude/skills/docx/SKILL.md)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, HeadingLevel, LevelFormat, BorderStyle, Footer, Header, PageNumber, PageBreak,
} = require("docx");
const C = require("./content.js");

const OUT = path.join(__dirname, "..", "Giao_trinh_va_bai_tap.docx");
const FONT = "Arial", MONO = "Courier New";
const PAGE_W = 11906, MARGIN = 1134, CONTENT_W = PAGE_W - 2 * MARGIN; // A4, lề 2 cm
const INK = "1F2A30", ACCENT = "0B5C6B", CODE_BG = "F1F4F5", HEAD_BG = "DCEBEE", BORDER = "B8C7CB";

// "**đậm** và `code`" -> các mẩu {text, bold, code}
function tokens(text) {
  const out = [];
  for (const part of text.split(/(\*\*.+?\*\*)/g)) {
    if (!part) continue;
    const bold = part.startsWith("**") && part.endsWith("**");
    const inner = bold ? part.slice(2, -2) : part;
    for (const p of inner.split(/(`[^`]+`)/g)) {
      if (!p) continue;
      const code = p.startsWith("`") && p.endsWith("`");
      out.push({ text: code ? p.slice(1, -1) : p, bold, code });
    }
  }
  return out;
}
const runs = (text, extra = {}) =>
  tokens(text).map((t) => new TextRun({ text: t.text, bold: t.bold || extra.bold, font: t.code ? MONO : FONT,
    size: extra.size, color: extra.color, shading: t.code ? { type: ShadingType.CLEAR, fill: CODE_BG, color: "auto" } : undefined }));

const para = (text, opts = {}) => new Paragraph({ children: runs(text, opts), spacing: { after: 120 }, ...opts.p });

function codeBlock(code, left = 284) {
  const lines = code.split("\n");
  return lines.map((line, i) => new Paragraph({
    children: [new TextRun({ text: line || " ", font: MONO, size: 19 })],
    shading: { type: ShadingType.CLEAR, fill: CODE_BG, color: "auto" },
    spacing: { before: i === 0 ? 80 : 0, after: i === lines.length - 1 ? 160 : 0, line: 260 },
    indent: { left, right: 284 },
    keepNext: i < lines.length - 1, keepLines: true,
  }));
}

function table({ header, rows, widths }) {
  const n = header.length;
  const pct = widths || Array(n).fill(100 / n);
  const cols = pct.map((p) => Math.floor((CONTENT_W * p) / 100));
  cols[n - 1] = CONTENT_W - cols.slice(0, -1).reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: BORDER };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (text, i, head) => new TableCell({
    width: { size: cols[i], type: WidthType.DXA }, borders,
    shading: head ? { type: ShadingType.CLEAR, fill: HEAD_BG, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ children: runs(text || " ", { bold: head, size: 20 }) })],
  });
  return [
    new Table({
      width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: cols,
      rows: [new TableRow({ tableHeader: true, children: header.map((h, i) => cell(h, i, true)) }),
             ...rows.map((r) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, false)) }))],
    }),
    new Paragraph({ spacing: { after: 120 }, children: [] }),
  ];
}

let listId = 0;
function blocks(list) {
  const out = [];
  list.forEach((b, i) => {
    if (b.p) out.push(para(b.p, { p: { keepNext: Boolean(list[i + 1] && list[i + 1].code) } }));
    else if (b.h) out.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(b.h) }));
    else if (b.code) out.push(...codeBlock(b.code));
    else if (b.table) out.push(...table(b.table));
    else if (b.ul) b.ul.forEach((t) => out.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(t), spacing: { after: 80 } })));
    else if (b.check) b.check.forEach((t) => out.push(new Paragraph({ numbering: { reference: "checks", level: 0 }, children: runs(t), spacing: { after: 80 } })));
    else if (b.ol) {
      const instance = ++listId;
      for (const item of b.ol) {
        const t = typeof item === "string" ? item : item.t;
        out.push(new Paragraph({ numbering: { reference: "numbers", level: 0, instance }, children: runs(t), spacing: { after: 100 }, keepNext: Boolean(item.code) }));
        if (item.code) out.push(...codeBlock(item.code, 851));
      }
    }
  });
  return out;
}

const children = [];
// Trang bìa
children.push(
  new Paragraph({ spacing: { before: 3000, after: 240 }, children: [new TextRun({ text: C.title, font: FONT, size: 64, bold: true, color: ACCENT })] }),
  new Paragraph({ spacing: { after: 480 }, children: [new TextRun({ text: C.subtitle, font: FONT, size: 32, color: INK })] }),
  para("Tài liệu giáo viên · 10 buổi × 120 phút · Phiếu bài tập, bảng test và đáp án", { color: "55666B" }),
  new Paragraph({ children: [new PageBreak()] }),
);
// Tổng quan
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs("Tổng quan khóa học") }));
children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs("Đề cuối khóa (đã sửa điều kiện thành 0 <= d <= 9)") }));
C.de.forEach((t) => children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(t), spacing: { after: 80 } })));
children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs("Lộ trình 10 buổi") }));
children.push(...table({ header: ["Buổi", "Chủ đề", "Sản phẩm nối tới đề"], widths: [10, 45, 45], rows: C.roadmap }));
children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs("Khung thời gian chung (buổi 1–9)") }));
children.push(...table({ header: ["Thời gian", "Hoạt động"], widths: [20, 80], rows: C.timing.map((r) => [r[0], r[1]]) }));
children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs("Ký hiệu trong phiếu bài tập") }));
C.legend.forEach((t) => children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(t), spacing: { after: 80 } })));
// Từng buổi
for (const s of C.sessions) {
  children.push(new Paragraph({ children: [new PageBreak()] }));
  children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs(`Buổi ${s.n}: ${s.title}`) }));
  children.push(para(`**Mục tiêu:** ${s.goal}`));
  children.push(...blocks(s.blocks));
}
// Đáp án
children.push(new Paragraph({ children: [new PageBreak()] }));
children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs("Đáp án gợi ý cho giáo viên") }));
children.push(...blocks(C.dapAn));

const heading = (size) => ({ run: { font: FONT, size, bold: true, color: ACCENT }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, keepLines: true } });
const doc = new Document({
  creator: "Giáo trình Python", title: C.title, description: C.subtitle,
  styles: {
    default: { document: { run: { font: FONT, size: 22, color: INK } },
               title: heading(56), heading1: heading(34), heading2: { ...heading(26), run: { font: FONT, size: 26, bold: true, color: INK } } },
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 283 } } } }] },
    { reference: "checks", levels: [{ level: 0, format: LevelFormat.BULLET, text: "☐", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 340 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 397 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: `${C.title} — Đếm và xóa chữ số`, size: 16, color: "7A8A8F", font: FONT })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: ["Trang ", PageNumber.CURRENT, " / ", PageNumber.TOTAL_PAGES], size: 16, color: "7A8A8F", font: FONT })] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("Wrote", OUT); });
