"""Sinh bài tập về nhà buổi 4: luyện đề theo khuôn đề ôn tập IS48A nhưng KHÔNG dùng lớp, NumPy, pandas.
Mỗi bản ghi là một list, mọi việc làm bằng hàm, if, vòng lặp (đúng kiến thức đến hết buổi 4).
  web/buoi-4/bai-tap-luyen-de/            trang cho học sinh: 6 đề có gợi ý, khung, kịch bản tự kiểm tra; không có lời giải
  web/buoi-4/Loi_giai_luyen_de_buoi_4.pdf lời giải 6 đề, không có link trên trang web

Mọi lời giải sinh từ đặc tả DE, được chạy thử (khoảng số đủ hai đầu mút, đếm/tổng đúng, menu chịu nhập sai) trước khi ghi trang.
Chạy: .venv/bin/python make_bai_tap_b4.py
"""
import json
import random
import re
import subprocess
import tempfile
from pathlib import Path

from slide_kit import chay_ns, esc, ghi_muc_luc
from trac_nghiem_kit import PAGE, WEB, fonts, md

THU = WEB / "buoi-4"

# ---------- Đặc tả đề ----------
# so: (tên, nhỏ nhất, lớn nhất, đơn vị, nhãn khi in, ý nghĩa); nếu "nhỏ nhất" là chuỗi thì đó là tên list hằng, "lớn nhất" là list để chọn
DE = {
    0: dict(ten="Theo dõi học sinh cần phụ đạo", vat="học sinh", bien="hs", ma=("ma_hs", "Mã học sinh", "HS"),
            chu=("lop", "LOP", ["10A1", "10A2", "10A3"], "Lớp học"),
            so=[("toan", 0, 10, "điểm", "Toán", "Điểm Toán"), ("van", 0, 10, "điểm", "Văn", "Điểm Văn"), ("vang", 0, 5, "buổi", "Vắng", "Số buổi vắng")],
            ham=("can_phu_dao", "(toan + van) / 2 < 5 or vang >= 3"), cau23=("dem_phu_dao", "Số học sinh cần phụ đạo", "Đếm cần phụ đạo"),
            mo_ta="Giáo viên chủ nhiệm cần biết học sinh nào cần phụ đạo. Dữ liệu được sinh ngẫu nhiên để mô phỏng.",
            quy_uoc="Học sinh **cần phụ đạo** khi điểm trung bình hai môn (Toán + Văn) / 2 dưới 5 **hoặc** vắng từ 3 buổi trở lên.",
            yc13="trả về `True` nếu điểm trung bình hai môn dưới 5 hoặc `vang >= 3`, ngược lại trả về `False`"),
    1: dict(ten="Theo dõi chỗ ngồi thư viện", vat="bản ghi", bien="bg", ma=("ma_bg", "Mã bản ghi", "TV"),
            chu=("khu_vuc", "KHU_VUC", ["Phòng đọc", "Khu tự học", "Khu làm việc nhóm"], "Khu vực"),
            so=[("ghe_dang_dung", 0, 60, "ghế", "Đang dùng", "Số ghế đang sử dụng"), ("luot_vao", 0, 100, "lượt", "Vào", "Số lượt vào trong giờ"),
                ("phut_cho", 0, 30, "phút", "Chờ", "Thời gian chờ trung bình")],
            ham=("can_ho_tro", "ghe_dang_dung >= 50 or phut_cho >= 15"), cau23=("dem_ho_tro", "Số bản ghi cần hỗ trợ", "Đếm cần hỗ trợ"),
            mo_ta="Thư viện cần theo dõi mức sử dụng chỗ ngồi theo từng khu vực. Dữ liệu được sinh ngẫu nhiên để mô phỏng.",
            quy_uoc="Khu vực **cần hỗ trợ** khi có từ 50 ghế đang sử dụng trở lên **hoặc** thời gian chờ từ 15 phút trở lên.",
            yc13="trả về `True` nếu `ghe_dang_dung >= 50` hoặc `phut_cho >= 15`, ngược lại trả về `False`"),
    2: dict(ten="Tính phí gửi xe", vat="lượt gửi", bien="lg", ma=("ma_luot", "Mã lượt gửi", "GX"),
            chu=("loai_xe", "LOAI_XE", ["Xe đạp", "Xe máy", "Ô tô"], "Loại xe"),
            so=[("so_gio", 1, 12, "giờ", "Gửi", "Số giờ gửi"), ("don_gia", "DON_GIA", [3000, 5000, 10000, 15000], "đồng/giờ", "Đơn giá", "Đơn giá mỗi giờ")],
            ham=("tien_gui", "so_gio * don_gia"), cau23=("tong_tien", "Tổng tiền gửi", "Tổng tiền"),
            mo_ta="Bãi xe của trường cần tính phí cho từng lượt gửi. Dữ liệu được sinh ngẫu nhiên để mô phỏng.",
            quy_uoc="Tiền gửi của một lượt = số giờ gửi × đơn giá. Tiền gửi **không lưu trong list**, mỗi khi cần thì gọi hàm để tính.",
            yc13="trả về số tiền gửi của lượt đó: `so_gio * don_gia`"),
    3: dict(ten="Theo dõi tồn kho học cụ", vat="mặt hàng", bien="mh", ma=("ma_hang", "Mã hàng", "HC"),
            chu=("nhom_hang", "NHOM_HANG", ["Văn phòng phẩm", "Dụng cụ vẽ", "Phụ kiện học tập"], "Nhóm hàng"),
            so=[("so_luong_ton", 0, 80, "sản phẩm", "Tồn", "Số lượng tồn kho"), ("ban_7_ngay", 0, 60, "sản phẩm", "Bán 7 ngày", "Số lượng bán trong 7 ngày"),
                ("ngay_cho", 1, 14, "ngày", "Chờ nhập", "Số ngày chờ nhập hàng")],
            ham=("can_nhap_them", "so_luong_ton <= 10 and ban_7_ngay >= 15"), cau23=("dem_nhap_them", "Số mặt hàng cần nhập thêm", "Đếm cần nhập thêm"),
            mo_ta="Cửa hàng học cụ cần biết mặt hàng nào sắp hết mà vẫn bán chạy. Dữ liệu được sinh ngẫu nhiên để mô phỏng.",
            quy_uoc="Mặt hàng **cần nhập thêm** khi tồn kho không quá 10 sản phẩm **và** bán từ 15 sản phẩm trở lên trong 7 ngày.",
            yc13="trả về `True` nếu `so_luong_ton <= 10` và `ban_7_ngay >= 15`, ngược lại trả về `False`"),
    4: dict(ten="Doanh thu căng tin", vat="đơn hàng", bien="dh", ma=("ma_don", "Mã đơn", "DH"),
            chu=("mon", "MON", ["Cơm gà", "Bún bò", "Bánh mì"], "Món"),
            so=[("so_phan", 1, 5, "phần", "Số phần", "Số phần đặt"), ("don_gia", "DON_GIA", [15000, 20000, 25000, 30000], "đồng/phần", "Đơn giá", "Giá mỗi phần")],
            ham=("thanh_tien", "so_phan * don_gia"), cau23=("doanh_thu", "Tổng doanh thu", "Doanh thu"),
            mo_ta="Căng tin trường cần tính tiền từng đơn và doanh thu cả buổi. Dữ liệu được sinh ngẫu nhiên để mô phỏng.",
            quy_uoc="Thành tiền của một đơn = số phần × đơn giá. Thành tiền **không lưu trong list**, mỗi khi cần thì gọi hàm để tính.",
            yc13="trả về thành tiền của đơn đó: `so_phan * don_gia`"),
    5: dict(ten="Bảo trì máy tính phòng thực hành", vat="máy", bien="may", ma=("ma_may", "Mã máy", "PM"),
            chu=("phong", "PHONG", ["Phòng A", "Phòng B", "Phòng C"], "Phòng"),
            so=[("gio_dung", 0, 12, "giờ", "Dùng", "Số giờ sử dụng trong ngày"), ("so_loi", 0, 10, "lỗi", "Lỗi", "Số lỗi ghi nhận"),
                ("nhiet_do", 30, 90, "độ C", "Nhiệt độ", "Nhiệt độ CPU cao nhất")],
            ham=("can_bao_tri", "so_loi >= 5 or (nhiet_do >= 75 and gio_dung >= 8)"), cau23=("dem_bao_tri", "Số máy cần bảo trì", "Đếm cần bảo trì"),
            mo_ta="Phòng thực hành cần biết máy nào phải bảo trì. Dữ liệu được sinh ngẫu nhiên để mô phỏng. Đề này điều kiện khó nhất.",
            quy_uoc="Máy **cần bảo trì** khi có từ 5 lỗi trở lên, **hoặc** vừa nóng từ 75 độ C trở lên **vừa** dùng từ 8 giờ trở lên.",
            yc13="trả về `True` nếu `so_loi >= 5` hoặc (`nhiet_do >= 75` và `gio_dung >= 8`), ngược lại trả về `False`"),
}
for d in DE.values():
    d["tong"] = d["cau23"][0] in ("tong_tien", "doanh_thu")
    d["cot"] = [d["ma"][0], d["chu"][0]] + [s[0] for s in d["so"]]
    d["menu"] = f"1. Sinh danh sách  2. Hiển thị  3. {d['cau23'][2]}  4. Thoát"


