"""Phần dùng chung cho các bộ slide web (buổi 1, buổi 2, ...): tô màu code, khối HTML, CSS, khung trình chiếu web, icon."""
import builtins
import contextlib
import html
import io
import json
import re
from pathlib import Path

HERE = Path(__file__).parent


# ---------- HTML ----------
def esc(t):
    return html.escape(t, quote=False)


def md(t):
    """'**đậm**' -> <b>, '`code`' -> chữ đậm màu teal (trong một dòng không đổi được font)."""
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`([^`]+)`", r'<span class="hl">\1</span>', t)


def hl(line):
    """Tô màu một dòng code; dấu cách đổi thành &#160; chỉ trong phần chữ, không đụng vào thẻ span."""
    def t(x):
        return esc(x).replace(" ", "&#160;")
    out, last = [], 0
    for m in re.finditer(r'(#.*$)|(f?"[^"]*")|\b(print|input|int|float|str|type)\b|\b(True|False)\b|\b(if|elif|else|and|or|not|while|for|in|def|return|import|from|as|class|break)\b', line):
        out.append(t(line[last:m.start()]))
        cls = "c" if m.group(1) else "s" if m.group(2) else "f" if m.group(3) else "b" if m.group(4) else "k"
        out.append(f'<span class="{cls}">{t(m.group(0))}</span>')
        last = m.end()
    out.append(t(line[last:]))
    return "".join(out)


def code(src, cls=""):
    lines = "<br>".join(hl(l) for l in src.split("\n"))
    return (f'<div class="code {cls}"><div class="dots"><div class="dot r"></div><div class="dot y"></div><div class="dot g"></div></div>'
            f'<p class="src">{lines}</p></div>')


def screen(out, cls="", nhan="MÀN HÌNH"):
    return f'<div class="screen {cls}"><p class="lbl">{nhan}</p><p class="out">{"<br>".join(esc(l).replace(" ", "&#160;") for l in out.split(chr(10)))}</p></div>'


def ic(name, cls=""):
    return f'<div class="ic {cls}"><x-icon name="{name}"></x-icon></div>'


def num(n, cls=""):
    return f'<div class="num {cls}"><p class="numt">{n}</p></div>'


def digits(s, kinds, cls=""):
    return '<div class="digits">' + "".join(f'<div class="dg {k} {cls}"><p class="dgt">{c}</p></div>' for c, k in zip(s, kinds)) + "</div>"


ARROW = '<x-shape kind="arrow-right" class="arr"></x-shape>'


# ---------- CSS của slide (khung 1920 × 1080) ----------
CSS = """
body { font-family: 'Be Vietnam Pro', Arial, sans-serif; color: #3A4C53; }
section { box-sizing: border-box; padding: 128px 128px 160px; background: #F7F9F8; display: flex; flex-direction: column; gap: 48px; counter-increment: page; }
section.tight { gap: 36px; }
section.dark { background: #0B3C49; padding: 128px; }
h1 { font-size: 120px; font-weight: 800; line-height: 1.05; color: #F7F9F8; margin: 0; }
h2 { font-size: 64px; font-weight: 700; line-height: 1.1; color: #0B3C49; margin: 0; }
h3 { font-size: 44px; font-weight: 700; line-height: 1.15; color: #0B3C49; margin: 0; }
p { margin: 0; }
.h3s { font-size: 32px; }
.lead { font-size: 32px; line-height: 1.4; color: #3A4C53; }
.small { font-size: 24px; line-height: 1.35; color: #5E7075; }
.light, .lead.light { color: #F7F9F8; }
.soft { color: #BFD8D5; }
.light-h { color: #F7F9F8; }
.hl { color: #1F7A7A; font-weight: 700; }
.callout .hl, .dcard .hl, .hrow .light .hl { color: #FFC83D; }
.teal-t { color: #1F7A7A; } .coral-t { color: #C2410C; } .green-t { color: #1E7A46; } .dark-t { color: #0B3C49; } .yellow-t { color: #FFC83D; }

.row { display: flex; flex-direction: row; gap: 40px; }
.row.center { align-items: center; }
.col { display: flex; flex-direction: column; gap: 24px; }
.col.tight { gap: 8px; }
.grow { flex: 1; }
.w200 { width: 200px; } .w400 { width: 400px; } .w560 { width: 560px; } .w600 { width: 600px; } .w760 { width: 760px; }
.center-x { align-items: center; }
.gap24 { height: 24px; }

.card { box-sizing: border-box; background: #E5F0EE; border-radius: 24px; padding: 36px 40px; display: flex; flex-direction: column; gap: 20px; }
.card.white { background: #FDFEFD; box-shadow: 0 10px 30px rgba(11, 60, 73, 0.12); }
.card.bad { background: #FDFEFD; border: 4px solid #C2410C; gap: 12px; padding: 28px 32px; }
.card.good { background: #E5F0EE; border: 4px solid #1E7A46; gap: 12px; padding: 28px 32px; }
.callout { background: #0B3C49; border-radius: 24px; padding: 28px 40px; display: flex; flex-direction: row; gap: 32px; align-items: center; }
.hrow { display: flex; flex-direction: row; gap: 24px; align-items: center; }

.ic { width: 96px; height: 96px; border-radius: 48px; background: #1F7A7A; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.ic x-icon { width: 48px; height: 48px; color: #F7F9F8; }
.ic.s80 { width: 80px; height: 80px; border-radius: 40px; }
.ic.s80 x-icon { width: 40px; height: 40px; }
.ic.s64 { width: 64px; height: 64px; border-radius: 32px; }
.ic.s64 x-icon { width: 32px; height: 32px; }
.ic.s48 { width: 48px; height: 48px; border-radius: 24px; }
.ic.s48 x-icon { width: 26px; height: 26px; }
.ic.yellow { background: #FFC83D; }
.ic.yellow x-icon { color: #0B3C49; }
.ic.coral { background: #C2410C; }
.ic.green { background: #1E7A46; }
.num { width: 64px; height: 64px; border-radius: 32px; background: #1F7A7A; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.num.dark { background: #0B3C49; }
.numt { font-size: 32px; font-weight: 700; color: #F7F9F8; line-height: 1; }
.pill { font-size: 24px; font-weight: 700; color: #0B3C49; background: #FFC83D; padding: 6px 20px; border-radius: 24px; align-self: center; }

.code { box-sizing: border-box; background: #14242B; border-radius: 24px; padding: 28px 40px 36px; display: flex; flex-direction: column; gap: 20px; box-shadow: 0 12px 32px rgba(11, 60, 73, 0.18); }
.dots { display: flex; flex-direction: row; gap: 12px; }
.dot { width: 18px; height: 18px; border-radius: 9px; }
.dot.r { background: #E4572E; } .dot.y { background: #FFC83D; } .dot.g { background: #2D9A5F; }
.src { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.5; color: #E8F1EF; white-space: nowrap; }
.s { color: #FFC83D; } .f { color: #7FDCD0; } .c { color: #93A7AC; } .b { color: #FF9B7A; } .k { color: #F7A8C4; font-weight: 700; }
.screen { box-sizing: border-box; background: #E5F0EE; border-radius: 24px; padding: 28px 40px 32px; display: flex; flex-direction: column; gap: 10px; }
.lbl { font-size: 24px; font-weight: 700; color: #1F7A7A; letter-spacing: 3px; }
.out { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.5; color: #1C2B31; white-space: nowrap; }
.mono-m { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.45; color: #1C2B31; }
.mono-l { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; line-height: 1.4; color: #1C2B31; }
.mono-xl { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 44px; font-weight: 700; line-height: 1.3; color: #0B3C49; white-space: nowrap; }
.mono-xl.light { color: #F7F9F8; }
.arr { width: 72px; height: 36px; background: #8A9A9F; flex-shrink: 0; align-self: center; }

.cover { flex-direction: row; align-items: center; justify-content: space-between; }
.cover-text { gap: 32px; width: 1100px; }
.eyebrow { font-size: 24px; font-weight: 700; letter-spacing: 4px; color: #FFC83D; }
.cover-sub { font-size: 44px; color: #FFC83D; }
.cover-meta { font-size: 32px; color: #BFD8D5; }
.logo { width: 440px; height: 440px; border-radius: 220px; background: #FFC83D; display: flex; align-items: center; justify-content: center; }
.logo x-icon { width: 220px; height: 220px; color: #0B3C49; }
.contact { display: flex; flex-direction: column; gap: 20px; margin-top: 16px; }
.crow { display: flex; flex-direction: row; align-items: center; gap: 24px; }
.ctext { font-size: 32px; font-weight: 600; color: #F7F9F8; }
.avatar { width: 480px; height: 480px; border-radius: 240px; border: 12px solid #FFC83D; background: #FFFFFF; overflow: hidden; flex-shrink: 0; }
.avatar img { display: block; width: 100%; height: 100%; object-fit: cover; object-position: 50% 22%; }
.divider { flex-direction: row; align-items: center; gap: 72px; }
.bignum { width: 280px; height: 280px; border-radius: 140px; background: #FFC83D; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.bignumt { font-size: 120px; font-weight: 800; color: #0B3C49; line-height: 1; }
.dsub { font-size: 44px; color: #FFC83D; }

.foot { position: absolute; left: 128px; bottom: 64px; width: 1664px; display: flex; flex-direction: row; justify-content: space-between; }
.ft { font-size: 24px; color: #5E7075; }
.pg { font-size: 24px; color: #5E7075; }
.pg::after { content: counter(page); }

.goals { gap: 56px; width: 860px; }
.goal { display: flex; flex-direction: row; gap: 32px; align-items: center; }
.sched { width: 740px; gap: 36px; }
.sline { display: flex; flex-direction: row; gap: 20px; align-items: center; }
.sdot { width: 24px; height: 24px; border-radius: 12px; flex-shrink: 0; }
.sdot.teal { background: #1F7A7A; } .sdot.dark { background: #0B3C49; } .sdot.grey { background: #8A9A9F; } .sdot.yellow { background: #FFC83D; } .sdot.coral { background: #E4572E; }
.stime { font-size: 32px; font-weight: 700; color: #0B3C49; width: 130px; }
.sact { font-size: 32px; color: #3A4C53; }

.digits { display: flex; flex-direction: row; gap: 16px; }
.dg { box-sizing: border-box; width: 112px; height: 112px; border-radius: 16px; background: #E5F0EE; border: 3px solid #E5F0EE; display: flex; align-items: center; justify-content: center; }
.dgt { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #0B3C49; line-height: 1; }
.dg.big { width: 140px; height: 140px; }
.dg.mini { width: 80px; height: 80px; border-radius: 12px; }
.dg.mini .dgt { font-size: 44px; }
.dg.pick { background: #FFC83D; border-color: #FFC83D; }
.dg.off { background: #F7F9F8; border-color: #B8C7CB; }
.dg.off .dgt { color: #7A8A8F; }
.dg.keep { background: #1F7A7A; border-color: #1F7A7A; }
.dg.keep .dgt { color: #F7F9F8; }
.dg.drop { background: #FDFEFD; border: 3px dashed #C2410C; }
.dg.drop .dgt { color: #C2410C; }

.steps { align-items: center; gap: 32px; }
.step { display: flex; flex-direction: row; gap: 24px; align-items: center; flex: 1; }
.boxes { gap: 32px; }
.vbox { display: flex; flex-direction: column; gap: 16px; align-items: center; width: 240px; }
.vname { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; font-weight: 700; color: #0B3C49; }
.vval { box-sizing: border-box; width: 240px; height: 180px; border-radius: 24px; background: #E5F0EE; border: 5px solid #1F7A7A; display: flex; align-items: center; justify-content: center; }
.vvalt { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 44px; font-weight: 700; color: #1C2B31; }
.tname { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 120px; font-weight: 700; color: #1F7A7A; line-height: 1.1; }
.ans { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 120px; font-weight: 700; color: #C2410C; line-height: 1.1; }
.green-t.h3, h3.green-t { color: #1E7A46; } h3.coral-t { color: #C2410C; }

.grid4 { display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 32px; }
.tile { box-sizing: border-box; background: #E5F0EE; border-radius: 24px; padding: 28px 32px 32px; display: flex; flex-direction: column; gap: 12px; }
.tile.hot { background: #FFC83D; }
.tile.focus { background: #0B3C49; justify-content: center; }
.op { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #1F7A7A; line-height: 1.1; }
.tile.hot .op { color: #0B3C49; }
.tile.focus .op { color: #FFC83D; }
.opname { font-size: 32px; font-weight: 700; color: #0B3C49; }

.kids { gap: 40px; align-items: flex-start; }
.kid { display: flex; flex-direction: column; gap: 20px; align-items: center; }
.candy { width: 80px; height: 80px; border-radius: 40px; background: #FFC83D; }
.candy.coral { background: #E4572E; }
.du { font-size: 32px; font-weight: 700; color: #C2410C; height: 96px; }
.dubox { box-sizing: border-box; border: 4px dashed #C2410C; border-radius: 20px; padding: 16px 24px; display: flex; flex-direction: column; gap: 20px; }
.eq { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #0B3C49; }

.trow { display: flex; flex-direction: row; gap: 48px; align-items: flex-start; }
.res { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 120px; font-weight: 800; line-height: 1.15; }
.rows { gap: 8px; }
.hrow2 { display: flex; flex-direction: row; gap: 40px; align-items: center; padding: 12px 32px; border-radius: 20px; }
.hrow2.band { background: #E5F0EE; }
.res-m { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 64px; font-weight: 700; color: #C2410C; width: 80px; line-height: 1.1; }

.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 32px; }
.card.ex { gap: 14px; padding: 28px 36px 32px; }
.meta { display: flex; flex-direction: row; gap: 12px; align-items: center; }
.ex-eb { color: #A86A00; }
.flow { gap: 16px; padding: 32px 36px; }
.fact { box-sizing: border-box; background: #0B3C49; border-radius: 24px; padding: 32px 40px; display: flex; flex-direction: column; gap: 12px; justify-content: center; }
.factv { font-size: 44px; font-weight: 800; color: #FFC83D; line-height: 1.1; }
.grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 32px; }
.card.use { justify-content: center; gap: 20px; }
.chip { font-size: 24px; font-weight: 700; color: #0B3C49; background: #FDFEFD; border: 3px solid #B8C7CB; padding: 10px 18px; border-radius: 16px; }
.chip.dark { background: #0B3C49; color: #F7F9F8; border-color: #0B3C49; }
.chip.hot { background: #FFC83D; border-color: #FFC83D; }
.pipe { display: flex; flex-direction: row; align-items: center; gap: 14px; }
.arr.s { width: 40px; height: 24px; }
.pstep { box-sizing: border-box; background: #E5F0EE; border-radius: 20px; padding: 24px 28px; display: flex; flex-direction: column; gap: 6px; }
.pstep.dark { background: #0B3C49; } .pstep.dark .lead { color: #F7F9F8; } .pstep.dark .small { color: #BFD8D5; }
.pstep.hot { background: #FFC83D; } .pstep.hot .small { color: #3A4C53; }
.bcrow { display: flex; flex-direction: row; align-items: center; gap: 28px; background: #E5F0EE; border-radius: 20px; padding: 16px 28px; }
.bcsrc { width: 380px; flex-shrink: 0; font-weight: 700; }
.bcsrc .s { color: #A86A00; } .bcsrc .f { color: #1F7A7A; }
.ops { display: flex; flex-direction: row; flex-wrap: wrap; gap: 10px; flex: 1; }
.opc { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 24px; color: #7FDCD0; background: #14242B; padding: 6px 14px; border-radius: 10px; }
.err { color: #C2410C; font-weight: 700; }
.bars { gap: 28px; }
.bar-row { display: flex; flex-direction: row; align-items: center; gap: 24px; }
.bar-lbl { width: 270px; flex-shrink: 0; }
.bar-track { flex: 1; display: flex; flex-direction: row; align-items: center; gap: 16px; }
.bar { height: 60px; border-radius: 12px; background: #1F7A7A; flex-shrink: 0; }
.bar.np { background: #FFC83D; } .bar.py { background: #C2410C; }
.bar-val { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 32px; font-weight: 700; color: #0B3C49; white-space: nowrap; }
.bar-x { width: 220px; flex-shrink: 0; text-align: right; }
.tbl { display: grid; grid-template-columns: 250px 1fr 1fr 1fr 1fr; border-radius: 24px; overflow: hidden; }
.th { background: #0B3C49; padding: 20px 24px; } .th.pyc { background: #1F7A7A; }
.tht { font-size: 32px; font-weight: 800; color: #F7F9F8; }
.td { background: #FDFEFD; padding: 16px 24px; display: flex; align-items: center; }
.td.alt { background: #EEF5F3; } .td.pyc { background: #FFF3CF; } .td.alt.pyc { background: #FDEBB5; }
.tcell { font-size: 26px; line-height: 1.3; color: #1C2B31; }
.lv { display: flex; flex-direction: row; gap: 8px; }
.lvd { width: 24px; height: 24px; border-radius: 12px; background: #D5E3E0; }
.lvd.on { background: #1F7A7A; }
.card.good2 { background: #E3F2E9; } .card.bad2 { background: #FBEDE5; }
.my { gap: 2px; }
.stack { gap: 0; }
.layer { box-sizing: border-box; border-radius: 20px; padding: 20px 32px; display: flex; flex-direction: column; gap: 4px; }
.layer.top { background: #FFC83D; } .layer.mid { background: #1F7A7A; } .layer.bot { background: #0B3C49; }
.layer.mid .lead, .layer.bot .lead { color: #F7F9F8; }
.down { font-size: 24px; font-weight: 700; color: #5E7075; text-align: center; padding: 6px 0; }
.why { gap: 28px; justify-content: center; }
.tile.bt { gap: 8px; justify-content: center; }
.res-b { color: #C2410C; font-weight: 700; }

.luyen .card.ex { gap: 14px; padding: 28px 36px 32px; }
.hrow .meta { margin-left: auto; flex-shrink: 0; }
.meta .pill { white-space: nowrap; }
.luyen .screen { padding: 18px 32px 22px; gap: 6px; }
.luyen .out { line-height: 1.35; }
.calc { display: grid; grid-template-columns: 1fr 1fr; gap: 16px 40px; background: #FDFEFD; border-radius: 20px; padding: 28px 36px; }
.star { width: 32px; height: 32px; color: #C98A00; }
.dcard { box-sizing: border-box; background: #12323C; border-radius: 24px; padding: 40px; display: flex; flex-direction: column; gap: 24px; }
.dnum { font-size: 64px; font-weight: 800; color: #FFC83D; line-height: 1; }

.code.xl .src, .screen.xl .out { font-size: 44px; }
.screen.white { background: #FDFEFD; }
.row.top { align-items: flex-start; }
.grid4.grow { grid-template-rows: 1fr 1fr; }
.grid4.grow .tile { justify-content: space-between; }
.card.bad, .card.good { flex: 1; justify-content: center; }

@keyframes rise { from { opacity: 0; transform: translateY(24px); } to { opacity: 1; transform: translateY(0px); } }
.in { animation: rise 500ms ease-out both; }
.d1 { animation-delay: 100ms; } .d2 { animation-delay: 200ms; } .d3 { animation-delay: 300ms; } .d4 { animation-delay: 400ms; } .d5 { animation-delay: 500ms; }
.fragment { opacity: 0; transition: opacity 300ms ease-out; }
.fragment.visible { opacity: 1; }

.ccq { gap: 40px; }
.ccq-eb { color: #1F7A7A; }
.ccq.show .ccq-eb { color: #1E7A46; }
.ccq h2 { font-size: 64px; }
.opts { gap: 40px; align-items: stretch; }
.opt { box-sizing: border-box; flex: 1; background: #FDFEFD; border: 4px solid #D5E3E0; border-radius: 24px; padding: 40px; display: flex; flex-direction: column; gap: 20px; align-items: flex-start; justify-content: center; position: relative; transition: opacity 300ms, border-color 300ms, background 300ms; box-shadow: 0 10px 30px rgba(11, 60, 73, 0.10); }
.optl { width: 72px; height: 72px; border-radius: 36px; background: #0B3C49; color: #F7F9F8; font-size: 36px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
.optv { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 88px; font-weight: 700; color: #0B3C49; line-height: 1.1; white-space: nowrap; }
.okb { position: absolute; top: 36px; right: 36px; font-size: 28px; font-weight: 800; color: #F7F9F8; background: #1E7A46; padding: 8px 24px; border-radius: 24px; opacity: 0; transition: opacity 300ms; }
.ccq.show .opt:not(.right) { opacity: 0.35; }
.ccq.show .opt.right { border-color: #1E7A46; background: #E3F2E9; }
.ccq.show .opt.right .okb { opacity: 1; }
.ccq.show .opt.right .optl { background: #1E7A46; }

.lg-eb { color: #1E7A46; }
.loigiai .row.grow { gap: 48px; align-items: stretch; }
.lgl { width: 900px; flex-shrink: 0; gap: 24px; }
.code.lg { padding: 24px 36px 28px; gap: 16px; }
.code.lg .src { font-size: 27px; line-height: 1.5; }
.lgnote { background: #0B3C49; border-radius: 24px; padding: 22px 32px; display: flex; flex-direction: row; gap: 24px; align-items: center; }
.lgnote .lead { font-size: 28px; }
.lgnote .hl { color: #FFC83D; }
.lgr { gap: 20px; }
.lgb { display: flex; flex-direction: row; gap: 20px; align-items: flex-start; }
.lgb .num { width: 52px; height: 52px; }
.lgb .numt { font-size: 26px; }
.lgc { gap: 8px; flex: 1; }
.lgc .lead { font-size: 28px; line-height: 1.35; }
.tay { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 26px; line-height: 1.3; color: #1C2B31; background: #E5F0EE; border-radius: 14px; padding: 8px 18px; display: flex; flex-direction: row; gap: 16px; white-space: nowrap; }
.lbv { font-family: 'Roboto Mono', 'Courier New', monospace; letter-spacing: 0; color: #0B3C49; font-size: 26px; }
.tay .tv { color: #1F7A7A; font-weight: 700; margin-left: auto; }
.lggrid { display: grid; grid-template-columns: 1fr 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 28px; }
.lgt { box-sizing: border-box; background: #FDFEFD; border-radius: 24px; padding: 28px 32px; display: flex; flex-direction: column; gap: 12px; justify-content: center; box-shadow: 0 10px 30px rgba(11, 60, 73, 0.10); }
.mono-s { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 26px; line-height: 1.45; color: #1C2B31; }
.qt { display: flex; flex-direction: row; gap: 24px; align-items: flex-start; background: #E5F0EE; border-radius: 20px; padding: 18px 28px; }
.nms { gap: 16px; flex-wrap: wrap; }
.nm { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 28px; font-weight: 700; padding: 4px 18px; border-radius: 12px; white-space: nowrap; }
.nm.ok { background: #E3F2E9; color: #1E7A46; } .nm.sai { background: #FBEDE5; color: #C2410C; }
.vd-ts { font-family: 'Roboto Mono', 'Courier New', monospace; font-size: 28px; color: #1C2B31; background: #FDFEFD; border-radius: 12px; padding: 6px 16px; white-space: nowrap; }
.vd-ts b { color: #0B3C49; }
.card.cs { padding: 24px 32px; gap: 12px; }
.tbl.t6 { grid-template-columns: 240px repeat(5, 1fr); }
.tbl.t6 .td { padding: 20px 22px; } .tbl.t6 .tcell { font-size: 25px; } .tbl.t6 .tht { font-size: 28px; }
"""

# ---------- Bản web độc lập ----------
ICON_PI = {"Activity": "PiPulseBold", "Phone": "PiPhoneBold", "Envelope": "PiEnvelopeSimpleBold", "Check": "PiCheckBold", "Code": "PiCodeBold", "Key": "PiKeyBold", "Lightbulb": "PiLightbulbBold",
           "Lightning": "PiLightningBold", "PaperPlane": "PiPaperPlaneTiltBold", "Users": "PiUsersBold", "Warning": "PiWarningBold", "Star": "PiStarFill",
           "Play": "PiPlayBold", "Book": "PiBookOpenBold", "Database": "PiDatabaseBold", "Home": "PiHouseBold", "Search": "PiMagnifyingGlassBold",
           "Tool": "PiToolboxBold", "Wrench": "PiWrenchBold",
           "FileCode": "PiFileCodeBold", "Cpu": "PiCpuBold", "Brain": "PiBrainBold", "ChartBar": "PiChartBarBold", "Globe": "PiGlobeBold",
           "GameController": "PiGameControllerBold", "Robot": "PiRobotBold", "Flask": "PiFlaskBold", "TextAa": "PiTextAaBold",
           "Books": "PiBooksBold", "Chats": "PiChatsBold", "Package": "PiPackageBold", "Notebook": "PiNotebookBold",
           "GitBranch": "PiGitBranchBold", "Signpost": "PiSignpostBold", "ListChecks": "PiListChecksBold", "ShieldCheck": "PiShieldCheckBold",
           "Calendar": "PiCalendarBold", "Question": "PiQuestionBold", "List": "PiListBold", "Triangle": "PiTriangleBold",
           "Equals": "PiEqualsBold", "Coffee": "PiCoffeeBold", "TreeStructure": "PiTreeStructureBold", "Funnel": "PiFunnelBold"}
SVG = json.loads(__import__("subprocess").check_output(
    ["node", "-e", "const R=require('react'),S=require('react-dom/server'),p=require('react-icons/pi');"
     f"const m={json.dumps(ICON_PI)};const o={{}};for(const k in m)o[k]=S.renderToStaticMarkup(R.createElement(p[m[k]]));"
     "process.stdout.write(JSON.stringify(o))"], cwd=HERE))


def doc_lap(h):
    h = re.sub(r'<x-icon name="(\w+)"( class="[^"]*")?></x-icon>',
               lambda m: f'<span class="xi{(" " + m.group(2)[8:-1]) if m.group(2) else ""}">{SVG[m.group(1)]}</span>', h)
    return h.replace(ARROW, '<div class="arr"></div>')


WEB_CSS = """
html, body { margin: 0; height: 100%; background: #061E25; overflow: hidden; }
#stage { position: absolute; left: 50%; top: 50%; width: 1920px; height: 1080px; transform-origin: 0 0; }
#stage > section { position: absolute; inset: 0; width: 1920px; height: 1080px; visibility: hidden; opacity: 0; transition: opacity 250ms; }
#stage > section.active { visibility: visible; opacity: 1; }
#stage > section:not(.active) .in { animation: none; }
section > aside { display: none; }
.xi, .xi svg { display: block; width: 100%; height: 100%; }
.ic .xi { width: 48px; height: 48px; color: #F7F9F8; }
.ic.s80 .xi { width: 40px; height: 40px; } .ic.s64 .xi { width: 32px; height: 32px; } .ic.s48 .xi { width: 26px; height: 26px; }
.ic.yellow .xi { color: #0B3C49; }
.logo .xi { width: 220px; height: 220px; color: #0B3C49; }
.xi.star { width: 32px; height: 32px; color: #C98A00; }
.arr { clip-path: polygon(0 32%, 62% 32%, 62% 0, 100% 50%, 62% 100%, 62% 68%, 0 68%); }
.pg::after { content: none; }
#bar { position: fixed; left: 0; bottom: 0; height: 6px; background: #FFC83D; transition: width 250ms; z-index: 5; }
#notes { position: fixed; left: 0; right: 0; bottom: 0; max-height: 34vh; overflow: auto; background: rgba(6,30,37,.95); color: #F7F9F8;
  font: 20px/1.5 'Be Vietnam Pro', Arial, sans-serif; padding: 18px 28px; display: none; z-index: 6; }
#notes.on { display: block; }
#notes b { color: #FFC83D; }
#help { position: fixed; right: 16px; top: 12px; color: #8A9A9F; font: 14px 'Be Vietnam Pro', Arial, sans-serif; opacity: .0; transition: opacity 300ms; z-index: 6; }
body:hover #help { opacity: .8; }
"""

WEB_JS = """
const stage = document.getElementById('stage'), S = [...stage.children], bar = document.getElementById('bar'), notes = document.getElementById('notes');
S.forEach((s, i) => { const p = s.querySelector('.pg'); if (p) p.textContent = i + 1; });
let cur = 0;
function fit() { const k = Math.min(innerWidth / 1920, innerHeight / 1080); stage.style.transform = `scale(${k}) translate(-50%, -50%)`; }
function frags(s) { return [...s.querySelectorAll('.fragment')]; }
function show(i, fromEnd) {
  cur = Math.max(0, Math.min(S.length - 1, i));
  S.forEach((s, j) => s.classList.toggle('active', j === cur));
  frags(S[cur]).forEach(f => f.classList.toggle('visible', !!fromEnd));
  bar.style.width = (100 * (cur + 1) / S.length) + '%';
  const a = S[cur].querySelector('aside');
  notes.innerHTML = '<b>' + (cur + 1) + ' / ' + S.length + '</b> &nbsp; ' + (a ? a.innerHTML : '');
  history.replaceState(null, '', '#' + (cur + 1));
}
function next() { const f = frags(S[cur]).find(f => !f.classList.contains('visible')); if (f) f.classList.add('visible'); else if (cur < S.length - 1) show(cur + 1); }
function prev() { const v = frags(S[cur]).filter(f => f.classList.contains('visible')); if (v.length) v.pop().classList.remove('visible'); else if (cur > 0) show(cur - 1, true); }
addEventListener('keydown', e => {
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); next(); }
  else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(e.key)) { e.preventDefault(); prev(); }
  else if (e.key === 'Home') show(0); else if (e.key === 'End') show(S.length - 1);
  else if (e.key === 'n' || e.key === 'N') notes.classList.toggle('on');
  else if (e.key === 'f' || e.key === 'F') document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
});
addEventListener('click', e => { if (!notes.contains(e.target)) (e.clientX < innerWidth / 4 ? prev : next)(); });
let tx = null; addEventListener('touchstart', e => tx = e.touches[0].clientX);
addEventListener('touchend', e => { if (tx === null) return; const d = e.changedTouches[0].clientX - tx; if (Math.abs(d) > 50) (d < 0 ? next : prev)(); tx = null; });
addEventListener('resize', fit); fit();
show((parseInt(location.hash.slice(1)) || 1) - 1);
"""


FACES = {"be-vietnam-pro": {"family": "Be Vietnam Pro", "href": "https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800&display=swap"},
         "roboto-mono": {"family": "Roboto Mono", "href": "https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@400;700&display=swap"}}


def ghi_web(thu_muc, tieu_de, slides, css_them=""):
    """Ghi bộ slide thành một file index.html tự chạy (mở bằng trình duyệt, không cần Claude)."""
    thu_muc.mkdir(parents=True, exist_ok=True)
    fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in FACES.values())
    (thu_muc / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{tieu_de}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>{fonts}
<style>{CSS}{css_them}{WEB_CSS}</style></head>
<body><div id="stage">
{"".join(doc_lap(h) for h in slides)}</div>
<div id="bar"></div><div id="notes"></div>
<div id="help">← → chuyển slide · F toàn màn hình · N ghi chú</div>
<script>{WEB_JS}</script></body></html>
""")
    ghi_muc_luc(thu_muc.parent)
    return thu_muc / "index.html"


def ghi_muc_luc(goc):
    """web/index.html: danh sách các buổi đã có slide; chỉ có một buổi thì chuyển thẳng tới buổi đó."""
    buoi = sorted((int(d.name.split("-")[1]), d.name, re.search(r"<title>(.*?)</title>", (d / "index.html").read_text()).group(1))
                  for d in goc.glob("buoi-*") if (d / "index.html").exists())
    chuyen = f'<meta http-equiv="refresh" content="0; url={buoi[0][1]}/">' if len(buoi) == 1 else ""
    ds = "".join(f'<li><a href="{ten}/">{esc(tieu)}</a>'
                 + "".join(f'<a class="tn" href="{ten}/{tn.parent.name}/">Trắc nghiệm: {esc(re.search(r"<h1>(.*?)</h1>", tn.read_text()).group(1))}</a>'
                           for tn in sorted((goc / ten).glob("trac-nghiem-*/index.html"), key=lambda t: (not t.parent.name.startswith("trac-nghiem-on-"), t.parent.name)))
                 + "</li>" for _, ten, tieu in buoi)
    (goc / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{chuyen}<title>Python 10 buổi</title>
<link rel="stylesheet" href="{FACES["be-vietnam-pro"]["href"]}">
<style>body {{ margin: 0; min-height: 100vh; background: #0B3C49; color: #F7F9F8; font-family: 'Be Vietnam Pro', Arial, sans-serif; display: flex; align-items: center; justify-content: center; }}
main {{ padding: 48px; }} h1 {{ font-size: 40px; margin: 0 0 8px; }} p {{ color: #BFD8D5; margin: 0 0 28px; }}
ul {{ list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 14px; }}
a {{ display: block; background: #FFC83D; color: #0B3C49; font-weight: 700; font-size: 22px; text-decoration: none; padding: 16px 28px; border-radius: 14px; }}
a:hover {{ background: #FFD86B; }}
li {{ display: flex; gap: 10px; flex-wrap: wrap; }} li a {{ flex: 1 1 100%; }} li a.tn {{ flex: 1 1 0; background: #1F7A7A; color: #F7F9F8; font-size: 18px; padding: 12px 22px; }} a.tn:hover {{ background: #2A8F8F; }}</style></head>
<body><main><h1>Python 10 buổi</h1><p>Chọn buổi học để mở slide. Trong slide: ← → chuyển trang, F toàn màn hình, N ghi chú.</p><ul>{ds}</ul></main></body></html>
""")


# ---------- Chạy code với dữ liệu gõ vào ----------
def chay_ns(code, inputs):
    """Chạy code với dữ liệu gõ vào (mỗi lần input() lấy một giá trị); trả về (màn hình, biến)."""
    feed, buf, g = iter(inputs), io.StringIO(), {}

    def go(prompt=""):
        v = next(feed)
        buf.write(f"{prompt}{v}\n")
        return v

    cu = builtins.input
    builtins.input = go
    try:
        with contextlib.redirect_stdout(buf):
            exec(code, g)
    finally:
        builtins.input = cu
    return buf.getvalue().rstrip("\n"), g


def gia_tri(v):
    return ", ".join(gia_tri(x) for x in v) if isinstance(v, tuple) else repr(v) if isinstance(v, str) else str(v)
