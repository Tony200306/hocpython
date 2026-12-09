"""Sinh hai trang trắc nghiệm buổi 1, mỗi đề một trang riêng (cùng khung với buổi 2):
  web/buoi-1/trac-nghiem-bien/      15 câu: Python chạy thế nào, print, biến, tên biến, kiểu, input(), f-string
  web/buoi-1/trac-nghiem-tong-hop/  50 câu: tổng hợp cả buổi 1, thêm phép toán, tách chữ số, so sánh, lỗi thường gặp
Buổi 1 chưa học if nên không câu nào dùng if.
Đáp án của mọi câu "in ra gì" được tính bằng cách chạy code thật; các câu khái niệm được kiểm tra bằng compile/eval.
Chạy: .venv/bin/python make_trac_nghiem_b1.py
"""
import builtins
import contextlib
import io

from trac_nghiem_kit import BoDe, chon_dung_duy_nhat, hop_le, ket_qua

BD = BoDe(1, ["bien", "tong-hop"])
DE, cau = BD.de, BD.cau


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


# =================== ĐỀ 1: Python, biến và nhập xuất (15 câu) ===================
B = "bien"
_dich = 'print("A")\nprint("B")\nprint("C"'
cau(B, "Chương trình 3 dòng dưới đây, dòng cuối thiếu dấu `)`. Chạy thì màn hình hiện gì?",
    ["SyntaxError", "A\nB\nSyntaxError", "A\nB\nC", "A\nB"], code=_dich,
    giai="Python **dịch cả file** sang bytecode trước rồi mới chạy. Lỗi cú pháp bị phát hiện ở bước dịch nên chưa dòng nào kịp chạy.",
    kt=lambda: man_hinh(_dich) == "SyntaxError")

cau(B, "Lệnh dưới đây in ra gì?", ["Mình học Python", "MìnhhọcPython", "Mình, học, Python", "SyntaxError"],
    code='print("Mình", "học", "Python")',
    giai="Các phần trong `print` cách nhau bởi dấu phẩy được in cách nhau **một dấu cách**; dấu phẩy không được in ra.")

cau(B, "Đoạn code dưới đây in ra gì?", ["5", "8", "x", "NameError"],
    code="x = 5\ny = x\nx = 8\nprint(y)",
    giai="`y = x` cất **giá trị** 5 vào hộp `y`. Sau đó đổi `x` thành 8 không làm hộp `y` thay đổi.")

cau(B, "Đoạn code dưới đây in ra gì?", ["7", "9", "7 9", "NameError"],
    code="diem = 7\nDiem = 9\nprint(diem)",
    giai="Python phân biệt chữ hoa và chữ thường: `diem` và `Diem` là **hai** biến khác nhau.")

_ten_sai = ["lop-10", "so_luong", "_tam", "lop10"]
cau(B, "Tên biến nào **không hợp lệ**?", _ten_sai, 0,
    giai="Tên chỉ gồm chữ, số và `_`. `lop-10` bị đọc thành phép trừ `lop - 10`. Tên bắt đầu bằng `_` vẫn hợp lệ.",
    kt=lambda: [hop_le(f"{t} = 1") for t in _ten_sai] == [False, True, True, True])

cau(B, "Lệnh dưới đây in ra gì?", ["<class 'float'>", "<class 'int'>", "<class 'str'>", "8.5"],
    code="print(type(8.5))",
    giai="Số có phần thập phân là **số thực**, kiểu `float`.")

cau(B, "Lệnh dưới đây in ra gì?", ["<class 'str'>", "<class 'int'>", "<class 'float'>", "12"],
    code='print(type("12"))',
    giai="Dấu ngoặc kép quyết định kiểu: `\"12\"` là **chuỗi**, dù bên trong toàn chữ số.")

cau(B, "Lệnh dưới đây in ra gì?", ["777", "21", "7 7 7", "TypeError"],
    code='print("7" * 3)',
    giai="Chuỗi nhân với số là **lặp chuỗi**: `\"7\"` lặp 3 lần thành `777`. Số `7 * 3` mới ra 21.")

cau(B, "Người dùng gõ 4 rồi gõ 6. Đoạn code in ra gì?", ["46", "10", "a + b", "TypeError"],
    code="a = input()\nb = input()\nprint(a + b)", inputs=["4", "6"],
    giai="`input()` luôn trả về **chuỗi**: `\"4\" + \"6\"` là nối chuỗi, ra `46`.")

