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


# ---------------------------------------------------------------- 第4章（追加）
def cp14_flow():
    s = SVG(960, 530, "処理の流れ（例）")
    s.text(480, 24, "処理の流れの例：キーボードの値を計算してディスプレイに出す", size=17, weight="bold")
    s.rect(250, 60, 380, 170, fill=LPURPLE, stroke=PURPLE, rx=12, dash="6 4")
    s.text(290, 78, "CPU", size=14, color=PURPLE, weight="bold")
    s.box(280, 110, 140, 56, "制御装置", fill="#fff", stroke=PURPLE, size=15, weight="bold")
    s.box(470, 110, 140, 56, "演算装置", fill="#fff", stroke=PURPLE, size=15, weight="bold")
    s.box(250, 330, 380, 60, "主記憶装置（メモリ）", fill=LBLUE, stroke=BLUE, size=15, weight="bold")
    s.box(40, 330, 150, 60, "入力装置", fill=LGREEN, stroke=GREEN, size=15, weight="bold")
    s.box(700, 330, 150, 60, "出力装置", fill=LORANGE, stroke=ORANGE, size=15, weight="bold")
    def lab(x, y, t, c):
        s.circle(x, y, 12, fill="#fff", stroke=c, sw=1.8); s.text(x, y + 1, t, size=12, color=c, weight="bold")
    C, D = RED, BLUE
    # control (dashed red)
    s.line(300, 168, 300, 328, color=C, w=2, dash="6 4", marker="ahR"); lab(285, 250, "1", C); lab(285, 285, "5", C)
    s.line(280, 138, 115, 138, color=C, w=2, dash="6 4"); s.line(115, 138, 115, 328, color=C, w=2, dash="6 4", marker="ahR"); lab(100, 230, "3", C)
    s.line(422, 130, 468, 130, color=C, w=2, dash="6 4", marker="ahR"); lab(445, 100, "7", C)
    s.line(360, 108, 360, 50); s.items.pop()
    s.line(400, 108, 400, 50, color=C, w=2, dash="6 4"); s.line(400, 50, 775, 50, color=C, w=2, dash="6 4")
    s.line(775, 50, 775, 328, color=C, w=2, dash="6 4", marker="ahR"); lab(790, 200, "10", C)
    s.line(340, 168, 340, 328, color=C, w=2, dash="6 4", marker="ahR"); lab(355, 300, "8", C)
    # data (blue)
    s.line(380, 328, 380, 170, color=D, w=3, marker="ahB"); lab(396, 250, "2", D)
    s.line(192, 360, 248, 360, color=D, w=3, marker="ahB"); lab(220, 342, "4", D)
    s.line(580, 328, 580, 170, color=D, w=3, marker="ahB"); lab(596, 250, "6", D)
    s.line(520, 170, 520, 328, color=D, w=3, marker="ahB"); lab(505, 250, "9", D)
    s.line(632, 360, 698, 360, color=D, w=3, marker="ahB"); lab(665, 342, "11", D)
    steps = ["① メモリから命令を読む指示", "② メモリから命令を読む", "③ キーボード入力を指示", "④ キーボードからデータを入力",
             "⑤ メモリからデータを読む指示", "⑥ メモリからデータを読む", "⑦ 演算を指示", "⑧ 結果の保存を指示",
             "⑨ 演算結果をメモリに保存", "⑩ 表示を指示", "⑪ ディスプレイに結果を表示"]
    for i, t in enumerate(steps):
        x = 40 + (i % 4) * 225; y = 420 + (i // 4) * 26
        s.text(x, y, t, size=12, anchor="start", color=RED if i in (0, 2, 4, 6, 7, 9) else BLUE)
    s.line(600, 500, 640, 500, color=C, w=2, dash="6 4"); s.text(648, 500, "制御の流れ", size=12, anchor="start")
    s.line(760, 500, 800, 500, color=D, w=3); s.text(808, 500, "データの流れ", size=12, anchor="start")
    save(s, "cp14_flow.svg")


def cp15_bus():
    s = SVG(940, 440, "CPU とバスの構成（Intel 80486 の例）")
    s.text(470, 26, "CPU・メモリ・入出力をつなぐ 3 種類のバス（Intel 80486 の例）", size=17, weight="bold")
    s.box(40, 70, 70, 300, ["C", "P", "U"], fill=LPURPLE, stroke=PURPLE, size=18, weight="bold")
    for i in range(4):
        s.line(110, 80 + i * 6, 880, 80 + i * 6, color=ORANGE, w=1.6)
        s.line(110, 340 + i * 6, 880, 340 + i * 6, color=BLUE, w=1.6)
    s.line(110, 130, 600, 130, color=TEAL, w=2.5); s.line(110, 136, 600, 136, color=TEAL, w=2.5)
    s.text(600, 66, "アドレスバス（32 本：A0〜A31）　CPU → 相手の一方向", size=13, color=ORANGE, weight="bold")
    s.text(560, 385, "データバス（32 本：D0〜D31）　双方向", size=13, color=BLUE, weight="bold")
    s.text(390, 122, "I/O アドレスバス（16 本）", size=12, color=TEAL, weight="bold")
    s.box(270, 170, 130, 130, ["メモリ"], fill=LBLUE, stroke=BLUE, size=16, weight="bold")
    s.line(310, 98, 310, 168, color=ORANGE, w=2, marker="ahO")
    s.line(350, 338, 350, 302, color=BLUE, w=2, marker="ahB"); s.line(370, 302, 370, 338, color=BLUE, w=2, marker="ahB")
    s.box(520, 170, 110, 130, ["入出力", "ポート"], fill=LGRAY, stroke=MUTED, size=15, weight="bold")
    s.line(560, 138, 560, 168, color=TEAL, w=2, marker="ahK")
    s.line(570, 338, 570, 302, color=BLUE, w=2, marker="ahB"); s.line(590, 302, 590, 338, color=BLUE, w=2, marker="ahB")
    devs = ["ディスプレイ", "記憶装置（HDD）", "キーボード", "マウス"]
    for i, d in enumerate(devs):
        y = 180 + i * 30
        s.line(630, y, 680, y); s.box(680, y - 12, 34, 24, "IF", fill="#fff", stroke=INK, size=11, weight="bold")
        s.line(714, y, 740, y); s.text(748, y, d, size=12, anchor="start")
    pts = []; x = 180
    for k in range(10):
        pts += [(x, 420), (x, 405), (x + 12, 405), (x + 12, 420), (x + 24, 420)]; x += 24
    s.poly(pts, color=INK, w=1.8); s.text(170, 412, "クロック", size=12, anchor="end", weight="bold")
    s.text(640, 412, "IF ＝ インタフェース（装置ごとの接続回路）", size=12, color=MUTED)
    save(s, "cp15_bus.svg")


def cp16_memory():
    s = SVG(900, 400, "メモリの種類")
    s.text(450, 26, "メモリの種類：RAM（揮発性）と ROM（不揮発性）", size=17, weight="bold")
    s.box(40, 180, 100, 44, "メモリ", fill=LGRAY, stroke=INK, size=16, weight="bold")
    s.box(220, 90, 100, 44, "RAM", fill=LBLUE, stroke=BLUE, size=16, weight="bold")
    s.box(220, 270, 100, 44, "ROM", fill=LORANGE, stroke=ORANGE, size=16, weight="bold")
    s.text(270, 152, "電源を切ると消える（揮発性）", size=12, color=BLUE)
    s.text(270, 332, "電源を切っても消えない（不揮発性）", size=12, color=ORANGE)
    s.poly([(140, 202), (180, 202), (180, 112), (218, 112)]); s.poly([(180, 202), (180, 292), (218, 292)])
    items = [(70, "DRAM", "主記憶に使う。安価で大容量。リフレッシュが必要", BLUE, LBLUE),
             (125, "SRAM", "キャッシュメモリ。高速だが高価。リフレッシュ不要", BLUE, LBLUE),
             (215, "マスク ROM", "製造時に書き込み、あとから書き換えできない", ORANGE, LORANGE),
             (270, "EPROM", "紫外線で消去して書き換えできる", ORANGE, LORANGE),
             (325, "EEPROM", "電気で消去・書き換えできる（フラッシュメモリの仲間）", ORANGE, LORANGE)]
    for y, n, d, c, f in items:
        s.box(390, y - 20, 120, 40, n, fill=f, stroke=c, size=14, weight="bold")
        s.text(525, y, d, size=12, anchor="start")
        src = 112 if c == BLUE else 292
        s.poly([(320, src), (355, src), (355, y), (388, y)], w=2)
    s.text(450, 385, "RAM：Random Access Memory　ROM：Read Only Memory　SRAM：Static RAM　DRAM：Dynamic RAM", size=11, color=MUTED)
    save(s, "cp16_memory.svg")


def cp17_hierarchy():
    s = SVG(860, 400, "記憶装置の速度と容量（記憶階層）")
    s.text(430, 26, "記憶階層：上ほど高速・小容量・高価、下ほど低速・大容量・安価", size=17, weight="bold")
    levels = [("レジスタ（CPU 内）", "数百バイト", LPURPLE, PURPLE), ("キャッシュメモリ（SRAM）", "数 MB", LBLUE, BLUE),
              ("主記憶（DRAM）", "数 GB〜数十 GB", LGREEN, GREEN), ("ディスクキャッシュ", "主記憶の一部など", LYEL, ORANGE),
              ("補助記憶（SSD・HDD）", "数百 GB〜数 TB", LORANGE, ORANGE)]
    cx = 430
    for i, (n, cap, f, c) in enumerate(levels):
        y = 60 + i * 62; hw = 90 + i * 55
        s.poly([(cx - hw, y + 52), (cx - hw + 25, y), (cx + hw - 25, y), (cx + hw, y + 52)], close=True, fill=f, color=c, w=2)
        s.text(cx, y + 20, n, size=14, weight="bold"); s.text(cx, y + 39, cap, size=12, color=MUTED)
    s.line(60, 360, 60, 70, color=RED, w=4, marker="ahR"); s.text(78, 70, "高速", size=14, anchor="start", color=RED, weight="bold")
    s.text(78, 355, "低速", size=13, anchor="start", color=MUTED)
    s.line(800, 70, 800, 360, color=BLUE, w=4, marker="ahB"); s.text(782, 355, "大容量", size=14, anchor="end", color=BLUE, weight="bold")
    s.text(782, 75, "小容量", size=13, anchor="end", color=MUTED)
    s.text(430, 385, "よく使うデータを上の段にコピーしておき、速さと容量を両立させる", size=13, color=MUTED)
    save(s, "cp17_hierarchy.svg")


# ---------------------------------------------------------------- 第5章
def cp18_lang():
    s = SVG(920, 380, "プログラミング言語の段階")
    s.text(460, 26, "同じ「1 ＋ 1」を 3 つの言語で書く（x86 の例）", size=17, weight="bold")
    cols = [("高級言語（C 言語）", ["int a = 1;", "a = a + 1;"], LGREEN, GREEN, "人が読みやすい"),
            ("アセンブリ言語", ["mov eax, 1", "add eax, 1"], LBLUE, BLUE, "命令に名前をつけた"),
            ("機械語（16 進数）", ["B8 01 00 00 00", "83 C0 01"], LGRAY, INK, "CPU が直接実行")]
    for i, (t, lines, f, c, memo) in enumerate(cols):
        x = 40 + i * 300
        s.text(x + 120, 70, t, size=15, weight="bold", color=c)
        s.rect(x, 85, 240, 110, fill=f, stroke=c, rx=8)
        for j, l in enumerate(lines):
            s.add(f'<text x="{x + 20}" y="{125 + j * 34}" font-size="16" font-family="monospace" fill="{INK}" dominant-baseline="middle">{l}</text>')
        s.text(x + 120, 215, memo, size=12, color=MUTED)
        if i < 2:
            s.line(x + 245, 140, x + 295, 140, color=PURPLE, w=3, marker="ahP")
    s.text(325, 120, "コンパイラ", size=11, color=PURPLE, weight="bold")
    s.text(625, 120, "アセンブラ", size=11, color=PURPLE, weight="bold")
    s.text(460, 260, "機械語は 2 進数で書くと：10111000 00000001 00000000 00000000 00000000 …", size=13)
    s.rect(140, 290, 640, 60, fill=LYEL, stroke=ORANGE, rx=10)
    s.text(460, 310, "mov eax, 1 ：レジスタ eax に 1 を入れる", size=13, weight="bold")
    s.text(460, 333, "add eax, 1 ：eax に 1 を足す（結果 eax ＝ 2）", size=13, weight="bold")
    save(s, "cp18_lang.svg")


def cp19_compile():
    s = SVG(920, 360, "コンパイラとインタプリタ")
    s.text(460, 26, "コンパイラは「まとめて翻訳」、インタプリタは「1 行ずつ翻訳して実行」", size=17, weight="bold")
    s.text(40, 70, "コンパイラ方式（C 言語など）", size=15, anchor="start", weight="bold", color=BLUE)
    s.box(40, 90, 160, 70, ["ソース", "プログラム"], fill="#fff", stroke=INK, size=14)
    s.line(202, 125, 258, 125, color=BLUE, w=3, marker="ahB")
    s.box(260, 90, 150, 70, ["コンパイラ", "（一括翻訳）"], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    s.line(412, 125, 468, 125, color=BLUE, w=3, marker="ahB")
    s.box(470, 90, 160, 70, ["実行ファイル", "（機械語）"], fill=LGRAY, stroke=INK, size=14)
    s.line(632, 125, 688, 125, color=BLUE, w=3, marker="ahB")
    s.box(690, 90, 190, 70, ["実行（何度でも", "翻訳なしで速い）"], fill=LGREEN, stroke=GREEN, size=14)
    s.text(40, 205, "インタプリタ方式（Python など）", size=15, anchor="start", weight="bold", color=ORANGE)
    s.box(40, 225, 160, 100, ["1 行目", "2 行目", "3 行目 …"], fill="#fff", stroke=INK, size=14)
    s.line(202, 275, 258, 275, color=ORANGE, w=3, marker="ahO")
    s.box(260, 240, 200, 70, ["インタプリタ", "1 行ずつ翻訳 → 実行"], fill=LORANGE, stroke=ORANGE, size=14, weight="bold")
    s.path("M460,260 C540,220 540,330 460,290", color=ORANGE, w=2.5, marker="ahO")
    s.text(560, 275, "くり返す", size=13, anchor="start", color=ORANGE, weight="bold")
    s.box(660, 240, 220, 70, ["エラーの行ですぐ止まる", "→ 試しやすい"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "cp19_compile.svg")


# ---------------------------------------------------------------- 第6章
def cp20_codes():
    s = SVG(980, 440, "文字コードによるバイト列の違い")
    s.text(490, 26, "「abcあいう＋改行」を文字コードごとに 16 進数で表す", size=17, weight="bold")
    rows = [("シフト JIS", ["61", "62", "63", "82 A0", "82 A2", "82 A4", "0A"], None),
            ("JIS（ISO-2022-JP）", ["61", "62", "63", "1B 24 42", "24 22", "24 24", "24 26", "1B 28 42", "0A"], (3, 7)),
            ("EUC-JP", ["61", "62", "63", "A4 A2", "A4 A4", "A4 A6", "0A"], None),
            ("UTF-8", ["61", "62", "63", "E3 81 82", "E3 81 84", "E3 81 86", "0A"], None),
            ("UTF-16", ["00 61", "00 62", "00 63", "30 42", "30 44", "30 46", "00 0A"], None)]
    chars = {7: ["a", "b", "c", "あ", "い", "う", "LF"], 9: ["a", "b", "c", "ESC $ B", "あ", "い", "う", "ESC ( B", "LF"]}
    for r, (name, cells, esc) in enumerate(rows):
        y = 60 + r * 70
        s.text(30, y + 22, name, size=14, anchor="start", weight="bold")
        x = 220
        for k, c in enumerate(cells):
            w = 22 + 26 * len(c.split())
            isesc = esc and k in esc
            jp = chars[len(cells)][k] in "あいう"
            f = LRED if isesc else (LYEL if jp else ("#fff" if chars[len(cells)][k] != "LF" else LGRAY))
            s.rect(x, y, w, 28, fill=f, stroke=INK, sw=1.2)
            s.add(f'<text x="{x + w / 2}" y="{y + 15}" font-size="13" font-family="monospace" text-anchor="middle" fill="{INK}" dominant-baseline="middle">{c}</text>')
            s.text(x + w / 2, y + 44, chars[len(cells)][k], size=12, color=RED if isesc else MUTED)
            x += w
    s.text(490, 425, "英数字は ASCII と同じ値（UTF-16 以外）。ひらがな 1 文字の長さは 2 バイト（UTF-8 は 3 バイト）。赤はエスケープシーケンス", size=12, color=MUTED)
    save(s, "cp20_codes.svg")


def cp21_textfile():
    s = SVG(960, 380, "テキストファイルの処理と文字化け")
    s.text(480, 26, "テキストファイルは文字コードの並び：解釈を間違えると文字化け", size=17, weight="bold")
    s.rect(30, 70, 270, 120, fill=LGRAY, stroke=INK, rx=8)
    s.text(165, 88, "ファイルの中身（16 進数）", size=13, weight="bold")
    for i, t in enumerate(["68 65 6C 6C 6F", "1B 24 42 24 33 24 73", "24 4B 24 41 24 4F", "1B 28 42"]):
        s.add(f'<text x="50" y="{115 + i * 22}" font-size="13" font-family="monospace" fill="{INK}" dominant-baseline="middle">{t}</text>')
    s.line(302, 130, 358, 130, color=BLUE, w=3, marker="ahB"); s.text(330, 115, "読み込み", size=12, color=BLUE)
    s.box(360, 90, 200, 80, ["テキストエディタ", "（ソフトウェア）"], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    s.line(562, 110, 640, 90, color=GREEN, w=3, marker="ahG"); s.line(562, 150, 640, 170, color=RED, w=3, marker="ahR")
    s.box(645, 60, 290, 60, ["JIS として読む → hello こんにちは"], fill=LGREEN, stroke=GREEN, size=14, weight="bold")
    s.box(645, 140, 290, 60, ["別のコードで読む → hello$3$s$K$A$O"], fill=LRED, stroke=RED, size=14, weight="bold")
    s.text(790, 215, "文字化け", size=14, color=RED, weight="bold")
    s.box(30, 250, 900, 100, ["① ファイルの中身は 0／1 の並び（文字コード）にすぎない",
                              "② ソフトウェアが「どの文字コードか」を決めて文字に置き換え、画面に表示する",
                              "③ 書いたときと違う文字コードで読むと、正しい文字にならない（文字化け）"],
          fill="#fff", stroke=MUTED, size=14)
    save(s, "cp21_textfile.svg")


# ---------------------------------------------------------------- 第7章
def cp22_layers():
    s = SVG(900, 380, "ソフトウェアの階層")
    s.text(450, 26, "ソフトウェアの階層：OS がハードウェアとアプリケーションの間に入る", size=17, weight="bold")
    s.box(120, 60, 360, 56, "応用ソフトウェア（アプリケーション）", fill=LGREEN, stroke=GREEN, size=15, weight="bold")
    s.rect(120, 140, 360, 150, fill=LGRAY, stroke=MUTED, rx=10)
    s.text(300, 158, "システムソフトウェア", size=13, color=MUTED, weight="bold")
    s.box(140, 175, 320, 44, "ミドルウェア", fill=LYEL, stroke=ORANGE, size=14, weight="bold")
    s.box(140, 230, 320, 48, "基本ソフトウェア（OS）", fill=LBLUE, stroke=BLUE, size=15, weight="bold")
    s.box(120, 310, 360, 50, "ハードウェア", fill=LPURPLE, stroke=PURPLE, size=15, weight="bold")
    for x1, y1, y2 in ((180, 118, 228), (420, 118, 173), (300, 280, 308)):
        s.line(x1, y1, x1, y2, color=INK, w=2.5, marker="ahK", start_marker="ahK")
    notes = [(88, "Web ブラウザ、ワープロ、表計算"), (197, "データベース管理システム、開発支援ツールなど"),
             (254, "Windows・Linux・macOS など＋サービスプログラム"), (335, "CPU・メモリ・ディスク・周辺機器")]
    for y, t in notes:
        s.line(482, y, 520, y, color=MUTED, w=1.5, dash="4 4"); s.text(528, y, t, size=13, anchor="start")
    save(s, "cp22_layers.svg")


def cp23_os_roles():
    s = SVG(920, 360, "OS の役割")
    s.text(460, 26, "OS の役割：時分割で共有し、ハードウェアの違いを隠す", size=17, weight="bold")
    s.text(220, 60, "① TSS（タイムシェアリング）", size=15, weight="bold", color=BLUE)
    s.box(150, 150, 140, 70, ["CPU を", "時分割で使う"], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    for i, (x, y, ex, ey) in enumerate(((60, 90, 170, 148), (60, 270, 170, 222), (380, 180, 292, 185))):
        s.box(x - 20, y - 18, 90, 36, f"利用者 {'ABC'[i]}", fill="#fff", stroke=INK, size=12)
        s.line(x + 70 if x < 200 else x - 22, y, ex, ey, color=MUTED, w=1.5, dash="4 4")
    pts = []
    for k, c in enumerate("ABCABCAB"):
        col = (RED, GREEN, ORANGE)["ABC".index(c)]
        s.rect(40 + k * 45, 315, 45, 24, fill="#fff", stroke=col, sw=2)
        s.text(62 + k * 45, 328, c, size=12, color=col, weight="bold")
    s.text(220, 302, "短い時間で切り替えるので、同時に使っているように見える", size=11, color=MUTED)
    s.text(690, 60, "② ハードウェアの違いを吸収", size=15, weight="bold", color=GREEN)
    for i, wave in enumerate(("M0,0 L10,-10 L20,0 L30,-10 L40,0", "M0,0 L0,-10 L15,-10 L15,0 L30,0 L30,-10 L40,-10", "M0,0 L10,0 L10,-10 L20,-10 L30,0 L40,-10")):
        x = 530 + i * 125
        s.box(x, 85, 100, 50, "アプリ", fill=LGREEN, stroke=GREEN, size=13, weight="bold")
        s.box(x, 150, 100, 50, "OS", fill=LBLUE, stroke=BLUE, size=13, weight="bold")
        s.rect(x, 215, 100, 50, fill=LPURPLE, stroke=PURPLE, rx=10); s.text(x + 50, 232, "HW", size=13, weight="bold")
        s.add(f'<path transform="translate({x + 30},{258})" d="{wave}" stroke="{PURPLE}" stroke-width="2" fill="none"/>')
        s.line(x + 50, 137, x + 50, 148, w=2)
        s.line(x + 50, 202, x + 50, 213, w=2)
    s.text(690, 290, "ハードウェアが違っても、OS が同じ形で", size=12, color=MUTED)
    s.text(690, 308, "アプリに見せるので、アプリはそのまま動く", size=12, color=MUTED)
    save(s, "cp23_os_roles.svg")


def tree(s, nodes, edges, files):
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a][:2], nodes[b][:2]
        s.line(x1, y1 + 14, x2, y2 - 14, color=MUTED, w=1.6)
    for k, (x, y, label) in nodes.items():
        w = 14 + 9 * len(label)
        if k in files:
            s.path(f"M{x - w / 2 + 10},{y - 14} L{x + w / 2},{y - 14} L{x + w / 2},{y + 14} L{x - w / 2},{y + 14} L{x - w / 2},{y - 4} Z",
                   fill=LYEL, color=ORANGE, w=1.6)
        else:
            s.rect(x - w / 2, y - 14, w, 28, fill=LBLUE, stroke=BLUE, sw=1.6, rx=4)
        s.add(f'<text x="{x}" y="{y + 1}" font-size="13" font-family="monospace" text-anchor="middle" fill="{INK}" dominant-baseline="middle">{label}</text>')


def cp24_unix():
    s = SVG(900, 400, "UNIX／Linux のファイル構造")
    s.text(450, 26, "UNIX／Linux：ルート「/」から始まる 1 本の木", size=17, weight="bold")
    n = {"r": (450, 70, "/"), "etc": (150, 150, "etc"), "usr": (310, 150, "usr"), "home": (470, 150, "home"),
         "lib": (630, 150, "lib"), "bin": (760, 150, "bin"),
         "pw": (90, 230, "passwd"), "sh": (210, 230, "shadow"), "loc": (310, 230, "local"),
         "abe": (420, 230, "abe"), "ki": (540, 230, "kishida"), "usa": (480, 310, "usa"), "ch": (610, 310, "china"),
         "an": (480, 370, "anpo"), "ec": (610, 370, "economy")}
    e = [("r", k) for k in ("etc", "usr", "home", "lib", "bin")] + [("etc", "pw"), ("etc", "sh"), ("usr", "loc"),
         ("home", "abe"), ("home", "ki"), ("ki", "usa"), ("ki", "ch"), ("usa", "an"), ("ch", "ec")]
    tree(s, n, e, {"pw", "sh", "an", "ec"})
    s.box(690, 220, 190, 100, ["絶対パスの例", "/home/kishida/", "china/economy"], fill=LGRAY, stroke=MUTED, size=13)
    s.rect(40, 340, 30, 20, fill=LBLUE, stroke=BLUE, rx=4); s.text(78, 350, "ディレクトリ", size=12, anchor="start")
    s.path("M50,370 L70,370 L70,390 L40,390 L40,380 Z", fill=LYEL, color=ORANGE, w=1.5); s.text(78, 380, "ファイル", size=12, anchor="start")
    save(s, "cp24_unix.svg")


def cp25_windows():
    s = SVG(900, 380, "Windows のファイル構造")
    s.text(450, 26, "Windows：ドライブ（C:、D:）ごとに木がある", size=17, weight="bold")
    n = {"c": (300, 75, "C:\\"), "pf": (130, 160, "Program Files"), "win": (300, 160, "Windows"), "usa": (450, 160, "usa"),
         "ja": (70, 245, "Java"), "my": (190, 245, "MySQL"), "s32": (300, 245, "System32"), "an": (410, 245, "anpo"),
         "tr": (500, 245, "trade"), "d": (720, 75, "D:\\"), "ch": (720, 160, "china"), "tw": (660, 245, "taiwan"),
         "ec": (790, 245, "economy")}
    e = [("c", "pf"), ("c", "win"), ("c", "usa"), ("pf", "ja"), ("pf", "my"), ("win", "s32"), ("usa", "an"), ("usa", "tr"),
         ("d", "ch"), ("ch", "tw"), ("ch", "ec")]
    tree(s, n, e, {"an", "tr", "ec"})
    s.text(300, 50, "C ドライブ", size=13, color=BLUE, weight="bold"); s.text(720, 50, "D ドライブ", size=13, color=BLUE, weight="bold")
    s.box(140, 295, 620, 60, ["絶対パスの例：C:\\usa\\trade　D:\\china\\economy",
                              "区切りの「\\」は日本語環境では「¥」と表示されることがある"], fill=LGRAY, stroke=MUTED, size=13)
    save(s, "cp25_windows.svg")


def timeline(s, y, items, x0=60, x1=950):
    """横向きの年表。items は (時期, [枠内の行], 枠の色, 線の色)。"""
    s.line(x0, y, x1, y, color=MUTED, w=3, marker="ah")
    n = len(items)
    step = (x1 - x0 - 40) / n
    bw = min(200, step - 16)
    for i, (when, lines, fill, col) in enumerate(items):
        cx = x0 + step * (i + 0.5)
        s.circle(cx, y, 9, fill=col, stroke=col)
        s.text(cx, y - 24, when, size=14, weight="bold", color=col)
        s.line(cx, y + 9, cx, y + 40, color=col, w=2)
        s.box(cx - bw / 2, y + 40, bw, 30 + 22 * len(lines), lines, fill=fill, stroke=col, size=13)


def cp26_devices():
    s = SVG(1000, 250, "素子の移り変わり")
    s.text(500, 30, "素子の移り変わり", size=18, weight="bold")
    timeline(s, 110, [
        ("1940 年代", ["真空管"], LPURPLE, PURPLE),
        ("1950 年代", ["トランジスタ"], LBLUE, BLUE),
        ("1960 年代", ["IC", "（集積回路）"], LGREEN, GREEN),
        ("1970 年代", ["LSI・", "マイクロプロセッサ"], LYEL, ORANGE),
        ("1980 年代以降", ["VLSI（数十億個の", "トランジスタ）"], LRED, RED),
    ])
    save(s, "cp26_devices.svg")


def cp27_os_history():
    s = SVG(1000, 250, "パソコン OS の流れ")
    s.text(500, 30, "パソコン OS の流れ", size=18, weight="bold")
    timeline(s, 110, [
        ("1970 年代", ["UNIX（1973 C 言語化）", "CP/M（1974）"], LPURPLE, PURPLE),
        ("1980 年代", ["MS-DOS（1981）"], LBLUE, BLUE),
        ("1990 年代", ["Linux（1991）", "Windows 95（1995）"], LGREEN, GREEN),
        ("2000 年代以降", ["Windows XP〜11", "Android・iOS"], LYEL, ORANGE),
    ])
    save(s, "cp27_os_history.svg")


if __name__ == "__main__":
    for f in (cp01_ohm, cp02_voltage, cp03_signal, cp04_bits, cp05_gates, cp06_mask, cp07_div, cp08_group,
              cp09_complement, cp10_shift, cp11_float, cp12_units, cp13_mobo, cp14_flow, cp15_bus, cp16_memory,
              cp17_hierarchy, cp18_lang, cp19_compile, cp20_codes, cp21_textfile, cp22_layers, cp23_os_roles,
              cp24_unix, cp25_windows, cp26_devices, cp27_os_history):
        f()