def dv(d):  # chữ ngắn để đặt tên hàm tạo: tao_bg, tao_hs, ...
    return f"tao_{d['bien']}"


# ---------- Sinh lời giải từ đặc tả ----------
def giai(d):
    b, so, (ham, bt) = d["bien"], d["so"], d["ham"]
    L = ["import random", "", f'{d["chu"][1]} = {json.dumps(d["chu"][2], ensure_ascii=False)}']
    L += [f"{s[1]} = {s[2]}" for s in so if isinstance(s[1], str)]
    L += ["", "", f"def {dv(d)}({', '.join(d['cot'])}):", f"    return [{', '.join(d['cot'])}]", "", ""]
    phan = " | ".join(f"{s[4]}: {{{b}[{i + 2}]}} {s[3]}" for i, s in enumerate(so))
    tien = f" | Tiền: {{{ham}({b})}} đồng" if d["tong"] else ""
    L += [f"def hien_thi({b}):", f'    print(f"{{{b}[0]}} | {{{b}[1]}} | {phan}{tien}")', "", ""]
    L += [f"def {ham}({b}):"] + [f"    {s[0]} = {b}[{i + 2}]" for i, s in enumerate(so) if re.search(rf"\b{s[0]}\b", bt)]
    L += [f"    return {bt}"] if d["tong"] else [f"    if {bt}:", "        return True", "    return False"]
    L += ["", "", "def tao_ds(n):", "    ds = []", "    for i in range(1, n + 1):", f"        {d['chu'][0]} = random.choice({d['chu'][1]})"]
    L += [f"        {s[0]} = " + (f"random.choice({s[1]})" if isinstance(s[1], str) else f"random.randint({s[1]}, {s[2]})") for s in so]
    L += [f'        ds.append({dv(d)}(f"{d["ma"][2]}{{i}}", {", ".join(d["cot"][1:])}))', "    return ds", "", ""]
    L += ["def xuat_ds(ds):", f"    for {b} in ds:", f"        hien_thi({b})", "", ""]
    f23 = d["cau23"][0]
    if d["tong"]:
        L += [f"def {f23}(ds):", "    tong = 0", f"    for {b} in ds:", f"        tong += {ham}({b})", "    return tong", "", ""]
    else:
        L += [f"def {f23}(ds):", "    so = 0", f"    for {b} in ds:", f"        if {ham}({b}):", "            so += 1", "    return so", "", ""]
    L += ["def nhap_so_luong():", "    while True:", f'        s = input("Số {d["vat"]}: ")', "        if s.isdigit() and int(s) > 0:",
          "            return int(s)", '        print("Phải nhập số nguyên dương")', "", ""]
    L += ["def menu():", "    ds = []", "    while True:", f'        print("{d["menu"]}")', '        chon = input("Chọn: ")',
          '        if chon == "4":', '            print("Tạm biệt")', "            break", '        elif chon == "1":', "            n = nhap_so_luong()",
          "            ds = tao_ds(n)          # sinh lại thì thay danh sách cũ", f'            print("Đã tạo", n, "{d["vat"]}")',
          '        elif chon != "2" and chon != "3":', '            print("Lựa chọn không hợp lệ")', "        elif len(ds) == 0:",
          '            print("Chưa có danh sách, chọn 1 trước")', '        elif chon == "2":', "            xuat_ds(ds)", "        else:",
          f'            print("{d["cau23"][1]}:", {f23}(ds))', "", "", "menu()"]
    return "\n".join(L) + "\n"


