"""Sinh bộ slide web buổi 2: Rẽ nhánh if / elif / else (theo content.js, buổi 2).

Chạy: .venv/bin/python make_buoi2_web.py <thư mục ra>
Mọi đoạn code trên slide được chạy lại ở đây; màn hình, giá trị chạy tay và đáp án câu hỏi đều lấy từ kết quả chạy thật.
Ra: ../web/buoi-2/index.html (bản web độc lập) và <thư mục ra>/project (định dạng Slides của Claude).
"""
import calendar
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from slide_kit import ARROW, CSS, FACES, chay_ns, code, esc, gia_tri, ghi_web, ic, md, num, screen

OUT = Path(sys.argv[1])
HERE = Path(__file__).parent
FOOT = '<div class="foot"><p class="ft">Buổi 2 · Rẽ nhánh if / elif / else</p><div class="pg"></div></div>'


def content(sid, title, body, notes, cls=""):
    return f'<section id="{sid}" class="content {cls}">\n<h2 class="in">{md(title)}</h2>\n{body}\n{FOOT}\n<aside>{esc(notes)}</aside>\n</section>\n'


def divider(sid, n, title, sub, notes):
    return (f'<section id="{sid}" class="dark divider" data-transition="fade">\n<div class="bignum in"><p class="bignumt">{n}</p></div>\n'
            f'<div class="col"><h1 class="in d1">{title}</h1><p class="dsub in d2">{esc(sub)}</p></div>\n<aside>{esc(notes)}</aside>\n</section>\n')


def chay(src, inputs=()):
    return chay_ns(src, list(inputs))[0]


def nhieu_lan(src, runs):
    """Màn hình của nhiều lần chạy, mỗi lần cách nhau một dòng trống."""
    return "\n\n".join(chay(src, r) for r in runs)


def bien_dich(src):
    try:
        compile(src, "<slide>", "exec")
        return ""
    except SyntaxError as e:
        return type(e).__name__


S = {}

# ---------- Mở đầu ----------
S["cover"] = f'''<section id="cover" class="dark cover" data-transition="fade">
<div class="col cover-text">
<p class="eyebrow in">PYTHON 10 BUỔI · BUỔI 2 / 10</p>
<h1 class="in d1">Rẽ nhánh</h1>
<p class="cover-sub in d2">if / elif / else và kiểm tra dữ liệu nhập</p>
<p class="cover-meta in d3">120 phút · Học đến đâu, làm bài đến đó</p>
</div>
<div class="logo in d2"><x-icon name="GitBranch"></x-icon></div>
<aside>Buổi 1 chương trình chạy thẳng từ trên xuống. Hôm nay chương trình biết chọn: làm việc này hay việc kia tùy điều kiện. Đây cũng là cách chương trình cuối khóa kiểm tra n, d và chọn chức năng trong menu.</aside>
</section>
'''

goals = [("GitBranch", "Viết `if`, `if–else` để chương trình chọn hướng xử lý"),
         ("ListChecks", "Dùng `if–elif–else` và hiểu vì sao **thứ tự** các nhánh quan trọng"),
         ("Funnel", "Ghép điều kiện bằng `and`, `or`, `not`"),
         ("ShieldCheck", "Kiểm tra n, d nhập vào có đúng yêu cầu của đề không")]
lich = [("0–15", "Chữa bài, đoán True / False", "teal"), ("15–55", "if, else, elif · bài 1–3", "dark"), ("55–65", "Nghỉ giải lao", "grey"),
        ("65–110", "and / or, kiểm tra dữ liệu · bài 4–8", "yellow"), ("110–120", "Tổng kết, giao bài", "coral")]
S["muc-tieu"] = content("muc-tieu", "Hôm nay các em sẽ làm được", f'''<div class="row grow top">
<div class="col goals">{"".join(f'<div class="goal in d{i + 1}">{ic(n)}<p class="lead">{md(t)}</p></div>' for i, (n, t) in enumerate(goals))}</div>
<div class="card sched in d2"><h3>Lịch buổi học (phút)</h3>{"".join(f'<div class="sline"><div class="sdot {c}"></div><p class="stime">{t}</p><p class="sact">{a}</p></div>' for t, a, c in lich)}</div>
</div>''', "Đọc nhanh 4 mục tiêu. Nhịp buổi học giống buổi 1: mỗi phần lý thuyết ngắn có câu hỏi kiểm tra và bài luyện ngay sau.")

# Màn hình chương trình cuối khóa: chạy thật lời giải trong ../dap-an
DE = (HERE.parent / "dap-an" / "de_cuoi_khoa.py").read_text().replace('if __name__ == "__main__":\n    main()', "main()")
_de = chay(DE, ["1", "4725", "12", "7", "0"]).split("\n")
DE_MH = "\n".join(_de[1:_de.index("Chữ số 7 xuất hiện 1 lần trong 4725") + 1])
assert "  -> Giá trị ngoài phạm vi cho phép!" in DE_MH and "Lựa chọn không hợp lệ!" in DE
noi = [("List", "Menu chọn chức năng", "Gõ `1`, `2` hay `0`: một chuỗi `if / elif / else` quyết định chạy phần nào."),
       ("ShieldCheck", "Kiểm tra dữ liệu nhập", "`d` phải từ 0 đến 9, `n` không được âm: điều kiện sai thì báo lỗi.")]
S["dich-den"] = content("dich-den", "Đích đến: chương trình cuối khóa biết chọn", f'''<div class="row grow">
<div class="col w900 in d1">{screen(DE_MH, "md", "MÀN HÌNH CHƯƠNG TRÌNH CUỐI KHÓA")}</div>
<div class="col grow">{"".join(f'<div class="card in d{i + 2}"><div class="hrow">{ic(n, "s64")}<h3 class="h3s">{h}</h3></div><p class="lead">{md(t)}</p></div>' for i, (n, h, t) in enumerate(noi))}
<div class="callout in d4">{ic("Lightbulb", "s64 yellow")}<p class="lead light">Hôm nay học viên gạch thứ ba: <b>rẽ nhánh</b>.</p></div></div>
</div>''', "Màn hình bên trái là chương trình cuối khóa chạy thật: chọn 1, nhập n = 4725, gõ nhầm d = 12 thì bị báo lỗi, nhập lại d = 7. "
    "Vòng nhập lại là buổi 3; hôm nay học phần chọn nhánh và phần kiểm tra điều kiện.", "tight")

# ---------- Phần 1: khởi động ----------
S["p-khoi-dong"] = divider("p-khoi-dong", 1, "Khởi động", "Phút 0–15 · Chữa bài về nhà, đoán True / False",
                           "Gọi 2 học sinh lên chữa hai bài về nhà của buổi 1.")

HCN = 'dai = int(input("Dài: "))\nrong = int(input("Rộng: "))\nprint(f"Chu vi: {2 * (dai + rong)}")\nprint(f"Diện tích: {dai * rong}")'
DAO3 = 'n = int(input("n = "))\nprint(n % 10 * 100 + n // 10 % 10 * 10 + n // 100)'
assert chay(HCN, ["5", "3"]).endswith("Chu vi: 16\nDiện tích: 15") and chay(DAO3, ["472"]).endswith("274") and chay(DAO3, ["120"]).endswith("21")
chua = [("Hình chữ nhật", HCN, [["5", "3"]], "Chu vi phải có ngoặc: `2 * (dai + rong)`."),
        ("Đảo ngược số có 3 chữ số", DAO3, [["472"], ["120"]], "120 đảo thành 021, nhưng số nguyên không giữ số 0 ở đầu nên in `21`.")]
S["chua-bai"] = content("chua-bai", "Chữa bài về nhà buổi 1", '<div class="row grow">' + "".join(
    f'<div class="col grow in d{i + 1}"><h3 class="h3s">{h}</h3>{code(src, "md")}{screen(nhieu_lan(src, runs), "md")}<p class="lead">{md(g)}</p></div>'
    for i, (h, src, runs, g) in enumerate(chua)) + "</div>",
    "Cho học sinh đọc code của mình trước, giáo viên chạy lại trên máy chiếu. Bài 2: hỏi lại vì sao 021 thành 21; Hàm 2 cuối khóa cũng gặp đúng chuyện này.", "tight")

TF = [("7 > 5", "7 lớn hơn 5"), ("4725 % 10 == 5", "chữ số cuối là 5"), ("3 != 3", "3 khác 3? Không"),
      ("0 <= 12 <= 9", "12 không nằm trong 0..9"), ('"5" == 5', "chuỗi khác số")]
S["doan-tf"] = content("doan-tf", "Đoán True hay False", f'''<p class="lead in d1">{md("Viết ra giấy `True` hoặc `False` cho từng dòng, rồi bấm để xem đáp án.")}</p>
<div class="col rows grow">{"".join(f'<div class="hrow2 {"band" if i % 2 == 0 else ""} in d{i % 5 + 1}">{num(i + 1)}<p class="mono-xl w640">{esc(e)}</p><div class="hrow fragment"><p class="tf {"yes" if eval(e) else "no"}">{eval(e)}</p><p class="lead">{esc(g)}</p></div></div>' for i, (e, g) in enumerate(TF))}</div>''',
    "Mỗi lần bấm hiện một đáp án. Câu 5 hay bị đoán True: \"5\" là chuỗi, 5 là số nên không bằng nhau. "
    "Mọi điều kiện trong if hôm nay đều là những biểu thức True / False như thế này.", "tight")

# ---------- Phần 2: if, else, elif ----------
S["p-if"] = divider("p-if", 2, "if, else, elif", "Phút 15–55 · Chọn hướng xử lý theo điều kiện · bài 1–3",
                    "Giáo viên gõ code, học sinh gõ theo. Hết phần này nghỉ giải lao 10 phút.")

MUA = 'mua = True\nif mua:\n    print("Mang ô")\nelse:\n    print("Đội mũ")'
assert chay(MUA) == "Mang ô" and chay(MUA.replace("True", "False")) == "Đội mũ"
S["re-nhanh"] = content("re-nhanh", "Chương trình cũng cần biết chọn", f'''<p class="lead in d1">{md("Đời thường: **nếu** trời mưa **thì** mang ô, **không thì** đội mũ. Python viết đúng như vậy.")}</p>
<div class="row grow center">
<div class="flowx in d2"><div class="cond"><p class="condt">Trời mưa?</p></div>{ARROW}
<div class="col branches"><div class="br yes"><p class="brl">True</p><p class="brt">Mang ô</p></div><div class="br no"><p class="brl">False</p><p class="brt">Đội mũ</p></div></div></div>
<div class="col grow in d3">{code(MUA, "xl")}</div>
</div>
<p class="lead in d4">{md("`if` = nếu, `else` = không thì. Mỗi lần chạy, **đúng một** trong hai nhánh được thực hiện.")}</p>''',
    "Hỏi lớp thêm vài ví dụ đời thường có nếu / không thì. Đổi mua = False rồi chạy lại để thấy nhánh còn lại.", "tight")

DAT = 'diem = int(input("Điểm: "))\nif diem >= 5:\n    print("Đạt")\nprint("Hết")'
assert chay(DAT, ["7"]).endswith("Đạt\nHết") and chay(DAT, ["3"]).endswith("Điểm: 3\nHết")
phan = [("Điều kiện", "biểu thức cho `True` hoặc `False`, như `diem >= 5`"), ("Dấu hai chấm", "bắt buộc ở cuối dòng `if`"),
        ("Thụt lề 4 dấu cách", "các dòng thụt vào là phần **thuộc** `if`")]
S["cu-phap-if"] = content("cu-phap-if", "Cú pháp lệnh if", f'''<div class="row grow">
<div class="col grow">{code(DAT, "xl in d1")}<div class="row in d2">{screen(chay(DAT, ["7"]), "grow", "NHẬP 7")}{screen(chay(DAT, ["3"]), "grow", "NHẬP 3")}</div></div>
<div class="col w600">{"".join(f'<div class="card cg in d{i + 2}"><div class="hrow">{num(i + 1)}<h3 class="h3s">{h}</h3></div><p class="lead">{md(t)}</p></div>' for i, (h, t) in enumerate(phan))}</div>
</div>''', "Chạy hai lần: nhập 7 rồi nhập 3. Dòng print(\"Hết\") không thụt lề nên luôn chạy. Trong Thonny và VS Code, gõ dấu hai chấm rồi Enter là tự thụt lề.", "tight")

TL_A = 'diem = 3\nif diem >= 5:\n    print("Đạt")\n    print("Chúc mừng!")\nprint("Hết")'
TL_B = 'diem = 3\nif diem >= 5:\n    print("Đạt")\nprint("Chúc mừng!")\nprint("Hết")'
assert chay(TL_A) == "Hết" and chay(TL_B) == "Chúc mừng!\nHết"
S["thut-le"] = content("thut-le", "Thụt lề quyết định dòng nào thuộc if", '<div class="row grow">' + "".join(
    f'<div class="col grow in d{i + 1}"><p class="lead"><b>{h}</b></p><div class="row top">{code(src, "md grow")}{screen(chay(src), "w280")}</div></div>'
    for i, (h, src) in enumerate([("“Chúc mừng!” thụt vào: thuộc if", TL_A), ("“Chúc mừng!” không thụt: luôn chạy", TL_B)])) + "</div>" +
    f'<div class="callout in d3">{ic("Warning", "s64 yellow")}<p class="lead light">{md("Chỉ khác **4 dấu cách** ở dòng 4. Python không dùng ngoặc `{ }`: thụt lề chính là ranh giới.")}</p></div>',
    "Cho học sinh chỉ ra điểm khác nhau giữa hai đoạn code trước khi xem màn hình. Quy ước: luôn dùng 4 dấu cách, không trộn dấu cách với Tab.", "tight")


