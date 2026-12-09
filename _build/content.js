// Nguồn nội dung duy nhất cho giáo trình. make_docx.js, make_pdf.py và make_pptx.js đều đọc file này.
// Định dạng trong chuỗi: `code` = chữ đơn cách, **đậm** = chữ đậm.
// Khối (block): { p } đoạn văn · { h } tiêu đề nhỏ · { ol:[...] } danh sách số · { ul:[...] } gạch đầu dòng
//               { code } khối code · { table:{ header, rows, widths? } } bảng · { check:[...] } danh sách kiểm
// Cấu trúc khóa: buổi 1–8 học nội dung mới (buổi 8 có sản phẩm hoàn chỉnh), buổi 9–10 chỉ ôn tập.
// slide: { points, code, focus, why, screen?, codeTitle?, note? }
//   screen: code là màn hình chạy thử (không phải code để gõ) · codeTitle/note: thay tiêu đề/ghi chú mặc định của slide code

const S = (n) => "★".repeat(n);

const sessions = [
  {
    n: 1,
    title: "Làm quen Python, biến, toán tử và tách chữ số",
    goal: "Học sinh tự chạy được chương trình, dùng `print`, `input`, biến, hiểu vì sao phải `int(input())` và dùng `//`, `%` để tách từng chữ số.",
    blocks: [
      { p: "**Khởi động (0–15'):** cài Python + VS Code (hoặc Thonny), gõ và chạy `print(\"Xin chào\")`." },
      { p: "**Lý thuyết (15–50'):** biến và phép gán; kiểu `int`, `float`, `str`; `input()` luôn trả về chuỗi, ép kiểu bằng `int()`; f-string `f\"Tổng: {a + b}\"`; toán tử `+ - * / // % **`; so sánh trả về `True`/`False`, so sánh liền `0 <= d <= 9`. Trọng tâm: `n % 10` lấy chữ số cuối, `n // 10` bỏ chữ số cuối, `n // 10 % 10` lấy chữ số hàng chục. Giáo viên làm tay trên bảng với n = 4725." },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(1)} Nhập tên, in \`Xin chào, <tên>!\`.`,
        `${S(1)} Nhập hai số nguyên a, b; in tổng, hiệu, tích. Ví dụ: a = 7, b = 3 → \`Tổng: 10\`, \`Hiệu: 4\`, \`Tích: 21\`.`,
        `${S(1)} **[→ Đề]** Đoán kết quả trên giấy rồi mới chạy: \`print("5" + "3")\`, \`print(5 + 3)\`, \`print("5" * 3)\`, \`print(int("5") + 3)\`. Rút ra: số và chuỗi khác nhau thế nào.`,
        `${S(1)} Tính tay rồi kiểm tra bằng máy: \`17 // 5\`, \`17 % 5\`, \`2 ** 10\`, \`4725 % 10\`, \`4725 // 10\`, \`4725 // 100 % 10\`.`,
        `${S(2)} Nhập số giây, đổi ra giờ, phút, giây. Ví dụ: 3725 → \`1 giờ 2 phút 5 giây\`.`,
        `${S(2)} **[→ Đề]** Nhập số có đúng 3 chữ số, in chữ số hàng trăm, chục, đơn vị. Ví dụ: 472 → \`4 7 2\`.`,
        `${S(2)} **[→ Đề]** Nhập số có 4 chữ số, in tổng các chữ số. Ví dụ: 2026 → \`10\`.`,
        `${S(3)} **[→ Đề]** Nhập số n có 4 chữ số và chữ số d; in số lần d xuất hiện trong n mà **không dùng \`if\`**. Gợi ý: \`True\` được tính là 1 khi cộng.`,
      ] },
      { h: "Bài về nhà" },
      { ul: [
        "Nhập chiều dài, chiều rộng hình chữ nhật; in chu vi và diện tích.",
        "Đảo ngược số có 3 chữ số bằng phép toán. Ví dụ: 472 → `274`. Thử với 120: kết quả là `21`, vì sao số 0 biến mất?",
      ] },
      { p: "**Lỗi thường gặp:** quên `int()` nên `\"5\" + \"3\"` ra `53`; nhầm `/` (ra số thực) với `//`; viết `n % 10 // 10` thay vì `n // 10 % 10`." },
    ],
    slide: {
      points: ["`input()` trả về chuỗi, cần `int()`", "`n % 10` lấy chữ số cuối", "`n // 10` bỏ chữ số cuối"],
      code: `a = int(input("a = "))
print(a + 1)
print("5" + "3")      # 53
print(int("5") + 3)   # 8

n = 4725
print(n % 10)         # 5
print(n // 10)        # 472
print(n // 10 % 10)   # 2`,
      focus: "Bài 3: đoán \"5\" + \"3\" và int(\"5\") + 3; bài 6–7: tách chữ số bằng % và //.",
      why: "Đề yêu cầu nhập n, d từ bàn phím và đi qua từng chữ số của n: cần ép kiểu, % và //.",
    },
  },
  {
    n: 2,
    title: "Rẽ nhánh if / elif / else",
    goal: "Học sinh viết được chương trình chọn hướng xử lý theo điều kiện và kiểm tra dữ liệu nhập đúng yêu cầu của đề.",
    blocks: [
      { p: "**Khởi động (0–15'):** chữa bài về nhà; đoán `True`/`False` của 5 biểu thức so sánh giáo viên viết lên bảng." },
      { p: "**Lý thuyết (15–50'):** `if`, `if–else`, `if–elif–else`; thụt lề 4 dấu cách; điều kiện ghép với `and`/`or`/`not`; `if` lồng nhau; thứ tự các nhánh `elif` quyết định kết quả." },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(1)} Nhập số nguyên, in \`Chẵn\` hoặc \`Lẻ\`.`,
        `${S(1)} Nhập 3 số, in số lớn nhất (không dùng \`max\`).`,
        `${S(1)} Nhập điểm, xếp loại: >= 8 Giỏi, >= 6.5 Khá, >= 5 Trung bình, còn lại Yếu.`,
        `${S(2)} **[→ Đề]** Nhập d; in \`Hợp lệ\` nếu \`0 <= d <= 9\`, ngược lại in \`d phải là một chữ số từ 0 đến 9\`.`,
        `${S(2)} **[→ Đề]** Nhập n; nếu n < 0 in \`n phải >= 0\`; nếu 0 <= n < 10 in \`n quá nhỏ cho chức năng 2\`; còn lại in \`OK\`.`,
        `${S(2)} **[→ Đề]** Menu một lần (chưa lặp): in \`1. Chào\`, \`2. Bình phương\`, \`0. Thoát\`; nhập lựa chọn rồi xử lý; nhập sai in \`Lựa chọn không hợp lệ\`.`,
        `${S(3)} **[→ Đề]** Nhập số có 3 chữ số và d; in d xuất hiện ở những hàng nào (trăm, chục, đơn vị) hoặc \`Không xuất hiện\`.`,
        `${S(3)} Nhập năm, kiểm tra năm nhuận (chia hết cho 400, hoặc chia hết cho 4 nhưng không chia hết cho 100).`,
      ] },
      { h: "Bài về nhà" },
      { ul: [
        "Giải phương trình ax + b = 0, xét đủ các trường hợp a = 0.",
        "Nhập 3 cạnh, kiểm tra có tạo thành tam giác không.",
      ] },
      { p: "**Lỗi thường gặp:** viết `=` thay vì `==`; thụt lề lệch; xếp `elif diem >= 5` trước `elif diem >= 8` nên mọi điểm cao đều ra Trung bình." },
    ],
    slide: {
      points: ["Thụt lề 4 dấu cách", "Thứ tự `elif` quyết định kết quả", "`0 <= d <= 9` kiểm tra chữ số"],
      code: `d = int(input("d = "))
if 0 <= d <= 9:
    print("Hợp lệ")
else:
    print("d phải từ 0 đến 9")`,
      focus: "Bài 6: menu một lần với 1. Chào, 2. Bình phương, 0. Thoát.",
      why: "Menu của đề là một chuỗi if/elif chọn chức năng theo lựa chọn.",
    },
  },
  {
    n: 3,
    title: "Vòng lặp while — bản nháp Hàm 1",
    goal: "Học sinh duyệt được mọi chữ số của một số bất kỳ bằng `while` và tự viết được chương trình đếm chữ số d (chưa đóng gói thành hàm).",
    blocks: [
      { p: "**Khởi động (0–15'):** chữa bài về nhà; hỏi: muốn tính tổng chữ số của số có 10 chữ số thì viết bao nhiêu dòng `% 10`? Từ đó dẫn sang vòng lặp." },
      { p: "**Lý thuyết (15–50'):** cú pháp `while`; biến đếm và biến tích lũy; vòng lặp vô hạn và cách dừng bằng Ctrl+C; mẫu duyệt chữ số:" },
      { code: `while n > 0:
    cs = n % 10     # lấy chữ số cuối
    # ... xử lý cs ...
    n //= 10        # bỏ chữ số cuối` },
      { p: "Giáo viên truy vết mẫu trên bảng với n = 4725." },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(1)} Nhập n, in các số từ 1 đến n.`,
        `${S(1)} Nhập n, tính tổng 1 + 2 + … + n.`,
        `${S(1)} **[→ Đề]** Truy vết bằng tay đoạn code đếm chữ số 3 trong n = 3083, điền vào bảng dưới đây, rồi chạy máy để đối chiếu.`,
        `${S(1)} **[→ Đề]** Đếm số chữ số của n bất kỳ. Ví dụ: 2026 → \`4\`. Thử n = 0: chương trình in \`0\`, sai. Sửa lại cho đúng.`,
        `${S(2)} **[→ Đề]** Tính tổng các chữ số của n bất kỳ. Ví dụ: 98765 → \`35\`.`,
        `${S(2)} **[→ Đề, bản nháp Hàm 1]** Nhập n >= 0 và d; in số lần d xuất hiện trong n. Phải đúng với cả 4 bộ test: (12131, 1) → \`3\`; (1000, 0) → \`3\`; (5, 3) → \`0\`; (0, 0) → \`1\`.`,
        `${S(2)} Đảo ngược số bất kỳ. Ví dụ: 1234 → \`4321\`; 1200 → \`21\`.`,
        `${S(3)} **[→ Đề]** Nhập d; nếu d không nằm trong 0..9 thì bắt nhập lại cho đến khi đúng (dùng \`while\`).`,
        `${S(3)} Tìm chữ số lớn nhất của n. Ví dụ: 30817 → \`8\`.`,
      ] },
      { p: "Bảng truy vết cho bài 3 (học sinh tự điền):" },
      { table: { header: ["Lần lặp", "n đầu vòng", "cs = n % 10", "cs == 3?", "dem", "n sau `n //= 10`"],
                 rows: [["1", "", "", "", "", ""], ["2", "", "", "", "", ""], ["3", "", "", "", "", ""], ["4", "", "", "", "", ""]] } },
      { h: "Bài về nhà" },
      { ul: [
        "Đếm số chữ số chẵn và số chữ số lẻ của n.",
        "Kiểm tra n có phải số đối xứng không (ví dụ 12321) bằng cách so n với số đảo ngược của nó.",
      ] },
      { p: "**Lỗi thường gặp:** quên `n //= 10` nên lặp vô hạn; dùng n sau vòng lặp trong khi n đã thành 0 (phải lưu bản sao trước); quên trường hợp n = 0." },
    ],
    slide: {
      points: ["Lặp đến khi n về 0", "Mỗi vòng: lấy `n % 10`, rồi `n //= 10`", "n = 0 phải xử lý riêng"],
      code: `n, d = 3083, 3
dem = 0
while n > 0:
    if n % 10 == d:
        dem += 1
    n //= 10
print(dem)   # 2`,
      focus: "Bài 6: bản nháp Hàm 1, phải đúng cả 4 bộ test, kể cả (0, 0) → 1.",
      why: "Đây chính là thân của Hàm 1; buổi 5 chỉ việc đóng gói nó thành hàm.",
    },
  },
  {
    n: 4,
    title: "Chuỗi, vòng lặp for và xóa chữ số",
    goal: "Học sinh xử lý số dưới dạng chuỗi, duyệt chuỗi bằng `for`, xóa một ký tự bằng cắt chuỗi và hiểu vì sao `int(\"05\")` bằng 5.",
    blocks: [
      { p: "**Khởi động (0–15'):** chữa bài 6 của buổi 3, nhấn lại trường hợp n = 0." },
      { p: "**Lý thuyết (15–50'):** chuỗi là dãy ký tự; `len(s)`; chỉ số `s[i]` và `s[-1]`; cắt chuỗi `s[a:b]`, `s[:i]`, `s[i:]`, `s[::-1]`; toán tử `in`; `s.count(x)`; chuỗi không sửa được; chuyển đổi `str(n)` và `int(s)`. Vòng lặp `for ch in s`; `range(n)`, `range(a, b)`, `range(a, b, buoc)`; `for i in range(len(s))` khi cần biết vị trí." },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(1)} Cho \`s = "PYTHON"\`. Đoán rồi in: \`s[0]\`, \`s[-1]\`, \`s[1:4]\`, \`s[:3]\`, \`s[3:]\`, \`s[::-1]\`.`,
        `${S(1)} **[→ Đề]** Đếm số chữ số của n bằng \`len(str(n))\`. So với bài 4 buổi 3: lần này n = 0 có đúng ngay không?`,
        `${S(1)} In các số chẵn từ 0 đến 20 bằng \`range\` có bước 2.`,
        `${S(1)} **[→ Đề]** Duyệt \`"4725"\`, in từng chữ số kèm vị trí: \`vị trí 0: 4\`, \`vị trí 1: 7\`, …`,
        `${S(2)} **[→ Đề]** Đếm số lần d xuất hiện bằng \`str(n).count(str(d))\`. Chạy lại 4 bộ test của buổi 3. Vì sao phải viết \`str(d)\` mà không phải \`d\`?`,
        `${S(2)} **[→ Đề, ý then chốt]** Đoán rồi kiểm tra: \`int("0052")\`, \`int("00")\`, \`int("100"[1:])\`, \`str(int("007"))\`. Viết một câu kết luận về số 0 ở đầu.`,
        `${S(2)} **[→ Đề]** Cho \`s = "4725"\`, in \`s[:1] + s[2:]\` (kết quả \`425\`). Viết biểu thức xóa ký tự tại vị trí i bất kỳ, với i nhập từ bàn phím.`,
        `${S(2)} **[→ Đề]** In mọi vị trí d xuất hiện trong n. Ví dụ: n = 12131, d = 1 → \`0 2 4\`.`,
        `${S(3)} **[→ Đề]** In tất cả các số thu được khi lần lượt xóa từng chữ số của n. Ví dụ: 4725 → \`725 425 475 472\`.`,
      ] },
      { h: "Bài về nhà" },
      { ul: [
        "Đảo ngược số n bằng chuỗi, in kết quả dạng số (1200 → 21).",
        "Nhập một câu, đếm số nguyên âm a, e, i, o, u trong câu bằng `for`.",
      ] },
      { p: "**Lỗi thường gặp:** `IndexError` khi i >= `len(s)`; quên `str(d)` nên `count` báo `TypeError`; `range(1, n)` thiếu số n; so sánh `s[i] == d` khi d là số nguyên (luôn `False`, phải so với `str(d)`)." },
    ],
    slide: {
      points: ["`s[:i] + s[i+1:]` xóa ký tự thứ i", "`int(\"05\")` bằng 5: số 0 đầu tự mất", "`for i in range(len(s))` khi cần vị trí"],
      code: `s = "4725"
print(s[:1] + s[2:])        # 425
print(int("0052"))          # 52
print(int("100"[1:]))       # 0

for i in range(len(s)):
    print(i, s[i])`,
      focus: "Bài 9: xóa lần lượt từng chữ số, 4725 → 725 425 475 472.",
      why: "int() xử lý số 0 ở đầu; vòng for thử xóa từng vị trí là khung của Hàm 2.",
    },
  },
  {
    n: 5,
    title: "Hàm — viết Hàm 1",
    goal: "Học sinh viết và gọi được hàm, phân biệt `print` với `return` và hoàn thành Hàm 1 `dem_chu_so(n, d)` qua đủ bảng test.",
    blocks: [
      { p: "**Khởi động (0–15'):** cho một đoạn code đếm chữ số bị chép lặp 3 lần cho 3 số khác nhau; hỏi cách viết gọn hơn, dẫn sang hàm." },
      { p: "**Lý thuyết (15–50'):** `def ten_ham(tham_so):`; gọi hàm; `return` trả giá trị và kết thúc hàm ngay; hàm không có `return` trả về `None`; biến cục bộ; docstring; kiểm thử hàm bằng `print(ham(...))` và `assert`." },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(1)} Viết hàm \`binh_phuong(x)\` trả về x * x; gọi với 3 giá trị khác nhau.`,
        { t: `${S(1)} **[→ Đề]** Đoán kết quả rồi chạy:`, code: `def f():
    print(5)
x = f()
print(x)` },
        `${S(1)} Viết hàm \`la_chu_so(d)\` trả về \`True\` nếu 0 <= d <= 9.`,
        `${S(2)} Viết hàm \`tong_chu_so(n)\` (dùng lại bài 5 buổi 3).`,
        `${S(2)} **[→ Đề, HÀM 1]** Viết \`dem_chu_so(n, d)\` bằng \`while\` (từ bài 6 buổi 3). Phải qua đủ bảng test bên dưới.`,
        `${S(2)} **[→ Đề, HÀM 1]** Viết \`dem_chu_so_v2(n, d)\` bằng chuỗi. Chạy cùng bảng test.`,
        `${S(3)} **[→ Đề]** Dùng hai vòng \`for\` lồng nhau so sánh hai hàm trên với mọi n từ 0 đến 1000 và mọi d từ 0 đến 9; in ra bộ nào cho kết quả khác nhau.`,
        `${S(3)} **[→ Đề]** Viết \`xoa_tai_vi_tri(n, i)\` trả về số nguyên sau khi xóa chữ số ở vị trí i (dùng lại bài 7 buổi 4). Ví dụ: \`xoa_tai_vi_tri(4725, 1)\` → \`425\`.`,
      ] },
      { p: "Bảng test cho Hàm 1:" },
      { table: { header: ["n", "d", "Kết quả mong đợi", "Kiểm tra điều gì"],
                 rows: [["12131", "1", "3", "trường hợp thường"], ["1000", "0", "3", "chữ số 0 ở giữa và cuối"],
                        ["5", "3", "0", "d không xuất hiện"], ["0", "0", "1", "n = 0"],
                        ["0", "5", "0", "n = 0, d khác 0"], ["999999", "9", "6", "mọi chữ số đều là d"]] } },
      { h: "Bài về nhà" },
      { ul: [
        "Viết hàm `lon_nhat_3(a, b, c)`.",
        "Viết hàm `la_doi_xung(n)` trả về `True`/`False`.",
      ] },
      { p: "**Lỗi thường gặp:** dùng `print` trong hàm thay cho `return`; thụt `return dem` vào trong vòng lặp nên hàm dừng sau vòng đầu; định nghĩa hàm nhưng quên gọi." },
    ],
    slide: {
      points: ["`return` trả giá trị, `print` chỉ hiện ra màn hình", "Hàm không `return` thì trả về `None`", "Kiểm thử bằng bảng test trước khi ghép"],
      code: `def dem_chu_so(n, d):
    n = abs(n)
    if n == 0:
        return 1 if d == 0 else 0
    dem = 0
    while n > 0:
        if n % 10 == d:
            dem += 1
        n //= 10
    return dem

print(dem_chu_so(1231, 1))   # 2`,
      focus: "Bài 5–6: Hàm 1 theo hai cách (while và chuỗi), qua đủ 6 dòng bảng test.",
      why: "Hàm 1 của đề hoàn thành ở buổi này.",
    },
  },
  {
    n: 6,
    title: "Tìm giá trị lớn nhất và thuật toán Hàm 2",
    goal: "Học sinh dùng được mẫu tìm giá trị lớn nhất và viết `xoa_de_lon_nhat(n, d)` bằng cách thử xóa mọi vị trí có d, qua đủ bảng test có số 0 ở đầu.",
    blocks: [
      { p: "**Khởi động (0–15'):** cả lớp giải tay n = 9192, d = 9 trên bảng. Hỏi: xóa chữ 9 đầu tiên có luôn đúng không?" },
      { p: "**Lý thuyết (15–50'):** phân tích đề (đầu vào, đầu ra, trường hợp không có d); ý tưởng vét cạn: thử xóa mọi vị trí có d; mã giả trước khi code; `return` sớm một thông báo khi d không có trong n; mẫu tìm giá trị lớn nhất:" },
      { code: `lon_nhat = -1              # nhỏ hơn mọi kết quả có thể có
for ...:
    if gia_tri > lon_nhat:
        lon_nhat = gia_tri` },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(1)} Nhập 5 số, in số lớn nhất mà không dùng \`max()\`.`,
        `${S(1)} **[→ Đề]** Làm trên giấy: điền cột "Các số sau khi xóa" và "Lớn nhất" của bảng test bên dưới.`,
        `${S(2)} **[→ Đề]** Từ bài 9 buổi 4, in số lớn nhất trong các số thu được. Ví dụ: 4725 → \`725\`.`,
        `${S(2)} **[→ Đề]** Viết mã giả bằng tiếng Việt cho Hàm 2, tối đa 8 dòng.`,
        `${S(2)} **[→ Đề, HÀM 2]** Viết \`xoa_de_lon_nhat(n, d)\`; chạy toàn bộ bảng test.`,
        `${S(2)} **[→ Đề]** Thêm test biên: (10, 0) → \`1\`; (10, 1) → \`0\`; (1000, 0) → \`100\`; (99, 9) → \`9\`.`,
        `${S(3)} Cách tham lam: xóa d đầu tiên có chữ số ngay sau lớn hơn d, không có thì xóa d cuối cùng. Viết \`xoa_tham_lam(n, d)\`, so với vét cạn cho n từ 10 đến 5000.`,
        `${S(3)} Viết \`xoa_het(n, d)\` xóa mọi lần xuất hiện của d. Ví dụ: (12131, 1) → \`23\`.`,
      ] },
      { p: "Bảng test cho Hàm 2:" },
      { table: { header: ["n", "d", "Các số sau khi xóa", "Lớn nhất", "Kiểm tra điều gì"], widths: [11, 7, 30, 14, 38],
                 rows: [["1231", "1", "", "", "d ở đầu và cuối"], ["9192", "9", "", "", "xóa d đầu tiên là sai"],
                        ["3534", "3", "", "", "d ở đầu và giữa"], ["2552", "5", "", "", "hai lần xóa cho cùng kết quả"],
                        ["100", "1", "", "", "số 0 ở đầu kết quả"], ["123", "7", "", "", "d không xuất hiện"]] } },
      { h: "Bài về nhà" },
      { ul: ["Viết lại Hàm 2 từ đầu không nhìn vở; tự đặt thêm 3 bộ test, tính tay rồi chạy máy để đối chiếu."] },
      { p: "**Lỗi thường gặp:** chỉ xóa d đầu tiên (sai với 9192); `s.replace(c, \"\")` xóa mất mọi d; quên `int()` nên ra `\"00\"`; `return` nằm trong vòng `for`." },
    ],
    slide: {
      points: ["Thử xóa từng vị trí có d", "Đổi ra `int` rồi giữ số lớn nhất", "Không có d thì trả về thông báo"],
      code: `def xoa_de_lon_nhat(n, d):
    s, c = str(n), str(d)
    if c not in s:
        return f"Chữ số {d} không xuất hiện trong {n}"
    lon_nhat = -1
    for i in range(len(s)):
        if s[i] == c:
            so = int(s[:i] + s[i+1:])
            lon_nhat = max(lon_nhat, so)
    return lon_nhat

print(xoa_de_lon_nhat(9192, 9))   # 912`,
      focus: "9192, d = 9: xóa 9 đầu ra 192, xóa 9 sau ra 912 → đáp án 912.",
      why: "Hàm 2 của đề hoàn thành ở buổi này.",
    },
  },
  {
    n: 7,
    title: "Menu, try/except và hàm nhập an toàn",
    goal: "Học sinh viết được menu lặp đến khi chọn thoát và hàm nhập số không bao giờ làm chương trình dừng khi người dùng gõ sai.",
    blocks: [
      { p: "**Khởi động (0–15'):** chữa bài về nhà; chạy một chương trình có `int(input())` và cố ý gõ `abc` để cả lớp thấy lỗi `ValueError`." },
      { p: "**Lý thuyết (15–50'):** mẫu `while True` + `break`; cấu trúc menu; `.strip()`; so sánh lựa chọn dạng chuỗi `\"1\"` để không lỗi khi gõ chữ; `try / except ValueError`; `continue`; hàm có tham số mặc định `lon_nhat=None`." },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(1)} Bắt nhập mật khẩu đến khi đúng \`python123\` (dùng \`while True\` và \`break\`).`,
        `${S(1)} **[→ Đề]** Menu máy tính: \`1. Cộng\`, \`2. Trừ\`, \`0. Thoát\`; lặp đến khi chọn 0.`,
        `${S(2)} Nhập một số nguyên; nếu gõ sai in \`Không phải số nguyên\` thay vì báo lỗi (chỉ hỏi một lần).`,
        `${S(2)} **[→ Đề]** Viết hàm \`nhap_so_nguyen(loi_nhac)\` hỏi lại cho đến khi người dùng nhập đúng số nguyên.`,
        `${S(2)} **[→ Đề]** Mở rộng thành \`nhap_so(loi_nhac, nho_nhat, lon_nhat=None)\`: hỏi lại nếu ngoài khoảng. Thử với d (0 đến 9) và n (>= 10, không có cận trên).`,
        `${S(3)} **[→ Đề]** Dựng khung menu của đề cuối khóa, hai chức năng tạm in \`Đang phát triển\`; kiểm tra luồng: chọn 1, 2, gõ \`abc\`, gõ \`5\`, chọn 0.`,
      ] },
      { h: "Bài về nhà" },
      { ul: [
        "Menu đổi đơn vị: km sang m, kg sang g, giờ sang phút; dùng hàm `nhap_so` của bài 5.",
        "Ghép Hàm 1 và Hàm 2 vào khung menu của bài 6 (chuẩn bị cho buổi 8).",
      ] },
      { p: "**Lỗi thường gặp:** đọc lựa chọn menu bằng `int(input())` nên chương trình dừng khi gõ chữ; quên `break` nên không thoát được; kiểm tra khoảng trước khi ép kiểu thành công." },
    ],
    slide: {
      points: ["`while True` + `break` cho menu", "So lựa chọn với chuỗi `\"1\"`, không với số 1", "`try/except ValueError` khi ép kiểu"],
      code: `def nhap_so(loi_nhac, nho_nhat, lon_nhat=None):
    while True:
        try:
            x = int(input(loi_nhac))
        except ValueError:
            print("Hãy nhập số nguyên!")
            continue
        if x < nho_nhat:
            print("Quá nhỏ!")
        elif lon_nhat is not None and x > lon_nhat:
            print("Quá lớn!")
        else:
            return x`,
      focus: "Bài 6: dựng khung menu của đề, thử gõ abc và 5 mà chương trình không dừng.",
      why: "Menu của đề phải nhập lại khi n hoặc d sai, không được dừng chương trình.",
    },
  },
  {
    n: 8,
    title: "Ghép sản phẩm và kiểm thử",
    goal: "Mỗi học sinh có một file `de_cuoi_khoa.py` chạy đúng đủ 10 kịch bản kiểm thử. Đây là buổi cuối học nội dung mới.",
    blocks: [
      { p: "**Khởi động (0–15'):** chữa bài về nhà; cả lớp liệt kê lên bảng các phần của file: Hàm 1, Hàm 2, hàm nhập, `main()`." },
      { p: "**Lý thuyết (15–50'):** cấu trúc một file chương trình: các hàm ở trên, `main()` ở dưới, cuối file gọi `main()` (bản đáp án dùng `if __name__ == \"__main__\":`); hàm phải được định nghĩa trước khi chạy tới lời gọi; kiểm thử theo danh sách kịch bản; đọc thông báo lỗi (Traceback) để tìm dòng sai. Giáo viên ghép mẫu trên máy chiếu từ các hàm của buổi 5, 6, 7." },
      { h: "Bài trên lớp (60–110')" },
      { ol: [
        `${S(2)} **[→ Đề]** Ghép file \`de_cuoi_khoa.py\` gồm \`dem_chu_so\`, \`xoa_de_lon_nhat\`, \`nhap_so\`, \`main\`; cuối file gọi \`main()\`.`,
        `${S(2)} **[→ Đề]** Tự chạy 10 kịch bản dưới đây trên máy mình, sửa đến khi đạt hết.`,
        `${S(2)} **[→ Đề]** Kiểm thử chéo: đổi máy với bạn cùng bàn, chạy lại 10 kịch bản và đánh dấu từng kịch bản đạt.`,
        `${S(3)} Thêm chức năng \`3. Tổng các chữ số\` vào menu, dùng \`nhap_so\` và hàm \`tong_chu_so\` của buổi 5.`,
      ] },
      { p: "Danh sách 10 kịch bản kiểm thử:" },
      { check: [
        "Chọn 1, n = 12131, d = 1 → in 3 lần",
        "Chọn 1, n = 0, d = 0 → in 1 lần",
        "Chọn 1, nhập n = -5 → bị hỏi lại n",
        "Chọn 1, nhập d = 10 → bị hỏi lại d",
        "Chọn 2, n = 9192, d = 9 → 912",
        "Chọn 2, n = 100, d = 1 → 0",
        "Chọn 2, n = 123, d = 7 → thông báo d không xuất hiện",
        "Chọn 2, nhập n = 5 → bị hỏi lại n",
        "Gõ `abc` ở menu hoặc khi nhập số → báo lỗi, chương trình không dừng",
        "Chọn 0 → chương trình kết thúc",
      ] },
      { h: "Bài về nhà" },
      { ul: [
        "Ghi vào vở mọi lỗi đã gặp khi ghép file và cách sửa (dùng cho buổi ôn tập).",
        "Viết lại Hàm 1 và Hàm 2 từ đầu trong 20 phút, không nhìn vở.",
      ] },
      { p: "**Lỗi thường gặp:** quên gọi `main()` nên chạy file không thấy gì; gọi `main()` ở giữa file, trước khi định nghĩa hàm; thụt lề lẫn tab và dấu cách khi chép code từ nhiều file." },
    ],
    slide: {
      points: ["Ghép: Hàm 1, Hàm 2, `nhap_so`, `main`", "Gọi `main()` ở cuối file", "Kiểm thử chéo 10 kịch bản"],
      screen: true,
      code: `========= MENU =========
1. Đếm số lần xuất hiện của một chữ số
2. Xóa một chữ số để được số lớn nhất
0. Thoát
Chọn: 2
Nhập n (n >= 10): 9192
Nhập chữ số d (0-9): 9
Kết quả: 912`,
      focus: "Kiểm thử chéo: đổi máy, chạy đủ 10 kịch bản, đánh dấu từng dòng đạt.",
      why: "Sau buổi này mỗi học sinh đã có sản phẩm chạy đúng toàn bộ đề; buổi 9–10 chỉ ôn tập.",
    },
  },
  {
    n: 9,
    title: "Ôn tập 1: Hàm 1, Hàm 2 và các kỹ năng nền",
    goal: "Học sinh tự viết lại Hàm 1, Hàm 2 không nhìn vở và giải được các bài biến thể dùng cùng kỹ thuật.",
    blocks: [
      { p: "**Khởi động (0–15'):** 5 câu đoán kết quả không chạy máy, chấm chéo: `4725 // 10 % 10`; `int(\"0\" + \"45\")`; `\"12131\".count(\"1\")`; `\"4725\"[:1] + \"4725\"[2:]`; `\"9192\".find(\"9\")`." },
      { p: "**Ôn kiến thức (15–50'):** không có kiến thức mới. Giáo viên hệ thống lại trên bảng hai khung code dùng cho mọi bài về chữ số, rồi chữa các lỗi học sinh ghi lại ở bài về nhà buổi 8:" },
      { code: `while n > 0:                  # khung 1: duyệt từng chữ số bằng số học
    cs = n % 10
    ...                       # xử lý cs
    n //= 10

s = str(n)                    # khung 2: thử xóa từng vị trí bằng chuỗi
for i in range(len(s)):
    so = int(s[:i] + s[i+1:])
    ...                       # xử lý so` },
      { h: "Bài luyện trên lớp (60–110')" },
      { ol: [
        `${S(1)} **[→ Đề]** Viết lại \`dem_chu_so(n, d)\` không nhìn vở, chạy bảng test của buổi 5.`,
        `${S(1)} **[→ Đề]** Viết lại \`xoa_de_lon_nhat(n, d)\` không nhìn vở, chạy bảng test của buổi 6.`,
        `${S(1)} Viết \`tong_chu_so(n)\`. Ví dụ: 98765 → \`35\`; 0 → \`0\`.`,
        `${S(2)} Viết \`chu_so_lon_nhat(n)\`. Ví dụ: 30817 → \`8\`; 0 → \`0\`.`,
        { t: `${S(2)} **[→ Đề]** Đoạn code sau có 4 lỗi. Sửa để (9192, 9) → \`912\`, (123, 7) → thông báo:`, code: `def xoa_de_lon_nhat(n, d):
    s = str(n)
    lon_nhat = -1
    for i in range(len(s)):
        if s[i] == d:
            so = s[:i] + s[i+1:]
            if so > lon_nhat:
                lon_nhat = so
        return lon_nhat` },
        `${S(2)} Viết \`xoa_de_nho_nhat(n, d)\`: xóa đúng một lần xuất hiện của d để được số nhỏ nhất. Ví dụ: (1023, 1) → \`23\`; (9192, 9) → \`192\`.`,
        `${S(3)} Viết \`chu_so_nhieu_nhat(n)\` trả về chữ số xuất hiện nhiều lần nhất trong n (hòa thì lấy chữ số nhỏ hơn), dùng lại \`dem_chu_so\`. Ví dụ: 12131 → \`1\`; 9192 → \`9\`; 1122 → \`1\`.`,
      ] },
      { h: "Tự đánh giá (110–120')" },
      { ul: [
        "Tự viết Hàm 1 trong 10 phút, đúng cả trường hợp n = 0.",
        "Tự viết Hàm 2 trong 15 phút, đúng với 9192 và với 100.",
        "Giải thích được vì sao `int(\"05\")` bằng 5 và vì sao phải so ký tự với `str(d)`.",
      ] },
      { p: "**Bài về nhà:** làm nốt các bài chưa xong, mỗi bài chạy ít nhất 3 bộ test (có một trường hợp biên); chạy lại 10 kịch bản của buổi 8." },
    ],
    slide: {
      points: ["Khung 1: `% 10` và `//= 10` duyệt chữ số", "Khung 2: `s[:i] + s[i+1:]` thử xóa", "Tự đặt test biên trước khi code"],
      code: `n = 2026
tong, chan = 0, 0
while n > 0:
    cs = n % 10
    tong += cs
    if cs % 2 == 0:
        chan += 1
    n //= 10
print(tong, chan)        # 10 4

s = "4725"
print(s[:1] + s[2:])     # 425
print(int("0" + "45"))   # 45`,
      focus: "Bài 5: tìm và sửa 4 lỗi trong một bản Hàm 2 viết sai.",
      why: "Ôn đúng hai kỹ thuật mà Hàm 1 và Hàm 2 dựa vào.",
      note: "Dùng khi hệ thống lại hai khung code (15–50'): một vòng while tính được nhiều thứ cùng lúc.",
    },
  },
  {
    n: 10,
    title: "Ôn tập 2: luyện đề tổng hợp",
    goal: "Học sinh làm một đề luyện có cấu trúc giống đề cuối khóa, được chữa ngay trên lớp, rồi tự viết lại toàn bộ chương trình của đề từ file trống. Buổi này dùng khung thời gian riêng:",
    blocks: [
      { table: { header: ["Thời gian", "Hoạt động"], widths: [20, 80],
                 rows: [["0–10'", "Ôn nhanh cấu trúc file và 10 kịch bản kiểm thử của buổi 8"],
                        ["10–50'", "Làm đề luyện (bài 1)"], ["50–60'", "Nghỉ giải lao"],
                        ["60–85'", "Chữa đề luyện: học sinh lên bảng, cả lớp góp ý"],
                        ["85–115'", "Viết lại toàn bộ chương trình của đề từ file trống (bài 2)"],
                        ["115–120'", "Tổng kết khóa học"]] } },
      { p: "**Bài 1 — Đề luyện (40 phút, 10 điểm, được dùng máy).** Điểm chỉ để học sinh biết mình còn yếu phần nào, không phải bài thi:" },
      { ol: [
        { t: "(2 điểm) Không chạy máy, cho biết đoạn code sau in ra gì và giải thích:", code: `n = 3083
dem = 0
while n > 0:
    if n % 10 == 3:
        dem += 1
    n //= 10
print(dem, n)
print(int("0" + "45") + 1)` },
        "(3 điểm) Viết hàm `dem_chu_so_chan(n)` trả về số chữ số chẵn của n (n >= 0). Ví dụ: 2026 → 4; 0 → 1; 135 → 0.",
        "(3 điểm) Viết hàm `xoa_chu_so_lon_nhat(n)` (n >= 10): xóa đúng một chữ số bất kỳ của n để được số lớn nhất. Ví dụ: 4725 → 725; 2019 → 219; 1000 → 100.",
        "(2 điểm) Thêm chức năng `3. Đếm chữ số chẵn` vào menu của file `de_cuoi_khoa.py`, dùng hàm nhập an toàn và hàm của câu 2.",
      ] },
      { p: "Thang điểm gợi ý: câu 2 và 3 mỗi câu chấm 1 điểm cho ý tưởng đúng, 1 điểm cho code chạy đúng ví dụ, 1 điểm cho trường hợp biên (n = 0 ở câu 2; số 0 ở đầu ở câu 3, như 2019 hay 1000)." },
      { p: "**Bài 2 ★★ — Viết lại từ đầu:** mở file trống, viết lại `de_cuoi_khoa.py` không nhìn bài cũ trong 30 phút; chạy 10 kịch bản của buổi 8; kịch bản nào sai thì so với bài cũ để tìm chỗ khác." },
      { p: "**Tổng kết (115–120'):** nhắc lại lộ trình 10 buổi; học sinh tự đánh giá lại theo danh sách của buổi 9; bài tự luyện: làm lại đề luyện ở nhà không nhìn đáp án." },
    ],
    slide: {
      points: ["Đề luyện 40 phút, 4 câu, 10 điểm", "Chữa đề ngay trên lớp", "Viết lại toàn bộ đề từ file trống"],
      codeTitle: "chữa câu 1 đề luyện",
      code: `n = 3083
dem = 0
while n > 0:
    if n % 10 == 3:
        dem += 1
    n //= 10
print(dem, n)                  # 2 0
print(int("0" + "45") + 1)     # 46`,
      focus: "Câu 3: xóa một chữ số bất kỳ để được số lớn nhất, 2019 → 219.",
      why: "Luyện đúng dạng đề cuối khóa: đọc code, viết hàm về chữ số, mở rộng menu.",
      note: "Chỉ chiếu khi chữa đề (60–85'), sau khi đã thu bài: slide có sẵn đáp án câu 1.",
    },
  },
];