def chay(src, vao=(), seed=0):
    random.seed(seed)
    return chay_ns(src, [str(v) for v in vao])


def ham_cua(src):
    return src.rsplit("\n\n\nmenu()", 1)[0]


VAO = ["2", "9", "1", "abc", "0", "-3", "5", "2", "3", "1", "2", "2", "4"]


def buoc(d, vao, seed=4):
    """Chạy menu, tách màn hình theo từng lần hiện menu: [(lựa chọn, phần in ra sau đó)]."""
    mh = chay(GIAI[DE_SO[id(d)]], vao, seed)[0]
    ra = []
    for k in mh.split(d["menu"] + "\n")[1:]:
        dau, _, sau = k.partition("\n")
        ra.append((dau.removeprefix("Chọn: "), sau.rstrip("\n")))
    return mh, ra


def kiem_tra(so):
    d = DE[so]
    src = giai(d)
    compile(src, f"de_{so}", "exec")
    g = chay(ham_cua(src), seed=1)[1]
    ds = g["tao_ds"](4000)
    assert [x[0] for x in ds[:3]] == [f"{d['ma'][2]}{i}" for i in (1, 2, 3)] and all(len(x) == len(d["cot"]) for x in ds)
    assert {x[1] for x in ds} == set(d["chu"][2])
    for i, s in enumerate(d["so"]):
        v = [x[i + 2] for x in ds]
        assert all(type(t) is int for t in v)
        assert set(v) == set(s[2]) if isinstance(s[1], str) else (min(v), max(v)) == (s[1], s[2]), (so, s[0])
    f, ham = g[d["cau23"][0]], g[d["ham"][0]]
    dung = [eval(d["ham"][1], {}, dict(zip(d["cot"], x))) for x in ds]
    assert [ham(x) for x in ds] == dung and (d["tong"] or {type(ham(x)) for x in ds} == {bool})
    assert f(ds) == sum(dung) and f(ds[:1]) == int(dung[0]) and 0 < f(ds) < (10 ** 9 if d["tong"] else len(ds))
    dong = chay(ham_cua(src) + "\nhien_thi(tao_ds(1)[0])", seed=2)[0]
    assert "\n" not in dong and all(f" {s[3]}" in dong for s in d["so"]) and dong.startswith(f"{d['ma'][2]}1 | ")
    return src


