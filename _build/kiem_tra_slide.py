"""Chạy mọi đoạn code mẫu trên slide (content.js) và so với chú thích `# kết quả` ghi trên slide.

Slide có `screen: true` là màn hình chạy thử: so với output thật của dap-an/de_cuoi_khoa.py.
Chạy: python3 kiem_tra_slide.py   (cần node để đọc content.js)
"""
import builtins
import contextlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SLIDES = json.loads(subprocess.check_output(
    ["node", "-e", "process.stdout.write(JSON.stringify(require('./content.js').sessions.map(s => ({n: s.n, ...s.slide}))))"], cwd=HERE))
NHAP_THU = ["7", "5", "3"]  # dữ liệu gõ vào cho các đoạn có input()


def chay(code, inputs):
    feed = iter(inputs)
    builtins.input = lambda prompt="": next(feed)
    buf, g = io.StringIO(), {}
    with contextlib.redirect_stdout(buf):
        exec(code, g)
    return buf.getvalue(), g


loi = []
for sl in SLIDES:
    if sl.get("screen"):
        continue
    n, code = sl["n"], sl["code"]
    out, g = chay(code, NHAP_THU)
    lenh_print = [l for l in code.split("\n") if l.startswith("print")]
    dong_in = [o for o in out.split("\n") if o]
    for lenh, thuc_te in zip(lenh_print, dong_in):
        m = re.search(r"#\s*(.+)$", lenh)
        if m and m.group(1).strip() != thuc_te:
            loi.append(f"Buổi {n}: {lenh!r} in ra {thuc_te!r}")
    if "nhap_so" in g:  # hàm nhập an toàn: gõ sai, quá nhỏ, quá lớn rồi mới đúng
        feed = iter(["abc", "-1", "12", "5"])
        builtins.input = lambda prompt="": next(feed)
        with contextlib.redirect_stdout(io.StringIO()):
            if g["nhap_so"]("d = ", 0, 9) != 5:
                loi.append(f"Buổi {n}: nhap_so không trả về 5")

# Màn hình chạy thử trên slide phải khớp chương trình thật (input() không in phần người dùng gõ)
man_hinh_sl = next(sl for sl in SLIDES if sl.get("screen"))
man_hinh = man_hinh_sl["code"].split("\n")
go_vao = [l.split(": ")[1] for l in man_hinh if l.startswith(("Chọn", "Nhập"))]
that = subprocess.run([sys.executable, str(HERE.parent / "dap-an" / "de_cuoi_khoa.py")],
                      input="\n".join(go_vao + ["0"]) + "\n", capture_output=True, text=True).stdout
mong_doi = "".join(l.split(": ")[0] + ": " if l.startswith(("Chọn", "Nhập")) else l + "\n" for l in man_hinh)
if mong_doi not in that:
    loi.append(f"Buổi {man_hinh_sl['n']}: màn hình trên slide khác output thật của de_cuoi_khoa.py")

print("\n".join(loi) if loi else "Code trên slide chạy đúng như chú thích.")
sys.exit(1 if loi else 0)