# ---------- Khối lệnh: quy tắc của Python và so sánh với ngôn ngữ khác ----------
import subprocess as _sp  # noqa: E402
import tempfile as _tf  # noqa: E402

from slide_kit import hl  # noqa: E402


def loi_bd(src):
    """Tên lỗi và thông báo khi Python dịch src (rỗng nếu không lỗi)."""
    try:
        compile(src, "<slide>", "exec")
        return ""
    except SyntaxError as e:
        return f"{type(e).__name__}: {e.msg}"


def code_khoi(src, cls=""):
    """Khung code như code(), mỗi mức thụt lề tô một màu để thấy rõ khối lệnh."""
    dong = []
    for l in src.split("\n"):
        k = (len(l) - len(l.lstrip(" "))) // 4
        dong.append("".join(f'<span class="ind l{j + 1}">&#160;&#160;&#160;&#160;</span>' for j in range(k)) + hl(l[4 * k:]))
    return (f'<div class="code {cls}"><div class="dots"><div class="dot r"></div><div class="dot y"></div><div class="dot g"></div></div>'
            f'<p class="src">{"<br>".join(dong)}</p></div>')


KHOI = 'n = int(input("n = "))\nif n >= 0:\n    print("Không âm")\n    if n % 2 == 0:\n        print("Chẵn")\n    print("Hết khối mức 1")\nprint("Xong")'
assert chay(KHOI, ["4"]).split("\n")[1:] == ["Không âm", "Chẵn", "Hết khối mức 1", "Xong"] and chay(KHOI, ["-3"]).split("\n")[1:] == ["Xong"]
QT = [("Dòng mở khối kết thúc bằng `:`", "`if`, `elif`, `else` (sau này cả `while`, `for`, `def`).", 'if n > 0\n    print(n)'),
      ("Lệnh cùng khối thụt vào **bằng nhau**", "Quy ước 4 dấu cách. Lệch một dấu cách cũng là lỗi.", 'if n > 0:\n    print(n)\n   print(n)'),
      ("Thụt **ít hơn** là hết khối", "Dòng in Xong sát lề nên nằm ngoài mọi `if`.", ""),
      ("Khối không được để trống", "Chưa viết gì thì đặt tạm `pass`.", 'if n > 0:\nprint(n)')]
_qt_loi = [loi_bd("n = 1\n" + x) if x else "" for _, _, x in QT]
assert _qt_loi[0].startswith("SyntaxError") and _qt_loi[1].startswith("IndentationError: unindent") and _qt_loi[3].startswith("IndentationError: expected an indented block")
assert not loi_bd("n = 1\nif n > 0:\n    pass")
_qt_nhan = ["Thiếu : → SyntaxError", "Lệch → IndentationError", "", "Trống → IndentationError"]
_qt_html = "".join(f'<div class="qt in d{i + 2}">{num(i + 1)}<div class="col tight"><p class="lead"><b>{md(h)}</b></p><p class="small">{md(t)}</p>'
                   + (f'<p class="qtl">{esc(_qt_nhan[i])}</p>' if _qt_nhan[i] else "") + "</div></div>" for i, (h, t, _) in enumerate(QT))
S["khoi-quy-tac"] = content("khoi-quy-tac", "Quy tắc khối lệnh của Python", f'''<div class="row grow">
<div class="col w1000"><div class="hrow in d1"><span class="ind l1 key"></span><p class="small">khối của <b>if n &gt;= 0</b></p><span class="ind l2 key"></span><p class="small">khối của <b>if n % 2 == 0</b>, lồng bên trong</p></div>
<div class="row top">{code_khoi(KHOI, "md grow in d1")}<div class="col w340 in d2">{screen(chay(KHOI, ["4"]), "sm", "NHẬP 4")}{screen(chay(KHOI, ["-3"]), "sm", "NHẬP -3")}</div></div></div>
<div class="col grow">{_qt_html}</div>
</div>''', "Chỉ vào từng dải màu: mỗi dải là một khối. Khối mức 2 nằm trọn trong khối mức 1. Nhập -3: cả khối mức 1 bị bỏ qua, chỉ còn Xong. "
    "Thông báo lỗi bên phải là Python báo thật: " + " | ".join(x for x in _qt_loi if x) + ".", "tight")

CPP_IF = 'if (n % 2 == 0) {\n    cout << "Chẵn";\n} else {\n    cout << "Lẻ";\n}'
JS_IF = 'if (n % 2 === 0) {\n  console.log("Chẵn");\n} else {\n  console.log("Lẻ");\n}'
PY_IF = 'if n % 2 == 0:\n    print("Chẵn")\nelse:\n    print("Lẻ")'


def chay_cpp(than, n, canh_bao=False):
    """Biên dịch (g++ -Wall) và chạy than trong main() với n đọc từ bàn phím; trả về màn hình (và cảnh báo)."""
    with _tf.TemporaryDirectory() as d:
        f = Path(d) / "a.cpp"
        f.write_text("#include <iostream>\nusing namespace std;\nint main() {\n    int n;\n    cin >> n;\n" + "\n".join("    " + l for l in than.split("\n")) + "\n    return 0;\n}\n")
        bd = _sp.run(["g++", "-Wall", "-o", str(Path(d) / "a"), str(f)], capture_output=True, text=True, check=True)
        out = _sp.run([str(Path(d) / "a")], input=f"{n}\n", capture_output=True, text=True, check=True).stdout
    return (out, bd.stderr) if canh_bao else out


def chay_js(than, n):
    return _sp.run(["node", "-e", f"const n = {int(n)};\n{than}"], capture_output=True, text=True, check=True).stdout.strip()


for n_ in (7, 10, -4):
    _ky_vong = "Chẵn" if n_ % 2 == 0 else "Lẻ"
    assert chay("n = " + str(n_) + "\n" + PY_IF) == _ky_vong == chay_cpp(CPP_IF, n_) == chay_js(JS_IF, n_), n_
NN = [("Python", PY_IF), ("C++", CPP_IF), ("JavaScript", JS_IF)]
BANG_KHOI = [("Đánh dấu khối", ["Thụt lề và dấu :", "{ }", "{ }", "begin … end"]),
             ("Điều kiện của if", ["Không cần ( )", "Bắt buộc ( )", "Bắt buộc ( )", "Không cần ( ), thêm then"]),
             ("Kết thúc một lệnh", ["Xuống dòng", "Dấu ;", "Dấu ; (bỏ được)", "Dấu ;"]),
             ("Thụt lề", ["Bắt buộc, là cú pháp", "Tùy ý, chỉ để dễ đọc", "Tùy ý, chỉ để dễ đọc", "Tùy ý, chỉ để dễ đọc"])]
_nn_html = "".join(f'<div class="col tight grow in d{i + 1}"><p class="lead"><b>{t}</b></p>{code(src, "sm")}</div>' for i, (t, src) in enumerate(NN))
_bk_html = ('<div class="th"></div>' + "".join(f'<div class="th {"pyc" if j == 0 else ""}"><p class="tht">{n}</p></div>' for j, n in enumerate(["Python", "C++, Java", "JavaScript", "Pascal"]))
            + "".join(f'<div class="td lbl-c {"alt" if r % 2 else ""}"><p class="tcell"><b>{h}</b></p></div>'
                      + "".join(f'<div class="td {"alt" if r % 2 else ""} {"pyc" if j == 0 else ""}"><p class="tcell">{esc(v)}</p></div>' for j, v in enumerate(vs))
                      for r, (h, vs) in enumerate(BANG_KHOI)))
S["khoi-so-sanh"] = content("khoi-so-sanh", "Khối lệnh trong các ngôn ngữ khác", f'''<div class="row">{_nn_html}</div>
<div class="tbl tsm in d4">{_bk_html}</div>''',
    "Ba đoạn code làm cùng một việc: in Chẵn hoặc Lẻ; cả ba đã được chạy thử với n = 7, 10, -4 và cho cùng kết quả. "
    "C++, Java, JavaScript dùng ngoặc nhọn { } để gom khối; Pascal dùng begin … end. Python bỏ hết các ký hiệu đó, dùng chính thụt lề. "
    "JavaScript dùng === để so sánh, không cần học ở khóa này.", "tight")

CPP_LUA = 'int n = 3;\nif (n > 5)\n    cout << "A" << endl;\n    cout << "B" << endl;'
PY_LUA = 'n = 3\nif n > 5:\n    print("A")\n    print("B")'
_cpp_out, _cpp_cb = chay_cpp(CPP_LUA.replace("int n = 3;", "n = 3;"), 0, True)
assert _cpp_out.strip() == "B" and chay(PY_LUA) == "" and "misleading-indentation" in _cpp_cb, (_cpp_out, _cpp_cb)
_dl = [("C++", CPP_LUA, _cpp_out.strip(), "Không có `{ }` thì `if` chỉ giữ **một** lệnh ngay sau nó. Dòng in B trông như ở trong `if` nhưng thật ra ở ngoài."),
       ("Python", PY_LUA, chay(PY_LUA), "Hai dòng thụt vào bằng nhau nên **cả hai** thuộc `if`. 3 > 5 sai nên không in gì.")]
_dl_html = "".join(f'<div class="col grow in d{i + 1}"><p class="lead"><b>{t}</b></p><div class="row top">{code(src, "md grow")}{screen(o or "(không in gì)", "w280", "MÀN HÌNH")}</div><p class="lead">{md(g)}</p></div>'
                   for i, (t, src, o, g) in enumerate(_dl))
S["khoi-danh-lua"] = content("khoi-danh-lua", "Cùng cách thụt lề, hai ngôn ngữ hiểu khác nhau", f'''<div class="row grow">{_dl_html}</div>
<div class="callout in d3">{ic("Lightbulb", "s64 yellow")}<p class="lead light">{md("Trong Python, code **trông** thế nào thì **chạy** thế ấy. Với C++, trình biên dịch `g++ -Wall` phải cảnh báo riêng lỗi này: thụt lề gây hiểu lầm.")}</p></div>''',
    "Code C++ đã được biên dịch và chạy thật: in B. g++ -Wall báo cảnh báo misleading-indentation (thụt lề gây hiểu lầm). "
    "Lỗi kiểu này từng gây ra lỗ hổng bảo mật thật trong phần mềm của Apple năm 2014 (lỗi goto fail). Python tránh được vì thụt lề chính là cú pháp.", "tight")


TUOI = 'tuoi = int(input("Tuổi: "))\nif tuoi >= 18:\n    print("Đủ tuổi thi bằng lái")\nelse:\n    print("Chưa đủ tuổi")'
assert chay(TUOI, ["20"]).endswith("Đủ tuổi thi bằng lái") and chay(TUOI, ["15"]).endswith("Chưa đủ tuổi")
S["if-else"] = content("if-else", "if – else: chọn một trong hai", f'''<div class="row grow">
<div class="col grow">{code(TUOI, "xl in d1")}<div class="row in d2">{screen(chay(TUOI, ["20"]), "grow", "NHẬP 20")}{screen(chay(TUOI, ["15"]), "grow", "NHẬP 15")}</div></div>
<div class="col w600">
<div class="card in d2"><div class="hrow">{ic("Signpost", "s64")}<h3 class="h3s">else không có điều kiện</h3></div><p class="lead">{md("`else` chạy khi điều kiện của `if` là `False`. Viết `else tuoi < 18:` là **sai cú pháp**.")}</p></div>
<div class="card in d3"><div class="hrow">{ic("Check", "s64")}<h3 class="h3s">Luôn đúng một nhánh</h3></div><p class="lead">Không bao giờ cả hai nhánh cùng chạy, cũng không bao giờ cả hai cùng bỏ qua.</p></div>
</div></div>''', "Bài 1 trên lớp (chẵn, lẻ) dùng đúng mẫu if – else này. Hỏi: muốn in Chẵn khi nào? Khi n chia 2 dư 0.", "tight")
assert bien_dich('tuoi = 1\nif tuoi >= 18:\n    pass\nelse tuoi < 18:\n    pass') == "SyntaxError"

NHIET = 't = int(input("Nhiệt độ: "))\nif t < 15:\n    print("Lạnh")\nelif t < 25:\n    print("Mát")\nelse:\n    print("Nóng")'
_t = chay_ns(NHIET, ["20"])
assert _t[0].endswith("Mát") and chay(NHIET, ["10"]).endswith("Lạnh") and chay(NHIET, ["30"]).endswith("Nóng")
_xet, _gap = [], False
for dk in ["t < 15", "t < 25", "else"]:
    if _gap:
        _xet.append((dk, "—", "bỏ qua, không xét nữa", "skip"))
    elif dk == "else":
        _xet.append((dk, "—", "chạy nhánh else", "run"))
    else:
        v = eval(dk, _t[1])
        _gap = v
        _xet.append((dk, str(v), "chạy nhánh này, in Mát" if v else "bỏ qua", "run" if v else "off"))
assert [x[3] for x in _xet] == ["off", "run", "skip"]
S["elif"] = content("elif", "if – elif – else: nhiều hơn hai hướng", f'''<div class="row grow">
<div class="col w760">{code(NHIET, "in d1")}{screen(_t[0], "in d2")}</div>
<div class="col grow">
<p class="lead in d2">{md("Với `t = 20`, Python xét **từ trên xuống**:")}</p>
{"".join(f'<div class="xet {k} in d{i + 2}"><p class="mono-m xd">{esc(dk)}</p><p class="mono-m xv">{v}</p><p class="lead">{esc(kq)}</p></div>' for i, (dk, v, kq, k) in enumerate(_xet))}
<p class="lead in d5">{md("Gặp điều kiện **đúng đầu tiên** thì chạy nhánh đó rồi **bỏ qua tất cả** các nhánh còn lại.")}</p>
</div></div>''', "elif là viết tắt của else if. Có thể có bao nhiêu elif cũng được, else ở cuối thì không bắt buộc. Cho học sinh thử t = 15: t < 15 là False, t < 25 là True nên in Mát.", "tight")

