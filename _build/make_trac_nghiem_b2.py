"""Sinh ba trang trắc nghiệm buổi 2, mỗi đề một trang riêng:
  web/buoi-2/trac-nghiem-on-buoi-1/ 15 câu: ôn buổi 1 đầu giờ, không dùng if
  web/buoi-2/trac-nghiem-if/        20 câu: if, else, elif, khối lệnh, thứ tự nhánh, toán tử 3 ngôi, phạm vi biến
  web/buoi-2/trac-nghiem-tong-hop/  50 câu: tổng hợp rẽ nhánh kết hợp kiến thức buổi 1
Đáp án của mọi câu "in ra gì" được tính bằng cách chạy code thật; các câu khái niệm được kiểm tra bằng compile/eval.
Chạy: .venv/bin/python make_trac_nghiem_b2.py
"""
import contextlib
import io

from pathlib import Path

from trac_nghiem_kit import BoDe, chon_dung_duy_nhat, hop_le, ket_qua, man_hinh

BD = BoDe(2, ["on-buoi-1", "if", "tong-hop"])
DE, cau = BD.de, BD.cau

# =================== ĐỀ GIỮA BUỔI: 20 câu ===================
G = "if"
cau(G, "Thành phần nào xác định các câu lệnh thuộc cùng khối lệnh sau `if`?",
    ["Mức thụt lề", "Cặp dấu ngoặc nhọn { }", "Dấu chấm phẩy ;", "Cặp dấu ngoặc tròn ( )"], 0,
    giai="Python dùng thụt lề để gom khối. Ngoặc nhọn là cách của C++, Java, JavaScript.",
    kt=lambda: ket_qua("x = 1\nif x > 5:\n    print('A')\n    print('B')") == "" and ket_qua("x = 1\nif x > 5:\n    print('A')\nprint('B')") == "B")

_dong_if = ["if n > 0:", "if n > 0", "if (n > 0);", "if n > 0 then:"]
cau(G, "Dòng `if` nào viết **đúng cú pháp** Python?", _dong_if, 0,
    giai="Dòng `if` kết thúc bằng dấu hai chấm `:`. Python không dùng `then`, cũng không dùng `;` để mở khối.",
    kt=lambda: [hop_le(f"n = 1\n{d}\n    pass") for d in _dong_if] == [True, False, False, False])

cau(G, "Đoạn code dưới đây in ra gì?", ["B", "A\nB", "A", "Không in gì"],
    code='x = 3\nif x > 5:\n    print("A")\nprint("B")',
    giai="`3 > 5` là False nên bỏ qua `print(\"A\")`. Dòng `print(\"B\")` không thụt lề, nằm ngoài `if`, nên luôn chạy.")

cau(G, "Chạy đoạn code dưới đây thì điều gì xảy ra?", ["IndentationError", "In ra Dương", "NameError", "Không in gì"],
    code='n = 4\nif n > 0:\nprint("Dương")',
    giai="Sau dòng có dấu `:` phải có ít nhất một dòng thụt vào. Thiếu thụt lề là **IndentationError**, chương trình chưa chạy dòng nào.")

cau(G, "Đoạn code dưới đây in ra gì?", ["Lẻ", "Chẵn", "Chẵn\nLẻ", "Không in gì"],
    code='n = 7\nif n % 2 == 0:\n    print("Chẵn")\nelse:\n    print("Lẻ")',
    giai="`7 % 2` là 1, điều kiện `1 == 0` sai nên chạy nhánh `else`.")

cau(G, "Với `t = 25`, đoạn code in ra gì?", ["Nóng", "Mát", "Lạnh", "Mát\nNóng"],
    code='t = 25\nif t < 15:\n    print("Lạnh")\nelif t < 25:\n    print("Mát")\nelse:\n    print("Nóng")',
    giai="Chú ý giá trị biên: `25 < 25` là False, nên không phải Mát mà rơi xuống `else`: Nóng.")

cau(G, "Đoạn code dưới đây in ra gì?", ["A", "B", "A\nB", "A\nB\nC"],
    code='n = 15\nif n > 10:\n    print("A")\nelif n > 5:\n    print("B")\nelse:\n    print("C")',
    giai="Gặp điều kiện đúng đầu tiên (`15 > 10`) thì chạy nhánh đó rồi **bỏ qua** các nhánh còn lại, dù `15 > 5` cũng đúng.")

cau(G, "Đổi `elif` thành `if`, đoạn code in ra gì?", ["A\nB", "A", "A\nB\nC", "B"],
    code='n = 15\nif n > 10:\n    print("A")\nif n > 5:\n    print("B")\nelse:\n    print("C")',
    giai="Hai `if` riêng được xét độc lập: in A, rồi xét tiếp `15 > 5` đúng nên in B. `else` chỉ đi với `if` ngay trên nó.")

cau(G, "Đoạn code xếp loại dưới đây in ra gì?", ["Trung bình", "Giỏi", "Giỏi\nTrung bình", "Không in gì"],
    code='diem = 9\nif diem >= 5:\n    print("Trung bình")\nelif diem >= 8:\n    print("Giỏi")',
    giai="`9 >= 5` đúng ngay nhánh đầu nên in Trung bình; nhánh `>= 8` không được xét. Với `>=`, phải xếp mức **cao** lên trước.")

