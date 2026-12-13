"""Khung chung cho các trang trắc nghiệm: chạy code để tính đáp án, xáo vị trí đáp án, sinh trang HTML.
Dùng trong make_trac_nghiem_b1.py, make_trac_nghiem_b2.py.
"""
import builtins
import contextlib
import io
import json
import random
import re
from collections import Counter
from pathlib import Path

from slide_kit import FACES, esc, ghi_muc_luc, hl

WEB = Path(__file__).resolve().parent.parent / "web"


def ket_qua(src, inputs=()):
    """Màn hình khi chạy src (không in lại phần gõ vào); nếu lỗi thì trả về tên lỗi."""
    try:
        ma = compile(src, "<cau>", "exec")
    except SyntaxError as e:
        return type(e).__name__
    feed, buf = iter(inputs), io.StringIO()
    cu = builtins.input
    builtins.input = lambda prompt="": next(feed)
    try:
        with contextlib.redirect_stdout(buf):
            exec(ma, {})
    except Exception as e:  # noqa: BLE001
        return type(e).__name__
    finally:
        builtins.input = cu
    return buf.getvalue().rstrip("\n")


def hop_le(src):
    try:
        compile(src, "<cau>", "exec")
        return True
    except SyntaxError:
        return False



def man_hinh(src, inputs=()):
    """Như ket_qua nhưng giữ phần đã in trước khi gặp lỗi: 'A\\nTypeError'."""
    feed, buf = iter(inputs), io.StringIO()
    cu = builtins.input
    builtins.input = lambda prompt="": next(feed)
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(src, "<cau>", "exec"), {})
        loi = ""
    except Exception as e:  # noqa: BLE001
        loi = type(e).__name__
    finally:
        builtins.input = cu
    return "\n".join(x for x in [buf.getvalue().rstrip("\n"), loi] if x)