GIAM_SAI = 'tong = 600\nif tong >= 200:\n    giam = 10\nelif tong >= 500:\n    giam = 20\nelse:\n    giam = 0\nprint(f"Giảm {giam}%")'
GIAM_DUNG = 'tong = 600\nif tong >= 500:\n    giam = 20\nelif tong >= 200:\n    giam = 10\nelse:\n    giam = 0\nprint(f"Giảm {giam}%")'
assert chay(GIAM_SAI) == "Giảm 10%" and chay(GIAM_DUNG) == "Giảm 20%"
S["thu-tu"] = content("thu-tu", "Thứ tự các nhánh quyết định kết quả", f'''<p class="lead in d1">{md("Cửa hàng: mua từ 500 nghìn giảm 20%, từ 200 nghìn giảm 10%. Khách mua **600** nghìn.")}</p>
<div class="row grow">{"".join(f'<div class="col grow in d{i + 2}"><div class="hrow">{ic(n, "s48 " + m)}<p class="lead {m}-t"><b>{h}</b></p></div><div class="row top">{code(src, "sm grow")}{screen(chay(src), "w240")}</div></div>' for i, (n, m, h, src) in enumerate([("Warning", "coral", "Xét 200 trước: sai", GIAM_SAI), ("Check", "green", "Xét 500 trước: đúng", GIAM_DUNG)]))}</div>
<div class="callout in d4">{ic("Key", "s64 yellow")}<p class="lead light">{md("Với `>=`, xếp mức **cao nhất lên trước**: 600 >= 200 đúng ngay nên nhánh 500 không được xét.")}</p></div>''',
    "Đây là lỗi hay gặp nhất của buổi 2. Bài 3 xếp loại điểm sẽ gặp lại đúng lỗi này nếu xếp >= 5 trước >= 8.", "tight")


# ---------- Vì sao cần elif; else if ở ngôn ngữ khác; toán tử 3 ngôi ----------
def _gioi_han_thut_le():
    """Số tầng thụt lề tối đa Python cho phép (thử dịch if lồng nhau sâu dần)."""
    k = 1
    while True:
        src = "".join(" " * i + "if True:\n" for i in range(k)) + " " * k + "pass\n"
        try:
            compile(src, "<t>", "exec")
        except IndentationError:
            return k - 1
        k += 1


GIOI_HAN_TL = _gioi_han_thut_le()
BAC_THANG = 't = 20\nif t < 15:\n    print("Lạnh")\nelse:\n    if t < 25:\n        print("Mát")\n    else:\n        print("Nóng")'
PHANG = 't = 20\nif t < 15:\n    print("Lạnh")\nelif t < 25:\n    print("Mát")\nelse:\n    print("Nóng")'
for t_ in (10, 20, 30):
    assert chay(BAC_THANG.replace("t = 20", f"t = {t_}")) == chay(PHANG.replace("t = 20", f"t = {t_}")) == ("Lạnh" if t_ < 15 else "Mát" if t_ < 25 else "Nóng")
_ba_cot = [("Warning", "coral", "Không có elif: lồng if vào else", code_khoi(BAC_THANG, "md")),
           ("Check", "green", "Có elif: các nhánh thẳng hàng", code_khoi(PHANG, "md"))]
S["elif-vi-sao"] = content("elif-vi-sao", "Vì sao Python phải có elif?", f'''<div class="row grow">{"".join(
    f'<div class="col grow in d{i + 1}"><div class="hrow">{ic(n, "s48 " + m)}<p class="lead {m}-t"><b>{h}</b></p></div>{c}</div>' for i, (n, m, h, c) in enumerate(_ba_cot))}</div>
<div class="callout in d3">{ic("Key", "s64 yellow")}<p class="lead light">{md(f"`elif` là `else` + `if` viết gộp: nghĩa **y hệt** bên trái, nhưng không phải thụt thêm. Thêm mỗi nhánh, bên trái lại sâu thêm một tầng; Python chỉ cho tối đa **{GIOI_HAN_TL} tầng**.")}</p></div>''',
    f"Hai chương trình in giống nhau với mọi t (đã chạy thử t = 10, 20, 30). Dải màu cho thấy bên trái mỗi nhánh mới lại thụt sâu hơn. "
    f"Giới hạn {GIOI_HAN_TL} tầng là Python báo thật: IndentationError: too many levels of indentation. "
    "Bên trong, Python vẫn lưu elif thành if nằm trong else; vì vậy 1000 elif là 1000 tầng lồng nhau và một số trang chạy Python online báo RecursionError.", "tight")

# Đo bằng đúng hai chương trình trong vi-du/so-sanh-if
VD = HERE.parent / "vi-du" / "so-sanh-if"


def _do(ten, n):
    out = _sp.run([sys.executable, str(VD / ten)], input=f"{n}\n", capture_output=True, text=True, check=True).stdout
    so = [l.split(":")[-1].strip() for l in out.strip().split("\n")]
    return int(so[0]), int(so[1]), float(so[2].split()[0])


_so_nhanh = (VD / "if_elif.py").read_text().count("kt(n >")
assert _so_nhanh == (VD / "if_rieng_le.py").read_text().count("kt(n >")
DO = [(ten, nh, n, *_do(f, n)) for ten, nh, f in [("elif", "if / elif", "if_elif.py"), ("if", "if riêng lẻ", "if_rieng_le.py")] for n in (1, 5000)]
assert [d[3:5] for d in DO] == [(1, 1), (1, 1), (_so_nhanh, 1), (_so_nhanh, _so_nhanh)], DO
_doan = {"elif": "if kt(n > 0):\n    khoi += 1\nelif kt(n > 1):\n    khoi += 1",
         "if": "if kt(n > 0):\n    khoi += 1\nif kt(n > 1):\n    khoi += 1"}
_hang_do = "".join(f'<div class="td lbl-c {"alt" if r % 2 else ""}"><p class="tcell"><b>{nh}</b></p></div>'
                   + "".join(f'<div class="td {"alt" if r % 2 else ""}"><p class="tcell">{v}</p></div>' for v in [f"n = {n}", f"<b>{kt_}</b>", f"<b>{kh}</b>", f"{gi:.3f} giây".replace(".", ",")])
                   for r, (_, nh, n, kt_, kh, gi) in enumerate(DO))
S["elif-do"] = content("elif-do", f"Đo thử: {_so_nhanh} nhánh elif và {_so_nhanh} if riêng lẻ", f'''<div class="row">{"".join(
    f'<div class="col tight grow in d{i + 1}"><p class="lead"><b>{t}</b></p>{code(_doan[k], "sm")}</div>' for i, (k, t) in enumerate([("elif", f"if_elif.py: if rồi {_so_nhanh - 1} elif"), ("if", f"if_rieng_le.py: {_so_nhanh} if riêng")]))}</div>
<div class="tbl tsm in d3"><div class="th"><p class="tht">Cách viết</p></div>{"".join(f'<div class="th"><p class="tht">{h}</p></div>' for h in ["Nhập", "Điều kiện đã xét", "Khối đã chạy", "Chạy 10 000 lần"])}{_hang_do}</div>
<div class="hrow in d4">{ic("Lightbulb", "s48 yellow")}<p class="lead">{md("`elif` gặp nhánh đúng là **dừng**. Các `if` riêng lẻ thì nhánh nào cũng **xét**, nhánh nào đúng cũng **chạy**: chậm hơn, và có thể ra kết quả khác.")}</p></div>''',
    f"Số liệu là chạy thật hai file trong thư mục vi-du/so-sanh-if lúc dựng slide (thời gian thay đổi theo máy). Hàm kt đếm số lần một điều kiện được xét. "
    f"Nhập 1: chỉ điều kiện đầu đúng, kết quả giống nhau nhưng bản if riêng vẫn xét đủ {_so_nhanh} điều kiện. "
    f"Nhập 5000: mọi điều kiện đều đúng, bản if riêng chạy cả {_so_nhanh} khối. Cho học sinh tự chạy hai file này.", "tight")

CPP_ELIF = 'int t = 20;\nif (t < 15) {\n    cout << "Lạnh";\n} else if (t < 25) {\n    cout << "Mát";\n} else {\n    cout << "Nóng";\n}'
JS_ELIF = 'const t = 20;\nif (t < 15) {\n  console.log("Lạnh");\n} else if (t < 25) {\n  console.log("Mát");\n} else {\n  console.log("Nóng");\n}'
BASH_ELIF = 't=20\nif [ $t -lt 15 ]; then echo Lạnh\nelif [ $t -lt 25 ]; then echo Mát\nelse echo Nóng\nfi'
PERL_ELIF = 'my $t = 20;\nif ($t < 15) { print "Lạnh" }\nelsif ($t < 25) { print "Mát" }\nelse { print "Nóng" }'
for t_ in (10, 20, 30):
    _kv = "Lạnh" if t_ < 15 else "Mát" if t_ < 25 else "Nóng"
    assert chay(PHANG.replace("t = 20", f"t = {t_}")) == _kv
    assert chay_cpp(CPP_ELIF.replace("t = 20", f"t = {t_}"), 0) == _kv
    assert chay_js(JS_ELIF.replace("t = 20", f"t = {t_}"), 0) == _kv
    assert _sp.run(["bash", "-c", BASH_ELIF.replace("t=20", f"t={t_}")], capture_output=True, text=True, check=True).stdout.strip() == _kv
    assert _sp.run(["perl", "-e", PERL_ELIF.replace("= 20", f"= {t_}")], capture_output=True, text=True, check=True).stdout.strip() == _kv
TU_ELIF = [("elif", "Python, Bash"), ("else if", "C, C++, Java, JavaScript, C#, Pascal"), ("elsif", "Ruby, Perl"), ("elseif", "PHP")]
S["else-if-nn"] = content("else-if-nn", "else if trong các ngôn ngữ khác", f'''<div class="row">{"".join(
    f'<div class="col tight grow in d{i + 1}"><p class="lead"><b>{t}</b></p>{code(src, "sm")}</div>' for i, (t, src) in enumerate([("Python", PHANG), ("C++", CPP_ELIF), ("JavaScript", JS_ELIF)]))}</div>
<div class="row in d4">{"".join(f'<div class="tile tw grow"><p class="small"><span class="mono-m"><b>{esc(k)}</b></span>&#160;&#160;{esc(nn)}</p></div>' for k, nn in TU_ELIF)}</div>
<div class="hrow in d5">{ic("Key", "s48 yellow")}<p class="lead">{md("C++: `else if` chỉ là `else` + một lệnh `if`, không cần từ mới. Python: sau `else:` phải **xuống dòng, thụt lề**, nên cần từ riêng `elif`.")}</p></div>''',
    "Python, C++, JavaScript, Bash, Perl đã được chạy thử với t = 10, 20, 30 và cho cùng kết quả (Lạnh, Mát, Nóng). PHP và Ruby không có trên máy dựng slide nên chưa chạy thử. "
    "Ý chính: ngôn ngữ dùng { } thì else if tự nhiên có sẵn; Python dùng thụt lề nên cần một từ khóa riêng để các nhánh thẳng hàng. Bash cũng dùng elif.", "tight")

N3 = 'n = 7\nif n % 2 == 0:\n    kq = "Chẵn"\nelse:\n    kq = "Lẻ"\nprint(kq)'
N3_1 = 'n = 7\nkq = "Chẵn" if n % 2 == 0 else "Lẻ"\nprint(kq)'
for n_ in (7, 10, -4, 0):
    assert chay(N3.replace("n = 7", f"n = {n_}")) == chay(N3_1.replace("n = 7", f"n = {n_}")) == ("Chẵn" if n_ % 2 == 0 else "Lẻ")
assert bien_dich('kq = "Chẵn" if True') == "SyntaxError"
NGOI = [("1 ngôi", "-n", "1 toán hạng"), ("2 ngôi", "a + b", "2 toán hạng"), ("3 ngôi", "x if dk else y", "3 toán hạng")]
assert eval("-n", {"n": 5}) == -5 and eval("a + b", {"a": 2, "b": 3}) == 5 and eval("x if dk else y", {"x": 1, "dk": False, "y": 2}) == 2
_giai_phau = [("gt", '"Chẵn"', "giá trị khi đúng"), ("dk", "if n % 2 == 0", "điều kiện"), ("gs", 'else "Lẻ"', "giá trị khi sai")]
S["ba-ngoi"] = content("ba-ngoi", "Toán tử 3 ngôi: if – else gọn trong một dòng", f'''<div class="row top">
<div class="col tight grow in d1"><p class="lead"><b>if – else: 5 dòng</b></p>{code(N3, "sm")}</div>
<div class="col tight grow in d2"><p class="lead"><b>Toán tử 3 ngôi: 1 dòng</b></p>{code(N3_1, "sm")}{screen(chay(N3_1), "sm", "CẢ HAI ĐỀU IN")}</div></div>
<div class="gp in d3">{"".join(f'<div class="col tight gp-{k}"><p class="mono-xl">{esc(c)}</p><p class="small">{t}</p></div>' for k, c, t in _giai_phau)}</div>
<div class="row in d4">{"".join(f'<div class="tile tw grow"><p class="small"><b>{a}</b>: {c}</p><p class="mono-m"><b>{esc(b)}</b></p></div>' for a, b, c in NGOI)}
<div class="tile tw grow bad2"><p class="small"><b>Bắt buộc có else</b></p><p class="small">{md("Thiếu `else` → **SyntaxError**")}</p></div></div>''',
    "Đọc to dòng 1: lấy Chẵn nếu n chia hết cho 2, không thì lấy Lẻ. Toán tử 3 ngôi dùng để chọn một trong hai giá trị. "
    "Gọi là 3 ngôi vì nó cần 3 thành phần: giá trị khi đúng, điều kiện, giá trị khi sai (dấu - trước n cần 1, dấu + cần 2). "
    "Chỉ dùng khi chọn giá trị đơn giản; có nhiều việc phải làm thì viết if – else đầy đủ. Đã chạy thử n = 7, 10, -4, 0: hai cách cho cùng kết quả.", "tight")

