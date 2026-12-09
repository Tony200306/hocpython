"""Sinh bộ slide web buổi 1 (định dạng Slides của Claude: project/deck.json, deck.css, slides/*.html).

Chạy: python3 make_buoi1_web.py <thư mục ra>
Mọi đoạn code và phép tính hiện trên slide được chạy lại ở đây; sai một chỗ là dừng, không ghi file.
"""
import builtins
import contextlib
import html
import io
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(sys.argv[1])
MONO_FONT = "'Roboto Mono','Courier New',monospace"

# ---------- Code trên slide và kết quả ghi trên slide ----------
P = {
    "dauTien": ('print("Xin chào")\nprint("Mình là", "An")', [], "Xin chào\nMình là An"),
    "bien": ('ten = "An"\ntuoi = 12\ndiem = 8.5\nprint(ten, tuoi, diem)', [], "An 12 8.5"),
    "quenInt": ('a = input("a = ")\nb = input("b = ")\nprint(a + b)', ["5", "3"], "a = 5\nb = 3\n53"),
    "coInt": ('a = int(input("a = "))\nb = int(input("b = "))\nprint(a + b)', ["5", "3"], "a = 5\nb = 3\n8"),
    "fstring": ('a = 7\nb = 3\nprint(f"Tổng: {a + b}")\nprint(f"{a} x {b} = {a * b}")', [], "Tổng: 10\n7 x 3 = 21"),
    "soSanh": ("d = 7\nprint(d > 5)          # True\nprint(d == 3)         # False\nprint(0 <= d <= 9)    # True\nprint((d == 7) + 1)   # 2",
               [], "True\nFalse\nTrue\n2"),
}
DOAN = [('"5" + "3"', "53", "nối hai chuỗi"), ("5 + 3", "8", "cộng hai số"), ('"5" * 3', "555", "lặp chuỗi 3 lần"),
        ('int("5") + 3', "8", "đổi chuỗi thành số rồi cộng")]
PHEP = [("+", "cộng", "17 + 5", "22"), ("-", "trừ", "17 - 5", "12"), ("*", "nhân", "17 * 5", "85"), ("/", "chia", "17 / 5", "3.4"),
        ("//", "chia lấy nguyên", "17 // 5", "3"), ("%", "chia lấy dư", "17 % 5", "2"), ("**", "lũy thừa", "2 ** 10", "1024")]
HANG = [("Đơn vị", "n % 10", 3), ("Chục", "n // 10 % 10", 2), ("Trăm", "n // 100 % 10", 1), ("Nghìn", "n // 1000 % 10", 0)]
LOI = [("Quên int()", '"5" + "3"', "53", 'int("5") + int("3")', "8"), ("Nhầm / với //", "4725 / 10", "472.5", "4725 // 10", "472"),
       ("Sai thứ tự // và %", "4725 % 10 // 10", "0", "4725 // 10 % 10", "2")]


def kiem_tra():
    loi = []
    for ten, (code, inputs, mong) in P.items():
        feed, buf = iter(inputs), io.StringIO()

        def go(prompt=""):
            v = next(feed)
            buf.write(f"{prompt}{v}\n")
            return v

        builtins.input = go
        with contextlib.redirect_stdout(buf):
            exec(code, {})
        if buf.getvalue().rstrip("\n") != mong:
            loi.append(f"{ten}: chạy ra {buf.getvalue()!r}")
        for dong, thuc in zip([l for l in code.split("\n") if l.startswith("print")], mong.split("\n")):
            m = re.search(r"#\s*(.+)$", dong)
            if m and m.group(1).strip() != thuc:
                loi.append(f"chú thích sai: {dong}")
    bt = [(e, r) for e, r, _ in DOAN] + [(e, r) for _, _, e, r in PHEP] + \
         [(e.replace("n", "4725"), "4725"[i]) for _, e, i in HANG] + [(s, rs) for _, s, rs, _, _ in LOI] + [(d, rd) for _, _, _, d, rd in LOI] + \
         [("4725 % 10", "5"), ("4725 // 10", "472"), ("5 * 3 + 2", "17"), ("17 // 5", "3"), ("17 % 5", "2"),
          ("3725 // 3600", "1"), ("3725 % 3600 // 60", "2"), ("3725 % 60", "5"), ("2 + 0 + 2 + 6", "10"), ("2 * (5 + 3)", "16"), ("5 * 3", "15"),
          ("472 % 10 * 100 + 472 // 10 % 10 * 10 + 472 // 100", "274"), ("120 % 10 * 100 + 120 // 10 % 10 * 10 + 120 // 100", "21")]
    for e, r in bt:
        if str(eval(e)) != r:
            loi.append(f"{e} = {eval(e)!r}, slide ghi {r!r}")
    if loi:
        sys.exit("\n".join(loi))
    return len(P), len(bt)


# ---------- HTML ----------
def esc(t):
    return html.escape(t, quote=False)


def md(t):
    """'**đậm**' -> <b>, '`code`' -> chữ đậm màu teal (trong một dòng không đổi được font)."""
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`([^`]+)`", r'<span class="hl">\1</span>', t)


def hl(line):
    out, last = [], 0
    for m in re.finditer(r'(#.*$)|(f?"[^"]*")|\b(print|input|int|float|str|type)\b|\b(True|False)\b', line):
        out.append(esc(line[last:m.start()]))
        cls = "c" if m.group(1) else "s" if m.group(2) else "f" if m.group(3) else "b"
        out.append(f'<span class="{cls}">{esc(m.group(0))}</span>')
        last = m.end()
    out.append(esc(line[last:]))
    return "".join(out).replace(" ", "&#160;")


def code(src, cls=""):
    lines = "<br>".join(hl(l) for l in src.split("\n"))
    return (f'<div class="code {cls}"><div class="dots"><div class="dot r"></div><div class="dot y"></div><div class="dot g"></div></div>'
            f'<p class="src">{lines}</p></div>')


def screen(out, cls="", nhan="MÀN HÌNH"):
    return f'<div class="screen {cls}"><p class="lbl">{nhan}</p><p class="out">{"<br>".join(esc(l).replace(" ", "&#160;") for l in out.split(chr(10)))}</p></div>'


def ic(name, cls=""):
    return f'<div class="ic {cls}"><x-icon name="{name}"></x-icon></div>'


def num(n, cls=""):
    return f'<div class="num {cls}"><p class="numt">{n}</p></div>'


def digits(s, kinds, cls=""):
    return '<div class="digits">' + "".join(f'<div class="dg {k} {cls}"><p class="dgt">{c}</p></div>' for c, k in zip(s, kinds)) + "</div>"


ARROW = '<x-shape kind="arrow-right" class="arr"></x-shape>'
FOOT = '<div class="foot"><p class="ft">Buổi 1 · Làm quen Python</p><div class="pg"></div></div>'


def content(sid, title, body, notes, cls=""):
    return f'<section id="{sid}" class="content {cls}">\n<h2 class="in">{md(title)}</h2>\n{body}\n{FOOT}\n<aside>{esc(notes)}</aside>\n</section>\n'


def divider(sid, n, title, sub, notes):
    return (f'<section id="{sid}" class="dark divider" data-transition="fade">\n<div class="bignum in"><p class="bignumt">{n}</p></div>\n'
            f'<div class="col"><h1 class="in d1">{title}</h1><p class="dsub in d2">{esc(sub)}</p></div>\n<aside>{esc(notes)}</aside>\n</section>\n')


S = {}  # id -> html, theo thứ tự trình chiếu

S["cover"] = f'''<section id="cover" class="dark cover" data-transition="fade">
<div class="col cover-text">
<p class="eyebrow in">PYTHON 10 BUỔI · BUỔI 1 / 10</p>
<h1 class="in d1">Làm quen Python</h1>
<p class="cover-sub in d2">Biến, toán tử và tách chữ số</p>
<p class="cover-meta in d3">120 phút · Học đến đâu, làm bài đến đó</p>
</div>
<div class="logo in d2"><x-icon name="Code"></x-icon></div>
<aside>Chào lớp, giới thiệu khóa học 10 buổi. Hôm nay là buổi làm quen: chạy chương trình đầu tiên, học biến, kiểu dữ liệu, phép toán và kỹ thuật tách chữ số bằng % và //.</aside>
</section>
'''

goals = [("Play", "Hiểu Python chạy thế nào, tự chạy chương trình đầu tiên"), ("Database", "Dùng biến, `print` và `input` để nhập, in dữ liệu"),
         ("Tool", "Hiểu vì sao phải viết `int(input())`"), ("Search", "Dùng `%` và `//` để tách từng chữ số của một số")]
lich = [("0–25", "Tìm hiểu Python", "teal"), ("25–60", "Biến, nhập xuất · bài 1–3", "dark"), ("60–70", "Nghỉ giải lao", "grey"),
        ("70–110", "Phép toán · bài 4–8", "yellow"), ("110–120", "Tổng kết, giao bài", "coral")]
S["muc-tieu"] = content("muc-tieu", "Hôm nay các em sẽ làm được", f'''<div class="row grow top">
<div class="col goals">{"".join(f'<div class="goal in d{i + 1}">{ic(n)}<p class="lead">{md(t)}</p></div>' for i, (n, t) in enumerate(goals))}</div>
<div class="card sched in d2"><h3>Lịch buổi học (phút)</h3>{"".join(f'<div class="sline"><div class="sdot {c}"></div><p class="stime">{t}</p><p class="sact">{a}</p></div>' for t, a, c in lich)}</div>
</div>''', "Đọc nhanh 4 mục tiêu. Giới thiệu nhịp buổi học: học đến đâu làm bài đến đó, mỗi phần lý thuyết ngắn có câu hỏi kiểm tra và bài luyện tập ngay sau. Học sinh gõ theo giáo viên, không chỉ nhìn.")

viec = [("Search", "Đếm chữ số", ["", "pick", "", ""], "n = 4725, d = 7 → xuất hiện **1 lần**"),
        ("Wrench", "Xóa chữ số", ["", "drop", "", ""], "Xóa chữ số 7 khỏi 4725 → **425**")]
S["dich-den"] = content("dich-den", "Đích đến: chương trình cuối khóa", f'''<p class="lead in d1">Cuối khóa, các em tự viết chương trình nhận số n, chữ số d và làm hai việc:</p>
<div class="row">{"".join(f'<div class="card white grow in d{i + 2}"><div class="hrow">{ic(n, "s80")}<h3>{h}</h3></div>{digits("4725", k)}<p class="lead">{md(r)}</p></div>' for i, (n, h, k, r) in enumerate(viec))}</div>
<div class="callout in d4">{ic("Lightbulb", "s80 yellow")}<p class="lead light">Hôm nay học hai viên gạch đầu tiên: <b>nhập n, d từ bàn phím</b> và <b>lấy ra từng chữ số của n</b>.</p></div>''',
                        "Cho học sinh thấy đích đến để có động lực. Hỏi: 4725 có mấy chữ số 7? Xóa chữ số 7 thì còn số nào? Cả hai việc đều cần đi qua từng chữ số: hôm nay học cách lấy từng chữ số.", "tight")

S["p-khoi-dong"] = divider("p-khoi-dong", 1, "Tìm hiểu Python", "Phút 0–25 · Python là gì, chạy thế nào, mạnh yếu ra sao",
                           "Kiểm tra máy: Python và Thonny (hoặc VS Code) đã cài xong. Ai chưa cài thì ngồi cùng bạn.")

# ---------- Python là gì ----------
luong = [("FileCode", "Em viết lệnh", "gọi là code, lưu trong file .py"), ("Cpu", "Python đọc", "từng dòng, từ trên xuống dưới"),
         ("Play", "Máy tính làm theo", "và in kết quả ra màn hình")]
su_that = [("1991", "năm Python ra đời"), ("Guido van Rossum", "người tạo ra, lập trình viên người Hà Lan"), ("Miễn phí", "ai cũng tải và dùng được")]
S["python-la-gi"] = content("python-la-gi", "Python là gì?", f'''<p class="lead in d1">{md("Python là một **ngôn ngữ lập trình**: cách viết lệnh để máy tính hiểu và làm theo. Máy không hiểu tiếng Việt, nên ta nói với máy bằng Python.")}</p>
<div class="row center">{ARROW.join(f'<div class="card white grow flow in d{i + 2}"><div class="hrow">{ic(n, "s64")}<h3 class="h3s">{h}</h3></div><p class="lead">{s}</p></div>' for i, (n, h, s) in enumerate(luong))}</div>
<div class="row grow">{"".join(f'<div class="fact grow in d{i + 3}"><p class="factv">{v}</p><p class="lead soft">{s}</p></div>' for i, (v, s) in enumerate(su_that))}</div>''',
                            "Hỏi lớp: máy tính có hiểu tiếng Việt không? Vì sao cần một ngôn ngữ riêng? "
                            "Chuyện vui: tên Python lấy từ chương trình hài Monty Python's Flying Circus mà tác giả thích xem, không phải từ con trăn.", "tight")

dung = [("Brain", "Trí tuệ nhân tạo", "Dạy máy nhận ra hình ảnh, hiểu chữ viết"), ("ChartBar", "Phân tích dữ liệu", "Vẽ biểu đồ, tìm quy luật trong bảng số liệu"),
        ("Globe", "Trang web", "Phần chạy phía sau của nhiều trang web, như Instagram"), ("GameController", "Trò chơi", "Làm game 2D với thư viện pygame"),
        ("Robot", "Tự động hóa", "Để máy làm thay việc lặp lại: đổi tên trăm file, gửi tin nhắn"), ("Flask", "Khoa học", "Tính toán và mô phỏng trong nghiên cứu")]
S["python-lam-gi"] = content("python-lam-gi", "Python dùng để làm gì?", '<div class="grid3 grow">' + "".join(
    f'<div class="card use in d{i % 3 + 1}"><div class="hrow">{ic(n, "s80")}<h3 class="h3s">{h}</h3></div><p class="lead">{s}</p></div>'
    for i, (n, h, s) in enumerate(dung)) + "</div>",
    "Hỏi lớp: các em muốn làm gì với lập trình? Khóa này học phần nền tảng: biến, phép toán, rẽ nhánh, vòng lặp, hàm. Lĩnh vực nào ở trên cũng bắt đầu từ đây.")

JAVA = 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Xin chào");\n    }\n}'
ly_do = [("TextAa", "Dễ đọc", "Lệnh gần với tiếng Anh: print là in"), ("Lightning", "Viết ngắn", "Làm cùng một việc với ít dòng hơn"),
         ("Users", "Dùng lâu dài", "Từ bài tập ở trường đến công việc thật")]
S["vi-sao-python"] = content("vi-sao-python", "Vì sao bắt đầu bằng Python?", f'''<div class="row">
<div class="col grow in d1"><p class="lead"><b>Java</b>: in một dòng chữ cần 5 dòng code</p>{code(JAVA)}</div>
<div class="col w600 in d2"><p class="lead"><b>Python</b>: chỉ cần 1 dòng</p>{code('print("Xin chào")', "xl")}{screen("Xin chào", "", "CẢ HAI ĐỀU IN RA")}</div>
</div>
<div class="row grow">{"".join(f'<div class="card grow in d{i + 3}"><div class="hrow">{ic(n, "s64")}<h3 class="h3s">{h}</h3></div><p class="lead">{s}</p></div>' for i, (n, h, s) in enumerate(ly_do))}</div>''',
                             "Không cần học sinh hiểu đoạn Java, chỉ để thấy Python ngắn và dễ đọc hơn. Ngay sau đây cả lớp tự gõ dòng print đầu tiên.", "tight")

# ---------- Tìm hiểu sâu hơn về Python ----------
import dis
import subprocess as _sp
import tempfile as _tf

HERE = Path(__file__).parent


def chay_file(src):
    """Chạy src như một file .py thật; trả về (stdout, dòng lỗi cuối của stderr)."""
    with _tf.TemporaryDirectory() as d:
        f = Path(d) / "bai.py"
        f.write_text(src)
        r = _sp.run([sys.executable, str(f)], capture_output=True, text=True)
    loi = [l for l in r.stderr.strip().split("\n") if l][-1] if r.stderr.strip() else ""
    return r.stdout.rstrip("\n"), loi


def chip(t, cls=""):
    return f'<p class="chip {cls}">{t}</p>'


SARR = '<div class="arr s"></div>' if False else ARROW.replace('class="arr"', 'class="arr s"')

loai = [("Books", "Biên dịch", "compile", "Như dịch cả cuốn sách sang tiếng Việt rồi mới đọc.",
         [("Code", ""), ("Trình biên dịch", "dark"), ("File chạy .exe", "hot")],
         "Chạy rất nhanh: máy đọc thẳng mã máy", "Sửa một chữ cũng phải dịch lại cả chương trình", "C, C++, Go, Rust"),
        ("Chats", "Thông dịch", "interpret", "Như phiên dịch viên dịch từng câu ngay khi đang nói.",
         [("Code", ""), ("Trình thông dịch đọc từng dòng", "dark"), ("Chạy ngay", "hot")],
         "Viết xong chạy ngay, dễ thử và sửa", "Chạy chậm hơn vì vừa đọc vừa làm", "Python, JavaScript, Ruby")]