_kha = ["diem >= 6.5", "diem < 8", "diem > 6.5", "diem <= 8"]
_mien = [{"diem": x / 2} for x in range(0, 21)]
cau(G, "Muốn in Giỏi khi điểm từ 8, Khá khi điểm từ 6.5 đến dưới 8, còn lại Chưa đạt. Điền gì vào chỗ trống?", _kha,
    chon_dung_duy_nhat([f"(not diem >= 8) and ({b})" for b in _kha], lambda v: 6.5 <= v["diem"] < 8, _mien),
    code='if diem >= 8:\n    print("Giỏi")\nelif ____:\n    print("Khá")\nelse:\n    print("Chưa đạt")',
    giai="Tới được `elif` nghĩa là điểm đã **dưới 8**, nên chỉ cần thêm `diem >= 6.5`. Dùng `>` thì 6.5 bị xếp sai.")

cau(G, "Đoạn code dưới đây in ra gì?", ["Âm", "Không âm", "-2", "SyntaxError"],
    code='n = -2\nkq = "Âm" if n < 0 else "Không âm"\nprint(kq)',
    giai="Toán tử 3 ngôi: lấy `\"Âm\"` nếu `n < 0` đúng, không thì lấy `\"Không âm\"`.")

_ba = ['kq = "Đạt" if d >= 5 else "Trượt"', 'kq = d >= 5 ? "Đạt" : "Trượt"', 'kq = if d >= 5 "Đạt" else "Trượt"', 'kq = "Đạt" if d >= 5']
cau(G, "Dòng nào viết **đúng** toán tử 3 ngôi của Python?", _ba, 0,
    giai="Python viết `giá_trị_1 if điều_kiện else giá_trị_2`, bắt buộc có `else`. Cách viết `? :` là của C, C++, Java, JavaScript.",
    kt=lambda: [hop_le("d = 7\n" + b) for b in _ba] == [True, False, False, False])

_trong = ["pass", "break", "continue", "return"]
cau(G, "Muốn tạm để trống khối lệnh sau `if` mà chương trình vẫn chạy được, ta viết gì trong khối?", _trong, 0,
    giai="`pass` là lệnh không làm gì, dùng để giữ chỗ. `break`, `continue`, `return` đặt ở đây đều báo lỗi cú pháp.",
    kt=lambda: [ket_qua(f"if True:\n    {x}\nprint('ok')") == "ok" for x in _trong] == [True, False, False, False])

_xet = 'x = 20\nif x < 10:\n    print("A")\nelif x < 30:\n    print("B")\nelif x < 50:\n    print("C")\nelse:\n    print("D")'


def _dem_dieu_kien(src):
    dem = [0]

    def kt(v):
        dem[0] += 1
        return v
    g = {"kt": kt}
    src2 = src.replace("if x < 10", "if kt(x < 10)").replace("elif x < 30", "elif kt(x < 30)").replace("elif x < 50", "elif kt(x < 50)")
    with contextlib.redirect_stdout(io.StringIO()):
        exec(src2, g)
    return dem[0]


cau(G, "Khi chạy đoạn code dưới đây, Python phải xét **bao nhiêu** điều kiện?", ["2", "1", "3", "4"], 0, code=_xet,
    giai="Xét `20 < 10` (sai), rồi `20 < 30` (đúng): in B và dừng. Hai điều kiện sau không được xét.",
    kt=lambda: _dem_dieu_kien(_xet) == 2)

cau(G, "Người dùng gõ 1 rồi nhấn Enter. Đoạn code in ra gì?", ["Khác", "Một", "Một\nKhác", "TypeError"],
    code='chon = input()\nif chon == 1:\n    print("Một")\nelse:\n    print("Khác")', inputs=["1"],
    giai="`input()` luôn trả về **chuỗi**: `\"1\" == 1` là False. Phải so với `\"1\"` hoặc dùng `int(input())`.")

# --- Phạm vi của biến ---
cau(G, "Đoạn code dưới đây in ra gì?", ["Đạt", "NameError", "Không in gì", "SyntaxError"],
    code='diem = 7\nif diem >= 5:\n    kq = "Đạt"\nprint(kq)',
    giai="Khối `if` **không** tạo phạm vi riêng: dòng gán đã chạy thì sau khối vẫn dùng được `kq`.")

cau(G, "Đổi `diem = 7` thành `diem = 3`. Đoạn code in ra gì?", ["NameError", "Đạt", "Không in gì", "None"],
    code='diem = 3\nif diem >= 5:\n    kq = "Đạt"\nprint(kq)',
    giai="Nhánh bị bỏ qua nên dòng `kq = \"Đạt\"` **chưa từng chạy**: hộp `kq` chưa có, dòng cuối báo **NameError**.")

