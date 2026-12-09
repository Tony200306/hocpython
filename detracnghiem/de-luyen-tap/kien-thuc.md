# Đề luyện tập trắc nghiệm Python: bảng kiến thức

Bộ 50 đề (`De_01.pdf` … `De_50.pdf`), mỗi đề 50 câu, 45 phút, 0,2 điểm/câu. Đáp án: `Dap_an.pdf`.
Cấu trúc bám theo đề mẫu trong `../anh/`: câu thứ k của mọi đề kiểm tra cùng kiến thức với câu k của đề mẫu, chỉ đổi dạng hỏi và số liệu. Đáp án các câu đọc code do Python chạy thật để tính.

Phân bố đáp án trên toàn bộ 2500 câu: A: 635, B: 645, C: 573, D: 647.

Độ khác nhau giữa các đề: có 301 dạng câu hỏi khác nhau (mỗi câu 3–6 mẫu, nhiều mẫu tự đổi dạng bên trong). Hai đề bất kỳ trùng dạng trung bình 9.9/50 câu, nhiều nhất 19/50 câu; ngay cả câu trùng dạng thì số liệu, tên biến hoặc tình huống cũng khác.

## Kiến thức xuất hiện

- [x] **Cú pháp, kiểu dữ liệu, nhập xuất, toán tử** (câu 1–6)
  - [x] Câu 1: Quy tắc đặt tên định danh, từ khóa
  - [x] Câu 2: Khối lệnh bằng thụt lề, dấu `:`, chú thích, `pass`, phân biệt hoa thường
  - [x] Câu 3: `input()` luôn trả về `str`, `int(input())`, `ValueError`
  - [x] Câu 4: `//`, `%` với số âm, `**` kết hợp phải, thứ tự ưu tiên
  - [x] Câu 5: So sánh nối chuỗi `a <= d <= b`, `and`/`or`, định luật De Morgan
  - [x] Câu 6: `format`, f-string `:.nf`, `round` kiểu ngân hàng, `sep`/`end`
- [x] **Cấu trúc điều khiển: range, for, while** (câu 7–10)
  - [x] Câu 7: `range(start, stop, step)` với bước âm/dương, `sum`, `len`
  - [x] Câu 8: `for` với `continue`/`break`, `print(end="")`
  - [x] Câu 9: Điều kiện vòng `while`, đếm số lần lặp
  - [x] Câu 10: Điền điều kiện/biểu thức trong vòng lặp (ước, bội, chẵn, max, tổng chữ số)
- [x] **Hàm, module, đệ quy** (câu 11–16)
  - [x] Câu 11: Tham số mặc định, gọi bằng tên tham số, thiếu đối số → `TypeError`
  - [x] Câu 12: `*args` (tuple), `**kwargs` (dict)
  - [x] Câu 13: `import`, `import ... as`, `from ... import`
  - [x] Câu 14: `__name__ == "__main__"`, `from module import ham`
  - [x] Câu 15: Điều kiện dừng của hàm đệ quy
  - [x] Câu 16: Công thức tổ hợp, chỉnh hợp qua hàm giai thừa
- [x] **Ép kiểu và chuỗi** (câu 17–21)
  - [x] Câu 17: Ép kiểu `int`/`float`/`str`/`bool`, phép chia `/`, `round`
  - [x] Câu 18: Cắt chuỗi: chỉ số âm, bước, chỉ số dương
  - [x] Câu 19: `find`, `rfind`, `count`, `index` (lỗi `ValueError`)
  - [x] Câu 20: `datetime.strptime`/`strftime`, mã định dạng `%Y %m %d %H %M`
  - [x] Câu 21: `split()`, `split(",")`, `join`
- [x] **List, tuple, dict** (câu 22–31)
  - [x] Câu 22: `remove` (xóa lần đầu), `del a[i]`, `pop(i)`
  - [x] Câu 23: `insert` (cả chỉ số âm), `append` danh sách, `append` trả về `None`
  - [x] Câu 24: Phương thức list: `pop`, `append`, `sort`, `reverse`, `remove`
  - [x] Câu 25: Tuple một phần tử `(5,)`, tuple rỗng, tuple bất biến
  - [x] Câu 26: `tuple.count`, `tuple.index`, `in`, `len`
  - [x] Câu 27: Ghép tuple bằng cắt lát và `+`
  - [x] Câu 28: `dict.get` có giá trị mặc định, so với `pop`, `setdefault`, `d[k]`
  - [x] Câu 29: Khóa trùng trong dict, gán và ghi đè khóa
  - [x] Câu 30: `items()`, duyệt khóa, `in`, kiểu dùng được làm khóa
  - [x] Câu 31: `pop` xóa và lấy giá trị, `del`, `update`
