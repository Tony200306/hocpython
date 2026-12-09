"""Lời giải các bài luyện buổi 9 (ôn tập 1)."""

from de_cuoi_khoa import dem_chu_so


def tong_chu_so(n):
    """Bài 3."""
    tong = 0
    while n > 0:
        tong += n % 10
        n //= 10
    return tong


def chu_so_lon_nhat(n):
    """Bài 4. n = 0 cho kết quả 0."""
    lon_nhat = n % 10
    while n > 0:
        if n % 10 > lon_nhat:
            lon_nhat = n % 10
        n //= 10
    return lon_nhat


def xoa_de_nho_nhat(n, d):
    """Bài 6: xóa đúng một lần xuất hiện của d để được số nhỏ nhất."""
    s, c = str(n), str(d)
    if c not in s:
        return f"Chữ số {d} không xuất hiện trong {n}"
    nho_nhat = None
    for i in range(len(s)):
        if s[i] == c:
            so_moi = int(s[:i] + s[i+1:])
            if nho_nhat is None or so_moi < nho_nhat:
                nho_nhat = so_moi
    return nho_nhat


def chu_so_nhieu_nhat(n):
    """Bài 7: chữ số xuất hiện nhiều nhất; hòa thì lấy chữ số nhỏ hơn."""
    tot_nhat = 0
    for d in range(1, 10):
        if dem_chu_so(n, d) > dem_chu_so(n, tot_nhat):   # dấu > nên khi hòa giữ chữ số nhỏ hơn
            tot_nhat = d
    return tot_nhat