S["hai-loai"] = content("hai-loai", "Hai cách máy tính chạy code", '<div class="row grow">' + "".join(
    f'''<div class="card grow in d{i + 1}"><div class="hrow">{ic(n, "s80")}<div class="col tight"><h3>{h}</h3><p class="small">({en})</p></div></div>
<p class="lead"><i>{vd}</i></p>
<div class="pipe">{SARR.join(chip(c, k) for c, k in buoc_)}</div>
<div class="hrow">{ic("Check", "s48 green")}<p class="lead">{tot}</p></div>
<div class="hrow">{ic("Warning", "s48 coral")}<p class="lead">{xau}</p></div>
<p class="lead"><b>Ví dụ:</b> {ngon_ngu}</p></div>'''
    for i, (n, h, en, vd, buoc_, tot, xau, ngon_ngu) in enumerate(loai)) + "</div>",
    "Máy tính chỉ hiểu mã máy (dãy số 0 và 1). Mọi ngôn ngữ đều phải được dịch sang mã máy, chỉ khác nhau ở chỗ dịch lúc nào. "
    "Hỏi lớp: theo các em, Python thuộc loại nào? Để học sinh đoán rồi sang slide sau.", "tight")

BC_SRC = "a = 5\nb = 3\nprint(a + b)"
_bc = {}
for ins in dis.get_instructions(compile(BC_SRC, "bai1.py", "exec")):
    if ins.opname in ("RESUME", "RETURN_VALUE") or (ins.opname == "LOAD_CONST" and ins.argval is None):
        continue
    arg = ins.argrepr or ("" if ins.arg is None or ins.opname in ("PUSH_NULL", "POP_TOP") else str(ins.argval))
    _bc.setdefault(ins.positions.lineno, []).append(f"{ins.opname} {arg}".strip())
assert sorted(_bc) == [1, 2, 3] and any("BINARY_OP" in o for o in _bc[3])
PY_VER = f"{sys.version_info.major}.{sys.version_info.minor}"
chay_buoc = [("bai1.py", "code em viết", ""), ("Bytecode", "Python tự dịch cả file sang lệnh đơn giản", "dark"),
             ("Máy ảo Python", "chạy từng lệnh bytecode", "dark"), ("Kết quả", "hiện ra màn hình", "hot")]
S["python-chay"] = content("python-chay", "Python chạy code thế nào?", f'''<div class="row center">{ARROW.join(
    f'<div class="pstep {k} grow in d{i + 1}"><p class="lead"><b>{h}</b></p><p class="small">{s}</p></div>' for i, (h, s, k) in enumerate(chay_buoc))}</div>
<div class="col rows in d3">{"".join(f'<div class="bcrow"><p class="mono-m bcsrc">{hl(l)}</p><div class="arr s"></div><div class="ops">{"".join(f"<p class=\"opc\">{esc(o)}</p>" for o in _bc[j + 1])}</div></div>' for j, l in enumerate(BC_SRC.split(chr(10))))}</div>
<p class="lead in d4">{md(f"Không cần bước dịch riêng, gõ `python bai1.py` là chạy, nên Python thường được gọi là **ngôn ngữ thông dịch**. Bytecode ở trên là thật (Python {PY_VER}, xem bằng `import dis`).")}</p>''',
    "Python thật ra làm cả hai: dịch cả file sang bytecode (một dạng lệnh đơn giản, file .pyc trong thư mục __pycache__), rồi máy ảo Python chạy từng lệnh bytecode. "
    "Java cũng làm tương tự với máy ảo JVM, nhưng bước dịch phải làm riêng bằng lệnh javac. Không cần học sinh nhớ tên các lệnh bytecode, chỉ cần thấy một dòng code thành nhiều lệnh nhỏ.", "tight")

LOI_CHAY = 'print("Dòng 1")\nprint("Dòng 2")\nprint(x)\nprint("Dòng 4")'
LOI_CU_PHAP = 'print("Dòng 1")\nprint("Dòng 2")\nprint("Dòng 3"\nprint("Dòng 4")'
o1, e1 = chay_file(LOI_CHAY)
o2, e2 = chay_file(LOI_CU_PHAP)
assert o1 == "Dòng 1\nDòng 2" and e1.startswith("NameError") and o2 == "" and e2.startswith("SyntaxError"), (o1, e1, o2, e2)
hai_loi = [("Lỗi khi chạy: dòng 3 dùng x chưa có", LOI_CHAY, o1, e1, "Dòng 1, 2 **đã chạy**, tới dòng 3 mới dừng."),
           ("Lỗi cú pháp: dòng 3 thiếu dấu )", LOI_CU_PHAP, o2, e2, "**Không dòng nào chạy**: Python dịch cả file trước.")]
S["chay-tung-dong"] = content("chay-tung-dong", "Thấy tận mắt: dịch trước, chạy từng dòng", '<div class="row grow">' + "".join(
    f'''<div class="col grow in d{i + 1}"><p class="lead"><b>{esc(h)}</b></p>{code(c)}
<div class="screen"><p class="lbl">MÀN HÌNH</p><p class="out">{"<br>".join(esc(l).replace(" ", "&#160;") for l in o.split(chr(10)) if l)}{"<br>" if o else ""}<span class="err">{esc(e)}</span></p></div>
<p class="lead">{md(g)}</p></div>'''
    for i, (h, c, o, e, g) in enumerate(hai_loi)) + "</div>",
    "Gõ đúng hai chương trình này cho học sinh xem. Đây là bằng chứng Python dịch cả file trước (bên phải) rồi mới chạy từng dòng (bên trái). "
    "Mẹo: gõ python trong cửa sổ lệnh để vào chế độ >>>, gõ 2 + 3 rồi Enter là thấy 5 ngay: đó là thông dịch.", "tight")

TD = json.loads((HERE / "toc_do.json").read_text())
G = TD["giay"]
tmax = max(G.values())
assert TD["tong"] == sum(i % 7 for i in range(TD["N"]))
nhan_td = {"C": "C", "JavaScript": "JavaScript", "NumPy": "Python + NumPy", "Python": "Python thuần"}
LOOP = f"tong = 0\nfor i in range({TD['N']:_}):\n    tong += i % 7\nprint(tong)"
S["toc-do"] = content("toc-do", "Python nhanh hay chậm?", f'''<p class="lead in d1">{md(f"Cùng một việc: cộng `i % 7` với i từ 0 đến 9 999 999 (10 triệu lần). Thời gian càng ngắn càng nhanh.")}</p>
<div class="row grow center">
<div class="col w600 in d2">{code(LOOP)}<p class="small">Bản Python thuần. Ba bản kia làm đúng việc này, cùng ra {TD["tong"]:,}.</p></div>
<div class="col grow bars">{"".join(
    f'<div class="bar-row in d{i + 2}"><p class="lead bar-lbl"><b>{nhan_td[k]}</b></p><div class="bar-track"><div class="bar {"py" if k == "Python" else "np" if k == "NumPy" else ""}" style="width:{max(0.8, 72 * G[k] / tmax):.1f}%"></div>'
    f'<p class="bar-val">{G[k] * 1000:.0f} ms</p></div><p class="small bar-x">{"chuẩn so sánh" if k == "Python" else f"nhanh hơn {G['Python'] / G[k]:.0f} lần"}</p></div>'
    for i, k in enumerate(sorted(G, key=G.get)))}</div>
</div>
<div class="callout in d5">{ic("Lightning", "s80 yellow")}<p class="lead light">{md(f"Vòng lặp Python thuần chậm hơn C khoảng **{G['Python'] / G['C']:.0f} lần**. Bù lại, viết nhanh hơn nhiều, và phần cần nhanh có thể giao cho thư viện viết bằng C như NumPy.")}</p></div>''',
    f"Số đo thật trên máy giáo viên ({TD['may']}); mỗi cách lấy lần nhanh nhất trong nhiều lần chạy. Máy khác sẽ ra số khác nhưng thứ tự gần như giữ nguyên. "
    "Vì sao C nhanh: được dịch sẵn ra mã máy. JavaScript nhanh nhờ JIT (dịch sang mã máy ngay lúc chạy). Python thuần chậm vì máy ảo phải xử lý từng lệnh bytecode, mỗi con số lại là một đối tượng.", "tight")

NGON = ["Python", "C / C++", "Java", "JavaScript"]
BANG = [("Cách chạy", ["Dịch sang bytecode, máy ảo chạy", "Biên dịch ra mã máy", "Biên dịch ra bytecode, chạy trên JVM", "Thông dịch + JIT"]),
        ("Khai báo kiểu", ["Không cần", "Bắt buộc", "Bắt buộc", "Không cần"]),
        ("Tốc độ chạy", [1, 5, 4, 4]),
        ("Dễ học", [5, 2, 3, 4]),
        ("In “Xin chào”", ["1 dòng", "4–5 dòng", "5 dòng", "1 dòng"]),
        ("Dùng nhiều cho", ["AI, dữ liệu, tự động hóa", "Hệ điều hành, game, thiết bị", "Phần mềm doanh nghiệp, Android", "Trang web"])]


def o_bang(v):
    if isinstance(v, int):
        return '<div class="lv">' + "".join(f'<span class="lvd {"on" if j < v else ""}"></span>' for j in range(5)) + "</div>"
    return f'<p class="tcell">{esc(v)}</p>'


S["so-sanh-nn"] = content("so-sanh-nn", "So sánh Python với các ngôn ngữ khác", f'''<div class="tbl in d1">
<div class="th"></div>{"".join(f'<div class="th {"pyc" if j == 0 else ""}"><p class="tht">{n}</p></div>' for j, n in enumerate(NGON))}
{"".join(f'<div class="td lbl-c {"alt" if r % 2 else ""}"><p class="tcell"><b>{h}</b></p></div>' + "".join(f'<div class="td {"alt" if r % 2 else ""} {"pyc" if j == 0 else ""}">{o_bang(v)}</div>' for j, v in enumerate(vs)) for r, (h, vs) in enumerate(BANG))}
</div>
<p class="small in d2">{md("Tốc độ tính theo vòng lặp thuần ở slide trước; dễ học là đánh giá cho người mới bắt đầu. **JIT**: dịch sang mã máy ngay trong lúc chạy.")}</p>''',
    "Không có ngôn ngữ nào tốt nhất cho mọi việc. Python đổi tốc độ chạy lấy tốc độ viết: người viết nhanh hơn, máy chạy chậm hơn. "
    "Khai báo kiểu: trong C, Java phải viết int a = 5; trong Python chỉ cần a = 5.", "tight")

assert sys.getsizeof(5) == 28
try:
    eval('"5" + 3')
    raise SystemExit("\"5\" + 3 phải lỗi")
except TypeError as ex:
    LOI_KIEU = f"TypeError: {ex}"
manh = [("Dễ đọc, dễ học", "Lệnh gần với tiếng Anh, ít ký hiệu rườm rà"), ("Viết ngắn, làm nhanh", "Cùng một việc, ít dòng hơn C hay Java"),
        ("Thư viện khổng lồ", "Hàng trăm nghìn gói có sẵn để dùng ngay"), ("Chạy ở mọi nơi", "Windows, macOS, Linux, cả Raspberry Pi")]
yeu = [("Chạy chậm hơn C", f"Vòng lặp thuần chậm khoảng {G['Python'] / G['C']:.0f} lần"),
       ("Tốn bộ nhớ hơn", f"Số 5 chiếm {sys.getsizeof(5)} byte, trong C chỉ 4 byte"),
       ("Lỗi kiểu lộ ra khi chạy", '`"5" + 3` chạy tới mới báo lỗi TypeError'),
       ("Ít dùng cho app điện thoại", "App Android, iPhone thường dùng ngôn ngữ khác")]
S["manh-yeu"] = content("manh-yeu", "Điểm mạnh và điểm yếu của Python", '<div class="row grow">' + "".join(
    f'''<div class="card grow {cls} in d{i + 1}"><div class="hrow">{ic(n, "s64 " + mau)}<h3 class="{mau}-t">{tieu}</h3></div>
{"".join(f'<div class="col tight my"><p class="lead"><b>{h}</b></p><p class="lead">{md(s)}</p></div>' for h, s in ds)}</div>'''
    for i, (n, mau, tieu, ds, cls) in enumerate([("Check", "green", "Điểm mạnh", manh, "good2"), ("Warning", "coral", "Điểm yếu", yeu, "bad2")])) + "</div>",
    f"Thông báo lỗi đầy đủ của \"5\" + 3: {LOI_KIEU}. Số 28 byte đo bằng sys.getsizeof(5) trên máy 64 bit. "
    "Chốt: điểm yếu lớn nhất là tốc độ, nhưng slide sau sẽ thấy vì sao AI vẫn chọn Python.", "tight")

NP_SRC = "import numpy as np\ndiem = np.array([7, 8, 10])\nprint(diem * 10)"
NP_OUT = _sp.check_output([str(HERE / ".venv" / "bin" / "python"), "-c", NP_SRC], text=True).strip()
assert NP_OUT == "[ 70  80 100]", NP_OUT
tang = [("top", "Code Python của em", "vài dòng, dễ đọc"), ("mid", "Thư viện", "NumPy, pandas, PyTorch"),
        ("bot", "C, C++, CUDA", "tính nặng trên CPU, GPU")]
ly_do_ai = [("TextAa", "Dễ đọc", "tập trung vào ý tưởng, không vào cú pháp"),
            ("Package", "Thư viện sẵn", "không tự viết lại ma trận, biểu đồ"),
            ("Lightning", "Vẫn nhanh", "phần tính nặng chạy bằng C và GPU"),
            ("Notebook", "Thử nhanh", "Jupyter chạy từng ô, thấy ngay biểu đồ")]
S["ai-data"] = content("ai-data", "Vì sao AI, học máy và dữ liệu chọn Python?", f"""<div class="row">
<div class="col w760 stack">{'<p class="down">ra lệnh ↓</p>'.join(f'<div class="layer {k} in d{i + 1}"><p class="lead"><b>{h}</b> · {s}</p></div>' for i, (k, h, s) in enumerate(tang))}</div>
<div class="col grow why">{"".join(f'<div class="hrow in d{i + 2}">{ic(n, "s64")}<p class="lead"><b>{h}:</b> {s}</p></div>' for i, (n, h, s) in enumerate(ly_do_ai))}</div>
</div>
<div class="row center in d5">{code(NP_SRC, "w760")}{ARROW}{screen(NP_OUT, "w400")}<p class="lead grow">{md("Một phép `* 10` nhân cả mảng, không cần vòng lặp: NumPy làm phần này bằng C.")}</p></div>""",
    "Ý chính: Python là người chỉ huy, C/C++/CUDA là người làm việc nặng. Vì vậy AI vẫn nhanh dù Python thuần chậm. "
    "ChatGPT, nhận diện khuôn mặt, gợi ý video đều được huấn luyện bằng các thư viện như PyTorch.", "tight")

builtins_ham = [n for n in dir(builtins) if not n.startswith("_") and callable(getattr(builtins, n))
                and not (isinstance(getattr(builtins, n), type) and issubclass(getattr(builtins, n), BaseException))]
assert 60 <= len(builtins_ham) <= 80, len(builtins_ham)
HAM = [("len", 'len("Python")', "đếm độ dài"), ("type", "type(3.5)", "xem kiểu"), ("int", 'int("42") + 1', "đổi sang số nguyên"),
       ("abs", "abs(-7)", "trị tuyệt đối"), ("max", "max(3, 9, 4)", "số lớn nhất"), ("min", "min(3, 9, 4)", "số nhỏ nhất"),
       ("round", "round(3.14159, 2)", "làm tròn"), ("pow", "pow(2, 10)", "lũy thừa")]
S["builtin"] = content("builtin", "Hàm có sẵn (built-in function)", f'''<p class="lead in d1">{md("Python có sẵn khoảng **70 hàm**, gọi là dùng ngay, không cần cài thêm. `print()` và `input()` chính là hai hàm có sẵn đầu tiên các em dùng.")}</p>
<div class="grid4 grow">{"".join(f'<div class="tile bt in d{i % 4 + 1}"><p class="op">{n}()</p><p class="mono-m">{esc(e)}</p><p class="mono-m res-b">→ {esc(str(eval(e)))}</p><p class="small">{d}</p></div>' for i, (n, e, d) in enumerate(HAM))}</div>''',
    "Cho học sinh gõ thử vài hàm. Muốn xem cả danh sách: gõ dir(__builtins__) hoặc tìm \"Python built-in functions\". "
    "Kết quả trên slide là kết quả print(...) của từng biểu thức.", "tight")