CPP_3 = 'string kq = (n % 2 == 0) ? "Chẵn" : "Lẻ";\ncout << kq;'
JS_3 = 'const kq = n % 2 === 0 ? "Chẵn" : "Lẻ";\nconsole.log(kq);'
PY_3 = 'kq = "Chẵn" if n % 2 == 0 else "Lẻ"\nprint(kq)'
PY_3L = 'kq = "Âm" if n < 0 else "Không" if n == 0 else "Dương"'
CPP_3L = 'string kq = n < 0 ? "Âm" : n == 0 ? "Không" : "Dương";'
for n_ in (7, 10, -4, 0):
    assert chay(f"n = {n_}\n" + PY_3) == chay_cpp(CPP_3, n_) == chay_js(JS_3, n_) == ("Chẵn" if n_ % 2 == 0 else "Lẻ")
    _kv = "Âm" if n_ < 0 else "Không" if n_ == 0 else "Dương"
    assert chay(f"n = {n_}\n{PY_3L}\nprint(kq)") == chay_cpp(CPP_3L + "\ncout << kq;", n_) == _kv
BANG_3 = [("Python", "a if dk else b", "giá trị → điều kiện → giá trị"),
          ("C, C++, Java, JavaScript", "dk ? a : b", "điều kiện → giá trị → giá trị"),
          ("Pascal", "Không có", "dùng if … then … else")]
_b3 = ("".join(f'<div class="th"><p class="tht">{h}</p></div>' for h in ["Ngôn ngữ", "Cách viết", "Thứ tự đọc"])
       + "".join(f'<div class="td {"alt" if r % 2 else ""} {"pyc" if r == 0 else ""}"><p class="tcell"><b>{nn}</b></p></div>'
                 f'<div class="td {"alt" if r % 2 else ""} {"pyc" if r == 0 else ""}"><p class="{"mono-s" if r < 2 else "tcell"}"><b>{esc(c)}</b></p></div>'
                 f'<div class="td {"alt" if r % 2 else ""} {"pyc" if r == 0 else ""}"><p class="tcell">{esc(t)}</p></div>' for r, (nn, c, t) in enumerate(BANG_3)))
S["ba-ngoi-nn"] = content("ba-ngoi-nn", "Toán tử 3 ngôi trong các ngôn ngữ khác", f'''<div class="row grow">
<div class="col w820">{"".join(f'<div class="col tight in d{i + 1}"><p class="lead"><b>{t}</b></p>{code(src, "sm")}</div>' for i, (t, src) in enumerate([("Python", PY_3), ("C++", CPP_3), ("JavaScript", JS_3)]))}</div>
<div class="col grow"><div class="tbl t3n in d4">{_b3}</div>
<div class="callout in d5">{ic("Lightbulb", "s64 yellow")}<p class="lead light">{md("Python cố ý đặt **giá trị lên trước** để đọc như câu nói: lấy Chẵn nếu n chẵn, không thì Lẻ.")}</p></div>
<p class="small in d5">{md("Lồng nhiều mức thì khó đọc: khi đó dùng `if – elif – else`.")}</p></div>
</div>''',
    "Cả ba ngôn ngữ đã chạy thử với n = 7, 10, -4, 0. Ví dụ lồng một mức (nếu học sinh hỏi): Python " + PY_3L + " ; C++ " + CPP_3L + " Cả hai đã chạy thử, in Âm, Không, Dương đúng. "
    "Dấu ? và : là cách viết của C từ những năm 1970, các ngôn ngữ sau học theo. Python thêm toán tử này năm 2006 (Python 2.5) và chọn cách viết bằng chữ if, else. "
    "Pascal chuẩn không có toán tử 3 ngôi.", "tight")


# ---------- Bài tập trên lớp ----------
# so: (sao, nối tới đề, tên, mô tả, lời giải, [các lần chạy mẫu], gợi ý)
BAI = {
    1: (1, False, "Chẵn hay lẻ", "Nhập số nguyên n, in `Chẵn` hoặc `Lẻ`.",
        'n = int(input("n = "))\nif n % 2 == 0:\n    print("Chẵn")\nelse:\n    print("Lẻ")', [["7"], ["10"]], ""),
    2: (1, False, "Lớn nhất trong 3 số", "Nhập 3 số nguyên a, b, c; in số lớn nhất, **không dùng** `max`.",
        'a = int(input("a = "))\nb = int(input("b = "))\nc = int(input("c = "))\nlon = a\nif b > lon:\n    lon = b\nif c > lon:\n    lon = c\nprint("Lớn nhất:", lon)',
        [["7", "12", "5"]], "Tạm coi a lớn nhất, rồi so lần lượt với b và c."),
    3: (1, False, "Xếp loại", "Nhập điểm; xếp loại: từ 8 là Giỏi, từ 6.5 là Khá, từ 5 là Trung bình, còn lại là Yếu.",
        'diem = float(input("Điểm: "))\nif diem >= 8:\n    print("Giỏi")\nelif diem >= 6.5:\n    print("Khá")\nelif diem >= 5:\n    print("Trung bình")\nelse:\n    print("Yếu")',
        [["7.5"], ["9"]], "Điểm có thể lẻ như 7.5 nên dùng `float()`. Xét từ mức cao xuống."),
    4: (2, True, "Kiểm tra chữ số d", "Nhập d; in `Hợp lệ` nếu `0 <= d <= 9`, ngược lại in `d phải là một chữ số từ 0 đến 9`.",
        'd = int(input("d = "))\nif 0 <= d <= 9:\n    print("Hợp lệ")\nelse:\n    print("d phải là một chữ số từ 0 đến 9")', [["7"], ["12"]], ""),
    5: (2, True, "Kiểm tra n", "Nhập n. Nếu n < 0 in `n phải >= 0`; nếu 0 <= n < 10 in `n quá nhỏ cho chức năng 2`; còn lại in `OK`.",
        'n = int(input("n = "))\nif n < 0:\n    print("n phải >= 0")\nelif n < 10:\n    print("n quá nhỏ cho chức năng 2")\nelse:\n    print("OK")',
        [["-5"], ["7"], ["4725"]], "Ba trường hợp: `if`, `elif`, `else`."),
    6: (2, True, "Menu một lần", "In menu `1. Chào`, `2. Bình phương`, `0. Thoát`; nhập lựa chọn rồi xử lý. Nhập sai in `Lựa chọn không hợp lệ`.",
        'print("1. Chào")\nprint("2. Bình phương")\nprint("0. Thoát")\nchon = input("Chọn: ")\nif chon == "1":\n    print("Xin chào!")\nelif chon == "2":\n    x = int(input("x = "))\n    print("Bình phương:", x * x)\nelif chon == "0":\n    print("Tạm biệt!")\nelse:\n    print("Lựa chọn không hợp lệ")',
        [["2", "5"]], ""),
    7: (3, True, "d ở hàng nào?", "Nhập số có 3 chữ số và chữ số d; in d xuất hiện ở những hàng nào (trăm, chục, đơn vị), hoặc `Không xuất hiện`.",
        'n = int(input("n = "))\nd = int(input("d = "))\ntram = n // 100\nchuc = n // 10 % 10\ndv = n % 10\nif tram == d:\n    print("Hàng trăm")\nif chuc == d:\n    print("Hàng chục")\nif dv == d:\n    print("Hàng đơn vị")\nif tram != d and chuc != d and dv != d:\n    print("Không xuất hiện")',
        [["474", "4"]], "d có thể ở nhiều hàng cùng lúc."),
    8: (3, False, "Năm nhuận", "Nhập năm; in `Năm nhuận` nếu năm chia hết cho 400, hoặc chia hết cho 4 nhưng không chia hết cho 100; ngược lại in `Không nhuận`.",
        'nam = int(input("Năm: "))\na = nam % 400 == 0\nb = nam % 4 == 0 and nam % 100 != 0\nif a or b:\n    print("Năm nhuận")\nelse:\n    print("Không nhuận")',
        [["2024"], ["1900"]], "Ghép điều kiện bằng `or` và `and`."),
}
MAN_HINH = {so: nhieu_lan(b[4], b[5]) for so, b in BAI.items()}

# Lời giải phải đúng cả ngoài ví dụ trên slide
_cuoi = lambda so, vao: chay(BAI[so][4], vao).split("\n")[-1]  # noqa: E731
assert all(_cuoi(1, [str(n)]) == ("Chẵn" if n % 2 == 0 else "Lẻ") for n in range(-6, 7))
assert all(_cuoi(2, list(map(str, t))) == f"Lớn nhất: {max(t)}" for t in [(5, 5, 5), (1, 2, 3), (3, 2, 1), (2, 3, 1), (-1, -5, -3), (4, 9, 9)])
_xl = lambda d: "Giỏi" if d >= 8 else "Khá" if d >= 6.5 else "Trung bình" if d >= 5 else "Yếu"  # noqa: E731
assert all(_cuoi(3, [str(d)]) == _xl(d) for d in [0, 4.9, 5, 6.4, 6.5, 7.9, 8, 10])
assert all(_cuoi(4, [str(d)]) == ("Hợp lệ" if 0 <= d <= 9 else "d phải là một chữ số từ 0 đến 9") for d in range(-3, 14))
assert [_cuoi(5, [str(n)]) for n in (-1, 0, 9, 10, 4725)] == ["n phải >= 0", "n quá nhỏ cho chức năng 2", "n quá nhỏ cho chức năng 2", "OK", "OK"]
assert [_cuoi(6, v) for v in (["1"], ["0"], ["abc"], ["2", "-3"])] == ["Xin chào!", "Tạm biệt!", "Lựa chọn không hợp lệ", "Bình phương: 9"]
for n in range(100, 1000, 7):
    for d in range(10):
        hang = [h for h, c in zip(["Hàng trăm", "Hàng chục", "Hàng đơn vị"], f"{n:03d}") if int(c) == d]
        assert chay(BAI[7][4], [str(n), str(d)]).split("\n")[2:] == (hang or ["Không xuất hiện"]), (n, d)
assert all(_cuoi(8, [str(y)]) == ("Năm nhuận" if calendar.isleap(y) else "Không nhuận") for y in range(1, 3001))
# Bài 7 mà dùng elif thì sai với 474 (chỉ in một hàng): lý do phải dùng các if riêng
assert chay(BAI[7][4].replace("if chuc", "elif chuc").replace("if dv", "elif dv"), ["474", "4"]).split("\n")[2:] == ["Hàng trăm"]
assert [l for l in MAN_HINH[7].split("\n")][2:] == ["Hàng trăm", "Hàng đơn vị"]


def meta(sao, de):
    return ('<div class="meta">' + "".join('<x-icon name="Star" class="star"></x-icon>' for _ in range(sao)) +
            ('<p class="pill">→ Đề</p>' if de else "") + "</div>")


def the_bai(so, i):
    sao, de, ten, mo_ta, _, _, gy = BAI[so]
    return (f'<div class="card ex grow in d{i + 2}"><div class="hrow">{num(so)}<h3>{ten}</h3>{meta(sao, de)}</div>'
            f'<p class="lead">{md(mo_ta)}</p>{f"<p class=\"lead gy\">{md("Gợi ý: " + gy)}</p>" if gy else ""}<div class="grow"></div>'
            f'{screen(MAN_HINH[so], "white", "MÀN HÌNH MẪU")}</div>')


def luyen(sid, tieu, phut, so_bai, ghi):
    return (f'<section id="{sid}" class="content tight luyen">\n<p class="eyebrow ex-eb in">LUYỆN TẬP · KHOẢNG {phut} PHÚT</p>\n'
            f'<h2 class="in d1">{tieu}</h2>\n<div class="row grow">{"".join(the_bai(so, i) for i, so in enumerate(so_bai))}</div>\n{FOOT}\n'
            f'<aside>{esc(ghi + " " + " ".join(f"Bài {so}: " + BAI[so][4].replace(chr(10), " ; ") for so in so_bai))}</aside>\n</section>\n')


SAO = "Một sao: ai cũng phải làm xong. Hai sao: vận dụng. Ba sao: thử thách. Nhãn Đề: nối thẳng tới đề cuối khóa, không được bỏ qua."
LUYEN = {
    "bai-1-2": luyen("bai-1-2", "Bài 1–2: if – else", 10, [1, 2], SAO + " Bài 2 không dùng max: đây là cách máy tính tìm số lớn nhất bên trong hàm max."),
    "bai-3": luyen("bai-3", "Bài 3: if – elif – else", 8, [3], "Đi một vòng xem ai xếp >= 5 trước >= 8. Thử với 9 và với 6.5 (đúng mốc Khá)."),
    "bai-4-5": luyen("bai-4-5", "Bài 4–5: kiểm tra dữ liệu nhập", 10, [4, 5], "Hai thông báo này dùng lại trong chương trình cuối khóa. Bài 5 thử cả ba trường hợp: -5, 7, 4725."),
    "bai-6-7": luyen("bai-6-7", "Bài 6–7: menu, nhiều if riêng", 15, [6, 7], "Bài 6 là khung menu của đề, buổi 3 sẽ bọc trong vòng lặp. Bài 7: hỏi vì sao không dùng elif."),
    "bai-8": luyen("bai-8", "Bài 8: thử thách", 8, [8], "Ai xong sớm thử thêm: 2000 nhuận, 1900 không nhuận, 2023 không nhuận."),
}