cau(G, "Đoạn code dưới đây in ra gì?", ["0", "30", "350", "NameError"],
    code='tong = 350\nphi = 30\nif tong >= 300:\n    phi = 0\nprint(phi)',
    giai="`phi` được gán sẵn 30 trước `if`. Đơn 350 đủ điều kiện nên `phi` đổi thành 0. Đơn dưới 300 thì vẫn giữ 30, không bao giờ lỗi.")

_pv_goc = 'if diem >= 8:\n    xl = "Giỏi"\nelif diem >= 5:\n    xl = "Đạt"\n'
_pv_sua = ['Thêm else: gán xl = "Chưa đạt"', 'Thêm elif diem >= 3: gán xl = "Yếu"',
           "Đổi elif thành if", "Đổi tên biến xl thành Xl"]
_pv_code = [_pv_goc + 'else:\n    xl = "Chưa đạt"\n', _pv_goc + 'elif diem >= 3:\n    xl = "Yếu"\n',
            _pv_goc.replace("elif", "if"), _pv_goc.replace("xl", "Xl")]


def _khong_loi(sua):
    return all(ket_qua(f"diem = {d}\n{sua}print({'Xl' if 'Xl' in sua else 'xl'})") != "NameError" for d in [x / 2 for x in range(21)])


cau(G, "Đoạn code dưới đây báo NameError với một số điểm. Sửa cách nào để **mọi** điểm từ 0 đến 10 đều không lỗi?", _pv_sua, 0,
    code=_pv_goc + "print(xl)",
    giai="Có `elif` mà không có `else` thì còn đường không gán `xl` (điểm dưới 5). Thêm `else` thì nhánh nào cũng gán. Thêm `elif diem >= 3` vẫn sót điểm dưới 3.",
    kt=lambda: [_khong_loi(c) for c in _pv_code] == [True, False, False, False], mono=False)

_CPP_PV = '#include <iostream>\nusing namespace std;\nint main() {\n    int n = 7;\n    if (n > 0) {\n        int kq = 1;\n    }\n    cout << kq;\n}'


def _cpp_bao_loi(src):
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "a.cpp"
        f.write_text(src)
        r = subprocess.run(["g++", "-o", str(Path(d) / "a"), str(f)], capture_output=True, text=True)
    return r.returncode != 0 and "was not declared in this scope" in r.stderr


cau(G, "Trong C++, biến khai báo bên trong khối `{ }` của `if` rồi dùng **sau** khối thì sao?",
    ["Báo lỗi ngay khi biên dịch", "Chạy bình thường như Python", "In ra 0", "Chỉ lỗi khi nhánh if không chạy"], 0,
    code="if (n > 0) {\n    int kq = 1;\n}\ncout << kq;",
    giai="Trong C++, mỗi khối `{ }` có phạm vi riêng: ra khỏi khối là `kq` không còn. g++ báo lỗi ngay lúc biên dịch: `'kq' was not declared in this scope`.",
    kt=lambda: _cpp_bao_loi(_CPP_PV), mono=False)

# =================== ĐỀ CUỐI BUỔI: 20 câu ===================
C = "tong-hop"
_ten = ["diem_2", "2_diem", "diem-2", "diem 2"]
cau(C, "Tên biến nào **hợp lệ** trong Python?", _ten, 0,
    giai="Tên chỉ gồm chữ, số, `_` và không bắt đầu bằng số. `diem-2` bị đọc thành phép trừ.",
    kt=lambda: [hop_le(f"{t} = 1") for t in _ten] == [True, False, False, False])

cau(C, "Người dùng gõ 12 rồi nhấn Enter. Đoạn code in ra gì?", ["1212", "24", "12 12", "TypeError"],
    code="x = input()\nprint(x * 2)", inputs=["12"],
    giai="`x` là chuỗi `\"12\"`; nhân chuỗi với 2 là lặp chuỗi hai lần.")

cau(C, "Người dùng gõ 4725. Đoạn code in ra gì?", ["2", "5", "7", "472"],
    code="n = int(input())\nprint(n // 10 % 10)", inputs=["4725"],
    giai="`4725 // 10` là 472, rồi `472 % 10` là 2: chữ số hàng chục.")

# --- thêm: kiến thức buổi 1 ---
cau(C, "Người dùng gõ 12. Lệnh dưới đây in ra gì?", ["<class 'str'>", "<class 'int'>", "<class 'float'>", "12"],
    code="print(type(input()))", inputs=["12"],
    giai="`input()` luôn trả về chuỗi (`str`), kể cả khi người dùng gõ chữ số.")

cau(C, "Lệnh dưới đây in ra gì?", ["3 2", "3.4 2", "2 3", "3 3"],
    code="print(17 // 5, 17 % 5)",
    giai="17 chia 5 được 3, dư 2: `//` lấy phần nguyên, `%` lấy phần dư.")

cau(C, "Lệnh dưới đây in ra gì?", ["1024", "20", "100", "12"],
    code="print(2 ** 10)",
    giai="`**` là lũy thừa: 2 mũ 10 bằng 1024.")

cau(C, "Đoạn code dưới đây in ra gì?", ["4", "5", "472", "4.725"],
    code="n = 4725\nprint(n // 1000)",
    giai="Chia lấy nguyên cho 1000 bỏ ba chữ số cuối, còn chữ số hàng nghìn.")

