"""第8章：ブレッドボード配線図"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)

P = 26  # hole pitch
BANDS = {"1k": ["#8b4513", "#111827", "#dc2626", "#d4a017"],
         "2k": ["#dc2626", "#111827", "#dc2626", "#d4a017"],
         "3k": ["#f97316", "#111827", "#dc2626", "#d4a017"],
         "10k": ["#8b4513", "#111827", "#f97316", "#d4a017"],
         "20k": ["#dc2626", "#111827", "#f97316", "#d4a017"]}
ROWS = ["a", "b", "c", "d", "e"]


class BB:
    def __init__(self, s, x0, y0, ncols=16, top=("+", "GND"), bottom=None):
        """top/bottom: rail labels (upper rail, lower rail). bottom rails appear below row e."""
        self.s, self.x0, self.y0, self.n = s, x0, y0, ncols
        self.bottom = bottom
        w = (ncols + 1) * P
        h = 8 * P + 10 + (3 * P if bottom else 0)
        s.rect(x0 - 8, y0 - 22, w + 26, h, fill="#fafaf9", stroke="#d6d3d1", sw=2, rx=10)
        def rails(ya, yb, labels):
            for yy, lab in ((ya, labels[0]), (yb, labels[1])):
                col = RED if lab.startswith("+") else (BLUE if lab.startswith("−") or lab.startswith("-") else INK)
                off = -12 if yy == ya else 12
                s.line(x0 + 8, yy + off, x0 + w - 8, yy + off, color=col, w=2)
                s.text(x0 + w + 4, yy, lab, size=10, color=col, weight="bold")
                for c in range(1, ncols + 1):
                    self.hole(x0 + c * P, yy)
        rails(y0, y0 + P, top)
        if bottom:
            yb = self.H("e", 1)[1] + 2 * P
            rails(yb, yb + P, bottom)
        # rows a-e
        for c in range(1, ncols + 1):
            s.text(x0 + c * P, y0 + 2.35 * P, str(c), size=10, color=MUTED)
            for i, r in enumerate(ROWS):
                self.hole(*self.H(r, c))
        for i, r in enumerate(ROWS):
            s.text(x0 + 6, self.H(r, 1)[1], r, size=11, color=MUTED)

    def hole(self, x, y):
        self.s.rect(x - 5, y - 5, 10, 10, fill="#e7e5e4", stroke="#a8a29e", sw=1, rx=2)

    def H(self, r, c):
        if r == "+":
            return (self.x0 + c * P, self.y0)
        if r == "-":
            return (self.x0 + c * P, self.y0 + P)
        if r == "b+":
            return (self.x0 + c * P, self.y0 + 9 * P)
        if r == "b-":
            return (self.x0 + c * P, self.y0 + 10 * P)
        return (self.x0 + c * P, self.y0 + (3 + ROWS.index(r)) * P)

    def wire(self, h1, h2, color, via=None):
        a, b = self.H(*h1), self.H(*h2)
        pts = [a] + ([via] if via else []) + [b]
        self.s.poly(pts, color=color, w=5)
        for p in (a, b):
            self.s.dot(*p, r=4, color=color)

    def res(self, h1, h2, val, label=None, dy=-16):
        a, b = self.H(*h1), self.H(*h2)
        s = self.s
        s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2.5)
        s.dot(*a, r=3.5, color="#6b7280"); s.dot(*b, r=3.5, color="#6b7280")
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        s.rect(mx - 24, my - 8, 48, 16, fill="#e8d3a8", stroke="#a16207", sw=1.5, rx=7)
        for i, col in enumerate(BANDS[val]):
            bx = mx - 15 + i * 8 + (5 if i == 3 else 0)
            s.rect(bx - 2, my - 8, 4, 16, fill=col, stroke="none")
        if label:
            s.text(mx, my + dy, label, size=12, weight="bold")


def psu(s, x, y, volts="5.0 V"):
    s.rect(x, y, 110, 78, fill=LGRAY, stroke=INK, sw=2, rx=8)
    s.circle(x + 30, y + 14, 7, fill=RED, stroke=INK, sw=1)
    s.circle(x + 80, y + 14, 7, fill=INK, stroke=INK, sw=1)
    s.text(x + 30, y + 14, "+", size=10, color="#fff", weight="bold")
    s.text(x + 80, y + 14, "−", size=10, color="#fff", weight="bold")
    s.rect(x + 18, y + 28, 74, 22, fill="#111827", stroke="none", rx=3)
    s.text(x + 55, y + 39, volts, size=13, color="#4ade80", weight="bold")
    s.text(x + 55, y + 64, "直流安定化電源", size=11, weight="bold")
    return (x + 30, y + 7), (x + 80, y + 7)


def psu_wires(s, bb, pp, pm):
    rp, rm = bb.H("+", 1), bb.H("-", 1)
    s.poly([pp, (pp[0], rp[1]), rp], color=RED, w=5)
    s.poly([pm, (pm[0] + 0, pm[1] + 0), (pm[0], rm[1] + 0), rm], color=INK, w=5)


def tester(s, x, y, ch, color):
    s.circle(x, y, 17, fill="#fff", stroke=color, sw=2.5)
    s.text(x, y + 1, ch, size=16, color=color, weight="bold")


def fig21():
    s = SVG(880, 640, "ブレッドボード配線例：抵抗1本")
    s.text(440, 24, "実習 0-5：5 V と 1 kΩ の回路をブレッドボードに組む", size=18, weight="bold")
    # panel 1
    s.text(30, 58, "① 通常の配線", size=15, weight="bold", anchor="start", color=BLUE)
    bb = BB(s, 190, 100, 14)
    pp, pm = psu(s, 30, 120)
    s.poly([pp, (pp[0], 100), bb.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 126), bb.H("-", 1)], color=INK, w=5)
    bb.wire(("+", 3), ("a", 3), RED)
    bb.res(("b", 3), ("b", 9), "1k", "R = 1 kΩ（茶黒赤金）", dy=-16)
    bb.wire(("c", 9), ("-", 9), INK, via=(bb.H("c", 9)[0] + 0, bb.H("c", 9)[1]))
    s.box(600, 70, 260, 120, ["列3 ＝ 電源＋につながる点", "列9 ＝ GNDにつながる点", "抵抗は列3と列9に“またがせる”", "（同じ列に両足を挿さない）"], fill=LYEL, stroke=ORANGE, size=12)
    s.text(bb.H("a", 3)[0] + 8, 152, "a部", size=12, color=PURPLE, weight="bold", anchor="start")
    s.text(bb.H("c", 9)[0] + 10, 260, "b部", size=12, color=PURPLE, weight="bold", anchor="start")
    # panel 2
    s.line(20, 320, 860, 320, color="#e5e7eb", w=2)
    s.text(30, 345, "② a部の電流を測る：赤ジャンパを外し、テスター（mA）を間に入れる", size=15, weight="bold", anchor="start", color=BLUE)
    bb2 = BB(s, 190, 430, 14)
    pp, pm = psu(s, 30, 450)
    s.poly([pp, (pp[0], 430), bb2.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 456), bb2.H("-", 1)], color=INK, w=5)
    bb2.res(("b", 3), ("b", 9), "1k")
    bb2.wire(("c", 9), ("-", 9), INK)
    tx, ty = bb2.H("+", 5)[0] + 10, 385
    tester(s, tx, ty, "A", BLUE)
    a = bb2.H("+", 3); b = bb2.H("a", 3)
    s.path(f"M{tx-17},{ty} C{a[0]-10},{ty} {a[0]},{ty+10} {a[0]},{a[1]}", color=RED, w=3)
    s.path(f"M{tx+17},{ty} C{tx+60},{ty} {b[0]+30},{b[1]-40} {b[0]},{b[1]}", color=INK, w=3)
    s.dot(*a, r=4, color=RED); s.dot(*b, r=4, color=INK)
    s.text(tx + 30, ty - 12, "赤リード → ＋レール（列3）　黒リード → a3（抵抗側）", size=12, anchor="start")
    s.box(600, 470, 260, 60, ["表示 5 mA 前後なら OK", "測り終えたらジャンパを戻す"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig21_bb_single_resistor.svg"))


def fig22():
    s = SVG(880, 420, "ブレッドボード配線例：直列")
    s.text(440, 24, "実習 0-4（2-33）：直列回路（2 kΩ＋3 kΩ、5 V）の配線と電圧測定", size=18, weight="bold")
    bb = BB(s, 190, 90, 16)
    pp, pm = psu(s, 30, 110)
    s.poly([pp, (pp[0], 90), bb.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 116), bb.H("-", 1)], color=INK, w=5)
    bb.wire(("+", 3), ("a", 3), RED)
    bb.res(("b", 3), ("b", 8), "2k", "R1 = 2 kΩ", dy=-16)
    bb.res(("c", 8), ("c", 13), "3k", "R2 = 3 kΩ", dy=18)
    bb.wire(("d", 13), ("-", 13), INK)
    # node labels
    for c, lab, col in ((3, "ノードA（5 V）", RED), (8, "ノードB（3 V）", PURPLE), (13, "ノードC（0 V）", BLUE)):
        x, y = bb.H("e", c)
        s.text(x, y + 30, lab, size=12, color=col, weight="bold")
    # voltmeter on R1
    tester(s, 300, 380, "V", PURPLE)
    a = bb.H("e", 3); b = bb.H("e", 8)
    s.poly([(283, 380), (a[0], 380), a], color=RED, w=2.5)
    s.poly([(317, 380), (b[0], 380), b], color=INK, w=2.5)
    s.text(330, 400, "VR1：赤→列3、黒→列8 で 2 V", size=12, color=PURPLE, anchor="start", weight="bold")
    s.box(670, 70, 195, 170, ["直列は「部品どうしが", "同じ列（ノード）で", "1か所ずつつながる」", "", "R1の右足と R2の左足が", "どちらも列8"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(670, 255, 195, 120, ["VR2 は列8（赤）と", "列13（黒）で 3 V", "", "電流は赤ジャンパを", "外してテスターを挟む"], fill=LGRAY, stroke=MUTED, size=12)
    s.save(os.path.join(OUT, "fig22_bb_series.svg"))


def fig23():
    s = SVG(880, 430, "ブレッドボード配線例：並列")
    s.text(440, 24, "実習 0-9：並列回路（1 kΩ ∥ 2 kΩ、5 V）の配線と枝電流の測定", size=18, weight="bold")
    bb = BB(s, 190, 90, 16)
    pp, pm = psu(s, 30, 110)
    s.poly([pp, (pp[0], 90), bb.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 116), bb.H("-", 1)], color=INK, w=5)
    bb.wire(("+", 3), ("a", 3), RED)
    bb.res(("b", 3), ("b", 11), "1k", "R1 = 1 kΩ", dy=-16)
    bb.res(("d", 3), ("d", 11), "2k", "R2 = 2 kΩ", dy=18)
    bb.wire(("a", 11), ("-", 11), INK)
    for c, lab, col in ((3, "ノードA（5 V）", RED), (11, "ノードB（0 V）", BLUE)):
        x, y = bb.H("e", c)
        s.text(x, y + 30, lab, size=12, color=col, weight="bold")
    s.box(670, 70, 195, 150, ["並列は「両端が", "同じ2つの列（ノード）」", "", "R1・R2 とも", "列3 と 列11 にまたがる"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(560, 300, 305, 115, ["IR1 を測るには：", "R1 の左足を空いている列（例：列5）へ移し、", "テスターを 列3（赤）〜 列5（黒）に入れる", "→ 5 mA 前後。IR2 も同様で 2.5 mA 前後", "全体 I は赤ジャンパの位置で 7.5 mA 前後"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig23_bb_parallel.svg"))


if __name__ == "__main__":
    fig21(); fig22(); fig23()
    print("ok")
