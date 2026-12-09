"""Đo tốc độ cho slide "Python nhanh hay chậm?": cộng i % 7 với i chạy từ 0 đến 9 999 999 (N = 10 triệu) bằng 4 cách.

Chạy: .venv/bin/python do_toc_do.py   (cần gcc, node, numpy). Ghi kết quả vào toc_do.json; make_buoi1_web.py đọc file này.
Mỗi cách lấy lần nhanh nhất trong 5 lần, chỉ đo phần tính, không tính thời gian khởi động chương trình.
"""
import json
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

N = 10_000_000
DUNG = sum(i % 7 for i in range(N))


def python_thuan():
    tong = 0
    for i in range(N):
        tong += i % 7
    return tong


def numpy_():
    return int((np.arange(N, dtype=np.int64) % 7).sum())


def do(f, lan=5):
    best = None
    for _ in range(lan):
        t = time.perf_counter()
        kq = f()
        dt = time.perf_counter() - t
        assert kq == DUNG, (f, kq)
        best = dt if best is None else min(best, dt)
    return best


C_SRC = r"""
#include <stdio.h>
#include <time.h>
int main(void) {
    double best = 1e9; long long kq = 0;
    for (int lan = 0; lan < 5; lan++) {
        struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
        volatile long long n = %d; long long tong = 0;
        for (long long i = 0; i < n; i++) tong += i %% 7;
        clock_gettime(CLOCK_MONOTONIC, &b);
        double dt = (b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) / 1e9;
        if (dt < best) best = dt; kq = tong;
    }
    printf("%%lld %%.6f\n", kq, best);
}
""" % N
JS_SRC = f"""
let best = 1e9, kq = 0;
for (let lan = 0; lan < 5; lan++) {{
  const a = process.hrtime.bigint(); let tong = 0;
  for (let i = 0; i < {N}; i++) tong += i % 7;
  const dt = Number(process.hrtime.bigint() - a) / 1e9; if (dt < best) best = dt; kq = tong;
}}
console.log(kq, best.toFixed(6));
"""

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "t.c").write_text(C_SRC)
    subprocess.run(["gcc", "-O2", "-o", d / "t", d / "t.c"], check=True)
    kq, c_s = subprocess.check_output([d / "t"], text=True).split()
    assert int(kq) == DUNG
    (d / "t.js").write_text(JS_SRC)
    kq, js_s = subprocess.check_output(["node", d / "t.js"], text=True).split()
    assert int(kq) == DUNG

ket_qua = {
    "N": N, "tong": DUNG,
    "may": f"{next(l.split(': ')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name'))}, Python {platform.python_version()}, NumPy {np.__version__}, "
           f"gcc -O2, Node.js {subprocess.check_output(['node', '--version'], text=True).strip()}",
    "giay": {"C": float(c_s), "JavaScript": float(js_s), "NumPy": do(numpy_), "Python": do(python_thuan, 3)},
}
(Path(__file__).parent / "toc_do.json").write_text(json.dumps(ket_qua, ensure_ascii=False, indent=1))
print(json.dumps(ket_qua, ensure_ascii=False, indent=1))
