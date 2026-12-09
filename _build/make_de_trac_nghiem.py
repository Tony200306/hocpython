"""Sinh 50 đề trắc nghiệm Python (mỗi đề 50 câu) theo cấu trúc đề mẫu trong ../detracnghiem/anh.

Mỗi vị trí câu (1–50) có một hàm sinh: cùng kiến thức với câu tương ứng của đề mẫu, đổi dạng hỏi và số liệu.
Đáp án các câu đọc code do Python chạy thật; câu hỏi dạng "biểu thức nào" được kiểm tra bằng cách chạy từng lựa chọn.
Chạy: .venv/bin/python make_de_trac_nghiem.py   → ../detracnghiem/de-luyen-tap/
"""
import contextlib
import datetime as dt
import html
import io
import keyword
import math
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SO_DE, SO_CAU = 50, 50
OUT = Path(__file__).parent.parent / "detracnghiem" / "de-luyen-tap"


class Lai(Exception):
    """Số liệu ngẫu nhiên không cho đủ 4 lựa chọn khác nhau: sinh lại."""


def run(code):
    """Chạy code, trả về những gì in ra (hoặc tên lỗi nếu chương trình lỗi)."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(code, {"__name__": "de"})
    except Exception as e:  # noqa: BLE001
        return type(e).__name__
    return buf.getvalue().rstrip("\n")


def ev(expr, g=None):
    try:
        return eval(expr, dict(g or {}))
    except Exception as e:  # noqa: BLE001
        return type(e).__name__


def q(text, correct, wrongs, rng, code=None, mono=True, dang=""):
    correct = str(correct)
    seen, ws = {correct}, []
    for w in wrongs:
        w = str(w)
        if w.strip() and w not in seen:
            seen.add(w)
            ws.append(w)
    if len(ws) < 3 and re.fullmatch(r"-?\d+", correct):
        for d in (1, -1, 2, -2, 3, 10, -10):
            w = str(int(correct) + d)
            if w not in seen:
                seen.add(w)
                ws.append(w)
    if len(ws) < 3 and re.fullmatch(r"-?\d+( -?\d+)+", correct):
        so = correct.split()
        for k in range(len(so)):
            for d in (1, -1):
                w = " ".join(str(int(x) + d) if j == k else x for j, x in enumerate(so))
                if w not in seen:
                    seen.add(w)
                    ws.append(w)
        w = " ".join(reversed(so))
        if w not in seen:
            ws.insert(0, w)
    if len(ws) < 3:
        raise Lai
    opts = [correct] + rng.sample(ws[:5], 3)
    opts = [o.replace("\n", " ⏎ ") for o in opts]
    correct = correct.replace("\n", " ⏎ ")
    rng.shuffle(opts)
    return {"text": text, "code": code, "opts": opts, "ans": opts.index(correct), "mono": mono, "dang": dang}


def pool(rng, items):
    """items: [(dang, câu hỏi, đúng, [sai...], mono)] -> chọn một."""
    dang, text, c, ws, mono = rng.choice(items)
    return q(text, c, ws, rng, mono=mono, dang=dang)


TU = ["diem", "tong", "dem", "gia", "tuoi", "luong", "ten", "so_luong", "ket_qua", "hoc_phi"]
TEN = ["An", "Bao", "Chi", "Dung", "Giang", "Ha", "Khoa", "Lan", "Minh", "Nam", "Phuc", "Quan", "Thao", "Vy"]


# ---------------- 1–6: cú pháp, kiểu, nhập xuất, toán tử ----------------
def c1(r):
    w, k = r.choice(TU), r.randint(1, 9)
    hop_le = [f"{w}_{k}", f"_{w}", f"{w}{k}", f"{w.capitalize()}_{k}", f"{w}_moi"]
    sai = [f"{k}_{w}", f"{w}-{k}", f"{w}.{k}", f"{w} {k}", f"{k}{w}", r.choice(["class", "for", "def", "return", "lambda", "import", "while"]), f"{w}${k}"]
    assert all(x.isidentifier() and not keyword.iskeyword(x) for x in hop_le)
    assert not any(x.isidentifier() and not keyword.iskeyword(x) for x in sai)
    if r.random() < 0.6:
        return q("Định danh nào hợp lệ trong Python?", r.choice(hop_le), r.sample(sai, 5), r, dang="chọn định danh hợp lệ")
    return q("Định danh nào **không** hợp lệ trong Python?", r.choice(sai), r.sample(hop_le, 4), r, dang="chọn định danh không hợp lệ")


def c2(r):
    return pool(r, [
        ("khối lệnh: thụt lề", "Thành phần nào xác định các câu lệnh thuộc cùng khối lệnh sau `if`?", "Mức thụt lề",
         ["Cặp dấu ngoặc tròn", "Dấu ngoặc nhọn", "Cặp dấu ngoặc vuông"], False),
        ("dấu : sau tiêu đề", "Tiêu đề của các câu lệnh `if`, `for`, `while`, `def` kết thúc bằng ký hiệu nào?", "Dấu hai chấm",
         ["Dấu chấm phẩy", "Dấu ngoặc nhọn", "Dấu chấm"], False),
        ("chú thích #", "Ký hiệu nào bắt đầu một dòng chú thích trong Python?", "#", ["//", "/*", "--"], True),
        ("lệnh pass", "Câu lệnh nào không làm gì, dùng để giữ chỗ cho một khối lệnh còn trống?", "pass", ["continue", "break", "return"], True),
        ("phân biệt hoa thường", "Trong cùng một chương trình, hai tên `Diem` và `diem` là gì?", "Hai biến khác nhau",
         ["Cùng một biến", "Tên không hợp lệ", "Chỉ khác nhau khi ở trong hàm"], False),
        ("kiểu bool", "Giá trị `True` có kiểu dữ liệu nào?", "bool", ["int", "str", "NoneType"], True),
    ])


def c3(r):
    v = r.randint(10, 99)
    a, b = r.randint(2, 9), r.randint(2, 9)
    dang = r.choice(["input trả về str", "cộng hai input", "đọc số nguyên", "int của chuỗi số thực"])
    if dang == "input trả về str":
        return q(f"Người dùng gõ {v} rồi nhấn Enter. Giá trị do `input()` trả về là gì?", f"'{v}'", [f"{v}", f"{v}.0", f"[{v}]"], r, dang=dang)
    if dang == "cộng hai input":
        code = 'x = input()\ny = input()\nprint(x + y)'
        return q(f"Người dùng lần lượt gõ {a} và {b} (mỗi lần nhấn Enter). Chương trình in ra gì?", f"{a}{b}",
                 [a + b, "TypeError", f"{a} {b}"], r, code=code, dang=dang)
    if dang == "đọc số nguyên":
        return q("Lệnh nào đọc một số nguyên từ bàn phím và lưu vào n?", "n = int(input())",
                 ["n = input(int())", "n = int.input()", "n = input().int()"], r, dang=dang)
    x = f"{a}.{b}"
    assert run(f'int("{x}")') == "ValueError"
    return q(f"Người dùng gõ {x} rồi nhấn Enter. Lệnh `n = int(input())` cho kết quả gì?", "ValueError", [a, a + 1, x], r, dang=dang)


def c4(r):
    dang = r.choice(["// với số âm", "% với số âm", "lũy thừa kết hợp phải", "thứ tự ưu tiên"])
    if dang == "// với số âm":
        a, b = r.randint(5, 19), r.randint(2, 6)
        if a % b == 0:
            raise Lai
        a, b = (-a, b) if r.random() < 0.6 else (a, -b)
        c = a // b
        return q(f"Kết quả của biểu thức `{a} // {b}` là gì?", c, [int(a / b), round(a / b, 2), c + 1], r, dang=dang)
    if dang == "% với số âm":
        a, b = r.randint(5, 19), r.randint(3, 7)
        if a % b == 0:
            raise Lai
        a = -a
        c = a % b
        return q(f"Kết quả của biểu thức `{a} % {b}` là gì?", c, [int(math.fmod(a, b)), b - c, -c], r, dang=dang)
    if dang == "lũy thừa kết hợp phải":
        a, b, c = r.choice([2, 3]), r.choice([2, 3]), 2
        e = f"{a} ** {b} ** {c}"
        return q(f"Kết quả của biểu thức `{e}` là gì?", eval(e), [(a ** b) ** c, a * b * c, a ** (b * c) + 1], r, dang=dang)
    a, b, c, d = r.randint(2, 9), r.randint(2, 5), r.randint(2, 3), r.randint(2, 6)
    e = f"{a} + {b} * {c} ** 2 // {d}"
    return q(f"Kết quả của biểu thức `{e}` là gì?", eval(e),
             [(a + b) * c ** 2 // d, a + (b * c) ** 2 // d, a + b * c * 2 // d, a + b * (c ** 2 // d)], r, dang=dang)


def c5(r):
    a, b = r.choice([(0, 10), (1, 100), (5, 9), (18, 60), (0, 4)])
    dang = r.choice(["đoạn kể cả đầu mút", "khoảng không kể đầu mút", "nửa khoảng", "nằm ngoài đoạn", "De Morgan"])
    if dang == "đoạn kể cả đầu mút":
        return q(f"Biểu thức nào đúng khi d thuộc đoạn từ {a} đến {b}, kể cả hai đầu mút?", f"{a} <= d <= {b}",
                 [f"{a} < d <= {b}", f"d >= {a} or d <= {b}", f"{a} <= d < {b}"], r, dang=dang)
    if dang == "khoảng không kể đầu mút":
        return q(f"Biểu thức nào đúng khi d lớn hơn {a} và nhỏ hơn {b}?", f"{a} < d < {b}",
                 [f"{a} <= d <= {b}", f"d > {a} or d < {b}", f"{a} < d <= {b}"], r, dang=dang)
    if dang == "nửa khoảng":
        return q(f"Biểu thức nào đúng khi d lớn hơn hoặc bằng {a} và nhỏ hơn {b}?", f"{a} <= d < {b}",
                 [f"{a} < d <= {b}", f"d >= {a} or d < {b}", f"{a} <= d <= {b}"], r, dang=dang)
    if dang == "nằm ngoài đoạn":
        return q(f"Biểu thức nào đúng khi d nằm ngoài đoạn từ {a} đến {b}?", f"d < {a} or d > {b}",
                 [f"d < {a} and d > {b}", f"{a} <= d <= {b}", f"d <= {a} or d >= {b}"], r, dang=dang)
    x, y = r.randint(2, 9), r.randint(2, 9)
    return q(f"Biểu thức `not (a > {x} and b < {y})` tương đương với biểu thức nào?", f"a <= {x} or b >= {y}",
             [f"a <= {x} and b >= {y}", f"a < {x} or b > {y}", f"a > {x} or b < {y}"], r, dang=dang)


def c6(r):
    dang = r.choice(["format .2f", "f-string .1f", "round kiểu ngân hàng", "sep và end"])
    if dang == "format .2f":
        x = r.choice([7.5, 3.1, 12.25, 0.5, 9.0, 4.125])
        code = f'print(format({x}, ".2f"))'
        c = run(code)
        return q("Lệnh dưới đây in ra dòng nào?", c, [format(x, ".3f"), f"{x}%", format(x, ".1f") + "0" if format(x, ".1f") + "0" != c else str(x) + "2",
                                                       c.replace(".", ".0", 1)], r, code=code, dang=dang)
    if dang == "f-string .1f":
        x = r.choice([2.46, 7.35, 1.04, 5.57, 3.99])
        code = f'x = {x}\nprint(f"{{x:.1f}}")'
        c = run(code)
        return q("Đoạn code dưới đây in ra gì?", c, [str(x), f"{math.floor(x * 10) / 10}", f"{x:.2f}", "x:.1f"], r, code=code, dang=dang)
    if dang == "round kiểu ngân hàng":
        a, b = r.choice([(2.5, 3.5), (0.5, 1.5), (4.5, 5.5), (6.5, 7.5)])
        code = f"print(round({a}), round({b}))"
        c = run(code)
        ra, rb = math.floor(a + 0.5), math.floor(b + 0.5)
        return q("Lệnh dưới đây in ra gì?", c, [f"{ra} {rb}", f"{int(a)} {int(b)}", f"{ra} {int(b)}"], r, code=code, dang=dang)
    a, b, c3_ = r.sample(range(1, 10), 3)
    s, e = r.choice([("-", "!"), ("*", "."), ("/", "#"), (", ", ";")])
    code = f'print({a}, {b}, {c3_}, sep="{s}", end="{e}")'
    c = run(code)
    return q("Lệnh dưới đây in ra gì?", c, [f"{a} {b} {c3_}{e}", f"{a}{e}{b}{e}{c3_}{s}", f"{a}{s}{b}{s}{c3_}{s}{e}", f"{a}{s}{b}{s}{c3_}"], r, code=code, dang=dang)


# ---------------- 7–10: range, vòng lặp ----------------
def c7(r):
    s = r.choice([-3, -2, 2, 3, 4])
    a, b = (r.randint(8, 15), r.randint(0, 3)) if s < 0 else (r.randint(0, 4), r.randint(9, 15))
    lst = list(range(a, b, s))
    if len(lst) < 3:
        raise Lai
    dang = r.choice(["list(range) bước âm/dương", "sum(range)", "len(range)"])
    if dang == "sum(range)":
        code = f"print(sum(range({a}, {b}, {s})))"
        inc = list(range(a, b + (1 if s > 0 else -1), s))
        return q("Lệnh dưới đây in ra gì?", sum(lst), [sum(inc), sum(lst[:-1]), sum(lst) - a, sum(range(a + 1, b, s))], r, code=code, dang=dang)
    if dang == "len(range)":
        code = f"print(len(range({a}, {b}, {s})))"
        return q("Lệnh dưới đây in ra gì?", len(lst), [len(lst) + 1, len(lst) - 1, abs(b - a)], r, code=code, dang=dang)
    code = f"print(list(range({a}, {b}, {s})))"
    inc = list(range(a, b + (1 if s > 0 else -1), s))
    return q("Lệnh dưới đây in ra gì?", lst, [inc, lst[:-1], list(range(a + (1 if s > 0 else -1), b, s)), lst[1:]], r, code=code,
             dang="list(range) bước " + ("âm" if s < 0 else "dương"))


def c8(r):
    a, b = r.randint(0, 2), r.randint(5, 8)
    k = r.randint(a + 1, b - 2)
    lenh = r.choice(["continue", "break"])
    code = f'for i in range({a}, {b}):\n    if i == {k}:\n        {lenh}\n    print(i, end="")'
    c = run(code)
    khac = "break" if lenh == "continue" else "continue"
    ws = [run(code.replace(lenh, khac)), "".join(str(i) for i in range(a, b)), run(code.replace(f"range({a}, {b})", f"range({a}, {b + 1})")),
          run(code.replace(f"i == {k}", f"i == {k + 1}"))]
    return q("Vòng lặp sau in ra dòng nào?", c, ws, r, code=code, dang=f"for + {lenh}")


def c9(r):
    dang = r.choice(["while: nhập lại khi nhỏ hơn", "while: nhập lại khi ngoài đoạn", "while: đếm số lần lặp"])
    if dang == "while: nhập lại khi nhỏ hơn":
        k = r.randint(1, 9)
        return q(f"Cần nhập lại n trong khi n nhỏ hơn {k}. Điều kiện nào phù hợp cho vòng `while`?", f"n < {k}",
                 [f"n > {k}", f"n <= {k}", f"n >= {k}"], r, dang=dang)
    if dang == "while: nhập lại khi ngoài đoạn":
        a, b = r.choice([(0, 9), (1, 10), (0, 100), (1, 12)])
        return q(f"Cần nhập lại n khi n nằm ngoài đoạn từ {a} đến {b}. Điều kiện nào phù hợp cho vòng `while`?", f"n < {a} or n > {b}",
                 [f"n < {a} and n > {b}", f"{a} <= n <= {b}", f"n <= {a} or n >= {b}"], r, dang=dang)
    a, b, s = r.randint(0, 3), r.randint(10, 20), r.randint(3, 5)
    code = f"i, dem = {a}, 0\nwhile i < {b}:\n    i += {s}\n    dem += 1\nprint(i, dem)"
    c = run(code)
    return q("Đoạn code sau in ra gì?", c, [run(code.replace("i < ", "i <= ")), run(code.replace("i < ", "i + 1 < ")),
                                            f"{int(c.split()[0]) - s} {int(c.split()[1]) - 1}", f"{c.split()[0]} {int(c.split()[1]) + 1}"], r, code=code, dang=dang)


def c10(r):
    dang = r.choice(["đếm ước", "đếm bội của k", "đếm số chẵn", "tìm lớn nhất", "tổng chữ số"])
    if dang == "đếm ước":
        code = "dem = 0\nfor i in range(1, n + 1):\n    if ____:\n        dem += 1"
        c, ws, tests = "n % i == 0", ["n // i == 0", "i % n == 0", "n % i == 1"], [(f"n = {n}\n", len([i for i in range(1, n + 1) if n % i == 0])) for n in (6, 12, 7)]
        hoi = "Với n là số nguyên dương, điều kiện nào giúp đoạn mã đếm đúng số ước dương của n?"
    elif dang == "đếm bội của k":
        k = r.randint(3, 7)
        code = f"dem = 0\nfor i in range(1, 101):\n    if ____:\n        dem += 1"
        c, ws, tests = f"i % {k} == 0", [f"{k} % i == 0", f"i // {k} == 0", f"i % {k} == 1"], [("", 100 // k)]
        hoi = f"Điều kiện nào giúp đoạn mã đếm đúng số các số từ 1 đến 100 chia hết cho {k}?"
    elif dang == "đếm số chẵn":
        code = "dem = 0\nfor x in a:\n    if ____:\n        dem += 1"
        c, ws, tests = "x % 2 == 0", ["x / 2 == 0", "x % 2 == 1", "x // 2 == 0"], [("a = [3, 8, 6, 1, 0]\n", 3)]
        hoi = "Với a là danh sách số nguyên, điều kiện nào giúp đoạn mã đếm đúng số phần tử chẵn?"
    elif dang == "tìm lớn nhất":
        code = "lon = a[0]\nfor x in a:\n    if ____:\n        lon = x"
        c, ws, tests = "x > lon", ["x < lon", "x == lon", "lon > x"], [("a = [3, 8, 6, 1]\n", 8), ("a = [5]\n", 5)]
        hoi = "Điều kiện nào giúp đoạn mã tìm đúng phần tử lớn nhất của danh sách a?"
    else:
        code = "s = 0\nwhile n > 0:\n    s += n % 10\n    n = ____"
        c, ws, tests = "n // 10", ["n % 10", "n / 10", "n - 10"], [("n = 4725\n", 18)]
        hoi = "Với n là số nguyên dương, biểu thức nào điền vào chỗ trống để s là tổng các chữ số của n?"
    ket = "dem" if "dem" in code else "lon" if "lon" in code else "s"
    for truoc, mong in tests:
        assert run(truoc + code.replace("____", c) + f"\nprint({ket})") == str(mong), (dang, truoc)
    return q(hoi, c, ws, r, code=code, dang=dang)


# ---------------- 11–16: hàm, module, đệ quy ----------------
def c11(r):
    d = r.randint(1, 5)
    expr = r.choice(["a + b", "a - b", "a * 10 + b", "a * b - a"])
    x, y = r.sample(range(1, 9), 2)
    dang = r.choice(["gọi bằng tên tham số", "dùng giá trị mặc định", "thiếu đối số bắt buộc"])
    call = {"gọi bằng tên tham số": f"b={x}, a={y}", "dùng giá trị mặc định": f"{y}", "thiếu đối số bắt buộc": f"b={x}"}[dang]
    code = f"def f(a, b={d}):\n    return {expr}\nprint(f({call}))"
    c = run(code)
    goi_khac = [f"{x}, {y}", f"{y}", f"{x}", f"{y}, {x}", f"{y}, {d}"]
    ws = [run(code.replace(f"f({call})", f"f({g})")) for g in goi_khac] + ["TypeError"]
    return q("Lệnh cuối in ra gì?", c, ws, r, code=code, dang=dang)


def c12(r):
    a, b, c_ = r.sample(range(1, 10), 3)
    dang = r.choice(["*args nhận tuple", "*args một phần tử", "*args rỗng", "**kwargs nhận dict"])
    if dang == "*args nhận tuple":
        return q(f"Khi gọi `f({a}, {b}, {c_})` với định nghĩa `def f(a, *args): ...`, args nhận giá trị nào?", repr((b, c_)),
                 [repr([b, c_]), repr(((b, c_),)), repr((a, b, c_))], r, dang=dang)
    if dang == "*args một phần tử":
        return q(f"Khi gọi `f({a})` với định nghĩa `def f(*args): ...`, args nhận giá trị nào?", repr((a,)),
                 [repr(a), repr([a]), "()"], r, dang=dang)
    if dang == "*args rỗng":
        return q(f"Khi gọi `f({a}, {b})` với định nghĩa `def f(a, b, *args): ...`, args nhận giá trị nào?", "()",
                 ["None", repr((a, b)), "TypeError"], r, dang=dang)
    return q(f"Khi gọi `f(x={a}, y={b})` với định nghĩa `def f(**kw): ...`, kw nhận giá trị nào?", repr({"x": a, "y": b}),
             [repr(("x", "y")), repr([("x", a), ("y", b)]), repr((a, b))], r, dang=dang)


def c13(r):
    ham = r.choice([("căn bậc hai của 16", "sqrt", "16"), ("phần nguyên dưới của 7.8", "floor", "7.8"), ("5 giai thừa", "factorial", "5"),
                    ("ước chung lớn nhất của 12 và 18", "gcd", "12, 18"), ("phần nguyên trên của 7.2", "ceil", "7.2")])
    ten, f, arg = ham
    kieu = r.choice(["import math as m", "import math", f"from math import {f}"])
    opts = {"import math as m": f"m.{f}({arg})", "import math": f"math.{f}({arg})", f"from math import {f}": f"{f}({arg})"}
    dung = opts[kieu]
    sai = [v for k, v in opts.items() if k != kieu] + [f"m.math.{f}({arg})", f"math.m.{f}({arg})"]
    assert run(f"{kieu}\nprint({dung})") not in ("NameError", "AttributeError")
    assert all(run(f"{kieu}\nprint({s})") in ("NameError", "AttributeError") for s in sai)
    return q(f"Cho dòng lệnh `{kieu}`. Lời gọi nào tính được {ten}?", dung, sai, r, dang=kieu.replace(f" {f}", " ..."))


def c14(r):
    f = r.choice(["diem", "tinh_luong", "thu_vien", "xu_ly", "bai_tap"])
    return pool(r, [
        ("__main__: khi nào chạy", f'Trong tệp {f}.py, khối `if __name__ == "__main__":` chạy khi nào?', f"Khi chạy trực tiếp {f}.py.",
         [f"Khi tệp khác gọi import {f}.", f"Khi tệp khác gọi from {f} import *.", f"Khi tệp khác gọi import {f} as m."], False),
        ("__name__ khi được import", f"Khi tệp {f}.py được tệp khác import, biến `__name__` trong {f}.py có giá trị nào?", f'"{f}"',
         ['"__main__"', f'"{f}.py"', '"main"'], True),
        ("__name__ khi chạy trực tiếp", f"Khi chạy trực tiếp lệnh python {f}.py, biến `__name__` trong {f}.py có giá trị nào?", '"__main__"',
         [f'"{f}"', f'"{f}.py"', "None"], True),
        ("from ... import", f"Lệnh nào cho phép gọi trực tiếp hàm tinh() (không cần tiền tố) từ module {f}?", f"from {f} import tinh",
         [f"import {f}", f"import tinh from {f}", f"import {f}.tinh as {f}"], True),
    ])


DE_QUY = {
    "giai thừa": ("gt(n)", "giai thừa của n", "def gt(n):\n    if ____:\n        return 1\n    return n * gt(n - 1)", "gt", math.factorial,
                  "n == 0", ["n == 1", "n == 2", "n < 0"]),
    "tổng 1..n": ("tong(n)", "tổng 1 + 2 + ... + n", "def tong(n):\n    if ____:\n        return 0\n    return n + tong(n - 1)", "tong",
                  lambda n: n * (n + 1) // 2, "n == 0", ["n == 1", "n > 0", "n == 2"]),
    "lũy thừa 2^n": ("lt(n)", "2 mũ n", "def lt(n):\n    if ____:\n        return 1\n    return 2 * lt(n - 1)", "lt",
                     lambda n: 2 ** n, "n == 0", ["n == 1", "n < 0", "n == 2"]),
    "đếm chữ số": ("dcs(n)", "số chữ số của n", "def dcs(n):\n    if ____:\n        return 1\n    return 1 + dcs(n // 10)", "dcs",
                   lambda n: len(str(n)), "n < 10", ["n == 0", "n < 0", "n <= 10"]),
}


def c15(r):
    dang = r.choice(list(DE_QUY))
    _, mo_ta, code, ten, dung_ham, c, ws = DE_QUY[dang]
    def chay(dk, n):
        return run(code.replace("____", dk) + f"\nprint({ten}({n}))")
    assert all(chay(c, n) == str(dung_ham(n)) for n in range(0, 12))
    for w in ws:
        assert any(chay(w, n) != str(dung_ham(n)) for n in range(0, 12)), (dang, w)
    return q(f"Để hàm trả về {mo_ta} với mọi số nguyên n >= 0, điều kiện dừng nào điền được vào chỗ trống?", c, ws, r, code=code, dang=dang)


def c16(r):
    dang = r.choice(["tổ hợp", "chỉnh hợp", "tổ hợp (dạng khác)"])
    gt = math.factorial
    if dang == "chỉnh hợp":
        c, ws, mong = "gt(n) // gt(n - k)", ["gt(n) // gt(k)", "gt(n) // (gt(k) * gt(n - k))", "gt(n) * gt(n - k)"], math.perm
        hoi = "Cho gt(n) trả về n!. Biểu thức nào tính số chỉnh hợp chập k của n phần tử, với 0 <= k <= n?"
    else:
        c, ws, mong = "gt(n) // (gt(k) * gt(n - k))", ["gt(n) * gt(k) // gt(n - k)", "gt(n) // gt(k) * gt(n - k)", "gt(n) // (gt(k) + gt(n - k))"], math.comb
        hoi = ("Cho gt(n) trả về n!. Biểu thức nào tính số tổ hợp chập k của n phần tử, với 0 <= k <= n?" if dang == "tổ hợp" else
               "Cho gt(n) trả về n!. Biểu thức nào tính số cách chọn k bạn từ n bạn (không phân biệt thứ tự)?")
    g = {"gt": gt}
    cap = [(n, k) for n in range(1, 8) for k in range(0, n + 1)]
    assert all(ev(c, {**g, "n": n, "k": k}) == mong(n, k) for n, k in cap)
    assert all(any(ev(w, {**g, "n": n, "k": k}) != mong(n, k) for n, k in cap) for w in ws)
    return q(hoi, c, ws, r, dang=dang)


CHUYEN = [("int(-3.9)", "-4"), ("int(7.8)", "8"), ('float("4")', "4"), ("float(3)", "3"), ('str(5) * 2', "10"), ('bool("0")', "False"),
          ('bool("")', "True"), ('int("12") + 3', "123"), ("round(2.5)", "3"), ("7 / 2", "3"), ("6 / 2", "3"), ("int(True) + 1", "True1")]


def c17(r):
    (e1, s1), (e2, s2) = r.sample(CHUYEN, 2)
    code = f"print({e1}, {e2})"
    c = run(code)
    d1, d2 = c.split(" ")
    return q("Lệnh dưới đây in ra gì?", c, [f"{s1} {d2}", f"{d1} {s2}", f"{s1} {s2}"], r, code=code, dang="ép kiểu int/float/str/bool")


# ---------------- 18–21: chuỗi ----------------
def c18(r):
    s = r.choice(["PYTHON", "BANKING", "PROGRAM", "KIEMTRA", "HOCVIEN", "DATABASE", "NGANHANG"])
    n = len(s)
    dang = r.choice(["cắt chỉ số âm", "cắt có bước", "cắt chỉ số dương"])
    if dang == "cắt chỉ số âm":
        a = -r.randint(3, n - 1)
        b = -r.randint(1, -a - 1)
        e = f"[{a}:{b}]"
        alts = [f"[{a}:{b + 1}]" if b + 1 < 0 else f"[{a}:]", f"[{a - 1}:{b}]", f"[{a + 1}:{b}]", f"[{a}:{b - 1}]"]
    elif dang == "cắt có bước":
        e = r.choice(["[::-1]", "[::2]", "[1::2]", "[::-2]", "[-2::-2]"])
        alts = ["[::2]", "[1::2]", "[::-2]", "[-2::-2]", "[::-1]", "[:-1]"]
    else:
        a = r.randint(1, 3)
        b = r.randint(a + 2, n - 1)
        e = f"[{a}:{b}]"
        alts = [f"[{a}:{b + 1}]", f"[{a - 1}:{b}]", f"[{a + 1}:{b + 1}]", f"[{a - 1}:{b - 1}]"]
    code = f'print("{s}"{e})'
    c = run(code)
    return q("Lệnh dưới đây in ra chuỗi nào?", c, [run(f'print("{s}"{x})') for x in alts if x != e], r, code=code, dang=dang)


def c19(r):
    s, sub, vang = r.choice([("ababa", "ba", "c"), ("banana", "an", "x"), ("abcabc", "bc", "d"), ("lalala", "al", "o"), ("mississippi", "ss", "z"),
                             ("hoc hoc hoc", "oc", "x")])
    dang = r.choice(["find", "rfind", "count", "find không thấy", "index không thấy"])
    e = {"find": f's.find("{sub}")', "rfind": f's.rfind("{sub}")', "count": f's.count("{sub}")', "find không thấy": f's.find("{vang}")',
         "index không thấy": f's.index("{vang}")'}[dang]
    c = run(f's = "{s}"\nprint({e})')
    ws = [s.find(sub), s.rfind(sub), s.count(sub), -1, s.find(sub) + 1, len(s), 0, "None"]
    return q(f'Nếu s = "{s}", biểu thức `{e}` trả về gì?', c, ws, r, dang=dang)


def c20(r):
    y, m, d = r.randint(2024, 2030), r.randint(1, 12), r.randint(13, 28)
    hh, mm = r.randint(13, 23), r.randint(10, 59)
    mau = r.choice([("%Y-%m-%d", "năm, tháng, ngày", f"{y}-{m:02d}-{d}"), ("%d/%m/%Y", "ngày, tháng, năm", f"{d}/{m:02d}/{y}"),
                    ("%m-%d-%Y", "tháng, ngày, năm", f"{m:02d}-{d}-{y}"), ("%Y/%m/%d %H:%M", "năm, tháng, ngày, giờ, phút", f"{y}/{m:02d}/{d} {hh}:{mm}")])
    fmt, thu_tu, chuoi = mau
    dang = r.choice(["strptime", "strftime"])
    if dang == "strptime":
        sai = [fmt.replace("%m", "%M"), fmt.replace("%Y", "%y"), fmt.replace("%d", "%D"), fmt.replace("%m", "%_").replace("%d", "%m").replace("%_", "%d")]
        dung = dt.datetime(y, m, d, hh, mm) if "%H" in fmt else dt.datetime(y, m, d)
        assert dt.datetime.strptime(chuoi, fmt) == dung
        for s in sai:
            try:
                kq = dt.datetime.strptime(chuoi, s)
            except Exception:  # noqa: BLE001
                continue
            assert kq != dung, s
        return q(f'Mẫu nào dùng với `datetime.strptime` để đọc chuỗi "{chuoi}" theo thứ tự {thu_tu}?', f'"{fmt}"', [f'"{s}"' for s in sai], r, dang=dang)
    code = f'from datetime import date\nprint(date({y}, {m}, {d % 10 or 5}).strftime("%d/%m/%Y"))'
    c = run(code)
    dd = d % 10 or 5
    return q("Đoạn code dưới đây in ra gì?", c, [f"{dd}/{m}/{y}", f"{m:02d}/{dd:02d}/{y}", f"{y}/{m:02d}/{dd:02d}", f"{dd:02d}/{m:02d}/{y % 100}"],
             r, code=code, dang=dang)


def c21(r):
    dang = r.choice(["split() theo khoảng trắng", "split(',')", "join", "split rồi in"])
    if dang == "split() theo khoảng trắng":
        g = {"s": "Nguyen An"}
        c, ws = "s.split()", ["s.strip()", "s.splitlines()", 's.split(",")']
        assert ev(c, g) == ["Nguyen", "An"] and all(not (isinstance(ev(w, g), list) and len(ev(w, g)) == 2) for w in ws)
        return q("Người dùng gõ hai từ cách nhau bởi đúng một dấu cách vào chuỗi s. Lệnh nào tách hai từ thành hai phần tử?", c, ws, r, dang=dang)
    if dang == "split(',')":
        g = {"s": "3,5,7"}
        c, ws = 's.split(",")', ["s.split()", 's.strip(",")', "list(s)"]
        assert ev(c, g) == ["3", "5", "7"] and all(ev(w, g) != ["3", "5", "7"] for w in ws)
        return q('Chuỗi s = "3,5,7". Lệnh nào cho danh sách ["3", "5", "7"]?', c, ws, r, dang=dang)
    if dang == "join":
        g = {"a": ["x", "y", "z"]}
        c, ws = '"-".join(a)', ['a.join("-")', '"-".split(a)', '"".join(a, "-")']
        assert ev(c, g) == "x-y-z" and all(ev(w, g) != "x-y-z" for w in ws)
        return q('Với a = ["x", "y", "z"], lệnh nào tạo ra chuỗi "x-y-z"?', c, ws, r, dang=dang)
    w = r.sample(["an", "binh", "chi", "dung", "ha"], 3)
    s = r.choice([" ", "  "]).join(w)
    code = f'print("{s}".split())'
    c = run(code)
    return q("Lệnh dưới đây in ra gì?", c, [repr(s.split(" ")), repr(w)[:-1] + ", '']", repr(s), str(w).replace("'", "")], r, code=code, dang=dang)


# ---------------- 22–31: list, tuple, dict ----------------
def ds_lap(r):
    x = r.randint(2, 9)
    a = r.sample([v for v in range(1, 10) if v != x], 3)
    i, j = sorted(r.sample(range(4), 2))
    a.insert(i, x)
    a.insert(j + 1, x)
    return a, x


def c22(r):
    a, x = ds_lap(r)
    dang = r.choice(["remove xóa lần đầu", "del theo chỉ số", "pop(i) rồi in"])
    if dang == "remove xóa lần đầu":
        code = f"a = {a}\na.remove({x})\nprint(a)"
        last = len(a) - 1 - a[::-1].index(x)
        ws = [[v for v in a if v != x], a[:last] + a[last + 1:], a[:x] + a[x + 1:] if x < len(a) else a, a]
    elif dang == "del theo chỉ số":
        i = r.randint(1, 3)
        code = f"a = {a}\ndel a[{i}]\nprint(a)"
        ws = [a[:i - 1] + a[i:], a[:i + 1] + a[i + 2:], [v for v in a if v != a[i]], a]
    else:
        i = r.randint(0, 3)
        code = f"a = {a}\nx = a.pop({i})\nprint(x, a)"
        b = a[:i] + a[i + 1:]
        ws = [f"{a[-1]} {a[:-1]}", f"{i} {b}", f"{a[i]} {a}", f"{a[i + 1]} {a[:i + 1] + a[i + 2:]}"]
    return q("Lệnh cuối in ra gì?", run(code), ws, r, code=code, dang=dang)


def c23(r):
    a = r.sample(range(1, 10), 3)
    x = r.choice([v for v in range(1, 10) if v not in a])
    dang = r.choice(["insert", "insert chỉ số âm", "append danh sách", "append trả về None"])
    if dang == "insert":
        i = r.randint(1, 2)
        code = f"a = {a}\na.insert({i}, {x})\nprint(a)"
        ws = [a[:i + 1] + [x] + a[i + 1:], a[:i] + [x] + a[i + 1:], a + [x], [x] + a]
    elif dang == "insert chỉ số âm":
        code = f"a = {a}\na.insert(-1, {x})\nprint(a)"
        ws = [a + [x], a[:1] + [x] + a[1:], [x] + a, a[:-1] + [x]]
    elif dang == "append danh sách":
        y = r.choice([v for v in range(1, 10) if v not in a and v != x])
        code = f"a = {a}\na.append([{x}, {y}])\nprint(len(a), a[-1])"
        ws = [f"5 {y}", f"4 {y}", f"5 [{x}, {y}]", "TypeError"]
    else:
        code = f"a = {a}\nb = a.append({x})\nprint(b)"
        ws = [a + [x], a, x, "TypeError"]
    return q("Lệnh cuối in ra gì?", run(code), ws, r, code=code, dang=dang)


def c24(r):
    x = r.randint(2, 9)
    return pool(r, [
        ("pop() lấy và xóa cuối", "Lệnh nào lấy ra phần tử cuối của danh sách a và đồng thời xóa phần tử đó?", "a.pop()",
         ["a.remove(-1)", "a.remove(a[0])", "a.pop(0)"], True),
        ("pop(0) lấy và xóa đầu", "Lệnh nào lấy ra phần tử đầu tiên của danh sách a và đồng thời xóa phần tử đó?", "a.pop(0)",
         ["a.pop()", "a.remove(0)", "del a[-1]"], True),
        ("append thêm cuối", f"Lệnh nào thêm giá trị {x} vào cuối danh sách a?", f"a.append({x})", [f"a.add({x})", f"a.insert({x})", f"a.push({x})"], True),
        ("sort tại chỗ", "Lệnh nào sắp xếp chính danh sách a theo thứ tự tăng dần (thay đổi a)?", "a.sort()", ["sorted(a)", "a.sorted()", "sort(a)"], True),
        ("reverse tại chỗ", "Lệnh nào đảo ngược thứ tự các phần tử của chính danh sách a (thay đổi a)?", "a.reverse()",
         ["reversed(a)", "a[::-1]", "a.sort(reverse=True)"], True),
        ("remove theo giá trị", f"Lệnh nào xóa phần tử có giá trị {x} xuất hiện đầu tiên trong danh sách a?", f"a.remove({x})",
         [f"a.pop({x})", f"del a[{x}]", f"a.delete({x})"], True),
    ])


def c25(r):
    v = r.randint(2, 9)
    return pool(r, [
        ("tuple một phần tử", f"Biểu thức nào tạo tuple chứa đúng một phần tử có giá trị {v}?", f"({v},)", [f"({v})", f"[{v},]", f"({v}, {v})"], True),
        ("kiểu của (v)", f"Biểu thức `type(({v}))` cho kết quả là kiểu nào?", "int", ["tuple", "list", "str"], True),
        ("tuple không sửa được", f"Với t = (1, 2, 3), lệnh `t[0] = {v}` cho kết quả gì?", "TypeError", [f"t thành ({v}, 2, 3)", "IndexError", f"t thành ({v}, 1, 2, 3)"], False),
        ("tuple rỗng", "Biểu thức nào tạo một tuple rỗng?", "()", ["(,)", "[]", "{}"], True),
    ])


def c26(r):
    chu = r.choice(["ABC", "XYZ", "MNP"])
    t = [r.choice(chu) for _ in range(r.randint(4, 6))]
    x = r.choice(t)
    dang = r.choice(["tuple.count", "tuple.index", "toán tử in và len"])
    tt = "(" + ", ".join(f'"{c}"' for c in t) + ")"
    if dang == "tuple.count":
        code = f'print({tt}.count("{x}"))'
        ws = [t.index(x), len(t), t.count(x) + 1, 0, 1]
    elif dang == "tuple.index":
        code = f'print({tt}.index("{x}"))'
        ws = [t.index(x) + 1, t.count(x), len(t) - 1 - t[::-1].index(x), -1]
    else:
        y = r.choice([c for c in chu if c not in t] or ["Q"])
        code = f't = {tt}\nprint("{x}" in t, "{y}" in t, len(t))'
        ws = [f"True True {len(t)}", f"False False {len(t)}", f"True False {len(t) - 1}", f"1 0 {len(t)}"]
    return q("Lệnh dưới đây in ra gì?", run(code), ws, r, code=code, dang=dang)


def c27(r):
    if r.random() < 0.5:
        goc = r.choice(["abcdef", "pqrstu", "ghijkl"])[:5]
        vt = r.randint(1, 3)
        t = tuple(goc[:vt] + goc[vt + 1:])
        moi = goc[vt]
        tt, mm = "(" + ", ".join(f'"{c}"' for c in t) + ")", f'"{moi}"'
        dich = tuple(goc)
    else:
        goc = list(range(1, 6))
        vt = r.randint(1, 3)
        t = tuple(goc[:vt] + goc[vt + 1:])
        moi, mm = goc[vt], str(goc[vt])
        tt, dich = repr(t), tuple(goc)
    c = f"t[:{vt}] + ({mm},) + t[{vt}:]"
    ws = [f"t[:{vt}] + ({mm}) + t[{vt}:]", f"t[:{vt + 1}] + ({mm},) + t[{vt}:]", f"t[:{vt - 1}] + ({mm},) + t[{vt - 1}:]", f"t[:{vt}] + [{mm}] + t[{vt}:]"]
    g = {"t": t}
    assert ev(c, g) == dich and all(ev(w, g) != dich for w in ws)
    dich_s = "(" + ", ".join(f'"{c}"' if isinstance(c, str) else str(c) for c in dich) + ")"
    return q(f"Cho t = {tt}. Biểu thức nào tạo tuple {dich_s}?", c, ws, r, dang="ghép tuple bằng cắt lát")


def c28(r):
    k1, k2, k3 = r.sample(["A", "B", "C", "D", "E"], 3)
    v1, v2 = r.sample(range(1, 10), 2)
    mac = r.choice([0, -1])
    d = {k1: v1, k2: v2}
    dang = r.choice(["get có mặc định", "in get/khóa thiếu"])
    if dang == "get có mặc định":
        c = f'd.get("{k3}", {mac})'
        ws = [f'd.pop("{k3}", {mac + 1})', f'd.get("{k3}")', f'd.setdefault("{k3}", {mac})', f'd["{k3}"]']
        def ok(e):
            g = {"d": dict(d)}
            return ev(e, g) == mac and g["d"] == d
        assert ok(c) and not any(ok(w) for w in ws)
        return q(f"Cho d = {d!r}. Biểu thức nào trả về {mac} khi thiếu khóa \"{k3}\", đồng thời giữ nguyên d?".replace("'", '"'), c, ws, r, dang=dang)
    code = f'd = {d!r}\nprint(d.get("{k1}", {mac}), d.get("{k3}", {mac}))'.replace("'", '"')
    c = run(code)
    return q("Lệnh dưới đây in ra gì?", c, [f"{v1} None", f"{mac} {mac}", f"{v1} KeyError", "KeyError", f"{k1} {mac}"], r, code=code, dang=dang)


def c29(r):
    k1, k2 = r.sample(["A", "B", "C"], 2)
    a, b, c_ = r.sample(range(1, 10), 3)
    dang = r.choice(["khóa trùng trong dict", "gán khóa mới và ghi đè"])
    if dang == "khóa trùng trong dict":
        code = f'd = {{"{k1}": {a}, "{k2}": {b}, "{k1}": {c_}}}\nprint(len(d), d["{k1}"])'
        ws = [f"3 {c_}", f"2 {a}", f"3 {a}", "KeyError"]
    else:
        code = f'd = {{"{k1}": {a}}}\nd["{k2}"] = {b}\nd["{k1}"] = {c_}\nprint(len(d), d["{k1}"])'
        ws = [f"3 {c_}", f"2 {a}", f"3 {a}", f"1 {c_}"]
    return q("Lệnh dưới đây in ra gì?", run(code), ws, r, code=code, dang=dang)


def c30(r):
    return pool(r, [
        ("items(): cặp khóa, giá trị", "Với d là từ điển, `d.items()` cho phép duyệt các phần tử dưới dạng nào?", "Cặp (khóa, giá trị)",
         ["Cặp (chỉ số, khóa)", "Cặp (giá trị, khóa)", "Cặp (chỉ số, giá trị)"], False),
        ("duyệt for k in d", "Với d là từ điển, vòng lặp `for k in d:` cho k lần lượt nhận gì?", "Các khóa của d",
         ["Các giá trị của d", "Các cặp (khóa, giá trị)", "Các chỉ số 0, 1, 2, ..."], False),
        ("kiểm tra khóa", 'Biểu thức nào kiểm tra khóa "A" có trong từ điển d hay không?', '"A" in d',
         ['"A" in d.values()', 'd.has("A")', 'd.contains("A")'], True),
        ("kiểu không làm khóa", "Giá trị thuộc kiểu nào **không** dùng được làm khóa của từ điển?", "list", ["tuple", "str", "int"], True),
    ])


def c31(r):
    k = r.choice(["A", "B", "X"])
    d0 = {k: r.randint(1, 9), "Z": r.randint(1, 9)}
    dang = r.choice(["pop xóa và lưu", "del xóa khóa", "update gộp từ điển"])
    if dang == "pop xóa và lưu":
        c = f'x = d.pop("{k}")'
        ws = [f'x = d["{k}"]; d["{k}"] = 0', f'x = d.pop("{k}", 0); d["{k}"] = x', f'x = d.get("{k}")']
        def ok(s):
            g = {"d": dict(d0)}
            try:
                exec(s, g)
            except Exception:  # noqa: BLE001
                return False
            return k not in g["d"] and g.get("x") == d0[k]
        assert ok(c) and not any(ok(w) for w in ws)
        return q(f'Phương án nào xóa khóa "{k}" khỏi d và lưu giá trị trước khi xóa vào x, nếu khóa này có sẵn?', c, ws, r, dang=dang)
    if dang == "del xóa khóa":
        c = f'del d["{k}"]'
        ws = [f'd.remove("{k}")', f'd.delete("{k}")', f'd["{k}"] = None']
        def ok(s):
            g = {"d": dict(d0)}
            try:
                exec(s, g)
            except Exception:  # noqa: BLE001
                return False
            return k not in g["d"]
        assert ok(c) and not any(ok(w) for w in ws)
        return q(f'Lệnh nào xóa khóa "{k}" (đang có sẵn) khỏi từ điển d?', c, ws, r, dang=dang)
    c, ws = "d1.update(d2)", ["d1 + d2", "d1.append(d2)", "d1.extend(d2)"]
    def ok(s):
        g = {"d1": {"A": 1}, "d2": {"B": 2}}
        try:
            exec(s, g)
        except Exception:  # noqa: BLE001
            return False
        return g["d1"] == {"A": 1, "B": 2}
    assert ok(c) and not any(ok(w) for w in ws)
    return q("Lệnh nào thêm toàn bộ các cặp khóa, giá trị của từ điển d2 vào từ điển d1?", c, ws, r, dang=dang)


# ---------------- 32–38: lớp và đối tượng ----------------
def c32(r):
    return pool(r, [
        ("__init__", "Trong định nghĩa lớp, phương thức nào thiết lập trạng thái ban đầu khi tạo đối tượng?", "__init__", ["__del__", "__repr__", "__str__"], True),
        ("__str__", "Phương thức nào quyết định chuỗi được in ra khi gọi `print(obj)`?", "__str__", ["__init__", "__len__", "__eq__"], True),
        ("__len__", "Phương thức nào được gọi khi dùng `len(obj)`?", "__len__", ["__size__", "__count__", "__str__"], True),
        ("__eq__", "Phương thức nào được gọi khi so sánh hai đối tượng bằng toán tử `==`?", "__eq__", ["__cmp__", "__equal__", "__init__"], True),
        ("__add__", "Phương thức nào được gọi khi dùng toán tử `+` giữa hai đối tượng?", "__add__", ["__plus__", "__sum__", "__iadd__"], True),
    ])


def c33(r):
    lop = r.choice(["SoHoc", "PhepTinh", "CapSo"])
    pt = {"hieu": "self.a - self.b", "tong": "self.a + self.b", "tich": "self.a * self.b", "du": "self.a % self.b", "thuong": "self.a // self.b"}
    ten = r.choice(list(pt))
    x, y = r.randint(6, 15), r.randint(2, 5)
    code = f"class {lop}:\n    def __init__(self, a, b):\n        self.a, self.b = a, b\n    def {ten}(self):\n        return {pt[ten]}\nprint({lop}({x}, {y}).{ten}())"
    ws = [run(code.replace(f"{lop}({x}, {y})", f"{lop}({y}, {x})"))] + [run(code.replace(pt[ten], v)) for k, v in pt.items() if k != ten] + ["TypeError"]
    return q("Lệnh cuối in ra gì?", run(code), ws, r, code=code, dang=f"gọi phương thức {ten}()")


def c34(r):
    return pool(r, [
        ("@classmethod nhận lớp", "Tham số đầu tiên của phương thức khai báo với `@classmethod` tự động nhận giá trị nào?", "Lớp dùng để gọi.",
         ["Tên của lớp dùng để gọi.", "Phương thức dùng để gọi.", "Đối tượng dùng để gọi."], False),
        ("self nhận đối tượng", "Tham số `self` của một phương thức thông thường tự động nhận giá trị nào?", "Đối tượng dùng để gọi.",
         ["Lớp dùng để gọi.", "Tên của lớp.", "Không nhận giá trị nào."], False),
        ("tên quy ước cls", "Theo quy ước, tham số đầu tiên của phương thức `@classmethod` được đặt tên là gì?", "cls", ["self", "this", "obj"], True),
    ])


def c35(r):
    k = r.randint(2, 5)
    a, b = r.randint(2, 9), r.randint(2, 9)
    dang = r.choice(["@staticmethod không có đối số ngầm định", "gọi @staticmethod qua đối tượng", "@classmethod đếm đối tượng"])
    if dang == "@staticmethod không có đối số ngầm định":
        return q("Phương thức khai báo với `@staticmethod` tự động nhận đối số nào khi được gọi qua đối tượng?", "Không có đối số ngầm định.",
                 ["Hai đối số chứa lớp và đối tượng gọi.", "Một đối số chứa đối tượng gọi.", "Một đối số chứa lớp của đối tượng gọi."], r, mono=False, dang=dang)
    if dang == "gọi @staticmethod qua đối tượng":
        code = f"class TinhToan:\n    @staticmethod\n    def cong(x, y):\n        return x + y\nt = TinhToan()\nprint(t.cong({a}, {b}))"
        return q("Đoạn code dưới đây in ra gì?", run(code), ["TypeError", f"{a}{b}", a * b], r, code=code, dang=dang)
    code = (f"class Dem:\n    so = 0\n    def __init__(self):\n        Dem.so += 1\n    @classmethod\n    def lay(cls):\n        return cls.so\n"
            + "\n".join(f"x{i} = Dem()" for i in range(k)) + "\nprint(Dem.lay())")
    return q("Đoạn code dưới đây in ra gì?", run(code), [0, 1, k + 1, "TypeError"], r, code=code, dang=dang)


def c36(r):
    dang = r.choice(["print ưu tiên __str__", "danh sách dùng __repr__", "in cả hai"])
    if dang == "print ưu tiên __str__":
        return q("Lệnh `print(sv)` ưu tiên gọi phương thức nào nếu lớp của sv định nghĩa cả `__str__` và `__repr__`?", "__str__",
                 ["__repr__", "__class__", "__init__"], r, dang=dang)
    if dang == "danh sách dùng __repr__":
        return q("Khi in một danh sách chứa đối tượng, ví dụ `print([sv])`, Python dùng phương thức nào của sv để hiển thị?", "__repr__",
                 ["__str__", "__init__", "__len__"], r, dang=dang)
    a, b = r.sample(["SV", "Sinh vien", "Hoc vien", "HV"], 2)
    code = f'class SinhVien:\n    def __str__(self):\n        return "{a}"\n    def __repr__(self):\n        return "{b}"\nsv = SinhVien()\nprint(sv, [sv])'
    c = run(code)
    return q("Đoạn code dưới đây in ra gì?", c, [f"{a} [{a}]", f"{b} [{b}]", f"{b} [{a}]"], r, code=code, dang=dang)


def c37(r):
    v = r.randint(5, 9)
    dang = r.choice(["gọi setter", "gọi getter", "setter kiểm tra giá trị"])
    if dang == "gọi setter":
        return q("Lớp SinhVien có property diem với phương thức đọc và ghi. Câu lệnh nào gọi phương thức ghi của property trên đối tượng sv?",
                 f"sv.diem = {v}", ["print(sv.diem)", f"sv.diem == {v}", "x = sv.diem"], r, dang=dang)
    if dang == "gọi getter":
        return q("Lớp SinhVien có property diem với phương thức đọc và ghi. Câu lệnh nào gọi phương thức đọc của property trên đối tượng sv?",
                 "x = sv.diem", [f"sv.diem = {v}", "del sv.diem", f"sv.diem = sv"], r, dang=dang)
    am = -r.randint(1, 5)
    code = (f"class SinhVien:\n    def __init__(self):\n        self._diem = {v}\n    @property\n    def diem(self):\n        return self._diem\n"
            f"    @diem.setter\n    def diem(self, x):\n        if x >= 0:\n            self._diem = x\nsv = SinhVien()\nsv.diem = {am}\nprint(sv.diem)")
    return q("Đoạn code dưới đây in ra gì?", run(code), [am, 0, "AttributeError"], r, code=code, dang=dang)


OOP = {
    "đóng gói": "Gom dữ liệu và phương thức liên quan vào một lớp.",
    "trừu tượng hóa": "Chọn những đặc điểm cần thiết để mô hình hóa đối tượng.",
    "đa hình": "Cài đặt cùng một phương thức theo cách riêng ở mỗi lớp.",
    "kế thừa": "Tạo lớp con từ một lớp đã có để dùng lại mã.",
}


def c38(r):
    k = r.choice(list(OOP))
    return q(f"Phát biểu nào mô tả tính {k} trong lập trình hướng đối tượng?", OOP[k], [v for kk, v in OOP.items() if kk != k], r, mono=False, dang=k)


# ---------------- 39–50: đọc chương trình tổng hợp ----------------
def doi(code, *cap):
    for a, b in cap:
        code = code.replace(a, b)
    return run(code)


def c39(r):
    t1, t2 = r.choice([(150, 100), (200, 120), (100, 50)])
    g1, g2 = r.choice([(20, 10), (30, 10), (15, 5)])
    tien = sorted(r.sample([t1, t2, t1 + 50, t2 + 20, t2 - 20, t1 - 10, t2 - 40], 5))
    code = (f"tong = 0\nfor tien in {tien}:\n    if tien >= {t1}:\n        tong += tien - {g1}\n    elif tien >= {t2}:\n        tong += tien - {g2}\nprint(tong)")
    ws = [doi(code, ("elif", "if")), doi(code, (">=", ">")), doi(code, ("print(tong)", "else:\n        tong += tien\nprint(tong)")),
          doi(code, (f"- {g1}", "- G1"), (f"- {g2}", f"- {g1}"), ("- G1", f"- {g2}"))]
    return q("Chương trình tính tổng tiền sau giảm giá cho các hóa đơn đạt ngưỡng. Dòng cuối in gì?", run(code), ws, r, code=code, dang="if/elif tích lũy")


def c40(r):
    n, t = r.randint(6, 9), r.randint(3, 12)
    m = r.choice([2, 3])
    code = f"s = 0\nfor i in range(1, {n}):\n    if i % {m} == 0:\n        continue\n    s += i\n    if s >= {t}:\n        break\nelse:\n    s += 10\nprint(i, s)"
    c = run(code)
    ws = [doi(code, ("else:\n    s += 10\n", "s += 10\n")), doi(code, ("        continue", "        pass")), doi(code, ("else:\n    s += 10\n", "")),
          doi(code, (f">= {t}", f"> {t}"))]
    return q("Vòng lặp dưới đây có `for ... else`. Chương trình in ra gì?",
             c, ws, r, code=code, dang="for-else + continue/break")


def c41(r):
    ham = "def la_nguyen_to(n):\n    if n < 2:\n        return False\n    for i in range(2, n):\n        if n % i == 0:\n            return False\n        return True\n    return True"
    g = {}
    exec(ham, g)
    def dung(n):
        return n >= 2 and all(n % i for i in range(2, n))
    sai = [n for n in range(2, 40) if g["la_nguyen_to"](n) != dung(n)]
    dung_ds = [n for n in range(0, 30) if g["la_nguyen_to"](n) == dung(n)]
    c = r.choice(sai)
    ws = r.sample(dung_ds, 4)
    return q("Hàm này có lỗi khi kiểm tra số nguyên tố. Trong bốn lời gọi được liệt kê, lời gọi nào trả về kết quả sai?", f"la_nguyen_to({c})",
             [f"la_nguyen_to({w})" for w in ws], r, code=ham, dang="tìm lỗi return trong vòng lặp")


def c42(r):
    x, d, b = r.randint(2, 6), r.randint(1, 3), r.randint(3, 6)
    k = r.choice([2, 3])
    code = f"x = {x}\ndef f(a, b={d}):\n    x = a + b\n    return x * {k}\nprint(f(x, b={b}) + x, x)"
    c = run(code)
    ws = [doi(code, (f"f(x, b={b})", "f(x)")), f"{(x + b) * k} {x}", f"{(x + b) * k + x + b} {x + b}", f"{(x + b) * k + x} {x + b}"]
    return q("Chương trình dưới đây in ra gì?", c, ws, r, code=code, dang="biến cục bộ, tham số mặc định")


def c43(r):
    dang = r.choice(["n - f(n - 1)", "tổng chữ số đệ quy", "f(n // 2) + 1", "f(n - 1) + 2 * n"])
    if dang == "n - f(n - 1)":
        k = r.randint(4, 7)
        code = f"def f(n):\n    if n <= 1:\n        return 1\n    return n - f(n - 1)\nprint(f({k}))"
    elif dang == "tổng chữ số đệ quy":
        k = r.randint(102, 987)
        code = f"def f(n):\n    if n < 10:\n        return n\n    return n % 10 + f(n // 10)\nprint(f({k}))"
    elif dang == "f(n // 2) + 1":
        k = r.randint(9, 40)
        code = f"def f(n):\n    if n <= 1:\n        return 0\n    return f(n // 2) + 1\nprint(f({k}))"
    else:
        k = r.randint(3, 5)
        code = f"def f(n):\n    if n == 0:\n        return 0\n    return f(n - 1) + 2 * n\nprint(f({k}))"
    c = run(code)
    sua = {"n - f(n - 1)": ("n - f(n - 1)", "n + f(n - 1)"), "tổng chữ số đệ quy": ("n % 10 + f(n // 10)", "n // 10 + f(n % 10)"),
           "f(n // 2) + 1": ("f(n // 2) + 1", "f(n // 2) + 2"), "f(n - 1) + 2 * n": ("2 * n", "n")}[dang]
    ws = [doi(code, (f"f({k}))", f"f({k + 1}))")), doi(code, (f"f({k}))", f"f({k - 1}))")), doi(code, ("return 1\n", "return 0\n"), ("return 0\n", "return 1\n")),
          doi(code, sua)]
    return q("Với hàm đệ quy sau, chương trình in ra giá trị nào?", c, ws, r, code=code, dang=dang)


HO, DEM, TEN_NG = ["Nguyen", "Tran", "Le", "Pham", "Hoang", "Vu", "Dang", "Bui"], ["Van", "Thi", "Minh", "Duc", "Ngoc", "Thanh"], ["Anh", "Binh", "Hoa", "Long", "Mai", "Son", "Trang", "Tung"]
CONG_THUC = ["parts[-1] + parts[0][0] + parts[1][0]", "parts[0][0] + parts[1][0] + parts[-1]", "parts[-1] + parts[0][0] + parts[-1][0]",
             "parts[-1] + parts[1][0] + parts[0][0]", "parts[-1] + parts[0][-1] + parts[1][-1]", "parts[1] + parts[0][0] + parts[-1][0]"]


def c44(r):
    ten = [r.choice(HO), r.choice(DEM), r.choice(TEN_NG)]
    if len({t[0] for t in ten}) < 3:
        raise Lai
    s = " " + "  ".join("".join(ch.upper() if r.random() < 0.5 else ch.lower() for ch in w) for w in ten) + " "
    ct = r.choice(CONG_THUC[:2])
    code = f's = "{s}"\nparts = s.strip().lower().split()\nma = {ct}\nprint(ma.upper())'
    ws = [doi(code, (ct, k)) for k in CONG_THUC if k != ct]
    return q("Chương trình tạo mã nhân viên từ họ tên. Dòng cuối in ra gì?", run(code), ws, r, code=code, dang="strip/lower/split + chỉ số")


def c45(r):
    a = sorted(r.sample(range(1, 10), 4))
    y = r.choice([v for v in range(1, 10) if v not in a])
    x = r.choice(a[1:3])
    sao = r.choice(["a[:]", "a.copy()", "list(a)"])
    code = f"a = {a}\nb = {sao}\nb[1:3] = [{y}]\na.remove({x})\nprint(a[1], b[1], len(b))"
    ws = [doi(code, (f"b = {sao}", "b = a")), doi(code, ("b[1:3] = ", "b[1] = "), (f"[{y}]\na", f"{y}\na")), doi(code, ("b[1:3]", "b[1:1]")),
          doi(code, ("b[1:3]", "b[1:2]"))]
    return q("Sau khi vừa sao chép vừa sửa danh sách, chương trình in gì?", run(code), ws, r, code=code, dang="sao chép list + gán lát cắt")


def c46(r):
    ten = r.sample(TEN, 4)
    tuoi = [r.choice([19, 20]) for _ in range(4)]
    diem = r.sample(range(5, 10), 4)
    ds = list(zip(ten, tuoi, diem))
    key = r.choice(["(t[1], -t[2])", "(-t[2], t[1])", "(t[1], t[2])"])
    code = f"ds = {ds!r}\nkq = sorted(ds, key=lambda t: {key})\nprint(kq[0][0], kq[-1][0])".replace("'", '"')
    alts = ["(t[1], -t[2])", "(-t[2], t[1])", "(t[1], t[2])", "(t[2], t[1])", "(-t[1], t[2])"]
    ws = [doi(code, (key, k)) for k in alts if k != key] + [doi(code, ("kq[-1][0]", "kq[2][0]"))]
    return q("Danh sách chứa các tuple (tên, tuổi, điểm). Sau khi sắp xếp, chương trình in gì?", run(code), ws, r, code=code, dang="sorted + key lambda tuple")


def c47(r):
    ma = ["A", "B", "C", "D"]
    gia = {m: r.randint(2, 9) for m in ma[:3]}
    ton = {m: r.randint(1, 4) for m in ["A", "B", "D"]}
    k = r.choice([2, 3])
    code = (f"gia = {gia!r}\nton = {ton!r}\ntong = 0\nfor ma, sl in ton.items():\n    if sl >= {k}:\n        tong += gia.get(ma, 0) * sl\nprint(tong)").replace("'", '"')
    ws = [doi(code, (f">= {k}", f"> {k}")), doi(code, (f"    if sl >= {k}:\n    ", "")), "KeyError", doi(code, ("* sl", ""))]
    return q(f"Chương trình dùng hai từ điển để tính tiền các mặt hàng còn ít nhất {k} đơn vị. Kết quả in ra là gì?", run(code), ws, r, code=code,
             dang="duyệt dict + get mặc định")


def c48(r):
    ghe = r.randint(6, 10)
    ve = [r.randint(1, 5) for _ in range(4)]
    code = f"ghe, da_ban = {ghe}, 0\nfor so_ve in {ve}:\n    if so_ve > ghe:\n        continue\n    ghe -= so_ve\n    da_ban += so_ve\nprint(da_ban, ghe)"
    c = run(code)
    if c == doi(code, ("continue", "break")):
        raise Lai
    ws = [doi(code, ("continue", "break")), doi(code, ("so_ve > ghe", "so_ve >= ghe")), doi(code, ("    if so_ve > ghe:\n        continue\n", ""))]
    return q("Chương trình bán vé theo thứ tự yêu cầu. Mỗi yêu cầu chỉ được chấp nhận khi còn đủ ghế cho cả nhóm. Dòng cuối in gì?", c, ws, r, code=code,
             dang="vòng lặp + continue cập nhật trạng thái")


def c49(r):
    v0, d, v1 = r.choice([20, 40, 60]), r.choice([5, 10]), r.choice([30, 50, 70])
    thu_tu = r.choice(["đối tượng trước", "lớp trước"])
    if thu_tu == "đối tượng trước":
        than = f"a.toc_do += {d}\nXe.toc_do = {v1}"
    else:
        than = f"Xe.toc_do = {v1}\na.toc_do += {d}"
    code = f"class Xe:\n    toc_do = {v0}\na = Xe()\nb = Xe()\n{than}\nprint(a.toc_do, b.toc_do, Xe.toc_do)"
    c = run(code)
    gt = sorted({v0, v0 + d, v1, v1 + d})
    ws = [f"{x} {y} {z}" for x in gt for y in gt for z in gt if (x, y, z) != tuple(map(int, c.split())) and z in (v1, v0 + d, v1 + d) and y in (v0, v1, v0 + d)]
    r.shuffle(ws)
    return q("Sau khi cập nhật thuộc tính của lớp và của đối tượng, chương trình in gì?", c, ws, r, code=code, dang="thuộc tính lớp và thuộc tính đối tượng: " + thu_tu)


def c50(r):
    e0, k, m = r.randint(3, 6), r.randint(1, 2), r.randint(1, 2)
    chung = r.random() < 0.7
    tao = "a, b = Den(p), Den(p)" if chung else "a, b = Den(p), Den(Pin())"
    code = ("class Pin:\n    def __init__(self):\n        self.nang_luong = " + str(e0) + "\nclass Den:\n    def __init__(self, pin):\n        self.pin = pin\n"
            "    def bat(self):\n        self.pin.nang_luong -= 1\np = Pin()\n" + tao + "\n" + "a.bat()\n" * k + "b.bat()\n" * m + "print(p.nang_luong, b.pin.nang_luong)")
    c = run(code)
    gt = sorted({e0, e0 - k, e0 - m, e0 - k - m})
    ws = [f"{x} {y}" for x in gt for y in gt if f"{x} {y}" != c]
    r.shuffle(ws)
    hoi = "Hai đèn trong chương trình dùng chung một viên pin. Chương trình in ra gì?" if chung else "Hai đèn trong chương trình dưới đây dùng pin như thế nào? Chương trình in ra gì?"
    return q(hoi, c, ws, r, code=code, dang="hai đèn dùng chung pin" if chung else "hai đèn dùng pin riêng")


CAU = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15, c16, c17, c18, c19, c20, c21, c22, c23, c24, c25,
       c26, c27, c28, c29, c30, c31, c32, c33, c34, c35, c36, c37, c38, c39, c40, c41, c42, c43, c44, c45, c46, c47, c48, c49, c50]
assert len(CAU) == SO_CAU

# ---------------- Mẫu câu bổ sung: mỗi câu có thêm nhiều mẫu khác nội dung (tình huống, cấu trúc code, hướng hỏi) ----------------
THEM = {i: [] for i in range(1, SO_CAU + 1)}


def mau(i):
    def dk(f):
        THEM[i].append(f)
        return f
    return dk


def ly(i, dang, text, c, ws, mono=True):
    """Câu lý thuyết cố định: thêm làm một mẫu riêng của câu i."""
    THEM[i].append(lambda r: q(text, c, ws, r, mono=mono, dang=dang))


def hop_le(s):
    try:
        compile(s, "<de>", "exec")
        return True
    except SyntaxError:
        return False


# Câu 1: định danh, phép gán
@mau(1)
def _(r):
    kw = r.choice(["lambda", "global", "pass", "yield", "class", "return", "while"])
    ws = [kw.capitalize(), "_" + kw, kw + "_", kw[:-1]]
    assert keyword.iskeyword(kw) and not any(keyword.iskeyword(w) for w in ws)
    return q("Tên nào là từ khóa của Python, không dùng làm tên biến được?", kw, ws, r, dang="nhận biết từ khóa")


@mau(1)
def _(r):
    w, v = r.choice(TU), r.randint(2, 9)
    c = f"{w}, x = {v}, {v + 1}"
    ws = [f"{v}{w} = {v}", f"{w} + 1 = {v}", f"if = {v}", f"{w} = = {v}"]
    assert hop_le(c) and not any(hop_le(x) for x in ws)
    return q("Lệnh gán nào viết đúng cú pháp Python?", c, ws, r, dang="lệnh gán đúng cú pháp")


@mau(1)
def _(r):
    a, b = r.sample(range(2, 10), 2)
    code = f"a, b = {a}, {b}\na, b = b, a + b\nprint(a, b)"
    seq = f"{b} {2 * b}"
    return q("Đoạn code dưới đây in ra gì?", run(code), [seq, f"{a} {a + b}", f"{b} {a}", f"{a + b} {b}"], r, code=code, dang="gán đồng thời nhiều biến")


@mau(1)
def _(r):
    v = r.randint(2, 9)
    code = f"x = y = {v}\nx = x + 1\nprint(x, y)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{v + 1} {v + 1}", f"{v} {v}", f"{v} {v + 1}", "SyntaxError"], r, code=code, dang="gán chuỗi x = y = v")


# Câu 2: cú pháp khối lệnh, chú thích, lỗi cú pháp
ly(2, "chú thích nhiều dòng", "Cách nào thường dùng để viết một đoạn chú thích (docstring) nhiều dòng trong Python?", '""" ... """',
   ["/* ... */", "<!-- ... -->", "{# ... #}"])
ly(2, "IndentationError", "Khi các dòng trong cùng một khối lệnh thụt lề không đều nhau, Python báo lỗi gì?", "IndentationError",
   ["NameError", "TypeError", "ValueError"])
ly(2, "biến được tạo khi gán", "Trong Python, một biến được tạo ra khi nào?", "Khi được gán giá trị lần đầu.",
   ["Khi khai báo kiểu dữ liệu cho biến.", "Khi chương trình bắt đầu chạy.", "Khi biến được in ra bằng print()."], mono=False)
ly(2, "end trong print", 'Lệnh `print("A", end="")` khác `print("A")` ở điểm nào?', "Không xuống dòng sau khi in.",
   ["In thêm một dấu cách.", "Không in gì cả.", "In chữ A hai lần."], mono=False)


@mau(2)
def _(r):
    v = r.randint(2, 9)
    dung = f"if x > {v}:\n    print(x)"
    sai = [f"if x > {v}\n    print(x)", f"if (x > {v}) {{\n    print(x)\n}}", f"if x > {v}:\nprint(x)", f"if x > {v} then:\n    print(x)"]
    assert hop_le(dung) and not any(hop_le(s) for s in sai)
    return q(f"Đoạn nào viết đúng cú pháp lệnh if (in x khi x lớn hơn {v})?", dung.replace("\n", " ⏎ "), [s.replace("\n", " ⏎ ") for s in sai], r,
             dang="nhận biết if đúng cú pháp")


# Câu 3: nhập xuất
@mau(3)
def _(r):
    a, b = r.sample(range(2, 10), 2)
    c = "a, b = map(int, input().split())"
    ws = ["a, b = int(input().split())", "a, b = input().split()", "a, b = int(input()), int(input())"]
    def thu(s):
        it = iter([f"{a} {b}", f"{a} {b}"])
        g = {"input": lambda *_: next(it)}
        try:
            exec(s, g)
        except Exception:  # noqa: BLE001
            return False
        return g.get("a") == a and g.get("b") == b
    assert thu(c) and not any(thu(w) for w in ws)
    return q(f"Người dùng gõ {a} {b} trên cùng một dòng. Lệnh nào gán a = {a}, b = {b} dưới dạng số nguyên?", c, ws, r, dang="map(int, input().split())")


@mau(3)
def _(r):
    v = r.randint(2, 9)
    k = r.randint(2, 3)
    code = f"x = input()\nprint(x * {k})"
    return q(f"Người dùng gõ {v} rồi nhấn Enter. Chương trình in ra gì?", run(code.replace("input()", f'"{v}"')), [v * k, "TypeError", f"{v} " * (k - 1) + f"{v}"],
             r, code=code, dang="nhân chuỗi nhập vào")


@mau(3)
def _(r):
    v = r.choice(["3.5", "12", "abc", "-7"])
    return q(f"Người dùng gõ {v} rồi nhấn Enter. Lệnh `print(type(input()))` in ra gì?", "<class 'str'>",
             ["<class 'int'>", "<class 'float'>", "<class 'input'>"], r, dang="type(input())")


# Câu 4: toán tử số học
@mau(4)
def _(r):
    a, b = r.randint(10, 40), r.randint(3, 7)
    code = f"print(divmod({a}, {b}))"
    return q("Lệnh dưới đây in ra gì?", run(code), [f"({a // b}, {a / b:.1f})", f"({a % b}, {a // b})", f"[{a // b}, {a % b}]", f"{a // b} {a % b}"], r, code=code, dang="divmod")


@mau(4)
def _(r):
    a = r.randint(2, 6)
    e = f"-{a} ** 2"
    return q(f"Kết quả của biểu thức `{e}` là gì?", eval(e), [a * a, -2 * a, 2 * a], r, dang="dấu âm và lũy thừa")


@mau(4)
def _(r):
    a, b = r.choice([(8, 4), (9, 3), (10, 5), (6, 2)])
    code = f"print({a} / {b}, {a} // {b})"
    return q("Lệnh dưới đây in ra gì?", run(code), [f"{a // b} {a // b}", f"{a / b} {a / b}", f"{a // b} {a / b}"], r, code=code, dang="/ luôn cho số thực")


@mau(4)
def _(r):
    a, b, c = r.randint(10, 30), r.randint(3, 7), r.randint(2, 4)
    e = f"{a} % {b} * {c}"
    return q(f"Kết quả của biểu thức `{e}` là gì?", eval(e), [a % (b * c), (a % b) + c, a % b], r, dang="% và * cùng mức ưu tiên")


# Câu 5: logic, so sánh
@mau(5)
def _(r):
    a, b = r.sample([0, 3, 5, 7], 2)
    code = f"print({a} and {b}, {a} or {b})"
    return q("Lệnh dưới đây in ra gì?", run(code), ["False True", f"{b} {a}", "True True", f"{a} {a}"], r, code=code, dang="and/or trả về toán hạng")


@mau(5)
def _(r):
    x = r.randint(1, 12)
    e = f"x > 3 and x < 8 or x == 10"
    return q(f"Với x = {x}, biểu thức `{e}` có giá trị nào?", ev(e, {"x": x}), [not ev(e, {"x": x}), "SyntaxError", "None"], r, dang="ưu tiên and trước or")


@mau(5)
def _(r):
    n = r.randint(2, 50)
    return pool(r, [
        ("điều kiện số chẵn", "Biểu thức nào đúng khi n là số chẵn?", "n % 2 == 0", ["n / 2 == 0", "n % 2 == 1", "n // 2 == 0"], True),
        ("điều kiện năm nhuận", "Biểu thức nào đúng khi năm y là năm nhuận (chia hết cho 4 nhưng không chia hết cho 100, hoặc chia hết cho 400)?",
         "y % 4 == 0 and y % 100 != 0 or y % 400 == 0", ["y % 4 == 0 or y % 100 != 0 and y % 400 == 0", "y % 4 == 0 and y % 400 == 0",
                                                          "y % 4 == 0 and (y % 100 != 0 or y % 400 != 0)"], True),
    ])


# Câu 6: định dạng đầu ra
@mau(6)
def _(r):
    n = r.randint(1, 99)
    code = f'print(f"{{{n}:03d}}")'
    return q("Lệnh dưới đây in ra gì?", run(code), [str(n), f"{n}00", f"{n}.000", f"3{n}"], r, code=code, dang="f-string :03d")


@mau(6)
def _(r):
    x = r.choice([8.5, 7.25, 9.0, 6.75])
    code = f'print("Diem: " + str({x}))'
    return q("Lệnh dưới đây in ra gì?", run(code), [f"Diem: {int(x)}", "TypeError", f"Diem: + {x}", f'"Diem: {x}"'], r, code=code, dang="nối chuỗi với str()")


@mau(6)
def _(r):
    x = r.choice([3.14159, 2.71828, 1.41421, 1.73205])
    code = f'print("%.2f" % {x})'
    return q("Lệnh dưới đây in ra gì?", run(code), [f"{x:.3f}", f"{x}", f"{x:.1f}", "%.2f"], r, code=code, dang="định dạng kiểu %")


# Câu 7: range
@mau(7)
def _(r):
    a, s = r.randint(10, 20), r.choice([2, 3])
    lst = list(range(a, a - 4 * s, -s))[:4]
    c = f"range({a}, {lst[-1] - 1}, -{s})"
    ws = [f"range({a}, {lst[-1]}, -{s})", f"range({lst[-1]}, {a + 1}, {s})", f"range({a}, {lst[-1] - 1}, {s})", f"range({a}, {lst[-1] - s - 1}, -{s})"]
    assert list(eval(c)) == lst and all(list(eval(w)) != lst for w in ws)
    return q(f"Lệnh nào tạo dãy {', '.join(map(str, lst))}?", c, ws, r, dang="chọn range tạo dãy cho trước")


@mau(7)
def _(r):
    n = r.randint(4, 9)
    code = f"print(list(range({n}))[-2])"
    return q("Lệnh dưới đây in ra gì?", run(code), [n - 1, n, n - 3, "IndexError"], r, code=code, dang="range một tham số + chỉ số âm")


@mau(7)
def _(r):
    a, b, s = r.randint(1, 3), r.randint(10, 14), r.randint(3, 4)
    code = f'for i in range({a}, {b}, {s}):\n    print(i, end=" ")'
    c = run(code).strip()
    return q("Vòng lặp dưới đây in ra gì?", c, [" ".join(map(str, range(a, b + 1, s))), " ".join(map(str, range(a + s, b, s))), " ".join(map(str, range(a, b, s + 1)))],
             r, code=code, dang="for với range có bước")


# Câu 8: vòng lặp for
@mau(8)
def _(r):
    n = r.randint(3, 5)
    code = f"dem = 0\nfor i in range({n}):\n    for j in range(i):\n        dem += 1\nprint(dem)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [n * n, n * (n + 1) // 2, n * (n - 1)], r, code=code, dang="hai vòng for lồng nhau")


@mau(8)
def _(r):
    s = r.choice(["python", "banana", "lap trinh", "giao dien", "hoc vien"])
    code = f'dem = 0\nfor ch in "{s}":\n    if ch in "aeiou":\n        dem += 1\nprint(dem)'
    c = run(code)
    return q("Đoạn code dưới đây đếm gì và in ra giá trị nào?", c, [len(s), len(s) - int(c), int(c) + 1], r, code=code, dang="for duyệt chuỗi")


@mau(8)
def _(r):
    a = r.sample(range(1, 20), 5)
    k = r.choice(a[1:4])
    code = f"for x in {a}:\n    if x == {k}:\n        print(\"Tim thay\", x)\n        break\nelse:\n    print(\"Khong co\")"
    return q("Đoạn code dưới đây in ra gì?", run(code), ["Khong co", f"Tim thay {k}\nKhong co".replace("\n", " "), f"Tim thay {a.index(k)}"], r, code=code,
             dang="for tìm kiếm + break + else")


# Câu 9: while
@mau(9)
def _(r):
    t = r.randint(8, 25)
    code = f"s, n = 0, 0\nwhile True:\n    n += 1\n    s += n\n    if s > {t}:\n        break\nprint(n, s)"
    c = run(code)
    n, s = map(int, c.split())
    return q("Đoạn code dưới đây in ra gì?", c, [f"{n - 1} {s - n}", f"{n + 1} {s + n + 1}", f"{n} {s - n}"], r, code=code, dang="while True + break")


@mau(9)
def _(r):
    k = r.randint(3, 6)
    sai = f"while i < {k}: i -= 1"
    dung_k = [f"while i < {k}: i += 1", f"while i > {k}: i += 1", f"while i < {k}: i += 2", f"while i != {k}: i += 1"]
    def lap_mai(s):
        dk, than = s[6:].split(": ")
        g = {"i": 0}
        exec(f"dem = 0\nwhile ({dk}) and dem < 1000:\n    {than}\n    dem += 1", g)
        return g["dem"] == 1000
    assert lap_mai(sai) and not any(lap_mai(x) for x in dung_k)
    return q("Với i = 0 ban đầu, vòng lặp nào **không bao giờ dừng**?", sai, dung_k, r, dang="nhận biết vòng lặp vô hạn")


@mau(9)
def _(r):
    n = r.randint(100, 999)
    code = f"n, dem = {n}, 0\nwhile n > 0:\n    n //= 10\n    dem += 1\nprint(dem)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [2, 4, n // 10, 0], r, code=code, dang="while đếm chữ số")


# Câu 10: điền vào chỗ trống
@mau(10)
def _(r):
    code = "r = 0\nwhile n > 0:\n    r = ____\n    n //= 10"
    c, ws = "r * 10 + n % 10", ["r + n % 10", "r * 10 + n // 10", "n % 10 * 10 + r"]
    assert run("n = 4725\n" + code.replace("____", c) + "\nprint(r)") == "5274"
    assert all(run("n = 4725\n" + code.replace("____", w) + "\nprint(r)") != "5274" for w in ws)
    return q("Với n là số nguyên dương, biểu thức nào điền vào chỗ trống để r là số đảo ngược của n?", c, ws, r, code=code, dang="đảo ngược số")


@mau(10)
def _(r):
    code = 'dem = 0\nfor ch in s:\n    if ____:\n        dem += 1'
    c, ws = 'ch in "aeiou"', ['s in "aeiou"', 'ch == "aeiou"', '"aeiou" in ch']
    t = "giao trinh"
    assert run(f's = "{t}"\n' + code.replace("____", c) + "\nprint(dem)") == "4"
    assert all(run(f's = "{t}"\n' + code.replace("____", w) + "\nprint(dem)") != "4" for w in ws)
    return q("Điều kiện nào giúp đoạn mã đếm đúng số nguyên âm (a, e, i, o, u) trong chuỗi chữ thường s?", c, ws, r, code=code, dang="đếm nguyên âm")


@mau(10)
def _(r):
    code = "tich = 1\nfor i in range(1, n + 1):\n    ____"
    c, ws = "tich *= i", ["tich += i", "tich *= n", "tich = i"]
    assert run("n = 5\n" + code.replace("____", c) + "\nprint(tich)") == "120"
    assert all(run("n = 5\n" + code.replace("____", w) + "\nprint(tich)") != "120" for w in ws)
    return q("Lệnh nào điền vào chỗ trống để tich là n! (n giai thừa)?", c, ws, r, code=code, dang="tính giai thừa bằng vòng lặp")


# Câu 11: hàm, đối số, giá trị trả về
@mau(11)
def _(r):
    v = r.randint(2, 9)
    code = f"def f():\n    print({v})\nx = f()\nprint(x)"
    return q("Chương trình dưới đây in ra gì?", run(code).replace("\n", " ⏎ "), [f"{v} ⏎ {v}", f"None ⏎ {v}", str(v), "None"], r, code=code, dang="hàm không return trả về None")


@mau(11)
def _(r):
    a, b = r.sample(range(2, 9), 2)
    code = f"def f(x, y):\n    return x + y, x * y\nkq = f({a}, {b})\nprint(kq)"
    return q("Chương trình dưới đây in ra gì?", run(code), [f"{a + b}", f"[{a + b}, {a * b}]", f"{a + b} {a * b}", f"({a * b}, {a + b})"], r, code=code, dang="return nhiều giá trị")


@mau(11)
def _(r):
    a, b = r.sample(range(2, 9), 2)
    code = f"def f(a, b):\n    return a - b\nprint(f(a={a}, {b}))"
    return q("Chương trình dưới đây cho kết quả gì?", run(code), [a - b, b - a, "TypeError"], r, code=code, dang="đối số vị trí sau đối số tên")


# Câu 12: *args, **kwargs
@mau(12)
def _(r):
    a = r.sample(range(1, 10), r.randint(3, 4))
    code = f"def tong(*so):\n    return sum(so)\nprint(tong({', '.join(map(str, a))}))"
    return q("Chương trình dưới đây in ra gì?", run(code), [a[0], len(a), "TypeError"], r, code=code, dang="*args tính tổng")


@mau(12)
def _(r):
    a = r.sample(range(1, 10), 3)
    code = f"def f(x, y, z):\n    return x * 100 + y * 10 + z\nds = {a}\nprint(f(*ds))"
    return q("Chương trình dưới đây in ra gì?", run(code), ["TypeError", sum(a), a[2] * 100 + a[1] * 10 + a[0]], r, code=code, dang="gọi hàm với *danh sách")


@mau(12)
def _(r):
    k = r.randint(2, 4)
    keys = r.sample(["ten", "tuoi", "lop", "diem", "que"], k)
    code = f"def f(**tt):\n    return len(tt)\nprint(f({', '.join(f'{x}={i}' for i, x in enumerate(keys, 1))}))"
    return q("Chương trình dưới đây in ra gì?", run(code), [0, k * 2, "TypeError"], r, code=code, dang="len(**kwargs)")


# Câu 13: module
@mau(13)
def _(r):
    v = -r.choice([1.5, 2.5, 3.7, 4.2, 6.8])
    code = f"import math\nprint(math.floor({v}), math.ceil({v}))"
    f, c = math.floor(v), math.ceil(v)
    return q("Chương trình dưới đây in ra gì?", run(code), [f"{c} {f}", f"{c} {c}", f"{f} {f}", f"{int(v)} {round(v)}"], r, code=code, dang="floor/ceil với số âm")


@mau(13)
def _(r):
    a, b = r.choice([(1, 6), (0, 9), (1, 10), (5, 10)])
    return q(f"Sau `import random`, lời gọi nào có thể trả về cả {a} và {b}?", f"random.randint({a}, {b})",
             [f"random.randrange({a}, {b})", f"random.random({a}, {b})", f"random.randint({a + 1}, {b})"], r, dang="random.randint gồm hai đầu")


@mau(13)
def _(r):
    k = r.choice([2, 3, 4])
    code = f"from math import pi\nprint(round(pi, {k}))"
    return q("Chương trình dưới đây in ra gì?", run(code), [f"{math.pi:.{k + 1}f}", "3.14" if k != 2 else "3.142", "NameError", f"{math.pi:.{k - 1}f}"], r, code=code,
             dang="from math import pi")


# Câu 14: module, __name__
ly(14, "module là tệp .py", "Trong Python, một module là gì?", "Một tệp .py chứa mã Python.",
   ["Một hàm có từ khóa def.", "Một lớp có phương thức __init__.", "Một thư mục bất kỳ."], mono=False)
ly(14, "import chạy mã một lần", "Một module được import hai lần trong cùng chương trình. Mã ở cấp cao nhất của module chạy mấy lần?", "1 lần",
   ["2 lần", "0 lần", "Mỗi lần gọi hàm của module chạy 1 lần"], mono=False)
ly(14, "import tìm tệp", "Lệnh `import tien_ich` sẽ tìm và nạp tệp nào?", "tien_ich.py", ["tien_ich.txt", "__init__.py", "main.py"])


# Câu 15: điều kiện dừng đệ quy (thêm mẫu)
for _ten, _mo, _code, _ham, _dung, _c, _ws in [
    ("fibonacci", "số Fibonacci thứ n (F0 = 0, F1 = 1)", "def fib(n):\n    if ____:\n        return n\n    return fib(n - 1) + fib(n - 2)", "fib",
     lambda n: [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89][n], "n <= 1", ["n == 1", "n == 0", "n < 0"]),
    ("đảo chuỗi", "chuỗi s viết ngược", 'def dao(s):\n    if ____:\n        return ""\n    return dao(s[1:]) + s[0]', "dao",
     None, 's == ""', ['len(s) == 1', 's[0] == ""', "s == None"]),
    ("tổng chữ số", "tổng các chữ số của n", "def tcs(n):\n    if ____:\n        return n\n    return n % 10 + tcs(n // 10)", "tcs",
     lambda n: sum(map(int, str(n))), "n < 10", ["n == 1", "n < 0", "n > 10"]),
]:
    def _mk(ten=_ten, mo=_mo, code=_code, ham=_ham, dung=_dung, c=_c, ws=_ws):
        def f(r):
            tests = ["", "a", "ab", "python"] if ham == "dao" else list(range(0, 12)) if ham == "fib" else list(range(0, 12)) + [345, 4725]
            mong = (lambda s: s[::-1]) if ham == "dao" else dung
            def chay(dk, v):
                return run(code.replace("____", dk) + f"\nprint({ham}({v!r}))")
            assert all(chay(c, v) == str(mong(v)) for v in tests), ten
            for w in ws if ham != "fib" else []:  # fib với điều kiện dừng sai đệ quy theo cấp số nhân, không chạy thử
                assert any(chay(w, v) != str(mong(v)) for v in tests), (ten, w)
            dk = "mọi chuỗi s" if ham == "dao" else "mọi số nguyên n >= 0"
            return q(f"Để hàm trả về {mo} với {dk}, điều kiện dừng nào điền được vào chỗ trống?", c, ws, r, code=code, dang=ten)
        return f
    THEM[15].append(_mk())


# Câu 16: công thức qua hàm có sẵn
@mau(16)
def _(r):
    c, ws = "a * b // ucln(a, b)", ["a * b * ucln(a, b)", "ucln(a, b) // (a * b)", "(a + b) // ucln(a, b)"]
    g = {"ucln": math.gcd}
    cap = [(a, b) for a in range(1, 13) for b in range(1, 13)]
    assert all(ev(c, {**g, "a": a, "b": b}) == a * b // math.gcd(a, b) for a, b in cap)
    assert all(any(ev(w, {**g, "a": a, "b": b}) != a * b // math.gcd(a, b) for a, b in cap) for w in ws)
    return q("Cho ucln(a, b) trả về ước chung lớn nhất của a và b. Biểu thức nào tính bội chung nhỏ nhất của hai số nguyên dương a, b?", c, ws, r, dang="BCNN qua UCLN")


@mau(16)
def _(r):
    c, ws = "tong(b) - tong(a - 1)", ["tong(b) - tong(a)", "tong(b - a)", "tong(b) - tong(a) - 1"]
    g = {"tong": lambda n: n * (n + 1) // 2}
    cap = [(a, b) for a in range(1, 9) for b in range(a, 12)]
    assert all(ev(c, {**g, "a": a, "b": b}) == sum(range(a, b + 1)) for a, b in cap)
    assert all(any(ev(w, {**g, "a": a, "b": b}) != sum(range(a, b + 1)) for a, b in cap) for w in ws)
    return q("Cho tong(n) trả về 1 + 2 + ... + n (tong(0) = 0). Biểu thức nào tính tổng các số nguyên từ a đến b, với 1 <= a <= b?", c, ws, r, dang="tổng đoạn qua tổng tiền tố")


@mau(16)
def _(r):
    c, ws = "max(max(a, b), c)", ["max(a, b) + c", "max(a, b, c) - min(a, b, c)", "max(a, min(b, c))"]
    import itertools
    cap = list(itertools.product(range(-2, 4), repeat=3))
    assert all(ev(c, {"a": a, "b": b, "c": cc}) == max(a, b, cc) for a, b, cc in cap)
    assert all(any(ev(w, {"a": a, "b": b, "c": cc}) != max(a, b, cc) for a, b, cc in cap) for w in ws)
    return q("Biểu thức nào cho giá trị lớn nhất trong ba số a, b, c?", c, ws, r, dang="lồng lời gọi hàm max")


# Câu 17: ép kiểu
@mau(17)
def _(r):
    c = r.choice(['int("1.5")', 'int("abc")', 'float("x2")'])
    ws = ['int("12")', 'float("1.5")', "int(1.5)", 'str(1.5)', 'int(" 7 ")']
    assert run(f"print({c})") == "ValueError" and all(run(f"print({w})") != "ValueError" for w in ws)
    return q("Lời gọi nào gây lỗi ValueError?", c, ws, r, dang="nhận biết ValueError khi ép kiểu")


@mau(17)
def _(r):
    (e1, s1), (e2, s2) = r.sample([("bool([])", "True"), ('bool(" ")', "False"), ('int(" 42 ")', "ValueError"), ('float("1e2")', "1e2"),
                                   ("str(3.0)", "3"), ("int(9.99)", "10"), ('len(str(2026))', "TypeError")], 2)
    code = f"print({e1}, {e2})"
    c = run(code)
    d1, d2 = c.split(" ")
    return q("Lệnh dưới đây in ra gì?", c, [f"{s1} {d2}", f"{d1} {s2}", f"{s1} {s2}"], r, code=code, dang="ép kiểu bool/int/float/str (trường hợp đặc biệt)")


@mau(17)
def _(r):
    code = r.choice(['print(list("abc"))', 'print(tuple("xy"))', "print(list(range(3)) + [3])"])
    c = run(code)
    alts = {'print(list("abc"))': ["['abc']", "[a, b, c]", "abc"], 'print(tuple("xy"))': ["('xy',)", "(x, y)", "['x', 'y']"],
            "print(list(range(3)) + [3])": ["[0, 1, 2]", "[1, 2, 3]", "TypeError"]}[code]
    return q("Lệnh dưới đây in ra gì?", c, alts, r, code=code, dang="list()/tuple() từ chuỗi, range")


# Câu 18: chuỗi, chỉ số
@mau(18)
def _(r):
    s = r.choice(["PYTHON", "BANKING", "PROGRAM", "HOCVIEN"])
    k = r.randint(1, 4)
    code = f's = "{s}"\nprint(s[-{k}], s[{k}])'
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{s[-k - 1]} {s[k]}", f"{s[-k]} {s[k - 1]}", f"{s[k]} {s[-k]}"], r, code=code, dang="chỉ số âm và dương")


@mau(18)
def _(r):
    s = r.choice(["PYTHON", "BANKING", "DATA"])
    code = f's = "{s}"\ns[0] = "X"\nprint(s)'
    return q("Đoạn code dưới đây cho kết quả gì?", run(code), ["X" + s[1:], s, "IndexError"], r, code=code, dang="chuỗi bất biến")


@mau(18)
def _(r):
    s = r.choice(["AB", "XYZ", "HI"])
    k = r.randint(2, 3)
    code = f'print("{s}" * {k} + "{s}"[0])'
    return q("Lệnh dưới đây in ra gì?", run(code), [s * (k + 1), s * k + s[-1], s * k + s, "TypeError"], r, code=code, dang="nhân và nối chuỗi")


@mau(18)
def _(r):
    s = r.choice(["PYTHON", "CODE", "BANK"])
    code = f's = "{s}"\nprint(s[len(s)])'
    return q("Đoạn code dưới đây cho kết quả gì?", run(code), [s[-1], '""', s[0]], r, code=code, dang="IndexError khi vượt chỉ số")


# Câu 19: phương thức chuỗi
@mau(19)
def _(r):
    s, a, b = r.choice([("banana", "a", "o"), ("lalala", "la", "x"), ("hoc hoc hoc", "hoc", "lam")])
    k = r.randint(1, 2)
    code = f'print("{s}".replace("{a}", "{b}", {k}))'
    c = run(code)
    return q("Lệnh dưới đây in ra gì?", c, [s.replace(a, b), s.replace(a, b, k + 1), s], r, code=code, dang="replace có số lần")


@mau(19)
def _(r):
    s = r.choice(["nguyen van an", "LE THI HOA", "tRaN mInH"])
    m = r.choice(["title", "capitalize", "upper", "lower"])
    code = f'print("{s}".{m}())'
    c = run(code)
    ws = [getattr(s, k)() for k in ["title", "capitalize", "upper", "lower", "swapcase"] if k != m]
    return q("Lệnh dưới đây in ra gì?", c, ws, r, code=code, dang=f"phương thức {m}()")


@mau(19)
def _(r):
    s = r.choice(["2026.pdf", "bai_tap.py", "anh_01.png", "12345"])
    code = f's = "{s}"\nprint(s.endswith(".py"), s.isdigit(), s.startswith("2"))'
    c = run(code)
    vals = [x == "True" for x in c.split()]
    ws = [" ".join(str(v) for v in [not vals[0], vals[1], vals[2]]), " ".join(str(v) for v in [vals[0], not vals[1], vals[2]]),
          " ".join(str(v) for v in [vals[0], vals[1], not vals[2]])]
    return q("Đoạn code dưới đây in ra gì?", c, ws, r, code=code, dang="endswith/isdigit/startswith")


# Câu 20: datetime
@mau(20)
def _(r):
    y, m, d = 2026, r.choice([1, 2, 3, 12]), r.randint(26, 28)
    k = r.randint(3, 6)
    code = f"from datetime import date, timedelta\nprint(date({y}, {m}, {d}) + timedelta(days={k}))"
    c = run(code)
    kq = dt.date(y, m, d) + dt.timedelta(days=k)
    return q("Đoạn code dưới đây in ra gì?", c, [str(kq - dt.timedelta(days=1)), str(kq + dt.timedelta(days=1)), "TypeError", f"{kq.day}/{kq.month}/{kq.year}"],
             r, code=code, dang="date + timedelta")


@mau(20)
def _(r):
    m1, d1 = r.randint(1, 5), r.randint(1, 20)
    m2, d2 = m1 + r.randint(1, 3), r.randint(1, 28)
    code = f"from datetime import date\nkc = date(2026, {m2}, {d2}) - date(2026, {m1}, {d1})\nprint(kc.days)"
    c = run(code)
    return q("Đoạn code dưới đây in ra gì?", c, [(m2 - m1) * 30 + d2 - d1, int(c) + 1, int(c) - 1, "TypeError"], r, code=code, dang="hiệu hai ngày .days")


@mau(20)
def _(r):
    return q("Sau `from datetime import datetime`, mã định dạng nào trong strftime cho **phút**?", '"%M"', ['"%m"', '"%p"', '"%H"'], r, dang="mã %M và %m")


# Câu 21: split/join
@mau(21)
def _(r):
    w = r.sample(["hoc", "lap", "trinh", "python", "vui", "de"], 3)
    code = f's = "{" ".join(w)}"\nprint(" ".join(reversed(s.split())))'
    return q("Đoạn code dưới đây in ra gì?", run(code), [" ".join(w), " ".join(w)[::-1], " ".join(x[::-1] for x in w)], r, code=code, dang="đảo thứ tự từ")


@mau(21)
def _(r):
    s = r.choice(["2026-12-09", "an-binh-chi", "10-20-30"])
    k = r.randint(0, 2)
    code = f'print("{s}".split("-")[{k}])'
    parts = s.split("-")
    return q("Lệnh dưới đây in ra gì?", run(code), [parts[(k + 1) % 3], s, repr(parts[k]) if not parts[k].isdigit() else f"[{parts[k]}]", parts[k - 1]], r, code=code,
             dang="split rồi lấy phần tử")


@mau(21)
def _(r):
    s, sep = r.choice([("abc", "-"), ("xyz", "."), ("123", ", ")])
    code = f'print("{sep}".join("{s}"))'
    return q("Lệnh dưới đây in ra gì?", run(code), [f"{s}{sep}", f"{sep}{s}", "TypeError", sep.join([s])], r, code=code, dang="join trên chuỗi")


# Câu 22: xóa khỏi list
@mau(22)
def _(r):
    a = r.sample(range(1, 10), 5)
    i, j = sorted(r.sample(range(5), 2))
    if j - i < 2:
        raise Lai
    code = f"a = {a}\ndel a[{i}:{j}]\nprint(a)"
    return q("Lệnh cuối in ra gì?", run(code), [a[:i] + a[j + 1:], a[:i + 1] + a[j:], a[i:j], a[:i]], r, code=code, dang="del lát cắt")


@mau(22)
def _(r):
    a, x = ds_lap(r)
    code = f"a = {a}\nprint(a.index({x}), a.count({x}))"
    last = len(a) - 1 - a[::-1].index(x)
    return q("Lệnh cuối in ra gì?", run(code), [f"{last} 2", f"{a.index(x) + 1} 2", f"{a.index(x)} 1", f"{x} 2"], r, code=code, dang="index và count")


@mau(22)
def _(r):
    a = r.sample(range(1, 10), 4)
    code = f"a = {a}\nb = a\na.clear()\nprint(a, b)"
    return q("Lệnh cuối in ra gì?", run(code), [f"[] {a}", f"{a} []", f"None {a}"], r, code=code, dang="clear trên list dùng chung")


# Câu 23: thêm vào list
@mau(23)
def _(r):
    a = r.sample(range(1, 10), 3)
    s = r.choice(["ab", "xy", "hi"])
    code = f'a = {a}\na.extend("{s}")\nprint(a)'
    return q("Lệnh cuối in ra gì?", run(code), [a + [s], f"{a}{s}", "TypeError"], r, code=code, dang="extend với chuỗi")


@mau(23)
def _(r):
    a = r.sample(range(1, 10), 3)
    x = r.randint(1, 9)
    code = f"a = {a}\nb = a + [{x}]\nprint(len(a), len(b))"
    return q("Lệnh cuối in ra gì?", run(code), ["4 4", "3 3", "4 3"], r, code=code, dang="toán tử + không sửa list gốc")


@mau(23)
def _(r):
    a = r.sample(range(1, 10), 2)
    k = r.randint(2, 3)
    code = f"a = {a}\nprint(a * {k})"
    return q("Lệnh cuối in ra gì?", run(code), [[v * k for v in a], [a] * k, "TypeError"], r, code=code, dang="nhân list với số")


# Câu 24: thao tác list (lý thuyết)
ly(24, "kiểm tra phần tử", "Biểu thức nào kiểm tra giá trị x có nằm trong danh sách a hay không?", "x in a", ["a.has(x)", "a.find(x)", "x.in(a)"])
ly(24, "lấy phần tử cuối không xóa", "Biểu thức nào lấy phần tử cuối của danh sách a mà **không** xóa nó?", "a[-1]", ["a.pop()", "a[len(a)]", "a.last()"])
ly(24, "sao chép list", "Lệnh nào tạo b là một danh sách **mới** có cùng phần tử với a (sửa b không ảnh hưởng a)?", "b = a.copy()", ["b = a", "b == a", "b = [a]"])
ly(24, "đếm số lần xuất hiện", "Lệnh nào đếm số lần giá trị x xuất hiện trong danh sách a?", "a.count(x)", ["len(a, x)", "a.index(x)", "a.find(x)"])


# Câu 25: tuple
@mau(25)
def _(r):
    a, b = r.sample(range(1, 10), 2)
    code = f"t = ({a}, {b})\nx, y = t\nprint(y, x)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{a} {b}", f"({b}, {a})", "TypeError"], r, code=code, dang="giải nén tuple")


@mau(25)
def _(r):
    a = r.sample(range(1, 10), 2)
    code = f"t = tuple({a})\nprint(t * 2)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [str(tuple(v * 2 for v in a)), str((tuple(a), tuple(a))), "TypeError"], r, code=code, dang="nhân tuple")


ly(25, "tuple làm khóa dict", "Vì sao tuple dùng được làm khóa của từ điển còn list thì không?", "Vì tuple không thay đổi được sau khi tạo.",
   ["Vì tuple luôn ngắn hơn list.", "Vì tuple chỉ chứa số.", "Vì tuple được sắp xếp sẵn."], mono=False)


# Câu 26: hàm trên tuple, giải nén
@mau(26)
def _(r):
    t = tuple(r.sample(range(1, 20), 4))
    code = f"t = {t}\nprint(max(t) - min(t), sum(t))"
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{max(t) - min(t)} {len(t)}", f"{t[-1] - t[0]} {sum(t)}", "TypeError"], r, code=code, dang="max/min/sum trên tuple")


@mau(26)
def _(r):
    t = tuple(r.sample(range(1, 10), 4))
    code = f"a, *b = {t}\nprint(a, b)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{t[0]} {t[1:]}", f"{t[0]} {t[1]}", "ValueError"], r, code=code, dang="giải nén với *")


@mau(26)
def _(r):
    t = ((1, 2), (r.randint(3, 9), r.randint(3, 9)), (7,))
    i, j = 1, r.randint(0, 1)
    code = f"t = {t}\nprint(t[{i}][{j}], len(t))"
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{t[i][1 - j]} {len(t)}", f"{t[i][j]} 5", f"{t[0][j]} {len(t)}"], r, code=code, dang="tuple lồng nhau")


# Câu 27: tạo tuple mới
@mau(27)
def _(r):
    t = tuple(r.sample(range(1, 10), 5))
    i = r.randint(1, 3)
    dich = t[:i] + t[i + 1:]
    c = f"t[:{i}] + t[{i + 1}:]"
    ws = [f"t[:{i}] + t[{i}:]", f"t[:{i - 1}] + t[{i}:]", f"t.remove(t[{i}])", f"t[:{i + 1}] + t[{i + 2}:]"]
    g = {"t": t}
    assert ev(c, g) == dich and all(ev(w, g) != dich for w in ws)
    return q(f"Cho t = {t}. Biểu thức nào tạo tuple {dich}?", c, ws, r, dang="bỏ một phần tử")


@mau(27)
def _(r):
    t = tuple(r.sample(range(1, 10), 3))
    x = r.choice([v for v in range(1, 10) if v not in t])
    dich = t + (x,)
    c = f"t + ({x},)"
    ws = [f"t + {x}", f"t.append({x})", f"t + [{x}]", f"(t, {x})"]
    assert ev(c, {"t": t}) == dich and all(ev(w, {"t": t}) != dich for w in ws)
    return q(f"Cho t = {t}. Biểu thức nào tạo tuple {dich}?", c, ws, r, dang="thêm phần tử cuối")


@mau(27)
def _(r):
    t = tuple(r.sample(range(1, 10), 4))
    i = r.randint(1, 2)
    x = r.choice([v for v in range(10, 20)])
    dich = t[:i] + (x,) + t[i + 1:]
    c = f"t[:{i}] + ({x},) + t[{i + 1}:]"
    ws = [f"t[:{i}] + ({x},) + t[{i}:]", f"t[:{i}] + ({x}) + t[{i + 1}:]", f"t[{i}] = {x}"]
    assert ev(c, {"t": t}) == dich and all(ev(w, {"t": t}) != dich for w in ws)
    return q(f"Cho t = {t}. Biểu thức nào tạo tuple mới {dich} (thay phần tử ở vị trí {i})?", c, ws, r, dang="thay một phần tử")


# Câu 28: dict.get và các cách đọc dict
@mau(28)
def _(r):
    k1, k2 = r.sample(["A", "B", "C"], 2)
    v = r.randint(1, 9)
    code = f'd = {{"{k1}": {v}}}\nx = d.setdefault("{k2}", 0)\ny = d.setdefault("{k1}", 0)\nprint(x, y, len(d))'
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"0 0 2", f"0 {v} 1", f"None {v} 2", "KeyError"], r, code=code, dang="setdefault")


@mau(28)
def _(r):
    d = {k: r.randint(1, 9) for k in r.sample(["an", "binh", "chi", "dung"], 3)}
    k = r.choice(list(d))
    code = f'd = {d!r}\nprint(d.get("{k}", 0) + d.get("x", 10))'.replace("'", '"')
    return q("Đoạn code dưới đây in ra gì?", run(code), [d[k], 10, "KeyError", "TypeError"], r, code=code, dang="get khi khóa có và không có")


@mau(28)
def _(r):
    return q('Với d là từ điển và "K" không phải khóa của d, biểu thức nào gây lỗi KeyError?', 'd["K"]', ['d.get("K")', 'd.get("K", 0)', '"K" in d'], r,
             dang="d[k] gây KeyError")


# Câu 29: tạo và cập nhật dict
@mau(29)
def _(r):
    s = r.choice(["banana", "hoc hoc", "lalala", "mississippi"])
    ch = r.choice(sorted(set(s) - {" "}))
    code = f'dem = {{}}\nfor ch in "{s}":\n    dem[ch] = dem.get(ch, 0) + 1\nprint(dem["{ch}"], len(dem))'
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{s.count(ch)} {len(s)}", f"1 {len(set(s))}", f"{s.count(ch) + 1} {len(set(s))}"], r, code=code, dang="đếm tần suất ký tự")


@mau(29)
def _(r):
    keys = r.sample(["A", "B", "C", "D"], 3)
    vals = r.sample(range(1, 10), 3)
    code = f"d = dict(zip({keys!r}, {vals}))\nprint(d[{keys[1]!r}], len(d))".replace("'", '"')
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{vals[0]} 3", f"{vals[1]} 6", f"{keys[1]} 3", "TypeError"], r, code=code, dang="dict(zip())")


@mau(29)
def _(r):
    d = {k: r.randint(1, 9) for k in r.sample(["A", "B", "C", "D"], 3)}
    k = r.choice(list(d))
    code = f'd = {d!r}\nd["{k}"] += 5\ndel d[{list(d)[0]!r}]\nprint(len(d), sum(d.values()))'.replace("'", '"')
    c = run(code)
    return q("Đoạn code dưới đây in ra gì?", c, [f"3 {sum(d.values()) + 5}", f"2 {sum(d.values()) - d[list(d)[0]]}", "KeyError"], r, code=code, dang="cập nhật và xóa khóa")


# Câu 30: dict (lý thuyết)
ly(30, "values()", "Với d là từ điển, `d.values()` cho ta gì?", "Các giá trị của d", ["Các khóa của d", "Các cặp (khóa, giá trị)", "Số phần tử của d"], mono=False)
ly(30, "khóa không trùng", "Phát biểu nào đúng về khóa của từ điển?", "Mỗi khóa xuất hiện nhiều nhất một lần.",
   ["Hai khóa có thể trùng nhau nếu giá trị khác nhau.", "Khóa phải là số nguyên.", "Khóa luôn được sắp xếp tăng dần."], mono=False)
ly(30, "thứ tự duyệt", "Từ Python 3.7, khi duyệt `for k in d`, các khóa xuất hiện theo thứ tự nào?", "Theo thứ tự được thêm vào từ điển.",
   ["Theo thứ tự bảng chữ cái.", "Theo thứ tự ngẫu nhiên mỗi lần chạy.", "Theo giá trị tăng dần."], mono=False)


# Câu 31: sửa dict
@mau(31)
def _(r):
    d = {k: r.randint(1, 9) for k in ["A", "B"]}
    code = f'd = {d!r}\ne = d\ne["C"] = 0\nprint(len(d))'.replace("'", '"')
    return q("Đoạn code dưới đây in ra gì?", run(code), [2, 1, "KeyError"], r, code=code, dang="hai tên cùng trỏ một dict")


@mau(31)
def _(r):
    d = {k: r.randint(1, 9) for k in ["A", "B", "C"]}
    code = f'd = {d!r}\nx = d.pop("Z", -1)\nprint(x, len(d))'.replace("'", '"')
    return q("Đoạn code dưới đây in ra gì?", run(code), ["KeyError", "-1 2", "None 3"], r, code=code, dang="pop có giá trị mặc định")


@mau(31)
def _(r):
    return q("Lệnh nào xóa **toàn bộ** các cặp khóa, giá trị của từ điển d nhưng vẫn giữ biến d?", "d.clear()", ["del d", "d = None", "d.remove()"], r, dang="clear")


# Câu 32: phương thức đặc biệt (thêm)
ly(32, "__lt__", "Phương thức nào được gọi khi so sánh hai đối tượng bằng toán tử `<`?", "__lt__", ["__le__", "__less__", "__cmp__"])
ly(32, "__getitem__", "Phương thức nào được gọi khi viết `obj[i]`?", "__getitem__", ["__index__", "__get__", "__item__"])
ly(32, "__contains__", "Phương thức nào được gọi khi viết `x in obj`?", "__contains__", ["__in__", "__has__", "__iter__"])


# Câu 33: lớp, đối tượng, phương thức (thêm tình huống)
@mau(33)
def _(r):
    a, b, c, d = r.randint(50, 100), r.randint(10, 50), r.randint(20, 80), r.randint(100, 200)
    code = (f"class TaiKhoan:\n    def __init__(self, so_du=0):\n        self.so_du = so_du\n    def nap(self, x):\n        self.so_du += x\n"
            f"    def rut(self, x):\n        if x <= self.so_du:\n            self.so_du -= x\ntk = TaiKhoan({a})\ntk.nap({b})\ntk.rut({c})\ntk.rut({d})\nprint(tk.so_du)")
    return q("Đoạn code dưới đây in ra gì?", run(code), [a + b - c - d, a + b, a - c, b - c], r, code=code, dang="tài khoản nạp/rút")


@mau(33)
def _(r):
    d, rr = r.randint(3, 9), r.randint(2, 6)
    code = (f"class HCN:\n    def __init__(self, d, r):\n        self.d, self.r = d, r\n    def dien_tich(self):\n        return self.d * self.r\n"
            f"    def chu_vi(self):\n        return 2 * (self.d + self.r)\nh = HCN({d}, {rr})\nprint(h.dien_tich(), h.chu_vi())")
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{d * rr} {d + rr}", f"{2 * (d + rr)} {d * rr}", f"{d * rr} {2 * d + rr}"], r, code=code, dang="hình chữ nhật")


@mau(33)
def _(r):
    ds = r.sample([4, 5, 6, 7, 8, 9, 10], 3)
    code = ("class SinhVien:\n    def __init__(self, ten, diem=5):\n        self.ten, self.diem = ten, diem\n    def xep_loai(self):\n"
            "        if self.diem >= 8:\n            return \"Gioi\"\n        elif self.diem >= 6.5:\n            return \"Kha\"\n        return \"TB\"\n"
            f"a = SinhVien(\"An\", {ds[0]})\nb = SinhVien(\"Binh\")\nprint(a.xep_loai(), b.xep_loai())")
    c = run(code)
    return q("Đoạn code dưới đây in ra gì?", c, [c.split()[0] + " Kha", "Gioi " + c.split()[1], "TypeError", "TB TB"], r, code=code, dang="tham số mặc định trong __init__")


# Câu 34: classmethod / self (thêm)
@mau(34)
def _(r):
    v = r.randint(2, 9)
    code = (f"class Diem:\n    def __init__(self, x):\n        self.x = x\n    @classmethod\n    def tu_chuoi(cls, s):\n        return cls(int(s))\n"
            f"d = Diem.tu_chuoi(\"{v}\")\nprint(d.x * 2)")
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"{v}{v}", "TypeError", v], r, code=code, dang="classmethod tạo đối tượng")


@mau(34)
def _(r):
    code = "class A:\n    def chao(self):\n        return \"xin chao\"\na = A()\nprint(A.chao(a) == a.chao())"
    return q("Đoạn code dưới đây in ra gì?", run(code), ["False", "TypeError", "xin chao"], r, code=code, dang="gọi phương thức qua lớp truyền self")


ly(34, "thiếu self", "Định nghĩa `def hien(): ...` trong lớp A (không có tham số). Gọi `A().hien()` cho kết quả gì?", "TypeError",
   ["Chạy bình thường", "NameError", "Trả về None"], mono=False)


# Câu 35: staticmethod (thêm)
ly(35, "khi nào dùng staticmethod", "Khi nào nên khai báo một phương thức là `@staticmethod`?", "Khi phương thức không cần dùng đối tượng hay lớp.",
   ["Khi phương thức cần sửa thuộc tính của đối tượng.", "Khi phương thức cần tạo đối tượng mới của lớp.", "Khi phương thức là hàm khởi tạo."], mono=False)


@mau(35)
def _(r):
    a = r.randint(10, 40)
    code = f"class DoiDo:\n    @staticmethod\n    def c_sang_f(c):\n        return c * 9 // 5 + 32\nprint(DoiDo.c_sang_f({a}))"
    return q("Đoạn code dưới đây in ra gì?", run(code), [a * 9 // 5, (a + 32) * 9 // 5, "TypeError"], r, code=code, dang="gọi staticmethod qua lớp")


# Câu 36: __str__/__repr__ (thêm)
ly(36, "chỉ có __repr__", "Lớp chỉ định nghĩa `__repr__`, không có `__str__`. Lệnh `print(obj)` dùng phương thức nào?", "__repr__",
   ["__init__", "Báo lỗi vì thiếu __str__", "__class__"])


@mau(36)
def _(r):
    t = r.choice(["Sach", "May", "Ban"])
    v = r.randint(1, 9)
    code = f'class {t}:\n    def __init__(self, x):\n        self.x = x\n    def __str__(self):\n        return "{t}-" + str(self.x)\nb = {t}({v})\nprint(f"<{{b}}>")'
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"<{t}>", f"<b>", f"{t}-{v}", f"<{v}>"], r, code=code, dang="f-string gọi __str__")


# Câu 37: property (thêm)
@mau(37)
def _(r):
    d, rr = r.randint(2, 9), r.randint(2, 9)
    code = f"class HCN:\n    def __init__(self, d, r):\n        self.d, self.r = d, r\n    @property\n    def dien_tich(self):\n        return self.d * self.r\nh = HCN({d}, {rr})\nh.d = {d + 1}\nprint(h.dien_tich)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [d * rr, "TypeError", f"<bound method>"], r, code=code, dang="property tính toán")


@mau(37)
def _(r):
    code = "class SinhVien:\n    def __init__(self):\n        self._ma = \"SV01\"\n    @property\n    def ma(self):\n        return self._ma\nsv = SinhVien()\nsv.ma = \"SV02\"\nprint(sv.ma)"
    return q("Đoạn code dưới đây cho kết quả gì?", run(code), ["SV02", "SV01", "None"], r, code=code, dang="property chỉ đọc")


ly(37, "quy ước dấu _", "Thuộc tính đặt tên bắt đầu bằng một dấu gạch dưới, như `self._diem`, mang ý nghĩa gì?", "Quy ước: thuộc tính dùng nội bộ, không nên truy cập trực tiếp.",
   ["Python cấm truy cập từ bên ngoài lớp.", "Thuộc tính đó là hằng số.", "Thuộc tính đó thuộc về lớp, không thuộc đối tượng."], mono=False)


# Câu 38: tính chất OOP, kế thừa
@mau(38)
def _(r):
    code = 'class DongVat:\n    def keu(self):\n        return "..."\nclass Meo(DongVat):\n    def keu(self):\n        return "meo"\nclass Ca(DongVat):\n    pass\nprint(Meo().keu(), Ca().keu())'
    return q("Đoạn code dưới đây minh họa ghi đè phương thức. Chương trình in ra gì?", run(code), ["meo meo", "... ...", "meo AttributeError"], r, code=code, dang="ghi đè phương thức")


@mau(38)
def _(r):
    code = "class A:\n    pass\nclass B(A):\n    pass\nb = B()\nprint(isinstance(b, A), isinstance(A(), B))"
    return q("Đoạn code dưới đây in ra gì?", run(code), ["True True", "False True", "False False"], r, code=code, dang="isinstance với lớp cha")


ly(38, "cú pháp kế thừa", "Cú pháp nào khai báo lớp B kế thừa lớp A?", "class B(A):", ["class B extends A:", "class B: A", "class A(B):"])
ly(38, "super().__init__", "Trong lớp con, lời gọi `super().__init__(...)` dùng để làm gì?", "Gọi hàm khởi tạo của lớp cha.",
   ["Tạo một đối tượng của lớp cha.", "Xóa thuộc tính của lớp cha.", "Gọi lại chính hàm khởi tạo của lớp con."], mono=False)


# Câu 39–50: đọc chương trình, thêm tình huống
@mau(39)
def _(r):
    gio = r.sample(range(30, 56), 4)
    luong, ngung = r.choice([(20, 40), (25, 40), (30, 44)])
    code = f"tong = 0\nfor g in {gio}:\n    if g > {ngung}:\n        tong += {ngung} * {luong} + (g - {ngung}) * {luong} * 2\n    else:\n        tong += g * {luong}\nprint(tong)"
    ws = [doi(code, (" * 2\n", "\n")), doi(code, (f"g > {ngung}", f"g >= {ngung + 2}")), doi(code, (f"{ngung} * {luong} + ", "")), sum(gio) * luong * 2]
    return q("Chương trình tính tổng lương theo số giờ làm trong 4 tuần, giờ vượt ngưỡng được trả gấp đôi. Dòng cuối in gì?", run(code), ws, r, code=code,
             dang="tính lương có tăng ca")


@mau(39)
def _(r):
    diem = [r.choice([4, 5, 6.5, 7, 8, 8.5, 9]) for _ in range(6)]
    code = f"gioi = kha = tb = 0\nfor d in {diem}:\n    if d >= 8:\n        gioi += 1\n    elif d >= 6.5:\n        kha += 1\n    else:\n        tb += 1\nprint(gioi, kha, tb)"
    ws = [doi(code, ("elif", "if")), doi(code, ("d >= 6.5", "d > 6.5")), doi(code, ("d >= 8", "d > 8"))]
    return q("Chương trình đếm số sinh viên theo xếp loại. Dòng cuối in gì?", run(code), ws, r, code=code, dang="đếm theo xếp loại")


@mau(39)
def _(r):
    kg = [r.choice([0.5, 1, 2, 3, 5, 7]) for _ in range(4)]
    code = f"phi = 0\nfor k in {kg}:\n    if k <= 1:\n        phi += 15\n    elif k <= 5:\n        phi += 25\n    else:\n        phi += 40\nprint(phi)"
    ws = [doi(code, ("k <= 1", "k < 1")), doi(code, ("k <= 5", "k < 5")), doi(code, ("    else:\n        phi += 40\n", "")), doi(code, ("elif", "if"))]
    return q("Chương trình tính tổng phí giao hàng theo cân nặng từng gói. Dòng cuối in gì?", run(code), ws, r, code=code, dang="phí giao hàng theo mức")


@mau(40)
def _(r):
    a = r.sample(range(2, 30), 5)
    k = r.choice([3, 4, 5, 7])
    code = f"for x in {a}:\n    if x % {k} == 0:\n        print(\"Dau tien:\", x)\n        break\nelse:\n    print(\"Khong co\")"
    c = run(code)
    khac = [f"Dau tien: {x}" for x in a if f"Dau tien: {x}" != c][:2] + (["Khong co"] if c != "Khong co" else [f"Dau tien: {k}"])
    return q(f"Chương trình tìm số đầu tiên chia hết cho {k}. Kết quả in ra là gì?", c, khac + [c.replace("Dau tien: ", "Dau tien: ") + "\nKhong co"], r, code=code,
             dang="for-else tìm phần tử đầu tiên")


@mau(40)
def _(r):
    n = r.randint(3, 5)
    code = f"dem = 0\nfor i in range({n}):\n    for j in range({n}):\n        if j > i:\n            break\n        dem += 1\nprint(dem)"
    return q("Đoạn code dưới đây in ra gì? (break chỉ thoát vòng lặp chứa nó)", run(code), [n * n, n, n - 1], r, code=code, dang="break trong vòng lặp lồng")


@mau(40)
def _(r):
    n = r.randint(5, 12)
    code = f"i = 1\nwhile i * i < {n}:\n    i += 1\nelse:\n    print(\"Xong\", i)"
    return q("Đoạn code dưới đây in ra gì?", run(code), [f"Xong {int(run(code).split()[1]) - 1}", f"Xong {n}", "Không in gì"], r, code=code, dang="while-else")


def bai_loi(ten, mo_ta, code, ham, dung, thu):
    def f(r):
        g = {}
        exec(code, g)
        sai = [x for x in thu if g[ham](*x) != dung(*x)]
        dung_ds = [x for x in thu if g[ham](*x) == dung(*x)]
        c = r.choice(sai)
        ws = r.sample(dung_ds, 4)
        fmt = lambda x: f"{ham}({', '.join(map(repr, x))})"
        return q(f"Hàm này có lỗi khi {mo_ta}. Trong bốn lời gọi được liệt kê, lời gọi nào trả về kết quả sai?", fmt(c), [fmt(w) for w in ws], r, code=code, dang=ten)
    THEM[41].append(f)


bai_loi("tìm max khởi tạo bằng 0", "tìm phần tử lớn nhất", "def tim_max(a):\n    lon = 0\n    for x in a:\n        if x > lon:\n            lon = x\n    return lon", "tim_max",
        lambda a: max(a), [([3, 7, 2],), ([-3, -1, -8],), ([5],), ([0, 4, 9],), ([-2, 6],), ([-5, -9],), ([1, 1],), ([8, -1],)])
bai_loi("tổng chẵn thiếu n", "tính tổng các số chẵn từ 1 đến n", "def tong_chan(n):\n    s = 0\n    for i in range(1, n):\n        if i % 2 == 0:\n            s += i\n    return s",
        "tong_chan", lambda n: sum(i for i in range(1, n + 1) if i % 2 == 0), [(1,), (3,), (5,), (7,), (4,), (6,), (8,), (9,), (2,)])
bai_loi("đếm chữ số sai với 0", "đếm số chữ số của số nguyên n >= 0", "def dem_cs(n):\n    dem = 0\n    while n > 0:\n        n //= 10\n        dem += 1\n    return dem",
        "dem_cs", lambda n: len(str(n)), [(0,), (5,), (12,), (300,), (9,), (4725,), (10,)])
bai_loi("kiểm tra tăng dần return sớm", "kiểm tra danh sách có tăng dần hay không",
        "def tang_dan(a):\n    for i in range(len(a) - 1):\n        if a[i] > a[i + 1]:\n            return False\n        else:\n            return True\n    return True",
        "tang_dan", lambda a: all(a[i] <= a[i + 1] for i in range(len(a) - 1)), [([1, 2, 3],), ([1, 3, 2],), ([2, 1],), ([5],), ([1, 2, 0],), ([3, 3, 4],), ([4, 2, 9],), ([1, 5, 9, 2],)])


@mau(42)
def _(r):
    v, d = r.randint(1, 9), r.randint(1, 5)
    code = f"dem = {v}\ndef tang():\n    global dem\n    dem += {d}\ntang()\ntang()\nprint(dem)"
    return q("Chương trình dưới đây in ra gì?", run(code), [v, v + d, "UnboundLocalError"], r, code=code, dang="từ khóa global")


@mau(42)
def _(r):
    a, b = r.sample(range(1, 9), 2)
    code = f"def them(x, ds=[]):\n    ds.append(x)\n    return ds\nprint(them({a}), them({b}))"
    return q("Chương trình dưới đây in ra gì?", run(code), [f"[{a}] [{b}]", f"[{a}] [{a}, {b}]", f"[{a}, {b}] [{b}]"], r, code=code, dang="tham số mặc định là list")


@mau(42)
def _(r):
    a = r.sample(range(1, 9), 2)
    n = r.randint(1, 9)
    code = f"def sua(ds, n):\n    ds.append(0)\n    n += 1\na, n = {a}, {n}\nsua(a, n)\nprint(len(a), n)"
    return q("Chương trình dưới đây in ra gì?", run(code), [f"2 {n}", f"3 {n + 1}", f"2 {n + 1}"], r, code=code, dang="truyền list và int vào hàm")


@mau(42)
def _(r):
    v = r.randint(2, 9)
    code = f"x = {v}\ndef f():\n    print(x)\n    x = 1\nf()"
    return q("Chương trình dưới đây cho kết quả gì?", run(code), [v, 1, "NameError"], r, code=code, dang="UnboundLocalError")


@mau(43)
def _(r):
    s = r.choice(["abc", "python", "data", "code"])
    code = f'def f(s):\n    if s == "":\n        return ""\n    return f(s[1:]) + s[0]\nprint(f("{s}"))'
    return q("Với hàm đệ quy sau, chương trình in ra gì?", run(code), [s, s[1:] + s[0], s[-1] + s[:-1]], r, code=code, dang="đệ quy đảo chuỗi")


@mau(43)
def _(r):
    a, n = r.choice([2, 3]), r.randint(3, 5)
    code = f"def lt(a, n):\n    if n == 0:\n        return 1\n    return a * lt(a, n - 1)\nprint(lt({a}, {n}))"
    return q("Với hàm đệ quy sau, chương trình in ra giá trị nào?", run(code), [a * n, a ** (n - 1), a ** (n + 1)], r, code=code, dang="đệ quy lũy thừa")


@mau(43)
def _(r):
    k = r.randint(3, 6)
    code = f"dem = 0\ndef f(n):\n    global dem\n    dem += 1\n    if n <= 1:\n        return 1\n    return f(n - 1) + f(n - 2)\nf({k})\nprint(dem)"
    c = run(code)
    return q("Chương trình đếm số lần hàm đệ quy được gọi. Dòng cuối in gì?", c, [k, int(c) - 2, 2 ** k], r, code=code, dang="đếm số lần gọi đệ quy")


@mau(44)
def _(r):
    ten = [r.choice(HO), r.choice(DEM), r.choice(TEN_NG)]
    s = "  " + " ".join("".join(ch.upper() if r.random() < 0.5 else ch.lower() for ch in w) for w in ten) + "  "
    code = f's = "{s}"\nkq = " ".join(s.split()).title()\nprint(kq, len(kq))'
    c = run(code)
    chuan = " ".join(ten)
    return q("Chương trình chuẩn hóa họ tên. Dòng cuối in gì?", c, [f"{chuan} {len(s)}", f"{chuan.upper()} {len(chuan)}", f"{s.strip()} {len(s.strip())}"], r, code=code,
             dang="chuẩn hóa họ tên")


@mau(44)
def _(r):
    ten = [r.choice(HO), r.choice(DEM), r.choice(TEN_NG)]
    code = f's = "{" ".join(ten)}"\np = s.lower().split()\nemail = p[-1] + "." + "".join(x[0] for x in p[:-1]) + "@hv.edu.vn"\nprint(email)'
    c = run(code)
    p = [x.lower() for x in ten]
    return q("Chương trình tạo email từ họ tên. Dòng cuối in gì?", c, [p[0] + "." + p[1][0] + p[2][0] + "@hv.edu.vn", p[-1] + "." + p[0] + "@hv.edu.vn",
                                                                     p[-1] + p[0][0] + p[1][0] + "@hv.edu.vn"], r, code=code, dang="tạo email từ họ tên")


@mau(44)
def _(r):
    mk = r.choice(["abc123", "Python2026", "matkhau", "12345678", "Hv@2026"])
    code = f's = "{mk}"\nso = hoa = 0\nfor ch in s:\n    if ch.isdigit():\n        so += 1\n    elif ch.isupper():\n        hoa += 1\nprint(len(s), so, hoa)'
    c = run(code)
    n, so, hoa = map(int, c.split())
    return q("Chương trình kiểm tra mật khẩu. Dòng cuối in gì?", c, [f"{n} {hoa} {so}", f"{n - 1} {so} {hoa}", f"{n} {so + 1} {hoa}", f"{n} {n - so} {hoa}"], r, code=code,
             dang="đếm chữ số, chữ hoa trong chuỗi")


@mau(45)
def _(r):
    a = r.sample(range(1, 10), 3)
    x = r.randint(10, 20)
    code = f"a = {a}\nb = a\nb.append({x})\nb = b + [0]\nprint(len(a), len(b))"
    return q("Chương trình dưới đây in ra gì?", run(code), ["5 5", "3 5", "4 4"], r, code=code, dang="b = a rồi b = b + [...]")


@mau(45)
def _(r):
    x = r.randint(5, 9)
    code = f"a = [[1, 2], [3]]\nb = a[:]\nb[0].append({x})\nb[1] = [0]\nprint(a)"
    return q("Chương trình dưới đây in ra gì? (sao chép nông)", run(code), ["[[1, 2], [3]]", f"[[1, 2, {x}], [0]]", "[[1, 2], [0]]"], r, code=code, dang="sao chép nông list lồng")


@mau(45)
def _(r):
    a = r.sample(range(1, 10), 3)
    code = f"a = {a}\nb = a\na += [0]\nc = a\na = a + [1]\nprint(len(a), len(b), len(c))"
    return q("Chương trình dưới đây in ra gì?", run(code), ["5 5 5", "5 3 4", "5 4 5"], r, code=code, dang="+= sửa tại chỗ, + tạo list mới")


@mau(46)
def _(r):
    d = {t: r.randint(5, 10) for t in r.sample(TEN, 4)}
    code = f"diem = {d!r}\nkq = sorted(diem.items(), key=lambda p: p[1], reverse=True)\nprint(kq[0][0], kq[-1][1])".replace("'", '"')
    c = run(code)
    ws = [doi(code, (", reverse=True", "")), doi(code, ("p[1]", "p[0]")), doi(code, ("kq[-1][1]", "kq[-1][0]"))]
    return q("Chương trình sắp xếp từ điển điểm theo giá trị. Dòng cuối in gì?", c, ws, r, code=code, dang="sắp xếp dict.items() theo giá trị")


@mau(46)
def _(r):
    w = r.sample(["an", "binh", "chi", "hoa", "duc", "lan", "quan", "vy"], 5)
    code = f"ds = {w!r}\nkq = sorted(ds, key=lambda s: (len(s), s))\nprint(kq[0], kq[-1])".replace("'", '"')
    ws = [doi(code, ("(len(s), s)", "len(s)")), doi(code, ("(len(s), s)", "s")), doi(code, ("(len(s), s)", "(-len(s), s)"))]
    return q("Chương trình sắp xếp các tên theo độ dài, cùng độ dài thì theo bảng chữ cái. Dòng cuối in gì?", run(code), ws, r, code=code, dang="sorted theo độ dài rồi chữ cái")


@mau(46)
def _(r):
    ds = [(t, r.randint(5, 10)) for t in r.sample(TEN, 4)]
    code = f"ds = {ds!r}\nprint(max(ds, key=lambda t: t[1])[0], min(ds)[0])".replace("'", '"')
    ws = [doi(code, ("max(ds, key=lambda t: t[1])", "max(ds)")), doi(code, ("min(ds)", "min(ds, key=lambda t: t[1])")),
          doi(code, ("max(ds, key=lambda t: t[1])", "min(ds, key=lambda t: t[1])")), doi(code, ("min(ds)[0]", "max(ds)[0]")),
          doi(code, ("max(ds, key=lambda t: t[1])", "max(ds)"), ("min(ds)", "min(ds, key=lambda t: t[1])"))]
    return q("Chương trình dùng max, min trên danh sách tuple (tên, điểm). Dòng cuối in gì?", run(code), ws, r, code=code, dang="max/min có key")


@mau(47)
def _(r):
    a = {t: r.randint(4, 10) for t in r.sample(TEN, 3)}
    b = {t: r.randint(4, 10) for t in r.sample(TEN, 3)}
    code = f"a = {a!r}\nb = {b!r}\ntong = dict(a)\nfor k, v in b.items():\n    tong[k] = tong.get(k, 0) + v\nprint(len(tong), sum(tong.values()))".replace("'", '"')
    c = run(code)
    ws = [f"6 {sum(a.values()) + sum(b.values())}", f"{len(a)} {sum(a.values())}", doi(code, ("tong.get(k, 0) + v", "v")), "KeyError"]
    return q("Chương trình gộp điểm cộng của hai đợt. Dòng cuối in gì?", c, ws, r, code=code, dang="gộp hai từ điển")


@mau(47)
def _(r):
    d = {t: r.randint(1, 20) for t in r.sample(TEN, 4)}
    code = f"d = {d!r}\nlon = None\nfor k in d:\n    if lon is None or d[k] > d[lon]:\n        lon = k\nprint(lon, d[lon])".replace("'", '"')
    ws = [doi(code, ("d[k] > d[lon]", "d[k] < d[lon]")), doi(code, ("d[k] > d[lon]", "k > lon")), f"{list(d)[0]} {list(d.values())[0]}"]
    return q("Chương trình tìm khóa có giá trị lớn nhất. Dòng cuối in gì?", run(code), ws, r, code=code, dang="tìm khóa có giá trị lớn nhất")


@mau(47)
def _(r):
    d = {t: r.choice(["A", "B", "C"]) for t in r.sample(TEN, 5)}
    code = f"lop = {d!r}\nnhom = {{}}\nfor ten, l in lop.items():\n    nhom.setdefault(l, []).append(ten)\nprint(len(nhom), len(nhom.get(\"A\", [])))".replace("'", '"')
    c = run(code)
    return q("Chương trình nhóm sinh viên theo lớp. Dòng cuối in gì?", c, [f"5 {list(d.values()).count('A')}", f"3 {list(d.values()).count('A')}", "KeyError",
                                                                       f"{len(set(d.values()))} 1"], r, code=code, dang="nhóm bằng setdefault")


@mau(48)
def _(r):
    tien = r.randint(300, 600) // 10 * 10
    rut = [r.choice([50, 100, 150, 200, 250]) for _ in range(4)]
    code = f"so_du, lan = {tien}, 0\nfor x in {rut}:\n    if x > so_du:\n        print(\"Khong du\")\n        break\n    so_du -= x\n    lan += 1\nprint(so_du, lan)"
    c = run(code).replace("\n", " ⏎ ")
    ws = [doi(code, ("break", "continue")).replace("\n", " ⏎ "), doi(code, ("x > so_du", "x >= so_du")).replace("\n", " ⏎ "),
          doi(code, ('        print("Khong du")\n        break\n', "        continue\n")).replace("\n", " ⏎ ")]
    return q("Chương trình mô phỏng rút tiền ATM (dấu ⏎ là xuống dòng). Kết quả in ra là gì?", c, ws, r, code=code, dang="rút tiền ATM với break")


@mau(48)
def _(r):
    tai = r.randint(5, 8)
    nguoi = [r.randint(1, 4) for _ in range(5)]
    code = f"tang, trong_thang = 0, 0\nfor n in {nguoi}:\n    if trong_thang + n > {tai}:\n        tang += 1\n        trong_thang = 0\n    trong_thang += n\nprint(tang, trong_thang)"
    ws = [doi(code, (f"> {tai}", f">= {tai}")), doi(code, ("        trong_thang = 0\n", "")), doi(code, ("tang, trong_thang = 0, 0", "tang, trong_thang = 1, 0"))]
    return q(f"Thang máy chở tối đa {tai} người; nhóm nào không vào được thì thang máy đi một chuyến và nhóm đó chờ chuyến sau. Dòng cuối in gì?", run(code), ws, r,
             code=code, dang="thang máy theo chuyến")


@mau(48)
def _(r):
    pin = r.randint(40, 70)
    dung = [r.choice([10, 15, 20, 25]) for _ in range(5)]
    code = f"pin, sac = {pin}, 0\nfor x in {dung}:\n    if pin - x < 20:\n        pin = 100\n        sac += 1\n    pin -= x\nprint(pin, sac)"
    ws = [doi(code, ("< 20", "<= 20")), doi(code, ("        pin = 100\n", "")), doi(code, ("    pin -= x\n", "    else:\n        pin -= x\n"))]
    return q("Điện thoại được sạc đầy (100) khi dùng tiếp sẽ còn dưới 20. Dòng cuối in gì?", run(code), ws, r, code=code, dang="sạc pin theo ngưỡng")


@mau(49)
def _(r):
    a, b = r.sample(range(1, 9), 2)
    code = f"class Lop:\n    ds = []\n    def them(self, x):\n        self.ds.append(x)\nl1, l2 = Lop(), Lop()\nl1.them({a})\nl2.them({b})\nprint(len(l1.ds), len(Lop.ds))"
    return q("Chương trình dưới đây in ra gì? (thuộc tính lớp là list)", run(code), ["1 0", "1 2", "2 0", "1 1"], r, code=code, dang="thuộc tính lớp kiểu list dùng chung")


@mau(49)
def _(r):
    ls, moi = r.choice([(5, 6), (3, 4), (7, 8)])
    code = f"class TaiKhoan:\n    lai_suat = {ls}\na, b = TaiKhoan(), TaiKhoan()\na.lai_suat = {moi}\nTaiKhoan.lai_suat = {ls - 1}\nprint(a.lai_suat, b.lai_suat)"
    return q("Chương trình dưới đây in ra gì?", run(code), [f"{ls - 1} {ls - 1}", f"{moi} {ls}", f"{moi} {moi}"], r, code=code, dang="che thuộc tính lớp bằng thuộc tính đối tượng")


@mau(49)
def _(r):
    v = r.randint(10, 30)
    code = f"class Xe:\n    banh = 4\nx = Xe()\nx.banh = {v}\ndel x.banh\nprint(x.banh)"
    return q("Chương trình dưới đây in ra gì?", run(code), [v, "AttributeError", 0], r, code=code, dang="xóa thuộc tính đối tượng lộ thuộc tính lớp")


@mau(50)
def _(r):
    a, b = r.sample(range(1, 9), 2)
    code = f"class Nhom:\n    def __init__(self, ds):\n        self.ds = ds\nchung = [{a}]\nn1, n2 = Nhom(chung), Nhom(chung)\nn1.ds.append({b})\nprint(len(n2.ds), len(chung))"
    return q("Hai nhóm được tạo từ cùng một danh sách. Chương trình in ra gì?", run(code), ["1 1", "1 2", "2 1"], r, code=code, dang="hai đối tượng dùng chung một list")


@mau(50)
def _(r):
    v, d = r.randint(50, 100), r.randint(5, 20)
    code = f"class Vi:\n    def __init__(self, tien):\n        self.tien = tien\ndef tieu(v, x):\n    v.tien -= x\na = Vi({v})\nb = a\ntieu(b, {d})\nprint(a.tien, b is a)"
    return q("Chương trình dưới đây in ra gì?", run(code), [f"{v} True", f"{v - d} False", f"{v} False"], r, code=code, dang="truyền đối tượng vào hàm")


@mau(50)
def _(r):
    v, d = r.randint(3, 9), r.randint(1, 3)
    code = f"class Diem:\n    def __init__(self, x):\n        self.x = x\np = Diem({v})\nq = Diem(p.x)\np.x -= {d}\nprint(p.x, q.x)"
    return q("Chương trình dưới đây in ra gì?", run(code), [f"{v - d} {v - d}", f"{v} {v}", f"{v} {v - d}"], r, code=code, dang="sao chép giá trị số, không dùng chung")



# Nhóm kiến thức theo vị trí câu (giống đề mẫu)
NHOM = [(1, 6, "Cú pháp, kiểu dữ liệu, nhập xuất, toán tử"), (7, 10, "Cấu trúc điều khiển: range, for, while"),
        (11, 16, "Hàm, module, đệ quy"), (17, 21, "Ép kiểu và chuỗi"), (22, 31, "List, tuple, dict"),
        (32, 38, "Lớp và đối tượng"), (39, 50, "Đọc chương trình tổng hợp")]
KIEN_THUC = {
    1: "Quy tắc đặt tên định danh, từ khóa", 2: "Khối lệnh bằng thụt lề, dấu `:`, chú thích, `pass`, phân biệt hoa thường",
    3: "`input()` luôn trả về `str`, `int(input())`, `ValueError`", 4: "`//`, `%` với số âm, `**` kết hợp phải, thứ tự ưu tiên",
    5: "So sánh nối chuỗi `a <= d <= b`, `and`/`or`, định luật De Morgan", 6: "`format`, f-string `:.nf`, `round` kiểu ngân hàng, `sep`/`end`",
    7: "`range(start, stop, step)` với bước âm/dương, `sum`, `len`", 8: "`for` với `continue`/`break`, `print(end=\"\")`",
    9: "Điều kiện vòng `while`, đếm số lần lặp", 10: "Điền điều kiện/biểu thức trong vòng lặp (ước, bội, chẵn, max, tổng chữ số)",
    11: "Tham số mặc định, gọi bằng tên tham số, thiếu đối số → `TypeError`", 12: "`*args` (tuple), `**kwargs` (dict)",
    13: "`import`, `import ... as`, `from ... import`", 14: "`__name__ == \"__main__\"`, `from module import ham`",
    15: "Điều kiện dừng của hàm đệ quy", 16: "Công thức tổ hợp, chỉnh hợp qua hàm giai thừa",
    17: "Ép kiểu `int`/`float`/`str`/`bool`, phép chia `/`, `round`", 18: "Cắt chuỗi: chỉ số âm, bước, chỉ số dương",
    19: "`find`, `rfind`, `count`, `index` (lỗi `ValueError`)", 20: "`datetime.strptime`/`strftime`, mã định dạng `%Y %m %d %H %M`",
    21: "`split()`, `split(\",\")`, `join`", 22: "`remove` (xóa lần đầu), `del a[i]`, `pop(i)`",
    23: "`insert` (cả chỉ số âm), `append` danh sách, `append` trả về `None`", 24: "Phương thức list: `pop`, `append`, `sort`, `reverse`, `remove`",
    25: "Tuple một phần tử `(5,)`, tuple rỗng, tuple bất biến", 26: "`tuple.count`, `tuple.index`, `in`, `len`",
    27: "Ghép tuple bằng cắt lát và `+`", 28: "`dict.get` có giá trị mặc định, so với `pop`, `setdefault`, `d[k]`",
    29: "Khóa trùng trong dict, gán và ghi đè khóa", 30: "`items()`, duyệt khóa, `in`, kiểu dùng được làm khóa",
    31: "`pop` xóa và lấy giá trị, `del`, `update`", 32: "Phương thức đặc biệt `__init__`, `__str__`, `__len__`, `__eq__`, `__add__`",
    33: "Khởi tạo đối tượng và gọi phương thức", 34: "`@classmethod` (cls), `self`", 35: "`@staticmethod`, biến lớp đếm đối tượng qua `@classmethod`",
    36: "`__str__` và `__repr__`", 37: "`@property` getter/setter, setter kiểm tra giá trị", 38: "Bốn tính chất OOP: đóng gói, trừu tượng, đa hình, kế thừa",
    39: "`for` + `if/elif` tích lũy", 40: "`for ... else` với `continue`/`break`", 41: "Tìm lỗi logic (`return` sai chỗ trong vòng lặp)",
    42: "Phạm vi biến cục bộ/toàn cục, tham số mặc định", 43: "Truy vết hàm đệ quy", 44: "Chuỗi phương thức `strip().lower().split()`, chỉ số",
    45: "Sao chép list (`a[:]`, `copy`, `list`), gán lát cắt làm đổi độ dài, `remove`", 46: "`sorted` với `key=lambda` trên tuple, sắp xếp nhiều tiêu chí",
    47: "Duyệt `dict.items()`, `get` có mặc định", 48: "Vòng lặp + `continue` cập nhật trạng thái", 49: "Thuộc tính lớp và thuộc tính đối tượng",
    50: "Tham chiếu: hai đối tượng dùng chung một đối tượng",
}


def mau_cua(i):
    """Các mẫu của câu i: mẫu gốc (tự đổi dạng bên trong) và các mẫu bổ sung."""
    return [CAU[i - 1]] + THEM[i]


_BANG = None


def bang_mau():
    """Chọn mẫu cho từng (đề, câu): mỗi câu dùng đều các mẫu (mỗi vòng một hoán vị mới),
    rồi trong nhiều cách xáo, giữ cách làm hai đề bất kỳ trùng mẫu ở ít câu nhất."""
    global _BANG
    if _BANG is None:
        so_mau = [len(mau_cua(i)) for i in range(1, SO_CAU + 1)]
        tot, diem_tot = None, None
        for hat in range(300):
            r = random.Random(f"bang-{hat}")
            cot = []
            for L in so_mau:
                day = []
                while len(day) < SO_DE:
                    day += r.sample(range(L), L)
                cot.append(day[:SO_DE])
            bang = [tuple(cot[i][d] for i in range(SO_CAU)) for d in range(SO_DE)]
            trung = max(sum(x == y for x, y in zip(bang[a], bang[b])) for a in range(SO_DE) for b in range(a + 1, SO_DE))
            if diem_tot is None or trung < diem_tot:
                tot, diem_tot = bang, trung
        _BANG = tot
    return _BANG


def sinh_de(so):
    """Mỗi câu lấy mẫu theo bang_mau(), nên các đề khác nhau cả về nội dung, không chỉ số liệu."""
    r = random.Random(f"de-{so}")
    cau = []
    for i in range(1, SO_CAU + 1):
        f = mau_cua(i)[bang_mau()[so - 1][i - 1]]
        for _ in range(200):
            try:
                cau.append(f(r))
                break
            except Lai:
                continue
        else:
            raise RuntimeError(f"Đề {so}, câu {i}: không sinh được")
    return cau


def md_inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`([^`]+)`", r'<span class="m">\1</span>', t)


CSS = """
@page { size: A4; margin: 14mm 16mm 14mm; @bottom-right { content: "Trang " counter(page); } }
body { font-family: 'Liberation Serif', 'Times New Roman', serif; font-size: 11.5pt; line-height: 1.3; color: #000; margin: 0; }
p { margin: 0; }
.dau { text-align: center; }
.dau .t1 { font-weight: bold; font-size: 15pt; margin-top: 2px; }
.dau .t2 { font-weight: bold; font-size: 12.5pt; }
.dau .t3 { font-size: 11pt; }
.made { display: flex; justify-content: space-between; margin: 8px 0 2px; }
.hd { font-size: 10.5pt; margin-bottom: 8px; }
h2 { text-align: center; font-size: 14pt; margin: 6px 0 6px; }
table.btl { border-collapse: collapse; width: 100%; margin-bottom: 12px; font-size: 10.5pt; }
table.btl td, table.btl th { border: 1px solid #000; text-align: center; padding: 2px 0; height: 17px; }
table.btl th { background: #eee; }
table.btl td.s { background: #f6f6f6; width: 7%; }
.cau { break-inside: avoid; margin: 0 0 7px; }
.cau .h b { font-weight: bold; }
pre { font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 9.8pt; line-height: 1.3; background: #ececec; margin: 3px 0 2px 14px; padding: 3px 8px; white-space: pre; }
.m { font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 10.2pt; }
.op { display: grid; grid-template-columns: 1fr 1fr; gap: 1px 20px; margin-left: 14px; }
.op.mot { grid-template-columns: 1fr; }
.op span { white-space: pre-wrap; }
.op .mo { font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 10pt; }
"""


def html_de(so, cau):
    bang = "".join("<tr>" + "".join(f'<td class="s">{c * 10 + h + 1}</td><td></td>' for c in range(5)) + "</tr>" for h in range(10))
    than = []
    for i, c in enumerate(cau, 1):
        dai = max(len(o) for o in c["opts"]) > 34
        ops = "".join(f'<p><b>{"ABCD"[j]}.</b> <span class="{"mo" if c["mono"] else ""}">{html.escape(o)}</span></p>' for j, o in enumerate(c["opts"]))
        code = f'<pre>{html.escape(c["code"])}</pre>' if c["code"] else ""
        than.append(f'<div class="cau"><p class="h"><b>Câu {i}.</b> {md_inline(c["text"])}</p>{code}<div class="op{" mot" if dai else ""}">{ops}</div></div>')
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="dau"><p class="t1">ĐỀ LUYỆN TẬP TRẮC NGHIỆM</p><p class="t2">Học phần Lập trình Python</p><p class="t3">Thời gian làm bài: 45 phút</p></div>
<div class="made"><span>Họ và tên: ....................................................... Mã sinh viên: ..............................</span><b>Mã đề: {so:02d}</b></div>
<p class="hd">Chọn một đáp án đúng cho mỗi câu. Mỗi câu đúng được 0,2 điểm. Mọi đoạn mã dùng Python 3. Trong các phương án, ký hiệu ⏎ là xuống dòng.</p>
<h2>BẢNG TRẢ LỜI</h2>
<table class="btl"><tr>{"<th>Câu</th><th>Trả lời</th>" * 5}</tr>{bang}</table>
{"".join(than)}
</body></html>"""


def html_dap_an(tat_ca):
    hang = "".join(f'<tr><td class="s">{so:02d}</td>' + "".join(f"<td>{'ABCD'[c['ans']]}</td>" for c in cau) + "</tr>" for so, cau in tat_ca)
    dau_cot = "".join(f"<th>{i}</th>" for i in range(1, SO_CAU + 1))
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{CSS}
@page {{ size: A4 landscape; margin: 10mm; }}
table.da {{ border-collapse: collapse; width: 100%; font-size: 8.6pt; }}
table.da td, table.da th {{ border: 1px solid #000; text-align: center; padding: 1px 0; }}
table.da th {{ background: #eee; }} table.da td.s {{ background: #f6f6f6; font-weight: bold; }}
</style></head><body><p class="dau t1" style="text-align:center;font-weight:bold;font-size:14pt;margin-bottom:6px">ĐÁP ÁN 50 ĐỀ LUYỆN TẬP TRẮC NGHIỆM PYTHON</p>
<table class="da"><thead><tr><th>Đề</th>{dau_cot}</tr></thead><tbody>{hang}</tbody></table></body></html>"""


def in_pdf(src, dst):
    subprocess.run(["timeout", "90", "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={dst}", f"file://{src}"], check=True, capture_output=True)


def main():
    tat_ca = [(so, sinh_de(so)) for so in range(1, SO_DE + 1)]
    # Kiểm tra chung: 4 lựa chọn khác nhau, đúng một đáp án, đáp án phân bố đều
    for so, cau in tat_ca:
        for i, c in enumerate(cau, 1):
            assert len(set(c["opts"])) == 4 and c["opts"][c["ans"]] not in c["opts"][:c["ans"]], (so, i)
    dem = Counter("ABCD"[c["ans"]] for _, cau in tat_ca for c in cau)
    # Đề không trùng nhau hoàn toàn
    dau_vet = {tuple((c["text"], c["code"], tuple(sorted(c["opts"]))) for c in cau) for _, cau in tat_ca}
    assert len(dau_vet) == SO_DE

    OUT.mkdir(parents=True, exist_ok=True)
    tam = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / ".html"
    tam.mkdir(parents=True, exist_ok=True)
    viec = []
    for so, cau in tat_ca:
        h = tam / f"de_{so:02d}.html"
        h.write_text(html_de(so, cau))
        viec.append((h.resolve(), OUT / f"De_{so:02d}.pdf"))
    h = tam / "dap_an.html"
    h.write_text(html_dap_an(tat_ca))
    viec.append((h.resolve(), OUT / "Dap_an.pdf"))
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda v: in_pdf(*v), viec))

    # File markdown đánh dấu kiến thức
    dang_theo_cau = [Counter(cau[i]["dang"] for _, cau in tat_ca) for i in range(SO_CAU)]
    so_dang = sum(len(c) for c in dang_theo_cau)
    trung = [sum(x["dang"] == y["dang"] for x, y in zip(a[1], b[1])) for k, a in enumerate(tat_ca) for b in tat_ca[k + 1:]]
    tb_trung, max_trung = sum(trung) / len(trung), max(trung)
    dong = ["# Đề luyện tập trắc nghiệm Python: bảng kiến thức", "",
            f"Bộ {SO_DE} đề (`De_01.pdf` … `De_{SO_DE:02d}.pdf`), mỗi đề {SO_CAU} câu, 45 phút, 0,2 điểm/câu. Đáp án: `Dap_an.pdf`.",
            "Cấu trúc bám theo đề mẫu trong `../anh/`: câu thứ k của mọi đề kiểm tra cùng kiến thức với câu k của đề mẫu, "
            "chỉ đổi dạng hỏi và số liệu. Đáp án các câu đọc code do Python chạy thật để tính.", "",
            f"Phân bố đáp án trên toàn bộ {SO_DE * SO_CAU} câu: " + ", ".join(f"{k}: {dem[k]}" for k in "ABCD") + ".", "",
            f"Độ khác nhau giữa các đề: có {so_dang} dạng câu hỏi khác nhau (mỗi câu 3–6 mẫu, nhiều mẫu tự đổi dạng bên trong). "
            f"Hai đề bất kỳ trùng dạng trung bình {tb_trung:.1f}/{SO_CAU} câu, nhiều nhất {max_trung}/{SO_CAU} câu; "
            "ngay cả câu trùng dạng thì số liệu, tên biến hoặc tình huống cũng khác.", ""]
    dong += ["## Kiến thức xuất hiện", ""]
    for a, b, ten in NHOM:
        dong.append(f"- [x] **{ten}** (câu {a}–{b})")
        for i in range(a, b + 1):
            dong.append(f"  - [x] Câu {i}: {KIEN_THUC[i]}")
    dong += ["", "## Dạng câu hỏi theo từng câu", "", "Số trong ngoặc là số đề có dạng đó.", "", "| Câu | Nhóm | Kiến thức | Dạng câu hỏi (số đề) |", "|---|---|---|---|"]
    for i in range(1, SO_CAU + 1):
        nhom = next(t for a, b, t in NHOM if a <= i <= b)
        dang = "; ".join(f"{d} ({n})" for d, n in sorted(dang_theo_cau[i - 1].items(), key=lambda x: -x[1]))
        dong.append(f"| {i} | {nhom} | {KIEN_THUC[i]} | {dang} |")
    dong += ["", "## Kiến thức chưa có trong đề", "",
             "Những phần thường gặp trong học phần nhưng đề mẫu không hỏi, nên bộ đề này cũng không hỏi:", "",
             "- [ ] Xử lý ngoại lệ `try/except/finally`", "- [ ] Đọc ghi tệp (`open`, `with`)", "- [ ] Set và các phép toán tập hợp",
             "- [ ] List comprehension, `map`, `filter`", "- [ ] Kế thừa có `super()` và ghi đè phương thức (chỉ hỏi ở mức khái niệm, câu 38)", ""]
    (OUT / "kien-thuc.md").write_text("\n".join(dong))
    print(f"{SO_DE} đề, {SO_DE * SO_CAU} câu. Đáp án: {dict(dem)}. Ghi vào {OUT}")


if __name__ == "__main__":
    main()