class BoDe:
    """Các đề của một buổi. bd.cau(ten_de, ...) thêm một câu; bd.xuat(trang) sinh các trang."""

    def __init__(self, buoi, ten_cac_de):
        self.buoi = buoi
        self.de = {k: [] for k in ten_cac_de}

    def cau(self, de, hoi, chon, dung=None, code="", inputs=(), giai="", kt=None, mono=None):
        """Thêm một câu. Nếu có code và dung=None: đáp án là lựa chọn trùng với kết quả chạy code.
        mono: True/False ép mọi lựa chọn hiện (hoặc không) bằng font code; None thì tự đoán."""
        assert len(chon) == 4 and len(set(chon)) == 4, chon
        if dung is None:
            kq = ket_qua(code, inputs)
            khop = [i for i, c in enumerate(chon) if c == kq]
            assert len(khop) == 1, (hoi, kq, chon)
            dung = khop[0]
        if kt is not None:
            assert kt(), hoi
        self.de[de].append({"hoi": hoi, "code": code, "inputs": list(inputs), "chon": list(chon), "dung": dung, "giai": giai, "mono": mono})

    def xao(self):
        """Xáo vị trí đáp án (cố định theo seed) cho đều A, B, C, D."""
        for ten, ds in self.de.items():
            rng = random.Random(f"b{self.buoi}-{ten}")
            vi_tri = [i % 4 for i in range(len(ds))]
            rng.shuffle(vi_tri)
            for q, vt in zip(ds, vi_tri):
                dung = q["chon"][q["dung"]]
                khac = [c for i, c in enumerate(q["chon"]) if i != q["dung"]]
                rng.shuffle(khac)
                khac.insert(vt, dung)
                q["chon"], q["dung"] = khac, vt

    def xuat(self, trang):
        """trang: {ten_de: {thu_muc, h1, phut, mo_ta}}; mỗi đề một trang, đầu trang trỏ sang các đề còn lại."""
        self.xao()
        thu_muc_buoi = WEB / f"buoi-{self.buoi}"
        for k, t in trang.items():
            khac = [v for kk, v in trang.items() if kk != k]
            data = {k: {"mo_ta": t["mo_ta"], "cau": [html_cau(q) for q in self.de[k]]}}
            meta = (f'{len(self.de[k])} câu · khoảng {t["phut"]} phút · Đề còn lại: '
                    + ", ".join(f'<a href="../{v["thu_muc"]}/">{esc(v["h1"])}</a>' for v in khac))
            html = (PAGE.replace("__BUOI__", str(self.buoi)).replace("__TITLE__", f'Trắc nghiệm buổi {self.buoi} · {t["h1"]}')
                    .replace("__H1__", esc(t["h1"])).replace("__META__", meta)
                    .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
            (thu_muc_buoi / t["thu_muc"]).mkdir(parents=True, exist_ok=True)
            (thu_muc_buoi / t["thu_muc"] / "index.html").write_text(html)
            print("Trang:", thu_muc_buoi / t["thu_muc"] / "index.html")
        ghi_muc_luc(WEB)
        for k, ds in self.de.items():
            print(k, len(ds), "câu; vị trí đáp án:", dict(sorted(Counter("ABCD"[q["dung"]] for q in ds).items())))


def chon_dung_duy_nhat(bieu_thuc, dac_ta, mien):
    """Trong các biểu thức, đúng một cái cho cùng kết quả với dac_ta trên mọi giá trị trong mien; trả về chỉ số."""
    dung = [i for i, b in enumerate(bieu_thuc) if all(bool(eval(b, {}, v)) == dac_ta(v) for v in mien)]
    assert len(dung) == 1, (bieu_thuc, dung)
    return dung[0]



def md(t):
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", t)


def html_cau(q):
    return {"hoi": md(q["hoi"]), "code": "<br>".join(hl(l) for l in q["code"].split("\n")) if q["code"] else "",
            "go": " rồi ".join(q["inputs"]), "chon": ["<br>".join(esc(l) for l in c.split("\n")) for c in q["chon"]],
            "mono": [q["mono"] if q.get("mono") is not None else not c.startswith(("Không in", "In ra")) and "báo" not in c and (bool(q["code"]) or any(ch in c for ch in "=<>%\"")) for c in q["chon"]], "dung": q["dung"], "giai": md(q["giai"])}



fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in FACES.values())
PAGE = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
""" + fonts + """
<style>
:root { --navy: #0B3C49; --teal: #1F7A7A; --yel: #FFC83D; --bg: #F7F9F8; --card: #FDFEFD; --mint: #E5F0EE; --ink: #1C2B31; --muted: #5B6F75; --ok: #1E7A46; --okbg: #E3F2E9; --bad: #C2410C; --badbg: #FBEDE5; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font-family: 'Be Vietnam Pro', Arial, sans-serif; font-size: 18px; line-height: 1.5; }
header { background: var(--navy); color: #F7F9F8; padding: 28px 20px 0; }
.wrap { max-width: 920px; margin: 0 auto; }
.top { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }
.eb { color: var(--yel); font-weight: 700; letter-spacing: 0.12em; font-size: 14px; text-transform: uppercase; margin: 0; }
h1 { margin: 6px 0 4px; font-size: 34px; line-height: 1.2; }
header a { color: #BFD8D5; text-decoration: none; font-size: 16px; } header a:hover { color: #fff; }
.meta { margin: 8px 0 0; color: #BFD8D5; font-size: 16px; } .meta a { color: var(--yel); font-weight: 700; }
header { padding-bottom: 26px; }
main { padding: 24px 20px 120px; }
.info { color: var(--muted); margin: 0 0 18px; }
.diem { display: none; background: var(--navy); color: #fff; border-radius: 20px; padding: 22px 26px; margin-bottom: 22px; align-items: center; gap: 22px; flex-wrap: wrap; }
.diem.hien { display: flex; }
.diem .so { font-size: 52px; font-weight: 800; color: var(--yel); line-height: 1; }
.diem .chu { flex: 1; min-width: 200px; } .diem .chu b { font-size: 22px; }
.q { background: var(--card); border-radius: 20px; padding: 22px 24px; margin-bottom: 16px; box-shadow: 0 4px 16px rgba(11, 60, 73, 0.06); border: 3px solid transparent; }
.q.dung { border-color: var(--ok); } .q.sai { border-color: var(--bad); }
.qh { display: flex; gap: 14px; align-items: flex-start; }
.qn { flex: 0 0 auto; background: var(--mint); color: var(--navy); font-weight: 800; border-radius: 12px; padding: 2px 12px; font-size: 16px; margin-top: 2px; }
.q.dung .qn { background: var(--ok); color: #fff; } .q.sai .qn { background: var(--bad); color: #fff; }
.qt { margin: 0; font-weight: 600; } .qt code, .giai code { font-family: 'Roboto Mono', monospace; color: var(--teal); font-weight: 700; font-size: 0.95em; }
.go { margin: 10px 0 0; color: var(--muted); font-size: 15px; } .go b { font-family: 'Roboto Mono', monospace; color: var(--navy); }
pre { background: #0F2A33; color: #E8F1EF; border-radius: 14px; padding: 16px 20px; margin: 14px 0 0; overflow-x: auto; font-family: 'Roboto Mono', monospace; font-size: 16px; line-height: 1.6; white-space: normal; }
pre .s { color: #FFC83D; } pre .f { color: #7FDCD0; } pre .c { color: #93A7AC; } pre .b { color: #FF9B7A; } pre .k { color: #F7A8C4; font-weight: 700; }
.opts { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 16px; }
@media (max-width: 640px) { .opts { grid-template-columns: 1fr; } h1 { font-size: 26px; } }
.opt { display: flex; gap: 12px; align-items: flex-start; text-align: left; background: var(--mint); border: 3px solid transparent; border-radius: 14px; padding: 10px 14px; font: inherit; color: var(--ink); cursor: pointer; }
.opt:hover { border-color: #B8C7CB; }
.opt .l { flex: 0 0 30px; height: 30px; border-radius: 50%; background: #fff; color: var(--navy); font-weight: 800; display: flex; align-items: center; justify-content: center; font-size: 15px; }
.opt .v { padding-top: 2px; } .opt .v.m { font-family: 'Roboto Mono', monospace; font-size: 16px; padding-top: 3px; }
.opt.chon { border-color: var(--navy); background: #fff; } .opt.chon .l { background: var(--navy); color: #fff; }
.nop .opt { cursor: default; } .nop .opt:hover { border-color: transparent; }
.nop .opt.chon { border-color: var(--bad); background: var(--badbg); } .nop .opt.chon .l { background: var(--bad); }
.nop .opt.dap { border-color: var(--ok); background: var(--okbg); } .nop .opt.dap .l { background: var(--ok); color: #fff; }
.giai { display: none; margin: 14px 0 0; background: #FFF6DC; border-radius: 12px; padding: 12px 16px; font-size: 16px; }
.nop .giai { display: block; }
.bar { position: fixed; left: 0; right: 0; bottom: 0; background: #fff; box-shadow: 0 -6px 20px rgba(11, 60, 73, 0.1); padding: 12px 20px; }
.bar .wrap { display: flex; align-items: center; gap: 16px; }
.prog { flex: 1; } .prog p { margin: 0 0 6px; font-size: 15px; color: var(--muted); }
.track { height: 10px; background: var(--mint); border-radius: 99px; overflow: hidden; } .fill { height: 100%; width: 0; background: var(--teal); border-radius: 99px; transition: width 0.2s; }
.btn { border: 0; font: inherit; font-weight: 700; border-radius: 14px; padding: 12px 22px; cursor: pointer; }
.btn.chinh { background: var(--yel); color: var(--navy); } .btn.phu { background: var(--mint); color: var(--navy); }
.btn:disabled { opacity: 0.5; cursor: default; }
.loc { display: none; } .nop-all .loc { display: inline-block; }
.chi-sai .q.dung { display: none; }
</style></head>
<body>
<header><div class="wrap">
<div class="top"><div><p class="eb">Trắc nghiệm · Buổi __BUOI__</p><h1>__H1__</h1></div><a href="../">← Về slide buổi __BUOI__</a></div>
<p class="meta">__META__</p>
</div></header>
<main><div class="wrap" id="khung">
<p class="info" id="info"></p>
<div class="diem" id="diem"><div class="so" id="so"></div><div class="chu" id="chu"></div>
<button class="btn phu loc" id="loc">Chỉ xem câu sai</button></div>
<div id="ds"></div>
</div></main>
<div class="bar"><div class="wrap"><div class="prog"><p id="dem"></p><div class="track"><div class="fill" id="fill"></div></div></div>
<button class="btn phu" id="lai">Làm lại</button><button class="btn chinh" id="nop">Nộp bài</button></div></div>
<script>
const DATA = __DATA__;
const de = Object.keys(DATA)[0];
const $ = (id) => document.getElementById(id);
const luu = (k) => "tn-b__BUOI__-" + k;
function tai(k) { try { return JSON.parse(localStorage.getItem(luu(k))) || { chon: {}, nop: false }; } catch (e) { return { chon: {}, nop: false }; } }
function ghi(k, s) { try { localStorage.setItem(luu(k), JSON.stringify(s)); } catch (e) {} }
let tt = tai(de);

function ve() {
  const d = DATA[de];
  $("info").textContent = d.mo_ta + " Chọn một đáp án cho mỗi câu rồi bấm Nộp bài.";
  $("ds").innerHTML = d.cau.map((q, i) => `
<div class="q" id="q${i}"><div class="qh"><span class="qn">${i + 1}</span><div style="flex:1">
<p class="qt">${q.hoi}</p>${q.go ? `<p class="go">Dữ liệu gõ vào: <b>${q.go}</b></p>` : ""}${q.code ? `<pre>${q.code}</pre>` : ""}
<div class="opts">${q.chon.map((c, j) => `<button class="opt" data-i="${i}" data-j="${j}"><span class="l">${"ABCD"[j]}</span><span class="v ${q.mono[j] ? "m" : ""}">${c}</span></button>`).join("")}</div>
<div class="giai">Đáp án <b>${"ABCD"[q.dung]}</b>. ${q.giai}</div></div></div></div>`).join("");
  document.querySelectorAll(".opt").forEach((b) => b.onclick = () => {
    if (tt.nop) return;
    tt.chon[b.dataset.i] = +b.dataset.j; ghi(de, tt); capNhat();
  });
  $("khung").classList.remove("chi-sai"); $("loc").textContent = "Chỉ xem câu sai";
  capNhat();
}

function capNhat() {
  const d = DATA[de], n = d.cau.length, lam = Object.keys(tt.chon).length;
  d.cau.forEach((q, i) => {
    const el = $("q" + i);
    el.classList.toggle("nop", tt.nop);
    el.classList.toggle("dung", tt.nop && tt.chon[i] === q.dung);
    el.classList.toggle("sai", tt.nop && tt.chon[i] !== q.dung);
    el.querySelectorAll(".opt").forEach((b) => {
      const j = +b.dataset.j;
      b.classList.toggle("chon", tt.chon[i] === j);
      b.classList.toggle("dap", tt.nop && j === q.dung);
    });
  });
  $("dem").textContent = tt.nop ? `Đã nộp · đúng ${diemSo()}/${n} câu` : `Đã làm ${lam}/${n} câu`;
  $("fill").style.width = (100 * lam / n) + "%";
  $("nop").disabled = tt.nop;
  $("khung").classList.toggle("nop-all", tt.nop);
  const dg = $("diem");
  dg.classList.toggle("hien", tt.nop);
  if (tt.nop) {
    const s = diemSo(), thang = Math.round(100 * s / n) / 10;
    $("so").textContent = `${s}/${n}`;
    $("chu").innerHTML = `<b>${thang.toString().replace(".", ",")} điểm</b><br>${s === n ? "Tuyệt vời, đúng hết!" : "Xem lại các câu viền đỏ: đáp án đúng tô xanh, có giải thích bên dưới."}`;
  }
}

function diemSo() { return DATA[de].cau.filter((q, i) => tt.chon[i] === q.dung).length; }

$("nop").onclick = () => {
  const n = DATA[de].cau.length, lam = Object.keys(tt.chon).length;
  if (lam < n && !confirm(`Còn ${n - lam} câu chưa làm. Vẫn nộp bài?`)) return;
  tt.nop = true; ghi(de, tt); capNhat(); window.scrollTo({ top: 0, behavior: "smooth" });
};
$("lai").onclick = () => {
  if (Object.keys(tt.chon).length && !tt.nop && !confirm("Xóa hết các lựa chọn và làm lại?")) return;
  tt = { chon: {}, nop: false }; ghi(de, tt); ve(); window.scrollTo({ top: 0 });
};
$("loc").onclick = () => {
  const k = $("khung").classList.toggle("chi-sai");
  $("loc").textContent = k ? "Xem tất cả" : "Chỉ xem câu sai";
};
ve();
</script>
</body></html>
"""
