// Sinh Slide_buoi_1.pptx: bộ slide lên lớp của buổi 1 (structured deck theo .claude/skills/pptx/SKILL.md)
// Chạy: NODE_PATH=node_modules node make_buoi1.js        (--pairs: in các cặp code/kết quả để kiem_tra_buoi1.py chạy thử)
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(path.join(__dirname, "..", "..", ".claude", "skills", "pptx", "scripts", "apply_theme.js"));

const OUT = path.join(__dirname, "..", "Slide_buoi_1.pptx");
const THEME = {
  name: "Python Buoi 1", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1B262C", lt1: "FFFFFF", dk2: "0B3C49", lt2: "EAF2F1", accent1: "FFC83D", accent2: "1F8A8A",
            accent3: "E4572E", accent4: "6FD3C7", accent5: "8A9A9F", accent6: "2D9A5F", hlink: "1F8A8A", folHlink: "8A9A9F" },
};
const HEX = THEME.colors;
const MONO = "Courier New";

// ---------- Các đoạn code trên slide và kết quả ghi trên slide (kiem_tra_buoi1.py chạy lại từng cặp) ----------
const P = {
  dauTien: { code: 'print("Xin chào")\nprint("Mình là", "An")', out: "Xin chào\nMình là An" },
  bien: { code: 'ten = "An"\ntuoi = 12\ndiem = 8.5\nprint(ten, tuoi, diem)', out: "An 12 8.5" },
  quenInt: { code: 'a = input("a = ")\nb = input("b = ")\nprint(a + b)', inputs: ["5", "3"], out: "a = 5\nb = 3\n53" },
  coInt: { code: 'a = int(input("a = "))\nb = int(input("b = "))\nprint(a + b)', inputs: ["5", "3"], out: "a = 5\nb = 3\n8" },
  fstring: { code: 'a = 7\nb = 3\nprint(f"Tổng: {a + b}")\nprint(f"{a} x {b} = {a * b}")', out: "Tổng: 10\n7 x 3 = 21" },
  soSanh: { code: "d = 7\nprint(d > 5)          # True\nprint(d == 3)         # False\nprint(0 <= d <= 9)    # True\nprint((d == 7) + 1)   # 2",
            out: "True\nFalse\nTrue\n2" },
};
const DOAN = [['"5" + "3"', "53", "nối hai chuỗi"], ["5 + 3", "8", "cộng hai số"], ['"5" * 3', "555", "lặp chuỗi 3 lần"], ['int("5") + 3', "8", "đổi chuỗi thành số rồi cộng"]];
const PHEP = [["+", "cộng", "17 + 5", "22"], ["-", "trừ", "17 - 5", "12"], ["*", "nhân", "17 * 5", "85"], ["/", "chia", "17 / 5", "3.4"],
  ["//", "chia lấy phần nguyên", "17 // 5", "3"], ["%", "chia lấy dư", "17 % 5", "2"], ["**", "lũy thừa", "2 ** 10", "1024"]];
const HANG = [["Đơn vị", "n % 10", 3], ["Chục", "n // 10 % 10", 2], ["Trăm", "n // 100 % 10", 1], ["Nghìn", "n // 1000 % 10", 0]];
const LOI = [["Quên int()", '"5" + "3"', "53", 'int("5") + int("3")', "8"],
  ["Nhầm / với //", "4725 / 10", "472.5", "4725 // 10", "472"],
  ["Sai thứ tự // và %", "4725 % 10 // 10", "0", "4725 // 10 % 10", "2"]];
const BIEU_THUC = [...DOAN.map(([e, r]) => [e, r]), ...PHEP.map(([, , e, r]) => [e, r]),
  ...HANG.map(([, e, i]) => [`(lambda n: ${e})(4725)`, "4725"[i]]), ["4725 % 10", "5"], ["4725 // 10", "472"], ["17 // 5 * 5 + 17 % 5", "17"],
  ...LOI.flatMap(([, s, rs, d, rd]) => [[s, rs], [d, rd]])];
if (process.argv[2] === "--pairs") {
  process.stdout.write(JSON.stringify({ chuongTrinh: Object.values(P), bieuThuc: BIEU_THUC }));
  process.exit(0);
}

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333" × 7.5"
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Buổi 1: Làm quen Python, biến, toán tử và tách chữ số";
pres.subject = "Giáo trình Python 10 buổi"; pres.author = "Giáo trình Python";
const C = pres.SchemeColor;

// ---------- Layouts ----------
pres.defineSlideMaster({
  title: "Bia", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 7.9, h: 1.7, fontSize: 54, bold: true, color: C.background1, valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.05, w: 7.9, h: 0.9, fontSize: 26, color: C.accent1, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Phan", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 3.4, y: 2.45, w: 9.1, h: 1.2, fontSize: 48, bold: true, color: C.background1, valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 3.4, y: 3.8, w: 9.1, h: 0.9, fontSize: 22, color: C.accent1, valign: "top", margin: 0 }, text: "" } },
  ],
});
const chan = { text: { text: "Buổi 1 · Làm quen Python", options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 11, color: C.text2, margin: 0 } } };
pres.defineSlideMaster({
  title: "Noi dung", background: { color: C.background1 },
  objects: [chan, { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.9, fontSize: 34, bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } }],
  slideNumber: { x: 12.1, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: C.text2, align: "right" },
});
pres.defineSlideMaster({
  title: "Noi dung toi", background: { color: C.text2 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.9, fontSize: 34, bold: true, color: C.background1, valign: "middle", margin: 0 }, text: "" } }],
});