- [x] **Lớp và đối tượng** (câu 32–38)
  - [x] Câu 32: Phương thức đặc biệt `__init__`, `__str__`, `__len__`, `__eq__`, `__add__`
  - [x] Câu 33: Khởi tạo đối tượng và gọi phương thức
  - [x] Câu 34: `@classmethod` (cls), `self`
  - [x] Câu 35: `@staticmethod`, biến lớp đếm đối tượng qua `@classmethod`
  - [x] Câu 36: `__str__` và `__repr__`
  - [x] Câu 37: `@property` getter/setter, setter kiểm tra giá trị
  - [x] Câu 38: Bốn tính chất OOP: đóng gói, trừu tượng, đa hình, kế thừa
- [x] **Đọc chương trình tổng hợp** (câu 39–50)
  - [x] Câu 39: `for` + `if/elif` tích lũy
  - [x] Câu 40: `for ... else` với `continue`/`break`
  - [x] Câu 41: Tìm lỗi logic (`return` sai chỗ trong vòng lặp)
  - [x] Câu 42: Phạm vi biến cục bộ/toàn cục, tham số mặc định
  - [x] Câu 43: Truy vết hàm đệ quy
  - [x] Câu 44: Chuỗi phương thức `strip().lower().split()`, chỉ số
  - [x] Câu 45: Sao chép list (`a[:]`, `copy`, `list`), gán lát cắt làm đổi độ dài, `remove`
  - [x] Câu 46: `sorted` với `key=lambda` trên tuple, sắp xếp nhiều tiêu chí
  - [x] Câu 47: Duyệt `dict.items()`, `get` có mặc định
  - [x] Câu 48: Vòng lặp + `continue` cập nhật trạng thái
  - [x] Câu 49: Thuộc tính lớp và thuộc tính đối tượng
  - [x] Câu 50: Tham chiếu: hai đối tượng dùng chung một đối tượng

## Dạng câu hỏi theo từng câu

Số trong ngoặc là số đề có dạng đó.