for k in ["python-la-gi", "python-lam-gi", "hai-loai", "python-chay", "chay-tung-dong", "so-sanh-nn", "vi-sao-python", "toc-do", "manh-yeu", "ai-data", "builtin"]:
    S[k] = S.pop(k)

buoc = [("Code", "Mở Thonny", "hoặc VS Code"), ("Book", "Gõ code", "lưu file bai1.py"), ("Play", "Bấm Run", "xem kết quả bên dưới")]
S["dau-tien"] = content("dau-tien", "Chương trình đầu tiên", f'''<div class="row steps">{ARROW.join(f'<div class="step in d{i + 1}">{ic(n)}<div class="col tight"><p class="lead"><b>{h}</b></p><p class="small">{s}</p></div></div>' for i, (n, h, s) in enumerate(buoc))}</div>
<div class="row center">{code(P["dauTien"][0], "xl grow in d2")}{ARROW}{screen(P["dauTien"][2], "xl w560 in d3")}</div>
<p class="lead in d4">{md("`print` in ra màn hình. Các phần cách nhau bởi dấu phẩy được in cách nhau một dấu cách.")}</p>''',
                        "Giáo viên gõ trực tiếp, học sinh gõ theo. Cố ý gõ sai một lần (quên dấu ngoặc kép) để học sinh thấy thông báo lỗi và biết đọc dòng báo lỗi.")

S["p-ly-thuyet"] = divider("p-ly-thuyet", 2, "Biến và nhập xuất", "Phút 25–60 · Biến, kiểu dữ liệu, input(), f-string · bài 1–3",
                           "Giáo viên gõ code, học sinh gõ theo trên máy của mình. Hết phần này nghỉ giải lao 10 phút.")

hop = [("ten", '"An"', "str"), ("tuoi", "12", "int"), ("diem", "8.5", "float")]
S["bien"] = content("bien", "Biến là chiếc hộp có tên", f'''<div class="row grow">
<div class="col w760">{code(P["bien"][0], "xl in d1")}{screen(P["bien"][2], "xl in d2")}<p class="lead in d3">{md("Dấu `=` là **phép gán**: cất giá trị bên phải vào hộp bên trái.")}</p></div>
<div class="col grow">
<div class="row boxes">{"".join(f'<div class="vbox in d{i + 2}"><p class="vname">{t}</p><div class="vval"><p class="vvalt">{esc(v)}</p></div><p class="pill">{k}</p></div>' for i, (t, v, k) in enumerate(hop))}</div>
<p class="lead in d4">{md("Mỗi hộp có **tên** (`tuoi`), **giá trị** (`12`) và **kiểu** (`int`).")}</p>
<p class="lead in d5">{md("Gán lại thì giá trị cũ bị thay: `tuoi = 13`.")}</p>
</div></div>''', "Vẽ ba chiếc hộp lên bảng. Hỏi: sau lệnh tuoi = 13 thì hộp tuoi chứa gì? Nhấn mạnh tên biến không có dấu, không có dấu cách.")

kieu = [("int", "Số nguyên", "12   -3   0", "Đếm, đánh số, chữ số"), ("float", "Số thực", "8.5   3.14", "Kết quả của phép chia /"),
        ("str", "Chuỗi (văn bản)", '"An"   "5"', "Mọi thứ input() trả về")]
S["kieu"] = content("kieu", "Ba kiểu dữ liệu đầu tiên", f'''<div class="row grow">{"".join(f'<div class="card grow in d{i + 1}"><p class="tname">{k}</p><h3>{t}</h3><p class="mono-l">{esc(v).replace(" ", "&#160;")}</p><p class="lead">{esc(d)}</p></div>' for i, (k, t, v, d) in enumerate(kieu))}</div>
<div class="callout in d4">{ic("Warning", "s80 yellow")}<p class="lead light">{md("`5` là số, `“5”` là chuỗi. Trông giống nhau nhưng Python xử lý khác hẳn: dấu ngoặc kép quyết định kiểu.")}</p></div>''',
                    'Cho học sinh gõ type(12), type(8.5), type("5") để tự xem kiểu. Câu hỏi: type("12") là gì?')

cot = [("Warning", "coral", "Quên int()", P["quenInt"], "Hai chuỗi nối nhau: “5” + “3” ra 53"),
       ("Check", "green", "Có int()", P["coInt"], "Hai số cộng nhau: 5 + 3 ra 8")]
S["input"] = content("input", "input() luôn trả về chuỗi", f'''<div class="row grow">{"".join(f'<div class="col grow in d{i + 1}"><div class="hrow">{ic(n, "s64 " + c)}<h3 class="{c}-t">{h}</h3></div>{code(p[0])}{screen(p[2])}<p class="lead">{esc(cap)}</p></div>' for i, (n, c, h, p, cap) in enumerate(cot))}</div>''',
                     "Chạy cả hai chương trình, cùng nhập 5 và 3. Hỏi lớp vì sao bên trái ra 53. Chốt: số nhập từ bàn phím luôn phải bọc int(input(...)). Đề cuối khóa nhập n và d cũng vậy.", "tight")

S["doan"] = content("doan", "Bài 3: Đoán kết quả trước khi chạy", f'''<p class="lead in d1">{md("Mỗi biểu thức đặt trong `print(...)`. Viết câu trả lời ra giấy trước, rồi bấm để xem đáp án.")}</p>
<div class="row grow">{"".join(f'<div class="card white grow in d{i + 2}">{num(i + 1)}<p class="mono-l"><b>{esc(e)}</b></p><div class="col tight fragment"><p class="ans">{r}</p><p class="small">{g}</p></div></div>' for i, (e, r, g) in enumerate(DOAN))}</div>
<p class="lead fragment">{md("Với chuỗi, `+` là **nối**; với số, `+` là **cộng**. Muốn tính toán, phải dùng `int()` đổi chuỗi thành số.")}</p>''',
                    "Cho cả lớp giơ tay đoán từng câu rồi mới bấm hiện đáp án (mỗi lần bấm hiện một câu, lần cuối hiện câu chốt). "
                    "Câu 3 hay bị đoán là 15: \"5\" * 3 là lặp chuỗi ba lần. Câu 4 giống điều xảy ra khi viết int(input()).")

S["fstring"] = content("fstring", "In kết quả gọn gàng với f-string", f'''<div class="row grow">
<div class="col grow">{code(P["fstring"][0], "xl in d1")}{screen(P["fstring"][2], "xl in d2")}</div>
<div class="col w600">
<div class="card in d2"><div class="hrow">{ic("Code", "s64")}<h3 class="h3s">Chữ f trước dấu nháy</h3></div><p class="lead">Báo cho Python biết chuỗi này có chỗ cần điền giá trị.</p></div>
<div class="card in d3"><div class="hrow">{ic("Lightning", "s64")}<h3 class="h3s">Biểu thức trong {{ }}</h3></div><p class="lead">{md("Được tính trước rồi chèn vào: `{a + b}` thành `10`.")}</p></div>
</div></div>''', "Bài 2 trên lớp dùng f-string để in Tổng, Hiệu, Tích. Cho học sinh sửa dòng cuối thành phép trừ.")

S["p-phep-toan"] = divider("p-phep-toan", 3, "Phép toán và tách chữ số", "Phút 70–110 · // và %, tách chữ số, so sánh · bài 4–8",
                           "Phần trọng tâm của buổi: n % 10 và n // 10 sẽ dùng đến hết khóa.")

tiles = "".join(f'<div class="tile {"hot" if op in ("//", "%") else ""} in d{i % 4 + 1}"><p class="op">{esc(op)}</p><p class="opname">{t}</p><p class="mono-m">{esc(vd)} → {kq}</p></div>'
                for i, (op, t, vd, kq) in enumerate(PHEP))
S["phep-toan"] = content("phep-toan", "Bảy phép toán số học", f'''<div class="grid4 grow">{tiles}<div class="tile focus in d4"><p class="lead light"><b>Trọng tâm hôm nay:</b></p><p class="op yellow-t">// và %</p></div></div>''',
                         "Bài 4 trên lớp: tính tay rồi kiểm tra bằng máy. Nhấn mạnh / luôn ra số thực (17 / 5 = 3.4, 10 / 2 = 5.0), còn // bỏ phần thập phân.")

ban = "".join(f'<div class="kid in d{b % 5 + 1}">{ic("Users")}' + '<div class="candy"></div>' * 3 + "</div>" for b in range(5))
S["chia-keo"] = content("chia-keo", "Chia 17 cái kẹo cho 5 bạn", f'''<div class="row grow center">
<div class="col grow center-x">
<div class="row kids">{ban}<div class="kid in d5"><p class="du">còn dư</p><div class="dubox"><div class="candy coral"></div><div class="candy coral"></div></div></div></div>
<p class="eq in d5">17 = 5 × 3 + 2</p>
</div>
<div class="card w560 in d3">
<p class="mono-xl">17 // 5 → <span class="dark-t">3</span></p><p class="lead">mỗi bạn được 3 cái</p>
<div class="gap24"></div>
<p class="mono-xl">17 % 5 → <span class="coral-t">2</span></p><p class="lead">còn dư 2 cái</p>
</div></div>
<p class="lead in d5">{md("Chia cho 10 cũng vậy: `4725 // 10` là `472`, còn `4725 % 10` là `5`. **Phần dư chính là chữ số cuối!**")}</p>''',
                        "Dùng ví dụ chia kẹo để học sinh nhớ: // là mỗi người được bao nhiêu, % là còn dư bao nhiêu. Câu cuối dẫn sang slide tách chữ số.")

tach = [("4725 % 10", ["off", "off", "off", "pick"], "5", "lấy chữ số cuối", "coral-t"),
        ("4725 // 10", ["keep", "keep", "keep", "drop"], "472", "bỏ chữ số cuối", "teal-t")]
S["tach-cuoi"] = content("tach-cuoi", "Tách chữ số cuối của 4725", "".join(
    f'<div class="trow in d{i * 2 + 1}"><p class="mono-xl w400">{esc(e)}</p><div class="col tight">{digits("4725", k, "big")}<p class="lead">{c}</p></div>{ARROW}<p class="res {m}">{r}</p></div>'
    for i, (e, k, r, c, m) in enumerate(tach)) +
    f'<div class="callout in d4">{ic("Activity", "s80 yellow")}<p class="lead light">Lặp lại hai bước này là đi qua được mọi chữ số. Buổi 3 sẽ dùng vòng lặp để làm việc đó.</p></div>',
    "Làm tay trên bảng với n = 4725: 4725 % 10 = 5, 4725 // 10 = 472, rồi tiếp 472 % 10 = 2, 472 // 10 = 47... Cho học sinh nói tiếp đến khi n = 0.")

S["hang"] = content("hang", "Lấy chữ số ở hàng bất kỳ (n = 4725)", '<div class="col rows">' + "".join(
    f'<div class="hrow2 {"band" if i % 2 == 0 else ""} in d{i + 1}"><p class="lead w200"><b>{h}</b></p><p class="mono-m grow">{esc(e)}</p>{digits("4725", ["pick" if j == vt else "off" for j in range(4)], "mini")}{ARROW}<p class="res-m">{"4725"[vt]}</p></div>'
    for i, (h, e, vt) in enumerate(HANG)) + "</div>" +
    f'<div class="callout in d5">{ic("Key", "s80 yellow")}<p class="lead light">{md("Bước 1: dùng `//` đẩy chữ số cần lấy về cuối. Bước 2: dùng `% 10` để lấy nó ra.")}</p></div>',
    "Bài 6 và bài 7 trên lớp dùng đúng các công thức này. Hỏi: muốn lấy chữ số hàng chục của 9031 thì viết gì? (9031 // 10 % 10 = 3).")

ss = [("Sáu phép so sánh", ">   <   >=   <=   ==   !=", True), ("Dấu = khác dấu ==", "`=` là gán giá trị, `==` là hỏi có bằng không.", False),
      ("True là 1, False là 0", "Khi cộng, `True` được tính là 1. Gợi ý cho bài 8.", False)]
S["so-sanh"] = content("so-sanh", "So sánh cho kết quả True hoặc False", f'''<div class="row grow">
<div class="col grow">{code(P["soSanh"][0], "xl in d1")}<div class="callout in d2"><p class="lead light">{md("`0 <= d <= 9` đúng là điều kiện đề yêu cầu cho chữ số d. Python cho viết liền như trong toán.")}</p></div></div>
<div class="col w600">{"".join(f'<div class="card in d{i + 2}"><h3 class="h3s">{h}</h3><p class="{"mono-m" if mono else "lead"}">{esc(b).replace(" ", "&#160;") if mono else md(b)}</p></div>' for i, (h, b, mono) in enumerate(ss))}</div>
</div>''', "Gõ từng dòng và cho học sinh đoán trước. Dòng cuối: (d == 7) là True, True + 1 = 2.")

S["loi"] = content("loi", "Ba lỗi thường gặp", '<div class="row grow">' + "".join(
    f'''<div class="col grow in d{i + 1}"><div class="hrow">{num(i + 1, "dark")}<h3 class="h3s">{esc(h)}</h3></div>
<div class="card bad"><div class="hrow">{ic("Warning", "s48 coral")}<p class="lead coral-t"><b>Sai</b></p></div><p class="mono-m"><b>{esc(s)}</b></p><p class="mono-m coral-t">→ {rs}</p></div>
<div class="card good"><div class="hrow">{ic("Check", "s48 green")}<p class="lead green-t"><b>Đúng</b></p></div><p class="mono-m"><b>{esc(d)}</b></p><p class="mono-m green-t">→ {rd}</p></div></div>'''
    for i, (h, s, rs, d, rd) in enumerate(LOI)) + "</div>",
    "Ba lỗi này gặp nhiều nhất ở buổi 1. Khi chữa bài trên lớp, chỉ lại đúng slide này.", "tight")

MUC = {1: "cơ bản", 2: "vận dụng", 3: "thử thách"}
# (số, sao, nối tới đề, tên, mô tả, lời giải, dữ liệu gõ vào); màn hình mẫu trên slide = output thật của lời giải
BAI = {
    1: (1, False, "Chào hỏi", "Nhập tên, in ra lời chào có tên đó.",
        'ten = input("Tên: ")\nprint(f"Xin chào, {ten}!")', ["An"]),
    2: (1, False, "Tổng, hiệu, tích", "Nhập hai số nguyên a, b; in tổng, hiệu, tích.",
        'a = int(input("a = "))\nb = int(input("b = "))\nprint(f"Tổng: {a + b}")\nprint(f"Hiệu: {a - b}")\nprint(f"Tích: {a * b}")', ["7", "3"]),
    5: (2, False, "Đổi giây", "Nhập số giây, đổi ra giờ, phút, giây.",
        's = int(input("Số giây: "))\nprint(f"{s // 3600} giờ {s % 3600 // 60} phút {s % 60} giây")', ["3725"]),
    6: (2, True, "Tách 3 chữ số", "Nhập số có 3 chữ số, in chữ số hàng trăm, chục, đơn vị.",
        'n = int(input("n = "))\nprint(n // 100, n // 10 % 10, n % 10)', ["472"]),
    7: (2, True, "Tổng các chữ số", "Nhập số có 4 chữ số, in tổng các chữ số.",
        'n = int(input("n = "))\nprint(n // 1000 + n // 100 % 10 + n // 10 % 10 + n % 10)', ["2026"]),
    8: (3, True, "Đếm chữ số d", "Nhập n có 4 chữ số và chữ số d; in số lần d xuất hiện trong n, **không dùng if**.",
        'n = int(input("n = "))\nd = int(input("d = "))\nprint((n // 1000 == d) + (n // 100 % 10 == d) + (n // 10 % 10 == d) + (n % 10 == d))', ["7177", "7"]),
}
TINH_TAY = ["17 // 5", "17 % 5", "2 ** 10", "4725 % 10", "4725 // 10", "4725 // 100 % 10"]


def chay_bai(code, inputs):
    feed, buf = iter(inputs), io.StringIO()

    def go(prompt=""):
        v = next(feed)
        buf.write(f"{prompt}{v}\n")
        return v

    builtins.input = go
    with contextlib.redirect_stdout(buf):
        exec(code, {})
    return buf.getvalue().rstrip("\n")


MAN_HINH = {so: chay_bai(b[4], b[5]) for so, b in BAI.items()}
assert MAN_HINH[8].endswith("\n3") and MAN_HINH[6].endswith("\n4 7 2") and MAN_HINH[5].endswith("1 giờ 2 phút 5 giây")


def meta(sao, de):
    return ('<div class="meta">' + "".join('<x-icon name="Star" class="star"></x-icon>' for _ in range(sao)) +
            ('<p class="pill">→ Đề</p>' if de else "") + "</div>")