# ---------- Phạm vi của biến ----------
import builtins as _bi  # noqa: E402
import contextlib as _cl  # noqa: E402
import io as _io  # noqa: E402


def chay_loi(src, inputs=()):
    """Như chay() nhưng không dừng khi lỗi: trả về (màn hình, dòng lỗi 'NameError: ...' hoặc '')."""
    feed, buf = iter(inputs), _io.StringIO()

    def go(prompt=""):
        v = next(feed)
        buf.write(f"{prompt}{v}\n")
        return v

    cu, _bi.input = _bi.input, go
    try:
        with _cl.redirect_stdout(buf):
            exec(compile(src, "<slide>", "exec"), {})
        loi = ""
    except Exception as e:  # noqa: BLE001
        loi = f"{type(e).__name__}: {e}"
    finally:
        _bi.input = cu
    return buf.getvalue().rstrip("\n"), loi


def screen_loi(src, inputs, cls="", nhan="MÀN HÌNH"):
    out, loi = chay_loi(src, inputs)
    dong = [esc(l).replace(" ", "&#160;") for l in out.split("\n") if l] + ([f'<span class="err">{esc(loi)}</span>'] if loi else [])
    return f'<div class="screen {cls}"><p class="lbl">{nhan}</p><p class="out">{"<br>".join(dong)}</p></div>'


def bien_dich_cpp(src):
    """Biên dịch một file C++ hoàn chỉnh; trả về (dịch được?, dòng 'error: ...' đầu tiên hoặc màn hình)."""
    with _tf.TemporaryDirectory() as d:
        f = Path(d) / "a.cpp"
        f.write_text(src)
        r = _sp.run(["g++", "-o", str(Path(d) / "a"), str(f)], capture_output=True, text=True)
        if r.returncode:
            return False, next(l[l.index("error:"):] for l in r.stderr.split("\n") if "error:" in l)
        return True, _sp.run([str(Path(d) / "a")], capture_output=True, text=True).stdout.strip()


def chay_js_loi(src):
    r = _sp.run(["node", "-e", src], capture_output=True, text=True)
    if r.returncode:
        return next(l for l in r.stderr.split("\n") if "Error" in l).strip()
    return r.stdout.strip()


PV = 'diem = int(input("Điểm: "))\nif diem >= 5:\n    kq = "Đạt"\nprint("Kết quả:", kq)'
assert chay_loi(PV, ["7"]) == ("Điểm: 7\nKết quả: Đạt", "")
assert chay_loi(PV, ["3"]) == ("Điểm: 3", "NameError: name 'kq' is not defined")
S["pham-vi"] = content("pham-vi", "Phạm vi của biến trong khối if", f'''<p class="lead in d1">{md("**Phạm vi** (scope) của một biến là vùng code dùng được biến đó. Biến `kq` dưới đây được tạo **bên trong** khối `if`, rồi dùng **sau** khối.")}</p>
<div class="row grow">
<div class="col w1000">{code_khoi(PV, "md in d1")}<div class="col tight in d2">{screen_loi(PV, ["7"], "sm", "NHẬP 7")}{screen_loi(PV, ["3"], "sm", "NHẬP 3")}</div></div>
<div class="col grow">
<div class="card good2 in d3"><div class="hrow">{ic("Check", "s64 green")}<h3 class="h3s green-t">if không tạo phạm vi riêng</h3></div><p class="lead">{md("Nhập 7: dòng `kq = \"Đạt\"` đã chạy, nên sau khối `if` vẫn dùng được `kq`.")}</p></div>
<div class="card bad2 in d4"><div class="hrow">{ic("Warning", "s64 coral")}<h3 class="h3s coral-t">Biến chỉ có khi dòng gán đã chạy</h3></div><p class="lead">{md("Nhập 3: nhánh bị bỏ qua, hộp `kq` **chưa từng được tạo**, nên dòng cuối báo **NameError**.")}</p></div>
</div></div>''',
    "Phạm vi trả lời câu hỏi: ở dòng này, tên biến này có dùng được không. Trong Python, khối if (sau này cả while, for) không tạo phạm vi mới: biến tạo trong khối vẫn là biến của cả chương trình. "
    "Nhưng Python tạo biến lúc dòng gán CHẠY, không phải lúc được viết ra. Hỏi lớp trước khi chiếu màn hình bên phải: nhập 3 thì sao? "
    "Lỗi này không lộ ra khi thử với điểm đậu, nên phải thử cả trường hợp nhánh không chạy.", "tight")

PV_TRUOC = 'diem = int(input("Điểm: "))\nkq = "Trượt"\nif diem >= 5:\n    kq = "Đạt"\nprint("Kết quả:", kq)'
PV_ELSE = 'diem = int(input("Điểm: "))\nif diem >= 5:\n    kq = "Đạt"\nelse:\n    kq = "Trượt"\nprint("Kết quả:", kq)'
PV_3N = 'diem = int(input("Điểm: "))\nkq = "Đạt" if diem >= 5 else "Trượt"\nprint("Kết quả:", kq)'
for _src in (PV_TRUOC, PV_ELSE, PV_3N):
    for _d in range(11):
        assert chay_loi(_src, [str(_d)]) == (f"Điểm: {_d}\nKết quả: {'Đạt' if _d >= 5 else 'Trượt'}", "")
PV_ELIF = 'if diem >= 8:\n    xl = "Giỏi"\nelif diem >= 5:\n    xl = "Đạt"\nprint(xl)'
assert chay_loi("diem = 3\n" + PV_ELIF)[1] == "NameError: name 'xl' is not defined"
_cach = [("1", "Gán trước if", PV_TRUOC, "Không nhánh nào chạy thì `kq` vẫn giữ giá trị gán sẵn."),
         ("2", "Thêm else", PV_ELSE, "`if – else` luôn chạy đúng một nhánh, nên `kq` luôn được tạo."),
         ("3", "Toán tử 3 ngôi", PV_3N, "Một dòng gán, luôn có giá trị vì bắt buộc có `else`.")]
S["pham-vi-sua"] = content("pham-vi-sua", "Cách an toàn: đường nào cũng phải gán biến", f'''<p class="lead in d1">{md("Cả ba cách, nhập 3 đều in `Kết quả: Trượt`, nhập 7 in `Kết quả: Đạt`, không còn NameError.")}</p>
<div class="row grow top">{"".join(
    f'<div class="col pvx in d{i + 1}"><div class="hrow">{num(n)}<p class="lead"><b>{h}</b></p></div>{code(src, "xs")}<p class="small">{md(g)}</p></div>'
    for i, (n, h, src, g) in enumerate(_cach))}</div>
<div class="callout in d4">{ic("Warning", "s64 yellow")}<p class="lead light">{md("Có `elif` mà **không có** `else` thì vẫn còn đường không gán. Luôn tự hỏi: **nếu không nhánh nào đúng thì biến có giá trị chưa?**")}</p></div>''',
    "Ba cách đã chạy thử với điểm từ 0 đến 10, cách nào cũng in đúng Đạt hoặc Trượt, không báo lỗi. "
    "Ví dụ cho callout: chuỗi if diem >= 8 / elif diem >= 5 gán xl ở hai nhánh, không có else; với diem = 3 thì print(xl) báo NameError (đã chạy thử). "
    "Cách 1 hay dùng nhất khi có giá trị mặc định rõ ràng, ví dụ phí giao hàng 30 nghìn, đủ điều kiện mới miễn phí.", "tight")

CPP_PV = '#include <iostream>\nusing namespace std;\nint main() {\n    int n = 7;\n    if (n > 0) {\n        int kq = 1;\n    }\n    cout << kq;\n}'
_cpp_ok, _cpp_loi = bien_dich_cpp(CPP_PV)
assert not _cpp_ok and "was not declared in this scope" in _cpp_loi, _cpp_loi
assert bien_dich_cpp(CPP_PV.replace("    if (n > 0) {\n        int kq = 1;\n    }", "    int kq = 0;\n    if (n > 0) {\n        kq = 1;\n    }")) == (True, "1")
JS_LET = 'const n = 7;\nif (n > 0) {\n  let kq = 1;\n}\nconsole.log(kq);'
JS_VAR = 'const n = -7;\nif (n > 0) {\n  var kq = 1;\n}\nconsole.log(kq);'
_js_let = chay_js_loi(JS_LET)
assert _js_let == "ReferenceError: kq is not defined", _js_let
assert chay_js_loi(JS_VAR) == "undefined" and chay_js_loi(JS_VAR.replace("-7", "7")) == "1"
PY_PV = 'n = 7\nif n > 0:\n    kq = 1\nprint(kq)'
assert chay_loi(PY_PV) == ("1", "") and chay_loi(PY_PV.replace("7", "-7"))[1].startswith("NameError")
# Trong Python chỉ hàm mới tạo phạm vi riêng
assert chay_loi("def f():\n    x = 1\nf()\nprint(x)")[1] == "NameError: name 'x' is not defined"
_than_cpp = "\n".join(l[4:] for l in CPP_PV.split("\n")[4:8])
_pv_nn = [("Python", PY_PV, chay_loi(PY_PV)[0], ""), ("C++ (trong main)", _than_cpp, "", _cpp_loi), ("JavaScript với let", JS_LET.split("\n", 1)[1], "", _js_let)]
BANG_PV = [("Python", "Không", "Được, nếu dòng gán đã chạy"),
           ("C, C++", "Có", "Lỗi ngay khi biên dịch"),
           ("JavaScript let, const", "Có", "ReferenceError khi chạy"),
           ("JavaScript var", "Không", "Được (undefined nếu nhánh không chạy)")]
_bpv = ("".join(f'<div class="th"><p class="tht">{h}</p></div>' for h in ["Ngôn ngữ", "Phạm vi khối?", "Dùng biến sau khối if"])
        + "".join(f'<div class="td {"alt" if r % 2 else ""} {"pyc" if r == 0 else ""}"><p class="tcell"><b>{a}</b></p></div>'
                  f'<div class="td {"alt" if r % 2 else ""} {"pyc" if r == 0 else ""}"><p class="tcell">{b}</p></div>'
                  f'<div class="td {"alt" if r % 2 else ""} {"pyc" if r == 0 else ""}"><p class="tcell">{c}</p></div>' for r, (a, b, c) in enumerate(BANG_PV)))
S["pham-vi-nn"] = content("pham-vi-nn", "Phạm vi khối lệnh trong các ngôn ngữ khác", f'''<div class="row top">{"".join(
    f'<div class="col tight pvx in d{i + 1}"><p class="lead"><b>{t}</b></p>{code(src, "xs")}'
    f'<div class="screen sm xs"><p class="lbl">{"MÀN HÌNH" if not loi else "BÁO LỖI"}</p><p class="out">{esc(o) if not loi else f"<span class=\"err\">{esc(loi)}</span>"}</p></div></div>'
    for i, (t, src, o, loi) in enumerate(_pv_nn))}</div>
<div class="row grow top"><div class="tbl t3n pvt grow in d4">{_bpv}</div>
<div class="callout w480 in d5">{ic("Lightbulb", "s64 yellow")}<p class="lead light">{md("Trong Python, chỉ **hàm** mới tạo phạm vi riêng. Các em sẽ gặp lại ở buổi học về hàm.")}</p></div>
</div>''',
    "Cả ba đã chạy thật với n = 7. C++: g++ báo " + _cpp_loi + ". Muốn dùng kq sau khối thì phải khai báo int kq = 0; trước if (đã thử, in 1). "
    "JavaScript với let báo " + _js_let + "; với var thì dùng được, và khi nhánh không chạy thì in undefined (đã thử n = -7). "
    "Ý chính: C++ chặn lỗi từ lúc biên dịch; Python cho dùng nhưng lỗi chỉ lộ ra khi chạy đúng trường hợp nhánh bị bỏ qua. "
    "Ví dụ cho callout: def f(): x = 1, gọi f() rồi print(x) báo NameError: x chỉ sống bên trong hàm.", "tight")

# Bài tập: hai chương trình có lỗi phạm vi để tìm và sửa, một bài tự viết bằng cách gán trước
PV_A = 'n = int(input("n = "))\nif n % 2 == 0:\n    loai = "chẵn"\nprint(n, "là số", loai)'
PV_B = 'diem = float(input("Điểm: "))\nif diem >= 8:\n    xl = "Giỏi"\nelif diem >= 5:\n    xl = "Đạt"\nprint("Xếp loại:", xl)'
PV_A_SUA = 'n = int(input("n = "))\nif n % 2 == 0:\n    loai = "chẵn"\nelse:\n    loai = "lẻ"\nprint(n, "là số", loai)'
PV_B_SUA = 'diem = float(input("Điểm: "))\nif diem >= 8:\n    xl = "Giỏi"\nelif diem >= 5:\n    xl = "Đạt"\nelse:\n    xl = "Chưa đạt"\nprint("Xếp loại:", xl)'
PV_C = 'tong = int(input("Tổng tiền: "))\nphi = 30\nif tong >= 300:\n    phi = 0\nprint("Phí giao:", phi)'
assert chay_loi(PV_A, ["10"])[1] == "" and chay_loi(PV_A, ["7"])[1] == "NameError: name 'loai' is not defined"
assert chay_loi(PV_B, ["9"])[1] == "" and chay_loi(PV_B, ["4"])[1] == "NameError: name 'xl' is not defined"
for _n in range(-6, 7):
    assert chay_loi(PV_A_SUA, [str(_n)]) == (f"n = {_n}\n{_n} là số {'chẵn' if _n % 2 == 0 else 'lẻ'}", "")
for _d in [0, 4.5, 5, 7.9, 8, 10]:
    assert chay_loi(PV_B_SUA, [str(_d)]) == (f"Điểm: {_d}\nXếp loại: {'Giỏi' if _d >= 8 else 'Đạt' if _d >= 5 else 'Chưa đạt'}", "")
