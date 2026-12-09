// Sinh Slide_bai_giang.pptx từ content.js (structured deck theo .claude/skills/pptx/SKILL.md)
// Chạy: NODE_PATH=node_modules node make_pptx.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(path.join(__dirname, "..", "..", ".claude", "skills", "pptx", "scripts", "apply_theme.js"));
const Ct = require("./content.js");

const OUT = path.join(__dirname, "..", "Slide_bai_giang.pptx");
const THEME = {
  name: "Python Teal", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B262C", lt1: "FFFFFF", dk2: "0B3C49", lt2: "EAF2F1", accent1: "FFC83D", accent2: "1F8A8A",
            accent3: "E4572E", accent4: "3B7EA1", accent5: "8A9A9F", accent6: "2D6A4F", hlink: "1F8A8A", folHlink: "8A9A9F" },
};
const MONO = "Courier New";
const SHORT = { 1: "Biến, ép kiểu, tách chữ số", 2: "Rẽ nhánh if / elif / else", 3: "Vòng lặp while",
  4: "Chuỗi, for và xóa chữ số", 5: "Hàm — viết Hàm 1", 6: "Thuật toán Hàm 2", 7: "Menu và try/except",
  8: "Ghép sản phẩm, kiểm thử", 9: "Ôn tập 1: hai hàm của đề", 10: "Ôn tập 2: luyện đề" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333" × 7.5"
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = Ct.title; pres.subject = Ct.subtitle; pres.author = "Giáo trình Python";
const C = pres.SchemeColor;

// "**đậm** `code`" -> mảng run của pptxgenjs
function runs(text, base = {}) {
  const out = [];
  for (const part of text.split(/(\*\*.+?\*\*)/g)) {
    if (!part) continue;
    const bold = part.startsWith("**") && part.endsWith("**");
    const inner = bold ? part.slice(2, -2) : part;
    for (const p of inner.split(/(`[^`]+`)/g)) {
      if (!p) continue;
      const code = p.startsWith("`") && p.endsWith("`");
      out.push({ text: code ? p.slice(1, -1) : p, options: { ...base, bold: bold || base.bold, ...(code ? { fontFace: MONO } : {}) } });
    }
  }
  return out;
}
const plain = (t) => t.replace(/\*\*/g, "").replace(/`/g, "");

// ---------- Layouts ----------
const footer = { text: { text: "Giáo trình Python 10 buổi", options: { x: 0.6, y: 6.95, w: 6, h: 0.35, fontSize: 10, color: C.text2, margin: 0 } } };
pres.defineSlideMaster({
  title: "Bia", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.4, w: 11.7, h: 2.2, fontSize: 48, bold: true, color: C.background1, valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.8, w: 11.7, h: 0.8, fontSize: 24, color: C.accent1, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Noi dung", background: { color: C.background1 },
  objects: [footer, { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 12.1, h: 0.9, fontSize: 36, bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } }],
  slideNumber: { x: 12.1, y: 6.95, w: 0.6, h: 0.35, fontSize: 10, color: C.text2, align: "right" },
});

const add = (layout, section) => pres.addSlide({ masterName: layout, sectionTitle: section });
const text = (slide, value, opts) => slide.addText(value, { isTextBox: true, margin: 0, ...opts });
const circle = (slide, name, x, y, d, fill, label, size, color) => {
  slide.addShape(pres.shapes.OVAL, { objectName: name, x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
  text(slide, label, { objectName: name + " so", x, y, w: d, h: d, fontSize: size, bold: true, color, align: "center", valign: "middle" });
};
const card = (slide, name, x, y, w, h) => slide.addShape(pres.shapes.ROUNDED_RECTANGLE,
  { objectName: name, x, y, w, h, rectRadius: 0.12, fill: { color: C.background2 }, line: { color: C.background2 } });

// ---------- Mở đầu ----------
pres.addSection({ title: "Mở đầu" });
let s = add("Bia", "Mở đầu");
s.addText(Ct.title, { placeholder: "title" });
s.addText(Ct.subtitle, { placeholder: "body" });
text(s, "10 buổi × 120 phút · Bài tập, bảng test và đáp án đi kèm", { objectName: "Mo ta", x: 0.8, y: 5.6, w: 11.7, h: 0.5, fontSize: 16, color: C.background1 });
s.addNotes("Giới thiệu khóa học: 10 buổi, mỗi buổi 120 phút. Cuối khóa mỗi học sinh tự viết được Hàm 1, Hàm 2 và chương trình menu.");

s = add("Noi dung", "Mở đầu");
s.addText("Đề cuối khóa: ba phần phải tự viết", { placeholder: "title" });
const DE = [["H1", "Hàm 1 · Đếm chữ số"], ["H2", "Hàm 2 · Xóa chữ số"], ["M", "Menu · Ghép tất cả"]];
DE.forEach(([badge, head], i) => {
  const x = 0.6 + i * 4.15;
  card(s, `The de ${i + 1}`, x, 1.7, 3.85, 4.9);
  circle(s, `Huy hieu de ${i + 1}`, x + 0.35, 2.0, 0.8, C.accent1, badge, 18, C.text2);
  text(s, head, { objectName: `Tieu de the ${i + 1}`, x: x + 0.35, y: 3.0, w: 3.2, h: 0.5, fontSize: 20, bold: true, color: C.text2 });
  const body = Ct.de[i].replace(/^\*\*[^*]+\*\*\s*/, "");
  text(s, runs(body[0].toUpperCase() + body.slice(1), { fontSize: 16, color: C.text1 }),
    { objectName: `Noi dung the ${i + 1}`, x: x + 0.35, y: 3.6, w: 3.2, h: 2.8, valign: "top", paraSpaceAfter: 6 });
});
s.addNotes("Nhấn mạnh: đề gốc ghi 0 >= d >= 9, đúng phải là 0 <= d <= 9. Hàm 2 có bẫy số 0 ở đầu (100, d = 1 cho kết quả 0).");

s = add("Noi dung", "Mở đầu");
s.addText("Lộ trình: mỗi buổi là một bước tới đề", { placeholder: "title" });
Ct.roadmap.forEach(([n, topic], i) => {
  const row = Math.floor(i / 5), col = i % 5;
  const cx = 0.6 + col * 2.45 + 1.2, y = 1.75 + row * 2.6;
  if (col < 4) s.addShape(pres.shapes.LINE, { objectName: `Noi ${n}`, x: cx + 0.45, y: y + 0.4, w: 2.45 - 0.9, h: 0, line: { color: C.accent5, width: 1.5, endArrowType: "triangle" } });
  const loai = Ct.onTap.includes(Number(n)) ? "on" : Ct.sanPham.includes(Number(n)) ? "de" : "nen";
  const mau = { nen: [C.accent2, C.background1], de: [C.accent1, C.text2], on: [C.accent4, C.background1] }[loai];
  circle(s, `Buoi ${n}`, cx - 0.4, y, 0.8, mau[0], n, 20, mau[1]);
  text(s, runs(topic, { fontSize: 14, color: C.text1 }), { objectName: `Chu de ${n}`, x: cx - 1.15, y: y + 0.95, w: 2.3, h: 1.0, align: "center", valign: "top" });
});
text(s, "Vàng: buổi viết trực tiếp sản phẩm của đề · Xanh dương: buổi chỉ ôn tập, không học kiến thức mới", { objectName: "Chu thich", x: 0.6, y: 6.45, w: 12, h: 0.4, fontSize: 14, italic: true, color: C.text2 });
s.addNotes(Ct.roadmap.map(([n, t, p]) => `Buổi ${n}: ${plain(t)} → ${plain(p)}`).join("\n"));

s = add("Noi dung", "Mở đầu");
s.addText("120 phút: gần một nửa là thực hành", { placeholder: "title" });
const SEG = [C.accent4, C.text2, C.accent5, C.accent2, C.accent4];
let x = 0.6;
Ct.timing.forEach(([t, , mins], i) => {
  const w = (12.1 * mins) / 120;
  s.addShape(pres.shapes.RECTANGLE, { objectName: `Doan ${i + 1}`, x, y: 1.75, w: w - 0.05, h: 1.0, fill: { color: SEG[i] }, line: { color: SEG[i] } });
  text(s, t, { objectName: `Nhan doan ${i + 1}`, x, y: 1.75, w: w - 0.05, h: 1.0, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle" });
  x += w;
});
Ct.timing.forEach(([t, act, mins], i) => {
  const y = 3.25 + i * 0.66;
  s.addShape(pres.shapes.RECTANGLE, { objectName: `O mau ${i + 1}`, x: 0.6, y: y + 0.1, w: 0.3, h: 0.3, fill: { color: SEG[i] }, line: { color: SEG[i] } });
  text(s, [{ text: `${t}  `, options: { bold: true } }, { text: `${act} (${mins} phút)` }],
    { objectName: `Mo ta doan ${i + 1}`, x: 1.1, y, w: 11.5, h: 0.5, fontSize: 18, color: C.text1, valign: "middle" });
});
const khungRieng = Ct.sessions.filter((ss) => ss.blocks.some((b) => b.table && b.table.header[0] === "Thời gian"));
s.addNotes(khungRieng.map((ss) => `Buổi ${ss.n} dùng khung riêng: ` +
  ss.blocks.find((b) => b.table && b.table.header[0] === "Thời gian").table.rows.map(([t, a]) => `${t} ${plain(a)}`).join("; ")).join("\n"));

// ---------- Từng buổi ----------
for (const ss of Ct.sessions) {
  const sec = `Buổi ${ss.n}`;
  pres.addSection({ title: sec });

  s = add("Noi dung", sec);
  s.addText(`Buổi ${ss.n}: ${SHORT[ss.n]}`, { placeholder: "title" });
  const goal = ss.goal.replace(/ Buổi này dùng khung thời gian riêng:$/, "");
  const lich = ss.blocks.find((b) => b.table && b.table.header[0] === "Thời gian");
  text(s, runs(goal, { fontSize: 18, color: C.text1 }),
    { objectName: "Muc tieu", x: 0.6, y: 1.55, w: 7.8, h: 1.4, valign: "top" });
  ss.slide.points.forEach((pt, i) => {
    const y = 3.2 + i * 1.1;
    circle(s, `Y chinh ${i + 1}`, 0.6, y + 0.1, 0.6, C.accent2, String(i + 1), 16, C.background1);
    text(s, runs(pt, { fontSize: 18, color: C.text1 }), { objectName: `Noi dung y ${i + 1}`, x: 1.45, y, w: 7.3, h: 0.8, valign: "middle" });
  });
  circle(s, "So buoi", 9.25, 1.75, 3.0, C.accent1, String(ss.n), 110, C.text2);
  text(s, `Buổi ${ss.n} / 10 · 120 phút`, { objectName: "Chu thich so buoi", x: 9.0, y: 5.0, w: 3.5, h: 0.45, fontSize: 16, color: C.text2, align: "center" });
  s.addNotes(`${ss.title}\nMục tiêu: ${plain(goal)}\nNối tới đề: ${ss.slide.why}` +
    (lich ? `\nKhung thời gian riêng của buổi này:\n${lich.table.rows.map(([t, a]) => `${t} ${plain(a)}`).join("\n")}` : ""));

  s = add("Noi dung", sec);
  const chayThu = Boolean(ss.slide.screen); // màn hình chạy thử, không phải code để gõ
  s.addText(`Buổi ${ss.n}: ${ss.slide.codeTitle || (chayThu ? "chạy thử sản phẩm" : "code mẫu")}`, { placeholder: "title" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { objectName: "Nen code", x: 0.6, y: 1.6, w: 7.3, h: 5.05, rectRadius: 0.12, fill: { color: C.text2 }, line: { color: C.text2 } });
  // Courier New rộng 0,6 em mỗi ký tự: chọn cỡ chữ lớn nhất (tối đa 18pt) mà dòng dài nhất và số dòng vẫn vừa khung
  const dong = ss.slide.code.split("\n");
  const dai = Math.max(...dong.map((l) => l.length));
  const coChu = Math.min(18, Math.floor((6.6 * 72) / (0.6 * dai)), Math.floor((4.4 * 72) / (dong.length * 1.45)));
  text(s, ss.slide.code, { objectName: "Code", x: 0.95, y: 1.9, w: 6.7, h: 4.5, fontFace: MONO, fontSize: coChu, color: C.background1, valign: "top", lineSpacingMultiple: 1.1 });
  card(s, "The bai trong tam", 8.3, 1.6, 4.4, 2.75);
  text(s, "Bài trọng tâm", { objectName: "Tieu de bai trong tam", x: 8.6, y: 1.85, w: 3.8, h: 0.45, fontSize: 20, bold: true, color: C.text2 });
  text(s, ss.slide.focus, { objectName: "Bai trong tam", x: 8.6, y: 2.4, w: 3.8, h: 1.8, fontSize: 16, color: C.text1, valign: "top" });
  card(s, "The noi toi de", 8.3, 4.6, 4.4, 2.05);
  text(s, "Nối tới đề", { objectName: "Tieu de noi toi de", x: 8.6, y: 4.85, w: 3.8, h: 0.45, fontSize: 20, bold: true, color: C.text2 });
  text(s, ss.slide.why, { objectName: "Noi toi de", x: 8.6, y: 5.4, w: 3.8, h: 1.1, fontSize: 16, color: C.text1, valign: "top" });
  s.addNotes((ss.slide.note || (chayThu
    ? "Màn hình mẫu khi chạy file hoàn chỉnh (chức năng 2 với 9192, d = 9). Chiếu lên để học sinh so với file của mình trước khi kiểm thử chéo."
    : "Gõ trực tiếp đoạn code này trong phần lý thuyết (15–50'), cho học sinh gõ theo.")) + `\nBài trọng tâm: ${ss.slide.focus}`);
}

// ---------- Kết thúc ----------
pres.addSection({ title: "Kết thúc" });
s = add("Bia", "Kết thúc");
s.addText("Sau 10 buổi: một file chạy đúng toàn bộ đề", { placeholder: "title" });
const nBai = Ct.sessions.reduce((a, ss) => a + ss.blocks.filter((b) => b.ol).reduce((k, b) => k + b.ol.length, 0), 0);
const nCheck = Ct.sessions.reduce((a, ss) => a + ss.blocks.filter((b) => b.check).reduce((k, b) => k + b.check.length, 0), 0);
[["10", "buổi học, 120 phút mỗi buổi"], [String(nBai), "bài tập trên lớp và câu đề luyện"], [String(nCheck), "kịch bản kiểm thử chéo"]].forEach(([num, label], i) => {
  const x0 = 0.8 + i * 4.0;
  text(s, num, { objectName: `So lieu ${i + 1}`, x: x0, y: 4.0, w: 3.6, h: 1.2, fontSize: 66, bold: true, color: C.accent1, valign: "bottom" });
  text(s, label, { objectName: `Nhan so lieu ${i + 1}`, x: x0, y: 5.3, w: 3.6, h: 0.8, fontSize: 18, color: C.background1, valign: "top" });
});
s.addNotes("Đáp án và file lời giải nằm trong thư mục dap-an. Chạy python3 kiem_thu.py để kiểm tra toàn bộ bảng test.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("Wrote", OUT, "slides:", pres.slides.length, "bai tap:", nBai);
})();