cau(C, "Muốn lấy chữ số hàng chục của 4725, bạn viết `4725 % 10 // 10`. Lệnh in ra gì?", ["0", "2", "5", "47"],
    code="print(4725 % 10 // 10)",
    giai="Sai thứ tự: `4725 % 10` là 5, rồi `5 // 10` là 0. Đúng phải là `4725 // 10 % 10`.")

cau(C, "Đoạn code dưới đây in ra gì?", ["321", "123", "6", "312"],
    code="n = 123\nprint(n % 10 * 100 + n // 10 % 10 * 10 + n // 100)",
    giai="Lấy đơn vị (3) lên hàng trăm, chục (2) giữ hàng chục, trăm (1) xuống hàng đơn vị: 321.")

cau(C, "Lệnh dưới đây in ra gì?", ["Tổng: 7", "Tổng:7", "Tổng: 3 + 4", "Tổng: 34"],
    code='print("Tổng:", 3 + 4)',
    giai="`print` tính `3 + 4` trước, rồi in các giá trị cách nhau **một dấu cách**.")

cau(C, "Lệnh dưới đây in ra gì?", ["TypeError", "34", "7", "ValueError"],
    code='print("3" + 4)',
    giai="Không cộng được chuỗi với số: **TypeError**. Muốn cộng số thì `int(\"3\") + 4`.")

cau(C, "Đoạn code dưới đây in ra gì?", ["21", "15", "7", "5"],
    code="a = 5\na = a + 2\na = a * 3\nprint(a)",
    giai="Mỗi lần gán, giá trị cũ bị thay: 5, rồi 7, rồi 21.")

cau(C, "Đoạn code dưới đây in ra gì?", ["7 chia 2 dư 1", "x chia 2 dư x % 2", "7 chia 2 dư 3", "{x} chia 2 dư {x % 2}"],
    code='x = 7\nprint(f"{x} chia 2 dư {x % 2}")',
    giai="Trong f-string, biểu thức trong `{ }` được tính rồi thay vào.")

cau(C, "Đoạn code dưới đây in ra gì?", ["NameError", "8", "Diem", "SyntaxError"],
    code="diem = 8\nprint(Diem)",
    giai="Python phân biệt hoa thường: `Diem` là tên khác, chưa được gán nên báo **NameError**.")

_tu_khoa = ["class", "lop", "Class", "_class"]
cau(C, "Tên biến nào **không hợp lệ**?", _tu_khoa, 0,
    giai="`class` là từ khóa. `Class` khác `class` vì Python phân biệt hoa thường.",
    kt=lambda: [hop_le(f"{t} = 1") for t in _tu_khoa] == [False, True, True, True])

cau(C, "Lệnh dưới đây in ra gì?", ["7 9", "-7 9", "7 3", "-7 4"],
    code="print(abs(-7), max(3, 9, 4))",
    giai="`abs` lấy trị tuyệt đối, `max` lấy số lớn nhất.")

cau(C, "Lệnh dưới đây in ra gì?", ["False", "True", "SyntaxError", "4"],
    code="print(3 < 5 < 4)",
    giai="Viết liền nghĩa là `3 < 5 and 5 < 4`: vế sau sai nên cả biểu thức là False.")

cau(C, "Chương trình dưới đây (dòng 3 thiếu dấu `)`) chạy thì màn hình hiện gì?",
    ["Không in gì, báo SyntaxError", "Dòng 1 và Dòng 2, rồi báo SyntaxError", "Dòng 1, Dòng 2, Dòng 4", "Dòng 1, rồi báo SyntaxError"], 0,
    code='print("Dòng 1")\nprint("Dòng 2")\nprint("Dòng 3"\nprint("Dòng 4")',
    giai="Python **dịch cả file trước** khi chạy. Lỗi cú pháp ở đâu thì cũng không dòng nào được chạy.",
    kt=lambda: not hop_le('print("Dòng 1")\nprint("Dòng 2")\nprint("Dòng 3"\nprint("Dòng 4")'))