for _t in [0, 299, 300, 450]:
    assert chay_loi(PV_C, [str(_t)]) == (f"Tổng tiền: {_t}\nPhí giao: {0 if _t >= 300 else 30}", "")
assert "else" not in PV_C
_bai_pv = [("A", "Chẵn hay lẻ?", 1, "Gõ 10 chạy đúng, gõ 7 thì lỗi. Vì sao? Sửa cho đúng với mọi n.", PV_A, ["7"]),
           ("B", "Xếp loại", 2, "Gõ 4 thì lỗi. Sửa để điểm dưới 5 in `Chưa đạt`.", PV_B, ["4"]),
           ("C", "Phí giao hàng", 2, "Nhập tổng tiền (nghìn đồng). Phí giao 30, đơn từ 300 được miễn phí. Chỉ dùng **một** `if`, **không** `else`.", "", ["450"])]
S["bai-pham-vi"] = (f'<section id="bai-pham-vi" class="content tight luyen">\n<p class="eyebrow ex-eb in">LUYỆN TẬP · KHOẢNG 10 PHÚT</p>\n'
                    f'<h2 class="in d1">Bài tập phạm vi biến: tìm lỗi, sửa lỗi</h2>\n<div class="row grow">' + "".join(
    f'<div class="card ex pvx in d{i + 2}"><div class="hrow">{num(k)}<h3>{t}</h3>{meta(sao, False)}</div>'
    f'<p class="lead">{md(mt)}</p>{code(src, "sm") if src else ""}<div class="grow"></div>'
    f'{screen_loi(src or PV_C, vao, "white sm", "MÀN HÌNH KHI GÕ " + vao[0] if src else "MÀN HÌNH MẪU")}</div>'
    for i, (k, t, sao, mt, src, vao) in enumerate(_bai_pv)) +
    f'</div>\n{FOOT}\n<aside>{esc("Bài A, B: cho học sinh chạy thử trước để tự thấy lỗi, rồi mới sửa. Bài C: gán phi = 30 trước if, đủ điều kiện mới đổi thành 0. Lời giải ở slide sau.")}</aside>\n</section>\n')

_giai_pv = [("A", PV_A_SUA, [["7"], ["10"]], "Thêm `else` để nhánh nào cũng gán `loai`."),
            ("B", PV_B_SUA, [["4"], ["9"]], "Thêm `else` cho trường hợp không nhánh nào đúng."),
            ("C", PV_C, [["450"], ["120"]], "Gán giá trị mặc định trước `if`, đủ điều kiện mới đổi.")]
S["giai-pham-vi"] = (f'<section id="giai-pham-vi" class="content tight loigiai">\n<p class="eyebrow lg-eb in">LỜI GIẢI · BÀI TẬP PHẠM VI BIẾN</p>\n'
                     f'<h2 class="in d1">Lời giải: nhánh nào cũng phải gán biến</h2>\n<div class="row grow top">' + "".join(
    f'<div class="col pvx in d{i + 1}"><div class="hrow">{num(k)}<p class="lead">{md(g)}</p></div>{code(src, "sm")}'
    f'<div class="row">{"".join(screen_loi(src, v, "sm grow", "GÕ " + v[0]) for v in runs)}</div></div>'
    for i, (k, src, runs, g) in enumerate(_giai_pv)) +
    f'</div>\n{FOOT}\n<aside>{esc("Cả ba lời giải đã chạy thử: A với n từ -6 đến 6, B với điểm 0, 4.5, 5, 7.9, 8, 10, C với 0, 299, 300, 450. Bài A cũng có thể gán loai = \"lẻ\" trước if. Bài B cũng có thể gán xl = \"Chưa đạt\" trước if.")}</aside>\n</section>\n')

# ---------- Phần 3: điều kiện ghép, if lồng, kiểm tra dữ liệu ----------
S["p-ket-hop"] = divider("p-ket-hop", 3, "Ghép điều kiện, kiểm tra dữ liệu", "Phút 65–110 · and, or, not, if lồng nhau, menu · bài 4–8",
                         "Phần nối thẳng tới đề cuối khóa: kiểm tra d, n và menu chọn chức năng.")

BT = [("d >= 0 and d <= 9", "and: **cả hai** vế đúng"), ("d < 0 or d > 9", "or: **ít nhất một** vế đúng"), ("not (0 <= d <= 9)", "not: **đảo** True ↔ False")]
_bt = [(e, eval(e, {"d": 7}), eval(e, {"d": 12}), g) for e, g in BT]
assert [(a, b) for _, a, b, _ in _bt] == [(True, False), (False, True), (False, True)]
S["and-or-not"] = content("and-or-not", "Ghép điều kiện: and, or, not", f'''<div class="tbl t4 in d1">
<div class="th"><p class="tht">Biểu thức</p></div><div class="th"><p class="tht">d = 7</p></div><div class="th"><p class="tht">d = 12</p></div><div class="th"><p class="tht">Nghĩa</p></div>
{"".join(f'<div class="td {"alt" if r % 2 else ""}"><p class="mono-m"><b>{esc(e)}</b></p></div><div class="td {"alt" if r % 2 else ""}"><p class="tf sm {"yes" if a else "no"}">{a}</p></div><div class="td {"alt" if r % 2 else ""}"><p class="tf sm {"yes" if b else "no"}">{b}</p></div><div class="td {"alt" if r % 2 else ""}"><p class="tcell">{md(g)}</p></div>' for r, (e, a, b, g) in enumerate(_bt))}
</div>
<div class="callout in d3">{ic("Lightbulb", "s64 yellow")}<p class="lead light">{md("`0 <= d <= 9` là cách viết gọn của `d >= 0 and d <= 9`. Dòng 2 và dòng 3 cùng hỏi: d **có sai** không?")}</p></div>''',
    "Đọc to từng dòng với d = 7 rồi d = 12. Dòng 2 và 3 cho cùng kết quả: hai cách viết điều kiện d không hợp lệ.", "tight")

DN = 'ten = input("Tên: ")\nmk = input("Mật khẩu: ")\nif ten == "an":\n    if mk == "123":\n        print("Đăng nhập thành công")\n    else:\n        print("Sai mật khẩu")\nelse:\n    print("Không có tài khoản")'
DN_RUNS = [["an", "123"], ["an", "000"], ["binh", "123"]]
_dn = [(t, m, chay(DN, [t, m]).split("\n")[-1]) for t, m in DN_RUNS]
assert [x[2] for x in _dn] == ["Đăng nhập thành công", "Sai mật khẩu", "Không có tài khoản"]
S["if-long"] = content("if-long", "if lồng nhau: hỏi tiếp khi điều kiện ngoài đúng", f'''<div class="row grow">
<div class="col w900">{code(DN, "md in d1")}</div>
<div class="col grow">
<div class="runs in d2"><p class="rh">Tên</p><p class="rh">Mật khẩu</p><p class="rh">Màn hình</p>{"".join(f'<p class="mono-m">{t}</p><p class="mono-m">{m}</p><p class="lead"><b>{esc(o)}</b></p>' for t, m, o in _dn)}</div>
<div class="card in d3"><p class="lead">{md("`if mk == \"123\"` nằm **bên trong** `if ten == \"an\"`: chỉ được hỏi khi tên đúng. Tên sai thì không cần hỏi mật khẩu.")}</p></div>
</div></div>''', "Thụt lề 2 mức: 4 dấu cách cho if ngoài, 8 dấu cách cho lệnh trong if trong. Hỏi lớp: viết lại bằng and được không? "
    "Được một phần (if ten == \"an\" and mk == \"123\"), nhưng khi đó không phân biệt được sai tên với sai mật khẩu.", "tight")

TUOI2 = 'tuoi = int(input("Tuổi: "))\nif tuoi < 0 or tuoi > 120:\n    print("Tuổi không hợp lệ")\nelse:\n    print("Năm sau em", tuoi + 1, "tuổi")'
assert chay(TUOI2, ["150"]).endswith("Tuổi không hợp lệ") and chay(TUOI2, ["12"]).endswith("Năm sau em 13 tuổi")
_yc = re.findall(r'nhap_so\("([^"]+)", (\d+)(?:, (\d+))?\)', DE)
assert [(int(a), b and int(b)) for _, a, b in _yc] == [(0, ""), (0, 9), (10, ""), (0, 9)], _yc
luat = [("Chữ số d", "0 <= d <= 9"), ("Số n", "n >= 0"), ("n cho chức năng 2", "n >= 10")]
S["kiem-tra"] = content("kiem-tra", "Kiểm tra dữ liệu trước khi xử lý", f'''<div class="row grow">
<div class="col grow">{code(TUOI2, "md in d1")}<div class="row in d2">{screen(chay(TUOI2, ["150"]), "grow", "NHẬP 150")}{screen(chay(TUOI2, ["12"]), "grow", "NHẬP 12")}</div>
<p class="lead in d3">{md("Mẫu chung: **điều kiện sai** thì báo lỗi; ngược lại (`else`) mới xử lý.")}</p></div>
<div class="col w600"><p class="lead in d2"><b>Đề cuối khóa yêu cầu:</b></p>{"".join(f'<div class="rule in d{i + 3}"><p class="lead">{h}</p><p class="mono-m"><b>{esc(r)}</b></p></div>' for i, (h, r) in enumerate(luat))}</div>
</div>''', "Ba điều kiện bên phải lấy từ chương trình cuối khóa (phần nhập n, d). Bài 4 và bài 5 sắp làm chính là kiểm tra hai điều kiện đầu.", "tight")

MENU = 'print("1. Trà sữa")\nprint("2. Nước cam")\nprint("0. Thoát")\nchon = input("Chọn: ")\nif chon == "1":\n    print("Trà sữa: 25 nghìn")\nelif chon == "2":\n    print("Nước cam: 20 nghìn")\nelif chon == "0":\n    print("Tạm biệt!")\nelse:\n    print("Lựa chọn không hợp lệ")'
assert chay(MENU, ["2"]).endswith("Nước cam: 20 nghìn") and chay(MENU, ["abc"]).endswith("Lựa chọn không hợp lệ")
S["menu"] = content("menu", "Menu: một chuỗi if / elif / else", f'''<div class="row grow">
<div class="col w900">{code(MENU, "md in d1")}</div>
<div class="col grow">{screen(chay(MENU, ["2"]), "in d2", "CHỌN 2")}{screen(chay(MENU, ["abc"]).split(chr(10))[-2] + chr(10) + chay(MENU, ["abc"]).split(chr(10))[-1], "in d3", "GÕ NHẦM abc")}
<div class="card in d4"><p class="lead">{md("So sánh với chuỗi `\"1\"` chứ không đổi `int()`: gõ nhầm chữ thì vẫn không lỗi, mà rơi vào `else`.")}</p></div></div>
</div>''', "Chương trình cuối khóa cũng so sánh lựa chọn với chuỗi \"1\", \"2\", \"0\". Bài 6 làm menu của riêng mình với Chào và Bình phương.", "tight")

LOI = [("Viết = thay vì ==", "if d = 3:\n    print(d)", bien_dich("d = 3\nif d = 3:\n    print(d)"), "if d == 3:\n    print(d)", "chạy đúng"),
       ("Thụt lề lệch", 'if d > 0:\n    print("A")\n  print("B")', bien_dich('d = 1\nif d > 0:\n    print("A")\n  print("B")'), 'if d > 0:\n    print("A")\n    print("B")', "chạy đúng"),
       ("Xếp >= 5 trước >= 8", 'if diem >= 5: ...\nelif diem >= 8: ...', "9 ra Trung bình", 'if diem >= 8: ...\nelif diem >= 5: ...', "9 ra Giỏi")]
assert LOI[0][2] == "SyntaxError" and LOI[1][2] == "IndentationError" and not bien_dich("d = 3\nif d == 3:\n    print(d)")
_ord = lambda a, b: chay(f'diem = 9\nif diem >= {a}:\n    print("{"Trung bình" if a == 5 else "Giỏi"}")\nelif diem >= {b}:\n    print("{"Giỏi" if b == 8 else "Trung bình"}")')  # noqa: E731
assert _ord(5, 8) == "Trung bình" and _ord(8, 5) == "Giỏi"


def ml(t):
    return "<br>".join(esc(l).replace(" ", "&#160;") for l in t.split("\n"))


S["loi"] = content("loi", "Ba lỗi thường gặp", '<div class="row grow">' + "".join(
    f'''<div class="col grow in d{i + 1}"><div class="hrow">{num(i + 1, "dark")}<h3 class="h3s">{esc(h)}</h3></div>
<div class="card bad"><div class="hrow">{ic("Warning", "s48 coral")}<p class="lead coral-t"><b>Sai</b></p></div><p class="mono-s"><b>{ml(s)}</b></p><p class="mono-m coral-t">→ {rs}</p></div>
<div class="card good"><div class="hrow">{ic("Check", "s48 green")}<p class="lead green-t"><b>Đúng</b></p></div><p class="mono-s"><b>{ml(d)}</b></p><p class="mono-m green-t">→ {rd}</p></div></div>'''
    for i, (h, s, rs, d, rd) in enumerate(LOI)) + "</div>",
    "Lỗi 1 và 2 Python báo ngay khi chạy (SyntaxError, IndentationError). Lỗi 3 nguy hiểm hơn: chương trình vẫn chạy, chỉ ra kết quả sai. Khi chữa bài, chỉ lại slide này.", "tight")

