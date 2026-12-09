"""Chạy toàn bộ bảng test của giáo trình:  python3 kiem_thu.py"""

import builtins
import io
from contextlib import redirect_stdout

from de_luyen import dem_chu_so_chan, xoa_chu_so_lon_nhat
from on_tap import chu_so_lon_nhat, chu_so_nhieu_nhat, tong_chu_so, xoa_de_nho_nhat
from de_cuoi_khoa import (dem_chu_so, dem_chu_so_v2, main, xoa_de_lon_nhat,
                          xoa_tham_lam)

# Hàm 1 (buổi 5)
for n, d, mong_doi in [(12131, 1, 3), (1000, 0, 3), (5, 3, 0), (0, 0, 1), (0, 5, 0), (999999, 9, 6)]:
    assert dem_chu_so(n, d) == mong_doi, (n, d)
for n in range(0, 1001):
    for d in range(10):
        assert dem_chu_so(n, d) == dem_chu_so_v2(n, d), (n, d)

# Hàm 2 (buổi 6)
for n, d, mong_doi in [(1231, 1, 231), (9192, 9, 912), (3534, 3, 534), (2552, 5, 252), (100, 1, 0),
                       (10, 0, 1), (10, 1, 0), (1000, 0, 100), (99, 9, 9)]:
    assert xoa_de_lon_nhat(n, d) == mong_doi, (n, d)
assert isinstance(xoa_de_lon_nhat(123, 7), str)
for n in range(10, 20000):
    for d in range(10):
        assert xoa_de_lon_nhat(n, d) == xoa_tham_lam(n, d), (n, d)

# Ôn tập 1 (buổi 9)
assert tong_chu_so(98765) == 35 and tong_chu_so(0) == 0
assert chu_so_lon_nhat(30817) == 8 and chu_so_lon_nhat(0) == 0
assert xoa_de_nho_nhat(1023, 1) == 23 and xoa_de_nho_nhat(9192, 9) == 192
assert isinstance(xoa_de_nho_nhat(123, 7), str)
assert [chu_so_nhieu_nhat(x) for x in (12131, 9192, 1122)] == [1, 9, 1]
for n in range(0, 3000):  # so với cách tính bằng chuỗi
    s = str(n)
    assert tong_chu_so(n) == sum(int(c) for c in s) and chu_so_lon_nhat(n) == int(max(s)), n
    assert chu_so_nhieu_nhat(n) == min(range(10), key=lambda d: (-s.count(str(d)), d)), n

# Đề luyện (buổi 10)
assert [dem_chu_so_chan(x) for x in (2026, 0, 135)] == [4, 1, 0]
assert [xoa_chu_so_lon_nhat(x) for x in (4725, 2019, 1000)] == [725, 219, 100]
for n in range(10, 20000):  # so với vét cạn bằng xoa_de_lon_nhat trên từng chữ số có mặt
    assert xoa_chu_so_lon_nhat(n) == max(xoa_de_lon_nhat(n, int(c)) for c in set(str(n))), n

# Menu: giả lập đúng các kịch bản kiểm thử chéo của buổi 8
kich_ban = ["1", "12131", "1", "1", "0", "0", "1", "-5", "7", "10", "7",
            "2", "9192", "9", "2", "100", "1", "2", "123", "7", "2", "5", "4321", "3",
            "abc", "2", "x", "55", "5", "9", "0"]
nhap = iter(kich_ban)
builtins_input = builtins.input
builtins.input = lambda _="": next(nhap)
buf = io.StringIO()
try:
    with redirect_stdout(buf):
        main()
finally:
    builtins.input = builtins_input
out = buf.getvalue()
for mau in ["Chữ số 1 xuất hiện 3 lần trong 12131", "Chữ số 0 xuất hiện 1 lần trong 0",
            "Chữ số 7 xuất hiện 1 lần trong 7", "Kết quả: 912", "Kết quả: 0",
            "Kết quả: Chữ số 7 không xuất hiện trong 123", "Kết quả: 421",
            "Lựa chọn không hợp lệ!", "Vui lòng nhập số nguyên!", "Giá trị ngoài phạm vi", "Kết quả: 5", "Tạm biệt!"]:
    assert mau in out, mau

print("Tất cả bài test đều đạt.")