GIAI = {so: kiem_tra(so) for so in DE}
DE_SO = {id(d): so for so, d in DE.items()}
for so, d in DE.items():
    mh, ra = buoc(d, VAO)
    v = d["vat"]
    nhap = "\n".join(f"Số {v}: {x}\nPhải nhập số nguyên dương" for x in ("abc", "0", "-3"))
    assert [c for c, _ in ra] == ["2", "9", "1", "2", "3", "1", "2", "4"]
    assert ra[0][1] == "Chưa có danh sách, chọn 1 trước" and ra[1][1] == "Lựa chọn không hợp lệ"
    assert ra[2][1] == f"{nhap}\nSố {v}: 5\nĐã tạo 5 {v}" and ra[3][1].count("\n") == 4 and ra[4][1].startswith(d["cau23"][1] + ": ")
    assert ra[5][1] == f"Số {v}: 2\nĐã tạo 2 {v}" and [l.split(" | ")[0] for l in ra[6][1].split("\n")] == [f"{d['ma'][2]}1", f"{d['ma'][2]}2"]
    assert ra[7][1] == "Tạm biệt" and mh.endswith("Tạm biệt")
    d["chay_thu"] = mh

# Các câu khẳng định trên trang đều được thử thật
assert "-3".isdigit() is False and "abc".isdigit() is False and "0".isdigit() is True and "12".isdigit() is True
try:
    int("abc")
    raise AssertionError
except ValueError:
    pass
assert chay("import random\nprint(random.randint(1, 6))")[0] in list("123456")
_r = random.Random(0)
assert {_r.randint(0, 3) for _ in range(500)} == {0, 1, 2, 3} and set(range(0, 3)) == {0, 1, 2}
_sai = 'def dem(ds):\n    so = 0\n    for x in ds:\n        if x > 5:\n            so += 1\n        return so\nprint(dem([9, 8, 7]))'
assert chay(_sai)[0] == "1"
assert chay('chon = input("Chọn: ")\nif chon == 1:\n    print("Sinh")\nelse:\n    print("Không khớp")', ["1"])[0].endswith("Không khớp")

CHO_SAN = 'import random\n\nprint(random.randint(1, 6))               # số nguyên từ 1 đến 6, có cả 1 và 6\nprint(random.choice(["Kéo", "Búa", "Bao"]))  # một phần tử bất kỳ của list\nprint("12".isdigit(), "-3".isdigit(), "abc".isdigit())'
CHO_SAN_RA = chay(CHO_SAN, seed=7)[0]
assert CHO_SAN_RA.split("\n")[2] == "True False False"

# ---------- Gợi ý riêng từng đề ----------
GOI_Y = {
    0: ["`can_phu_dao` cần ba vị trí: `toan = hs[2]`, `van = hs[3]`, `vang = hs[4]`.",
        "Điểm trung bình là `(toan + van) / 2`, nhớ có ngoặc. “Dưới 5” là `< 5`, “từ 3 buổi trở lên” là `>= 3`.",
        "Menu: xét `4` và `1` trước (không cần danh sách), rồi loại lựa chọn sai, cuối cùng mới kiểm tra `len(ds) == 0`."],
    1: ["`can_ho_tro` chỉ cần hai vị trí: `ghe_dang_dung = bg[2]`, `phut_cho = bg[4]`. Vị trí 3 (`luot_vao`) không dùng.",
        "“Từ 50 trở lên” là `>= 50`, “hoặc” là `or`.",
        "Câu 2.3: `so = 0` trước vòng lặp, mỗi bản ghi `if can_ho_tro(bg):` thì `so += 1`, hết vòng lặp mới `return so`."],
    2: ["Đơn giá không phải khoảng số mà là chọn trong list: khai báo `DON_GIA = [3000, 5000, 10000, 15000]` rồi `random.choice(DON_GIA)`.",
        "Tiền gửi **không** là phần tử của list. `hien_thi` gọi `tien_gui(lg)` để in tiền.",
        "Câu 2.3 cộng dồn: `tong = 0`, rồi `tong += tien_gui(lg)` cho từng lượt."],
    3: ["“Không quá 10” là `<= 10`, “và” là `and`: cả hai điều kiện cùng đúng mới cần nhập.",
        "`ngay_cho` sinh từ **1** đến 14, không phải từ 0.",
        "Thử tay: tồn 8, bán 20 thì cần nhập; tồn 8, bán 10 thì không; tồn 30, bán 50 cũng không."],
    4: ["Giống đề 3 nhưng đổi tên: `MON`, `so_phan` từ 1 đến 5, `DON_GIA = [15000, 20000, 25000, 30000]`.",
        "`thanh_tien(dh)` trả về số, `doanh_thu(ds)` cộng dồn các số đó.",
        "Menu mục 3 in `Tổng doanh thu: ...`."],
    5: ["Điều kiện có ngoặc: `so_loi >= 5 or (nhiet_do >= 75 and gio_dung >= 8)`. Bỏ ngoặc vẫn chạy cùng kết quả vì `and` làm trước `or`, nhưng có ngoặc thì dễ đọc hơn.",
        "Thử tay: 6 lỗi thì luôn cần bảo trì; 0 lỗi, 80 độ, 9 giờ thì cần; 0 lỗi, 80 độ, 3 giờ thì không.",
        "Hàm điều kiện cần cả ba số: lấy `gio_dung = may[2]`, `so_loi = may[3]`, `nhiet_do = may[4]`."],
}
_t = lambda so, *x: eval(DE[so]["ham"][1], {}, dict(zip(DE[so]["cot"][2:], x)))  # noqa: E731
assert (_t(3, 8, 20, 5), _t(3, 8, 10, 5), _t(3, 30, 50, 5)) == (True, False, False)
assert (_t(5, 3, 6, 40), _t(5, 9, 0, 80), _t(5, 3, 0, 80)) == (True, True, False)
assert all(eval(DE[5]["ham"][1].replace("(", "").replace(")", ""), {}, dict(zip(DE[5]["cot"][2:], (g, l, n)))) == _t(5, g, l, n)
           for g in range(13) for l in range(11) for n in range(30, 91, 5))

