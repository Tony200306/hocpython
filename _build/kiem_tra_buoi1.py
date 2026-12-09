"""Chạy lại mọi đoạn code và biểu thức trên Slide_buoi_1.pptx, so với kết quả ghi trên slide.

Chạy: python3 kiem_tra_buoi1.py   (cần node để đọc make_buoi1.js --pairs)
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
D = json.loads(subprocess.check_output(["node", "make_buoi1.js", "--pairs"], cwd=HERE))
loi = []
for p in D["chuongTrinh"]:
    feed = iter(p.get("inputs", []))
    buf = io.StringIO()

    def go(prompt=""):  # màn hình thật: hiện lời nhắc rồi phần người dùng gõ
        v = next(feed)
        buf.write(f"{prompt}{v}\n")
        return v

    builtins.input = go
    with contextlib.redirect_stdout(buf):
        exec(p["code"], {})
    if buf.getvalue().rstrip("\n") != p["out"]:
        loi.append(f"{p['code']!r}\n  slide ghi {p['out']!r}, chạy ra {buf.getvalue().rstrip()!r}")
    for dong, thuc_te in zip([l for l in p["code"].split("\n") if l.startswith("print")], p["out"].split("\n")):
        m = re.search(r"#\s*(.+)$", dong)
        if m and m.group(1).strip() != thuc_te:
            loi.append(f"Chú thích sai: {dong!r} in ra {thuc_te!r}")
for bt, kq in D["bieuThuc"]:
    if str(eval(bt)) != kq:
        loi.append(f"{bt} = {eval(bt)!r}, slide ghi {kq!r}")
print("\n".join(loi) if loi else f"Slide buổi 1: {len(D['chuongTrinh'])} đoạn code và {len(D['bieuThuc'])} biểu thức đều đúng.")
sys.exit(1 if loi else 0)