# ---------- Câu hỏi kiểm tra (CCQ) ----------
# (sau slide, id, câu hỏi, code hoặc "", [(lựa chọn, chú thích)], vị trí đúng, giải thích, ghi chú, đáp án đúng theo Python, cỡ chữ nhỏ)
C2 = 'n = 3\nif n > 5:\n    print("A")\nprint("B")'
C3 = 'n = 15\nif n > 10:\n    print("A")\nelif n > 5:\n    print("B")'
CPV = 'n = -2\nif n > 5:\n    x = "Lớn"\nelif n > 0:\n    x = "Nhỏ"\nprint(x)'
C3N = 'diem = 4\nkq = "Đạt" if diem >= 5 else "Trượt"\nprint(kq)'
C4 = 'diem = 9\nif diem >= 5:\n    print("Trung bình")\nelif diem >= 8:\n    print("Giỏi")'
CCQ = [
    ("cu-phap-if", "ccq-1", "Dòng `if` nào viết **đúng** cú pháp?", "",
     [("if n > 0", ""), ("if n > 0:", ""), ("if n > 0;", "")], 1,
     "Dòng `if` phải kết thúc bằng dấu hai chấm `:`. Thiếu dấu hai chấm hay dùng dấu chấm phẩy đều là **SyntaxError**.",
     "Cho cả lớp giơ tay theo A, B, C rồi mới bấm.",
     [bool(bien_dich(f"n = 1\n{x}\n    pass")) for x in ["if n > 0", "if n > 0:", "if n > 0;"]] == [True, False, True], True),
    ("khoi-danh-lua", "ccq-2", "Đoạn code dưới đây in ra gì?", C2,
     [("B", ""), ("A rồi B", ""), ("Không in gì", "")], 0,
     "3 > 5 là `False` nên bỏ qua dòng thụt lề `print(\"A\")`. Dòng `print(\"B\")` không thụt lề, không thuộc `if`, nên **luôn chạy**.",
     "Ai chọn C: chỉ lại slide thụt lề. Dòng không thụt lề nằm ngoài if.", chay(C2) == "B", True),
    ("elif", "ccq-3", "Đoạn code dưới đây in ra gì?", C3,
     [("A", ""), ("B", ""), ("A rồi B", "")], 0,
     "15 > 10 đúng nên in `A`, rồi **bỏ qua** các nhánh còn lại. Dù 15 > 5 cũng đúng, nhánh `elif` không được xét.",
     "Nếu đổi elif thành if thì in cả A và B: hai if riêng được xét độc lập. Bài 7 sẽ cần đúng điều này.",
     chay(C3) == "A" and chay(C3.replace("elif", "if")) == "A\nB", False),
    ("thu-tu", "ccq-4", "Đoạn code dưới đây in ra gì?", C4,
     [("Giỏi", ""), ("Trung bình", ""), ("Cả hai", "")], 1,
     "9 >= 5 đúng ngay nhánh đầu nên in `Trung bình`. Nhánh `>= 8` không bao giờ được xét: phải xếp `>= 8` **lên trước**.",
     "Đúng lỗi ở slide trước, chỉ đổi sang điểm số. Bài 3 sắp làm phải tránh lỗi này.", chay(C4) == "Trung bình", True),
    ("ba-ngoi-nn", "ccq-ba-ngoi", "Đoạn code dưới đây in ra gì?", C3N,
     [("Đạt", ""), ("Trượt", ""), ("Báo lỗi", "")], 1,
     "`4 >= 5` là `False` nên lấy giá trị **sau** `else`: `Trượt`.",
     "Đọc to: lấy Đạt nếu diem >= 5, không thì lấy Trượt.", chay(C3N) == "Trượt", False),
    ("pham-vi-sua", "ccq-pham-vi", "Với `n = -2`, đoạn code dưới đây in ra gì?", CPV,
     [("Lớn", ""), ("Nhỏ", ""), ("NameError", "")], 2,
     "`-2 > 5` và `-2 > 0` đều sai, không có `else`, nên dòng gán `x` **không chạy**. Hộp `x` chưa có: **NameError**.",
     "Đúng bẫy ở callout slide trước. Hỏi tiếp: sửa thế nào? (thêm else, hoặc gán x trước if).",
     chay_loi(CPV) == ("", "NameError: name 'x' is not defined"), True),
    ("and-or-not", "ccq-5", "Với `d = 12`, biểu thức `d >= 0 or d <= 9` cho kết quả gì?", "",
     [("True", ""), ("False", "")], 0,
     "`or` chỉ cần **một** vế đúng: `12 >= 0` đúng nên cả biểu thức là `True`. Kiểm tra d là chữ số phải dùng `and`.",
     "Bẫy hay gặp: dùng or để kiểm tra khoảng thì gần như số nào cũng lọt.", eval("d >= 0 or d <= 9", {"d": 12}) is True, False),
]


def ccq_slide(i, sid, hoi, src, chon, dung, giai, ghi, nho, dap_an):
    an = "" if dap_an else "in "
    the = "".join(f'<div class="opt {"right" if j == dung else ""} {an}d{j + 2}"><div class="optl">{"ABC"[j]}</div>'
                  f'<p class="optv">{esc(v)}</p>{f"<p class=\"small\">{c}</p>" if c else ""}<p class="okb">✓ Đúng</p></div>'
                  for j, (v, c) in enumerate(chon))
    nhan = f"ĐÁP ÁN · CÂU {i} / {len(CCQ)}" if dap_an else f"CÂU HỎI KIỂM TRA · {i} / {len(CCQ)}"
    giai_tich = f'<div class="callout in d1">{ic("Lightbulb", "s64 yellow")}<p class="lead light">{md(giai)}</p></div>\n' if dap_an else ""
    ghi_chu = f'Đáp án: {"ABC"[dung]}. {giai}'.replace("`", "").replace("**", "") if dap_an else ghi
    than = (f'<div class="row grow">{code(src, "md ccqc " + an)}<div class="col opts grow {"sm" if nho else ""}">{the}</div></div>' if src
            else f'<div class="row opts grow {"sm" if nho else ""}">{the}</div>')
    return (f'<section id="{sid}{"-dap-an" if dap_an else ""}" class="content ccq{" show" if dap_an else ""}{" cc" if src else ""}">\n'
            f'<p class="eyebrow ccq-eb {an}">{nhan}</p>\n<h2 class="{an}d1">{md(hoi)}</h2>\n{than}\n'
            f'{giai_tich}{FOOT}\n<aside>{esc(ghi_chu)}</aside>\n</section>\n')


# ---------- Lời giải chi tiết: một slide cho mỗi bài ----------
# so: (code có chú thích, dữ liệu chạy tay, [(bước, [biểu thức tính trong trạng thái cuối])], lưu ý)
LG = {
    1: ('n = int(input("n = "))\n# số chẵn: chia 2 dư 0\nif n % 2 == 0:\n    print("Chẵn")\nelse:          # còn lại là lẻ\n    print("Lẻ")', ["7"],
        [("Lấy phần dư khi chia cho 2.", ["n % 2"]), ("Dư 0 thì chẵn. Ở đây điều kiện sai nên chạy nhánh `else`.", ["n % 2 == 0"])],
        "Số âm cũng đúng: `-4 % 2` là `0` nên -4 là chẵn."),
    2: ('a = int(input("a = "))\nb = int(input("b = "))\nc = int(input("c = "))\nlon = a          # tạm coi a lớn nhất\nif b > lon:      # b lớn hơn thì thay\n    lon = b\nif c > lon:      # c lớn hơn thì thay\n    lon = c\nprint("Lớn nhất:", lon)',
        ["7", "12", "5"],
        [("Tạm coi a là lớn nhất, rồi so với b: b lớn hơn nên `lon` thành 12.", ["b > a"]), ("So c với số lớn nhất hiện tại: không lớn hơn, giữ nguyên.", ["c > b"]),
         ("Kết quả.", ["lon"])],
        "Hai `if` riêng, không dùng `elif`: phải so **cả** b lẫn c. Cách này thêm bao nhiêu số cũng được."),
    3: ('diem = float(input("Điểm: "))  # điểm có thể lẻ\nif diem >= 8:\n    print("Giỏi")\nelif diem >= 6.5:\n    print("Khá")\nelif diem >= 5:\n    print("Trung bình")\nelse:\n    print("Yếu")',
        ["7.5"],
        [("`float()` vì điểm có thể là 7.5.", ["diem"]), ("Xét từ mức cao: chưa đủ Giỏi.", ["diem >= 8"]), ("Đủ Khá: in Khá, bỏ qua các nhánh sau.", ["diem >= 6.5"])],
        "Dùng `int()` với `\"7.5\"` sẽ báo lỗi **ValueError**."),
    4: ('d = int(input("d = "))\n# chữ số: từ 0 đến 9\nif 0 <= d <= 9:\n    print("Hợp lệ")\nelse:\n    print("d phải là một chữ số từ 0 đến 9")', ["12"],
        [("Với d = 12: vế trái đúng.", ["0 <= d"]), ("Vế phải sai.", ["d <= 9"]), ("Cả điều kiện sai nên chạy nhánh `else`.", ["0 <= d <= 9"])],
        "Viết kiểu khác: `d >= 0 and d <= 9`. Dùng `or` là **sai**: 12 vẫn lọt."),
    5: ('n = int(input("n = "))\nif n < 0:\n    print("n phải >= 0")\n# tới đây chắc chắn n >= 0\nelif n < 10:\n    print("n quá nhỏ cho chức năng 2")\nelse:\n    print("OK")', ["7"],
        [("Với n = 7: không âm, bỏ qua nhánh đầu.", ["n < 0"]), ("Nhỏ hơn 10: in thông báo, bỏ qua `else`.", ["n < 10"])],
        "Nhánh `elif n < 10` không cần viết `0 <= n`: tới được đó nghĩa là `n < 0` đã sai."),
    6: ('print("1. Chào")\nprint("2. Bình phương")\nprint("0. Thoát")\nchon = input("Chọn: ")   # giữ dạng chuỗi\nif chon == "1":\n    print("Xin chào!")\nelif chon == "2":\n    x = int(input("x = "))\n    print("Bình phương:", x * x)\nelif chon == "0":\n    print("Tạm biệt!")\nelse:\n    print("Lựa chọn không hợp lệ")',
        ["2", "5"],
        [("`chon` là chuỗi, so với `\"1\"`, `\"2\"`, `\"0\"`.", ['chon == "1"', 'chon == "2"']), ("Nhánh 2 mới nhập x rồi tính.", ["x * x"])],
        "Gõ nhầm `abc` không lỗi: không khớp nhánh nào nên vào `else`."),
    7: ('n = int(input("n = "))\nd = int(input("d = "))\ntram = n // 100\nchuc = n // 10 % 10\ndv = n % 10\n# mỗi hàng một if riêng\nif tram == d:\n    print("Hàng trăm")\nif chuc == d:\n    print("Hàng chục")\nif dv == d:\n    print("Hàng đơn vị")\nif tram != d and chuc != d and dv != d:\n    print("Không xuất hiện")',
        ["474", "4"],
        [("Tách 3 chữ số như buổi 1.", ["tram, chuc, dv"]), ("Xét **từng** hàng, độc lập với nhau.", ["tram == d", "dv == d"]),
         ("Không hàng nào bằng d mới in Không xuất hiện.", ["tram != d and chuc != d and dv != d"])],
        "Dùng `elif` thì chỉ in được `Hàng trăm`."),
    8: ('nam = int(input("Năm: "))\n# chia hết cho 400\na = nam % 400 == 0\n# chia hết cho 4, không chia hết cho 100\nb = nam % 4 == 0 and nam % 100 != 0\nif a or b:\n    print("Năm nhuận")\nelse:\n    print("Không nhuận")',
        ["1900"],
        [("1900 không chia hết cho 400.", ["a"]), ("Chia hết cho 4 nhưng cũng chia hết cho 100.", ["nam % 4 == 0", "nam % 100 != 0"]),
         ("Cả hai vế đều sai: không nhuận.", ["a or b"])],
        "2000 chia hết cho 400 nên **nhuận**; 1900 thì **không**."),
}
for so, (src, vao, _, _) in LG.items():
    for run in BAI[so][5]:
        assert chay(src, run) == chay(BAI[so][4], run), so
    assert any(r == vao for r in BAI[so][5]) or so in (4, 5, 8), so
assert eval("-4 % 2") == 0 and calendar.isleap(2000) and not calendar.isleap(1900)
try:
    int("7.5")
    raise SystemExit('int("7.5") phải lỗi')
except ValueError:
    pass


def lg_slide(so):
    src, vao, buoc, luu_y = LG[so]
    out, g = chay_ns(src, vao)
    the = "".join(
        f'<div class="lgb in d{i + 2}">{num(i + 1)}<div class="col lgc"><p class="lead">{md(t)}</p>'
        + "".join(f'<p class="tay"><span class="te">{esc(e).replace(" ", "&#160;")}</span><span class="tv">→ {esc(gia_tri(eval(e, g)))}</span></p>' for e in tay)
        + "</div></div>" for i, (t, tay) in enumerate(buoc))
    sao, de, ten = BAI[so][:3]
    return (f'<section id="lg-{so}" class="content tight loigiai">\n<p class="eyebrow lg-eb in">LỜI GIẢI · BÀI {so}{" · NỐI TỚI ĐỀ" if de else ""}</p>\n'
            f'<h2 class="in d1">Bài {so}: {esc(ten)}</h2>\n<div class="row grow">\n'
            f'<div class="col lgl">{code(src, ("lg dai" if src.count(chr(10)) >= 10 else "lg") + " in d1")}<div class="grow"></div><div class="lgnote in d4">{ic("Lightbulb", "s48 yellow")}<p class="lead light">{md(luu_y)}</p></div></div>\n'
            f'<div class="col grow lgr"><p class="lbl in d1">CHẠY TAY VỚI&#160;&#160;<span class="lbv">{esc(", ".join(vao))}</span></p>{screen(out, "lgs in d1")}{the}</div>\n</div>\n{FOOT}\n'
            f'<aside>{esc("Chiếu sau khi học sinh đã tự làm. Đi từng bước bên phải, cho học sinh nói giá trị trước. " + re.sub(r"[`*]", "", luu_y))}</aside>\n</section>\n')