BAY = [("Nhầm ngược với range", "`random.randint(0, 60)` lấy **cả** 60, còn `range(0, 60)` thì dừng ở 59. Đề ghi “từ 0 đến 60” thì viết `randint(0, 60)`."),
       ("Mã bắt đầu từ 0", "Dùng `range(1, n + 1)` để mã chạy TV1 … TVn. Viết `range(n)` sẽ ra TV0."),
       ("Sai thứ tự trong list", "Hàm tạo trả về list theo đúng thứ tự của đề. Lệch một vị trí là mọi hàm phía sau đọc nhầm số."),
       ("In thay vì trả về", "Hàm điều kiện và hàm tiền phải `return`. Dùng `print` thì `if can_ho_tro(bg):` luôn nhận `None`, không bao giờ đếm được."),
       ("return nằm trong vòng lặp", "`return so` thụt vào trong `for` thì hàm dừng sau phần tử đầu tiên, kết quả chỉ là 0 hoặc 1."),
       ("So sánh chuỗi với số", "`input()` trả về chuỗi: viết `chon == \"1\"`, không phải `chon == 1` (so với số thì luôn sai)."),
       ("Đặt ds = [] trong vòng lặp menu", "Mỗi vòng lặp sẽ xóa danh sách. Đặt `ds = []` **trước** `while True`."),
       ("int() khi chưa kiểm tra", "`int(\"abc\")` báo lỗi ValueError và chương trình dừng. Kiểm tra `s.isdigit()` trước rồi mới `int(s)`.")]


# ---------- Khung chương trình: giữ dòng def, thân hàm thay bằng việc cần làm ----------
def khung(so):
    d = DE[so]
    viec = {dv(d): "Câu 1.1: trả về list theo đúng thứ tự của đề", "hien_thi": "Câu 1.2: in đủ thông tin trên một dòng, kèm đơn vị",
            d["ham"][0]: "Câu 1.3: " + re.sub(r"`", "", d["yc13"]), "tao_ds": f"Câu 2.1: mã từ {d['ma'][2]}1, random.choice, random.randint",
            "xuat_ds": "Câu 2.2: gọi hien_thi cho từng phần tử", d["cau23"][0]: "Câu 2.3: " + ("cộng dồn" if d["tong"] else "đếm") + f" bằng cách gọi {d['ham'][0]}",
            "nhap_so_luong": "Câu 3: hỏi lại đến khi là số nguyên dương (dùng isdigit)", "menu": "Câu 3: lặp đến khi chọn 4, xử lý các lưu ý của đề"}
    ra = []
    for dong in GIAI[so].split("\n"):
        m = re.match(r"def (\w+)\(", dong)
        if m:
            ra += [dong, "    # " + viec[m.group(1)], "    pass"]
        elif re.match(r"(import |[A-Z_]+ = |menu\(\)|$)", dong):
            ra.append(dong)
    src = re.sub(r"\n{4,}", "\n\n\n", "\n".join(ra))
    compile(src, f"khung_{so}", "exec")
    assert src.count("pass") == GIAI[so].count("def ")
    return src


# ---------- HTML ----------
def ma_html(src):
    """Tô chú thích # ... cho dễ đọc, phần còn lại giữ nguyên."""
    return "\n".join(re.sub(r"(  # .*|^# .*|    # .*)$", r'<i>\1</i>', esc(l)) for l in src.rstrip("\n").split("\n"))


def bang_html(tieu, hang, lop=""):
    return (f'<table class="{lop}"><thead><tr>{"".join(f"<th>{esc(t)}</th>" for t in tieu)}</tr></thead><tbody>'
            + "".join("<tr>" + "".join(f"<td>{md(c)}</td>" for c in h) + "</tr>" for h in hang) + "</tbody></table>")


def gia_tri(s):
    if isinstance(s[1], str):
        return f"chọn từ {', '.join(map(str, s[2]))}"
    return f"số nguyên từ {s[1]} đến {s[2]} {s[3]}"


