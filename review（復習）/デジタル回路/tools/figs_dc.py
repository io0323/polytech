"""デジタル回路：図解 SVG を生成する。
使い方: python3 tools/figs_dc.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import (SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, PURPLE, TEAL,
                    LBLUE, LRED, LGREEN, LYEL, LGRAY, LORANGE, LPURPLE)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


def bits(s, x, y, b, cw=30, ch=34, fill="#fff", colors=None, size=16):
    for i, c in enumerate(b):
        s.rect(x + i * cw, y, cw, ch, fill=colors[i] if colors else fill, stroke=INK, sw=1.2)
        s.text(x + i * cw + cw / 2, y + ch / 2 + 1, c, size=size, weight="bold" if c == "1" else "normal",
               color=INK if c in "1-" else MUTED)


def brace(s, x1, x2, y, label, color=INK, size=13):
    m = (x1 + x2) / 2
    s.path(f"M{x1},{y} Q{x1},{y + 8} {x1 + 8},{y + 8} L{m - 6},{y + 8} L{m},{y + 16} L{m + 6},{y + 8} "
           f"L{x2 - 8},{y + 8} Q{x2},{y + 8} {x2},{y}", color=color, w=1.6)
    s.text(m, y + 30, label, size=size, color=color, weight="bold")


# ---------------------------------------------------------------- ゲート記号（MIL）
def gate(s, kind, x, y, scale=1.0, inputs=True, label=True):
    """x,y：本体左端・中央。出力端の (x, y) を返す。"""
    k = scale
    inv = kind in ("NOT", "NAND", "NOR", "XNOR")
    base = {"NAND": "AND", "NOR": "OR", "XNOR": "XOR"}.get(kind, kind)
    if base == "NOT":
        s.poly([(x, y - 22 * k), (x, y + 22 * k), (x + 40 * k, y)], close=True, fill="#fff", w=2.2)
        ox = x + 40 * k
    elif base == "AND":
        s.path(f"M{x},{y - 24 * k} L{x + 26 * k},{y - 24 * k} A{24 * k},{24 * k} 0 0 1 {x + 26 * k},{y + 24 * k} L{x},{y + 24 * k} Z",
               fill="#fff", w=2.2)
        ox = x + 50 * k
    else:
        s.path(f"M{x - 4 * k},{y - 24 * k} Q{x + 34 * k},{y - 24 * k} {x + 54 * k},{y} Q{x + 34 * k},{y + 24 * k} {x - 4 * k},{y + 24 * k} "
               f"Q{x + 10 * k},{y} {x - 4 * k},{y - 24 * k} Z", fill="#fff", w=2.2)
        ox = x + 54 * k
        if base == "XOR":
            s.path(f"M{x - 12 * k},{y - 24 * k} Q{x + 2 * k},{y} {x - 12 * k},{y + 24 * k}", w=2.2)
    if inv:
        s.circle(ox + 5 * k, y, 5 * k, fill="#fff", stroke=INK, sw=2.2)
        ox += 10 * k
    if inputs:
        if base == "NOT":
            s.line(x - 26 * k, y, x, y, w=2)
            if label:
                s.text(x - 32 * k, y, "A", size=13, anchor="end", weight="bold")
        else:
            for dy, n in ((-12, "A"), (12, "B")):
                xe = x + (6 * k if base == "OR" else 4 * k if base == "XOR" else 0)
                s.line(x - 26 * k, y + dy * k, xe, y + dy * k, w=2)
                if label:
                    s.text(x - 32 * k, y + dy * k, n, size=13, anchor="end", weight="bold")
        s.line(ox, y, ox + 22 * k, y, w=2)
        if label:
            s.text(ox + 28 * k, y, "f", size=13, anchor="start", weight="bold", italic=True)
    return ox, y


FUNCS = {"NOT": lambda a, b: 1 - a, "AND": lambda a, b: a & b, "NAND": lambda a, b: 1 - (a & b),
         "OR": lambda a, b: a | b, "NOR": lambda a, b: 1 - (a | b), "XOR": lambda a, b: a ^ b,
         "XNOR": lambda a, b: 1 - (a ^ b)}
JP = {"NOT": "否定", "AND": "論理積", "NAND": "論理積否定", "OR": "論理和", "NOR": "論理和否定",
      "XOR": "排他的論理和", "XNOR": "排他的論理和否定"}
EXPR = {"NOT": "f ＝ Ā", "AND": "f ＝ A・B", "NAND": "f ＝ (A・B)の否定", "OR": "f ＝ A ＋ B",
        "NOR": "f ＝ (A＋B)の否定", "XOR": "f ＝ ĀB ＋ AB̄", "XNOR": "f ＝ ĀB̄ ＋ AB"}


# ---------------------------------------------------------------- 第1章
def dc01_74hc00():
    s = SVG(860, 460, "74HC00 のピン配置")
    s.text(430, 26, "74HC00（2 入力 NAND × 4 回路）のピン配置（上から見た図）", size=17, weight="bold")
    x0, y0, w, h = 250, 115, 360, 250
    s.rect(x0, y0, w, h, fill="#374151", stroke=INK, sw=2, rx=8)
    s.path(f"M{x0},{y0 + h / 2 - 18} A18,18 0 0 1 {x0},{y0 + h / 2 + 18}", fill="#fff", color=INK, w=2)
    s.circle(x0 + 24, y0 + h - 22, 6, fill="#9ca3af", stroke="#9ca3af", sw=1)
    s.text(x0 + w / 2 + 20, y0 + h / 2, "74HC00", size=16, color="#fff", weight="bold")
    bot = ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND"]
    top = ["VCC", "4B", "4A", "4Y", "3B", "3A", "3Y"]
    pitch = w / 7
    for i in range(7):
        x = x0 + pitch * (i + 0.5)
        s.rect(x - 9, y0 + h, 18, 26, fill="#d1d5db", stroke=INK, sw=1.2)
        s.text(x, y0 + h + 40, str(i + 1), size=13, weight="bold")
        s.text(x, y0 + h + 60, bot[i], size=12, color=RED if bot[i] == "GND" else INK, weight="bold" if bot[i] == "GND" else "normal")
        s.rect(x - 9, y0 - 26, 18, 26, fill="#d1d5db", stroke=INK, sw=1.2)
        s.text(x, y0 - 36, str(14 - i), size=13, weight="bold")
        s.text(x, y0 - 56 + 0, top[i], size=12, color=RED if top[i] == "VCC" else INK, weight="bold" if top[i] == "VCC" else "normal")
    # gates inside
    for i, (gx, gy) in enumerate(((x0 + 40, y0 + h - 60), (x0 + 195, y0 + h - 60), (x0 + 195, y0 + 60), (x0 + 40, y0 + 60))):
        s.path(f"M{gx},{gy - 16} L{gx + 18},{gy - 16} A16,16 0 0 1 {gx + 18},{gy + 16} L{gx},{gy + 16} Z", fill="#fff", color="#fff", w=1.5)
        s.circle(gx + 39, gy, 4, fill="#374151", stroke="#fff", sw=1.5)
        s.text(gx + 70, gy, f"{i + 1}", size=12, color="#fbbf24", weight="bold")
    s.box(640, 175, 200, 120, ["1 番の目印（くぼみ・点）", "から反時計回りに", "1 → 14 番", "7 番 GND・14 番 VCC"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(20, 175, 200, 120, ["nA・nB：入力", "nY：出力", "（n ＝ 回路番号 1〜4）", "Y ＝ (A・B)の否定"], fill=LBLUE, stroke=BLUE, size=12)
    save(s, "dc01_74hc00.svg")


# ---------------------------------------------------------------- 第2章
def dc02_hex():
    s = SVG(860, 330, "2 進数と 16 進数の変換")
    s.text(430, 26, "2 進数 ⇔ 16 進数：4 ビットずつ区切って 8・4・2・1 の重みで読む", size=17, weight="bold")
    x0, y = 230, 110
    cols = [LGREEN] * 4 + [LORANGE] * 4
    for i, w in enumerate("84218421"):
        s.text(x0 + i * 50 + 25, y - 34, f"2{'³²¹⁰'[i % 4]}", size=13, color=MUTED)
        s.text(x0 + i * 50 + 25, y - 14, w, size=13, color=MUTED, weight="bold")
    bits(s, x0, y, "11100110", cw=50, ch=44, colors=cols, size=20)
    brace(s, x0 + 2, x0 + 198, y + 52, "8＋4＋2 ＝ 14", color=GREEN)
    brace(s, x0 + 202, x0 + 398, y + 52, "4＋2 ＝ 6", color=ORANGE)
    s.box(x0 + 60, y + 105, 80, 44, "E", fill=LGREEN, stroke=GREEN, size=22, weight="bold")
    s.box(x0 + 260, y + 105, 80, 44, "6", fill=LORANGE, stroke=ORANGE, size=22, weight="bold")
    s.text(x0 + 200, y + 175, "11100110₍₂₎ ＝ E6₍₁₆₎ ＝ 230₍₁₀₎", size=16, weight="bold", color=PURPLE)
    s.box(670, 90, 170, 140, ["書き方の例", "C/C++：0xE6", "　　　　0b11100110", "アセンブリ：0E6H", "　　　　11100110B"],
          fill=LGRAY, stroke=MUTED, size=12)
    save(s, "dc02_hex.svg")


def dc03_int():
    s = SVG(920, 420, "符号なし整数と符号付き整数")
    s.text(460, 26, "8 ビットの整数：同じビット列でも読み方で値が変わる", size=17, weight="bold")
    rows = ["11111111", "11111110", "10000001", "10000000", "01111111", "00000010", "00000001", "00000000"]
    s.text(250, 62, "符号なし", size=14, weight="bold", color=BLUE)
    s.text(680, 62, "符号付き（2 の補数）", size=14, weight="bold", color=GREEN)
    for k, b in enumerate(rows):
        y = 75 + k * 38
        u = int(b, 2); sv = u - 256 if u > 127 else u
        cols = [LRED if (i == 0 and b[0] == "1") else (LGREEN if i == 0 else "#fff") for i in range(8)]
        bits(s, 340, y, b, cw=30, ch=30, colors=cols, size=14)
        s.text(320, y + 15, str(u), size=15, anchor="end", weight="bold", color=BLUE)
        s.text(600, y + 15, ("＋" if sv > 0 else "") + str(sv), size=15, anchor="start", weight="bold", color=GREEN if sv >= 0 else RED)
        if k == 3:
            s.line(150, y + 34, 780, y + 34, color=MUTED, dash="5 4", w=1.2)
    s.text(355, 395, "↑ 符号ビット：0 なら正、1 なら負", size=13, anchor="start", color=RED, weight="bold")
    s.box(30, 120, 150, 120, ["符号なし", "0 〜 255", "", "最大 2⁸ − 1"], fill=LBLUE, stroke=BLUE, size=13)
    s.box(740, 120, 160, 120, ["符号付き", "−128 〜 ＋127", "", "−2⁷ 〜 2⁷ − 1"], fill=LGREEN, stroke=GREEN, size=13)
    save(s, "dc03_int.svg")


def dc04_float():
    s = SVG(940, 420, "IEEE 754 浮動小数点数")
    s.text(470, 26, "浮動小数点数の形式（IEEE 754）", size=17, weight="bold")
    def layout(y, e, m, title, unit):
        s.text(40, y - 16, title, size=14, anchor="start", weight="bold")
        x = 60
        s.rect(x, y, 30, 40, fill=LRED, stroke=INK); s.text(x + 15, y + 20, "s", size=15, weight="bold")
        s.rect(x + 30, y, e * unit, 40, fill=LBLUE, stroke=INK); s.text(x + 30 + e * unit / 2, y + 20, f"指数部 e（{e}）", size=13, weight="bold")
        s.rect(x + 30 + e * unit, y, m * unit, 40, fill=LGREEN, stroke=INK)
        s.text(x + 30 + e * unit + m * unit / 2, y + 20, f"仮数部 m（{m}）", size=13, weight="bold")
    layout(75, 8, 23, "単精度（32 ビット）：バイアス 127", 24)
    layout(165, 11, 52, "倍精度（64 ビット）：バイアス 1023", 13)
    s.text(60, 222, "↑ 符号ビット（0：正、1：負）", size=12, anchor="start", color=RED)
    s.text(40, 262, "例：14.75 を単精度で表す", size=14, anchor="start", weight="bold", color=PURPLE)
    s.text(60, 290, "14.75 ＝ 1110.11₍₂₎ ＝ 1.11011 × 2³　→　e ＝ 3 ＋ 127 ＝ 130 ＝ 10000010", size=14, anchor="start")
    y = 315
    bits(s, 60, y, "0", cw=22, ch=30, fill=LRED, size=13)
    bits(s, 82, y, "10000010", cw=22, ch=30, fill=LBLUE, size=13)
    bits(s, 258, y, "11011000000000000000000", cw=22, ch=30, fill=LGREEN, size=13)
    s.text(470, 375, "値 ＝ (−1)ˢ × 2^(e − 127) × (1 ＋ m)　　16 進数で 416C0000", size=15, weight="bold")
    s.text(470, 402, "仮数部は「1.」を省いた小数部分だけを記録する", size=12, color=MUTED)
    save(s, "dc04_float.svg")


# ---------------------------------------------------------------- 第3章
def dc05_gates():
    s = SVG(960, 520, "MIL 論理記号の一覧")
    s.text(480, 26, "MIL 論理記号と論理式", size=17, weight="bold")
    order = ["NOT", "AND", "NAND", "OR", "NOR", "XOR", "XNOR"]
    for k, g in enumerate(order):
        cx = 140 + (k % 4) * 230 if k < 4 else 255 + (k - 4) * 230
        cy = 120 if k < 4 else 340
        s.text(cx, cy - 55, f"{g}（{JP[g]}）", size=14, weight="bold", color=BLUE)
        gate(s, g, cx - 30, cy, scale=1.1)
        s.text(cx, cy + 50, EXPR[g], size=13)
        rows = [(0,), (1,)] if g == "NOT" else [(0, 0), (0, 1), (1, 0), (1, 1)]
        outs = "".join(str(FUNCS[g](r[0], r[-1])) for r in rows)
        s.text(cx, cy + 74, f"出力（入力 {'0,1' if g == 'NOT' else '00,01,10,11'}）：{','.join(outs)}", size=11, color=MUTED)
    s.text(480, 490, "○（バブル）は「否定」の印。NAND ＝ AND ＋ NOT、NOR ＝ OR ＋ NOT、XNOR ＝ XOR ＋ NOT", size=13, color=MUTED)
    save(s, "dc05_gates.svg")


def venn(s, x, y, kind, w=170, h=110):
    cid = f"c{kind}{int(x)}{int(y)}"
    ax, bx, cy, r = x + w / 2 - 22, x + w / 2 + 22, y + h / 2 + 4, 36
    F, W = "#93c5fd", "#fff"
    s.add(f'<defs><clipPath id="{cid}"><circle cx="{bx}" cy="{cy}" r="{r}"/></clipPath></defs>')
    def rect(c): s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def circ(cx_, c): s.add(f'<circle cx="{cx_}" cy="{cy}" r="{r}" fill="{c}"/>')
    def inter(c): s.add(f'<circle cx="{ax}" cy="{cy}" r="{r}" fill="{c}" clip-path="url(#{cid})"/>')
    if kind == "NOT":
        rect(F); s.add(f'<circle cx="{x + w / 2}" cy="{cy}" r="{r}" fill="{W}"/>')
    elif kind == "AND":
        rect(W); inter(F)
    elif kind == "NAND":
        rect(F); inter(W)
    elif kind == "OR":
        rect(W); circ(ax, F); circ(bx, F)
    elif kind == "NOR":
        rect(F); circ(ax, W); circ(bx, W)
    elif kind == "XOR":
        rect(W); circ(ax, F); circ(bx, F); inter(W)
    elif kind == "XNOR":
        rect(F); circ(ax, W); circ(bx, W); inter(F)
    s.rect(x, y, w, h, stroke=INK, sw=1.6)
    if kind == "NOT":
        s.circle(x + w / 2, cy, r, stroke=INK, sw=1.6); s.text(x + w / 2, cy, "A", size=13, weight="bold")
    else:
        s.circle(ax, cy, r, stroke=INK, sw=1.6); s.circle(bx, cy, r, stroke=INK, sw=1.6)
        s.text(ax - 14, cy - 14, "A", size=13, weight="bold"); s.text(bx + 14, cy - 14, "B", size=13, weight="bold")


def dc06_venn():
    s = SVG(960, 420, "ベン図")
    s.text(480, 26, "ベン図：色のついた部分が出力 1（四角は全体集合）", size=17, weight="bold")
    order = ["NOT", "AND", "NAND", "OR", "NOR", "XOR", "XNOR"]
    for k, g in enumerate(order):
        x = 40 + (k % 4) * 230 if k < 4 else 155 + (k - 4) * 230
        y = 70 if k < 4 else 250
        venn(s, x, y, g)
        s.text(x + 85, y + 130, f"{g}（{JP[g]}）", size=13, weight="bold", color=BLUE)
    save(s, "dc06_venn.svg")


def time_axis(s, x0, x1, y, size=11):
    """タイミングチャートの時間軸（左が古い、右が新しい）。y は軸の線の高さ。"""
    xe = min(x1 + 16, s.w - 20)
    s.line(x0, y, xe, y, color=MUTED, w=1.6, marker="ah")
    s.text(x0, y + 14, "古い", size=size, anchor="start", color=MUTED)
    s.text((x0 + xe) / 2, y + 14, "時間 →", size=size, color=MUTED, weight="bold")
    s.text(xe, y + 14, "新しい", size=size, anchor="end", color=MUTED)


def grow(s, dy):
    """キャンバスの下を dy だけ広げる。"""
    s.h += dy


def track(s, x0, x1, ybot):
    """描いたタイミングチャートの範囲を記録する（時間軸の位置合わせ用）。"""
    s.__dict__.setdefault("_charts", []).append((x0, x1, ybot))


def axis_bottom(s):
    """図の一番下に、全チャート共通の時間軸を足す。"""
    ch = s.__dict__.get("_charts", [])
    x0, x1 = min(c[0] for c in ch), max(c[1] for c in ch)
    y = s.h + 4
    grow(s, 40)
    time_axis(s, x0, x1, y)


def axis_under(s, gap=18):
    """各チャートのすぐ下に時間軸を足す。"""
    for x0, x1, yb in s.__dict__.get("_charts", []):
        time_axis(s, x0, x1, yb + gap)


def wave(s, x0, y, vals, seg, h=26, color=INK):
    pts, prev = [], None
    for i, v in enumerate(vals):
        yy = y - h if v else y
        x = x0 + i * seg
        if prev is not None and prev != v:
            pts.append((x, y - h if prev else y))
        pts += [(x, yy), (x + seg, yy)]
        prev = v
    s.poly(pts, color=color, w=2.4)
    track(s, x0, x0 + len(vals) * seg, y)


def dc07_timing():
    s = SVG(960, 560, "基本論理回路のタイミングチャート")
    s.text(480, 26, "タイミングチャート：入力 A・B の変化に対する各回路の出力", size=17, weight="bold")
    A = [0, 0, 0, 1, 1, 0]
    B = [0, 0, 1, 0, 1, 0]
    seg, x0 = 90, 200
    xs = [x0 + i * seg for i in range(len(A) + 1)]
    for x in xs[1:-1]:
        s.line(x, 50, x, 540, color=MUTED, w=1, dash="4 4")
    for i, (a, b) in enumerate(zip(A, B)):
        if 0 < i < 5:
            s.text(x0 + i * seg + seg / 2, 50, f"A{a}・B{b}", size=11, color=MUTED)
    rows = [("A", A, INK), ("B", B, INK)] + [(g, [FUNCS[g](a, b) for a, b in zip(A, B)], c) for g, c in
            (("AND", BLUE), ("NAND", BLUE), ("OR", GREEN), ("NOR", GREEN), ("XOR", PURPLE), ("XNOR", PURPLE))]
    for k, (n, v, c) in enumerate(rows):
        y = 100 + k * 55
        s.text(x0 - 20, y - 12, n, size=14, anchor="end", weight="bold", color=c)
        wave(s, x0, y, v, seg, color=c)
        if k == 1:
            s.line(40, y + 14, 920, y + 14, color=LGRAY, w=2)
    s.text(780, 115, "入力", size=13, anchor="start", color=MUTED, weight="bold")
    s.text(780, 225, "出力 f", size=13, anchor="start", color=MUTED, weight="bold")
    axis_bottom(s)
    save(s, "dc07_timing.svg")


def dc08_not_timing():
    s = SVG(760, 220, "NOT 回路のタイミングチャート")
    s.text(380, 26, "NOT 回路のタイミングチャート：出力は入力の反対", size=17, weight="bold")
    A = [0, 1, 0, 1, 0]
    seg, x0 = 110, 160
    for i in range(1, 5):
        s.line(x0 + i * seg, 50, x0 + i * seg, 200, color=MUTED, w=1, dash="4 4")
    for k, (n, v, c) in enumerate((("A", A, INK), ("f", [1 - a for a in A], RED))):
        y = 100 + k * 70
        s.text(x0 - 20, y - 12, n, size=15, anchor="end", weight="bold", color=c, italic=(n == "f"))
        wave(s, x0, y, v, seg, h=30, color=c)
    axis_bottom(s)
    save(s, "dc08_not_timing.svg")


def dc09_universal():
    s = SVG(980, 600, "NAND・NOR による基本回路")
    s.text(490, 26, "汎用論理ゲート：NAND だけ・NOR だけで基本回路を作る", size=17, weight="bold")
    s.text(245, 60, "NAND だけで作る", size=15, weight="bold", color=BLUE)
    s.text(735, 60, "NOR だけで作る", size=15, weight="bold", color=GREEN)
    s.line(490, 50, 490, 590, color=LGRAY, w=2)
    def tie(x, y, k):  # 入力 2 本を 1 本にまとめる
        s.line(x - 26 * k, y - 12 * k, x - 26 * k, y + 12 * k, w=2); s.circle(x - 26 * k, y, 3, fill=INK, stroke=INK, sw=1)
    def lab(x, y, t): s.text(x, y, t, size=13, anchor="end", weight="bold")
    for side, G, col in ((0, "NAND", BLUE), (1, "NOR", GREEN)):
        ox = side * 490
        # NOT
        s.text(ox + 40, 105, "NOT", size=13, anchor="start", weight="bold", color=col)
        o = gate(s, G, ox + 200, 110, scale=0.8, label=False); tie(ox + 200, 110, 0.8)
        s.line(ox + 140, 110, ox + 179, 110, w=2); lab(ox + 134, 110, "A"); s.text(o[0] + 24, 110, "Ā", size=13, anchor="start", weight="bold")
        # AND / OR （同じゲート→NOT）
        name = "AND" if G == "NAND" else "OR"
        s.text(ox + 40, 205, name, size=13, anchor="start", weight="bold", color=col)
        o1 = gate(s, G, ox + 180, 210, scale=0.8, label=False)
        lab(ox + 152, 200, "A"); lab(ox + 152, 220, "B")
        o2 = gate(s, G, ox + 290, 210, scale=0.8, inputs=False, label=False)
        s.line(o1[0] + 18, 210, ox + 250, 210, w=2); s.line(ox + 250, 200, ox + 250, 220, w=2)
        s.line(ox + 250, 200, ox + 290 + (5 if G == "NOR" else 0), 200, w=2); s.line(ox + 250, 220, ox + 290 + (5 if G == "NOR" else 0), 220, w=2)
        s.line(o2[0], 210, o2[0] + 18, 210, w=2); s.text(o2[0] + 24, 210, "A・B" if name == "AND" else "A＋B", size=13, anchor="start", weight="bold")
        # OR / AND （入力を反転してから）
        name2 = "OR" if G == "NAND" else "AND"
        s.text(ox + 40, 310, name2, size=13, anchor="start", weight="bold", color=col)
        for yy, n in ((290, "A"), (350, "B")):
            gate(s, G, ox + 170, yy, scale=0.6, label=False); tie(ox + 170, yy, 0.6)
            s.line(ox + 130, yy, ox + 154, yy, w=2); lab(ox + 124, yy, n)
        o3 = gate(s, G, ox + 300, 320, scale=0.8, inputs=False, label=False)
        for yy, ty in ((290, 310), (350, 330)):
            xo = ox + 170 + (36 if G == "NAND" else 38.4)
            s.line(xo + 6, yy, ox + 270, yy, w=2); s.line(ox + 270, yy, ox + 270, ty, w=2)
            s.line(ox + 270, ty, ox + 300 + (5 if G == "NOR" else 0), ty, w=2)
        s.line(o3[0], 320, o3[0] + 18, 320, w=2); s.text(o3[0] + 24, 320, "A＋B" if name2 == "OR" else "A・B", size=13, anchor="start", weight="bold")
        s.text(ox + 245, 395, "ド・モルガンの定理：(Ā・B̄)の否定 ＝ A＋B" if G == "NAND" else "ド・モルガンの定理：(Ā＋B̄)の否定 ＝ A・B",
               size=12, color=MUTED)
    # XOR with 4 NAND
    s.text(40, 422, "XOR（NAND 4 個）", size=13, anchor="start", weight="bold", color=BLUE)
    k = 0.7
    g1 = gate(s, "NAND", 150, 500, scale=k, inputs=False, label=False)
    g2 = gate(s, "NAND", 270, 460, scale=k, inputs=False, label=False)
    g3 = gate(s, "NAND", 270, 545, scale=k, inputs=False, label=False)
    g4 = gate(s, "NAND", 380, 500, scale=k, inputs=False, label=False)
    s.line(60, 452, 270, 452, w=2); s.line(60, 553, 270, 553, w=2)
    lab(54, 452, "A"); lab(54, 553, "B")
    s.line(110, 452, 110, 492, w=2); s.line(110, 492, 150, 492, w=2); s.circle(110, 452, 3, fill=INK, stroke=INK, sw=1)
    s.line(125, 553, 125, 508, w=2); s.line(125, 508, 150, 508, w=2); s.circle(125, 553, 3, fill=INK, stroke=INK, sw=1)
    s.line(g1[0], 500, 240, 500, w=2); s.line(240, 468, 240, 537, w=2); s.circle(240, 500, 3, fill=INK, stroke=INK, sw=1)
    s.line(240, 468, 270, 468, w=2); s.line(240, 537, 270, 537, w=2)
    s.line(g2[0], 460, 355, 460, w=2); s.line(355, 460, 355, 492, w=2); s.line(355, 492, 380, 492, w=2)
    s.line(g3[0], 545, 355, 545, w=2); s.line(355, 545, 355, 508, w=2); s.line(355, 508, 380, 508, w=2)
    s.line(g4[0], 500, g4[0] + 16, 500, w=2); s.text(g4[0] + 22, 500, "A⊕B", size=13, anchor="start", weight="bold")
    s.box(530, 440, 420, 120, ["NAND・NOR は「汎用論理ゲート」", "どちらか 1 種類だけで、あらゆる論理回路を作れる",
                               "→ 74HC00（NAND）1 個で NOT・AND・OR を試せる"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "dc09_universal.svg")


def dc10_clock():
    s = SVG(900, 330, "クロックパルスとエッジ")
    s.text(450, 26, "クロックパルス：周期 T と周波数 f ＝ 1 ÷ T", size=17, weight="bold")
    x0, seg = 80, 70
    vals = [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0]
    wave(s, x0, 130, vals, seg, h=50, color=PURPLE)
    s.line(x0 + seg, 150, x0 + 3 * seg, 150, color=BLUE, w=2, marker="ahB", start_marker="ahB")
    s.text(x0 + 2 * seg, 168, "周期 T", size=13, color=BLUE, weight="bold")
    for i in range(1, 11, 2):
        x = x0 + i * seg
        s.line(x, 125, x, 88, color=GREEN, w=3, marker="ahG")
        s.line(x + seg, 85, x + seg, 122, color=RED, w=3, marker="ahR")
    s.line(110, 220, 140, 220, color=GREEN, w=3, marker="ahG"); s.text(150, 220, "立ち上がりエッジ（Rising Edge）：0 → 1 の瞬間", size=13, anchor="start")
    s.line(110, 250, 140, 250, color=RED, w=3, marker="ahR"); s.text(150, 250, "立ち下がりエッジ（Falling Edge）：1 → 0 の瞬間", size=13, anchor="start")
    s.box(560, 200, 300, 110, ["f ＝ 1 ÷ T [Hz]", "1 kHz → T ＝ 1 ms", "1 MHz → T ＝ 1 μs"], fill=LYEL, stroke=ORANGE, size=14)
    s.text(450, 315, "フリップフロップなどは、エッジの瞬間にデータを取り込む", size=12, color=MUTED)
    axis_bottom(s)
    save(s, "dc10_clock.svg")


def dc11_and_answer():
    s = SVG(900, 330, "AND 回路のタイミングチャート（解答）")
    s.text(450, 26, "確認問題の解答：AND 回路の出力 f", size=17, weight="bold")
    seg, x0 = 50, 160
    A = [0, 1, 0, 1, 0, 1, 0, 1, 0]
    B = [0, 0, 0, 0, 0, 1, 1, 1, 1]
    # B は 5 区間目の途中から 1：ここでは区間単位に合わせて A の 3 番目のパルスの手前で立ち上がる
    f = [a & b for a, b in zip(A, B)]
    for k, (n, v, c) in enumerate((("A", A, INK), ("B", B, INK), ("f", f, RED))):
        y = 100 + k * 75
        s.text(x0 - 20, y - 12, n, size=15, anchor="end", weight="bold", color=c, italic=(n == "f"))
        wave(s, x0, y, v, seg, h=34, color=c)
    s.rect(x0 + 5 * seg - 6, 50, 4 * seg + 12, 225, stroke=RED, sw=1.8, dash="6 4")
    s.box(680, 80, 200, 140, ["B ＝ 0 の間は", "f ＝ 0", "", "B ＝ 1 の間は", "f ＝ A"], fill=LYEL, stroke=ORANGE, size=13)
    s.text(450, 310, "AND は「B が 1 のときだけ A を通す」許可回路（Inhibit 回路）として使える", size=13, color=MUTED)
    axis_bottom(s)
    save(s, "dc11_and_answer.svg")


if __name__ == "__main__":
    for fn in (dc01_74hc00, dc02_hex, dc03_int, dc04_float, dc05_gates, dc06_venn, dc07_timing, dc08_not_timing,
               dc09_universal, dc10_clock, dc11_and_answer):
        fn()