def the_bai(so, i, extra=""):
    sao, de, ten, mo_ta, _, _ = BAI[so]
    return (f'<div class="card ex grow in d{i + 2}"><div class="hrow">{num(so)}<h3>{ten}</h3>{meta(sao, de)}</div>'
            f'<p class="lead">{md(mo_ta)}</p>{extra}<div class="grow"></div>{screen(MAN_HINH[so], "white", "MÀN HÌNH MẪU")}</div>')


def the_tinh_tay(i):
    o = "".join(f'<p class="mono-m">{esc(e)}</p>' for e in TINH_TAY)
    return (f'<div class="card ex grow in d{i + 2}"><div class="hrow">{num(4)}<h3>Tính tay</h3>{meta(1, False)}</div>'
            f'<p class="lead">Tính ra giấy trước, rồi gõ vào máy để kiểm tra.</p><div class="calc">{o}</div></div>')


def luyen(sid, tieu, phut, the, ghi, nhan=None):
    return (f'<section id="{sid}" class="content tight luyen">\n<p class="eyebrow ex-eb in">{nhan or f"LUYỆN TẬP · KHOẢNG {phut} PHÚT"}</p>\n'
            f'<h2 class="in d1">{tieu}</h2>\n<div class="row grow">{the}</div>\n{FOOT}\n<aside>{esc(ghi)}</aside>\n</section>\n')


def giai(so):
    return f"Bài {so} ({BAI[so][2]}), lời giải: " + BAI[so][4].replace("\n", " ; ")


SAO = "Một sao: ai cũng phải làm xong. Hai sao: vận dụng. Ba sao: thử thách. Nhãn Đề: nối thẳng tới đề cuối khóa, không được bỏ qua. "
LUYEN = {
    "bai-1-2": luyen("bai-1-2", "Bài 1–2: nhập, tính và in", 10, the_bai(1, 0) + the_bai(2, 1),
                     SAO + "Đi một vòng xem ai quên int(). " + giai(1) + "\n" + giai(2)),
    "bai-4-5": luyen("bai-4-5", "Bài 4–5: luyện // và %", 10, the_tinh_tay(0) + the_bai(5, 1),
                     "Đáp án bài 4: " + ", ".join(f"{e} = {eval(e)}" for e in TINH_TAY) + ".\n" + giai(5) +
                     "\nGợi ý bài 5: 3600 giây là 1 giờ, 60 giây là 1 phút; phần dư của giờ mới đem chia ra phút."),
    "bai-6-7": luyen("bai-6-7", "Bài 6–7: tách từng chữ số", 12, the_bai(6, 0) + the_bai(7, 1),
                     "Cả hai bài dùng đúng các công thức ở slide trước. " + giai(6) + "\n" + giai(7)),
    "bai-8": luyen("bai-8", "Bài 8: thử thách", 8,
                   the_bai(8, 0, f'<p class="lead">{md("Gợi ý: so sánh từng chữ số với d; khi cộng, `True` được tính là 1, `False` là 0.")}</p>'),
                   "Bài cho học sinh làm nhanh; ai chưa xong thì làm tiếp ở nhà. " + giai(8) + "\nĐây chính là Hàm 1 của đề cuối khóa, viết tay cho 4 chữ số; buổi 3 sẽ dùng vòng lặp cho số bất kỳ."),
}
# Bài nào đặt sau slide nào (bài 3 là slide Đoán kết quả, chuyển xuống sau bài 1–2)
CHEN = {"fstring": ["bai-1-2", "doan"], "ccq-3-dap-an": ["bai-4-5"], "hang": ["bai-6-7"], "ccq-5-dap-an": ["bai-8"]}


venha = [("Home", "Hình chữ nhật", "Nhập chiều dài, chiều rộng; in chu vi và diện tích.", "Chu vi: 16\nDiện tích: 15", "MÀN HÌNH · DÀI 5, RỘNG 3", ""),
         ("Activity", "Đảo ngược số có 3 chữ số", "Chỉ dùng phép toán, không dùng chuỗi.", "274", "MÀN HÌNH · NHẬP 472",
          "Thử với 120: kết quả là `21`. **Vì sao số 0 biến mất?**")]
S["ve-nha"] = content("ve-nha", "Bài về nhà", '<div class="row grow">' + "".join(
    f'<div class="card grow in d{i + 1}"><div class="hrow">{ic(n, "s80")}<h3>{h}</h3></div><p class="lead">{md(d)}</p>{screen(o, "xl white", nh)}'
    + (f'<p class="lead">{md(q)}</p>' if q else "") + "</div>"
    for i, (n, h, d, o, nh, q) in enumerate(venha)) + "</div>",
    "Bài 2 về nhà: 120 đảo thành 021, nhưng số nguyên không giữ số 0 ở đầu nên in ra 21. Đây cũng là điều Hàm 2 cuối khóa sẽ gặp.")

nho = [("int(input())", "Số nhập từ bàn phím phải đổi kiểu trước khi tính"), ("n % 10", "Lấy chữ số cuối của n"), ("n // 10", "Bỏ chữ số cuối của n")]
S["ghi-nho"] = f'''<section id="ghi-nho" class="dark">
<h2 class="light-h in">Ghi nhớ hôm nay</h2>
<div class="row">{"".join(f'<div class="dcard grow in d{i + 1}"><p class="dnum">{i + 1}</p><p class="mono-xl light">{esc(c)}</p><p class="lead soft">{t}</p></div>' for i, (c, t) in enumerate(nho))}</div>
<div class="grow"></div>
<div class="hrow in d4">{ic("PaperPlane", "s80 yellow")}<p class="lead light">{md("**Buổi sau:** rẽ nhánh `if / elif / else` để kiểm tra n, d nhập vào có hợp lệ không.")}</p></div>
<aside>Chốt ba điều cần nhớ. Nhắc bài về nhà và lỗi thường gặp. Buổi 2 bắt đầu bằng chữa bài về nhà.</aside>
</section>
'''

# ---------- Luyện thêm: 10 bài cuối bộ slide, độ khó tăng dần, chỉ dùng kiến thức buổi 1 (không if, không vòng lặp) ----------
BAI.update({
    9: (2, False, "Chia kẹo", "Nhập số kẹo và số bạn; in mỗi bạn được mấy cái, còn dư mấy cái.",
        'keo = int(input("Số kẹo: "))\nban = int(input("Số bạn: "))\nprint(f"Mỗi bạn: {keo // ban} cái")\nprint(f"Còn dư: {keo % ban} cái")', ["23", "4"]),
    10: (2, False, "Đổi tiền", "Nhập số tiền (nghìn đồng, chia hết cho 10); đổi ra ít tờ nhất gồm tờ 50, 20, 10 nghìn.",
         'n = int(input("Số tiền: "))\nprint(f"Tờ 50: {n // 50}")\nprint(f"Tờ 20: {n % 50 // 20}")\nprint(f"Tờ 10: {n % 50 % 20 // 10}")', ["180"]),
    11: (2, True, "Đầu cộng cuối", "Nhập số có 4 chữ số; in phép cộng chữ số đầu với chữ số cuối.",
         'n = int(input("n = "))\nprint(f"{n // 1000} + {n % 10} = {n // 1000 + n % 10}")', ["4725"]),
    12: (2, True, "Lớn nhất, nhỏ nhất", "Nhập số có 4 chữ số; in chữ số lớn nhất và chữ số nhỏ nhất của nó.",
         'n = int(input("n = "))\na = n // 1000\nb = n // 100 % 10\nc = n // 10 % 10\ne = n % 10\nprint(f"Lớn nhất: {max(a, b, c, e)}")\nprint(f"Nhỏ nhất: {min(a, b, c, e)}")', ["4725"]),
    13: (2, True, "Đảo ngược 4 chữ số", "Nhập số có 4 chữ số; in số đảo ngược, chỉ dùng phép toán.",
         'n = int(input("n = "))\nprint(n % 10 * 1000 + n // 10 % 10 * 100 + n // 100 % 10 * 10 + n // 1000)', ["4725"]),
    14: (3, True, "Có chữ số d?", "Nhập n có 4 chữ số và chữ số d; in `True` nếu d có trong n, ngược lại `False`. **Không dùng if.**",
         'n = int(input("n = "))\nd = int(input("d = "))\ndem = (n // 1000 == d) + (n // 100 % 10 == d) + (n // 10 % 10 == d) + (n % 10 == d)\nprint(dem > 0)', ["4725", "7"]),
    15: (3, False, "Đếm chữ số chẵn", "Nhập số có 4 chữ số; in số chữ số chẵn trong đó. **Không dùng if.**",
         'n = int(input("n = "))\na = n // 1000\nb = n // 100 % 10\nc = n // 10 % 10\ne = n % 10\nprint((a % 2 == 0) + (b % 2 == 0) + (c % 2 == 0) + (e % 2 == 0))', ["4725"]),
    16: (3, False, "Số đối xứng", "Nhập số có 4 chữ số; in `True` nếu đọc xuôi và đọc ngược như nhau (như 1221). **Không dùng if.**",
         'n = int(input("n = "))\ndao = n % 10 * 1000 + n // 10 % 10 * 100 + n // 100 % 10 * 10 + n // 1000\nprint(n == dao)', ["1221"]),
    17: (3, True, "Xóa hàng chục", "Nhập số có 4 chữ số; in số mới sau khi xóa chữ số hàng chục.",
         'n = int(input("n = "))\nprint(n // 100 * 10 + n % 10)', ["4725"]),
    18: (3, True, "Xóa hàng k", "Nhập n có 4 chữ số và k (0 là hàng đơn vị, 1 hàng chục, 2 hàng trăm, 3 hàng nghìn); in số sau khi xóa chữ số ở hàng k.",
         'n = int(input("n = "))\nk = int(input("k = "))\np = 10 ** k\nprint(n // (p * 10) * p + n % p)', ["4725", "2"]),
})
for so in range(9, 19):
    MAN_HINH[so] = chay_bai(BAI[so][4], BAI[so][5])
# Chạy thử thêm dữ liệu khác: lời giải phải đúng cả ngoài ví dụ trên slide
_thu = {9: (["20", "5"], "Còn dư: 0 cái"), 10: (["90"], "Tờ 50: 1\nTờ 20: 2\nTờ 10: 0"), 12: (["9051"], "Lớn nhất: 9\nNhỏ nhất: 0"),
        13: (["1200"], "21"), 14: (["4725", "3"], "False"), 15: (["2468"], "4"), 16: (["4725"], "False"), 17: (["1000"], "100")}
for so, (vao, mong) in _thu.items():
    assert chay_bai(BAI[so][4], vao).endswith(mong), (so, chay_bai(BAI[so][4], vao))
for k, mong in [("0", "472"), ("1", "475"), ("2", "425"), ("3", "725")]:
    assert chay_bai(BAI[18][4], ["4725", k]).endswith("\n" + mong), (k, chay_bai(BAI[18][4], ["4725", k]))
assert [MAN_HINH[s].split("\n")[-1] for s in range(9, 19)] == ["Còn dư: 3 cái", "Tờ 10: 1", "4 + 5 = 9", "Nhỏ nhất: 2", "5274", "True", "2", "True", "475", "425"], MAN_HINH

GOI_Y = {10: "Gợi ý: `//` cho số tờ, `%` cho số tiền còn lại.", 12: "Gợi ý: tách 4 chữ số rồi dùng `max()`, `min()`.",
         13: "Gợi ý: giống bài về nhà, thêm một chữ số. Thử với 1200 xem ra gì.", 14: "Gợi ý: đếm như bài 8, rồi so sánh số lần với 0.",
         15: "Gợi ý: chữ số chẵn chia 2 dư 0; cộng các `True` lại.", 16: "Gợi ý: đảo ngược n như bài 13, rồi so sánh với n.",
         17: "Gợi ý: giữ phần từ hàng trăm trở lên, ghép với chữ số đơn vị.", 18: "Gợi ý: làm như bài 17, thay 10 bằng `10 ** k`."}


def the_them(so, i):
    return the_bai(so, i, f'<p class="lead">{md(GOI_Y[so])}</p>' if so in GOI_Y else "")


S["p-luyen-them"] = divider("p-luyen-them", 4, "Luyện thêm", "10 bài tự luyện, từ vận dụng đến thử thách · làm ở nhà hoặc khi xong bài sớm",
                            "Phần này không dạy trên lớp. Học sinh làm xong bài 1–8 sớm thì làm tiếp từ bài 9; còn lại làm ở nhà. "
                            "Hai sao (bài 9–13): vận dụng // và % để tách chữ số. Ba sao (bài 14–18): không dùng if, nối thẳng tới đề cuối khóa.")
for sid, tieu, cap, (x, y), ghi in [
        ("them-9-10", "Bài 9–10: chia lấy nguyên, lấy dư", "VẬN DỤNG", (9, 10), "Bài 10 giống bài đổi giây: lấy phần dư của bước trước để chia tiếp. "),
        ("them-11-12", "Bài 11–12: làm việc với chữ số", "VẬN DỤNG", (11, 12), ""),
        ("them-13-14", "Bài 13–14: đảo số và tìm chữ số", "VẬN DỤNG → THỬ THÁCH", (13, 14), "Bài 13 với 1200 ra 21: số 0 ở đầu biến mất, giống bài về nhà. "),
        ("them-15-16", "Bài 15–16: đếm và so sánh, không dùng if", "THỬ THÁCH", (15, 16), ""),
        ("them-17-18", "Bài 17–18: xóa chữ số, nối tới đề", "THỬ THÁCH", (17, 18),
         "Bài 18 chính là Hàm 2 của đề cuối khóa cho một vị trí: xóa chữ số hàng trăm của 4725 ra 425, đúng ví dụ ở slide đích đến. "
         "Đáp án bài 18 với n = 4725: k = 0 → 472, k = 1 → 475, k = 2 → 425, k = 3 → 725. ")]:
    S[sid] = luyen(sid, tieu, 0, the_them(x, 0) + the_them(y, 1), ghi + giai(x) + "\n" + giai(y), f"LUYỆN THÊM · {cap}")

# ---------- CCQ: câu hỏi kiểm tra hiểu, chèn ngay sau phần kiến thức nó kiểm tra ----------
# (sau slide, id, câu hỏi, [(lựa chọn, chú thích)], vị trí đúng, giải thích, ghi chú, hàm kiểm tra đáp án)
def _go_12():
    builtins.input = lambda prompt="": "12"
    x = input()
    return type(x) is str and x == "12"