def _chay_phan(src):
    """(màn hình đã in, tên lỗi) khi chạy src."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(src, {})
        return buf.getvalue().strip(), ""
    except Exception as e:  # noqa: BLE001
        return buf.getvalue().strip(), type(e).__name__


cau(C, "Chương trình dưới đây chạy thì màn hình hiện gì?",
    ["Dòng 1 và Dòng 2, rồi báo NameError", "Không in gì, báo NameError", "Dòng 1, Dòng 2, Dòng 4", "Dòng 1, Dòng 2, x, Dòng 4"], 0,
    code='print("Dòng 1")\nprint("Dòng 2")\nprint(x)\nprint("Dòng 4")',
    giai="Không có lỗi cú pháp nên chương trình chạy từng dòng; tới dòng 3 dùng `x` chưa có thì dừng.",
    kt=lambda: _chay_phan('print("Dòng 1")\nprint("Dòng 2")\nprint(x)\nprint("Dòng 4")') == ("Dòng 1\nDòng 2", "NameError"))


_chan = ["n % 2 == 0", "n // 2 == 0", "n / 2 == 0", "n % 2 == 1"]
cau(C, "Biểu thức nào đúng **khi và chỉ khi** số nguyên n chẵn?", _chan,
    chon_dung_duy_nhat(_chan, lambda v: v["n"] % 2 == 0, [{"n": k} for k in range(-10, 11)]),
    giai="Chẵn là chia 2 **dư** 0, dùng `%`. `n // 2 == 0` chỉ đúng với 0 và 1.")

_cs = ["0 <= d <= 9", "d >= 0 or d <= 9", "0 < d < 9", "d >= 0 and d < 9"]
cau(C, "Biểu thức nào đúng khi d là một chữ số (từ 0 đến 9, kể cả hai đầu)?", _cs,
    chon_dung_duy_nhat(_cs, lambda v: 0 <= v["d"] <= 9, [{"d": k} for k in range(-5, 16)]),
    giai="Kể cả hai đầu nên dùng `<=` ở cả hai phía. Dùng `or` thì số nào cũng thỏa.")

_nhuan = ["(y % 4 == 0 and y % 100 != 0) or y % 400 == 0", "y % 4 == 0 and y % 100 != 0",
          "y % 4 == 0 or y % 100 != 0", "y % 4 == 0 and y % 100 != 0 and y % 400 == 0"]
cau(C, "Năm y nhuận nếu chia hết cho 4 nhưng không chia hết cho 100, hoặc chia hết cho 400. Biểu thức nào đúng?", _nhuan,
    chon_dung_duy_nhat(_nhuan, lambda v: (v["y"] % 4 == 0 and v["y"] % 100 != 0) or v["y"] % 400 == 0, [{"y": k} for k in range(1600, 2401)]),
    giai="Thiếu `or y % 400 == 0` thì năm 2000 bị coi là không nhuận.")

cau(C, "Lệnh dưới đây in ra gì?", ["True", "False", "None", "SyntaxError"],
    code="print(True or False and False)",
    giai="`and` được tính **trước** `or`: `False and False` là False, rồi `True or False` là True.")

cau(C, "Đoạn code dưới đây in ra gì?", ["False", "True", "5", "SyntaxError"],
    code="x = 5\nprint(not x > 3)",
    giai="`x > 3` là True, `not` đảo thành False.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Chỉ a dương", "Cả hai dương", "a không dương", "Chỉ a dương\na không dương"],
    code='a = 5\nb = -2\nif a > 0:\n    if b > 0:\n        print("Cả hai dương")\n    else:\n        print("Chỉ a dương")\nelse:\n    print("a không dương")',
    giai="`if` ngoài đúng nên vào trong; `if` trong sai nên chạy `else` của nó (cùng mức thụt lề với `if b > 0`).")

cau(C, "Đoạn code dưới đây in ra gì?", ["Giỏi", "Điểm không hợp lệ", "Trung bình", "Giỏi\nĐiểm không hợp lệ"],
    code='diem = 11\nif diem >= 8:\n    print("Giỏi")\nelif diem >= 5:\n    print("Trung bình")\nelif diem < 0 or diem > 10:\n    print("Điểm không hợp lệ")',
    giai="`11 >= 8` đúng trước nên in Giỏi. Kiểm tra dữ liệu sai phải đặt **đầu tiên**.")

cau(C, "Người dùng gõ 3. Đoạn code in ra gì?", ["Lựa chọn không hợp lệ", "Tạm biệt!", "Xin chào!", "Không in gì"],
    code='chon = input()\nif chon == "1":\n    print("Xin chào!")\nelif chon == "2":\n    print("Bình phương")\nelif chon == "0":\n    print("Tạm biệt!")\nelse:\n    print("Lựa chọn không hợp lệ")', inputs=["3"],
    giai="`\"3\"` không khớp nhánh nào nên rơi xuống `else`.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Hàng trăm\nHàng đơn vị", "Hàng trăm", "Hàng đơn vị", "Hàng trăm\nHàng chục\nHàng đơn vị"],
    code='n = 474\nd = 4\nif n // 100 == d:\n    print("Hàng trăm")\nif n // 10 % 10 == d:\n    print("Hàng chục")\nif n % 10 == d:\n    print("Hàng đơn vị")',
    giai="Ba `if` riêng nên xét đủ cả ba: hàng trăm 4, hàng chục 7, hàng đơn vị 4.")

cau(C, "Đoạn code dưới đây in ra gì?", ["7 lớn hơn 3", "a lớn hơn b", "{a} lớn hơn {b}", "3 lớn hơn 7"],
    code='a = 7\nb = 3\nif a > b:\n    print(f"{a} lớn hơn {b}")\nelse:\n    print(f"{b} lớn hơn {a}")',
    giai="f-string thay `{a}`, `{b}` bằng giá trị của biến.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Chẵn", "Lẻ", "18", "SyntaxError"],
    code='n = 4725\ntong = n // 1000 + n // 100 % 10 + n // 10 % 10 + n % 10\nprint("Chẵn" if tong % 2 == 0 else "Lẻ")',
    giai="Tổng chữ số 4 + 7 + 2 + 5 = 18, là số chẵn.")

cau(C, "Người dùng gõ 7.5. Điều gì xảy ra?", ["ValueError", "Đạt", "Chưa đạt", "TypeError"],
    code='diem = int(input())\nif diem >= 5:\n    print("Đạt")\nelse:\n    print("Chưa đạt")', inputs=["7.5"],
    giai="`int(\"7.5\")` báo **ValueError**: chuỗi có dấu chấm thì phải dùng `float()`.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Bằng 5.0", "Bằng 5", "Khác 5.0", "Khác 5"],
    code='x = 10 / 2\nif x == 5:\n    print("Bằng", x)\nelse:\n    print("Khác", x)',
    giai="`/` luôn ra số thực: x là 5.0. So sánh `5.0 == 5` vẫn đúng.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Lẻ -4", "Lẻ -3", "Chẵn -4", "Chẵn -3"],
    code='n = -7\nif n % 2 == 1:\n    print("Lẻ", n // 2)\nelse:\n    print("Chẵn", n // 2)',
    giai="`//` làm tròn **xuống**: -3.5 thành -4. Và `-7 % 2` là 1, nên điều kiện đúng.")

cau(C, "Người dùng gõ 9 rồi gõ 10. Đoạn code in ra gì?", ["9", "10", "910", "TypeError"],
    code="a = input()\nb = input()\nif a > b:\n    print(a)\nelse:\n    print(b)", inputs=["9", "10"],
    giai="Không có `int()` nên so sánh **chuỗi**, theo từng ký tự từ trái: `\"9\" > \"1\"`, nên `\"9\" > \"10\"` là True.")

_bang = ["if n = 5:", "if n == 5:", "if n >= 5:", "if n != 5:"]
cau(C, "Dòng nào gây **lỗi cú pháp**?", _bang, 0,
    giai="`=` là phép gán; so sánh bằng phải dùng `==`.",
    kt=lambda: [hop_le(f"n = 1\n{d}\n    pass") for d in _bang] == [False, True, True, True])

cau(C, "Đoạn code dưới đây in ra gì?", ["Chia hết cho 2 hoặc 3", "Chia hết cho 6", "Không chia hết", "2"],
    code='n = 9\ndem = (n % 2 == 0) + (n % 3 == 0)\nif dem == 2:\n    print("Chia hết cho 6")\nelif dem == 1:\n    print("Chia hết cho 2 hoặc 3")\nelse:\n    print("Không chia hết")',
    giai="True được tính như 1, False như 0: `False + True` là 1.")

# --- thêm: rẽ nhánh kết hợp ---
cau(C, "Đoạn code dưới đây in ra gì?", ["Không vào", "Vào", "Vào\nKhông vào", "SyntaxError"],
    code='tuoi = 16\nco_ve = True\nif tuoi >= 18 and co_ve:\n    print("Vào")\nelse:\n    print("Không vào")',
    giai="`and` cần **cả hai** vế đúng; `16 >= 18` sai nên cả điều kiện sai.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Nghỉ", "Đi học", "Nghỉ\nĐi học", "Không in gì"],
    code='ngay = "CN"\nif ngay == "T7" or ngay == "CN":\n    print("Nghỉ")\nelse:\n    print("Đi học")',
    giai="`or` chỉ cần **một** vế đúng: `ngay == \"CN\"` đúng.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Không phải chữ số", "12", "Không in gì", "SyntaxError"],
    code='d = 12\nif not (0 <= d <= 9):\n    print("Không phải chữ số")',
    giai="`0 <= 12 <= 9` là False, `not` đảo thành True nên in thông báo.")

_ngoai = ["d < 0 or d > 10", "d < 0 and d > 10", "not 0 < d < 10", "d <= 0 or d >= 10"]
cau(C, "Biểu thức nào đúng khi d nằm **ngoài** đoạn từ 0 đến 10?", _ngoai,
    chon_dung_duy_nhat(_ngoai, lambda v: not (0 <= v["d"] <= 10), [{"d": k} for k in range(-5, 16)]),
    giai="Ngoài đoạn là nhỏ hơn 0 **hoặc** lớn hơn 10. Dùng `and` thì không số nào thỏa; dùng `<=` thì 0 và 10 bị tính là ngoài.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Đạt", "Giỏi", "Trượt", "Giỏi\nĐạt"],
    code='diem = 7\nif diem >= 5:\n    if diem >= 8:\n        print("Giỏi")\n    else:\n        print("Đạt")\nelse:\n    print("Trượt")',
    giai="`7 >= 5` đúng nên vào trong; `7 >= 8` sai nên chạy `else` bên trong: Đạt.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Lớn nhất: 12", "Lớn nhất: 7", "Lớn nhất: 5", "Lớn nhất: 24"],
    code='a = 7\nb = 12\nc = 5\nlon = a\nif b > lon:\n    lon = b\nif c > lon:\n    lon = c\nprint("Lớn nhất:", lon)',
    giai="Tạm coi a lớn nhất (7); b lớn hơn nên `lon` thành 12; c không lớn hơn 12 nên giữ nguyên.")


def _dien_max(dk):
    for a in range(-3, 4):
        for b in range(-3, 4):
            g = {"a": a, "b": b}
            exec(f"if {dk}:\n    lon = a\nelse:\n    lon = b", g)
            if g["lon"] != max(a, b):
                return False
    return True


_max = ["a > b", "a < b", "a == b", "a != b"]
cau(C, "Muốn `lon` là số lớn hơn trong hai số a, b. Điền gì vào chỗ trống?", _max, 0,
    code="if ____:\n    lon = a\nelse:\n    lon = b",
    giai="Gán `lon = a` khi a lớn hơn b; ngược lại lấy b (kể cả khi bằng nhau).",
    kt=lambda: [_dien_max(x) for x in _max] == [True, False, False, False])

cau(C, "Đoạn code dưới đây in ra gì?", ["9", "4", "True", "SyntaxError"],
    code="a = 4\nb = 9\nprint(a if a > b else b)",
    giai="`4 > 9` sai nên lấy giá trị sau `else`: b, tức 9.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Không", "Dương", "Âm", "SyntaxError"],
    code='n = 0\nprint("Dương" if n > 0 else "Âm" if n < 0 else "Không")',
    giai="Toán tử 3 ngôi lồng: `0 > 0` sai, xét tiếp `0 < 0` cũng sai, nên lấy Không.")

cau(C, "Mua từ 500 nghìn giảm 20%, từ 200 nghìn giảm 10%. Đoạn code in ra gì?", ["Giảm 10%", "Giảm 20%", "Giảm 0%", "Giảm 10%\nGiảm 20%"],
    code='tong = 600\nif tong >= 200:\n    giam = 10\nelif tong >= 500:\n    giam = 20\nelse:\n    giam = 0\nprint(f"Giảm {giam}%")',
    giai="`600 >= 200` đúng trước nên giảm 10%; nhánh 500 không được xét. Phải xếp mức cao lên trước.")

cau(C, "Đoạn code dưới đây in ra gì?", ["Không nhuận", "Nhuận", "Nhuận\nKhông nhuận", "Không in gì"],
    code='nam = 1900\nif nam % 400 == 0:\n    print("Nhuận")\nelif nam % 100 == 0:\n    print("Không nhuận")\nelif nam % 4 == 0:\n    print("Nhuận")\nelse:\n    print("Không nhuận")',
    giai="1900 không chia hết cho 400 nhưng chia hết cho 100, nên rơi vào ngoại lệ: không nhuận.")

cau(C, "Người dùng gõ 2. Đoạn code in ra gì?", ["Khác", "Hai", "ValueError", "Hai\nKhác"],
    code='chon = int(input())\nif chon == "2":\n    print("Hai")\nelse:\n    print("Khác")', inputs=["2"],
    giai="`chon` đã là số 2 nhưng lại so với chuỗi `\"2\"`: số và chuỗi không bao giờ bằng nhau.")

cau(C, "Chạy đoạn code dưới đây thì điều gì xảy ra?", ["IndentationError", "In ra 5", "SyntaxError ở dòng 1", "Không in gì"],
    code="x = 5\n    print(x)",
    giai="Dòng 2 thụt lề mà không nằm sau dòng có dấu `:`: **IndentationError** (unexpected indent).")

cau(C, "Đoạn code dưới đây in ra gì?", ["Dài", "Ngắn", "6", "TypeError"],
    code='ten = "Python"\nif len(ten) > 5:\n    print("Dài")\nelse:\n    print("Ngắn")',
    giai="`len(\"Python\")` là 6, mà `6 > 5` đúng.")


# =================== ĐỀ ÔN BUỔI 1: 15 câu (đầu buổi 2, không dùng if) ===================
O = "on-buoi-1"
cau(O, "Lệnh dưới đây in ra gì?", ["6 1", "6.25 1", "6 4", "1 6"],
    code="print(25 // 4, 25 % 4)",
    giai="25 = 4 × 6 + 1: thương nguyên là 6, còn dư 1.")

cau(O, "Đoạn code dưới đây in ra gì?", ["6", "2", "0", "306"],
    code="n = 3062\nprint(n // 10 % 10)",
    giai="`3062 // 10` là 306, đẩy chữ số hàng chục về cuối; `306 % 10` lấy ra 6.")

cau(O, "Đoạn code dưới đây cộng chữ số đầu và chữ số cuối của n. In ra gì?", ["5", "32", "3062", "8"],
    code="n = 3062\nprint(n // 1000 + n % 10)",
    giai="Chữ số đầu `3062 // 1000` là 3, chữ số cuối `3062 % 10` là 2. Hai số cộng nhau: 5.")

cau(O, "Người dùng gõ 8 rồi gõ 2. Đoạn code in ra gì?", ["88", "16", "82", "TypeError"],
    code="a = input()\nb = int(input())\nprint(a * b)", inputs=["8", "2"],
    giai="`a` vẫn là chuỗi `\"8\"` vì quên `int()`, còn `b` là số 2. Chuỗi nhân số là lặp chuỗi: `88`.")

cau(O, "Đoạn code dưới đây in ra gì?", ["4.0", "4", "2.0", "4.00"],
    code="x = 10 / 5\nprint(x * 2)",
    giai="`10 / 5` là `2.0` (phép `/` luôn cho số thực), nhân 2 vẫn là số thực `4.0`.")

cau(O, "Đoạn code đổi phút ra giờ. In ra gì?", ["2h15", "2.25h15", "2h0.15", "{phut // 60}h{phut % 60}"],
    code='phut = 135\nprint(f"{phut // 60}h{phut % 60}")',
    giai="135 phút: `135 // 60` là 2 giờ, `135 % 60` là 15 phút còn dư. f-string chèn hai giá trị vào giữa chữ h.")

_ten_kw = ["for", "For", "for_", "_for"]
cau(O, "Tên nào **không** dùng được làm tên biến?", _ten_kw, 0,
    giai="`for` là **từ khóa** của Python. `For` vẫn dùng được vì Python phân biệt chữ hoa và chữ thường; thêm `_` cũng hợp lệ.",
    kt=lambda: [hop_le(f"{t} = 1") for t in _ten_kw] == [False, True, True, True])

cau(O, "Đoạn code dưới đây in ra gì?", ["16", "8", "4", "2"],
    code="x = 2\nx = x * x\nx = x * x\nprint(x)",
    giai="Mỗi dòng lấy giá trị hiện tại nhân với chính nó: 2 → 4 → 16.")

cau(O, "Lệnh dưới đây in ra gì?", ["=====", "= 5", "5", "TypeError"],
    code='print("=" * 5)',
    giai="Chuỗi nhân số là lặp chuỗi: dấu `=` lặp 5 lần. Hay dùng để in đường kẻ.")

cau(O, "Lệnh dưới đây in ra gì?", ["8", "0071", "ValueError", "71"],
    code='print(int("007") + 1)',
    giai="`int(\"007\")` đổi được thành số 7 (số 0 ở đầu bị bỏ), cộng 1 là 8.")

_float = ["7 / 7", "7 // 7", "7 % 7", "7 * 7"]
cau(O, "Phép tính nào cho kết quả là số thực (`float`)?", _float, 0,
    giai="Phép `/` **luôn** cho số thực, kể cả khi chia hết: `7 / 7` là `1.0`. Ba phép còn lại giữ số nguyên.",
    kt=lambda: [type(eval(e)) is float for e in _float] == [True, False, False, False])

cau(O, "Lệnh dưới đây in ra gì?", ["True False", "True True", "False False", "3 1"],
    code="print(10 // 3 == 3, 10 % 3 == 0)",
    giai="`10 // 3` là 3 nên vế đầu True. `10 % 3` là 1, khác 0, nên vế sau False.")

cau(O, "Đoạn code dưới đây in ra gì?", ["2", "3", "1", "TrueTrueFalse"],
    code="d = 5\nprint((d > 3) + (d > 4) + (d > 5))",
    giai="Ba phép so sánh cho True, True, False. Khi cộng, True là 1, False là 0: tổng 2.")

_thu_tu = "a = 5\nprint(a)\nprint(b)\nb = 2"
cau(O, "Chương trình dưới đây chạy thì màn hình hiện gì?", ["5\nNameError", "NameError", "5\n2", "5"], 0,
    code=_thu_tu,
    giai="Python chạy từ trên xuống. Dòng 2 in 5; tới dòng 3, hộp `b` chưa có (dòng gán ở **dưới**) nên báo **NameError** và dừng.",
    kt=lambda: man_hinh(_thu_tu) == "5\nNameError")

cau(O, "Đoạn code dưới đây in ra gì?", ["3 giờ 20 phút", "3.33 giờ 20 phút", "3 giờ 2 phút", "20 giờ 3 phút"],
    code='p = 200\nprint(p // 60, "giờ", p % 60, "phút")',
    giai="200 phút = 3 × 60 + 20: được 3 giờ, dư 20 phút. Dấu phẩy trong `print` chèn một dấu cách giữa các phần.")


assert len(DE["on-buoi-1"]) == 15 and not any("if " in q["code"] for q in DE["on-buoi-1"])
assert len(DE["if"]) == 20 and len(DE["tong-hop"]) == 50, len(DE["tong-hop"])

BD.xuat({"on-buoi-1": {"thu_muc": "trac-nghiem-on-buoi-1", "h1": "Ôn lại buổi 1", "phut": 15,
                       "mo_ta": "15 câu ôn nhanh buổi 1 trước khi học rẽ nhánh: phép toán // và %, tách chữ số, input(), kiểu dữ liệu, f-string, tên biến và so sánh."},
         "if": {"thu_muc": "trac-nghiem-if", "h1": "if – elif – else", "phut": 20,
                "mo_ta": "20 câu về if, else, elif, khối lệnh, thứ tự các nhánh, toán tử 3 ngôi và phạm vi của biến."},
         "tong-hop": {"thu_muc": "trac-nghiem-tong-hop", "h1": "Tổng hợp buổi 1 và buổi 2", "phut": 45,
                      "mo_ta": "50 câu kết hợp rẽ nhánh với biến, kiểu dữ liệu, input(), phép toán, tách chữ số, hàm có sẵn và so sánh."}})