const dapAn = [
  { p: "Mọi kết quả và lời giải dưới đây đã được chạy bằng Python 3 qua `dap-an/kiem_thu.py`, kể cả menu (giả lập nhập đủ 10 kịch bản của buổi 8); cách tham lam đã được so với cách vét cạn trên mọi n từ 10 đến 19999 và trùng khớp." },
  { h: "Đáp án các bài đoán kết quả" },
  { table: { header: ["Buổi – bài", "Kết quả"], widths: [22, 78], rows: [
    ["1 – bài 3", "`53`, `8`, `555`, `8`"],
    ["1 – bài 4", "`3`, `2`, `1024`, `5`, `472`, `7`"],
    ["4 – bài 1", "`P`, `N`, `YTH`, `PYT`, `HON`, `NOHTYP`"],
    ["4 – bài 6", "`52`, `0`, `0`, `\"7\"`"],
    ["5 – bài 2", "in `5`, rồi in `None` (hàm không có `return`)"],
    ["9 – khởi động", "`2`, `45`, `3`, `\"425\"`, `0`"],
    ["10 – đề luyện câu 1", "`2 0` (hai chữ số 3; n đã về 0), rồi `46`"],
  ] } },
  { h: "Bảng truy vết buổi 3, bài 3 (n = 3083, đếm chữ số 3)" },
  { table: { header: ["Lần lặp", "n đầu vòng", "cs", "cs == 3?", "dem", "n sau `n //= 10`"], rows: [
    ["1", "3083", "3", "có", "1", "308"], ["2", "308", "8", "không", "1", "30"],
    ["3", "30", "0", "không", "1", "3"], ["4", "3", "3", "có", "2", "0"],
  ] } },
  { h: "Bảng test buổi 6" },
  { table: { header: ["n", "d", "Các số sau khi xóa", "Lớn nhất"], rows: [
    ["1231", "1", "231, 123", "231"], ["9192", "9", "192, 912", "912"], ["3534", "3", "534, 354", "534"],
    ["2552", "5", "252, 252", "252"], ["100", "1", "00 = 0", "0"], ["123", "7", "không có", "thông báo"],
  ] } },
  { h: "Buổi 9, bài 5: bốn lỗi" },
  { ul: [
    "`s[i] == d` so ký tự với số nên luôn `False`: phải so với `str(d)`.",
    "`so = s[:i] + s[i+1:]` vẫn là chuỗi: phải bọc `int(...)`.",
    "`return lon_nhat` thụt vào trong vòng `for` nên chỉ thử vị trí đầu: phải lùi ra ngang hàng với `for`.",
    "Thiếu trường hợp d không có trong n: thêm `if str(d) not in s: return \"...\"` trước vòng lặp.",
  ] },
  { h: "Code lời giải" },
  { p: "Toàn bộ lời giải nằm trong thư mục `dap-an/`: `de_cuoi_khoa.py` (Hàm 1, Hàm 2, menu), `on_tap.py` (các bài luyện buổi 9), `de_luyen.py` (câu 2 và 3 đề luyện buổi 10), `kiem_thu.py` (chạy mọi bảng test). Hai hàm chính:" },
  { code: `def dem_chu_so(n, d):
    n = abs(n)
    if n == 0:
        return 1 if d == 0 else 0
    dem = 0
    while n > 0:
        if n % 10 == d:
            dem += 1
        n //= 10
    return dem


def xoa_de_lon_nhat(n, d):
    s, c = str(n), str(d)
    if c not in s:
        return f"Chữ số {d} không xuất hiện trong {n}"
    lon_nhat = -1
    for i in range(len(s)):
        if s[i] == c:
            so_moi = int(s[:i] + s[i+1:])   # int() tự bỏ số 0 ở đầu
            if so_moi > lon_nhat:
                lon_nhat = so_moi
    return lon_nhat` },
];

