"""Lời giải đề cuối khóa: Hàm 1, Hàm 2 và menu."""


def dem_chu_so(n, d):
    """Hàm 1: đếm số lần chữ số d xuất hiện trong n."""
    n = abs(n)
    if n == 0:
        return 1 if d == 0 else 0
    dem = 0
    while n > 0:
        if n % 10 == d:
            dem += 1
        n //= 10
    return dem


def dem_chu_so_v2(n, d):
    """Hàm 1, cách dùng chuỗi."""
    return str(abs(n)).count(str(d))


def xoa_de_lon_nhat(n, d):
    """Hàm 2: xóa đúng một lần xuất hiện của d để được số lớn nhất."""
    s, c = str(n), str(d)
    if c not in s:
        return f"Chữ số {d} không xuất hiện trong {n}"
    lon_nhat = -1
    for i in range(len(s)):
        if s[i] == c:
            so_moi = int(s[:i] + s[i+1:])   # int() tự bỏ số 0 ở đầu
            if so_moi > lon_nhat:
                lon_nhat = so_moi
    return lon_nhat


def xoa_tham_lam(n, d):
    """Hàm 2, cách tham lam (buổi 6, bài 7)."""
    s, c = str(n), str(d)
    if c not in s:
        return f"Chữ số {d} không xuất hiện trong {n}"
    for i in range(len(s) - 1):
        if s[i] == c and s[i+1] > c:
            return int(s[:i] + s[i+1:])
    i = s.rfind(c)                         # vị trí xuất hiện cuối cùng
    return int(s[:i] + s[i+1:])


def nhap_so(loi_nhac, nho_nhat, lon_nhat=None):
    """Hỏi lại cho đến khi người dùng nhập số nguyên trong khoảng cho phép."""
    while True:
        try:
            x = int(input(loi_nhac))
        except ValueError:
            print("  -> Vui lòng nhập số nguyên!")
            continue
        if x < nho_nhat or (lon_nhat is not None and x > lon_nhat):
            print("  -> Giá trị ngoài phạm vi cho phép!")
            continue
        return x


def main():
    while True:
        print("\n========= MENU =========")
        print("1. Đếm số lần xuất hiện của một chữ số")
        print("2. Xóa một chữ số để được số lớn nhất")
        print("0. Thoát")
        chon = input("Chọn: ").strip()

        if chon == "1":
            n = nhap_so("Nhập n (n >= 0): ", 0)
            d = nhap_so("Nhập chữ số d (0-9): ", 0, 9)
            print(f"Chữ số {d} xuất hiện {dem_chu_so(n, d)} lần trong {n}")
        elif chon == "2":
            n = nhap_so("Nhập n (n >= 10): ", 10)
            d = nhap_so("Nhập chữ số d (0-9): ", 0, 9)
            print("Kết quả:", xoa_de_lon_nhat(n, d))
        elif chon == "0":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ!")


if __name__ == "__main__":
    main()
