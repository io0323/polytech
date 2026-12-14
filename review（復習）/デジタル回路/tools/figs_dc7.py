"""デジタル回路（第6章）：IC トレーナーでの配線図を生成する。
使い方: python3 tools/figs_dc7.py [出力フォルダ]（省略時は images/）
赤 ＝ ＋5 V、黒 ＝ GND、青 ＝ スイッチ（入力）、緑 ＝ LED（出力）、橙 ＝ IC 内・IC 間の配線
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, LYEL
from figs_dc import save
from figs_dc3 import dipn

PINS = {
    "74HC08": ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"],
    "74HC32": ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"],
    "74HC00": ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND", "3Y", "3A", "3B", "4Y", "4A", "4B", "VCC"],
    "74HC04": ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"],
    "74HC10": ["1A", "1B", "2A", "2B", "2C", "2Y", "GND", "3Y", "3A", "3B", "3C", "1Y", "1C", "VCC"],
    "74HC02": ["1Y", "1A", "1B", "2Y", "2A", "2B", "GND", "3A", "3B", "3Y", "4A", "4B", "4Y", "VCC"],
}
NOTE = {"74HC08": "AND × 4", "74HC32": "OR × 4", "74HC00": "NAND × 4", "74HC04": "NOT × 6",
        "74HC10": "3 入力 NAND × 3", "74HC02": "NOR × 4"}
CY, CH, CW = 170, 86, 231          # IC の上端・高さ・幅
TY = 470                           # トレーナーの端子の高さ
GND_Y = 318                        # GND の配線の高さ
VCC_Y = 70                         # ＋5 V の配線の高さ


class Board:
    def __init__(self, title, chips, switches, leds=("L0",)):
        self.s = SVG(1000, 560, title)
        self.chips = {}            # 名前 → x
        self.lane = 0
        self.tlane = 0
        self.side = {"L": 0, "R": 0}
        s = self.s
        s.text(500, 28, title, size=17, weight="bold")
        # トレーナーの端子
        s.rect(20, TY - 30, 960, 100, fill="#f1f5f9", stroke="#94a3b8", rx=10)
        s.text(30, TY - 16, "IC トレーナーの端子", size=11, anchor="start", color=MUTED)
        self.term = {}
        for n, x, col in (("＋5 V", 60, RED), ("GND", 120, INK)):
            self._terminal(n, x, col)
        s.text(90, TY + 44, "電源出力", size=11, color=MUTED)
        sx0 = 230
        for i, n in enumerate(switches):
            self._terminal(n[0], sx0 + i * 70, BLUE, sub=n[1])
        s.text(sx0 + (len(switches) - 1) * 35, TY + 44 + 14, "データスイッチ（トグル）", size=11, color=MUTED)
        for i, n in enumerate(leds):
            self._terminal(n[0], 880 - i * 70, GREEN, sub=n[1])
        s.text(880 - (len(leds) - 1) * 35, TY + 58, "データ LED", size=11, color=MUTED)
        # 電源の配線
        s.line(60, VCC_Y, 940, VCC_Y, color=RED, w=2.2)
        s.poly([(60, VCC_Y), (40, VCC_Y), (40, TY - 40), (60, TY - 40), (60, TY - 8)], color=RED, w=2.2)
        s.text(70, VCC_Y - 8, "＋5 V", size=12, anchor="start", color=RED, weight="bold")
        s.line(120, GND_Y, 940, GND_Y, color=INK, w=2.2)
        s.line(120, GND_Y, 120, TY - 8, color=INK, w=2.2)
        s.text(130, GND_Y - 8, "GND", size=12, anchor="start", weight="bold")

    def _terminal(self, name, x, col, sub=None):
        s = self.s
        s.circle(x, TY, 7, fill="#fff", stroke=col, sw=2.5)
        s.text(x, TY + 24, name, size=13, weight="bold", color=col)
        if sub:
            s.text(x, TY + 40, sub, size=11, color=col)
        self.term[name] = x

    def chip(self, name, x):
        self.chips[name] = x
        # 電源ピン
        self.s.poly([(self.px(name, 14), CY - 12), (self.px(name, 14), VCC_Y)], color=RED, w=2.2)
        self.s.circle(self.px(name, 14), VCC_Y, 3.5, fill=RED, stroke=RED, sw=1)
        self.s.poly([(self.px(name, 7), CY + CH + 12), (self.px(name, 7), GND_Y)], color=INK, w=2.2)
        self.s.circle(self.px(name, 7), GND_Y, 3.5, fill=INK, stroke=INK, sw=1)

    def px(self, chip, pin):
        x = self.chips[chip]
        i = pin - 1 if pin <= 7 else 14 - pin
        return x + CW / 7 * (i + 0.5)

    def top(self, pin):
        return pin > 7

    def _end(self, chip, pin):
        return (self.px(chip, pin), CY - 12 if self.top(pin) else CY + CH + 12)

    def _next_lane(self):
        # 先に引いた配線ほど下（深い段）を通す → 左から順に引けば交差が少ない
        y = GND_Y + 100 - self.lane * 12
        self.lane += 1
        return y

    def _next_tlane(self):
        y = CY - 48 - self.tlane * 10
        self.tlane += 1
        return y

    def _side(self, chip, where):
        k = self.side[where]
        self.side[where] += 1
        x = self.chips[chip]
        return x - 22 - k * 12 if where == "L" else x + CW + 22 + k * 12

    def to_term(self, chip, pin, term, col, side="L"):
        x, y = self._end(chip, pin)
        tx = self.term[term]
        ly = self._next_lane()
        if self.top(pin):
            ty = self._next_tlane()
            sx = self._side(chip, side)
            pts = [(x, y), (x, ty), (sx, ty), (sx, ly), (tx, ly), (tx, TY - 8)]
        else:
            pts = [(x, y), (x, ly), (tx, ly), (tx, TY - 8)]
        self.s.poly(pts, color=col, w=2.4)

    def link(self, c1, p1, c2, p2, side="R"):
        (x1, y1), (x2, y2) = self._end(c1, p1), self._end(c2, p2)
        t1, t2 = self.top(p1), self.top(p2)
        if not t1 and not t2:
            ly = self._next_lane()
            pts = [(x1, y1), (x1, ly), (x2, ly), (x2, y2)]
        elif t1 and t2:
            ty = self._next_tlane()
            pts = [(x1, y1), (x1, ty), (x2, ty), (x2, y2)]
        else:
            if t1:
                (x1, y1), (x2, y2), c1, c2 = (x2, y2), (x1, y1), c2, c1
            ly, ty = self._next_lane(), self._next_tlane()
            sx = self._side(c2, side)
            pts = [(x1, y1), (x1, ly), (sx, ly), (sx, ty), (x2, ty), (x2, y2)]
        self.s.poly(pts, color=ORANGE, w=2.4)

    def notes(self, lines, x=None, y=None, w=None):
        self.s.box(x or 600, y or 96, w or 370, 26 + 19 * len(lines), lines, fill=LYEL, stroke=ORANGE, size=12)

    def save(self, fname):
        # IC は最後に描く（ピン名の下を白く抜いて、配線が文字に重ならないようにする）
        for name, x in self.chips.items():
            for i in range(7):
                cx = x + CW / 7 * (i + 0.5)
                self.s.rect(cx - 14, CY + CH + 14, 28, 30, fill="#fff", stroke="none")
                self.s.rect(cx - 14, CY - 44, 28, 30, fill="#fff", stroke="none")
            dipn(self.s, x, CY, name, PINS[name], note=NOTE[name], w=CW)
        self.s.text(500, 548, "赤：＋5 V　黒：GND　青：スイッチ → 入力　緑：出力 → LED　橙：IC どうし・ゲートどうし　（● はつながっている点）",
                    size=11, color=MUTED)
        save(self.s, fname)


def two_input(fig, title, ic, a, b, y, unused, extra=None):
    bd = Board(title, {}, [("S1", "A"), ("S0", "B")], [("L0", "Y")])
    bd.chip(ic, 150)
    bd.to_term(ic, a, "S1", BLUE)
    bd.to_term(ic, b, "S0", BLUE)
    bd.to_term(ic, y, "L0", GREEN, side="R")
    lines = ["① 14 番 → ＋5 V、7 番 → GND",
             f"② {a} 番 → S1（A）、{b} 番 → S0（B）",
             f"③ {y} 番 → L0（Y）",
             f"④ 使わない入力（{unused}番）は GND へ",
             "　（図では省略）",
             "⑤ 配線を指でたどって確かめ、電源 ON"]
    if extra:
        lines += extra
    bd.notes(lines)
    bd.save(fig)


def dc68():
    two_input("dc68_w61_and.svg", "6-1 AND 回路（74HC08）の配線", "74HC08", 1, 2, 3, "4・5・9・10・12・13 ")


def dc69():
    two_input("dc69_w62_or.svg", "6-2 OR 回路（74HC32）の配線", "74HC32", 1, 2, 3, "4・5・9・10・12・13 ",
              ["※ 74HC08 と同じピン配置。IC を差し替えるだけ"])


def dc70():
    bd = Board("6-3 NOT 回路（74HC04）の配線", {}, [("S0", "A")], [("L0", "Y")])
    bd.chip("74HC04", 150)
    bd.to_term("74HC04", 1, "S0", BLUE)
    bd.to_term("74HC04", 2, "L0", GREEN, side="R")
    bd.notes(["① 14 番 → ＋5 V、7 番 → GND", "② 1 番（1A）→ S0（A）", "③ 2 番（1Y）→ L0（Y）",
              "　※ 1 回路のピンは 2 本。出力は 2 番", "④ 使わない入力（3・5・9・11・13 番）は GND へ",
              "　（図では省略）", "⑤ 配線を確かめ、電源 ON"])
    bd.save("dc70_w63_not.svg")


def dc71():
    two_input("dc71_w64_nand.svg", "6-4 NAND 回路（74HC00）の配線", "74HC00", 1, 2, 3, "4・5・9・10・12・13 ")


def dc72():
    bd = Board("6-5 3 入力 NAND 回路（74HC10）の配線", {}, [("S2", "A"), ("S1", "B"), ("S0", "C")], [("L0", "Y")])
    bd.chip("74HC10", 150)
    bd.to_term("74HC10", 1, "S2", BLUE)
    bd.to_term("74HC10", 2, "S1", BLUE)
    bd.to_term("74HC10", 13, "S0", BLUE, side="R")
    bd.to_term("74HC10", 12, "L0", GREEN, side="R")
    bd.notes(["① 14 番 → ＋5 V、7 番 → GND", "② 1 番 → S2（A）、2 番 → S1（B）", "③ 13 番（1C）→ S0（C）　※ 上の列",
              "④ 12 番（1Y）→ L0（Y）　※ 上の列", "⑤ 使わない入力（3・4・5・9・10・11 番）は", "　GND へ（図では省略）"])
    bd.save("dc72_w65_nand3.svg")


def dc73():
    bd = Board("6-6 NOR 回路（74HC02）の配線", {}, [("S1", "A"), ("S0", "B")], [("L0", "Y")])
    bd.chip("74HC02", 150)
    bd.to_term("74HC02", 2, "S1", BLUE)
    bd.to_term("74HC02", 3, "S0", BLUE)
    bd.to_term("74HC02", 1, "L0", GREEN, side="R")
    bd.notes(["① 14 番 → ＋5 V、7 番 → GND", "② 2 番（1A）→ S1（A）、3 番（1B）→ S0（B）",
              "③ 1 番（1Y）→ L0（Y）", "　※ 74HC02 だけ 1 番が出力！", "④ 使わない入力（5・6・8・9・11・12 番）は",
              "　GND へ（図では省略）"])
    bd.save("dc73_w66_nor.svg")


def dc74():
    bd = Board("6-7 4 入力 OR 回路（74HC32 × 3 回路）の配線", {}, [("S3", "A"), ("S2", "B"), ("S1", "C"), ("S0", "D")],
               [("L0", "f")])
    bd.chip("74HC32", 300)
    bd.to_term("74HC32", 5, "S0", BLUE)
    bd.to_term("74HC32", 4, "S1", BLUE)
    bd.to_term("74HC32", 2, "S2", BLUE)
    bd.to_term("74HC32", 1, "S3", BLUE)
    bd.link("74HC32", 3, "74HC32", 9)
    bd.link("74HC32", 6, "74HC32", 10)
    bd.to_term("74HC32", 8, "L0", GREEN, side="R")
    bd.notes(["① 1・2 番 → S3・S2（A・B）", "② 4・5 番 → S1・S0（C・D）", "③ 3 番（A＋B）→ 9 番", "④ 6 番（C＋D）→ 10 番",
              "⑤ 8 番（f）→ L0", "⑥ 12・13 番は GND へ（図では省略）"], x=640, y=96, w=330)
    bd.save("dc74_w67_or4.svg")


def dc75():
    bd = Board("6-8 NAND 回路（74HC08 ＋ 74HC04）の配線", {}, [("S1", "A"), ("S0", "B")], [("L0", "f")])
    bd.chip("74HC08", 150)
    bd.chip("74HC04", 480)
    bd.to_term("74HC08", 1, "S1", BLUE)
    bd.to_term("74HC08", 2, "S0", BLUE)
    bd.link("74HC08", 3, "74HC04", 1)
    bd.to_term("74HC04", 2, "L0", GREEN, side="R")
    bd.notes(["① 2 個とも 14 番 → ＋5 V、7 番 → GND", "② 74HC08：1 番 → S1、2 番 → S0", "③ 74HC08 の 3 番（A・B）",
              "　→ 74HC04 の 1 番", "④ 74HC04 の 2 番（f）→ L0"], x=740, y=96, w=240)
    bd.save("dc75_w68_and_not.svg")


def dc76():
    bd = Board("6-9 3 入力 NOR 回路（74HC32 ＋ 74HC04）の配線", {}, [("S2", "A"), ("S1", "B"), ("S0", "C")], [("L0", "f")])
    bd.chip("74HC32", 150)
    bd.chip("74HC04", 480)
    bd.to_term("74HC32", 1, "S2", BLUE)
    bd.to_term("74HC32", 2, "S1", BLUE)
    bd.to_term("74HC32", 5, "S0", BLUE)
    bd.link("74HC32", 3, "74HC32", 4)
    bd.link("74HC32", 6, "74HC04", 1)
    bd.to_term("74HC04", 2, "L0", GREEN, side="R")
    bd.notes(["① 2 個とも 14 番 → ＋5 V、7 番 → GND", "② 74HC32：1 番 → S2、2 番 → S1", "③ 3 番（A＋B）→ 4 番",
              "④ 5 番 → S0（C）", "⑤ 6 番（A＋B＋C）→ 74HC04 の 1 番", "⑥ 74HC04 の 2 番（f）→ L0"], x=740, y=96, w=240)
    bd.save("dc76_w69_nor3.svg")


if __name__ == "__main__":
    for f in (dc68, dc69, dc70, dc71, dc72, dc73, dc74, dc75, dc76):
        f()