| Câu | Nhóm | Kiến thức | Dạng câu hỏi (số đề) |
|---|---|---|---|
| 1 | Cú pháp, kiểu dữ liệu, nhập xuất, toán tử | Quy tắc đặt tên định danh, từ khóa | lệnh gán đúng cú pháp (10); gán đồng thời nhiều biến (10); gán chuỗi x = y = v (10); nhận biết từ khóa (10); chọn định danh hợp lệ (7); chọn định danh không hợp lệ (3) |
| 2 | Cú pháp, kiểu dữ liệu, nhập xuất, toán tử | Khối lệnh bằng thụt lề, dấu `:`, chú thích, `pass`, phân biệt hoa thường | nhận biết if đúng cú pháp (9); IndentationError (9); end trong print (8); biến được tạo khi gán (8); chú thích nhiều dòng (8); dấu : sau tiêu đề (3); kiểu bool (2); khối lệnh: thụt lề (2); phân biệt hoa thường (1) |
| 3 | Cú pháp, kiểu dữ liệu, nhập xuất, toán tử | `input()` luôn trả về `str`, `int(input())`, `ValueError` | map(int, input().split()) (13); nhân chuỗi nhập vào (13); type(input()) (12); cộng hai input (6); đọc số nguyên (4); int của chuỗi số thực (2) |
| 4 | Cú pháp, kiểu dữ liệu, nhập xuất, toán tử | `//`, `%` với số âm, `**` kết hợp phải, thứ tự ưu tiên | / luôn cho số thực (10); % và * cùng mức ưu tiên (10); divmod (10); dấu âm và lũy thừa (10); lũy thừa kết hợp phải (4); // với số âm (2); thứ tự ưu tiên (2); % với số âm (2) |
| 5 | Cú pháp, kiểu dữ liệu, nhập xuất, toán tử | So sánh nối chuỗi `a <= d <= b`, `and`/`or`, định luật De Morgan | ưu tiên and trước or (13); and/or trả về toán hạng (12); điều kiện năm nhuận (7); điều kiện số chẵn (6); nằm ngoài đoạn (5); nửa khoảng (3); khoảng không kể đầu mút (2); đoạn kể cả đầu mút (1); De Morgan (1) |
| 6 | Cú pháp, kiểu dữ liệu, nhập xuất, toán tử | `format`, f-string `:.nf`, `round` kiểu ngân hàng, `sep`/`end` | f-string :03d (13); định dạng kiểu % (12); nối chuỗi với str() (12); round kiểu ngân hàng (6); format .2f (5); sep và end (2) |
| 7 | Cấu trúc điều khiển: range, for, while | `range(start, stop, step)` với bước âm/dương, `sum`, `len` | chọn range tạo dãy cho trước (13); for với range có bước (12); range một tham số + chỉ số âm (12); list(range) bước dương (5); sum(range) (5); len(range) (3) |
| 8 | Cấu trúc điều khiển: range, for, while | `for` với `continue`/`break`, `print(end="")` | hai vòng for lồng nhau (13); for tìm kiếm + break + else (12); for duyệt chuỗi (12); for + continue (9); for + break (4) |
| 9 | Cấu trúc điều khiển: range, for, while | Điều kiện vòng `while`, đếm số lần lặp | while đếm chữ số (13); while True + break (12); nhận biết vòng lặp vô hạn (12); while: đếm số lần lặp (7); while: nhập lại khi nhỏ hơn (3); while: nhập lại khi ngoài đoạn (3) |
| 10 | Cấu trúc điều khiển: range, for, while | Điền điều kiện/biểu thức trong vòng lặp (ước, bội, chẵn, max, tổng chữ số) | tính giai thừa bằng vòng lặp (13); đếm nguyên âm (13); đảo ngược số (12); đếm bội của k (5); đếm số chẵn (3); tổng chữ số (2); đếm ước (1); tìm lớn nhất (1) |
| 11 | Hàm, module, đệ quy | Tham số mặc định, gọi bằng tên tham số, thiếu đối số → `TypeError` | đối số vị trí sau đối số tên (13); return nhiều giá trị (12); hàm không return trả về None (12); gọi bằng tên tham số (5); thiếu đối số bắt buộc (4); dùng giá trị mặc định (4) |
| 12 | Hàm, module, đệ quy | `*args` (tuple), `**kwargs` (dict) | gọi hàm với *danh sách (13); len(**kwargs) (13); *args tính tổng (12); *args rỗng (4); *args nhận tuple (3); *args một phần tử (3); **kwargs nhận dict (2) |
| 13 | Hàm, module, đệ quy | `import`, `import ... as`, `from ... import` | from math import pi (13); floor/ceil với số âm (12); random.randint gồm hai đầu (12); import math as m (9); from math import ... (3); import math (1) |
| 14 | Hàm, module, đệ quy | `__name__ == "__main__"`, `from module import ham` | import tìm tệp (13); import chạy mã một lần (13); module là tệp .py (12); from ... import (4); __name__ khi chạy trực tiếp (4); __name__ khi được import (4) |
| 15 | Hàm, module, đệ quy | Điều kiện dừng của hàm đệ quy | tổng chữ số (13); fibonacci (13); đảo chuỗi (12); tổng 1..n (4); giai thừa (4); đếm chữ số (2); lũy thừa 2^n (2) |
| 16 | Hàm, module, đệ quy | Công thức tổ hợp, chỉnh hợp qua hàm giai thừa | tổng đoạn qua tổng tiền tố (13); lồng lời gọi hàm max (13); BCNN qua UCLN (12); tổ hợp (dạng khác) (5); tổ hợp (5); chỉnh hợp (2) |
| 17 | Ép kiểu và chuỗi | Ép kiểu `int`/`float`/`str`/`bool`, phép chia `/`, `round` | ép kiểu int/float/str/bool (13); list()/tuple() từ chuỗi, range (13); nhận biết ValueError khi ép kiểu (12); ép kiểu bool/int/float/str (trường hợp đặc biệt) (12) |
| 18 | Ép kiểu và chuỗi | Cắt chuỗi: chỉ số âm, bước, chỉ số dương | chỉ số âm và dương (10); nhân và nối chuỗi (10); chuỗi bất biến (10); IndexError khi vượt chỉ số (10); cắt chỉ số dương (5); cắt có bước (4); cắt chỉ số âm (1) |
| 19 | Ép kiểu và chuỗi | `find`, `rfind`, `count`, `index` (lỗi `ValueError`) | endswith/isdigit/startswith (12); replace có số lần (12); phương thức lower() (9); count (3); rfind (3); find (3); find không thấy (2); phương thức capitalize() (2); index không thấy (2); phương thức upper() (1); phương thức title() (1) |
| 20 | Ép kiểu và chuỗi | `datetime.strptime`/`strftime`, mã định dạng `%Y %m %d %H %M` | date + timedelta (13); mã %M và %m (12); hiệu hai ngày .days (12); strptime (7); strftime (6) |
| 21 | Ép kiểu và chuỗi | `split()`, `split(",")`, `join` | join trên chuỗi (13); split rồi lấy phần tử (13); đảo thứ tự từ (12); split(',') (5); split rồi in (4); join (2); split() theo khoảng trắng (1) |
| 22 | List, tuple, dict | `remove` (xóa lần đầu), `del a[i]`, `pop(i)` | clear trên list dùng chung (13); del lát cắt (13); index và count (12); remove xóa lần đầu (6); del theo chỉ số (5); pop(i) rồi in (1) |
| 23 | List, tuple, dict | `insert` (cả chỉ số âm), `append` danh sách, `append` trả về `None` | nhân list với số (13); extend với chuỗi (12); toán tử + không sửa list gốc (12); append trả về None (4); insert chỉ số âm (4); insert (3); append danh sách (2) |
| 24 | List, tuple, dict | Phương thức list: `pop`, `append`, `sort`, `reverse`, `remove` | kiểm tra phần tử (10); đếm số lần xuất hiện (10); lấy phần tử cuối không xóa (10); sao chép list (10); pop() lấy và xóa cuối (6); remove theo giá trị (3); sort tại chỗ (1) |
| 25 | List, tuple, dict | Tuple một phần tử `(5,)`, tuple rỗng, tuple bất biến | nhân tuple (13); giải nén tuple (13); tuple làm khóa dict (12); tuple rỗng (4); tuple một phần tử (4); tuple không sửa được (2); kiểu của (v) (2) |
| 26 | List, tuple, dict | `tuple.count`, `tuple.index`, `in`, `len` | giải nén với * (13); max/min/sum trên tuple (12); tuple lồng nhau (12); toán tử in và len (5); tuple.count (4); tuple.index (4) |
| 27 | List, tuple, dict | Ghép tuple bằng cắt lát và `+` | thay một phần tử (13); thêm phần tử cuối (13); ghép tuple bằng cắt lát (12); bỏ một phần tử (12) |
| 28 | List, tuple, dict | `dict.get` có giá trị mặc định, so với `pop`, `setdefault`, `d[k]` | setdefault (13); d[k] gây KeyError (13); get khi khóa có và không có (12); get có mặc định (6); in get/khóa thiếu (6) |
| 29 | List, tuple, dict | Khóa trùng trong dict, gán và ghi đè khóa | cập nhật và xóa khóa (13); dict(zip()) (13); đếm tần suất ký tự (12); gán khóa mới và ghi đè (6); khóa trùng trong dict (6) |
| 30 | List, tuple, dict | `items()`, duyệt khóa, `in`, kiểu dùng được làm khóa | values() (13); khóa không trùng (13); thứ tự duyệt (12); kiểm tra khóa (6); items(): cặp khóa, giá trị (4); duyệt for k in d (1); kiểu không làm khóa (1) |
| 31 | List, tuple, dict | `pop` xóa và lấy giá trị, `del`, `update` | hai tên cùng trỏ một dict (13); pop có giá trị mặc định (13); clear (12); pop xóa và lưu (7); del xóa khóa (5) |
| 32 | Lớp và đối tượng | Phương thức đặc biệt `__init__`, `__str__`, `__len__`, `__eq__`, `__add__` | __lt__ (13); __contains__ (12); __getitem__ (12); __init__ (3); __add__ (3); __str__ (3); __len__ (3); __eq__ (1) |
| 33 | Lớp và đối tượng | Khởi tạo đối tượng và gọi phương thức | tài khoản nạp/rút (13); hình chữ nhật (12); tham số mặc định trong __init__ (12); gọi phương thức hieu() (4); gọi phương thức tong() (4); gọi phương thức thuong() (3); gọi phương thức tich() (1); gọi phương thức du() (1) |
| 34 | Lớp và đối tượng | `@classmethod` (cls), `self` | gọi phương thức qua lớp truyền self (13); classmethod tạo đối tượng (12); thiếu self (12); tên quy ước cls (6); self nhận đối tượng (4); @classmethod nhận lớp (3) |
| 35 | Lớp và đối tượng | `@staticmethod`, biến lớp đếm đối tượng qua `@classmethod` | khi nào dùng staticmethod (17); gọi staticmethod qua lớp (16); gọi @staticmethod qua đối tượng (8); @classmethod đếm đối tượng (6); @staticmethod không có đối số ngầm định (3) |
| 36 | Lớp và đối tượng | `__str__` và `__repr__` | chỉ có __repr__ (17); f-string gọi __str__ (17); print ưu tiên __str__ (7); danh sách dùng __repr__ (5); in cả hai (4) |
| 37 | Lớp và đối tượng | `@property` getter/setter, setter kiểm tra giá trị | quy ước dấu _ (13); property chỉ đọc (12); property tính toán (12); gọi setter (7); setter kiểm tra giá trị (3); gọi getter (3) |
| 38 | Lớp và đối tượng | Bốn tính chất OOP: đóng gói, trừu tượng, đa hình, kế thừa | ghi đè phương thức (10); cú pháp kế thừa (10); isinstance với lớp cha (10); super().__init__ (10); trừu tượng hóa (5); đa hình (2); kế thừa (2); đóng gói (1) |
| 39 | Đọc chương trình tổng hợp | `for` + `if/elif` tích lũy | if/elif tích lũy (13); tính lương có tăng ca (13); phí giao hàng theo mức (12); đếm theo xếp loại (12) |
| 40 | Đọc chương trình tổng hợp | `for ... else` với `continue`/`break` | for-else tìm phần tử đầu tiên (13); for-else + continue/break (13); break trong vòng lặp lồng (12); while-else (12) |
| 41 | Đọc chương trình tổng hợp | Tìm lỗi logic (`return` sai chỗ trong vòng lặp) | kiểm tra tăng dần return sớm (10); tìm max khởi tạo bằng 0 (10); tổng chẵn thiếu n (10); tìm lỗi return trong vòng lặp (10); đếm chữ số sai với 0 (10) |
| 42 | Đọc chương trình tổng hợp | Phạm vi biến cục bộ/toàn cục, tham số mặc định | từ khóa global (10); truyền list và int vào hàm (10); biến cục bộ, tham số mặc định (10); tham số mặc định là list (10); UnboundLocalError (10) |
| 43 | Đọc chương trình tổng hợp | Truy vết hàm đệ quy | đệ quy lũy thừa (13); đếm số lần gọi đệ quy (13); đệ quy đảo chuỗi (12); f(n // 2) + 1 (4); tổng chữ số đệ quy (3); f(n - 1) + 2 * n (3); n - f(n - 1) (2) |
| 44 | Đọc chương trình tổng hợp | Chuỗi phương thức `strip().lower().split()`, chỉ số | tạo email từ họ tên (13); đếm chữ số, chữ hoa trong chuỗi (13); strip/lower/split + chỉ số (12); chuẩn hóa họ tên (12) |
| 45 | Đọc chương trình tổng hợp | Sao chép list (`a[:]`, `copy`, `list`), gán lát cắt làm đổi độ dài, `remove` | b = a rồi b = b + [...] (13); += sửa tại chỗ, + tạo list mới (13); sao chép nông list lồng (12); sao chép list + gán lát cắt (12) |
| 46 | Đọc chương trình tổng hợp | `sorted` với `key=lambda` trên tuple, sắp xếp nhiều tiêu chí | max/min có key (13); sorted + key lambda tuple (13); sắp xếp dict.items() theo giá trị (12); sorted theo độ dài rồi chữ cái (12) |
| 47 | Đọc chương trình tổng hợp | Duyệt `dict.items()`, `get` có mặc định | gộp hai từ điển (13); nhóm bằng setdefault (13); duyệt dict + get mặc định (12); tìm khóa có giá trị lớn nhất (12) |
| 48 | Đọc chương trình tổng hợp | Vòng lặp + `continue` cập nhật trạng thái | sạc pin theo ngưỡng (13); rút tiền ATM với break (13); thang máy theo chuyến (12); vòng lặp + continue cập nhật trạng thái (12) |
| 49 | Đọc chương trình tổng hợp | Thuộc tính lớp và thuộc tính đối tượng | thuộc tính lớp kiểu list dùng chung (13); xóa thuộc tính đối tượng lộ thuộc tính lớp (12); che thuộc tính lớp bằng thuộc tính đối tượng (12); thuộc tính lớp và thuộc tính đối tượng: đối tượng trước (8); thuộc tính lớp và thuộc tính đối tượng: lớp trước (5) |
| 50 | Đọc chương trình tổng hợp | Tham chiếu: hai đối tượng dùng chung một đối tượng | sao chép giá trị số, không dùng chung (13); truyền đối tượng vào hàm (12); hai đối tượng dùng chung một list (12); hai đèn dùng chung pin (7); hai đèn dùng pin riêng (6) |

## Kiến thức chưa có trong đề

Những phần thường gặp trong học phần nhưng đề mẫu không hỏi, nên bộ đề này cũng không hỏi:

- [ ] Xử lý ngoại lệ `try/except/finally`
- [ ] Đọc ghi tệp (`open`, `with`)
- [ ] Set và các phép toán tập hợp
- [ ] List comprehension, `map`, `filter`
- [ ] Kế thừa có `super()` và ghi đè phương thức (chỉ hỏi ở mức khái niệm, câu 38)