// ---------- Hàm vẽ ----------
const ICON = {};
async function napIcon(ten, hex) {
  const svg = RDS.renderToStaticMarkup(React.createElement(fa[ten], { color: "#" + hex, size: 256 }));
  ICON[`${ten}:${hex}`] = "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}
const add = (layout, section) => pres.addSlide({ masterName: layout, sectionTitle: section });
const text = (s, value, opts) => s.addText(value, { isTextBox: true, margin: 0, ...opts });
const hop = (s, name, x, y, w, h, fill, line, extra = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
  { objectName: name, x, y, w, h, rectRadius: Math.min(0.15, h / 4), fill: { color: fill }, line: { color: line || fill, width: extra.lineW || 1 }, ...(extra.shadow ? { shadow: { type: "outer", color: "0B3C49", opacity: 0.18, blur: 6, offset: 2, angle: 90 } } : {}) });
const tron = (s, name, x, y, d, fill) => s.addShape(pres.shapes.OVAL, { objectName: name, x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
function iconTron(s, name, icon, x, y, d, fill, hex) {
  tron(s, name, x, y, d, fill);
  const k = d * 0.26;
  s.addImage({ data: ICON[`${icon}:${hex}`], x: x + k, y: y + k, w: d - 2 * k, h: d - 2 * k, altText: name, objectName: name + " icon" });
}
function soTron(s, name, label, x, y, d, fill, color, size) {
  tron(s, name, x, y, d, fill);
  text(s, label, { objectName: name + " so", x, y, w: d, h: d, fontSize: size, bold: true, color, align: "center", valign: "middle" });
}
const muiTen = (s, name, x, y, w, color = C.accent5) =>
  s.addShape(pres.shapes.LINE, { objectName: name, x, y, w, h: 0, line: { color, width: 2.5, endArrowType: "triangle" } });

// "**đậm** `code`" -> runs; `code` dùng Courier New
function runs(t, base = {}) {
  const out = [];
  for (const part of t.split(/(\*\*.+?\*\*)/g)) {
    if (!part) continue;
    const bold = part.startsWith("**") && part.endsWith("**");
    for (const p of (bold ? part.slice(2, -2) : part).split(/(`[^`]+`)/g)) {
      if (!p) continue;
      const code = p.startsWith("`") && p.endsWith("`");
      out.push({ text: code ? p.slice(1, -1) : p, options: { ...base, bold: bold || base.bold, ...(code ? { fontFace: MONO } : {}) } });
    }
  }
  return out;
}
// Nhiều đoạn văn: mỗi phần tử một đoạn
const doan = (items, base, after = 6) => items.flatMap((t, i) => {
  const r = runs(t, base);
  if (i < items.length - 1) r[r.length - 1].options = { ...r[r.length - 1].options, breakLine: true };
  r[0].options = { ...r[0].options, paraSpaceAfter: after };
  return r;
});

// Cỡ chữ Courier New lớn nhất (≤ max) để dòng dài nhất và số dòng vừa khung (0,6 em/ký tự, dòng cao 1,2 em)
const coMono = (src, w, h, max) => {
  const l = src.split("\n");
  return Math.min(max, Math.floor((w * 72) / (0.6 * Math.max(...l.map((x) => x.length)))), Math.floor((h * 72) / (l.length * 1.3)));
};
// Tô màu cú pháp đơn giản trên nền tối
function codeRuns(src, size) {
  const out = [];
  const lines = src.split("\n");
  lines.forEach((line, li) => {
    const re = /(#.*$)|(f?"[^"]*")|\b(print|input|int|float|str|type)\b|\b(True|False)\b/g;
    const parts = [];
    let last = 0, m;
    while ((m = re.exec(line))) {
      if (m.index > last) parts.push([line.slice(last, m.index), C.background1]);
      parts.push([m[0], m[1] ? C.accent5 : m[2] ? C.accent1 : m[3] ? C.accent4 : C.accent3]);
      last = re.lastIndex;
    }
    if (last < line.length) parts.push([line.slice(last), C.background1]);
    if (!parts.length) parts.push([" ", C.background1]);
    parts.forEach(([t, color], pi) => out.push({ text: t, options: { color, fontFace: MONO, fontSize: size, ...(pi === parts.length - 1 && li < lines.length - 1 ? { breakLine: true } : {}) } }));
  });
  return out;
}
// Khung code tối kiểu cửa sổ soạn thảo (ba chấm tròn là motif của cả bộ slide)
function khungCode(s, name, x, y, w, h, src, max = 22) {
  hop(s, name, x, y, w, h, C.text1, null, { shadow: true });
  [C.accent3, C.accent1, C.accent6].forEach((c, i) => tron(s, `${name} cham ${i + 1}`, x + 0.3 + i * 0.24, y + 0.2, 0.14, c));
  const size = coMono(src, w - 0.7, h - 0.75, max);
  text(s, codeRuns(src, size), { objectName: name + " chu", x: x + 0.35, y: y + 0.5, w: w - 0.7, h: h - 0.7, valign: "top" });
}
function khungKetQua(s, name, x, y, w, h, out, max = 22) {
  hop(s, name, x, y, w, h, C.background2);
  text(s, "MÀN HÌNH", { objectName: name + " nhan", x: x + 0.35, y: y + 0.18, w: 3, h: 0.3, fontSize: 12, bold: true, color: C.accent2, charSpacing: 2 });
  text(s, out, { objectName: name + " chu", x: x + 0.35, y: y + 0.55, w: w - 0.7, h: h - 0.7, fontFace: MONO, fontSize: coMono(out, w - 0.7, h - 0.75, max), color: C.text1, valign: "top" });
}
// Dãy ô chữ số: kieu[i] = "sang" | "chon" | "mo" | "bo"
function oChuSo(s, name, x, y, d, so, kieu = [], gap = 0.12, size = 28) {
  [...so].forEach((ch, i) => {
    const k = kieu[i] || "sang";
    const [fill, line, color] = { sang: [C.background2, C.background2, C.text2], chon: [C.accent1, C.accent1, C.text2],
      xanh: [C.accent2, C.accent2, C.background1], mo: [C.background1, C.accent5, C.accent5], bo: [C.background1, C.accent3, C.accent3] }[k];
    const xi = x + i * (d + gap);
    hop(s, `${name} o ${i + 1}`, xi, y, d, d, fill, line, { lineW: 1.5 });
    text(s, ch, { objectName: `${name} chu ${i + 1}`, x: xi, y, w: d, h: d, fontFace: MONO, fontSize: size, bold: true, color, align: "center", valign: "middle" });
    if (k === "bo") s.addShape(pres.shapes.LINE, { objectName: `${name} gach ${i + 1}`, x: xi + 0.12, y: y + 0.12, w: d - 0.24, h: d - 0.24, line: { color: C.accent3, width: 3 } });
  });
}
function sao(s, name, n, xPhai, y) {
  for (let i = 0; i < n; i++) s.addImage({ data: ICON["FaStar:E0A800"], x: xPhai - (n - i) * 0.3 + 0.02, y, w: 0.26, h: 0.26, altText: `${n} sao`, objectName: `${name} sao ${i + 1}` });
}
function theDe(s, name, x, y) {
  hop(s, name, x, y, 0.9, 0.36, C.accent1);
  text(s, "→ Đề", { objectName: name + " chu", x, y, w: 0.9, h: 0.36, fontSize: 14, bold: true, color: C.text2, align: "center", valign: "middle" });
}
function phan(so, ten, mo, ghi, sec) {
  pres.addSection({ title: sec });
  const s = add("Phan", sec);
  soTron(s, "So phan", String(so), 0.9, 2.3, 2.0, C.accent1, C.text2, 66);
  s.addText(ten, { placeholder: "title" });
  s.addText(mo, { placeholder: "body" });
  s.addNotes(ghi);
  return s;
}

async function main() {
  const can = [["FaPython", HEX.dk2], ["FaPlay", "FFFFFF"], ["FaBoxOpen", "FFFFFF"], ["FaExchangeAlt", "FFFFFF"], ["FaCut", "FFFFFF"],
    ["FaLaptopCode", "FFFFFF"], ["FaKeyboard", "FFFFFF"], ["FaTimes", "FFFFFF"], ["FaCheck", "FFFFFF"], ["FaLightbulb", HEX.dk2],
    ["FaSearch", "FFFFFF"], ["FaUser", "FFFFFF"], ["FaRulerCombined", "FFFFFF"], ["FaUndoAlt", "FFFFFF"], ["FaStar", "E0A800"],
    ["FaExclamationTriangle", HEX.dk2], ["FaEquals", "FFFFFF"], ["FaArrowRight", HEX.dk2]];
  await Promise.all(can.map(([t, h]) => napIcon(t, h)));
  let s;

  // ===== Mở đầu =====
  pres.addSection({ title: "Mở đầu" });
  s = add("Bia", "Mở đầu");
  text(s, "PYTHON 10 BUỔI · BUỔI 1 / 10", { objectName: "Nhan khoa hoc", x: 0.8, y: 1.55, w: 7.9, h: 0.45, fontSize: 18, bold: true, color: C.accent1, charSpacing: 3 });
  s.addText("Làm quen Python", { placeholder: "title" });
  s.addText("Biến, toán tử và tách chữ số", { placeholder: "body" });
  text(s, "120 phút · Khởi động → Lý thuyết → Thực hành → Tổng kết", { objectName: "Lich trinh", x: 0.8, y: 5.75, w: 7.9, h: 0.45, fontSize: 18, color: C.background1 });
  iconTron(s, "Logo Python", "FaPython", 9.0, 1.85, 3.4, C.accent1, HEX.dk2);
  s.addNotes("Chào lớp, giới thiệu khóa học 10 buổi. Hôm nay là buổi làm quen: chạy chương trình đầu tiên, học biến, kiểu dữ liệu, phép toán và kỹ thuật tách chữ số bằng % và //.");

  s = add("Noi dung", "Mở đầu");
  s.addText("Hôm nay các em sẽ làm được", { placeholder: "title" });
  [["FaPlay", "Tự chạy được chương trình Python đầu tiên"],
    ["FaBoxOpen", "Dùng biến, `print` và `input` để nhập, in dữ liệu"],
    ["FaExchangeAlt", "Hiểu vì sao phải viết `int(input())`"],
    ["FaCut", "Dùng `%` và `//` để tách từng chữ số của một số"]].forEach(([ic, t], i) => {
    const y = 1.7 + i * 1.22;
    iconTron(s, `Muc tieu ${i + 1}`, ic, 0.6, y, 0.8, C.accent2, "FFFFFF");
    text(s, runs(t, { fontSize: 20, color: C.text1 }), { objectName: `Noi dung muc tieu ${i + 1}`, x: 1.65, y, w: 6.0, h: 0.8, valign: "middle" });
  });
  hop(s, "The lich", 8.2, 1.6, 4.5, 5.05, C.background2);
  text(s, "Lịch buổi học", { objectName: "Tieu de lich", x: 8.55, y: 1.85, w: 3.8, h: 0.45, fontSize: 22, bold: true, color: C.text2 });
  [["0–15'", "Khởi động", C.accent2], ["15–50'", "Lý thuyết và demo", C.text2], ["50–60'", "Nghỉ giải lao", C.accent5],
    ["60–110'", "Thực hành bài 1–8", C.accent1], ["110–120'", "Tổng kết, giao bài", C.accent3]].forEach(([t, a, c], i) => {
    const y = 2.6 + i * 0.78;
    tron(s, `Cham lich ${i + 1}`, 8.55, y + 0.12, 0.26, c);
    text(s, [{ text: t, options: { bold: true, color: C.text2 } }, { text: "  " + a, options: { color: C.text1 } }],
      { objectName: `Dong lich ${i + 1}`, x: 9.0, y, w: 3.6, h: 0.5, fontSize: 17, valign: "middle" });
  });
  s.addNotes("Đọc nhanh 4 mục tiêu. Giới thiệu nhịp buổi học: 35 phút lý thuyết có demo, 50 phút thực hành. Học sinh gõ theo giáo viên, không chỉ nhìn.");

  s = add("Noi dung", "Mở đầu");
  s.addText("Đích đến: chương trình cuối khóa", { placeholder: "title" });
  text(s, "Cuối khóa, các em tự viết chương trình nhận số n, chữ số d và làm hai việc:",
    { objectName: "Dan nhap", x: 0.6, y: 1.5, w: 12.1, h: 0.5, fontSize: 20, color: C.text1 });
  [["FaSearch", "Đếm chữ số", ["sang", "chon", "sang", "sang"], "n = 4725, d = 7  →  xuất hiện 1 lần"],
    ["FaCut", "Xóa chữ số", ["sang", "bo", "sang", "sang"], "Xóa chữ số 7 khỏi 4725  →  425"]].forEach(([ic, h, kieu, kq], i) => {
    const x = 0.6 + i * 6.2;
    hop(s, `The viec ${i + 1}`, x, 2.25, 5.9, 3.0, C.background1, C.background2, { lineW: 1.5, shadow: true });
    iconTron(s, `Icon viec ${i + 1}`, ic, x + 0.35, 2.5, 0.65, C.accent2, "FFFFFF");
    text(s, h, { objectName: `Ten viec ${i + 1}`, x: x + 1.2, y: 2.5, w: 4.3, h: 0.65, fontSize: 24, bold: true, color: C.text2, valign: "middle" });
    oChuSo(s, `Chu so viec ${i + 1}`, x + 0.4, 3.4, 0.8, "4725", kieu);
    text(s, kq, { objectName: `Ket qua viec ${i + 1}`, x: x + 0.4, y: 4.45, w: 5.2, h: 0.5, fontSize: 18, color: C.text1 });
  });
  hop(s, "Loi nhan", 0.6, 5.55, 12.1, 1.1, C.text2);
  iconTron(s, "Bong den", "FaLightbulb", 0.85, 5.75, 0.7, C.accent1, HEX.dk2);
  text(s, runs("Hôm nay học hai viên gạch đầu tiên: **nhập n, d từ bàn phím** và **lấy ra từng chữ số của n**.", { fontSize: 20, color: C.background1 }),
    { objectName: "Chu loi nhan", x: 1.8, y: 5.55, w: 10.6, h: 1.1, valign: "middle" });
  s.addNotes("Cho học sinh thấy đích đến để có động lực. Hỏi: 4725 có mấy chữ số 7? Xóa chữ số 7 thì còn số nào? Cả hai việc đều cần đi qua từng chữ số: hôm nay học cách lấy từng chữ số.");

  // ===== Khởi động =====
  phan(1, "Khởi động", "0–15' · Chạy chương trình Python đầu tiên",
    "Kiểm tra máy: Python và Thonny (hoặc VS Code) đã cài xong. Ai chưa cài thì ngồi cùng bạn.", "Khởi động");

  s = add("Noi dung", "Khởi động");
  s.addText("Chương trình đầu tiên", { placeholder: "title" });
  [["FaLaptopCode", "Mở Thonny", "hoặc VS Code"], ["FaKeyboard", "Gõ code", "lưu file bai1.py"], ["FaPlay", "Bấm Run", "xem kết quả bên dưới"]].forEach(([ic, h, sub], i) => {
    const x = 0.6 + i * 4.15;
    iconTron(s, `Buoc ${i + 1}`, ic, x, 1.6, 0.85, C.accent2, "FFFFFF");
    text(s, [{ text: h, options: { fontSize: 20, bold: true, color: C.text2, breakLine: true } }, { text: sub, options: { fontSize: 16, color: C.text1 } }],
      { objectName: `Chu buoc ${i + 1}`, x: x + 1.05, y: 1.6, w: 2.5, h: 0.85, valign: "middle" });
    if (i < 2) muiTen(s, `Mui ten buoc ${i + 1}`, x + 3.45, 2.03, 0.5);
  });
  khungCode(s, "Code dau tien", 0.6, 2.95, 7.0, 2.45, P.dauTien.code, 24);
  muiTen(s, "Mui ten ket qua", 7.75, 4.18, 0.5, C.accent2);
  khungKetQua(s, "Ket qua dau tien", 8.4, 2.95, 4.3, 2.45, P.dauTien.out, 24);
  text(s, runs("`print` in ra màn hình. Các phần cách nhau bởi dấu phẩy được in cách nhau một dấu cách.", { fontSize: 18, color: C.text1 }),
    { objectName: "Giai thich print", x: 0.6, y: 5.7, w: 12.1, h: 0.8, valign: "top" });
  s.addNotes("Giáo viên gõ trực tiếp, học sinh gõ theo. Cố ý gõ sai một lần (quên dấu ngoặc kép) để học sinh thấy thông báo lỗi và biết đọc dòng báo lỗi.");

  // ===== Lý thuyết =====
  phan(2, "Lý thuyết", "15–50' · Biến, kiểu dữ liệu, phép toán và tách chữ số",
    "35 phút. Giáo viên gõ code, học sinh gõ theo trên máy của mình.", "Lý thuyết");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Biến là chiếc hộp có tên", { placeholder: "title" });
  khungCode(s, "Code bien", 0.6, 1.6, 5.7, 2.5, P.bien.code, 24);
  khungKetQua(s, "Ket qua bien", 0.6, 4.3, 5.7, 1.25, P.bien.out, 24);
  text(s, runs("Dấu `=` là **phép gán**: cất giá trị bên phải vào hộp bên trái.", { fontSize: 18, color: C.text1 }),
    { objectName: "Giai thich gan", x: 0.6, y: 5.8, w: 5.7, h: 0.9, valign: "top" });
  [["ten", '"An"', "str"], ["tuoi", "12", "int"], ["diem", "8.5", "float"]].forEach(([ten, gt, kieu], i) => {
    const x = 6.95 + i * 1.95;
    text(s, ten, { objectName: `Ten hop ${i + 1}`, x, y: 1.75, w: 1.7, h: 0.5, fontFace: MONO, fontSize: 22, bold: true, color: C.text2, align: "center" });
    hop(s, `Hop ${i + 1}`, x, 2.3, 1.7, 1.5, C.background2, C.accent2, { lineW: 2.5 });
    text(s, gt, { objectName: `Gia tri hop ${i + 1}`, x, y: 2.3, w: 1.7, h: 1.5, fontFace: MONO, fontSize: 26, bold: true, color: C.text1, align: "center", valign: "middle" });
    hop(s, `Kieu hop ${i + 1}`, x + 0.3, 4.0, 1.1, 0.42, C.accent1);
    text(s, kieu, { objectName: `Chu kieu hop ${i + 1}`, x: x + 0.3, y: 4.0, w: 1.1, h: 0.42, fontFace: MONO, fontSize: 16, bold: true, color: C.text2, align: "center", valign: "middle" });
  });
  text(s, doan(["Mỗi hộp có **tên** (`tuoi`), **giá trị** (`12`) và **kiểu** (`int`).", "Gán lại thì giá trị cũ bị thay: `tuoi = 13`."], { fontSize: 18, color: C.text1 }, 8),
    { objectName: "Giai thich hop", x: 6.95, y: 4.8, w: 5.75, h: 1.6, valign: "top" });
  s.addNotes("Vẽ ba chiếc hộp lên bảng. Hỏi: sau lệnh tuoi = 13 thì hộp tuoi chứa gì? Nhấn mạnh tên biến không có dấu, không có dấu cách.");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Ba kiểu dữ liệu đầu tiên", { placeholder: "title" });
  [["int", "Số nguyên", "12   -3   0", "Đếm, đánh số, chữ số"], ["float", "Số thực", "8.5   3.14", "Kết quả của phép chia /"],
    ["str", "Chuỗi (văn bản)", '"An"   "5"', "Mọi thứ input() trả về"]].forEach(([k, ten, vd, dung], i) => {
    const x = 0.6 + i * 4.15;
    hop(s, `The kieu ${i + 1}`, x, 1.6, 3.85, 3.55, C.background2);
    text(s, k, { objectName: `Ten kieu ${i + 1}`, x: x + 0.35, y: 1.85, w: 3.2, h: 0.75, fontFace: MONO, fontSize: 40, bold: true, color: C.accent2 });
    text(s, ten, { objectName: `Mo ta kieu ${i + 1}`, x: x + 0.35, y: 2.65, w: 3.2, h: 0.5, fontSize: 22, bold: true, color: C.text2 });
    text(s, vd, { objectName: `Vi du kieu ${i + 1}`, x: x + 0.35, y: 3.35, w: 3.2, h: 0.55, fontFace: MONO, fontSize: 22, color: C.text1 });
    text(s, dung, { objectName: `Dung kieu ${i + 1}`, x: x + 0.35, y: 4.15, w: 3.2, h: 0.75, fontSize: 18, color: C.text1, valign: "top" });
  });
  hop(s, "Canh bao kieu", 0.6, 5.45, 12.1, 1.2, C.text2);
  iconTron(s, "Icon canh bao", "FaExclamationTriangle", 0.85, 5.7, 0.7, C.accent1, HEX.dk2);
  text(s, runs("`5` là số, `\"5\"` là chuỗi. Trông giống nhau nhưng Python xử lý khác hẳn: dấu ngoặc kép quyết định kiểu.", { fontSize: 20, color: C.background1 }),
    { objectName: "Chu canh bao", x: 1.8, y: 5.45, w: 10.6, h: 1.2, valign: "middle" });
  s.addNotes('Cho học sinh gõ type(12), type(8.5), type("5") để tự xem kiểu. Câu hỏi: type("12") là gì?');

  s = add("Noi dung", "Lý thuyết");
  s.addText("input() luôn trả về chuỗi", { placeholder: "title" });
  [["quen", "FaTimes", C.accent3, "Quên int()", P.quenInt, 'Hai chuỗi nối nhau: "5" + "3" ra 53'],
    ["co", "FaCheck", C.accent6, "Có int()", P.coInt, "Hai số cộng nhau: 5 + 3 ra 8"]].forEach(([k, ic, mau, h, p, cap], i) => {
    const x = 0.6 + i * 6.2;
    iconTron(s, `Icon ${k}`, ic, x, 1.55, 0.65, mau, "FFFFFF");
    text(s, h, { objectName: `Tieu de ${k}`, x: x + 0.85, y: 1.55, w: 4.5, h: 0.65, fontSize: 24, bold: true, color: mau, valign: "middle" });
    khungCode(s, `Code ${k}`, x, 2.35, 5.9, 1.85, p.code, 20);
    khungKetQua(s, `Ket qua ${k}`, x, 4.35, 5.9, 1.75, p.out, 20);
    text(s, cap, { objectName: `Giai thich ${k}`, x, y: 6.2, w: 5.9, h: 0.45, fontSize: 18, color: C.text1 });
  });
  s.addNotes("Chạy cả hai chương trình, cùng nhập 5 và 3. Hỏi lớp vì sao bên trái ra 53. Chốt: số nhập từ bàn phím luôn phải bọc int(input(...)). Đề cuối khóa nhập n và d cũng vậy.");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Đoán kết quả trước khi chạy", { placeholder: "title" });
  const theDoan = (s, i, lap) => {
    const [e, kq, gt] = DOAN[i];
    const x = 0.6 + i * 3.1;
    hop(s, `The doan ${i + 1}`, x, 1.6, 2.85, 3.6, lap ? C.background2 : C.background1, C.background2, { lineW: 1.5, shadow: !lap });
    soTron(s, `So doan ${i + 1}`, String(i + 1), x + 0.3, 1.85, 0.55, C.accent2, C.background1, 18);
    text(s, e, { objectName: `Bieu thuc ${i + 1}`, x: x + 0.3, y: 2.75, w: 2.4, h: 0.5, fontFace: MONO, fontSize: 20, bold: true, color: C.text1 });
    text(s, lap ? kq : "?", { objectName: `Dap an ${i + 1}`, x: x + 0.3, y: 3.45, w: 2.3, h: 0.85, fontFace: lap ? MONO : undefined, fontSize: 44, bold: true, color: lap ? C.accent3 : C.accent2 });
    if (lap) text(s, gt, { objectName: `Giai thich dap an ${i + 1}`, x: x + 0.3, y: 4.35, w: 2.4, h: 0.7, fontSize: 16, color: C.text1, valign: "top" });
  };
  DOAN.forEach((_, i) => theDoan(s, i, false));
  text(s, runs("Mỗi biểu thức được đặt trong `print(...)`. Viết câu trả lời ra giấy trước, rồi mới chạy để kiểm tra (bài 3).", { fontSize: 18, color: C.text1 }),
    { objectName: "Huong dan doan", x: 0.6, y: 5.55, w: 12.1, h: 0.7, valign: "top" });
  s.addNotes(`Cho cả lớp giơ tay đoán từng câu, chưa nói đáp án. Đáp án ở slide sau: ${DOAN.map(([e, k]) => `${e} → ${k}`).join("; ")}.`);

  s = add("Noi dung", "Lý thuyết");
  s.addText("Đáp án: chuỗi và số khác nhau", { placeholder: "title" });
  DOAN.forEach((_, i) => theDoan(s, i, true));
  text(s, runs("Với chuỗi, `+` là **nối**; với số, `+` là **cộng**. Muốn tính toán, phải dùng `int()` đổi chuỗi thành số.", { fontSize: 18, color: C.text1 }),
    { objectName: "Chot dap an", x: 0.6, y: 5.55, w: 12.1, h: 0.7, valign: "top" });
  s.addNotes('Câu 3 hay bị đoán là 15: "5" * 3 là lặp chuỗi ba lần. Câu 4 giống điều xảy ra khi viết int(input()).');

  s = add("Noi dung", "Lý thuyết");
  s.addText("In kết quả gọn gàng với f-string", { placeholder: "title" });
  khungCode(s, "Code fstring", 0.6, 1.6, 7.0, 2.75, P.fstring.code, 24);
  khungKetQua(s, "Ket qua fstring", 0.6, 4.55, 7.0, 1.6, P.fstring.out, 24);
  [["FaKeyboard", "Chữ f trước dấu nháy", "Báo cho Python biết chuỗi này có chỗ cần điền giá trị."],
    ["FaEquals", "Biểu thức trong { }", "Được tính trước rồi chèn vào: `{a + b}` thành `10`."]].forEach(([ic, h, b], i) => {
    const y = 1.6 + i * 2.35;
    hop(s, `The fstring ${i + 1}`, 8.0, y, 4.7, 2.1, C.background2);
    iconTron(s, `Icon fstring ${i + 1}`, ic, 8.3, y + 0.3, 0.6, C.accent2, "FFFFFF");
    text(s, h, { objectName: `Tieu de fstring ${i + 1}`, x: 9.1, y: y + 0.3, w: 3.4, h: 0.6, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
    text(s, runs(b, { fontSize: 18, color: C.text1 }), { objectName: `Noi dung fstring ${i + 1}`, x: 8.3, y: y + 1.05, w: 4.1, h: 0.95, valign: "top" });
  });
  s.addNotes("Bài 2 trên lớp dùng f-string để in Tổng, Hiệu, Tích. Cho học sinh sửa dòng cuối thành phép trừ.");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Bảy phép toán số học", { placeholder: "title" });
  PHEP.forEach(([op, ten, vd, kq], i) => {
    const x = 0.6 + (i % 4) * 3.1, y = 1.6 + Math.floor(i / 4) * 2.55;
    const noi = op === "//" || op === "%";
    hop(s, `O phep ${i + 1}`, x, y, 2.85, 2.3, noi ? C.accent1 : C.background2);
    text(s, op, { objectName: `Dau phep ${i + 1}`, x: x + 0.3, y: y + 0.2, w: 2.3, h: 0.75, fontFace: MONO, fontSize: 40, bold: true, color: noi ? C.text2 : C.accent2 });
    text(s, ten, { objectName: `Ten phep ${i + 1}`, x: x + 0.3, y: y + 0.95, w: 2.5, h: 0.45, fontSize: 16, bold: true, color: C.text2 });
    text(s, `${vd} → ${kq}`, { objectName: `Vi du phep ${i + 1}`, x: x + 0.3, y: y + 1.55, w: 2.45, h: 0.5, fontFace: MONO, fontSize: 18, color: C.text1 });
  });
  hop(s, "O trong tam", 0.6 + 3 * 3.1, 4.15, 2.85, 2.3, C.text2);
  text(s, runs("Trọng tâm hôm nay: `//` và `%`", { fontSize: 24, bold: true, color: C.background1 }),
    { objectName: "Chu trong tam", x: 0.6 + 3 * 3.1 + 0.3, y: 4.15, w: 2.3, h: 2.3, valign: "middle" });
  s.addNotes("Bài 4 trên lớp: tính tay rồi kiểm tra bằng máy. Nhấn mạnh / luôn ra số thực (17 / 5 = 3.4, 10 / 2 = 5.0), còn // bỏ phần thập phân.");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Chia 17 cái kẹo cho 5 bạn", { placeholder: "title" });
  for (let b = 0; b < 5; b++) {
    const x = 0.85 + b * 1.2;
    iconTron(s, `Ban ${b + 1}`, "FaUser", x, 1.65, 0.7, C.accent2, "FFFFFF");
    for (let k = 0; k < 3; k++) tron(s, `Keo ban ${b + 1} cai ${k + 1}`, x + 0.1, 2.6 + k * 0.62, 0.5, C.accent1);
  }
  hop(s, "Khung du", 6.95, 2.45, 1.5, 1.75, C.background1, C.accent3, { lineW: 2 });
  tron(s, "Keo du 1", 7.45, 2.6, 0.5, C.accent3);
  tron(s, "Keo du 2", 7.45, 3.22, 0.5, C.accent3);
  text(s, "còn dư", { objectName: "Nhan du", x: 6.95, y: 1.85, w: 1.5, h: 0.45, fontSize: 18, bold: true, color: C.accent3, align: "center" });
  text(s, "17 = 5 × 3 + 2", { objectName: "Dang thuc", x: 0.6, y: 4.7, w: 7.85, h: 0.9, fontFace: MONO, fontSize: 40, bold: true, color: C.text2, align: "center", valign: "middle" });
  hop(s, "The ket qua chia", 8.9, 1.6, 3.8, 4.0, C.background2);
  [["17 // 5", "3", "mỗi bạn được 3 cái", C.text2], ["17 % 5", "2", "còn dư 2 cái", C.accent3]].forEach(([e, kq, cap, mau], i) => {
    const y = 1.9 + i * 1.8;
    text(s, [{ text: e, options: { color: C.text1 } }, { text: "  →  ", options: { color: C.accent5 } }, { text: kq, options: { color: mau } }],
      { objectName: `Phep chia ${i + 1}`, x: 9.2, y, w: 3.3, h: 0.65, fontFace: MONO, fontSize: 26, bold: true, valign: "middle" });
    text(s, cap, { objectName: `Giai thich chia ${i + 1}`, x: 9.2, y: y + 0.7, w: 3.3, h: 0.45, fontSize: 18, color: C.text1 });
  });
  text(s, runs("Chia cho 10 cũng vậy: `4725 // 10` là `472`, còn `4725 % 10` là `5`. **Phần dư chính là chữ số cuối!**", { fontSize: 20, color: C.text1 }),
    { objectName: "Cau noi sang chu so", x: 0.6, y: 5.95, w: 12.1, h: 0.75, valign: "top" });
  s.addNotes("Dùng ví dụ chia kẹo để học sinh nhớ: // là mỗi người được bao nhiêu, % là còn dư bao nhiêu. Câu cuối dẫn sang slide tách chữ số.");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Tách chữ số cuối của 4725", { placeholder: "title" });
  [["4725 % 10", ["mo", "mo", "mo", "chon"], "5", "lấy chữ số cuối", C.accent3],
    ["4725 // 10", ["xanh", "xanh", "xanh", "bo"], "472", "bỏ chữ số cuối", C.accent2]].forEach(([e, kieu, kq, cap, mau], i) => {
    const y = 1.75 + i * 2.0;
    text(s, e, { objectName: `Phep tach ${i + 1}`, x: 0.6, y, w: 3.8, h: 1.0, fontFace: MONO, fontSize: 30, bold: true, color: C.text2, valign: "middle" });
    oChuSo(s, `O tach ${i + 1}`, 4.5, y, 1.0, "4725", kieu, 0.15, 36);
    muiTen(s, `Mui ten tach ${i + 1}`, 9.25, y + 0.5, 0.7, C.accent5);
    text(s, kq, { objectName: `Ket qua tach ${i + 1}`, x: 10.2, y, w: 2.5, h: 1.0, fontFace: MONO, fontSize: 44, bold: true, color: mau, valign: "middle" });
    text(s, cap, { objectName: `Giai thich tach ${i + 1}`, x: 4.5, y: y + 1.1, w: 4.5, h: 0.45, fontSize: 18, color: C.text1 });
  });
  hop(s, "Loi nhan tach", 0.6, 5.85, 12.1, 0.85, C.text2);
  text(s, runs("Lặp lại hai bước này là đi qua được mọi chữ số. Buổi 3 sẽ dùng vòng lặp để làm việc đó.", { fontSize: 20, color: C.background1 }),
    { objectName: "Chu loi nhan tach", x: 0.95, y: 5.85, w: 11.5, h: 0.85, valign: "middle" });
  s.addNotes("Làm tay trên bảng với n = 4725: 4725 % 10 = 5, 4725 // 10 = 472, rồi tiếp 472 % 10 = 2, 472 // 10 = 47... Cho học sinh nói tiếp đến khi n = 0.");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Lấy chữ số ở hàng bất kỳ (n = 4725)", { placeholder: "title" });
  HANG.forEach(([hang, e, vt], i) => {
    const y = 1.6 + i * 1.03;
    if (i % 2 === 0) hop(s, `Nen hang ${i + 1}`, 0.6, y, 12.1, 0.92, C.background2);
    text(s, hang, { objectName: `Ten hang ${i + 1}`, x: 0.9, y, w: 1.6, h: 0.92, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
    text(s, e, { objectName: `Cong thuc hang ${i + 1}`, x: 2.6, y, w: 4.2, h: 0.92, fontFace: MONO, fontSize: 24, color: C.text1, valign: "middle" });
    oChuSo(s, `O hang ${i + 1}`, 7.1, y + 0.13, 0.66, "4725", [0, 1, 2, 3].map((j) => (j === vt ? "chon" : "mo")), 0.1, 22);
    muiTen(s, `Mui ten hang ${i + 1}`, 10.3, y + 0.46, 0.6, C.accent5);
    text(s, "4725"[vt], { objectName: `Ket qua hang ${i + 1}`, x: 11.2, y, w: 1.2, h: 0.92, fontFace: MONO, fontSize: 32, bold: true, color: C.accent3, valign: "middle" });
  });
  hop(s, "Cong thuc chung", 0.6, 5.85, 12.1, 0.85, C.text2);
  text(s, runs("Bước 1: dùng `//` đẩy chữ số cần lấy về cuối.   Bước 2: dùng `% 10` để lấy nó ra.", { fontSize: 20, color: C.background1 }),
    { objectName: "Chu cong thuc chung", x: 0.95, y: 5.85, w: 11.5, h: 0.85, valign: "middle" });
  s.addNotes("Bài 6 và bài 7 trên lớp dùng đúng các công thức này. Hỏi: muốn lấy chữ số hàng chục của 9031 thì viết gì? (9031 // 10 % 10 = 3).");

  s = add("Noi dung", "Lý thuyết");
  s.addText("So sánh cho kết quả True hoặc False", { placeholder: "title" });
  khungCode(s, "Code so sanh", 0.6, 1.6, 7.0, 3.1, P.soSanh.code, 22);
  hop(s, "Dieu kien de", 0.6, 4.95, 7.0, 1.7, C.text2);
  text(s, runs("`0 <= d <= 9` đúng là điều kiện đề yêu cầu cho chữ số d. Python cho viết liền như trong toán.", { fontSize: 20, color: C.background1 }),
    { objectName: "Chu dieu kien de", x: 0.95, y: 4.95, w: 6.3, h: 1.7, valign: "middle" });
  [["Sáu phép so sánh", "`>`   `<`   `>=`   `<=`   `==`   `!=`"], ["`=` khác `==`", "`=` là gán giá trị, `==` là hỏi có bằng không."],
    ["True là 1, False là 0", "Khi cộng, `True` được tính là 1. Gợi ý cho bài 8."]].forEach(([h, b], i) => {
    const y = 1.6 + i * 1.72;
    hop(s, `The so sanh ${i + 1}`, 8.0, y, 4.7, 1.55, C.background2);
    text(s, runs(h, { fontSize: 20, bold: true, color: C.text2 }), { objectName: `Tieu de so sanh ${i + 1}`, x: 8.3, y: y + 0.2, w: 4.1, h: 0.45, valign: "middle" });
    text(s, runs(b, { fontSize: 18, color: C.text1 }), { objectName: `Noi dung so sanh ${i + 1}`, x: 8.3, y: y + 0.7, w: 4.1, h: 0.75, valign: "top" });
  });
  s.addNotes("Gõ từng dòng và cho học sinh đoán trước. Dòng cuối: (d == 7) là True, True + 1 = 2.");

  s = add("Noi dung", "Lý thuyết");
  s.addText("Ba lỗi thường gặp", { placeholder: "title" });
  LOI.forEach(([h, sai, kqSai, dung, kqDung], i) => {
    const x = 0.6 + i * 4.15;
    soTron(s, `So loi ${i + 1}`, String(i + 1), x, 1.6, 0.6, C.text2, C.background1, 20);
    text(s, h, { objectName: `Ten loi ${i + 1}`, x: x + 0.8, y: 1.6, w: 3.05, h: 0.6, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
    [[sai, kqSai, "FaTimes", C.accent3, C.background1, 2.45], [dung, kqDung, "FaCheck", C.accent6, C.background2, 4.4]].forEach(([e, kq, ic, mau, nen, y], j) => {
      const k = j ? "dung" : "sai";
      hop(s, `The ${k} ${i + 1}`, x, y, 3.85, 1.75, nen, mau, { lineW: 2 });
      iconTron(s, `Icon ${k} ${i + 1}`, ic, x + 0.25, y + 0.25, 0.45, mau, "FFFFFF");
      text(s, e, { objectName: `Code ${k} ${i + 1}`, x: x + 0.25, y: y + 0.8, w: 3.4, h: 0.4, fontFace: MONO, fontSize: 18, bold: true, color: C.text1 });
      text(s, [{ text: "→ ", options: { color: C.accent5 } }, { text: kq, options: { color: mau, bold: true } }],
        { objectName: `Ket qua ${k} ${i + 1}`, x: x + 0.25, y: y + 1.2, w: 3.4, h: 0.4, fontFace: MONO, fontSize: 18 });
    });
  });
  text(s, "Đỏ: viết sai và kết quả nhận được · Xanh: cách viết đúng", { objectName: "Chu thich loi", x: 0.6, y: 6.3, w: 12.1, h: 0.4, fontSize: 16, italic: true, color: C.text2 });
  s.addNotes("Ba lỗi này gặp nhiều nhất ở buổi 1. Khi chữa bài trên lớp, chỉ lại đúng slide này.");

  // ===== Thực hành =====
  phan(3, "Thực hành", "60–110' · 8 bài trên lớp, từ dễ đến khó",
    "Một sao: mọi học sinh phải xong trên lớp. Hai sao: vận dụng. Ba sao: thử thách cho học sinh làm nhanh. Nhãn Đề: bài nối thẳng tới đề cuối khóa, không được bỏ qua.", "Thực hành");

  const BAI = [
    [1, 1, false, "Chào hỏi", "Nhập tên, in ra `Xin chào, <tên>!`", "An → `Xin chào, An!`"],
    [2, 1, false, "Tổng, hiệu, tích", "Nhập hai số nguyên a, b; in tổng, hiệu, tích.", "7, 3 → `Tổng: 10`, `Hiệu: 4`, `Tích: 21`"],
    [3, 1, true, "Đoán rồi mới chạy", "Viết ra giấy kết quả 4 lệnh `print` ở slide Đoán kết quả, rồi chạy để kiểm tra.", "Rút ra: số và chuỗi khác nhau thế nào?"],
    [4, 1, false, "Tính tay", "`17 // 5`     `17 % 5`     `2 ** 10`", "`4725 % 10`     `4725 // 10`     `4725 // 100 % 10`"],
    [5, 2, false, "Đổi giây", "Nhập số giây, đổi ra giờ, phút, giây.", "3725 → `1 giờ 2 phút 5 giây`"],
    [6, 2, true, "Tách 3 chữ số", "In chữ số hàng trăm, chục, đơn vị.", "472 → `4 7 2`"],
    [7, 2, true, "Tổng các chữ số", "Nhập số có 4 chữ số, in tổng các chữ số.", "2026 → `10`"],
    [8, 3, true, "Đếm chữ số d", "Nhập n có 4 chữ số và chữ số d; in số lần d xuất hiện trong n.", "Gợi ý: `True` được tính là 1 khi cộng."],
  ];
  [["Bài 1–4: ai cũng phải làm xong", BAI.slice(0, 4)], ["Bài 5–8: vận dụng và thử thách", BAI.slice(4)]].forEach(([tieuDe, ds]) => {
    s = add("Noi dung", "Thực hành");
    s.addText(tieuDe, { placeholder: "title" });
    ds.forEach(([so, nSao, de, ten, yc, vd], i) => {
      const x = 0.6 + (i % 2) * 6.2, y = 1.6 + Math.floor(i / 2) * 2.6;
      hop(s, `The bai ${so}`, x, y, 5.9, 2.35, C.background2);
      soTron(s, `So bai ${so}`, String(so), x + 0.3, y + 0.3, 0.6, C.accent2, C.background1, 20);
      const xPill = x + 5.6 - nSao * 0.3 - 1.0;
      text(s, ten, { objectName: `Ten bai ${so}`, x: x + 1.1, y: y + 0.3, w: (de ? xPill : x + 5.6 - nSao * 0.3) - x - 1.2, h: 0.6, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
      sao(s, `Bai ${so}`, nSao, x + 5.6, y + 0.46);
      if (de) theDe(s, `De bai ${so}`, xPill, y + 0.42);
      text(s, doan([yc, vd], { fontSize: 18, color: C.text1 }, 6), { objectName: `Yeu cau bai ${so}`, x: x + 0.3, y: y + 1.05, w: 5.3, h: 1.2, valign: "top" });
    });
    s.addNotes(ds.map(([so, nSao, de, ten, yc, vd]) => `Bài ${so} (${nSao} sao${de ? ", nối tới đề" : ""}): ${ten}. ${yc.replace(/`/g, "")} ${vd.replace(/`/g, "")}`).join("\n") +
      (ds[0][0] === 1 ? "\nĐáp án bài 4: 3, 2, 1024, 5, 472, 7." : "\nBài 8: dem = (n // 1000 == d) + (n // 100 % 10 == d) + (n // 10 % 10 == d) + (n % 10 == d)."));
  });

  // ===== Tổng kết =====
  pres.addSection({ title: "Tổng kết" });
  s = add("Noi dung", "Tổng kết");
  s.addText("Bài về nhà", { placeholder: "title" });
  [["FaRulerCombined", "Hình chữ nhật", ["Nhập chiều dài, chiều rộng; in chu vi và diện tích.", "Ví dụ: dài 5, rộng 3 → `Chu vi: 16`, `Diện tích: 15`"]],
    ["FaUndoAlt", "Đảo ngược số có 3 chữ số", ["Chỉ dùng phép toán, không dùng chuỗi. Ví dụ: 472 → `274`.", "Thử với 120: kết quả là `21`. **Vì sao số 0 biến mất?**"]]].forEach(([ic, h, b], i) => {
    const x = 0.6 + i * 6.2;
    hop(s, `The ve nha ${i + 1}`, x, 1.6, 5.9, 5.05, C.background2);
    iconTron(s, `Icon ve nha ${i + 1}`, ic, x + 0.35, 1.95, 0.9, C.accent2, "FFFFFF");
    text(s, h, { objectName: `Ten ve nha ${i + 1}`, x: x + 0.35, y: 3.1, w: 5.2, h: 0.6, fontSize: 24, bold: true, color: C.text2 });
    text(s, doan(b, { fontSize: 20, color: C.text1 }, 12), { objectName: `Noi dung ve nha ${i + 1}`, x: x + 0.35, y: 3.85, w: 5.2, h: 2.55, valign: "top" });
  });
  s.addNotes("Bài 2 về nhà: 120 đảo thành 021, nhưng số nguyên không giữ số 0 ở đầu nên in ra 21. Đây cũng là điều Hàm 2 cuối khóa sẽ gặp.");

  s = add("Noi dung toi", "Tổng kết");
  s.addText("Ghi nhớ hôm nay", { placeholder: "title" });
  [["int(input())", "Số nhập từ bàn phím phải đổi kiểu trước khi tính"], ["n % 10", "Lấy chữ số cuối của n"], ["n // 10", "Bỏ chữ số cuối của n"]].forEach(([code, cap], i) => {
    const x = 0.6 + i * 4.15;
    hop(s, `The ghi nho ${i + 1}`, x, 1.65, 3.85, 3.8, C.text1);
    text(s, String(i + 1), { objectName: `So ghi nho ${i + 1}`, x: x + 0.35, y: 1.9, w: 1.0, h: 1.0, fontSize: 60, bold: true, color: C.accent1 });
    text(s, code, { objectName: `Code ghi nho ${i + 1}`, x: x + 0.35, y: 3.05, w: 3.2, h: 0.6, fontFace: MONO, fontSize: 26, bold: true, color: C.background1 });
    text(s, cap, { objectName: `Chu ghi nho ${i + 1}`, x: x + 0.35, y: 3.8, w: 3.2, h: 1.3, fontSize: 20, color: C.background2, valign: "top" });
  });
  iconTron(s, "Icon buoi sau", "FaArrowRight", 0.6, 5.95, 0.7, C.accent1, HEX.dk2);
  text(s, runs("**Buổi sau:** rẽ nhánh `if / elif / else` để kiểm tra n, d nhập vào.", { fontSize: 20, color: C.background1 }),
    { objectName: "Buoi sau", x: 1.55, y: 5.95, w: 11.1, h: 0.7, valign: "middle" });
  s.addNotes("Chốt ba điều cần nhớ. Nhắc bài về nhà và lỗi thường gặp. Buổi 2 bắt đầu bằng chữa bài về nhà.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("Wrote", OUT, "slides:", pres.slides.length);
}
main();