_doc_so = ["a = int(input())", "a = input(int())", "a = input()", "int(a) = input()"]
_chuong_trinh = lambda d: f"{d}\nb = int(input())\nprint(a + b)"  # noqa: E731
cau(B, "Muốn gõ 4 rồi 6 thì in ra **10**, dòng đầu tiên phải viết thế nào?", _doc_so, 0,
    code="____\nb = int(input())\nprint(a + b)",
    giai="Bọc `int(...)` bên ngoài `input()` để đổi chuỗi vừa gõ thành số. `input(int())` chỉ in ra số 0 làm lời nhắc.",
    kt=lambda: [man_hinh(_chuong_trinh(d), ["4", "6"]).endswith("10") and "Error" not in man_hinh(_chuong_trinh(d), ["4", "6"])
                for d in _doc_so] == [True, False, False, False])

cau(B, "Đoạn code dưới đây in ra gì?", ["7 / 2 = 3.5", "7 / 2 = 3", "{a} / {b} = {a / b}", "3.5"],
    code='a = 7\nb = 2\nprint(f"{a} / {b} = {a / b}")',
    giai="Phần trong `{ }` được tính rồi chèn vào; phần ngoài `{ }` in nguyên văn. Phép `/` cho số thực 3.5.")

cau(B, "Bạn quên chữ `f` trước dấu nháy. Đoạn code in ra gì?", ["Tổng: {a + 1}", "Tổng: 6", "Tổng: a + 1", "SyntaxError"],
    code='a = 5\nprint("Tổng: {a + 1}")',
    giai="Thiếu chữ `f`, chuỗi chỉ là chuỗi thường: dấu `{ }` được in ra nguyên văn, không tính gì.")

cau(B, "Lệnh dưới đây in ra gì?", ["8", "7", "2", "TypeError"],
    code='print(len("Xin chào"))',
    giai="`len` đếm số ký tự, **kể cả dấu cách**: X-i-n, dấu cách, c-h-à-o là 8 ký tự.")

cau(B, "Lệnh dưới đây in ra gì?", ["24", "1212", "122", "TypeError"],
    code='print(int("12") * 2)',
    giai="`int(\"12\")` đổi chuỗi thành số 12, rồi nhân 2 ra 24. Không có `int` thì `\"12\" * 2` mới ra `1212`.")

_loai = ["Thông dịch: không cần bước dịch riêng, gõ lệnh chạy là chạy ngay",
         "Biên dịch: phải dịch ra file .exe rồi mới chạy được",
         "Chỉ chạy được trên Windows",
         "Viết thẳng bằng mã máy 0 và 1"]
cau(B, "Python thường được xếp vào loại ngôn ngữ nào?", _loai, 0,
    giai="Python tự dịch file sang bytecode rồi máy ảo chạy từng lệnh, không cần bước dịch riêng, nên được gọi là **ngôn ngữ thông dịch**.",
    kt=lambda: ket_qua("print(2 + 3)") == "5")


# =================== ĐỀ 2: Tổng hợp buổi 1 (50 câu) ===================
T = "tong-hop"
# --- Python là gì, chạy thế nào ---
cau(T, "Ai là người tạo ra Python?", ["Guido van Rossum", "Bill Gates", "Linus Torvalds", "Mark Zuckerberg"], 0,
    giai="Guido van Rossum, lập trình viên người Hà Lan, công bố Python năm 1991.")

cau(T, "Điểm mạnh của cách chạy **biên dịch** (C, C++) là gì?",
    ["Chạy rất nhanh vì máy đọc thẳng mã máy", "Sửa một chữ là chạy lại ngay, không cần dịch lại",
     "Không bao giờ có lỗi", "Không cần cài trình dịch"], 0,
    giai="Biên dịch xong là mã máy, chạy rất nhanh. Đổi lại, sửa một chữ cũng phải dịch lại cả chương trình.")

cau(T, "Python thuần chạy chậm hơn C, vậy vì sao AI và xử lý dữ liệu vẫn chọn Python?",
    ["Phần tính nặng do thư viện viết bằng C, C++ (như NumPy) làm", "Vì Python chạy nhanh hơn C",
     "Vì máy tính chỉ hiểu Python", "Vì AI không cần tính toán nhiều"], 0,
    giai="Python làm người chỉ huy, dễ đọc, viết nhanh; thư viện như NumPy, PyTorch làm phần tính nặng bằng C, C++ và GPU.")

