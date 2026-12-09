"""アナログ電子回路基礎（オペアンプ編）：ブレッドボード配線図（サンハヤト SRX-42PS 準拠）

SRX-42PS のボード（1 ブロックぶん）の並び（上から）：
  +15V（±12V 選択時は +12V）・+5V の電源列
  J I H G F（上半分）／ 中央の溝 ／ E D C B A（下半分）
  GND・−15V（±12V 選択時は −12V）の電源列
電源列は本体の電源に内部でつながっているので、電源用のジャンパ線は不要。
図は列 1〜30 の部分を抜き出したもの。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figs_op import SVG, save, INK, MUTED, BLUE, RED, GREEN, ORANGE, PURPLE, TEAL, LYEL, LBLUE  # noqa: E402

P = 22
ROWS = "JIHGFEDCBA"
BUS = {"+15": 0.0, "+5": 1.0, "GND": 14.4, "-15": 15.4}
BUS_STYLE = {"+15": ("+15V（+12V）", "#ca8a04"), "+5": ("+5V", RED), "GND": ("GND", INK), "-15": ("−15V（−12V）", BLUE)}

R2K = ["#dc2626", "#111827", "#dc2626", "#d4a017"]   # 赤黒赤金
R1K = ["#8b4513", "#111827", "#dc2626", "#d4a017"]   # 茶黒赤金
R16K = ["#8b4513", "#2563eb", "#f97316", "#d4a017"]  # 茶青橙金
R2K2 = ["#dc2626", "#dc2626", "#dc2626", "#d4a017"]  # 赤赤赤金
R220 = ["#dc2626", "#dc2626", "#8b4513", "#d4a017"]  # 赤赤茶金


def is_gap(c):
    return c % 6 == 0


class SRX:
    def __init__(self, s, x0, y0, n=30, mode="pm"):
        """mode: 'pm' = ±電源も使う、'5v' = +5V と GND だけ使う（他の列は薄く表示）"""
        self.s, self.x0, self.y0, self.n = s, x0, y0, n
        W = (n + 1) * P
        s.rect(x0 - 10, y0 - 22, W + 58, 17 * P + 2, fill="#fafaf9", stroke="#d6d3d1", sw=2, rx=10)
        for b, (lab, col) in BUS_STYLE.items():
            y = self.Y(b)
            off = -10 if b in ("+15", "GND") else 10
            used = mode == "pm" or b in ("+5", "GND")
            s.line(x0 + 8, y + off, x0 + W - 8, y + off, color=col if used else "#d6d3d1", w=2)
            s.text(x0 + W + 12, y, lab, size=10, weight="bold", anchor="start", color=col if used else "#a8a29e")
            for c in range(1, n + 1):
                if not is_gap(c):
                    self.hole(*self.H(b, c))
        for c in range(1, n + 1):
            if c % 5 == 0 or c == 1:
                s.text(x0 + c * P, self.Y("J") - 14, str(c), size=9, color=MUTED)
                s.text(x0 + c * P, self.Y("A") + 14, str(c), size=9, color=MUTED)
            for r in ROWS:
                self.hole(*self.H(r, c))
        for r in ROWS:
            s.text(x0 + 4, self.Y(r), r, size=10, color=MUTED, weight="bold")
        s.rect(x0 + 14, self.Y("F") + P * 0.5 - 4, W - 24, 8, fill="#e7e5e4", stroke="none")

    def Y(self, r):
        if r in BUS:
            return self.y0 + BUS[r] * P
        i = ROWS.index(r)
        return self.y0 + (2.8 + i + (1 if i >= 5 else 0)) * P

    def H(self, r, c):
        if r in BUS and is_gap(c):
            c = c + 1
        return (self.x0 + c * P, self.Y(r))

    def hole(self, x, y):
        self.s.rect(x - 4, y - 4, 8, 8, fill="#e7e5e4", stroke="#a8a29e", sw=1, rx=2)

    def wire(self, h1, h2, color, w=3):
        a, b = self.H(*h1), self.H(*h2)
        self.s.line(a[0], a[1], b[0], b[1], color=color, w=w)
        self.s.dot(*a, r=3.5, color=color); self.s.dot(*b, r=3.5, color=color)

    def arc(self, h1, h2, color, bulge=26, w=3):
        a, b = self.H(*h1), self.H(*h2)
        cx = max(a[0], b[0]) + bulge
        self.s.path(f"M{a[0]},{a[1]} C{cx},{a[1]} {cx},{b[1]} {b[0]},{b[1]}", color=color, w=w)
        self.s.dot(*a, r=3.5, color=color); self.s.dot(*b, r=3.5, color=color)

    def res(self, h1, h2, bands, label=None, lpos="right"):
        a, b = self.H(*h1), self.H(*h2)
        s = self.s
        s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2.5)
        s.dot(*a, r=3, color="#6b7280"); s.dot(*b, r=3, color="#6b7280")
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if abs(a[0] - b[0]) < 1:
            s.rect(mx - 7, my - 14, 14, 28, fill="#e8d3a8", stroke="#a16207", sw=1.2, rx=6)
            for i, c in enumerate(bands):
                s.rect(mx - 7, my - 10 + i * 5.5 + (2 if i == 3 else 0) - 1.2, 14, 2.8, fill=c, stroke="none")
            if label:
                s.text(mx + 11, my, label, size=10, weight="bold", anchor="start")
        else:
            s.rect(mx - 18, my - 7, 36, 14, fill="#e8d3a8", stroke="#a16207", sw=1.2, rx=6)
            for i, c in enumerate(bands):
                s.rect(mx - 13 + i * 7 + (3 if i == 3 else 0) - 1.5, my - 7, 3.5, 14, fill=c, stroke="none")
            if label:
                if lpos == "below":
                    s.text(mx, my + 17, label, size=10, weight="bold")
                else:
                    s.text(mx, my - 14, label, size=10, weight="bold")

    def mark(self, h, text, side="left"):
        x, y = self.H(*h)
        self.s.circle(x, y, 7, fill="none", stroke=ORANGE, sw=2.5)
        if side == "left":
            self.s.text(x - 10, y + 1, text, size=10, anchor="end", color=ORANGE, weight="bold")
        else:
            self.s.text(x + 10, y + 1, text, size=10, anchor="start", color=ORANGE, weight="bold")


# ---------- parts ----------
def chip(s, bb):
    """LM358：ピン 1〜4 → E10〜E13、ピン 8〜5 → F10〜F13（切り欠きは左）"""
    xa, ya = bb.H("F", 10); xb, yb = bb.H("E", 13)
    s.rect(xa - 10, ya - 2, (xb - xa) + 20, (yb - ya) + 4, fill="#374151", stroke=INK, sw=1.5, rx=3)
    s.path(f"M{xa-10},{(ya+yb)/2-7} A7,7 0 0 1 {xa-10},{(ya+yb)/2+7}", fill="#fafaf9", color="#fafaf9", w=1)
    s.text((xa + xb) / 2, (ya + yb) / 2, "LM358", size=10, color="#fff", weight="bold")
    for i in range(4):
        s.text(bb.H("E", 10 + i)[0], bb.Y("E") + 13, str(1 + i), size=9, color=PURPLE, weight="bold")
        s.text(bb.H("F", 10 + i)[0], bb.Y("F") - 12, str(8 - i), size=9, color=PURPLE, weight="bold")
        s.dot(*bb.H("E", 10 + i), r=3, color="#d1d5db"); s.dot(*bb.H("F", 10 + i), r=3, color="#d1d5db")


def unused_b(bb, row="B"):
    bb.wire(("H", 11), ("H", 12), TEAL)          # ピン7–ピン6（フォロワ）
    bb.arc(("G", 13), (row, 13), TEAL)            # ピン5 → ピン4 の列（V−）


def pot(s, bb):
    """半固定抵抗：端子3（GND側）=H3、ワイパ=H4、端子1（+5V側）=H5"""
    for i, lab in enumerate(("3", "2", "1")):
        x, y = bb.H("H", 3 + i)
        s.line(x, y, x, y - 12, color="#9ca3af", w=2.5); s.dot(x, y, 3, "#6b7280")
        s.text(x, y + 13, lab, size=9, weight="bold", color=PURPLE)
    x, y = bb.H("H", 4)
    s.rect(x - 28, y - 34, 56, 22, fill="#1d4ed8", stroke=INK, sw=1.5, rx=4)
    s.circle(x, y - 23, 7, fill="#e5e7eb", stroke=INK, sw=1.2)
    s.line(x - 5, y - 23, x + 5, y - 23, color=INK, w=2)
    s.text(x - 34, y - 23, "VR", size=10, anchor="end", weight="bold", color=BLUE)


def pot_power(bb):
    bb.wire(("J", 5), ("+5", 5), RED)            # 端子1 → +5V
    bb.wire(("F", 3), ("E", 3), INK)             # 端子3 → 溝をまたいで下の列3へ
    bb.wire(("A", 3), ("GND", 3), INK)           # 下の列3 → GND


def legend(s, y, left, right):
    h = 22 + 17 * max(len(left), len(right))
    s.box(24, y, 436, h, left, fill=LYEL, stroke=ORANGE, size=12)
    s.box(474, y, 436, h, right, fill=LBLUE, stroke=BLUE, size=12)


def board(title, mode, h=590):
    s = SVG(934, h, title)
    s.text(467, 22, title, size=17, weight="bold")
    s.text(467, 42, "SRX-42PS の配置（列 1〜30 を抜き出し）。電源列は本体の電源に内部でつながっている", size=11, color=MUTED)
    bb = SRX(s, 60, 84, 30, mode=mode)
    return s, bb


# ---------- 第7章：温度センサ回路 ----------
def op14_bb():
    s, bb = board("29℃ で LED が点灯する回路の配線（SRX-42PS・+5 V）", "5v", h=600)
    # LM60：ピン1=H3、ピン2=H4、ピン3=H5
    for i, lab in enumerate(("1", "2", "3")):
        x, y = bb.H("H", 3 + i)
        s.line(x, y, x, y - 14, color="#9ca3af", w=2.5); s.dot(x, y, 3, "#6b7280")
        s.text(x, y + 13, lab, size=9, weight="bold", color=PURPLE)
    x, y = bb.H("H", 4)
    s.path(f"M{x-26},{y-14} L{x-26},{y-24} A26,14 0 0 1 {x+26},{y-24} L{x+26},{y-14} Z", fill="#1f2937", color=INK, w=1.5)
    s.text(x, y - 22, "LM60", size=9, color="#fff", weight="bold")
    bb.wire(("J", 3), ("+5", 3), RED)            # ピン1 → +5V
    bb.wire(("F", 5), ("E", 5), INK)             # ピン3 → 下の列5（GND）
    chip(s, bb)
    bb.wire(("J", 10), ("+5", 10), RED)          # ピン8 → +5V
    bb.wire(("A", 13), ("GND", 13), INK)         # ピン4 → GND
    unused_b(bb)
    # パスコン：+5V 列 ↔ J8、F8 → E8、A8 → GND
    a, b = bb.H("+5", 8), bb.H("J", 8)
    s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2)
    s.add(f'<ellipse cx="{a[0]-11}" cy="{(a[1]+b[1])/2}" rx="8" ry="7" fill="#f59e0b" stroke="#92400e" stroke-width="1.2"/>')
    s.dot(*b, r=3, color="#6b7280")
    s.text(a[0] - 22, (a[1] + b[1]) / 2, "0.1μF", size=9, anchor="end", color=MUTED, weight="bold")
    bb.wire(("F", 8), ("E", 8), INK)
    bb.wire(("A", 8), ("GND", 8), INK)
    bb.wire(("G", 4), ("C", 12), GREEN)          # センサ出力 → ピン3
    # 分圧：R1 16k（+5V → J17）、F17 → E17、R2 2.2k（B17 → B21）、A21 → GND、Vref D17 → D11
    bb.res(("+5", 17), ("J", 17), R16K, "R1 16kΩ")
    bb.wire(("F", 17), ("E", 17), ORANGE)
    bb.res(("B", 17), ("B", 21), R2K2, "R2 2.2kΩ", lpos="below")
    bb.wire(("A", 21), ("GND", 21), INK)
    bb.wire(("D", 17), ("D", 11), PURPLE)
    # 出力：R3 B10 → B6、LED A=C6 / K=C5、A5 → GND
    bb.res(("B", 10), ("B", 6), R220, "R3 220Ω", lpos="below")
    a, k = bb.H("C", 6), bb.H("C", 5)
    mx = (a[0] + k[0]) / 2
    s.line(a[0], a[1], mx + 4, a[1] - 8, color="#9ca3af", w=2); s.line(k[0], k[1], mx - 4, k[1] - 8, color="#9ca3af", w=2)
    s.circle(mx, a[1] - 14, 8, fill="#fecaca", stroke=RED, sw=2)
    s.dot(*a, r=3, color="#6b7280"); s.dot(*k, r=3, color="#6b7280")
    s.text(a[0] + 8, a[1] - 3, "A", size=9, weight="bold", color=RED, anchor="start")
    s.text(k[0] - 8, k[1] - 3, "K", size=9, weight="bold", color=BLUE, anchor="end")
    bb.wire(("A", 5), ("GND", 5), INK)
    legend(s, 480, ["LM60：1番 H3（J3 → +5V）、2番 H4、3番 H5（F5 → E5）", "緑：センサ出力 G4 → LM358 3番の列 C12",
                    "R1 16kΩ：+5V 列 → J17、橙：F17 → E17", "R2 2.2kΩ：B17〜B21、A21 → GND、紫：D17 → D11",
                    "パスコン：+5V 列 → J8、F8 → E8、A8 → GND"],
           ["LM358：1〜4番 E10〜E13、8〜5番 F10〜F13（切り欠き左）", "8番：J10 → +5V、4番：A13 → GND",
            "R3 220Ω：B10〜B6、LED：A → C6、K → C5、A5 → GND", "青緑：使わない B 回路（H11–H12、G13 → B13）",
            "本体：SW1（+5V）を ON"])
    save(s, "op14_bb_temperature_alarm.svg")


def led(s, bb, ca, ck, row):
    """LED（A を列 ca、K を列 ck）。本体は足の上に描く"""
    a, k = bb.H(row, ca), bb.H(row, ck)
    mx = (a[0] + k[0]) / 2
    top = a[1] - 24
    s.line(a[0], a[1], mx + (5 if ca > ck else -5), top + 8, color="#9ca3af", w=2)
    s.line(k[0], k[1], mx + (-5 if ca > ck else 5), top + 8, color="#9ca3af", w=2)
    s.path(f"M{mx-10},{top+8} L{mx-10},{top} A10,10 0 0 1 {mx+10},{top} L{mx+10},{top+8} Z", fill="#fecaca", color=RED, w=1.8)
    s.dot(*a, r=3, color="#6b7280"); s.dot(*k, r=3, color="#6b7280")
    for (x, y), lab, col in ((a, "A", RED), (k, "K", BLUE)):
        left = x < mx
        s.text(x + (-7 if left else 7), y + 1, lab, size=9, weight="bold", color=col, anchor="end" if left else "start")


# ---------- 第4章：比較回路 ----------
def op15_comparator(with_led=False):
    title = "比較回路 ＋ LED の配線（SRX-42PS・+5 V）" if with_led else "比較回路のサンプル配線（SRX-42PS・+5 V）"
    s, bb = board(title, "5v")
    pot(s, bb); pot_power(bb); chip(s, bb); unused_b(bb)
    bb.wire(("J", 10), ("+5", 10), RED)
    bb.wire(("A", 13), ("GND", 13), INK)
    bb.wire(("G", 4), ("C", 12), GREEN)                      # Vi → ピン3
    bb.res(("+5", 17), ("J", 17), R2K, "R1 2kΩ")
    bb.wire(("F", 17), ("E", 17), ORANGE)
    bb.res(("B", 17), ("B", 21), R1K, "R2 1kΩ", lpos="below")
    bb.wire(("A", 21), ("GND", 21), INK)
    bb.wire(("D", 17), ("D", 11), PURPLE)                    # Vref → ピン2
    bb.mark(("D", 10), "Vo")
    if with_led:
        bb.res(("B", 10), ("B", 6), R220, "R3 220Ω", lpos="below")
        led(s, bb, 6, 5, "C")
        bb.wire(("A", 5), ("GND", 5), INK)
        legend(s, 480, ["（ここまでは比較回路のサンプルと同じ）", "追加 R3 220Ω（赤赤茶金）：B10〜B6",
                        "追加 LED：A（長い足）→ C6、K → C5", "追加 黒：A5 → GND 列"],
               ["Vi ＞ Vref（約 1.67 V）→ 出力 H（約 3.5 V）→ 点灯", "Vi ＜ Vref → 出力 L（約 0 V）→ 消灯",
                "LED 電流 ＝（3.5 − 2）÷ 220 Ω ≒ 6.8 mA", "DMM：Vo は D10、LED の A 側は D6"])
        save(s, "op21_bb_comparator_led.svg")
        return
    legend(s, 480, ["VR：端子3 H3（F3 → E3、A3 → GND）、ワイパ H4、端子1 H5（J5 → +5V）", "緑：Vi G4 → 3番の列 C12",
                    "R1 2kΩ：+5V 列 → J17、橙：F17 → E17", "R2 1kΩ：B17〜B21、A21 → GND、紫：Vref D17 → D11"],
           ["LM358：1〜4番 E10〜E13、8〜5番 F10〜F13", "8番：J10 → +5V、4番：A13 → GND",
            "青緑：使わない B 回路（H11–H12、G13 → B13）", "DMM：Vo は D10（○）、Vi は I4、Vref は C17"])
    save(s, "op15_bb_comparator.svg")


def pm_power(bb):
    bb.wire(("J", 10), ("+15", 9), "#ca8a04")    # ピン8 → +12V（+5V 列の穴を避けて斜めに）
    bb.wire(("A", 13), ("-15", 14), BLUE)        # ピン4 → −12V（GND 列の穴を避けて斜めに）


PM_LEFT = ["本体：SW1（+5V）・SW2（±）を ON、SW3 を ±12V に", "8番：J10 → +12V 列、4番：A13 → −12V 列（GND ではない）",
           "VR：端子3 H3（F3 → E3、A3 → GND）、端子1 H5（J5 → +5V）", "青緑：使わない B 回路（H11–H12、G13 → {r}13）"]


# ---------- 第6章：増幅回路 ----------
def op16_noninv(with_led=False):
    title = "非反転増幅回路 ＋ LED の配線（Av ＝ 3）" if with_led else "非反転増幅回路のサンプル配線（SRX-42PS・±12 V、Av ＝ 3）"
    s, bb = board(title, "pm")
    pot(s, bb); pot_power(bb); chip(s, bb); unused_b(bb, "C"); pm_power(bb)
    bb.wire(("G", 4), ("C", 12), GREEN)                      # Vi → ＋入力
    bb.wire(("D", 11), ("D", 14), PURPLE)                    # −入力 → 列14
    bb.res(("B", 10), ("B", 14), R2K, "R1 2kΩ", lpos="below")
    bb.res(("C", 14), ("C", 17), R1K, "R2 1kΩ")
    bb.wire(("A", 17), ("GND", 17), INK)
    if with_led:
        bb.res(("D", 10), ("D", 6), R1K, "R4 1kΩ")
        led(s, bb, 6, 5, "B")
        bb.wire(("A", 5), ("GND", 5), INK)
        bb.mark(("C", 10), "Vo")
        legend(s, 480, ["（ここまでは非反転増幅のサンプルと同じ）", "追加 R4 1kΩ（茶黒赤金）：D10〜D6",
                        "追加 LED：A（長い足）→ B6、K → B5", "追加 黒：A5 → GND 列"],
               ["Vo ＝ 3 × Vi が約 2 V を超えると光り始める", "Vi を上げるほど明るい（電流 ＝（Vo − 2）÷ 1 kΩ）",
                "Vi 3 V で Vo 9 V → 約 7 mA、飽和後は明るさ一定", "DMM：Vo は C10（○）、Vi は I4"])
        save(s, "op22_bb_noninverting_led.svg")
        return
    bb.mark(("D", 10), "Vo")
    legend(s, 480, [x.format(r="C") for x in PM_LEFT] + ["緑：Vi G4 → ＋入力 3番の列 C12"],
           ["紫：−入力 2番 D11 → 列14 D14", "R1 2kΩ（帰還）：B10〜B14", "R2 1kΩ：C14〜C17、A17 → GND",
            "DMM：Vo は D10（○）、Vi は I4、−入力は E14"])
    save(s, "op16_bb_noninverting.svg")


def op17_inv(with_led=False):
    title = "反転増幅回路 ＋ LED の配線（Av ＝ −2、LED は逆向き）" if with_led else "反転増幅回路のサンプル配線（SRX-42PS・±12 V、Av ＝ −2）"
    s, bb = board(title, "pm")
    pot(s, bb); pot_power(bb); chip(s, bb); unused_b(bb); pm_power(bb)
    bb.wire(("G", 4), ("C", 7), GREEN)                       # Vi → 列7
    bb.res(("B", 7), ("B", 11), R1K, "R1 1kΩ", lpos="below")
    bb.wire(("A", 12), ("GND", 11), INK)                     # ＋入力 → GND
    bb.wire(("D", 11), ("D", 16), PURPLE)                    # −入力 → 列16
    bb.res(("C", 10), ("C", 16), R2K)
    s.text(bb.H("C", 14.5)[0], bb.Y("B") + 2, "R2 2kΩ", size=10, weight="bold")
    if with_led:
        bb.res(("D", 10), ("D", 6), R1K, "R4 1kΩ")
        led(s, bb, 5, 6, "B")                                  # 逆向き：K が出力側（列6）、A が GND 側（列5）
        bb.wire(("A", 5), ("GND", 5), INK)
        bb.mark(("A", 10), "Vo", side="right")
        legend(s, 480, ["（ここまでは反転増幅のサンプルと同じ）", "追加 R4 1kΩ（茶黒赤金）：D10〜D6",
                        "追加 LED（逆向き）：K（短い足）→ B6、A → B5", "追加 黒：A5 → GND 列"],
               ["出力がマイナスなので、電流は GND → LED → 出力の向き", "Vo ＝ −2 × Vi が −2 V より下がると光る",
                "Vi 4 V で Vo −8 V → 約 6 mA", "DMM：Vo は A10（○）、Vi は E7（R1 の入口）"])
        save(s, "op23_bb_inverting_led.svg")
        return
    bb.mark(("D", 10), "Vo")
    legend(s, 480, [x.format(r="B") for x in PM_LEFT] + ["緑：Vi G4 → 列7 C7、R1 1kΩ：B7〜B11"],
           ["＋入力 3番：A12 → GND", "紫：−入力 D11 → D16、R2 2kΩ：C10〜C16",
            "DMM：Vo は D10（○）、Vi は D7（R1 の入口）", "−入力（仮想接地）は C11"])
    save(s, "op17_bb_inverting.svg")


def op18_follower(with_led=False):
    title = "ボルテージフォロワ ＋ LED の配線（負荷を LED に）" if with_led else "ボルテージフォロワのサンプル配線（SRX-42PS・±12 V、負荷 1 kΩ）"
    s, bb = board(title, "pm")
    pot(s, bb); pot_power(bb); chip(s, bb); unused_b(bb, "D"); pm_power(bb)
    bb.wire(("G", 4), ("C", 12), GREEN)                      # Vi → ＋入力
    bb.wire(("D", 10), ("D", 11), PURPLE)                    # 出力 → −入力
    bb.res(("B", 10), ("B", 15), R1K, "R 1kΩ" if with_led else "負荷 1kΩ", lpos="below")
    if with_led:
        led(s, bb, 15, 16, "C")
        bb.wire(("A", 16), ("GND", 16), INK)
        bb.mark(("C", 10), "Vo")
        legend(s, 480, ["（ここまではフォロワのサンプルと同じ）", "R 1kΩ：B10〜B15（A15 → GND の線は外す）",
                        "追加 LED：A（長い足）→ C15、K → C16", "追加 黒：A16 → GND 列"],
               ["Vo ＝ Vi。LED 電流 ＝（Vi − 2）÷ 1 kΩ", "比較：同じ R 1kΩ＋LED を VR のワイパに直接つなぐと暗い",
                "（VR は電流を出せないので電圧が下がる）", "DMM：Vo は C10（○）、Vi は I4"])
        save(s, "op24_bb_follower_led.svg")
        return
    bb.wire(("A", 15), ("GND", 15), INK)
    bb.mark(("C", 10), "Vo")
    legend(s, 480, [x.format(r="D") for x in PM_LEFT] + ["緑：Vi G4 → ＋入力 3番の列 C12"],
           ["紫：出力 1番 D10 → −入力 2番 D11", "負荷 1kΩ：B10〜B15、A15 → GND",
            "比較実験：1kΩ を I4 と D3（GND の列）の間に挿す", "DMM：Vo は C10（○）、Vi は I4"])
    save(s, "op18_bb_follower.svg")


# ---------- SRX-42PS のボードの並び ----------
def op20_layout():
    s = SVG(934, 560, "SRX-42PS のボードの並び")
    s.text(467, 22, "SRX-42PS のボードの並び（1 ブロック、列 1〜30 を抜き出し）", size=17, weight="bold")
    s.text(467, 42, "電源列は本体の電源に内部でつながっている。同じ色の枠の 5 穴が 1 つにつながる", size=11, color=MUTED)
    bb = SRX(s, 60, 84, 30, mode="pm")
    # 縦につながる 5 穴の例（列 4 上・列 4 下）
    for top, bot, col in (("J", "F", GREEN), ("E", "A", BLUE)):
        x, y1 = bb.H(top, 4); _, y2 = bb.H(bot, 4)
        s.rect(x - 9, y1 - 9, 18, y2 - y1 + 18, fill="none", stroke=col, sw=2.5, rx=6)
    x, y1 = bb.H("J", 4)
    for r in ("H", "C"):
        s.rect(x + 12, bb.Y(r) - 10, 62, 34, fill="#fff", stroke="#d6d3d1", sw=1, rx=4)
    s.text(x + 16, bb.Y("H"), "J4〜F4 が", size=11, anchor="start", color=GREEN, weight="bold")
    s.text(x + 16, bb.Y("H") + 14, "つながる", size=11, anchor="start", color=GREEN, weight="bold")
    s.text(x + 16, bb.Y("C"), "E4〜A4 が", size=11, anchor="start", color=BLUE, weight="bold")
    s.text(x + 16, bb.Y("C") + 14, "つながる", size=11, anchor="start", color=BLUE, weight="bold")
    s.rect(bb.H("F", 20)[0] - 100, bb.Y("F") + P * 0.5 - 8, 200, 16, fill="#fff", stroke="none", rx=4)
    s.text(bb.H("F", 20)[0], bb.Y("F") + P * 0.5 + 1, "中央の溝：F と E はつながらない", size=10, color=MUTED, weight="bold")
    # 電源列の横つながりの例
    for b, col in (("+5", RED), ("GND", INK)):
        x1, y = bb.H(b, 13); x2, _ = bb.H(b, 17)
        s.rect(x1 - 9, y - 8, x2 - x1 + 18, 16, fill="none", stroke=col, sw=2, rx=6)
    s.text(bb.H("+5", 18)[0] + 4, bb.Y("+5") + 1, "← 横につながる", size=10, anchor="start", color=RED, weight="bold")
    s.text(bb.H("GND", 18)[0] + 4, bb.Y("GND") + 1, "← 横につながる", size=10, anchor="start", weight="bold")
    s.box(24, 470, 436, 80, ["上の電源列：外側 +15V（±12V 選択時 +12V）、内側 +5V", "下の電源列：内側 GND、外側 −15V（±12V 選択時 −12V）",
                             "+5V は上だけ、GND は下だけにある"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(474, 470, 436, 80, ["SW1：+5V の ON/OFF", "SW2：±15V（±12V）の ON/OFF", "SW3：±12V / ±15V の切り替え"],
          fill=LBLUE, stroke=BLUE, size=12)
    save(s, "op20_srx42ps_layout.svg")


def op29_two_stage_bb():
    s, bb = board("16P 課題：温度センサ＋非反転増幅＋比較回路の配線（SRX-42PS）", "pm", h=640)
    # LM60（下半分 B14・B15・B16）
    for i, lab in enumerate(("1", "2", "3")):
        x, y = bb.H("B", 14 + i)
        s.line(x, y, x, y - 14, color="#9ca3af", w=2.5); s.dot(x, y, 3, "#6b7280")
        s.text(x + 7, y + 10, lab, size=9, weight="bold", color=PURPLE)
    x, y = bb.H("B", 15)
    s.path(f"M{x-26},{y-14} L{x-26},{y-24} A26,14 0 0 1 {x+26},{y-24} L{x+26},{y-14} Z", fill="#1f2937", color=INK, w=1.5)
    s.text(x, y - 22, "LM60", size=9, color="#fff", weight="bold")
    bb.wire(("E", 14), ("+5", 14), RED)              # LM60 1番 → +5V
    bb.wire(("A", 16), ("GND", 16), INK)             # LM60 3番 → GND
    bb.wire(("D", 15), ("D", 12), GREEN)             # Vout → ① ＋入力（3番）
    chip(s, bb)
    bb.wire(("J", 10), ("+15", 9), "#ca8a04")        # 8番 → +15V
    bb.wire(("A", 13), ("GND", 13), INK)             # 4番 → GND
    # ① 非反転増幅：−入力（列11）→ 列7、R1 2k C10–C7、R2 1k B7–B3、A3 → GND
    bb.wire(("D", 11), ("D", 7), PURPLE)
    bb.res(("C", 10), ("C", 7), R2K, "R1 2kΩ", lpos="below")
    bb.res(("B", 7), ("B", 3), R1K, "R2 1kΩ", lpos="below")
    bb.wire(("A", 3), ("GND", 3), INK)
    # ① 出力（列10 下）→ ② ＋入力（列13 上）
    a, b = bb.H("D", 10), bb.H("G", 13)
    s.path(f"M{a[0]},{a[1]} C{a[0]-40},{a[1]-60} {b[0]+60},{b[1]-70} {b[0]},{b[1]}", color=TEAL, w=3)
    s.dot(*a, r=3.5, color=TEAL); s.dot(*b, r=3.5, color=TEAL)
    # VR 10k（上半分 H20・H21・H22）
    for i, lab in enumerate(("1", "2", "3")):
        x, y = bb.H("H", 20 + i)
        s.line(x, y, x, y - 12, color="#9ca3af", w=2.5); s.dot(x, y, 3, "#6b7280")
    x, y = bb.H("H", 21)
    s.rect(x - 28, y - 34, 56, 22, fill="#1d4ed8", stroke=INK, sw=1.5, rx=4)
    s.circle(x, y - 23, 7, fill="#e5e7eb", stroke=INK, sw=1.2); s.line(x - 5, y - 23, x + 5, y - 23, color=INK, w=2)
    s.text(x + 34, y - 23, "VR 10kΩ", size=10, anchor="start", weight="bold", color=BLUE)
    bb.wire(("J", 20), ("+15", 20), "#ca8a04")       # VR 端 → +15V
    bb.wire(("F", 22), ("GND", 22), INK)             # VR 端 → GND
    bb.wire(("I", 21), ("I", 12), ORANGE)            # ワイパ → ② −入力（6番）
    # ② 出力（列11 上）→ R4 1k → LED → GND
    bb.res(("I", 11), ("I", 7), R1K, "R4 1kΩ")
    led(s, bb, 7, 6, "G")
    bb.wire(("F", 6), ("GND", 6), INK)
    legend(s, 520, ["本体：SW1・SW2 を ON、SW3 を ±15V に", "LM60：B14・B15・B16（1・2・3）、E14 → +5V、A16 → GND",
                    "緑：Vout D15 → ① ＋入力 D12（3番）", "LM358：1〜4番 E10〜E13、8〜5番 F10〜F13、J10 → +15V、A13 → GND",
                    "①：紫 D11 → D7、R1 2kΩ C10〜C7、R2 1kΩ B7〜B3、A3 → GND"],
           ["青緑：① 出力 D10 → ② ＋入力 G13（5番）", "VR：H20・H21・H22、J20 → +15V、F22 → GND",
            "橙：ワイパ I21 → ② −入力 I12（6番）", "②出力（7番）：R4 1kΩ I11〜I7、LED A → G7・K → G6",
            "黒：F6 → GND、DMM：Vo は A15・VA は A10、Vref は G21"])
    save(s, "op29_bb_two_stage.svg")


if __name__ == "__main__":
    for f in (op14_bb, op15_comparator, op16_noninv, op17_inv, op18_follower, op20_layout):
        f()
    for f in (op15_comparator, op16_noninv, op17_inv, op18_follower):
        f(with_led=True)
    op29_two_stage_bb()
    print("ok")