def de_html(so):
    d = DE[so]
    b, tt, (ham, _) = d["bien"], d["ma"][2], d["ham"]
    hang = [["0", f"`{d['ma'][0]}`", d["ma"][1], f"{tt}1, {tt}2, …"], ["1", f"`{d['chu'][0]}`", d["chu"][3], "chọn từ " + ", ".join(d["chu"][2])]]
    hang += [[str(i + 2), f"`{s[0]}`", s[5], gia_tri(s)] for i, s in enumerate(d["so"])]
    hang_cau = f"Viết hàm `{d['cau23'][0]}(ds)` " + (f"trả về tổng {'tiền gửi' if ham == 'tien_gui' else 'thành tiền'} của cả danh sách bằng cách gọi `{ham}` cho từng phần tử."
                                                    if d["tong"] else f"trả về số {d['vat']} cần{d['cau23'][1].split('cần', 1)[1]} bằng cách gọi `{ham}` cho từng phần tử.")
    return f'''<p class="de">{md(d["mo_ta"])}</p>
<p class="de">Mỗi {esc(d["vat"])} lưu bằng <b>một list {len(d["cot"])} phần tử</b>, đúng thứ tự sau. Cả danh sách là list của các list đó.</p>
{bang_html(["Vị trí", "Tên", "Ý nghĩa", "Giá trị"], hang, "vt")}
<p class="de quy">{md(d["quy_uoc"])}</p>
<div class="cau"><p class="ct">Câu 1 (3 điểm). Hàm cho một {esc(d["vat"])}</p><ol>
<li>{md(f"Viết hàm `{dv(d)}({', '.join(d['cot'])})` trả về list theo đúng thứ tự ở bảng trên.")} <span class="d">(1 điểm)</span></li>
<li>{md(f"Viết hàm `hien_thi({b})` in đầy đủ thông tin một {d['vat']} trên một dòng, kèm đơn vị " + ", ".join(s[3] for s in d["so"]) + (", và số tiền" if d["tong"] else "") + ".")} <span class="d">(1 điểm)</span></li>
<li>{md(f"Viết hàm `{ham}({b})` {d['yc13']}.")} <span class="d">(1 điểm)</span></li></ol></div>
<div class="cau"><p class="ct">Câu 2 (4 điểm). Sinh và xử lý danh sách</p><ol>
<li>{md(f"Viết hàm `tao_ds(n)` sinh danh sách n {d['vat']}. Mã tạo lần lượt từ {tt}1. Chọn ngẫu nhiên `{d['chu'][0]}` từ danh sách đã cho. Dùng `random` sinh các giá trị số trong khoảng quy định, **bao gồm cả hai đầu mút**.")} <span class="d">(2 điểm)</span></li>
<li>{md(f"Viết hàm `xuat_ds(ds)` hiển thị danh sách bằng cách gọi `hien_thi` cho từng phần tử.")} <span class="d">(1 điểm)</span></li>
<li>{md(hang_cau)} <span class="d">(1 điểm)</span></li></ol></div>
<div class="cau"><p class="ct">Câu 3 (3 điểm). Chương trình menu</p>
<p>{md("Tạo menu lặp đến khi chọn thoát. Mỗi thao tác gọi hàm đã viết.")}</p>
<ol><li>Sinh ngẫu nhiên danh sách (hỏi số lượng).</li><li>Hiển thị danh sách.</li><li>{esc(d["cau23"][1])}.</li><li>Thoát.</li></ol>
<p class="luu">{md("**Lưu ý:** thông báo nếu chưa tạo danh sách mà chọn 2 hoặc 3. Số lượng nhập không phải số nguyên dương thì báo và hỏi lại. Lựa chọn ngoài 1 đến 4 thì báo không hợp lệ. Sinh lại thì thay danh sách cũ.")}</p></div>'''


def kich_ban(so):
    d = DE[so]
    tt = d["ma"][2]
    ra = buoc(d, VAO)[1]
    return [["2 (lúc chưa sinh)", ra[0][1]], ["9", ra[1][1]], ["1, rồi gõ abc, 0, -3, 5", "báo nhập sai 3 lần, rồi: " + ra[2][1].split("\n")[-1]],
            ["2", f"5 dòng, mã {tt}1 đến {tt}5, có đơn vị"], ["3", ra[4][1].split(":")[0] + ": một con số"],
            ["1, rồi gõ 2, rồi chọn 2", f"chỉ còn 2 dòng {tt}1, {tt}2: danh sách cũ đã bị thay"], ["4", "Tạm biệt, chương trình dừng"]]