CCQ = [
    ("bien", "ccq-1", "Chạy `tuoi = 12` rồi `tuoi = 13`. Hộp `tuoi` đang chứa gì?",
     [("12", "giá trị đầu"), ("13", "giá trị sau"), ("12 và 13", "cả hai")], 1,
     "Một hộp chỉ chứa **một** giá trị. Gán lại thì giá trị cũ bị thay: `tuoi` là `13`.",
     "Hỏi cả lớp, cho giơ tay theo A, B, C rồi mới bấm. Ai chọn C: vẽ lại chiếc hộp, xóa 12, ghi 13.",
     lambda: (lambda g: (exec("tuoi = 12\ntuoi = 13", g), g["tuoi"])[1])({}) == 13),
    ("input", "ccq-2", "Chạy `x = input()` và gõ `12`. Trong hộp `x` là gì?",
     [('"12"', "chuỗi (str)"), ("12", "số nguyên (int)")], 0,
     "`input()` **luôn** trả về chuỗi, kể cả khi gõ chữ số. Muốn có số 12 phải viết `int(input())`.",
     "Câu hỏi mấu chốt của buổi. Nếu nhiều em chọn B, quay lại slide trước, chạy lại ví dụ 5 + 3 ra 53.",
     _go_12),
    ("chia-keo", "ccq-3", "Chia một số bất kỳ cho 5, phần dư `% 5` có thể bằng `5` không?",
     [("Không", "dư nhỏ hơn 5"), ("Có", "dư 5 vẫn được")], 0,
     "Còn dư 5 cái thì chia thêm cho mỗi bạn 1 cái được nữa. Vì vậy `n % 5` chỉ ra `0, 1, 2, 3, 4`, và `n % 10` chỉ ra một chữ số từ `0` đến `9`.",
     "Dẫn từ chia kẹo sang chữ số: n % 10 luôn từ 0 đến 9, nên đó đúng là một chữ số.",
     lambda: sorted({n % 5 for n in range(1000)}) == [0, 1, 2, 3, 4] and sorted({n % 10 for n in range(1000)}) == list(range(10))),
    ("tach-cuoi", "ccq-4", "Muốn lấy chữ số **cuối** của n, em viết gì?",
     [("n // 10", ""), ("n / 10", ""), ("n % 10", "")], 2,
     "Với n = 4725: `n % 10` → `5` là chữ số cuối. Còn `n // 10` → `472` là bỏ chữ số cuối, `n / 10` → `472.5` là số thực.",
     "Đây là hai công thức cần thuộc. Hỏi thêm: muốn bỏ chữ số cuối thì chọn đáp án nào? (A).",
     lambda: (4725 % 10, 4725 // 10, 4725 / 10) == (5, 472, 472.5)),
    ("so-sanh", "ccq-5", "Dòng nào **hỏi** d có bằng 3 không, cho ra True hoặc False?",
     [("d = 3", ""), ("d == 3", "")], 1,
     "`d = 3` là **cất** 3 vào hộp d, không trả lời gì. `d == 3` là **hỏi**, cho ra `True` hoặc `False`.",
     "Lỗi này rất hay gặp ở buổi 2 khi viết if. Cho học sinh đọc to: một dấu bằng là gán, hai dấu bằng là hỏi.",
     lambda: (lambda g: (exec("d = 3", g), eval("d == 3", g))[1])({}) is True),
]


def ccq_slide(i, sid, hoi, chon, dung, giai, ghi, dap_an):
    """dap_an=False: slide câu hỏi; True: slide đáp án ngay sau, thẻ đúng sáng lên, thẻ sai mờ đi, kèm giải thích."""
    an = "" if dap_an else "in "
    the = "".join(f'<div class="opt {"right" if j == dung else ""} {an}d{j + 2}"><div class="optl">{"ABC"[j]}</div>'
                  f'<p class="optv">{esc(v)}</p>{f"<p class=\"small\">{c}</p>" if c else ""}<p class="okb">✓ Đúng</p></div>'
                  for j, (v, c) in enumerate(chon))
    nhan = f"ĐÁP ÁN · CÂU {i} / {len(CCQ)}" if dap_an else f"CÂU HỎI KIỂM TRA · {i} / {len(CCQ)}"
    giai_tich = f'<div class="callout in d1">{ic("Lightbulb", "s80 yellow")}<p class="lead light">{md(giai)}</p></div>\n' if dap_an else ""
    ghi_chu = f'Đáp án: {"ABC"[dung]}. {giai}'.replace("`", "").replace("**", "") if dap_an else ghi
    return (f'<section id="{sid}{"-dap-an" if dap_an else ""}" class="content ccq{" show" if dap_an else ""}">\n'
            f'<p class="eyebrow ccq-eb {an}">{nhan}</p>\n<h2 class="{an}d1">{md(hoi)}</h2>\n<div class="row opts grow">{the}</div>\n'
            f'{giai_tich}{FOOT}\n<aside>{esc(ghi_chu)}</aside>\n</section>\n')


_moi = {}
for k, h in S.items():
    _moi[k] = h
    for i, (sau, sid, hoi, chon, dung, giai, ghi, kt) in enumerate(CCQ, 1):
        if sau == k:
            if not kt():
                sys.exit(f"{sid}: đáp án sai")
            _moi[sid] = ccq_slide(i, sid, hoi, chon, dung, giai, ghi, False)
            _moi[sid + "-dap-an"] = ccq_slide(i, sid, hoi, chon, dung, giai, ghi, True)
S = _moi
S.update(LUYEN)
_doan = S.pop("doan")
_moi = {}
for k, h in S.items():
    if k in LUYEN:
        continue
    _moi[k] = h
    for k2 in CHEN.get(k, []):
        _moi[k2] = _doan if k2 == "doan" else LUYEN[k2]
S = _moi

# ---------- Lời giải chi tiết: một slide cho mỗi bài, đặt ngay sau slide đề ----------
# so: (code có chú thích, [(bước, [biểu thức chạy tay])], lưu ý)
# Code có chú thích phải in ra đúng màn hình mẫu; giá trị chạy tay do Python tính với dữ liệu trên màn hình mẫu.
TACH4 = 'a = n // 1000        # hàng nghìn\nb = n // 100 % 10    # hàng trăm\nc = n // 10 % 10     # hàng chục\ne = n % 10           # hàng đơn vị\n'
LG = {
    1: ('# Bước 1: nhập tên, input() trả về chuỗi\nten = input("Tên: ")\n# Bước 2: chèn tên vào câu chào\nprint(f"Xin chào, {ten}!")',
        [("`input()` chờ gõ tên rồi Enter. Giá trị nhận được là **chuỗi**.", ["ten"]),
         ("f-string thay `{ten}` bằng giá trị của biến.", ['f"Xin chào, {ten}!"'])],
        "Tên là chữ nên **không** cần `int()`."),
    2: ('# Bước 1: nhập 2 số, đổi chuỗi thành số\na = int(input("a = "))\nb = int(input("b = "))\n# Bước 2: tính ngay trong { } của f-string\n'
        'print(f"Tổng: {a + b}")\nprint(f"Hiệu: {a - b}")\nprint(f"Tích: {a * b}")',
        [("`input()` cho chuỗi `\"7\"`, `int()` đổi thành số `7`.", ['int("7")']),
         ("Trong `{ }`, Python tính biểu thức trước rồi mới chèn vào câu.", ["a + b", "a - b", "a * b"])],
        "Quên `int()` thì `\"7\" + \"3\"` ra `\"73\"`: cộng chuỗi là **nối**."),
    5: ('s = int(input("Số giây: "))\n# 1 giờ = 3600 giây\ngio = s // 3600\n# phần dư sau khi lấy giờ, chia 60 ra phút\nphut = s % 3600 // 60\n'
        '# phần dư khi chia 60 là số giây lẻ\ngiay = s % 60\nprint(f"{gio} giờ {phut} phút {giay} giây")',
        [("Số giờ: phần nguyên khi chia cho 3600.", ["s // 3600"]),
         ("Số giây còn lại sau khi lấy giờ, đem chia 60 ra phút.", ["s % 3600", "s % 3600 // 60"]),
         ("Số giây lẻ: phần dư khi chia cho 60.", ["s % 60"])],
        "Viết `s // 60` ra `62` phút là sai: chưa bỏ phần đã đổi thành giờ."),
    6: ('n = int(input("n = "))\ntram = n // 100       # bỏ 2 chữ số cuối\nchuc = n // 10 % 10   # đẩy về cuối rồi lấy\ndv = n % 10           # chữ số cuối\nprint(tram, chuc, dv)',
        [("Hàng trăm: chia 100 để bỏ 2 chữ số cuối.", ["n // 100"]),
         ("Hàng chục: `// 10` đẩy nó về cuối, `% 10` lấy ra.", ["n // 10", "n // 10 % 10"]),
         ("Hàng đơn vị: `% 10` lấy chữ số cuối.", ["n % 10"])],
        "`print` nhiều giá trị cách nhau dấu phẩy thì in cách nhau một dấu cách."),
    7: ('n = int(input("n = "))\n' + TACH4 + 'print(a + b + c + e)',
        [("Tách 4 chữ số theo công thức ở slide trước.", ["a, b, c, e"]),
         ("Cộng 4 chữ số lại.", ["a + b + c + e"])],
        "Không đặt tên `d`: cuối khóa `d` là chữ số cần đếm."),
    8: ('n = int(input("n = "))\nd = int(input("d = "))\n' + TACH4 + '# True tính là 1, False tính là 0\nprint((a == d) + (b == d) + (c == d) + (e == d))',
        [("Tách 4 chữ số của n.", ["a, b, c, e"]),
         ("So từng chữ số với d, mỗi phép so sánh cho `True` hoặc `False`.", ["a == d", "b == d"]),
         ("Cộng lại: mỗi `True` là 1.", ["True + False + True + True"])],
        "Đây là **Hàm 1** của đề cuối khóa, viết cho đúng 4 chữ số."),
    9: ('keo = int(input("Số kẹo: "))\nban = int(input("Số bạn: "))\n# phần nguyên: mỗi bạn được mấy cái\nprint(f"Mỗi bạn: {keo // ban} cái")\n'
        '# phần dư: còn lại mấy cái\nprint(f"Còn dư: {keo % ban} cái")',
        [("Mỗi bạn được: phần nguyên của phép chia.", ["keo // ban"]),
         ("Còn dư: phần dư của phép chia.", ["keo % ban"]),
         ("Kiểm tra lại: số bạn × mỗi bạn + dư phải bằng số kẹo.", ["ban * 5 + 3"])],
        "Phần dư luôn nhỏ hơn số bạn: dư từ 4 cái trở lên thì chia thêm được."),
    10: ('n = int(input("Số tiền: "))\nprint(f"Tờ 50: {n // 50}")\ncon = n % 50       # còn lại sau tờ 50\nprint(f"Tờ 20: {con // 20}")\n'
         'con = con % 20     # còn lại sau tờ 20\nprint(f"Tờ 10: {con // 10}")',
         [("Dùng tờ lớn nhất trước: số tờ 50 là phần nguyên.", ["n // 50", "n % 50"]),
          ("Phần còn lại đem đổi tờ 20.", ["30 // 20", "30 % 20"]),
          ("Phần còn lại cuối cùng đổi tờ 10.", ["10 // 10"])],
         "Giống bài đổi giây: lấy **phần dư** của bước trước để chia tiếp."),
    11: ('n = int(input("n = "))\ndau = n // 1000    # chữ số hàng nghìn\ncuoi = n % 10      # chữ số hàng đơn vị\nprint(f"{dau} + {cuoi} = {dau + cuoi}")',
         [("Chữ số đầu: chia 1000 để bỏ 3 chữ số cuối.", ["n // 1000"]),
          ("Chữ số cuối: `% 10`.", ["n % 10"]),
          ("f-string in cả phép tính lẫn kết quả.", ["dau + cuoi"])],
         "Số có 4 chữ số thì chữ số đầu nằm ở hàng nghìn."),
    12: ('n = int(input("n = "))\n' + TACH4 + '# max, min trả về giá trị lớn nhất, nhỏ nhất\nprint(f"Lớn nhất: {max(a, b, c, e)}")\nprint(f"Nhỏ nhất: {min(a, b, c, e)}")',
         [("Tách 4 chữ số.", ["a, b, c, e"]),
          ("`max()` và `min()` nhận nhiều giá trị cùng lúc.", ["max(a, b, c, e)", "min(a, b, c, e)"])],
         "Với 9051, nhỏ nhất là `0`: chữ số 0 vẫn được tính."),
    13: ('n = int(input("n = "))\n' + TACH4 + '# chữ số cuối lên hàng nghìn, đầu về đơn vị\nprint(e * 1000 + c * 100 + b * 10 + a)',
         [("Tách 4 chữ số.", ["a, b, c, e"]),
          ("Đặt lại vị trí: `e` lên hàng nghìn, `a` xuống hàng đơn vị.", ["e * 1000 + c * 100", "e * 1000 + c * 100 + b * 10 + a"]),
          ("Với 1200: kết quả là 0021, tức là 21.", ["0 * 1000 + 0 * 100 + 2 * 10 + 1"])],
         "Số nguyên **không giữ số 0 ở đầu**, nên 1200 đảo thành `21`."),
    14: ('n = int(input("n = "))\nd = int(input("d = "))\n' + TACH4 + 'dem = (a == d) + (b == d) + (c == d) + (e == d)\n# có ít nhất 1 lần là có\nprint(dem > 0)',
         [("Đếm số lần d xuất hiện, giống bài 8.", ["dem"]),
          ("`dem > 0` cho luôn `True` hoặc `False`, không cần `if`.", ["dem > 0"]),
          ("Thử d = 3: không có chữ số 3 nào, dem = 0.", ["0 > 0"])],
         "Kết quả so sánh là giá trị, in thẳng ra được."),
    15: ('n = int(input("n = "))\n' + TACH4 + '# x chẵn khi x % 2 == 0\nchan = (a % 2 == 0) + (b % 2 == 0)\nchan = chan + (c % 2 == 0) + (e % 2 == 0)\nprint(chan)',
         [("Tách 4 chữ số.", ["a, b, c, e"]),
          ("Chữ số chẵn thì chia 2 dư 0.", ["a % 2 == 0", "b % 2 == 0"]),
          ("Cộng các `True` lại: 4 và 2 chẵn.", ["True + False + True + False"])],
         "Chữ số 0 cũng là số chẵn: 1000 có 3 chữ số chẵn."),
    16: ('n = int(input("n = "))\n' + TACH4 + '# đảo ngược như bài 13\ndao = e * 1000 + c * 100 + b * 10 + a\nprint(n == dao)',
         [("Đảo ngược n như bài 13.", ["dao"]),
          ("So sánh n với số đảo ngược.", ["n == dao"]),
          ("Thử 4725: đảo ngược là 5274, khác 4725.", ["4725 == 5274"])],
         "Số đối xứng là số đảo ngược lại vẫn **bằng chính nó**."),
    17: ('n = int(input("n = "))\n# phần đứng trước hàng chục\ntruoc = n // 100\n# phần đứng sau hàng chục\nsau = n % 10\n# nhân 10 để chừa 1 chỗ, rồi ghép\nprint(truoc * 10 + sau)',
         [("Giữ phần đứng **trước** hàng chục.", ["n // 100"]),
          ("Giữ phần đứng **sau** hàng chục.", ["n % 10"]),
          ("Nhân 10 để chừa đúng 1 chỗ, rồi cộng phần sau vào.", ["truoc * 10", "truoc * 10 + sau"])],
         "Với 1000: trước là 10, sau là 0, ra `100`."),
    18: ('n = int(input("n = "))\nk = int(input("k = "))\np = 10 ** k             # k = 2 thì p = 100\ntruoc = n // (p * 10)   # phần trước hàng k\n'
         'sau = n % p             # phần sau hàng k\nprint(truoc * p + sau)',
         [("`p = 10 ** k` thay cho số 10 ở bài 17.", ["p"]),
          ("Phần trước hàng k: chia cho `p * 10`. Phần sau: chia `p` lấy dư.", ["n // (p * 10)", "n % p"]),
          ("Nhân `p` để chừa đủ k chỗ, rồi ghép.", ["truoc * p + sau"])],
         "Bài 17 là trường hợp `k = 1`. Đây là **Hàm 2** của đề cuối khóa."),
}
GIAI_TAY = {"17 // 5": "17 = 5 × 3 + 2, lấy phần nguyên", "17 % 5": "cùng phép chia đó, lấy phần dư",
            "2 ** 10": "2 nhân với chính nó 10 lần", "4725 % 10": "chia 10, phần dư là chữ số cuối",
            "4725 // 10": "chia 10, bỏ chữ số cuối", "4725 // 100 % 10": "4725 // 100 = 47, rồi 47 % 10 = 7"}
assert 17 == 5 * 3 + 2 and 4725 // 100 == 47 and 47 % 10 == 7 and set(GIAI_TAY) == set(TINH_TAY)


def chay_ns(code, inputs):
    """Chạy code với dữ liệu gõ vào; trả về (màn hình, biến)."""
    feed, buf, g = iter(inputs), io.StringIO(), {}

    def go(prompt=""):
        v = next(feed)
        buf.write(f"{prompt}{v}\n")
        return v

    builtins.input = go
    with contextlib.redirect_stdout(buf):
        exec(code, g)
    return buf.getvalue().rstrip("\n"), g


def gia_tri(v):
    return ", ".join(gia_tri(x) for x in v) if isinstance(v, tuple) else repr(v) if isinstance(v, str) else str(v)


def lg_slide(so):
    src, buoc, luu_y = LG[so]
    out, g = chay_ns(src, BAI[so][5])
    if out != MAN_HINH[so]:
        sys.exit(f"Lời giải bài {so}: code có chú thích in ra khác màn hình mẫu:\n{out}\n---\n{MAN_HINH[so]}")
    if so in _thu:
        assert chay_ns(src, _thu[so][0])[0].endswith(_thu[so][1]), so
    # Các con số ghi trong lưu ý cũng phải đúng
    vd = {5: (["3725"], None), 12: (["9051"], "Nhỏ nhất: 0"), 13: (["1200"], "21"), 15: (["1000"], "3"), 17: (["1000"], "100")}
    if so in vd:
        assert chay_ns(src, vd[so][0])[0].split("\n")[-1] == (vd[so][1] or "1 giờ 2 phút 5 giây"), so
    assert 3725 // 60 == 62
    if so == 18:
        assert [chay_ns(src, ["4725", k])[0].split("\n")[-1] for k in "0123"] == ["472", "475", "425", "725"]
    vao = [l for l in out.split("\n") if any(l.endswith(": " + v) or l.endswith(" = " + v) for v in BAI[so][5])]
    the = "".join(
        f'<div class="lgb in d{i + 2}">{num(i + 1)}<div class="col lgc"><p class="lead">{md(t)}</p>'
        + "".join(f'<p class="tay"><span class="te">{esc(e).replace(" ", "&#160;")}</span><span class="tv">→ {esc(gia_tri(eval(e, g)))}</span></p>' for e in tay)
        + "</div></div>" for i, (t, tay) in enumerate(buoc))
    sao, de, ten = BAI[so][:3]
    return (f'<section id="lg-{so}" class="content tight loigiai">\n<p class="eyebrow lg-eb in">LỜI GIẢI · BÀI {so}{" · NỐI TỚI ĐỀ" if de else ""}</p>\n'
            f'<h2 class="in d1">Bài {so}: {esc(ten)}</h2>\n<div class="row grow">\n'
            f'<div class="col lgl">{code(src, "lg in d1")}<div class="grow"></div><div class="lgnote in d4">{ic("Lightbulb", "s48 yellow")}<p class="lead light">{md(luu_y)}</p></div></div>\n'
            f'<div class="col grow lgr"><p class="lbl in d1">CHẠY TAY VỚI&#160;&#160;<span class="lbv">{esc(", ".join(vao))}</span></p>{the}</div>\n</div>\n{FOOT}\n'
            f'<aside>{esc("Chiếu sau khi học sinh đã tự làm. Đi từng bước bên phải, cho học sinh nói giá trị trước khi chỉ vào kết quả. " + re.sub(r"[`*]", "", luu_y))}</aside>\n</section>\n')


def lg_tinh_tay():
    o = "".join(f'<div class="lgt in d{i % 3 + 1}"><p class="mono-m"><b>{esc(e)}</b> <span class="teal-t">→ {eval(e)}</span></p><p class="small">{esc(GIAI_TAY[e])}</p></div>'
                for i, e in enumerate(TINH_TAY))
    return (f'<section id="lg-4" class="content tight loigiai">\n<p class="eyebrow lg-eb in">LỜI GIẢI · BÀI 4</p>\n<h2 class="in d1">Bài 4: Tính tay</h2>\n'
            f'<div class="lggrid grow">{o}</div>\n'
            f'<div class="callout in d4">{ic("Key", "s80 yellow")}<p class="lead light">{md("`// 10` bỏ chữ số cuối, `% 10` lấy chữ số cuối. Ghép hai phép đó lấy được chữ số ở hàng bất kỳ.")}</p></div>\n'
            f'{FOOT}\n<aside>Cho học sinh đọc đáp án của mình trước rồi mới chiếu. Câu cuối là cách lấy chữ số hàng trăm, dẫn sang bài 6–7.</aside>\n</section>\n')


LG_SAU = {"bai-1-2": [1, 2], "bai-4-5": [4, 5], "bai-6-7": [6, 7], "bai-8": [8], "them-9-10": [9, 10], "them-11-12": [11, 12],
          "them-13-14": [13, 14], "them-15-16": [15, 16], "them-17-18": [17, 18]}
_moi = {}
for k, h in S.items():
    _moi[k] = h
    for so in LG_SAU.get(k, []):
        _moi[f"lg-{so}"] = lg_tinh_tay() if so == 4 else lg_slide(so)
assert sum(k.startswith("lg-") for k in _moi) == 17
S = _moi

CSS = """
body { font-family: 'Be Vietnam Pro', Arial, sans-serif; color: #3A4C53; }
section { box-sizing: border-box; padding: 128px 128px 160px; background: #F7F9F8; display: flex; flex-direction: column; gap: 48px; counter-increment: page; }
section.tight { gap: 36px; }
section.dark { background: #0B3C49; padding: 128px; }
h1 { font-size: 120px; font-weight: 800; line-height: 1.05; color: #F7F9F8; margin: 0; }
h2 { font-size: 64px; font-weight: 700; line-height: 1.1; color: #0B3C49; margin: 0; }
h3 { font-size: 44px; font-weight: 700; line-height: 1.15; color: #0B3C49; margin: 0; }
p { margin: 0; }
.h3s { font-size: 32px; }
.lead { font-size: 32px; line-height: 1.4; color: #3A4C53; }
.small { font-size: 24px; line-height: 1.35; color: #5E7075; }
.light, .lead.light { color: #F7F9F8; }
.soft { color: #BFD8D5; }
.light-h { color: #F7F9F8; }
.hl { color: #1F7A7A; font-weight: 700; }
.callout .hl, .dcard .hl, .hrow .light .hl { color: #FFC83D; }
.teal-t { color: #1F7A7A; } .coral-t { color: #C2410C; } .green-t { color: #1E7A46; } .dark-t { color: #0B3C49; } .yellow-t { color: #FFC83D; }

.row { display: flex; flex-direction: row; gap: 40px; }
.row.center { align-items: center; }
.col { display: flex; flex-direction: column; gap: 24px; }
.col.tight { gap: 8px; }
.grow { flex: 1; }
.w200 { width: 200px; } .w400 { width: 400px; } .w560 { width: 560px; } .w600 { width: 600px; } .w760 { width: 760px; }
.center-x { align-items: center; }
.gap24 { height: 24px; }

.card { box-sizing: border-box; background: #E5F0EE; border-radius: 24px; padding: 36px 40px; display: flex; flex-direction: column; gap: 20px; }
.card.white { background: #FDFEFD; box-shadow: 0 10px 30px rgba(11, 60, 73, 0.12); }
.card.bad { background: #FDFEFD; border: 4px solid #C2410C; gap: 12px; padding: 28px 32px; }
.card.good { background: #E5F0EE; border: 4px solid #1E7A46; gap: 12px; padding: 28px 32px; }
.callout { background: #0B3C49; border-radius: 24px; padding: 28px 40px; display: flex; flex-direction: row; gap: 32px; align-items: center; }
.hrow { display: flex; flex-direction: row; gap: 24px; align-items: center; }

.ic { width: 96px; height: 96px; border-radius: 48px; background: #1F7A7A; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.ic x-icon { width: 48px; height: 48px; color: #F7F9F8; }
.ic.s80 { width: 80px; height: 80px; border-radius: 40px; }
.ic.s80 x-icon { width: 40px; height: 40px; }
.ic.s64 { width: 64px; height: 64px; border-radius: 32px; }
.ic.s64 x-icon { width: 32px; height: 32px; }
.ic.s48 { width: 48px; height: 48px; border-radius: 24px; }
.ic.s48 x-icon { width: 26px; height: 26px; }
.ic.yellow { background: #FFC83D; }
.ic.yellow x-icon { color: #0B3C49; }
.ic.coral { background: #C2410C; }
.ic.green { background: #1E7A46; }
.num { width: 64px; height: 64px; border-radius: 32px; background: #1F7A7A; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.num.dark { background: #0B3C49; }
.numt { font-size: 32px; font-weight: 700; color: #F7F9F8; line-height: 1; }
.pill { font-size: 24px; font-weight: 700; color: #0B3C49; background: #FFC83D; padding: 6px 20px; border-radius: 24px; align-self: center; }

.code { box-sizing: border-box; background: #14242B; border-radius: 24px; padding: 28px 40px 36px; display: flex; flex-direction: column; gap: 20px; box-shadow: 0 12px 32px rgba(11, 60, 73, 0.18); }
.dots { display: flex; flex-direction: row; gap: 12px; }
.dot { width: 18px; height: 18px; border-radius: 9px; }
.dot.r { background: #E4572E; } .dot.y { background: #FFC83D; } .dot.g { background: #2D9A5F; }
.src { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.5; color: #E8F1EF; white-space: nowrap; }
.s { color: #FFC83D; } .f { color: #7FDCD0; } .c { color: #93A7AC; } .b { color: #FF9B7A; }
.screen { box-sizing: border-box; background: #E5F0EE; border-radius: 24px; padding: 28px 40px 32px; display: flex; flex-direction: column; gap: 10px; }
.lbl { font-size: 24px; font-weight: 700; color: #1F7A7A; letter-spacing: 3px; }
.out { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.5; color: #1C2B31; white-space: nowrap; }
.mono-m { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.45; color: #1C2B31; }
.mono-l { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.4; color: #1C2B31; }
.mono-xl { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 44px; font-weight: 700; line-height: 1.3; color: #0B3C49; white-space: nowrap; }
.mono-xl.light { color: #F7F9F8; }
.arr { width: 72px; height: 36px; background: #8A9A9F; flex-shrink: 0; align-self: center; }

.cover { flex-direction: row; align-items: center; justify-content: space-between; }
.cover-text { gap: 32px; width: 1100px; }
.eyebrow { font-size: 24px; font-weight: 700; letter-spacing: 4px; color: #FFC83D; }
.cover-sub { font-size: 44px; color: #FFC83D; }
.cover-meta { font-size: 32px; color: #BFD8D5; }
.logo { width: 440px; height: 440px; border-radius: 220px; background: #FFC83D; display: flex; align-items: center; justify-content: center; }
.logo x-icon { width: 220px; height: 220px; color: #0B3C49; }
.divider { flex-direction: row; align-items: center; gap: 72px; }
.bignum { width: 280px; height: 280px; border-radius: 140px; background: #FFC83D; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.bignumt { font-size: 120px; font-weight: 800; color: #0B3C49; line-height: 1; }
.dsub { font-size: 44px; color: #FFC83D; }

.foot { position: absolute; left: 128px; bottom: 64px; width: 1664px; display: flex; flex-direction: row; justify-content: space-between; }
.ft { font-size: 24px; color: #5E7075; }
.pg { font-size: 24px; color: #5E7075; }
.pg::after { content: counter(page); }

.goals { gap: 56px; width: 860px; }
.goal { display: flex; flex-direction: row; gap: 32px; align-items: center; }
.sched { width: 740px; gap: 36px; }
.sline { display: flex; flex-direction: row; gap: 20px; align-items: center; }
.sdot { width: 24px; height: 24px; border-radius: 12px; flex-shrink: 0; }
.sdot.teal { background: #1F7A7A; } .sdot.dark { background: #0B3C49; } .sdot.grey { background: #8A9A9F; } .sdot.yellow { background: #FFC83D; } .sdot.coral { background: #E4572E; }
.stime { font-size: 32px; font-weight: 700; color: #0B3C49; width: 130px; }
.sact { font-size: 32px; color: #3A4C53; }

.digits { display: flex; flex-direction: row; gap: 16px; }
.dg { box-sizing: border-box; width: 112px; height: 112px; border-radius: 16px; background: #E5F0EE; border: 3px solid #E5F0EE; display: flex; align-items: center; justify-content: center; }
.dgt { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #0B3C49; line-height: 1; }
.dg.big { width: 140px; height: 140px; }
.dg.mini { width: 80px; height: 80px; border-radius: 12px; }
.dg.mini .dgt { font-size: 44px; }
.dg.pick { background: #FFC83D; border-color: #FFC83D; }
.dg.off { background: #F7F9F8; border-color: #B8C7CB; }
.dg.off .dgt { color: #7A8A8F; }
.dg.keep { background: #1F7A7A; border-color: #1F7A7A; }
.dg.keep .dgt { color: #F7F9F8; }
.dg.drop { background: #FDFEFD; border: 3px dashed #C2410C; }
.dg.drop .dgt { color: #C2410C; }

.steps { align-items: center; gap: 32px; }
.step { display: flex; flex-direction: row; gap: 24px; align-items: center; flex: 1; }
.boxes { gap: 32px; }
.vbox { display: flex; flex-direction: column; gap: 16px; align-items: center; width: 240px; }
.vname { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; font-weight: 700; color: #0B3C49; }
.vval { box-sizing: border-box; width: 240px; height: 180px; border-radius: 24px; background: #E5F0EE; border: 5px solid #1F7A7A; display: flex; align-items: center; justify-content: center; }
.vvalt { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 44px; font-weight: 700; color: #1C2B31; }
.tname { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 120px; font-weight: 700; color: #1F7A7A; line-height: 1.1; }
.ans { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 120px; font-weight: 700; color: #C2410C; line-height: 1.1; }
.green-t.h3, h3.green-t { color: #1E7A46; } h3.coral-t { color: #C2410C; }

.grid4 { display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 32px; }
.tile { box-sizing: border-box; background: #E5F0EE; border-radius: 24px; padding: 28px 32px 32px; display: flex; flex-direction: column; gap: 12px; }
.tile.hot { background: #FFC83D; }
.tile.focus { background: #0B3C49; justify-content: center; }
.op { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #1F7A7A; line-height: 1.1; }
.tile.hot .op { color: #0B3C49; }
.tile.focus .op { color: #FFC83D; }
.opname { font-size: 32px; font-weight: 700; color: #0B3C49; }

.kids { gap: 40px; align-items: flex-start; }
.kid { display: flex; flex-direction: column; gap: 20px; align-items: center; }
.candy { width: 80px; height: 80px; border-radius: 40px; background: #FFC83D; }
.candy.coral { background: #E4572E; }
.du { font-size: 32px; font-weight: 700; color: #C2410C; height: 96px; }
.dubox { box-sizing: border-box; border: 4px dashed #C2410C; border-radius: 20px; padding: 16px 24px; display: flex; flex-direction: column; gap: 20px; }
.eq { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #0B3C49; }

.trow { display: flex; flex-direction: row; gap: 48px; align-items: flex-start; }
.res { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 120px; font-weight: 800; line-height: 1.15; }
.rows { gap: 8px; }
.hrow2 { display: flex; flex-direction: row; gap: 40px; align-items: center; padding: 12px 32px; border-radius: 20px; }
.hrow2.band { background: #E5F0EE; }
.res-m { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #C2410C; width: 80px; line-height: 1.1; }

.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; }
.card.ex { gap: 14px; padding: 28px 36px 32px; }
.meta { display: flex; flex-direction: row; gap: 12px; align-items: center; }
.ex-eb { color: #A86A00; }
.flow { gap: 16px; padding: 32px 36px; }
.fact { box-sizing: border-box; background: #0B3C49; border-radius: 24px; padding: 32px 40px; display: flex; flex-direction: column; gap: 12px; justify-content: center; }
.factv { font-size: 44px; font-weight: 800; color: #FFC83D; line-height: 1.1; }
.grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 32px; }
.card.use { justify-content: center; gap: 20px; }
.chip { font-size: 24px; font-weight: 700; color: #0B3C49; background: #FDFEFD; border: 3px solid #B8C7CB; padding: 10px 18px; border-radius: 16px; }
.chip.dark { background: #0B3C49; color: #F7F9F8; border-color: #0B3C49; }
.chip.hot { background: #FFC83D; border-color: #FFC83D; }
.pipe { display: flex; flex-direction: row; align-items: center; gap: 14px; }
.arr.s { width: 40px; height: 24px; }
.pstep { box-sizing: border-box; background: #E5F0EE; border-radius: 20px; padding: 24px 28px; display: flex; flex-direction: column; gap: 6px; }
.pstep.dark { background: #0B3C49; } .pstep.dark .lead { color: #F7F9F8; } .pstep.dark .small { color: #BFD8D5; }
.pstep.hot { background: #FFC83D; } .pstep.hot .small { color: #3A4C53; }
.bcrow { display: flex; flex-direction: row; align-items: center; gap: 28px; background: #E5F0EE; border-radius: 20px; padding: 16px 28px; }
.bcsrc { width: 380px; flex-shrink: 0; font-weight: 700; }
.bcsrc .s { color: #A86A00; } .bcsrc .f { color: #1F7A7A; }
.ops { display: flex; flex-direction: row; flex-wrap: wrap; gap: 10px; flex: 1; }
.opc { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 24px; color: #7FDCD0; background: #14242B; padding: 6px 14px; border-radius: 10px; }
.err { color: #C2410C; font-weight: 700; }
.bars { gap: 28px; }
.bar-row { display: flex; flex-direction: row; align-items: center; gap: 24px; }
.bar-lbl { width: 270px; flex-shrink: 0; }
.bar-track { flex: 1; display: flex; flex-direction: row; align-items: center; gap: 16px; }
.bar { height: 60px; border-radius: 12px; background: #1F7A7A; flex-shrink: 0; }
.bar.np { background: #FFC83D; } .bar.py { background: #C2410C; }
.bar-val { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; font-weight: 700; color: #0B3C49; white-space: nowrap; }
.bar-x { width: 220px; flex-shrink: 0; text-align: right; }
.tbl { display: grid; grid-template-columns: 250px 1fr 1fr 1fr 1fr; border-radius: 24px; overflow: hidden; }
.th { background: #0B3C49; padding: 20px 24px; } .th.pyc { background: #1F7A7A; }
.tht { font-size: 32px; font-weight: 800; color: #F7F9F8; }
.td { background: #FDFEFD; padding: 16px 24px; display: flex; align-items: center; }
.td.alt { background: #EEF5F3; } .td.pyc { background: #FFF3CF; } .td.alt.pyc { background: #FDEBB5; }
.tcell { font-size: 26px; line-height: 1.3; color: #1C2B31; }
.lv { display: flex; flex-direction: row; gap: 8px; }
.lvd { width: 24px; height: 24px; border-radius: 12px; background: #D5E3E0; }
.lvd.on { background: #1F7A7A; }
.card.good2 { background: #E3F2E9; } .card.bad2 { background: #FBEDE5; }
.my { gap: 2px; }
.stack { gap: 0; }
.layer { box-sizing: border-box; border-radius: 20px; padding: 20px 32px; display: flex; flex-direction: column; gap: 4px; }
.layer.top { background: #FFC83D; } .layer.mid { background: #1F7A7A; } .layer.bot { background: #0B3C49; }
.layer.mid .lead, .layer.bot .lead { color: #F7F9F8; }
.down { font-size: 24px; font-weight: 700; color: #5E7075; text-align: center; padding: 6px 0; }
.why { gap: 28px; justify-content: center; }
.tile.bt { gap: 8px; justify-content: center; }
.res-b { color: #C2410C; font-weight: 700; }

.luyen .card.ex { gap: 14px; padding: 28px 36px 32px; }
.hrow .meta { margin-left: auto; flex-shrink: 0; }
.meta .pill { white-space: nowrap; }
.luyen .screen { padding: 18px 32px 22px; gap: 6px; }
.luyen .out { line-height: 1.35; }
.calc { display: grid; grid-template-columns: 1fr 1fr; gap: 16px 40px; background: #FDFEFD; border-radius: 20px; padding: 28px 36px; }
.star { width: 32px; height: 32px; color: #C98A00; }
.dcard { box-sizing: border-box; background: #12323C; border-radius: 24px; padding: 40px; display: flex; flex-direction: column; gap: 24px; }
.dnum { font-size: 64px; font-weight: 800; color: #FFC83D; line-height: 1; }

.code.xl .src, .screen.xl .out { font-size: 44px; }
.screen.white { background: #FDFEFD; }
.row.top { align-items: flex-start; }
.grid4.grow { grid-template-rows: 1fr 1fr; }
.grid4.grow .tile { justify-content: space-between; }
.card.bad, .card.good { flex: 1; justify-content: center; }

@keyframes rise { from { opacity: 0; transform: translateY(24px); } to { opacity: 1; transform: translateY(0px); } }
.in { animation: rise 500ms ease-out both; }
.d1 { animation-delay: 100ms; } .d2 { animation-delay: 200ms; } .d3 { animation-delay: 300ms; } .d4 { animation-delay: 400ms; } .d5 { animation-delay: 500ms; }
.fragment { opacity: 0; transition: opacity 300ms ease-out; }
.fragment.visible { opacity: 1; }

.ccq { gap: 40px; }
.ccq-eb { color: #1F7A7A; }
.ccq.show .ccq-eb { color: #1E7A46; }
.ccq h2 { font-size: 64px; }
.opts { gap: 40px; align-items: stretch; }
.opt { box-sizing: border-box; flex: 1; background: #FDFEFD; border: 4px solid #D5E3E0; border-radius: 24px; padding: 40px; display: flex; flex-direction: column; gap: 20px; align-items: flex-start; justify-content: center; position: relative; transition: opacity 300ms, border-color 300ms, background 300ms; box-shadow: 0 10px 30px rgba(11, 60, 73, 0.10); }
.optl { width: 72px; height: 72px; border-radius: 36px; background: #0B3C49; color: #F7F9F8; font-size: 36px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
.optv { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 88px; font-weight: 700; color: #0B3C49; line-height: 1.1; white-space: nowrap; }
.okb { position: absolute; top: 36px; right: 36px; font-size: 28px; font-weight: 800; color: #F7F9F8; background: #1E7A46; padding: 8px 24px; border-radius: 24px; opacity: 0; transition: opacity 300ms; }
.ccq.show .opt:not(.right) { opacity: 0.35; }
.ccq.show .opt.right { border-color: #1E7A46; background: #E3F2E9; }
.ccq.show .opt.right .okb { opacity: 1; }
.ccq.show .opt.right .optl { background: #1E7A46; }

.lg-eb { color: #1E7A46; }
.loigiai .row.grow { gap: 48px; align-items: stretch; }
.lgl { width: 900px; flex-shrink: 0; gap: 24px; }
.code.lg { padding: 24px 36px 28px; gap: 16px; }
.code.lg .src { font-size: 27px; line-height: 1.5; }
.lgnote { background: #0B3C49; border-radius: 24px; padding: 22px 32px; display: flex; flex-direction: row; gap: 24px; align-items: center; }
.lgnote .lead { font-size: 28px; }
.lgnote .hl { color: #FFC83D; }
.lgr { gap: 20px; }
.lgb { display: flex; flex-direction: row; gap: 20px; align-items: flex-start; }
.lgb .num { width: 52px; height: 52px; }
.lgb .numt { font-size: 26px; }
.lgc { gap: 8px; flex: 1; }
.lgc .lead { font-size: 28px; line-height: 1.35; }
.tay { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 26px; line-height: 1.3; color: #1C2B31; background: #E5F0EE; border-radius: 14px; padding: 8px 18px; display: flex; flex-direction: row; gap: 16px; white-space: nowrap; }
.lbv { font-family: 'Roboto Mono', 'Courier New', monospace; letter-spacing: 0; color: #0B3C49; font-size: 26px; }
.tay .tv { color: #1F7A7A; font-weight: 700; margin-left: auto; }
.lggrid { display: grid; grid-template-columns: 1fr 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 28px; }
.lgt { box-sizing: border-box; background: #FDFEFD; border-radius: 24px; padding: 28px 32px; display: flex; flex-direction: column; gap: 12px; justify-content: center; box-shadow: 0 10px 30px rgba(11, 60, 73, 0.10); }
"""

so_code, so_bt = kiem_tra()
order = list(S)
deck = {
    "v": 5, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
    "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]},
    "title": "Buổi 1: Làm quen Python", "cover": "cover", "order": order,
    "sections": {"s1": {"description": "Mở đầu: mục tiêu, lịch buổi học và đích đến cuối khóa", "start": "cover"},
                 "s2": {"description": "Tìm hiểu Python: biên dịch và thông dịch, cách Python chạy, so sánh, tốc độ, vì sao dùng cho AI, chương trình đầu tiên", "start": "p-khoi-dong"},
                 "s3": {"description": "Biến và nhập xuất: biến, kiểu dữ liệu, input(), f-string, bài 1–3", "start": "p-ly-thuyet"},
                 "s4": {"description": "Phép toán và tách chữ số: // và %, tách chữ số, so sánh, bài 4–8", "start": "p-phep-toan"},
                 "s5": {"description": "Tổng kết: bài về nhà và ba điều cần nhớ", "start": "ve-nha"},
                 "s6": {"description": "Luyện thêm: 10 bài tự luyện từ dễ đến khó, mỗi bài có slide lời giải chi tiết", "start": "p-luyen-them"}},
    "faces": {"be-vietnam-pro": {"family": "Be Vietnam Pro", "href": "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800&display=swap"},
              "roboto-mono": {"family": "Roboto Mono", "href": "https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@400;700&display=swap"}},
    "designSystems": [],
}
(OUT / "project" / "slides").mkdir(parents=True, exist_ok=True)
(OUT / "project" / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=1))
(OUT / "project" / "deck.css").write_text(CSS.strip() + "\n")
for sid, h in S.items():
    assert re.fullmatch(r"[A-Za-z0-9_-]{1,64}", sid) and h.count("<section") == 1 and f'id="{sid}"' in h
    (OUT / "project" / "slides" / f"{sid}.html").write_text(h)
print(f"{len(S)} slide; {so_code} đoạn code và {so_bt} phép tính trên slide đều chạy đúng. Ghi vào {OUT}/project")

# ---------- Bản web độc lập: ../web/buoi-1/index.html (mở bằng trình duyệt, không cần Claude) ----------
ICON_PI = {"Activity": "PiPulseBold", "Check": "PiCheckBold", "Code": "PiCodeBold", "Key": "PiKeyBold", "Lightbulb": "PiLightbulbBold",
           "Lightning": "PiLightningBold", "PaperPlane": "PiPaperPlaneTiltBold", "Users": "PiUsersBold", "Warning": "PiWarningBold", "Star": "PiStarFill",
           "Play": "PiPlayBold", "Book": "PiBookOpenBold", "Database": "PiDatabaseBold", "Home": "PiHouseBold", "Search": "PiMagnifyingGlassBold",
           "Tool": "PiToolboxBold", "Wrench": "PiWrenchBold",
           "FileCode": "PiFileCodeBold", "Cpu": "PiCpuBold", "Brain": "PiBrainBold", "ChartBar": "PiChartBarBold", "Globe": "PiGlobeBold",
           "GameController": "PiGameControllerBold", "Robot": "PiRobotBold", "Flask": "PiFlaskBold", "TextAa": "PiTextAaBold",
           "Books": "PiBooksBold", "Chats": "PiChatsBold", "Package": "PiPackageBold", "Notebook": "PiNotebookBold"}
SVG = json.loads(__import__("subprocess").check_output(
    ["node", "-e", "const R=require('react'),S=require('react-dom/server'),p=require('react-icons/pi');"
     f"const m={json.dumps(ICON_PI)};const o={{}};for(const k in m)o[k]=S.renderToStaticMarkup(R.createElement(p[m[k]]));"
     "process.stdout.write(JSON.stringify(o))"], cwd=Path(__file__).parent))


def doc_lap(h):
    h = re.sub(r'<x-icon name="(\w+)"( class="[^"]*")?></x-icon>',
               lambda m: f'<span class="xi{(" " + m.group(2)[8:-1]) if m.group(2) else ""}">{SVG[m.group(1)]}</span>', h)
    return h.replace(ARROW, '<div class="arr"></div>')


WEB_CSS = """
html, body { margin: 0; height: 100%; background: #061E25; overflow: hidden; }
#stage { position: absolute; left: 50%; top: 50%; width: 1920px; height: 1080px; transform-origin: 0 0; }
#stage > section { position: absolute; inset: 0; width: 1920px; height: 1080px; visibility: hidden; opacity: 0; transition: opacity 250ms; }
#stage > section.active { visibility: visible; opacity: 1; }
#stage > section:not(.active) .in { animation: none; }
section > aside { display: none; }
.xi, .xi svg { display: block; width: 100%; height: 100%; }
.ic .xi { width: 48px; height: 48px; color: #F7F9F8; }
.ic.s80 .xi { width: 40px; height: 40px; } .ic.s64 .xi { width: 32px; height: 32px; } .ic.s48 .xi { width: 26px; height: 26px; }
.ic.yellow .xi { color: #0B3C49; }
.logo .xi { width: 220px; height: 220px; color: #0B3C49; }
.xi.star { width: 32px; height: 32px; color: #C98A00; }
.arr { clip-path: polygon(0 32%, 62% 32%, 62% 0, 100% 50%, 62% 100%, 62% 68%, 0 68%); }
.pg::after { content: none; }
#bar { position: fixed; left: 0; bottom: 0; height: 6px; background: #FFC83D; transition: width 250ms; z-index: 5; }
#notes { position: fixed; left: 0; right: 0; bottom: 0; max-height: 34vh; overflow: auto; background: rgba(6,30,37,.95); color: #F7F9F8;
  font: 20px/1.5 'Be Vietnam Pro', Arial, sans-serif; padding: 18px 28px; display: none; z-index: 6; }
#notes.on { display: block; }
#notes b { color: #FFC83D; }
#help { position: fixed; right: 16px; top: 12px; color: #8A9A9F; font: 14px 'Be Vietnam Pro', Arial, sans-serif; opacity: .0; transition: opacity 300ms; z-index: 6; }
body:hover #help { opacity: .8; }
"""

WEB_JS = """
const stage = document.getElementById('stage'), S = [...stage.children], bar = document.getElementById('bar'), notes = document.getElementById('notes');
S.forEach((s, i) => { const p = s.querySelector('.pg'); if (p) p.textContent = i + 1; });
let cur = 0;
function fit() { const k = Math.min(innerWidth / 1920, innerHeight / 1080); stage.style.transform = `scale(${k}) translate(-50%, -50%)`; }
function frags(s) { return [...s.querySelectorAll('.fragment')]; }
function show(i, fromEnd) {
  cur = Math.max(0, Math.min(S.length - 1, i));
  S.forEach((s, j) => s.classList.toggle('active', j === cur));
  frags(S[cur]).forEach(f => f.classList.toggle('visible', !!fromEnd));
  bar.style.width = (100 * (cur + 1) / S.length) + '%';
  const a = S[cur].querySelector('aside');
  notes.innerHTML = '<b>' + (cur + 1) + ' / ' + S.length + '</b> &nbsp; ' + (a ? a.innerHTML : '');
  history.replaceState(null, '', '#' + (cur + 1));
}
function next() { const f = frags(S[cur]).find(f => !f.classList.contains('visible')); if (f) f.classList.add('visible'); else if (cur < S.length - 1) show(cur + 1); }
function prev() { const v = frags(S[cur]).filter(f => f.classList.contains('visible')); if (v.length) v.pop().classList.remove('visible'); else if (cur > 0) show(cur - 1, true); }
addEventListener('keydown', e => {
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); next(); }
  else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(e.key)) { e.preventDefault(); prev(); }
  else if (e.key === 'Home') show(0); else if (e.key === 'End') show(S.length - 1);
  else if (e.key === 'n' || e.key === 'N') notes.classList.toggle('on');
  else if (e.key === 'f' || e.key === 'F') document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
});
addEventListener('click', e => { if (!notes.contains(e.target)) (e.clientX < innerWidth / 4 ? prev : next)(); });
let tx = null; addEventListener('touchstart', e => tx = e.touches[0].clientX);
addEventListener('touchend', e => { if (tx === null) return; const d = e.changedTouches[0].clientX - tx; if (Math.abs(d) > 50) (d < 0 ? next : prev)(); tx = null; });
addEventListener('resize', fit); fit();
show((parseInt(location.hash.slice(1)) || 1) - 1);
"""

WEB = Path(__file__).parent.parent / "web" / "buoi-1"
WEB.mkdir(parents=True, exist_ok=True)
fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck["faces"].values())
(WEB / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{deck["title"]}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{fonts}
<style>{CSS}{WEB_CSS}</style></head>
<body><div id="stage">
{"".join(doc_lap(h) for h in S.values())}</div>
<div id="bar"></div><div id="notes"></div>
<div id="help">← → chuyển slide · F toàn màn hình · N ghi chú</div>
<script>{WEB_JS}</script></body></html>
""")
(WEB.parent / "index.html").write_text("""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=buoi-1/"><title>Python 10 buổi</title></head>
<body><a href="buoi-1/">Buổi 1: Làm quen Python</a></body></html>
""")
print(f"Bản web độc lập: {WEB / 'index.html'}")

# ---------- PDF đề 10 bài luyện thêm, đánh số 1–10 (không có lời giải): ../Bai_tap_them_buoi_1.pdf ----------
# Kiểu phiếu bài tập in giấy: một màu nhấn duy nhất, không icon, không nhãn trang trí.
def vi_du(so):
    """Màn hình mẫu; dữ liệu học sinh gõ vào in đậm để phân biệt với phần chương trình in ra."""
    dong, vao = MAN_HINH[so].split("\n"), BAI[so][5]
    out = []
    for k, l in enumerate(dong):
        if k < len(vao):
            assert l.endswith(vao[k]), (so, l)
            out.append(esc(l[:-len(vao[k])]) + f"<b>{esc(vao[k])}</b>")
        else:
            out.append(esc(l))
    return "\n".join(out)


# Bản PDF chỉ gồm 10 bài luyện thêm (bài 9–18 trên slide), đánh số lại từ 1; gợi ý nhắc số bài cũng đổi theo.
SO_PDF = {so: so - 8 for so in range(9, 19)}
GOI_Y_PDF = {**GOI_Y, 13: "Gợi ý: tách 4 chữ số rồi ghép lại theo thứ tự ngược. Thử với 1200 xem ra gì.",
             14: "Gợi ý: cộng các phép so sánh từng chữ số với d (`True` tính là 1) để đếm, rồi so sánh số lần với 0.",
             16: f"Gợi ý: đảo ngược n như bài {SO_PDF[13]}, rồi so sánh với n.",
             18: f"Gợi ý: làm như bài {SO_PDF[17]}, thay 10 bằng `10 ** k`."}
assert not any(re.search(r"bài \d|bài về nhà", GOI_Y_PDF.get(so, "")) and so not in (16, 18) for so in range(9, 19))


def bai_pdf(nhan, ten, mo_ta, goi_y="", vd="", vd_nhan="Ví dụ", them=""):
    gy = f'<p class="gy"><span>Gợi ý:</span> {md(goi_y.removeprefix("Gợi ý: "))}</p>' if goi_y else ""
    phai = f'<div class="vd"><p class="vdl">{esc(vd_nhan)}</p><pre>{vd}</pre></div>' if vd else ""
    return (f'<div class="bai"><div class="de"><p class="ten"><span class="so">{nhan}</span> {esc(ten)}</p><p>{md(mo_ta)}</p>{them}{gy}</div>{phai}</div>')


def de_pdf(so):
    return bai_pdf(f"Bài {SO_PDF[so]}.", BAI[so][2], BAI[so][3], GOI_Y_PDF.get(so, ""), vi_du(so))


def dien(bieu_thuc, boc_print):
    return '<div class="ds">' + "".join(f'<span class="e">{esc(f"print({e})" if boc_print else e)}</span><span class="t">→ ..................</span>' for e in bieu_thuc) + "</div>"


PDF_HTML = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 18mm 18mm 16mm; }}
body {{ font-family: 'Liberation Serif', 'Times New Roman', serif; font-size: 12pt; line-height: 1.45; color: #1a1a1a; margin: 0; }}
p {{ margin: 0; }}
.dau {{ border-bottom: 1.5px solid #1F5F6B; padding-bottom: 8px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: flex-end; }}
.tieu-de {{ font-weight: bold; font-size: 17pt; color: #1F5F6B; }}
.phu {{ font-style: italic; color: #555; }}
.ten-hs {{ color: #333; text-align: right; line-height: 1.8; }}
.yc {{ background: #F1F5F6; border-radius: 4px; padding: 8px 12px; margin-bottom: 4px; }}
.yc .ghi {{ color: #555; font-size: 11pt; }}
h2 {{ font-size: 13pt; font-weight: bold; color: #1F5F6B; margin: 16px 0 4px; padding-bottom: 3px; border-bottom: 1px solid #B9CBCF; }}
h2 span {{ font-weight: normal; color: #555; font-size: 11.5pt; }}
.bai {{ break-inside: avoid; display: flex; gap: 16px; padding: 9px 0; border-bottom: 1px dotted #C8D3D6; }}
.bai:last-of-type {{ border-bottom: none; }}
.de {{ flex: 1; }}
.ten {{ font-weight: bold; margin-bottom: 1px; }}
.so {{ color: #1F5F6B; }}
.gy {{ color: #555; font-style: italic; font-size: 11pt; margin-top: 3px; }}
.gy span {{ font-style: normal; font-weight: bold; }}
.vd {{ width: 52mm; flex-shrink: 0; }}
.vdl {{ font-size: 9pt; color: #777; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 2px; }}
pre {{ font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 10.5pt; line-height: 1.4; margin: 0; padding: 6px 10px; background: #F1F5F6; border-radius: 4px; color: #333; }}
pre b {{ color: #000; }}
.hl {{ font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 10.5pt; }}
h2.moi {{ break-before: page; margin-top: 0; }}
.ds {{ display: grid; grid-template-columns: auto 1fr; gap: 2px 18px; margin: 6px 0 0 20px; }}
.ds .e {{ font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 10.5pt; background: #F1F5F6; border-radius: 3px; padding: 1px 8px; }}
.ds .t {{ color: #999; letter-spacing: 2px; }}
</style></head><body>
<div class="dau"><div><p class="tieu-de">Bài tập luyện thêm – Buổi 1</p><p class="phu">Biến, nhập xuất, phép toán // và %</p></div></div>
<div class="yc"><p><b>Yêu cầu.</b> Chỉ dùng kiến thức buổi 1: <span class="hl">input()</span>, <span class="hl">int()</span>, <span class="hl">print()</span>, f-string, các phép toán và phép so sánh. Không dùng <span class="hl">if</span>, vòng lặp hay xử lý chuỗi.</p>
<p class="ghi">Ở phần ví dụ, chữ in đậm là dữ liệu em gõ vào; phần còn lại là chương trình in ra.</p></div>
<h2>Phần A. Vận dụng <span>(bài 1–5)</span></h2>
{"".join(de_pdf(so) for so in range(9, 14))}
<h2 class="moi">Phần B. Nâng cao <span>(bài 6–10)</span></h2>
{"".join(de_pdf(so) for so in range(14, 19))}
</body></html>"""
assert all(BAI[so][4] not in PDF_HTML for so in BAI)  # không lộ lời giải
(OUT / "bai-tap-them.html").write_text(PDF_HTML)
PDF = Path(__file__).parent.parent / "Bai_tap_them_buoi_1.pdf"
_sp.run(["timeout", "60", "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=5000",
                f"--print-to-pdf={PDF}", f"file://{(OUT / 'bai-tap-them.html').resolve()}"], check=True, capture_output=True)
print(f"PDF đề luyện thêm: {PDF}")

# ---------- PDF lời giải 10 bài luyện thêm (đánh số 1–10 như phiếu đề): ../Loi_giai_bai_tap_them_buoi_1.pdf ----------
# Code lời giải là code trên slide lời giải (LG); chạy lại ở đây và so với màn hình mẫu. Các chỗ nhắc số bài cũ đổi sang số mới.
SUA_LG = {
    ("# đảo ngược như bài 13", f"# đảo ngược như bài {SO_PDF[13]}"),
    ("Đảo ngược n như bài 13.", f"Đảo ngược n như bài {SO_PDF[13]}."),
    ("Đếm số lần d xuất hiện, giống bài 8.", "Đếm số lần d xuất hiện: cộng các phép so sánh từng chữ số với d."),
    ("`p = 10 ** k` thay cho số 10 ở bài 17.", f"`p = 10 ** k` thay cho số 10 ở bài {SO_PDF[17]}."),
    ("Bài 17 là trường hợp `k = 1`. Đây là **Hàm 2** của đề cuối khóa.", f"Bài {SO_PDF[17]} chính là trường hợp `k = 1`."),
    ("Giống bài đổi giây: lấy **phần dư** của bước trước để chia tiếp.", "Mỗi bước lấy **phần dư** của bước trước để chia tiếp."),
    ("Đây là **Hàm 1** của đề cuối khóa, viết cho đúng 4 chữ số.",
     "Mỗi phép so sánh phải nằm trong ngoặc: viết `a == d + b == d` thì Python tính `d + b` trước. Không đặt tên chữ số hàng đơn vị là `d` vì `d` là chữ số cần đếm."),
}


def doi_so_bai(t):
    for a, b in SUA_LG:
        t = t.replace(a, b)
    return t


def code_pdf(src):
    """Code lời giải, phần chú thích in nghiêng màu xám (code bài này chỉ có # ở chú thích)."""
    return "\n".join(esc(l) if "#" not in l else esc(l[:l.index("#")]) + f'<i>{esc(l[l.index("#"):])}</i>' for l in src.split("\n"))


# Dữ liệu thử thêm cho từng bài: (dữ liệu gõ vào, ghi chú); kết quả lấy từ chạy thật
THU_THEM = {8: [(["4725", "3"], "không có chữ số 3"), (["7777", "7"], "")], 9: [(["20", "5"], "chia hết")], 10: [(["90"], "")], 11: [(["9051"], "")], 12: [(["9051"], "có chữ số 0")],
            13: [(["1200"], "số 0 ở đầu biến mất")], 14: [(["4725", "3"], "không có chữ số 3")], 15: [(["1000"], "0 là số chẵn")],
            16: [(["4725"], "")], 17: [(["1000"], "")], 18: [(["4725", k], f"k = {k}") for k in "013"]}


def lg_pdf(so, nhan=None):
    src, buoc, luu_y = LG[so]
    src = doi_so_bai(src)
    out, g = chay_ns(src, BAI[so][5])
    assert out == MAN_HINH[so], so
    if so in _thu:
        assert chay_ns(src, _thu[so][0])[0].endswith(_thu[so][1]), so
    cac_buoc = "".join(
        f'<li>{md(doi_so_bai(t))}' + (('<span class="tay">' + "".join(f'<span><code>{esc(e)}</code> → <code>{esc(gia_tri(eval(e, g)))}</code></span>' for e in tay)
                                       + "</span>") if tay else "") + "</li>" for t, tay in buoc)
    thu = []
    for vao, ghi in THU_THEM[so]:
        ket = chay_ns(src, vao)[0].split("\n")[len(vao):]
        thu.append(f'<li>Nhập <code>{esc(", ".join(vao))}</code>' + (f' <span class="ghi">({esc(ghi)})</span>' if ghi else "") +
                   f'<br>→ <code>{"<br>".join(esc(x) for x in ket)}</code></li>')
    sao, _, ten, mo_ta = BAI[so][:4]
    return f'''<div class="lg">
<p class="ten"><span class="so">{nhan or f"Bài {SO_PDF[so]}."}</span> {esc(ten)}</p>
<p class="de-lai">{md(mo_ta)}</p>
<div class="hai"><div class="trai"><p class="vdl">Chương trình</p><pre>{code_pdf(src)}</pre></div>
<div class="phai"><p class="vdl">Chạy thử</p><pre>{vi_du(so)}</pre><p class="vdl thu">Thử thêm</p><ul>{"".join(thu)}</ul></div></div>
<p class="muc">Cách làm</p><ol>{cac_buoc}</ol>
<p class="luu"><b>Lưu ý.</b> {md(doi_so_bai(luu_y))}</p>
</div>'''


assert not any(re.search(r"[Bb]ài (8|1[1-8])\b|bài đổi giây|đề cuối khóa", doi_so_bai(LG[so][0] + " ".join(t for t, _ in LG[so][1]) + LG[so][2])) for so in range(8, 19))

# ---------- Phụ lục: bài 8 trên slide và mở rộng cho n có số chữ số bất kỳ ----------
MO_RONG = [
    ("Cách 1. Dùng chuỗi", 'n = input("n = ")   # giữ nguyên dạng chuỗi\nd = input("d = ")\nprint(n.count(d))',
     "`count` đếm số lần chuỗi `d` xuất hiện trong `n`. Ngắn nhất, nhưng bên trong hàm Python vẫn duyệt từng ký tự."),
    ("Cách 2. Dùng while, vẫn chỉ dùng // và %",
     'n = int(input("n = "))\nd = int(input("d = "))\ndem = 0\nwhile True:\n    dem += (n % 10 == d)   # so chữ số cuối\n    n //= 10               # bỏ chữ số cuối\n    if n == 0:\n        break\nprint(dem)',
     "Chính là bài 8 viết thành vòng lặp: mỗi vòng xử lý một chữ số. Kiểm tra điều kiện dừng ở cuối vòng để n = 0 vẫn được tính là có một chữ số."),
    ("Cách 3. Đệ quy",
     'def dem(n, d):\n    if n < 10:              # chỉ còn 1 chữ số\n        return int(n == d)\n    return (n % 10 == d) + dem(n // 10, d)\n\nn = int(input("n = "))\nd = int(input("d = "))\nprint(dem(n, d))',
     "Số lần d xuất hiện trong n = (chữ số cuối có bằng d không) + (số lần d xuất hiện trong phần còn lại)."),
]
THU_MO_RONG = [("7177", "7"), ("123456789777", "7"), ("1000", "0"), ("0", "0"), ("5", "3")]
for _, src, _ in MO_RONG:
    for n_, d_ in THU_MO_RONG:
        assert chay_ns(src, [n_, d_])[0].split("\n")[-1] == str(n_.count(d_)), (src, n_, d_)

PHU_LUC = f"""<h2 class="moi">Phần C. Mở rộng <span>(bài 8 trên lớp và trường hợp n dài tùy ý)</span></h2>
{lg_pdf(8, "Bài 8 (trên lớp).")}
<div class="lg ngat">
<p class="ten"><span class="so">Mở rộng.</span> Nếu n có số chữ số bất kỳ thì sao?</p>
<p class="de-lai">Phần này dùng kiến thức các buổi sau (vòng lặp, hàm); đọc để biết trước.</p>
<div class="hai"><div class="trai">{"".join(f'<p class="muc">{esc(t)}</p><pre>{code_pdf(src)}</pre>' for t, src, _ in MO_RONG)}</div>
<div class="phai"><p class="muc">Chạy thử</p>
<table class="bang"><tr><th>n</th><th>d</th><th>Cách 1, 2, 3</th></tr>
{"".join("<tr><td><code>" + n_ + "</code></td><td><code>" + d_ + "</code></td><td>" + " / ".join(esc(chay_ns(src, [n_, d_])[0].split(chr(10))[-1]) for _, src, _ in MO_RONG) + "</td></tr>" for n_, d_ in THU_MO_RONG)}
</table></div></div>
</div>"""

LG_HTML = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 15mm 17mm 14mm; }}
body {{ font-family: 'Liberation Serif', 'Times New Roman', serif; font-size: 11.5pt; line-height: 1.35; color: #1a1a1a; margin: 0; }}
p {{ margin: 0; }}
.dau {{ border-bottom: 1.5px solid #1F5F6B; padding-bottom: 8px; margin-bottom: 10px; }}
.tieu-de {{ font-weight: bold; font-size: 17pt; color: #1F5F6B; }}
.phu {{ font-style: italic; color: #555; }}
.yc {{ background: #F1F5F6; border-radius: 4px; padding: 7px 12px; margin-bottom: 6px; font-size: 11pt; }}
h2 {{ font-size: 13pt; font-weight: bold; color: #1F5F6B; margin: 14px 0 2px; break-after: avoid; padding-bottom: 3px; border-bottom: 1px solid #B9CBCF; }}
h2 span {{ font-weight: normal; color: #555; font-size: 11pt; }}
h2.moi {{ break-before: page; margin-top: 0; }}
.lg {{ break-inside: avoid; padding: 8px 0 10px; border-bottom: 1px dotted #C8D3D6; }}
.ten {{ font-weight: bold; font-size: 12.5pt; }}
.so {{ color: #1F5F6B; }}
.de-lai {{ color: #444; font-style: italic; margin-bottom: 6px; }}
.hai {{ display: flex; gap: 12px; align-items: flex-start; }}
.trai {{ flex: 1; }}
.phai {{ width: 56mm; flex-shrink: 0; }}
.phai ul {{ padding-left: 14px; font-size: 10.5pt; }}
.vdl.thu {{ margin-top: 6px; }}
.vdl {{ font-size: 8.5pt; color: #777; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 2px; }}
pre {{ font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 9.8pt; line-height: 1.38; margin: 0; padding: 6px 10px; background: #F1F5F6; border-radius: 4px; color: #222; white-space: pre-wrap; }}
pre i {{ color: #6b7b80; }}
pre b {{ color: #000; }}
code, .hl {{ font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 9.8pt; }}
.muc {{ font-weight: bold; color: #1F5F6B; margin-top: 7px; font-size: 11pt; }}
ol, ul {{ margin: 2px 0 0; padding-left: 22px; }}
li {{ margin: 1px 0; }}
.tay {{ margin-left: 10px; }}
.tay span {{ display: inline-block; margin-right: 12px; color: #333; white-space: nowrap; }}
.tay code {{ background: #F1F5F6; border-radius: 3px; padding: 0 4px; }}
.ghi {{ color: #666; font-style: italic; }}
.luu {{ margin-top: 6px; padding-left: 10px; border-left: 2.5px solid #1F5F6B; }}
.lg.ngat {{ break-inside: auto; }}
.hai, .bang, ol.ly li {{ break-inside: avoid; }}
.muc {{ break-after: avoid; }}
.ghi-c {{ font-size: 10.5pt; color: #333; padding-top: 4px; }}
.bang {{ border-collapse: collapse; margin-top: 4px; font-size: 10.5pt; }}
.bang th, .bang td {{ border: 1px solid #C8D3D6; padding: 2px 6px; text-align: center; }}
.bang th {{ background: #F1F5F6; font-weight: bold; }}
ol.ly li {{ margin: 3px 0; }}
</style></head><body>
<div class="dau"><p class="tieu-de">Lời giải bài tập luyện thêm – Buổi 1</p><p class="phu">Biến, nhập xuất, phép toán // và %</p></div>
<div class="yc"><p>Mỗi bài gồm chương trình mẫu, cách làm từng bước (kèm giá trị tính được với dữ liệu ở phần chạy thử) và vài dữ liệu để em tự kiểm tra lại.
Ở phần chạy thử, chữ in đậm là dữ liệu gõ vào. Đây là một cách giải; cách khác cho cùng kết quả vẫn đúng.</p></div>
<h2>Phần A. Vận dụng <span>(bài 1–5)</span></h2>
{"".join(lg_pdf(so) for so in range(9, 14))}
<h2>Phần B. Nâng cao <span>(bài 6–10)</span></h2>
{"".join(lg_pdf(so) for so in range(14, 19))}
{PHU_LUC}
</body></html>"""
(OUT / "loi-giai-bai-tap-them.html").write_text(LG_HTML)
LG_PDF = Path(__file__).parent.parent / "Loi_giai_bai_tap_them_buoi_1.pdf"
_sp.run(["timeout", "60", "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=5000",
         f"--print-to-pdf={LG_PDF}", f"file://{(OUT / 'loi-giai-bai-tap-them.html').resolve()}"], check=True, capture_output=True)
print(f"PDF lời giải luyện thêm: {LG_PDF}")