module.exports = {
  title: "Giáo trình Python 10 buổi",
  subtitle: "Từ con số 0 đến bài “Đếm và xóa chữ số”",
  de: [
    "**Hàm 1:** đếm số lần xuất hiện của chữ số d trong biểu diễn thập phân của số nguyên n.",
    "**Hàm 2:** với n >= 10 và chữ số d, xóa đúng một lần xuất hiện của d sao cho số thu được lớn nhất; nếu d không xuất hiện trong n, trả về thông báo phù hợp. Các chữ số 0 ở đầu kết quả không làm đổi giá trị.",
    "**Menu:** (1) đếm chữ số, nhập n >= 0 và 0 <= d <= 9; (2) xóa chữ số, nhập n >= 10 và 0 <= d <= 9; (0) thoát.",
  ],
  roadmap: [
    ["1", "Làm quen, biến, ép kiểu, `%` và `//`", "Hiểu `\"5\"` khác `5`; tách từng chữ số"],
    ["2", "Rẽ nhánh `if/elif/else`", "Kiểm tra n, d; menu một lần"],
    ["3", "Vòng lặp `while`", "Bản nháp Hàm 1, trường hợp n = 0"],
    ["4", "Chuỗi, `for`, `range`", "`int(\"05\") == 5`; xóa từng chữ số"],
    ["5", "Hàm `def`/`return`", "Hàm 1 hoàn chỉnh, 2 cách"],
    ["6", "Mẫu tìm max, thuật toán Hàm 2", "Hàm 2 hoàn chỉnh + bảng test"],
    ["7", "Menu `while True`, `try/except`", "Hàm nhập an toàn, khung menu"],
    ["8", "Ghép sản phẩm, kiểm thử", "File hoàn chỉnh chạy đúng 10 kịch bản"],
    ["9", "Ôn tập 1: Hàm 1, Hàm 2, kỹ năng nền", "Viết lại hai hàm không nhìn vở"],
    ["10", "Ôn tập 2: luyện đề tổng hợp", "Làm và chữa đề luyện; viết lại cả đề"],
  ],
  // Buổi viết trực tiếp sản phẩm của đề, và buổi chỉ ôn tập (dùng để tô màu lộ trình trên slide)
  sanPham: [5, 6, 7, 8],
  onTap: [9, 10],
  timing: [
    ["0–15'", "Khởi động: chữa bài về nhà, làm bài khởi động", 15],
    ["15–50'", "Lý thuyết và demo (giáo viên gõ code, học sinh gõ theo)", 35],
    ["50–60'", "Nghỉ giải lao", 10],
    ["60–110'", "Thực hành các bài trên lớp", 50],
    ["110–120'", "Tổng kết, chốt lỗi thường gặp, giao bài về nhà", 10],
  ],
  legend: [
    "★ cơ bản: mọi học sinh phải làm xong trên lớp.",
    "★★ vận dụng: phần lớn học sinh làm được.",
    "★★★ thử thách: dành cho học sinh làm nhanh.",
    "**[→ Đề]**: bài nối thẳng tới đề cuối khóa; không được bỏ qua.",
    "Buổi 1–8 học nội dung mới; buổi 9–10 chỉ ôn tập, không dạy kiến thức mới.",
  ],
  sessions,
  dapAn,
};
