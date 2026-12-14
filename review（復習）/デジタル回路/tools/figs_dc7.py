"""デジタル回路（第6章）：IC トレーナー MODEL CT-311S での配線例を生成する。
使い方: python3 tools/figs_dc7.py [出力フォルダ]（省略時は images/）

CT-311S の配置に合わせて描く：
- 上：ブレッドボード（中央の溝に IC をまたがせる。上下に電源用の横列）
- 右：電源出力端子（＋V・＋5 V・GND）
- 下：入出力端子（左から 9 → 0 の順。各列は上から L（LED）・S（データスイッチ）・P（プッシュスイッチ））
- その下：データ LED L9〜L0、データスイッチ S9〜S0、プッシュスイッチ P9〜P0
線の色：赤 ＝ ＋5 V、黒 ＝ GND、青 ＝ スイッチ → 入力、緑 ＝ 出力 → LED、橙 ＝ IC どうし
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, LYEL
from figs_dc import save

PINS = {
    "74HC08": ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"],
    "74HC32": ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"],
    "74HC00": ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"],
    "74HC04": ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"],
    "74HC10": ["1A", "1B", "2A", "2B", "2C", "2Y", "GND", "3Y", "3A", "3B", "3C", "1Y", "1C", "VCC"],
    "74HC02": ["1Y", "1A", "1B", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4A", "4B", "4Y", "VCC"],
}

P = 20                      # 穴の間隔
X0 = 70                     # 1 列目の x
NCOL = 36
ROWS = {"j": 132, "i": 150, "h": 168, "g": 186, "f": 204, "e": 240, "d": 258, "c": 276, "b": 294, "a": 312}
TOP_N, TOP_P = 88, 106      # 上の電源列（青 －／赤 ＋）
BOT_N, BOT_P = 338, 356     # 下の電源列
PH_X = 900                  # 電源出力端子
PH_Y = {"＋V": 160, "＋5 V": 190, "GND": 220}
HX0, HDX = 200, 52          # 入出力端子：9 列目の x と間隔
HY = {"L": 430, "S": 450, "P": 470}


def colx(c):
    return X0 + (c - 1) * P


def hx(n):                  # 入出力端子 n（0〜9）の x。左が 9
    return HX0 + (9 - n) * HDX


class CT311S:
    def __init__(self, title):
        self.s = SVG(1000, 680, title)
        self.wires = []
        self.chips = []
        s = self.s
        s.text(500, 24, title, size=17, weight="bold")
        # 基板
        s.rect(20, 44, 960, 600, fill="#f8fafc", stroke="#94a3b8", sw=1.5, rx=12)
        # ブレッドボード
        s.rect(40, 66, 790, 304, fill="#fff", stroke="#9ca3af", sw=1.5, rx=8)
        s.text(46, 58, "ブレッドボード", size=11, anchor="start", color=MUTED)
        for y, col in ((TOP_N - 9, BLUE), (TOP_P + 9, RED), (BOT_N - 9, BLUE), (BOT_P + 9, RED)):
            s.line(X0 - 10, y, colx(NCOL) + 10, y, color=col, w=1.5)
        for y in (TOP_N, TOP_P, BOT_N, BOT_P):
            for c in range(1, NCOL + 1):
                if c % 6 != 0:
                    self.hole(colx(c), y)
        s.text(X0 - 24, TOP_N, "－", size=12, color=BLUE, weight="bold"); s.text(X0 - 24, TOP_P, "＋", size=12, color=RED, weight="bold")
        s.text(X0 - 24, BOT_N, "－", size=12, color=BLUE, weight="bold"); s.text(X0 - 24, BOT_P, "＋", size=12, color=RED, weight="bold")
        s.rect(X0 - 10, 213, colx(NCOL) - X0 + 20, 18, fill="#e5e7eb", stroke="none")
        for r, y in ROWS.items():
            s.text(X0 - 24, y, r, size=10, color=MUTED)
            for c in range(1, NCOL + 1):
                self.hole(colx(c), y)
        for c in (1, 5, 10, 15, 20, 25, 30, 35):
            s.text(colx(c), 122, str(c), size=8, color=MUTED)
        # 電源出力端子
        s.rect(PH_X - 40, 140, 80, 100, fill="#1f2937", stroke=INK, sw=1, rx=6)
        s.text(PH_X, 128, "電源出力端子", size=11, color=MUTED)
        for n, y in PH_Y.items():
            s.rect(PH_X - 30, y - 7, 14, 14, fill="#000", stroke="#6b7280", sw=1)
            s.text(PH_X + 4, y, n, size=11, anchor="start", color="#fff", weight="bold")
        # 入出力端子
        s.rect(HX0 - 30, HY["L"] - 30, hx(0) - HX0 + 60, 86, fill="#1f2937", stroke=INK, sw=1, rx=6)
        s.text(HX0 - 36, HY["L"], "L（LED）", size=11, anchor="end", weight="bold", color=GREEN)
        s.text(HX0 - 36, HY["S"], "S（スイッチ）", size=11, anchor="end", weight="bold", color=BLUE)
        s.text(HX0 - 36, HY["P"], "P（プッシュ）", size=11, anchor="end", color=MUTED)
        s.text(HX0 - 36, HY["L"] - 26, "入出力端子（左から 9 … 0）", size=11, anchor="end", color=MUTED)
        for n in range(10):
            x = hx(n)
            for r, y in HY.items():
                s.rect(x - 6, y - 6, 12, 12, fill="#000", stroke="#6b7280", sw=1)
            s.text(x, HY["L"] - 18, str(n), size=11, color="#cbd5e1", weight="bold")
            # LED・スイッチの絵
            s.circle(x, 520, 7, fill="#fecaca", stroke=RED, sw=1.5)
            s.text(x, 538, f"L{n}", size=10, color=MUTED)
            s.rect(x - 9, 552, 18, 26, fill="#e5e7eb", stroke="#6b7280", sw=1, rx=4)
            s.line(x, 568, x, 556, color="#374151", w=3)
            s.text(x, 590, f"S{n}", size=10, color=MUTED)
            s.rect(x - 7, 604, 14, 14, fill="#d1d5db", stroke="#6b7280", sw=1, rx=2)
            s.text(x, 630, f"P{n}", size=10, color=MUTED)
        s.text(HX0 - 36, 520, "データ LED", size=11, anchor="end", color=MUTED)
        s.text(HX0 - 36, 565, "データスイッチ", size=11, anchor="end", color=MUTED)
        s.text(HX0 - 36, 611, "プッシュスイッチ", size=11, anchor="end", color=MUTED)
        # 右下のほかの回路（この章では使わない）
        for i, (t1, t2) in enumerate((("DA・DB", "パルス"), ("CLK", "クロック"), ("NLED", "7 セグ"), ("SP", "スピーカ"))):
            x = 720 + i * 64
            s.rect(x, 410, 56, 220, fill="#f1f5f9", stroke="#cbd5e1", sw=1, rx=6)
            s.text(x + 28, 500, t1, size=10, color="#9ca3af")
            s.text(x + 28, 516, t2, size=10, color="#9ca3af")
        s.text(848, 645, "（この章では使わない）", size=10, color="#9ca3af")

    def hole(self, x, y):
        self.s.rect(x - 3, y - 3, 6, 6, fill="#d1d5db", stroke="none")

    # --- IC
    def chip(self, name, c0):
        self.chips.append((name, c0))

    def pin_col(self, chip, pin):
        for n, c0 in self.chips:
            if n == chip:
                return c0 + (pin - 1 if pin <= 7 else 14 - pin)
        raise KeyError(chip)

    def hole_of(self, chip, pin, row):
        return colx(self.pin_col(chip, pin)), ROWS[row]

    # --- 配線（ジャンパ線）
    def wire(self, p1, p2, col, bow=0, side=None):
        (x1, y1), (x2, y2) = p1, p2
        if side is not None:
            # IC の右を回る（上の列のピンや、IC をまたぐ配線）
            d = f"M{x1},{y1} C{side},{y1} {side},{y2 if y2 < 330 else 330} {x2},{y2}"
        elif bow:
            d = f"M{x1},{y1} C{x1},{y1 - bow} {x2},{y2 - bow} {x2},{y2}"
        else:
            my = (y1 + y2) / 2
            d = f"M{x1},{y1} C{x1},{my} {x2},{my} {x2},{y2}"
        self.wires.append((d, col, p1, p2))

    def power(self, chip):
        c14, c7 = self.pin_col(chip, 14), self.pin_col(chip, 7)
        self.wire((colx(c14), ROWS["j"]), (colx(c14), TOP_P), RED)
        self.wire((colx(c7), ROWS["a"]), (colx(c7), BOT_N), INK)

    def right_of(self, chip, k=0):
        return colx(self.pin_col(chip, 8)) + 40 + k * 16

    def to_switch(self, chip, pin, n, row=None, k=0):
        row = row or ("a" if pin <= 7 else "j")
        side = self.right_of(chip, k) if pin > 7 else None
        self.wire(self.hole_of(chip, pin, row), (hx(n), HY["S"]), BLUE, side=side)

    def to_led(self, chip, pin, n, row=None, k=0):
        row = row or ("a" if pin <= 7 else "j")
        side = self.right_of(chip, k) if pin > 7 else None
        self.wire(self.hole_of(chip, pin, row), (hx(n), HY["L"]), GREEN, side=side)

    def link(self, c1, p1, r1, c2, p2, r2, bow=70, k=None):
        if k is not None:
            a, b = self.hole_of(c1, p1, r1), self.hole_of(c2, p2, r2)
            side = self.right_of(c1, k)
            d = f"M{a[0]},{a[1]} C{side},{a[1]} {side},{b[1]} {b[0]},{b[1]}"
            self.wires.append((d, ORANGE, a, b))
            return
        self.wire(self.hole_of(c1, p1, r1), self.hole_of(c2, p2, r2), ORANGE, bow=bow)

    def notes(self, lines, y=270, h=None):
        pass

    def finish(self, fname, steps):
        s = self.s
        # 電源の配線（電源出力端子 → 電源列）
        self.wires.insert(0, (f"M{PH_X - 23},{PH_Y['＋5 V']} C840,{PH_Y['＋5 V']} 860,{TOP_P} {colx(NCOL)},{TOP_P}", RED,
                              (PH_X - 23, PH_Y['＋5 V']), (colx(NCOL), TOP_P)))
        self.wires.insert(1, (f"M{PH_X - 23},{PH_Y['GND']} C850,{PH_Y['GND']} 860,{BOT_N} {colx(NCOL)},{BOT_N}", INK,
                              (PH_X - 23, PH_Y['GND']), (colx(NCOL), BOT_N)))
        # IC 本体（溝をまたぐ）
        for name, c0 in self.chips:
            x = colx(c0) - P / 2 + 2
            w = 7 * P - 4
            s.rect(x, 197, w, 50, fill="#374151", stroke=INK, sw=1.5, rx=4)
            s.path(f"M{x},{214} A8,8 0 0 1 {x},{230}", fill="#fff", color=INK, w=1.2)
            s.text(x + w / 2, 222, name, size=12, color="#fff", weight="bold")
            for i in range(7):
                cx = colx(c0 + i)
                s.rect(cx - 4, 197, 8, 6, fill="#d1d5db", stroke="none")
                s.rect(cx - 4, 241, 8, 6, fill="#d1d5db", stroke="none")
                s.text(cx, 236, str(i + 1), size=8, color="#e5e7eb")
                s.text(cx, 208, str(14 - i), size=8, color="#e5e7eb")
        for d, col, p1, p2 in self.wires:
            s.path(d, color="#fff", w=6)
            s.path(d, color=col, w=3)
            for (x, y) in (p1, p2):
                s.circle(x, y, 3.5, fill=col, stroke="#fff", sw=1)
        # 手順の枠
        h = 26 + 18 * len(steps)
        s.box(600, 652 - 4, 1, 1, [""], fill="none", stroke="none")
        save_steps(s, steps)
        s.text(500, 664, "赤：＋5 V　黒：GND　青：スイッチ（S）→ 入力　緑：出力 → LED（L）　橙：IC どうし　● はジャンパ線を挿す穴",
               size=11, color=MUTED)
        save(s, fname)


def save_steps(s, steps):
    pass


def make(fname, title, chips, links, sw, led, steps):
    t = CT311S(title)
    for n, c0 in chips:
        t.chip(n, c0)
    for n, _ in chips:
        t.power(n)
    for chip, pin, n, *rest in sw:
        t.to_switch(chip, pin, n, *rest)
    for a in links:
        t.link(*a)
    for chip, pin, n, *rest in led:
        t.to_led(chip, pin, n, *rest)
    t.s.h = 760
    t.s.box(40, 686, 920, 26 + 17 * ((len(steps) + 1) // 2), [], fill=LYEL, stroke=ORANGE)
    half = (len(steps) + 1) // 2
    for i, st in enumerate(steps):
        t.s.text(60 + (i // half) * 460, 704 + (i % half) * 17, st, size=12, anchor="start")
    t.finish(fname, steps)


def all_figs():
    two = lambda ic, extra: dict(chips=[(ic, 8)], links=[], sw=[(ic, 1, 1), (ic, 2, 0, "b")], led=[(ic, 3, 0, "c")], steps=[
        "① 電源出力端子の ＋5 V → 上の ＋ 列、GND → 下の － 列", "② IC を溝にまたがせて挿す（切り欠きが左）",
        "③ 14 番の列 → 上の ＋ 列、7 番の列 → 下の － 列", "④ 1 番の列 → S1（入出力端子の 1 の S）",
        "⑤ 2 番の列 → S0、3 番の列 → L0", extra])
    make("dc68_ct311s_w61_and.svg", "6-1 AND 回路（74HC08）：CT-311S での配線例", **two("74HC08", "⑥ S1・S0 を両方上げたときだけ L0 が点けば成功"))
    make("dc69_ct311s_w62_or.svg", "6-2 OR 回路（74HC32）：CT-311S での配線例", **two("74HC32", "⑥ 6-1 の配線のまま IC を差し替えるだけ"))
    make("dc71_ct311s_w64_nand.svg", "6-4 NAND 回路（74HC00）：CT-311S での配線例", **two("74HC00", "⑥ 両方上げたときだけ L0 が消えれば成功"))
    make("dc70_ct311s_w63_not.svg", "6-3 NOT 回路（74HC04）：CT-311S での配線例", chips=[("74HC04", 8)], links=[],
         sw=[("74HC04", 1, 0)], led=[("74HC04", 2, 0, "b")], steps=[
             "① ＋5 V → 上の ＋ 列、GND → 下の － 列", "② 14 番 → ＋ 列、7 番 → － 列",
             "③ 1 番（1A）の列 → S0", "④ 2 番（1Y）の列 → L0（出力は 2 番）",
             "⑤ S0 を下げると L0 が点き、上げると消えれば成功"])
    make("dc72_ct311s_w65_nand3.svg", "6-5 3 入力 NAND 回路（74HC10）：CT-311S での配線例", chips=[("74HC10", 8)], links=[],
         sw=[("74HC10", 1, 2), ("74HC10", 2, 1, "b"), ("74HC10", 13, 0, "j", 1)], led=[("74HC10", 12, 0, "i", 0)], steps=[
             "① ＋5 V → 上の ＋ 列、GND → 下の － 列", "② 14 番 → ＋ 列、7 番 → － 列",
             "③ 1 番 → S2、2 番 → S1", "④ 13 番（1C、上の列）→ S0",
             "⑤ 12 番（1Y、上の列）→ L0", "⑥ 3 つとも上げたときだけ L0 が消えれば成功"])
    make("dc73_ct311s_w66_nor.svg", "6-6 NOR 回路（74HC02）：CT-311S での配線例", chips=[("74HC02", 8)], links=[],
         sw=[("74HC02", 2, 1), ("74HC02", 3, 0, "b")], led=[("74HC02", 1, 0, "c")], steps=[
             "① ＋5 V → 上の ＋ 列、GND → 下の － 列", "② 14 番 → ＋ 列、7 番 → － 列",
             "③ 2 番（1A）→ S1、3 番（1B）→ S0", "④ 1 番（1Y）→ L0　※ 1 番が出力！",
             "⑤ 両方下げたときだけ L0 が点けば成功"])
    make("dc74_ct311s_w67_or4.svg", "6-7 4 入力 OR 回路（74HC32 × 3 回路）：CT-311S での配線例", chips=[("74HC32", 8)],
         links=[("74HC32", 3, "d", "74HC32", 9, "h", 0), ("74HC32", 6, "d", "74HC32", 10, "h", 0)],
         sw=[("74HC32", 1, 3), ("74HC32", 2, 2, "b"), ("74HC32", 4, 1), ("74HC32", 5, 0, "b")],
         led=[("74HC32", 8, 0, "j", 2)], steps=[
             "① ＋5 V・GND と 14 番・7 番は 6-1 と同じ", "② 1 番 → S3、2 番 → S2、4 番 → S1、5 番 → S0",
             "③ 3 番（A＋B）→ 9 番、6 番（C＋D）→ 10 番", "④ 8 番（f、上の列）→ L0",
             "⑤ 全部下げたときだけ L0 が消えれば成功"])
    make("dc75_ct311s_w68_and_not.svg", "6-8 NAND 回路（74HC08 ＋ 74HC04）：CT-311S での配線例", chips=[("74HC08", 4), ("74HC04", 20)],
         links=[("74HC08", 3, "c", "74HC04", 1, "c", -40)],
         sw=[("74HC08", 1, 1), ("74HC08", 2, 0, "b")], led=[("74HC04", 2, 0, "b")], steps=[
             "① 2 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC08：1 番 → S1、2 番 → S0",
             "③ 74HC08 の 3 番 → 74HC04 の 1 番", "④ 74HC04 の 2 番 → L0",
             "⑤ 6-4 と同じ結果になれば成功"])
    make("dc76_ct311s_w69_nor3.svg", "6-9 3 入力 NOR 回路（74HC32 ＋ 74HC04）：CT-311S での配線例", chips=[("74HC32", 4), ("74HC04", 20)],
         links=[("74HC32", 3, "d", "74HC32", 4, "d", -30), ("74HC32", 6, "c", "74HC04", 1, "c", -40)],
         sw=[("74HC32", 1, 2), ("74HC32", 2, 1, "b"), ("74HC32", 5, 0, "b")], led=[("74HC04", 2, 0, "b")], steps=[
             "① 2 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC32：1 番 → S2、2 番 → S1、5 番 → S0",
             "③ 3 番 → 4 番、6 番 → 74HC04 の 1 番", "④ 74HC04 の 2 番 → L0",
             "⑤ 全部下げたときだけ L0 が点けば成功"])


if __name__ == "__main__":
    all_figs()