# ---------- Tổng kết ----------
PTB1 = 'a = int(input("a = "))\nb = int(input("b = "))\nif a == 0:\n    if b == 0:\n        print("Vô số nghiệm")\n    else:\n        print("Vô nghiệm")\nelse:\n    print("x =", -b / a)'
TG = 'a = int(input("a = "))\nb = int(input("b = "))\nc = int(input("c = "))\nif a + b > c and a + c > b and b + c > a:\n    print("Là tam giác")\nelse:\n    print("Không phải tam giác")'
_ptb = [(a, b, chay(PTB1, [str(a), str(b)]).split("\n")[-1]) for a, b in [(2, -6), (0, 5), (0, 0)]]
_tg = [(t, chay(TG, list(map(str, t))).split("\n")[-1]) for t in [(3, 4, 5), (1, 2, 5)]]
assert [x[2] for x in _ptb] == ["x = 3.0", "Vô nghiệm", "Vô số nghiệm"] and [x[1] for x in _tg] == ["Là tam giác", "Không phải tam giác"]
venha = [("Equals", "Giải phương trình ax + b = 0", "Xét đủ các trường hợp, kể cả a = 0.", [(f"a = {a}, b = {b}", o) for a, b, o in _ptb]),
         ("Triangle", "Ba cạnh có tạo thành tam giác?", "Tổng hai cạnh bất kỳ phải lớn hơn cạnh còn lại.", [(", ".join(map(str, t)), o) for t, o in _tg])]
S["ve-nha"] = content("ve-nha", "Bài về nhà", '<div class="row grow">' + "".join(
    f'<div class="card grow in d{i + 1}"><div class="hrow">{ic(n, "s80")}<h3>{h}</h3></div><p class="lead">{md(d)}</p>'
    f'<div class="runs r2">{"".join(f"<p class=\"mono-m\">{esc(v)}</p><p class=\"mono-m\"><b>→ {esc(o)}</b></p>" for v, o in vd)}</div></div>'
    for i, (n, h, d, vd) in enumerate(venha)) + "</div>",
    "Bài 1: a = 0 phải xét riêng vì không chia cho 0 được; trong đó lại tách b = 0 và b khác 0: đúng là if lồng nhau. Bài 2: nối với and.")

nho = [("if dk:", "Dấu hai chấm và thụt lề 4 dấu cách"), ("elif", "Xét từ trên xuống, nhánh đúng đầu tiên chạy"), ("0 <= d <= 9", "Kiểm tra dữ liệu bằng and / or / not")]
S["ghi-nho"] = f'''<section id="ghi-nho" class="dark">
<h2 class="light-h in">Ghi nhớ hôm nay</h2>
<div class="row">{"".join(f'<div class="dcard grow in d{i + 1}"><p class="dnum">{i + 1}</p><p class="mono-xl light">{esc(c)}</p><p class="lead soft">{t}</p></div>' for i, (c, t) in enumerate(nho))}</div>
<div class="grow"></div>
<div class="hrow in d4">{ic("PaperPlane", "s80 yellow")}<p class="lead light">{md("**Buổi sau:** vòng lặp `while` để đi qua **mọi** chữ số của n, dù n dài bao nhiêu.")}</p></div>
<aside>Chốt ba điều cần nhớ. Nhắc bài về nhà. Buổi 3 bắt đầu bằng chữa bài về nhà, rồi hỏi: muốn tính tổng chữ số của số có 10 chữ số thì viết bao nhiêu dòng % 10?</aside>
</section>
'''

# ---------- Ghép thứ tự slide ----------
THU_TU = ["cover", "muc-tieu", "dich-den", "p-khoi-dong", "chua-bai", "doan-tf",
          "p-if", "re-nhanh", "cu-phap-if", "thut-le", "khoi-quy-tac", "khoi-so-sanh", "khoi-danh-lua", "if-else", "bai-1-2", "elif", "elif-vi-sao", "elif-do", "else-if-nn", "thu-tu", "ba-ngoi", "ba-ngoi-nn", "bai-3", "pham-vi", "pham-vi-sua", "pham-vi-nn", "bai-pham-vi", "giai-pham-vi",
          "p-ket-hop", "and-or-not", "if-long", "kiem-tra", "bai-4-5", "menu", "bai-6-7", "bai-8", "loi", "ve-nha", "ghi-nho"]
S.update(LUYEN)
assert set(THU_TU) == set(S), set(S) ^ set(THU_TU)
LG_SAU = {"bai-1-2": [1, 2], "bai-3": [3], "bai-4-5": [4, 5], "bai-6-7": [6, 7], "bai-8": [8]}
SL = {}
for k in THU_TU:
    SL[k] = S[k]
    for i, (sau, sid, hoi, src, chon, dung, giai, ghi, kt, nho_) in enumerate(CCQ, 1):
        if sau == k:
            if not kt:
                sys.exit(f"{sid}: đáp án sai")
            SL[sid] = ccq_slide(i, sid, hoi, src, chon, dung, giai, ghi, nho_, False)
            SL[sid + "-dap-an"] = ccq_slide(i, sid, hoi, src, chon, dung, giai, ghi, nho_, True)
    for so in LG_SAU.get(k, []):
        SL[f"lg-{so}"] = lg_slide(so)
assert sum(k.startswith("lg-") for k in SL) == 8 and sum(k.startswith("ccq-") for k in SL) == 14

CSS2 = """
.w640 { width: 640px; } .w900 { width: 900px; }
.code.md .src, .screen.md .out { font-size: 28px; }
.mono-s { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 26px; line-height: 1.45; color: #1C2B31; }
.tf { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 44px; font-weight: 800; padding: 4px 24px; border-radius: 14px; width: 170px; text-align: center; }
.tf.yes { background: #E3F2E9; color: #1E7A46; } .tf.no { background: #FBEDE5; color: #C2410C; }
.tf.sm { font-size: 30px; width: 120px; padding: 2px 12px; }
.flowx { display: flex; flex-direction: row; align-items: center; gap: 32px; }
.cond { width: 300px; height: 300px; background: #FFC83D; border-radius: 32px; transform: rotate(45deg); display: flex; align-items: center; justify-content: center; margin: 40px; }
.condt { transform: rotate(-45deg); font-size: 40px; font-weight: 800; color: #0B3C49; text-align: center; }
.branches { gap: 28px; }
.br { box-sizing: border-box; width: 360px; border-radius: 24px; padding: 22px 32px; display: flex; flex-direction: column; gap: 4px; }
.br.yes { background: #E3F2E9; border: 4px solid #1E7A46; } .br.no { background: #FBEDE5; border: 4px solid #C2410C; }
.brl { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 26px; font-weight: 700; }
.br.yes .brl { color: #1E7A46; } .br.no .brl { color: #C2410C; }
.brt { font-size: 40px; font-weight: 800; color: #0B3C49; }
.xet { display: flex; flex-direction: row; align-items: center; gap: 28px; border-radius: 20px; padding: 18px 28px; background: #E5F0EE; }
.xet .xd { width: 220px; font-weight: 700; } .xet .xv { width: 110px; font-weight: 700; }
.xet.run { background: #E3F2E9; border: 4px solid #1E7A46; } .xet.run .xv { color: #1E7A46; }
.xet.off .xv { color: #C2410C; }
.xet.skip { background: #F7F9F8; border: 3px dashed #B8C7CB; } .xet.skip .xd, .xet.skip .lead { color: #8A9A9F; }
.tbl.t4 { grid-template-columns: 1fr 200px 200px 1.1fr; }
.tbl.t4 .td { padding: 22px 28px; }
.runs { display: grid; grid-template-columns: auto auto 1fr; gap: 14px 36px; align-items: center; background: #FDFEFD; border-radius: 24px; padding: 28px 36px; box-shadow: 0 10px 30px rgba(11, 60, 73, 0.10); }
.runs.r2 { grid-template-columns: auto 1fr; background: #FDFEFD; box-shadow: none; }
.rh { font-size: 24px; font-weight: 700; color: #1F7A7A; letter-spacing: 2px; text-transform: uppercase; }
.rule { box-sizing: border-box; background: #E5F0EE; border-left: 8px solid #FFC83D; border-radius: 16px; padding: 18px 28px; display: flex; flex-direction: column; gap: 4px; }
.gy { font-size: 28px; color: #5E7075; }
.opts.sm .optv { font-size: 56px; }
.ccq.cc .row.grow { align-items: stretch; gap: 48px; }
.ccq.cc .code.ccqc { width: 820px; justify-content: center; }
.ccq.cc .code.ccqc .src { font-size: 36px; }
.ccq.cc .col.opts { gap: 20px; }
.ccq.cc .opt { flex-direction: row; align-items: center; padding: 20px 32px; }
.ccq.cc .okb { top: 50%; transform: translateY(-50%); }
.ccq.cc .callout { padding: 20px 36px; }
.screen.lgs { padding: 14px 28px 16px; gap: 4px; }
.screen.lgs .out { font-size: 26px; line-height: 1.35; }
.luyen .screen .out { font-size: 28px; }
.card.cg { gap: 10px; padding: 24px 32px; }
.w240 { width: 240px; flex-shrink: 0; } .w280 { width: 280px; flex-shrink: 0; }
.code.sm .src { font-size: 24px; line-height: 1.4; }
.ind { display: inline-block; height: 1.5em; vertical-align: top; }
.ind.l1 { background: rgba(31, 122, 122, 0.75); } .ind.l2 { background: rgba(255, 200, 61, 0.55); }
.w1000 { width: 1000px; flex-shrink: 0; } .w340 { width: 340px; flex-shrink: 0; gap: 16px; }
.screen.sm { padding: 16px 24px 18px; gap: 4px; } .screen.sm .out { font-size: 24px; line-height: 1.35; }
.ind.key { width: 40px; height: 28px; border-radius: 6px; flex-shrink: 0; }
.tile.tw { padding: 16px 24px 18px; gap: 4px; }
.gp { display: flex; flex-direction: row; gap: 28px; align-items: flex-start; }
.gp .mono-xl { padding: 6px 18px; border-radius: 14px; }
.gp-gt .mono-xl { background: #E3F2E9; color: #1E7A46; } .gp-dk .mono-xl { background: #FFF3CF; color: #0B3C49; } .gp-gs .mono-xl { background: #FBEDE5; color: #C2410C; }
.tbl.t3n { grid-template-columns: 1fr 1fr 1.1fr; } .w820 { width: 820px; flex-shrink: 0; }
.tbl { flex-shrink: 0; }
.tbl.t3n .td { padding: 12px 24px; } .tbl.t3n .th { padding: 14px 24px; } .tbl.t3n .tcell { font-size: 24px; } .tbl.t3n .mono-s { font-size: 23px; }
.tbl.tsm .td { padding: 10px 24px; } .tbl.tsm .th { padding: 14px 24px; } .tbl.tsm .tcell { font-size: 24px; }
.qt { display: flex; flex-direction: row; gap: 24px; align-items: flex-start; background: #E5F0EE; border-radius: 20px; padding: 18px 28px; }
.qtl { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 22px; color: #C2410C; font-weight: 700; }
.code.lg.dai .src { font-size: 22px; line-height: 1.42; }
.loigiai .tay { font-size: 23px; }
.ccq.cc .opt { padding-right: 170px; }
.tbl.t4 .td { padding: 30px 28px; }
.tbl.t4 .mono-m { font-size: 34px; }
.pvx { flex: 1 1 0; min-width: 0; }
.screen.xs .out { font-size: 20px; }
.tbl.pvt { grid-template-columns: 1.3fr 0.8fr 1.7fr; } .tbl.pvt .td { padding: 8px 24px; } .tbl.pvt .th { padding: 10px 24px; } .tbl.pvt .tcell { font-size: 23px; }
.code.xs .src { font-size: 21px; line-height: 1.45; } .w480 { width: 480px; flex-shrink: 0; }
.luyen .card.pvx { gap: 12px; padding: 24px 30px 28px; }
.luyen .card.pvx .screen .out { font-size: 22px; }
"""

# ---------- Ghi ra ----------
deck = {
    "v": 5, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
    "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]},
    "title": "Buổi 2: Rẽ nhánh if / elif / else", "cover": "cover", "order": list(SL),
    "sections": {"s1": {"description": "Mở đầu: mục tiêu, lịch buổi học, chương trình cuối khóa biết chọn", "start": "cover"},
                 "s2": {"description": "Khởi động: chữa bài về nhà buổi 1, đoán True / False", "start": "p-khoi-dong"},
                 "s3": {"description": "if, else, elif: cú pháp, thụt lề, thứ tự nhánh, phạm vi biến, bài 1–3", "start": "p-if"},
                 "s4": {"description": "Ghép điều kiện, if lồng nhau, kiểm tra dữ liệu, menu, bài 4–8", "start": "p-ket-hop"},
                 "s5": {"description": "Tổng kết: lỗi thường gặp, bài về nhà, ghi nhớ", "start": "loi"}},
    "faces": FACES, "designSystems": [],
}
(OUT / "project" / "slides").mkdir(parents=True, exist_ok=True)
(OUT / "project" / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=1))
(OUT / "project" / "deck.css").write_text((CSS + CSS2).strip() + "\n")
for sid, h in SL.items():
    assert re.fullmatch(r"[A-Za-z0-9_-]{1,64}", sid) and h.count("<section") == 1 and f'id="{sid}"' in h
    (OUT / "project" / "slides" / f"{sid}.html").write_text(h)
f = ghi_web(HERE.parent / "web" / "buoi-2", deck["title"], SL.values(), CSS2)
print(f"{len(SL)} slide; mọi code, màn hình và đáp án đều chạy đúng. Bản web: {f}")