_giua = 'print("A")\nprint("B" + 1)\nprint("C")'
cau(T, "Chương trình dưới đây chạy thì màn hình hiện gì?", ["A\nTypeError", "TypeError", "A\nB1\nC", "A\nC\nTypeError"], 0,
    code=_giua,
    giai="Không có lỗi cú pháp nên chương trình được chạy. Dòng 1 in A; tới dòng 2 cộng chuỗi với số thì báo **TypeError** và dừng, dòng 3 không chạy.",
    kt=lambda: man_hinh(_giua) == "A\nTypeError")

_xem_kieu = ["type", "len", "int", "print"]
cau(T, "Muốn biết một giá trị thuộc kiểu gì, dùng hàm có sẵn nào?", _xem_kieu, 0,
    giai="`type(3.5)` cho `<class 'float'>`. `len` đếm độ dài, `int` đổi sang số nguyên.",
    kt=lambda: ket_qua("print(type(3.5))") == "<class 'float'>")

cau(T, "Lệnh dưới đây in ra gì?", ["3.14", "3.1", "3", "3.14159"],
    code="print(round(3.14159, 2))",
    giai="`round(x, 2)` làm tròn x tới **2 chữ số** sau dấu chấm.")

cau(T, "Lệnh dưới đây in ra gì?", ["11", "8", "3", "16"],
    code="print(min(8, 3, 5) + max(8, 3, 5))",
    giai="`min` cho số nhỏ nhất là 3, `max` cho số lớn nhất là 8; cộng lại là 11.")

cau(T, "Lệnh `print(x)` đứng **trước** dòng `x = 5`. Chạy thì sao?", ["NameError", "5", "0", "Không in gì"],
    code="print(x)\nx = 5",
    giai="Python chạy từ trên xuống: lúc chạy dòng 1, hộp `x` chưa có nên báo **NameError**.")

# --- Biến và tên biến ---
cau(T, "Đoạn code dưới đây in ra gì?", ["5 5", "5 3", "3 5", "3 3"],
    code="a = 3\nb = 5\na = b\nb = a\nprint(a, b)",
    giai="`a = b` làm `a` thành 5, giá trị 3 cũ mất luôn. Sau đó `b = a` lại cất 5 vào `b`. Muốn đổi chỗ phải dùng thêm một hộp tạm.")

cau(T, "Đoạn code dưới đây in ra gì?", ["5 3", "5 5", "3 5", "3 3"],
    code="a = 3\nb = 5\ntam = a\na = b\nb = tam\nprint(a, b)",
    giai="Hộp `tam` giữ lại giá trị 3 của `a` trước khi `a` bị ghi đè, nên đổi chỗ được.")

cau(T, "Đoạn code dưới đây in ra gì?", ["3", "2", "1", "0"],
    code="dem = 0\ndem = dem + 1\ndem = dem + 1\ndem = dem + 1\nprint(dem)",
    giai="Mỗi dòng `dem = dem + 1` lấy giá trị cũ cộng 1 rồi cất lại vào `dem`: 0 → 1 → 2 → 3.")

_quy_uoc = ["so_luong", "soLuong", "SoLuong", "SOLUONG"]
cau(T, "Theo quy ước của Python (snake_case), tên biến nên viết thế nào?", _quy_uoc, 0,
    giai="Python quen dùng chữ thường, nối các từ bằng `_`. `soLuong` là kiểu của Java, JavaScript; viết hoa toàn bộ dành cho hằng số.",
    kt=lambda: all(hop_le(f"{t} = 1") for t in _quy_uoc))

cau(T, "Chạy đoạn code dưới đây thì sao?", ["SyntaxError", "8", "0", "NameError"],
    code="diem-toan = 8\nprint(diem-toan)",
    giai="Dấu `-` là phép trừ, nên `diem-toan` không phải một tên. Python báo **SyntaxError** ngay, chưa chạy dòng nào.")

cau(T, "Đặt tên biến trùng hàm có sẵn `print`. Chạy đoạn code dưới đây thì sao?", ["TypeError", "A", "5", "SyntaxError"],
    code='print = 5\nprint("A")',
    giai="`print = 5` hợp lệ nhưng làm hộp `print` chứa số 5, không còn là hàm in. Gọi `5(\"A\")` thì báo **TypeError**.")

cau(T, "Lệnh dưới đây in ra gì?", ["100000.0", "1e5", "100000", "NameError"],
    code="print(1e5)",
    giai="Python đọc `1e5` là **một con số** (1 × 10⁵). Đây là một lý do tên biến không được bắt đầu bằng chữ số.")