def the(so):
    d = DE[so]
    nhan = f"Đề {so + 1:02d}"
    than = f'''<details><summary>Gợi ý</summary><ol>{"".join(f"<li>{md(t)}</li>" for t in GOI_Y[so])}</ol></details>
<details><summary>Khung chương trình (chỉ có tên hàm, tự viết phần thân)</summary><pre>{ma_html(khung(so))}</pre></details>'''
    return f'''<article class="q" id="de-{so}">
<div class="qh"><span class="qn">{nhan}</span><h2>{esc(d["ten"])}</h2></div>
{de_html(so)}
{than}
<h3>Tự kiểm tra trước khi nộp</h3>
<p class="nho">Chạy menu và gõ lần lượt từ trên xuống. Lời in ra có thể khác, nhưng chương trình phải làm đúng như cột bên phải và <b>không bao giờ dừng vì lỗi</b>.</p>
{bang_html(["Gõ", "Phải thấy"], kich_ban(so))}
</article>'''


CSS = re.search(r"<style>(.*?)</style>", PAGE, re.S).group(1) + """
main { padding-bottom: 60px; }
.q { padding: 26px 28px; margin-bottom: 22px; } .qh { align-items: center; flex-wrap: wrap; }
h2 { flex: 1; margin: 0; font-size: 24px; line-height: 1.25; color: var(--navy); min-width: 200px; } .qn { margin: 0; white-space: nowrap; }
h3 { font-size: 18px; color: var(--teal); margin: 22px 0 8px; letter-spacing: 0.02em; }
.de { margin: 14px 0; } .quy { background: #FFF6DA; border-left: 4px solid var(--yel); padding: 10px 14px; border-radius: 0 10px 10px 0; }
.nho { font-size: 16px; color: var(--muted); margin: 6px 0 10px; }
code { font-family: 'Roboto Mono', monospace; color: var(--teal); font-weight: 700; font-size: 0.9em; }
.cau { margin: 16px 0 0; } .ct { font-weight: 800; color: var(--navy); margin: 0 0 4px; } .cau ol { margin: 4px 0 0; padding-left: 26px; } .cau li { margin: 4px 0; } .cau p { margin: 4px 0; }
.d { color: var(--muted); font-size: 15px; white-space: nowrap; } .luu { font-size: 16.5px; }
table { width: 100%; border-collapse: collapse; border-radius: 14px; overflow: hidden; margin-bottom: 12px; }
th { background: var(--navy); color: #F7F9F8; text-align: left; font-size: 15px; padding: 9px 14px; }
td { font-size: 15.5px; padding: 8px 14px; background: #fff; vertical-align: top; } tr:nth-child(even) td { background: #EEF5F3; }
td:first-child { font-weight: 700; color: var(--navy); white-space: nowrap; } table.vt td:first-child { text-align: center; width: 76px; } table.vt th:first-child { white-space: nowrap; }
pre { white-space: pre; font-family: 'Roboto Mono', monospace; font-size: 14px; line-height: 1.5; background: #14242B; color: #E8F1EF; border-radius: 12px; padding: 14px 18px; overflow-x: auto; margin: 0 0 14px; }
pre i { color: #8FB3AC; font-style: normal; } pre.ra { background: #fff; color: var(--ink); border: 2px solid var(--mint); }
details { background: var(--mint); border-radius: 14px; margin-top: 10px; } summary { cursor: pointer; font-weight: 700; color: var(--navy); padding: 12px 18px; border-radius: 14px; }
summary:focus-visible { outline: 3px solid var(--yel); }
details ol { margin: 0; padding: 0 22px 10px 40px; } details li { margin: 6px 0; } details pre { margin: 0 18px 14px; }
.vs { padding-left: 24px; } .vs li { margin: 6px 0; }
.muc { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 20px; } .muc a { background: var(--mint); color: var(--navy); font-weight: 700; text-decoration: none; padding: 6px 14px; border-radius: 12px; font-size: 15px; }
.muc a:hover, .muc a:focus-visible { background: var(--yel); }
.cho pre { margin: 0 0 10px; }
.bay { columns: 2; column-gap: 28px; padding-left: 22px; } .bay li { margin: 0 0 10px; break-inside: avoid; }
@media (max-width: 720px) { .bay { columns: 1; } td:first-child { white-space: normal; } }
"""
H1 = "Luyện đề ôn tập bằng hàm và list"
trang = THU / "bai-tap-luyen-de" / "index.html"
trang.parent.mkdir(parents=True, exist_ok=True)
trang.write_text(f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bài tập buổi 4 · {H1}</title>
{fonts}
<style>{CSS}</style></head>
<body>
<header><div class="wrap">
<div class="top"><div><p class="eb">Bài tập về nhà · Buổi 4</p><h1>{H1}</h1></div><a href="../../">← Về mục lục</a></div>
<p class="meta">6 đề · mỗi đề 3 câu, 10 điểm · khoảng 45 phút một đề</p>
</div></header>
<main><div class="wrap">
<div class="info"><p>Các đề cùng khuôn với đề ôn tập cuối kỳ, nhưng chỉ dùng những gì đã học: <b>biến, if, vòng lặp, hàm, list</b>.
Chưa dùng lớp: mỗi bản ghi là <b>một list</b>, cả danh sách là <b>list của list</b> như bài quản lý học sinh trên lớp.
Làm lần lượt từ đề 1, đề 6 khó nhất. Tên tệp: <code>STT_Tensv_masv.py</code> (không dấu, không khoảng trắng).</p></div>
<nav class="muc" aria-label="Các đề">{"".join(f'<a href="#de-{so}">Đề {so + 1}</a>' for so in DE)}<a href="#bay">Chỗ hay mất điểm</a></nav>
<article class="q" id="cho-san"><div class="qh"><span class="qn">Cho sẵn</span><h2>Ba lệnh mới dùng trong mọi đề</h2></div>
<p class="nho">Chưa học trên lớp nên đề cho sẵn: chép đúng cách dùng là đủ. Dòng <code>import random</code> đặt ở đầu tệp.</p>
<div class="cho"><pre>{ma_html(CHO_SAN)}</pre><div><p class="nho">Một lần chạy in ra (số ngẫu nhiên nên lần khác sẽ khác):</p><pre class="ra">{esc(CHO_SAN_RA)}</pre></div></div>
{bang_html(["Lệnh", "Dùng để"], [["`random.randint(a, b)`", "sinh số nguyên ngẫu nhiên từ a đến b, **có cả a và b**"],
                                ["`random.choice(ds)`", "lấy ngẫu nhiên một phần tử của list `ds`"],
                                ["`s.isdigit()`", "`True` nếu chuỗi `s` khác rỗng và toàn chữ số. `\"-3\"` và `\"abc\"` cho `False`, nên kiểm tra trước khi `int(s)`"]])}
</article>
{"".join(the(so) for so in DE)}
<article class="q" id="bay"><div class="qh"><span class="qn">Trước khi nộp</span><h2>Tám chỗ hay mất điểm</h2></div>
<ol class="bay">{"".join(f"<li><b>{esc(h)}.</b> {md(t)}</li>" for h, t in BAY)}</ol></article>
</div></main>
</body></html>
''')
ghi_muc_luc(WEB)
print("Trang:", trang)


# ---------- PDF lời giải (cho giáo viên) ----------
def lg_pdf(so):
    d = DE[so]
    f23 = d["cau23"][0]
    thu = chay(ham_cua(GIAI[so]) + f'\nds = tao_ds(4)\nxuat_ds(ds)\nprint("{d["cau23"][1]}:", {f23}(ds))', seed=5)[0]
    return f'''<div class="lg"><p class="ten"><span class="so">Đề {so + 1:02d}.</span> {esc(d["ten"])}</p>
<p class="de">{md(d["quy_uoc"])}</p>
<p class="nhan">Chương trình hoàn chỉnh</p><pre>{ma_html(GIAI[so])}</pre>
<p class="nhan">Chạy thử: sinh 4 {esc(d["vat"])}, hiển thị, câu 2.3</p><pre class="ra">{esc(thu)}</pre>
<p class="luu"><b>Chấm nhanh.</b> {md(GOI_Y[so][0])}</p></div>'''


PDF_HTML = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Lời giải luyện đề buổi 4</title><style>
@page {{ size: A4; margin: 13mm 16mm 12mm; }}
body {{ font-family: 'Liberation Serif', 'Times New Roman', serif; font-size: 11.5pt; line-height: 1.35; color: #1a1a1a; margin: 0; }}
p {{ margin: 0; }}
.dau {{ border-bottom: 1.5px solid #1F5F6B; padding-bottom: 8px; margin-bottom: 6px; }}
.tieu-de {{ font-weight: bold; font-size: 17pt; color: #1F5F6B; }} .phu {{ font-style: italic; color: #555; }}
.lg {{ padding: 10px 0 12px; }} .lg + .lg {{ break-before: page; }}
.ten {{ font-weight: bold; font-size: 13pt; }} .so {{ color: #1F5F6B; }}
.de {{ color: #444; font-style: italic; margin-bottom: 6px; }}
.nhan {{ font-size: 8.5pt; color: #777; letter-spacing: 0.5px; text-transform: uppercase; margin: 6px 0 2px; }}
pre {{ font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 8.3pt; line-height: 1.26; margin: 0; padding: 5px 10px; background: #F1F5F6; border-radius: 4px; color: #222; white-space: pre-wrap; }}
pre.ra {{ background: #fff; border: 1px solid #C8D3D6; }}
pre i {{ color: #6b7b80; }}
code {{ font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 9.5pt; }}
.luu {{ margin-top: 6px; padding-left: 10px; border-left: 2.5px solid #1F5F6B; }}
</style></head><body>
<div class="dau"><p class="tieu-de">Lời giải luyện đề – Buổi 4</p><p class="phu">Hàm, list, if, vòng lặp; không dùng lớp. Mỗi chương trình đã chạy thử: khoảng số đủ hai đầu mút, đếm và tổng đúng, menu chịu được nhập sai, sinh lại thì thay danh sách cũ.</p></div>
{"".join(lg_pdf(so) for so in DE)}
</body></html>"""
PDF = THU / "Loi_giai_luyen_de_buoi_4.pdf"
with tempfile.TemporaryDirectory() as td:
    f = Path(td) / "loi-giai.html"
    f.write_text(PDF_HTML)
    subprocess.run(["timeout", "60", "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", f"file://{f}"], check=True, capture_output=True)
print("PDF:", PDF)
