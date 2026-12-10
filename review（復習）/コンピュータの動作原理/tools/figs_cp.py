"""コンピュータの動作原理：図解 SVG を生成する。
使い方: python3 tools/figs_cp.py [出力フォルダ]（省略時は images/）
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


def lamp(s, x, y, on=False, label=None):
    """豆電球（回路記号ふう：円に×）"""
    if on:
        for dx, dy in ((-30, -26), (0, -36), (30, -26), (-38, 0), (38, 0)):
            s.line(x + dx * 0.8, y + dy * 0.8, x + dx, y + dy, color=ORANGE, w=2.5)
    s.circle(x, y, 18, fill=LYEL if on else "#fff", stroke=INK, sw=2.5)
    s.line(x - 12, y - 12, x + 12, y + 12, w=2)
    s.line(x - 12, y + 12, x + 12, y - 12, w=2)
    if label:
        s.text(x, y + 34, label, size=13, color=MUTED)


def switch(s, x1, x2, y, closed):
    s.circle(x1, y, 5, fill="#fff", stroke=INK, sw=2)
    s.circle(x2, y, 5, fill="#fff", stroke=INK, sw=2)
    if closed:
        s.line(x1 + 5, y, x2 - 5, y, w=2.5)
    else:
        s.line(x1 + 4, y - 3, x2 - 4, y - 26, w=2.5)


def bits(s, x, y, b, cw=26, ch=30, fill="#fff", stroke=INK, size=15, colors=None):
    for i, c in enumerate(b):
        f = colors[i] if colors else fill
        s.rect(x + i * cw, y, cw, ch, fill=f, stroke=stroke, sw=1.2)
        s.text(x + i * cw + cw / 2, y + ch / 2 + 1, c, size=size, weight="bold" if c == "1" else "normal",
               color=INK if c == "1" else MUTED)
    return x + len(b) * cw


def brace(s, x1, x2, y, label, color=INK, size=13, down=True):
    d = 8 if down else -8
    s.path(f"M{x1},{y} Q{x1},{y + d} {x1 + 8},{y + d} L{(x1 + x2) / 2 - 6},{y + d} L{(x1 + x2) / 2},{y + 2 * d} "
           f"L{(x1 + x2) / 2 + 6},{y + d} L{x2 - 8},{y + d} Q{x2},{y + d} {x2},{y}", color=color, w=1.6)
    s.text((x1 + x2) / 2, y + 2 * d + (12 if down else -12), label, size=size, color=color, weight="bold")


# ---------------------------------------------------------------- 第1章
def cp01_ohm():
    s = SVG(820, 360, "オームの法則：電池・豆電球の回路")
    s.text(410, 30, "オームの法則　V ＝ I × R", size=18, weight="bold")
    L, R, T, B = 120, 520, 80, 300
    s.poly([(L, 170), (L, T), (R, T), (R, B), (L, B), (L, 210)])
    s.battery(L, 190, label="1.5 V")
    s.resistor(R, 190, length=80, label="豆電球", value="100 Ω")
    for x1, x2, y in ((200, 300, T - 18), (440, 340, B + 18)):
        s.line(x1, y, x2, y, color=BLUE, w=2.5, marker="ahB")
    s.text(250, T - 36, "電流 I", size=13, color=BLUE, weight="bold")
    s.line(L + 30, 150, L + 30, 105, color=BLUE, w=2.5, marker="ahB")
    s.box(625, 85, 180, 200, ["V ＝ 1.5 V", "R ＝ 100 Ω", "", "I ＝ V ÷ R", "＝ 1.5 ÷ 100", "＝ 0.015 A", "＝ 15 mA"],
          fill=LYEL, stroke=ORANGE, size=14)
    s.text(320, 340, "電流は電池の ＋ から出て、回路を一周して − に戻る", size=13, color=MUTED)
    save(s, "cp01_ohm.svg")


def cp02_voltage():
    s = SVG(860, 360, "スイッチと電圧の伝わり方")
    s.text(430, 28, "電圧の伝わり方：スイッチが OFF だと豆電球の電圧は 0 V", size=17, weight="bold")
    for i, on in enumerate((False, True)):
        ox = 30 + i * 420
        L, R, T, B = ox + 60, ox + 330, 90, 290
        s.text(ox + 195, 60, "スイッチ ON" if on else "スイッチ OFF", size=15, weight="bold", color=GREEN if on else RED)
        s.line(L, T, ox + 130, T); switch(s, ox + 135, ox + 185, T, on); s.line(ox + 190, T, R, T)
        s.line(R, T, R, 170); lamp(s, R, 190, on); s.line(R, 208, R, B)
        s.line(R, B, L, B); s.line(L, B, L, 206); s.battery(L, 190); s.line(L, 175, L, T)
        s.varrow(L - 38, 230, 150, "1.5 V", color=BLUE, lside="left", size=13)
        s.varrow(R + 34, 230, 150, "1.5 V" if on else "0 V", color=GREEN if on else RED, size=14)
        s.text(ox + 195, 320, "電流が流れ、豆電球にも 1.5 V" if on else "電流が流れず、豆電球は 0 V",
               size=13, color=MUTED)
        if on:
            s.line(ox + 220, T - 16, ox + 290, T - 16, color=BLUE, w=2.5, marker="ahB")
    save(s, "cp02_voltage.svg")


# ---------------------------------------------------------------- 第2章
def cp03_signal():
    s = SVG(860, 470, "電圧で 0 と 1 を送る")
    s.text(430, 28, "デジタル信号：電圧の低い／高いで 0／1 を伝える", size=17, weight="bold")
    for i, one in enumerate((False, True)):
        y = 70 + i * 150
        s.rect(40, y, 180, 110, fill=LBLUE, stroke=BLUE, rx=8); s.text(130, y + 16, "送信側", size=13, color=BLUE, weight="bold")
        s.rect(600, y, 180, 110, fill=LGREEN, stroke=GREEN, rx=8); s.text(690, y + 16, "受信側", size=13, color=GREEN, weight="bold")
        s.battery(90, y + 70); s.line(90, y + 55, 90, y + 40); s.line(90, y + 40, 130, y + 40)
        switch(s, 135, 175, y + 40, one); s.line(180, y + 40, 640, y + 40)
        s.line(90, y + 85, 90, y + 100); s.line(90, y + 100, 690, y + 100)
        s.resistor(690, y + 70, length=40, width=16); s.line(690, y + 50, 690, y + 40); s.line(690, y + 40, 640, y + 40)
        s.line(690, y + 90, 690, y + 100)
        s.varrow(400, y + 95, y + 48, "電圧 高い" if one else "電圧 低い", color=RED if one else BLUE, size=13)
        s.text(300, y + 22, "1" if one else "0", size=26, weight="bold", color=RED if one else BLUE)
        s.line(330, y + 22, 520, y + 22, dash="6 5", color=MUTED, w=1.5, marker="ahK")
        s.text(550, y + 22, "1" if one else "0", size=26, weight="bold", color=RED if one else BLUE)
    # waveform
    y0, y1 = 430, 400
    s.text(40, 415, "時間とともに", size=12, anchor="start", color=MUTED)
    pts, x = [], 150
    for b in "01101001":
        yy = y1 if b == "1" else y0
        pts += [(x, yy), (x + 70, yy)]
        s.text(x + 35, 385 if b == "1" else 450, b, size=13, weight="bold", color=RED if b == "1" else BLUE)
        x += 70
    s.poly(pts, color=PURPLE, w=2.5)
    save(s, "cp03_signal.svg")


def cp04_bits():
    s = SVG(900, 330, "ビット・ニブル・バイト・ワード")
    s.text(450, 28, "ビットのまとまりと呼び方（16 ビットの例）", size=17, weight="bold")
    b = "1011110010100011"
    x0, cw = 90, 45
    cols = [LORANGE if i == 0 else (LGREEN if i == 15 else "#fff") for i in range(16)]
    bits(s, x0, 110, b, cw=cw, ch=40, size=18, colors=cols)
    for i in range(16):
        s.text(x0 + i * cw + cw / 2, 98, str(15 - i), size=11, color=MUTED)
    s.text(x0 - 10, 98, "桁番号", size=11, anchor="end", color=MUTED)
    s.box(40, 45, 190, 36, "MSB（最上位ビット）", fill=LORANGE, stroke=ORANGE, size=13)
    s.line(110, 81, 110, 108, color=ORANGE, marker="ahO", w=2)
    s.box(670, 45, 190, 36, "LSB（最下位ビット）", fill=LGREEN, stroke=GREEN, size=13)
    s.line(x0 + 15 * cw + 22, 81, x0 + 15 * cw + 22, 108, color=GREEN, marker="ahG", w=2)
    brace(s, x0 + 12 * cw + 2, x0 + 16 * cw - 2, 156, "4 ビット ＝ 1 ニブル", color=TEAL)
    brace(s, x0 + 8 * cw + 2, x0 + 16 * cw - 2, 196, "8 ビット ＝ 1 バイト", color=BLUE)
    brace(s, x0 + 2, x0 + 16 * cw - 2, 236, "16 ビット ＝ 1 ワード ＝ 2 バイト", color=PURPLE)
    s.text(450, 308, "32 ビット：ダブルワード（ロングワード）　64 ビット：クワッドワード", size=13, color=MUTED)
    save(s, "cp04_bits.svg")


def gate(s, kind, x, y, label=True):
    """MIL 記号。x,y は本体左端・中央。出力端の座標を返す"""
    if kind == "AND":
        s.path(f"M{x},{y - 30} L{x + 30},{y - 30} A30,30 0 0 1 {x + 30},{y + 30} L{x},{y + 30} Z", fill="#fff", w=2.5)
        out = x + 60
    elif kind == "OR":
        s.path(f"M{x - 6},{y - 30} Q{x + 40},{y - 30} {x + 66},{y} Q{x + 40},{y + 30} {x - 6},{y + 30} Q{x + 12},{y} {x - 6},{y - 30} Z",
               fill="#fff", w=2.5)
        out = x + 66
    else:
        s.poly([(x, y - 26), (x, y + 26), (x + 46, y)], close=True, fill="#fff", w=2.5)
        s.circle(x + 52, y, 6, fill="#fff", stroke=INK, sw=2.5)
        out = x + 58
    return out


def cp05_gates():
    s = SVG(900, 420, "基本の論理回路 AND・OR・NOT")
    s.text(450, 28, "基本の論理回路（MIL 記号・論理式・真理値表）", size=17, weight="bold")
    specs = [("AND", "論理積", "F ＝ A・B", [("0", "0", "0"), ("0", "1", "0"), ("1", "0", "0"), ("1", "1", "1")], "両方 1 のときだけ 1", BLUE),
             ("OR", "論理和", "F ＝ A ＋ B", [("0", "0", "0"), ("0", "1", "1"), ("1", "0", "1"), ("1", "1", "1")], "どちらか 1 なら 1", GREEN),
             ("NOT", "否定", "F ＝ Ā", [("0", "1"), ("1", "0")], "0 と 1 を反転", RED)]
    for i, (k, jp, expr, rows, memo, col) in enumerate(specs):
        cx = 150 + i * 300
        s.text(cx, 65, f"{k}（{jp}）", size=16, weight="bold", color=col)
        gx, gy = cx - 30, 125
        o = gate(s, k, gx, gy)
        if k == "NOT":
            s.line(gx - 40, gy, gx, gy); s.text(gx - 48, gy, "A", size=14, anchor="end", weight="bold")
        else:
            for dy, n in ((-15, "A"), (15, "B")):
                xe = gx + (4 if k == "OR" else 0)
                s.line(gx - 40, gy + dy, xe, gy + dy); s.text(gx - 48, gy + dy, n, size=14, anchor="end", weight="bold")
        s.line(o, gy, o + 30, gy); s.text(o + 38, gy, "F", size=14, anchor="start", weight="bold")
        s.text(cx, 180, expr, size=16, weight="bold", italic=True)
        # truth table
        ncol = len(rows[0]); cw, rh = 48, 30
        tx = cx - ncol * cw / 2; ty = 205
        heads = ["A", "B", "F"] if ncol == 3 else ["A", "F"]
        for j, h in enumerate(heads):
            s.rect(tx + j * cw, ty, cw, rh, fill=LGRAY if h != "F" else LYEL, stroke=INK, sw=1.2)
            s.text(tx + j * cw + cw / 2, ty + rh / 2, h, size=14, weight="bold")
        for r, row in enumerate(rows):
            for j, v in enumerate(row):
                last = j == ncol - 1
                s.rect(tx + j * cw, ty + (r + 1) * rh, cw, rh, fill=LYEL if last else "#fff", stroke=INK, sw=1.2)
                s.text(tx + j * cw + cw / 2, ty + (r + 1.5) * rh, v, size=14, weight="bold" if last else "normal",
                       color=col if (last and v == "1") else INK)
        s.text(cx, 395, memo, size=13, color=MUTED)
    save(s, "cp05_gates.svg")


def cp06_mask():
    s = SVG(980, 420, "多数ビットの論理演算（マスクと合成）")
    s.text(490, 26, "多数ビットの論理演算：桁ごとに AND／OR をとる", size=17, weight="bold")
    cw = 26
    a = "11000000101010000001111101100100"
    m = "1" * 24 + "0" * 8
    r = "".join(str(int(p) & int(q)) for p, q in zip(a, m))
    x0 = 120
    s.text(20, 60, "AND（論理積）：マスクの 0 の桁を 0 にする", size=14, anchor="start", weight="bold", color=BLUE)
    for row, (lab, b, f) in enumerate((("A", a, "#fff"), ("マスク", m, LBLUE), ("A AND マスク", r, LYEL))):
        y = 75 + row * 36 + (8 if row == 2 else 0)
        s.text(x0 - 10, y + 15, lab, size=13, anchor="end", weight="bold")
        bits(s, x0, y, b, cw=cw, fill=f, size=14)
    s.rect(x0 + 24 * cw, 72, 8 * cw, 120, stroke=RED, sw=2, dash="6 4", rx=4)
    s.text(x0 + 28 * cw, 208, "ここが 0 になる", size=12, color=RED)
    a2 = "1011101011001010" + "0" * 16
    b2 = "0" * 16 + "1011101100101100"
    r2 = "".join(str(int(p) | int(q)) for p, q in zip(a2, b2))
    s.text(20, 230, "OR（論理和）：別々の部分を 1 つにまとめる", size=14, anchor="start", weight="bold", color=GREEN)
    for row, (lab, b, f) in enumerate((("A", a2, "#fff"), ("B", b2, "#fff"), ("A OR B", r2, LGREEN))):
        y = 245 + row * 36 + (8 if row == 2 else 0)
        s.text(x0 - 10, y + 15, lab, size=13, anchor="end", weight="bold")
        bits(s, x0, y, b, cw=cw, fill=f, size=14)
    s.text(490, 395, "AND は「必要な桁だけ取り出す」、OR は「1 を立てる・合成する」ときに使う", size=13, color=MUTED)
    save(s, "cp06_mask.svg")


# ---------------------------------------------------------------- 第3章
def cp07_div():
    s = SVG(820, 360, "10 進数から 2 進数への変換（割り算）")
    s.text(410, 28, "10 進数 → 2 進数：2 で割り続けて、余りを下から読む", size=17, weight="bold")
    steps = [(21, 10, 1), (10, 5, 0), (5, 2, 1), (2, 1, 0)]
    x, y = 90, 80
    for i, (n, q, r) in enumerate(steps):
        yy = y + i * 50
        s.text(x, yy, "2", size=18, weight="bold")
        s.path(f"M{x + 12},{yy + 16} Q{x + 22},{yy} {x + 14},{yy - 16} L{x + 90},{yy - 16}", w=2)
        s.text(x + 50, yy, str(n), size=18, weight="bold")
        s.text(x + 130, yy + 25, "…", size=16, color=MUTED)
        s.text(x + 170, yy + 25, f"余り {r}", size=15, color=RED, weight="bold", anchor="start")
    s.text(x + 50, y + 200, "1", size=18, weight="bold", color=RED)
    s.text(x + 80, y + 200, "← 最後の商（1）も読む", size=13, anchor="start", color=MUTED)
    s.line(x + 300, y + 205, x + 300, y + 12, color=RED, w=3, marker="ahR")
    s.text(x + 300, y - 10, "下から読む", size=14, color=RED, weight="bold")
    s.box(470, 90, 320, 90, ["21₍₁₀₎ ＝ 10101₍₂₎"], fill=LYEL, stroke=ORANGE, size=22, weight="bold")
    s.box(470, 200, 320, 110, ["検算：1×16 ＋ 0×8 ＋ 1×4", "＋ 0×2 ＋ 1×1 ＝ 21"], fill=LGRAY, stroke=MUTED, size=15)
    save(s, "cp07_div.svg")


def cp08_group():
    s = SVG(900, 340, "2 進数を 8 進数・16 進数に変換（区切り）")
    s.text(450, 28, "11100110₍₂₎ を下の桁から 3 桁／4 桁ずつ区切る", size=17, weight="bold")
    b = "11100110"
    cw = 40
    # octal
    x0, y = 60, 110
    s.text(x0 + 4 * cw, 70, "8 進数（3 桁ずつ）", size=15, weight="bold", color=BLUE)
    cols = [LBLUE if i < 2 else (LPURPLE if i < 5 else LBLUE) for i in range(8)]
    bits(s, x0, y, b, cw=cw, ch=40, colors=cols, size=18)
    for i, w in enumerate("21421421"):
        s.text(x0 + i * cw + cw / 2, y + 56, w, size=12, color=MUTED)
    s.text(x0 - 10, y + 56, "重み", size=12, anchor="end", color=MUTED)
    for a, bb, v, ex in ((0, 2, "3", "2＋1"), (2, 5, "4", "4"), (5, 8, "6", "4＋2")):
        brace(s, x0 + a * cw + 2, x0 + bb * cw - 2, y + 72, ex, color=BLUE, size=12)
        s.box(x0 + (a + bb) / 2 * cw - 22, y + 120, 44, 36, v, fill=LYEL, stroke=ORANGE, size=18, weight="bold")
    s.text(x0 + 4 * cw, y + 185, "→ 346₍₈₎", size=18, weight="bold", color=BLUE)
    # hex
    x0 = 500
    s.text(x0 + 4 * cw, 70, "16 進数（4 桁ずつ）", size=15, weight="bold", color=GREEN)
    cols = [LGREEN if i < 4 else LORANGE for i in range(8)]
    bits(s, x0, y, b, cw=cw, ch=40, colors=cols, size=18)
    for i, w in enumerate("84218421"):
        s.text(x0 + i * cw + cw / 2, y + 56, w, size=12, color=MUTED)
    for a, bb, v, ex in ((0, 4, "E", "8＋4＋2＝14"), (4, 8, "6", "4＋2")):
        brace(s, x0 + a * cw + 2, x0 + bb * cw - 2, y + 72, ex, color=GREEN, size=12)
        s.box(x0 + (a + bb) / 2 * cw - 22, y + 120, 44, 36, v, fill=LYEL, stroke=ORANGE, size=18, weight="bold")
    s.text(x0 + 4 * cw, y + 185, "→ E6₍₁₆₎", size=18, weight="bold", color=GREEN)
    save(s, "cp08_group.svg")


def cp09_complement():
    s = SVG(900, 380, "2 の補数で負の数を表す")
    s.text(450, 28, "−3 を 8 ビットの 2 の補数で表す", size=17, weight="bold")
    cw = 34; x0 = 330
    rows = [("① ＋3 を 2 進数で", "00000011", "#fff", None),
            ("② 0 と 1 を反転（1 の補数）", "11111100", LBLUE, "反転"),
            ("③ 1 を足す（2 の補数）", "11111101", LYEL, "＋1")]
    for i, (lab, b, f, op) in enumerate(rows):
        y = 70 + i * 62
        s.text(x0 - 20, y + 15, lab, size=14, anchor="end", weight="bold")
        cols = [LRED if (j == 0 and i == 2) else f for j in range(8)]
        bits(s, x0, y, b, cw=cw, colors=cols, size=16)
        if op:
            s.line(x0 + 8 * cw + 30, y - 30, x0 + 8 * cw + 30, y + 8, color=PURPLE, marker="ahP", w=2)
            s.text(x0 + 8 * cw + 42, y - 12, op, size=13, anchor="start", color=PURPLE, weight="bold")
    s.text(x0 + 17, 270, "↑ 符号ビット 1 ＝ 負", size=13, anchor="start", color=RED, weight="bold")
    s.box(40, 295, 400, 70, ["検算：11111101 ＋ 00000011", "＝ 1 00000000（9 桁目は捨てる）→ 0"], fill=LGRAY, stroke=MUTED, size=14)
    s.box(470, 295, 400, 70, ["8 ビット符号付き：−128 〜 ＋127", "最上位ビットが 0 なら正、1 なら負"], fill=LORANGE, stroke=ORANGE, size=14)
    save(s, "cp09_complement.svg")


def cp10_shift():
    s = SVG(900, 350, "シフト演算と数値の変化")
    s.text(450, 28, "2 進数のシフト：左へ 1 桁で 2 倍、右へ 1 桁で 1/2", size=17, weight="bold")
    cw = 34; x0 = 250
    rows = [("元の値", "00101000", "40", None),
            ("左へ 1 桁", "01010000", "80", "×2"),
            ("左へ 2 桁", "10100000", "160", "×4"),
            ("右へ 1 桁", "00010100", "20", "×1/2")]
    for i, (lab, b, v, op) in enumerate(rows):
        y = 60 + i * 62
        s.text(x0 - 20, y + 15, lab, size=15, anchor="end", weight="bold")
        bits(s, x0, y, b, cw=cw, fill=LGRAY if i else "#fff", size=16)
        s.text(x0 + 8 * cw + 30, y + 15, f"＝ {v}₍₁₀₎", size=17, anchor="start", weight="bold", color=BLUE)
        if op:
            col = GREEN if "/" not in op else ORANGE
            s.text(x0 + 8 * cw + 160, y + 15, op, size=17, anchor="start", weight="bold", color=col)
            if "/" in op:
                s.line(x0 + 60, y + 44, x0 + 200, y + 44, color=col, marker="ahO", w=2)
            else:
                s.line(x0 + 200, y + 44, x0 + 60, y + 44, color=col, marker="ahG", w=2)
    s.text(450, 332, "10 進数のシフトなら 1 桁で 10 倍・1/10 倍。基数ぶん倍になる", size=13, color=MUTED)
    save(s, "cp10_shift.svg")


def cp11_float():
    s = SVG(940, 400, "単精度浮動小数点数の形式")
    s.text(470, 26, "単精度浮動小数点数（32 ビット）：14.75 を表す", size=17, weight="bold")
    x0, y0 = 60, 70
    s.rect(x0, y0, 30, 40, fill=LRED, stroke=INK); s.text(x0 + 15, y0 + 20, "s", size=15, weight="bold")
    s.rect(x0 + 30, y0, 8 * 22, 40, fill=LBLUE, stroke=INK); s.text(x0 + 30 + 88, y0 + 20, "指数部 e（8）", size=14, weight="bold")
    s.rect(x0 + 206, y0, 23 * 26, 40, fill=LGREEN, stroke=INK); s.text(x0 + 206 + 299, y0 + 20, "仮数部 m（23）", size=14, weight="bold")
    s.text(x0 + 15, y0 + 56, "符号（1）", size=11, color=MUTED)
    s.box(560, 130, 360, 70, ["値 ＝ (−1)ˢ × 2^(e−127) × (1.m)", "指数部は 127 を足して記録（バイアス）"], fill=LYEL, stroke=ORANGE, size=14)
    steps = ["① 14.75 ＝ 1110.11₍₂₎（0.75 ＝ 0.5 ＋ 0.25）",
             "② 1.11011 × 2³ に正規化（先頭の 1. は記録しない）",
             "③ e ＝ 3 ＋ 127 ＝ 130 ＝ 10000010₍₂₎",
             "④ m ＝ 11011 のあとを 0 で埋める（23 ビット）"]
    for i, t in enumerate(steps):
        s.text(60, 150 + i * 30, t, size=14, anchor="start")
    y = 300
    s.text(60, y - 18, "結果", size=13, anchor="start", weight="bold")
    bits(s, 60, y, "0", cw=22, fill=LRED, size=13)
    bits(s, 82, y, "10000010", cw=22, fill=LBLUE, size=13)
    bits(s, 258, y, "11011000000000000000000", cw=22, fill=LGREEN, size=13)
    s.text(470, 360, "16 進数でまとめると 0x416C0000", size=15, weight="bold", color=PURPLE)
    s.text(470, 385, "倍精度（64 ビット）は 符号 1 ＋ 指数 11（バイアス 1023）＋ 仮数 52", size=13, color=MUTED)
    save(s, "cp11_float.svg")


# ---------------------------------------------------------------- 第4章
def cp12_units():
    s = SVG(900, 330, "コンピュータの 5 大装置")
    s.text(450, 26, "コンピュータの 5 大装置と、データ・制御の流れ", size=17, weight="bold")
    s.rect(300, 60, 300, 120, fill=LPURPLE, stroke=PURPLE, rx=12, dash="6 4")
    s.text(450, 76, "CPU（中央処理装置）", size=13, color=PURPLE, weight="bold")
    s.box(320, 90, 120, 70, ["制御装置"], fill="#fff", stroke=PURPLE, size=15, weight="bold")
    s.box(460, 90, 120, 70, ["演算装置"], fill="#fff", stroke=PURPLE, size=15, weight="bold")
    s.box(290, 220, 320, 70, ["記憶装置", "主記憶（メモリ）・補助記憶（SSD/HDD）"], fill=LBLUE, stroke=BLUE, size=14)
    s.box(40, 220, 200, 70, ["入力装置", "キーボード・マウス"], fill=LGREEN, stroke=GREEN, size=14)
    s.box(660, 220, 200, 70, ["出力装置", "ディスプレイ・プリンタ"], fill=LORANGE, stroke=ORANGE, size=14)
    s.line(240, 255, 288, 255, color=BLUE, w=3, marker="ahB")
    s.line(612, 255, 658, 255, color=BLUE, w=3, marker="ahB")
    s.line(500, 218, 500, 162, color=BLUE, w=3, marker="ahB")
    s.line(540, 162, 540, 218, color=BLUE, w=3, marker="ahB")
    s.line(318, 125, 140, 125, color=RED, w=2, dash="6 4"); s.line(140, 125, 140, 218, color=RED, w=2, dash="6 4", marker="ahR")
    s.line(582, 140, 760, 140, color=RED, w=2, dash="6 4"); s.line(760, 140, 760, 218, color=RED, w=2, dash="6 4", marker="ahR")
    s.line(360, 162, 360, 218, color=RED, w=2, dash="6 4", marker="ahR")
    s.line(440, 112, 458, 112, color=RED, w=2, dash="6 4", marker="ahR")
    s.line(100, 312, 140, 312, color=BLUE, w=3); s.text(148, 312, "データの流れ", size=12, anchor="start")
    s.line(280, 312, 320, 312, color=RED, w=2, dash="6 4"); s.text(328, 312, "制御信号（命令）", size=12, anchor="start")
    save(s, "cp12_units.svg")


def cp13_mobo():
    s = SVG(920, 420, "マザーボードと接続される部品")
    s.text(460, 26, "マザーボード：部品どうしをつなぐ土台の基板", size=17, weight="bold")
    s.rect(300, 70, 330, 290, fill="#e7f5ec", stroke=GREEN, sw=2.5, rx=10)
    s.text(465, 90, "マザーボード", size=14, color=GREEN, weight="bold")
    s.box(410, 120, 110, 80, ["CPU", "ソケット"], fill="#fff", stroke=INK, size=14, weight="bold")
    for i in range(2):
        s.rect(560 + i * 22, 110, 12, 120, fill=LBLUE, stroke=BLUE, sw=1.5)
    s.text(582, 245, "メモリ", size=12, color=BLUE, weight="bold")
    s.box(320, 120, 70, 80, ["チップ", "セット"], fill=LGRAY, stroke=MUTED, size=12)
    for i in range(3):
        s.rect(330, 240 + i * 28, 200, 10, fill="#d1d5db", stroke=MUTED, sw=1)
    s.text(430, 335, "拡張スロット（PCI Express）", size=11, color=MUTED)
    s.rect(300, 110, 14, 220, fill="#9ca3af", stroke=INK, sw=1)
    # rear I/O
    ios = ["USB", "HDMI", "DVI / VGA（映像）", "LAN", "オーディオ", "PS/2（キーボード・マウス）"]
    for i, t in enumerate(ios):
        y = 100 + i * 42
        s.box(40, y - 15, 210, 30, t, fill=LORANGE, stroke=ORANGE, size=12)
        s.line(250, y, 298, y, color=ORANGE, w=2, marker="ahO")
    s.text(145, 70, "背面の端子（入出力）", size=13, weight="bold", color=ORANGE)
    parts = [("CPU", 160), ("メモリ", 210), ("SSD / HDD", 260), ("光学ドライブ", 300), ("電源ユニット", 340)]
    for t, y in parts:
        s.box(720, y - 15, 170, 30, t, fill=LBLUE, stroke=BLUE, size=12)
        s.line(718, y, 632, y, color=BLUE, w=2, marker="ahB")
    s.text(805, 125, "取り付ける部品", size=13, weight="bold", color=BLUE)
    s.text(460, 395, "CPU・メモリ・記憶装置・電源がマザーボードを通して信号と電力をやり取りする", size=13, color=MUTED)
    save(s, "cp13_mobo.svg")


if __name__ == "__main__":
    for f in (cp01_ohm, cp02_voltage, cp03_signal, cp04_bits, cp05_gates, cp06_mask, cp07_div, cp08_group,
              cp09_complement, cp10_shift, cp11_float, cp12_units, cp13_mobo):
        f()