cau(T, "Ngôn ngữ nào coi `diem` và `Diem` là **cùng một** biến?", ["Pascal", "Python", "C++", "JavaScript"], 0,
    giai="Pascal không phân biệt hoa thường. Python, C, C++, Java, JavaScript đều coi đó là hai biến khác nhau.",
    kt=lambda: ket_qua("diem = 7\nDiem = 9\nprint(diem)") == "7")

# --- Kiểu dữ liệu và input() ---
cau(T, "Lệnh dưới đây in ra gì?", ["1.0 1", "1 1", "1.0 1.0", "1 1.0"],
    code="print(7 / 7, 7 // 7)",
    giai="Phép `/` **luôn** cho số thực, kể cả khi chia hết. Phép `//` giữ số nguyên.")

cau(T, "Người dùng gõ 25. Đoạn code in ra gì?", ["250", "25", "TypeError", "25 0"],
    code='n = input()\nprint(n + "0")', inputs=["25"],
    giai="`n` là chuỗi `\"25\"`, cộng với chuỗi `\"0\"` là nối chuỗi: `250`.")

cau(T, "Người dùng gõ 25. Đoạn code in ra gì?", ["TypeError", "30", "255", "25"],
    code="n = input()\nprint(n + 5)", inputs=["25"],
    giai="Chuỗi không cộng được với số: **TypeError**. Phải viết `int(input())`.")

cau(T, "Người dùng gõ chữ `abc`. Đoạn code dưới đây báo lỗi gì?", ["ValueError", "TypeError", "NameError", "SyntaxError"],
    code="n = int(input())\nprint(n)", inputs=["abc"],
    giai="`int(\"abc\")` không đổi được sang số nguyên: **ValueError** (giá trị không hợp lệ).")

cau(T, "Lệnh dưới đây in ra gì?", ["3", "4", "3.9", "ValueError"],
    code="print(int(3.9))",
    giai="`int` đổi số thực sang số nguyên bằng cách **bỏ phần thập phân**, không làm tròn.")

cau(T, "Lệnh dưới đây in ra gì?", ["ab c", "abc", "a b c", "ab, c"],
    code='print("a" + "b", "c")',
    giai="`+` nối liền hai chuỗi thành `ab`; dấu phẩy trong `print` mới thêm một dấu cách.")

cau(T, "Người dùng gõ 3 rồi gõ 4. Đoạn code in ra gì?", ["12", "34", "3333", "TypeError"],
    code="a = int(input())\nb = int(input())\nprint(a * b)", inputs=["3", "4"],
    giai="Cả hai đã được đổi sang số bằng `int(...)`, nên `3 * 4` là 12.")

# --- f-string ---
cau(T, "Đoạn code dưới đây in ra gì?", ["Bình năm nay 13 tuổi", "Bình năm nay 12 tuổi", "{ten} năm nay {tuoi + 1} tuổi", "TypeError"],
    code='ten = "Bình"\ntuoi = 12\nprint(f"{ten} năm nay {tuoi + 1} tuổi")',
    giai="Biểu thức trong `{ }` được tính trước: `tuoi + 1` là 13. Giá trị trong hộp `tuoi` vẫn là 12.")

cau(T, "Đoạn code dưới đây in ra gì?", ["2 phút 5 giây", "2.08 phút", "125 phút 0 giây", "2 phút 0 giây"],
    code='s = 125\nprint(f"{s // 60} phút {s % 60} giây")',
    giai="125 giây: `125 // 60` là 2 phút, `125 % 60` là 5 giây còn dư.")

cau(T, "Đoạn code dưới đây in ra gì?", ["4 * 2 = 8", "{a} * 2 = {a * 2}", "8 = 8", "a * 2 = 8"],
    code='a = 4\nprint(f"{a} * 2 = {a * 2}")',
    giai="Chỉ phần trong `{ }` được tính; `* 2 =` nằm ngoài nên in nguyên văn.")

# --- Phép toán ---
cau(T, "Lệnh dưới đây in ra gì?", ["3.4", "3", "2", "3.2"],
    code="print(17 / 5)",
    giai="`/` là chia thường, cho số thực 3.4. Muốn lấy phần nguyên dùng `//`.")

cau(T, "Lệnh dưới đây in ra gì?", ["3.0", "3", "3.3", "9 / 3"],
    code="print(9 / 3)",
    giai="Chia hết vẫn ra số thực: `/` luôn cho kiểu `float`.")

