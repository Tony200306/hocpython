#!/usr/bin/env bash
# Build lại cả ba file từ content.js và chạy bảng test của đáp án.
# Lần đầu: npm install (đã gồm react-icons, react, react-dom, sharp cho icon của Slide_buoi_1) && uv venv .venv && uv pip install --python .venv/bin/python reportlab pymupdf python-pptx defusedxml lxml Pillow
set -euo pipefail
cd "$(dirname "$0")"
SKILLS=../../.claude/skills
NODE_PATH="$PWD/node_modules" node make_docx.js
(cd .. && zip -d Giao_trinh_va_bai_tap.docx '*/' >/dev/null 2>&1 || true)
.venv/bin/python make_pdf.py
.venv/bin/python make_khung.py
NODE_PATH="$PWD/node_modules" node make_pptx.js
NODE_PATH="$PWD/node_modules" node make_buoi1.js
.venv/bin/python "$SKILLS/docx/scripts/office/validate.py" ../Giao_trinh_va_bai_tap.docx | tail -1
.venv/bin/python "$SKILLS/pptx/scripts/office/validate.py" ../Slide_bai_giang.pptx | tail -1
.venv/bin/python "$SKILLS/pptx/scripts/office/validate.py" ../Slide_buoi_1.pptx | tail -1
python3 kiem_tra_slide.py
python3 kiem_tra_buoi1.py
(cd ../dap-an && python3 kiem_thu.py && rm -rf __pycache__)
