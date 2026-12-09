"""Lời giải đề luyện buổi 10 (ôn tập 2), câu 2 và câu 3."""


def dem_chu_so_chan(n):
    """Câu 2: số chữ số chẵn của n (n >= 0)."""
    if n == 0:
        return 1
    dem = 0
    while n > 0:
        if n % 10 % 2 == 0:
            dem += 1
        n //= 10
    return dem


def xoa_chu_so_lon_nhat(n):
    """Câu 3: xóa đúng một chữ số bất kỳ của n (n >= 10) để được số lớn nhất."""
    s = str(n)
    lon_nhat = -1
    for i in range(len(s)):
        so_moi = int(s[:i] + s[i+1:])   # int() tự bỏ số 0 ở đầu: "019" -> 19
        if so_moi > lon_nhat:
            lon_nhat = so_moi
    return lon_nhat