cau(T, "Lệnh dưới đây in ra gì?", ["14 20", "20 20", "14 14", "20 14"],
    code="print(2 + 3 * 4, (2 + 3) * 4)",
    giai="Nhân chia trước, cộng trừ sau như trong toán: `2 + 12` là 14. Có ngoặc thì tính trong ngoặc trước: `5 * 4` là 20.")

cau(T, "Lệnh dưới đây in ra gì?", ["10", "7", "16", "9"],
    code="print(3 ** 2 + 1)",
    giai="`**` là lũy thừa và được tính trước phép cộng: `3 ** 2` là 9, cộng 1 là 10.")

cau(T, "Lệnh dưới đây in ra gì?", ["3 2", "3 3", "2 3", "3.33 2"],
    code="print(20 // 6, 20 % 6)",
    giai="20 = 6 × 3 + 2: thương nguyên là 3, phần dư là 2.")

cau(T, "Lệnh dưới đây in ra gì?", ["7", "0", "0.7", "70"],
    code="print(7 % 10)",
    giai="7 chia 10 được 0, còn dư nguyên 7. Số có một chữ số thì `% 10` cho lại chính nó.")

_keo = ["23 % 4", "23 // 4", "23 / 4", "4 % 23"]
cau(T, "Có 23 cái kẹo chia đều cho 4 bạn. Biểu thức nào cho số kẹo **còn dư**?", _keo, 0,
    giai="23 = 4 × 5 + 3. `23 // 4` là 5 cái mỗi bạn, `23 % 4` là 3 cái còn dư.",
    kt=lambda: [eval(e) for e in _keo][0] == 3 and 23 - 4 * (23 // 4) == 3)

cau(T, "Đổi 7384 giây ra giờ, phút, giây. Lệnh dưới đây in ra gì?", ["2 3 4", "2 123 4", "2.05 3 4", "123 4 0"],
    code="s = 7384\nprint(s // 3600, s % 3600 // 60, s % 60)",
    giai="`7384 // 3600` là 2 giờ, dư `7384 % 3600` là 184 giây; `184 // 60` là 3 phút; `7384 % 60` là 4 giây.")

_du10 = ["Từ 0 đến 9", "Từ 1 đến 10", "Từ 0 đến 10", "Từ 1 đến 9"]
cau(T, "Với n là số nguyên dương bất kỳ, `n % 10` có thể nhận những giá trị nào?", _du10, 0,
    giai="Phần dư khi chia cho 10 luôn nhỏ hơn 10, nên chỉ từ 0 đến 9: đó chính là một chữ số.",
    kt=lambda: sorted({n % 10 for n in range(1, 1000)}) == list(range(10)))

# --- Tách chữ số ---
cau(T, "Lệnh dưới đây in ra gì?", ["3", "0", "903", "1"],
    code="print(9031 // 10 % 10)",
    giai="`9031 // 10` là 903 (đẩy hàng chục về cuối), rồi `903 % 10` lấy ra 3.")

cau(T, "Đoạn code dưới đây in ra gì?", ["3", "583", "1", "8"],
    code="n = 58316\nprint(n // 100 % 10)",
    giai="`58316 // 100` là 583, rồi `% 10` lấy chữ số cuối 3: đó là chữ số hàng trăm.")

_tram = ["n // 100 % 10", "n % 100 // 10", "n // 100", "n % 100"]
cau(T, "Biểu thức nào cho chữ số **hàng trăm** của số nguyên dương n (n có từ 3 chữ số trở lên)?", _tram,
    chon_dung_duy_nhat([f"({e}) == int(str(n)[-3])" for e in _tram], lambda v: True, [{"n": n} for n in range(100, 100000, 7)]),
    giai="Bước 1: `// 100` đẩy chữ số hàng trăm về cuối. Bước 2: `% 10` lấy nó ra. `n // 100` chỉ đúng khi n có đúng 3 chữ số.")

cau(T, "Lệnh dưới đây in ra gì?", ["47", "25", "472", "4"],
    code="print(4725 // 100)",
    giai="`// 100` bỏ đi **hai** chữ số cuối.")

cau(T, "Lệnh dưới đây in ra gì?", ["25", "47", "5", "2"],
    code="print(4725 % 100)",
    giai="`% 100` lấy **hai** chữ số cuối.")

cau(T, "Đoạn code dưới đây in ra gì?", ["13", "508", "5", "58"],
    code="n = 508\nprint(n // 100 + n // 10 % 10 + n % 10)",
    giai="Ba chữ số là 5, 0, 8; tổng là 13.")

cau(T, "Đoạn code đảo ngược số có 3 chữ số. Với n = 120 thì in ra gì?", ["21", "021", "120", "12"],
    code="n = 120\nprint(n % 10 * 100 + n // 10 % 10 * 10 + n // 100)",
    giai="Kết quả là số `0 * 100 + 2 * 10 + 1` = 21. Số nguyên không giữ số 0 ở đầu nên không in ra `021`.")

cau(T, "Muốn lấy chữ số hàng chục nhưng viết nhầm `/` thay cho `//`. Lệnh dưới đây in ra gì?", ["2.5", "2", "472.5", "5"],
    code="print(4725 / 10 % 10)",
    giai="`4725 / 10` là 472.5 (số thực), rồi `472.5 % 10` là 2.5. Tách chữ số phải dùng `//`.")

cau(T, "Đoạn code dưới đây in ra gì?", ["9 0 6", "9 90 6", "906 90 6", "6 0 9"],
    code="n = 906\nprint(n // 100, n // 10 % 10, n % 10)",
    giai="Hàng trăm `906 // 100` là 9; hàng chục `90 % 10` là 0; hàng đơn vị `906 % 10` là 6.")

# --- So sánh, True và False ---
cau(T, "Đoạn code dưới đây in ra gì?", ["False", "True", "7", "SyntaxError"],
    code="d = 7\nprint(d != 7)",
    giai="`!=` hỏi \"có khác không\". `d` đang là 7 nên câu trả lời là False.")

cau(T, "Lệnh dưới đây in ra gì?", ["True False", "False False", "True True", "False True"],
    code='print(5 == 5.0, "5" == 5)',
    giai="`5` và `5.0` cùng giá trị nên bằng nhau. Chuỗi `\"5\"` và số `5` khác kiểu nên không bao giờ bằng nhau.")

cau(T, "Đoạn code đếm chữ số d trong n. In ra gì?", ["2", "1", "3", "False"],
    code="n = 9001\nd = 0\nprint((n // 1000 == d) + (n // 100 % 10 == d) + (n // 10 % 10 == d) + (n % 10 == d))",
    giai="Bốn chữ số 9, 0, 0, 1 so với 0 cho False, True, True, False. Khi cộng, True là 1 và False là 0: tổng là 2.")

cau(T, "Lệnh dưới đây in ra gì?", ["2", "TrueTrueFalse", "True", "3"],
    code="print(True + True + False)",
    giai="Khi tính toán, `True` là 1 và `False` là 0.")

_chia3 = ["n % 3 == 0", "n / 3 == 0", "n // 3 == 0", "n % 3 == 1"]
cau(T, "Biểu thức nào cho True **khi và chỉ khi** số nguyên n chia hết cho 3?", _chia3,
    chon_dung_duy_nhat(_chia3, lambda v: v["n"] % 3 == 0, [{"n": n} for n in range(-30, 60)]),
    giai="Chia hết nghĩa là **phần dư bằng 0**: `n % 3 == 0`. `n / 3 == 0` chỉ đúng khi n bằng 0.")

_sai_cp = ["5 = x", "x = 5", "x = 5 + 5", 'x = "5"']
cau(T, "Dòng nào gây **lỗi cú pháp**?", _sai_cp, 0,
    giai="Phép gán cất giá trị bên **phải** vào hộp bên **trái**. Số 5 không phải tên hộp nên `5 = x` sai cú pháp.",
    kt=lambda: [hop_le(f"x = 1\n{d}") for d in _sai_cp] == [False, True, True, True])


assert len(DE["bien"]) == 15 and len(DE["tong-hop"]) == 50, (len(DE["bien"]), len(DE["tong-hop"]))
assert not any("if " in q["code"] for ds in DE.values() for q in ds), "buổi 1 chưa học if"

BD.xuat({"bien": {"thu_muc": "trac-nghiem-bien", "h1": "Python, biến và nhập xuất", "phut": 15,
                  "mo_ta": "15 câu về cách Python chạy code, print, biến, đặt tên biến, kiểu dữ liệu, input() và f-string."},
         "tong-hop": {"thu_muc": "trac-nghiem-tong-hop", "h1": "Tổng hợp buổi 1", "phut": 45,
                      "mo_ta": "50 câu ôn cả buổi 1: Python chạy thế nào, biến, kiểu dữ liệu, input(), f-string, phép toán, tách chữ số, so sánh và các lỗi thường gặp."}})
