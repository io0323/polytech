"""サンハヤト SRX-42PS のブレッドボード（1 ブロック）を描く共通モジュール

並び（上から）：
  +15V（±12V 選択時 +12V）・+5V の電源列
  J I H G F（上半分）／ 中央の溝 ／ E D C B A（下半分）
  GND・−15V（±12V 選択時 −12V）の電源列
電源列は本体の電源に内部でつながっている（電源用のジャンパ線は不要）。
"""
from svglib import *

P = 22
ROWS = "JIHGFEDCBA"
BUS = {"+15": 0.0, "+5": 1.0, "GND": 14.4, "-15": 15.4}
BUS_STYLE = {"+15": ("+15V（+12V）", "#ca8a04"), "+5": ("+5V", RED), "GND": ("GND", INK), "-15": ("−15V（−12V）", BLUE)}

BANDS = {"1k": ["#8b4513", "#111827", "#dc2626", "#d4a017"],
         "2k": ["#dc2626", "#111827", "#dc2626", "#d4a017"],
         "3k": ["#f97316", "#111827", "#dc2626", "#d4a017"],
         "10k": ["#8b4513", "#111827", "#f97316", "#d4a017"],
         "20k": ["#dc2626", "#111827", "#f97316", "#d4a017"],
         "30k": ["#f97316", "#111827", "#f97316", "#d4a017"],
         "300": ["#f97316", "#111827", "#8b4513", "#d4a017"],
         "330": ["#f97316", "#f97316", "#8b4513", "#d4a017"]}


def is_gap(c):
    return c % 6 == 0


class SRX:
    def __init__(self, s, x0, y0, n=30, used=("+5", "GND")):
        self.s, self.x0, self.y0, self.n = s, x0, y0, n
        W = (n + 1) * P
        s.rect(x0 - 10, y0 - 22, W + 92, 17 * P + 2, fill="#fafaf9", stroke="#d6d3d1", sw=2, rx=10)
        for b, (lab, col) in BUS_STYLE.items():
            y = self.Y(b)
            off = -10 if b in ("+15", "GND") else 10
            on = b in used
            s.line(x0 + 8, y + off, x0 + W - 8, y + off, color=col if on else "#d6d3d1", w=2)
            s.text(x0 + W + 10, y, lab, size=10, weight="bold", anchor="start", color=col if on else "#a8a29e")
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
        if r in BUS and float(c).is_integer() and is_gap(int(c)):
            c = c + 1
        return (self.x0 + c * P, self.Y(r))

    def hole(self, x, y):
        self.s.rect(x - 4, y - 4, 8, 8, fill="#e7e5e4", stroke="#a8a29e", sw=1, rx=2)

    def wire(self, h1, h2, color, w=3.5, dash=None):
        a, b = self.H(*h1), self.H(*h2)
        self.s.line(a[0], a[1], b[0], b[1], color=color, w=w, dash=dash)
        self.s.dot(*a, r=3.5, color=color); self.s.dot(*b, r=3.5, color=color)

    def res(self, h1, h2, val, label=None, lpos="above"):
        a, b = self.H(*h1), self.H(*h2)
        s = self.s
        s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2.5)
        s.dot(*a, r=3, color="#6b7280"); s.dot(*b, r=3, color="#6b7280")
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        bands = BANDS[val]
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
                s.text(mx, my + (17 if lpos == "below" else -14), label, size=10, weight="bold")

    def led(self, ca, ck, row, color="#fecaca", stroke=RED):
        """LED（A を列 ca、K を列 ck、同じ行）。本体は足の上に描く"""
        s = self.s
        a, k = self.H(row, ca), self.H(row, ck)
        mx = (a[0] + k[0]) / 2
        top = a[1] - 24
        s.line(a[0], a[1], mx - 5, top + 8, color="#9ca3af", w=2)
        s.line(k[0], k[1], mx + 5, top + 8, color="#9ca3af", w=2)
        s.path(f"M{mx-10},{top+8} L{mx-10},{top} A10,10 0 0 1 {mx+10},{top} L{mx+10},{top+8} Z", fill=color, color=stroke, w=1.8)
        s.dot(*a, r=3, color="#6b7280"); s.dot(*k, r=3, color="#6b7280")
        s.text(a[0] - 6, a[1] + 1, "A", size=9, weight="bold", color=RED, anchor="end")
        s.text(k[0] + 6, k[1] + 1, "K", size=9, weight="bold", color=BLUE, anchor="start")

    def tr(self, c1, row, labels=("E", "C", "B"), name="2SC1815"):
        """TO-92 トランジスタ（3 本足を c1・c1+1・c1+2 に）。本体は足の上に小さく描く"""
        s = self.s
        pts = [self.H(row, c1 + i) for i in range(3)]
        mx = pts[1][0]
        top = pts[0][1] - 26
        for p in pts:
            s.line(p[0], p[1], p[0], top + 14, color="#9ca3af", w=2.2)
            s.dot(*p, r=3, color="#6b7280")
        s.path(f"M{mx-24},{top+14} L{mx-24},{top+4} A24,12 0 0 1 {mx+24},{top+4} L{mx+24},{top+14} Z", fill="#1f2937", color=INK, w=1.4)
        s.text(mx, top + 8, name, size=8, color="#fff", weight="bold")
        for p, lab in zip(pts, labels):
            s.text(p[0], p[1] + 13, lab, size=9, weight="bold", color=PURPLE)

    def cap(self, h1, h2, label):
        s = self.s
        a, b = self.H(*h1), self.H(*h2)
        s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2.2)
        s.dot(*a, r=3, color="#6b7280"); s.dot(*b, r=3, color="#6b7280")
        mx, my = (a[0] + b[0]) / 2, a[1]
        s.add(f'<ellipse cx="{mx}" cy="{my-9}" rx="11" ry="8" fill="#f59e0b" stroke="#92400e" stroke-width="1.3"/>')
        s.text(mx, my - 9, "104", size=7, weight="bold")
        s.text(mx, my - 24, label, size=10, weight="bold", color=PURPLE)

    def mark(self, h, text, side="left", color=ORANGE):
        x, y = self.H(*h)
        self.s.circle(x, y, 7, fill="none", stroke=color, sw=2.5)
        if side == "left":
            self.s.text(x - 10, y + 1, text, size=10, anchor="end", color=color, weight="bold")
        else:
            self.s.text(x + 10, y + 1, text, size=10, anchor="start", color=color, weight="bold")


def tester(s, x, y, ch, color):
    s.circle(x, y, 17, fill="#fff", stroke=color, sw=2.5)
    s.text(x, y + 1, ch, size=16, color=color, weight="bold")


def overview(s, x0, y0, n=30):
    """SRX-42PS のつながり方の説明図（ボード＋注記）"""
    bb = SRX(s, x0, y0, n, used=("+15", "+5", "GND", "-15"))
    for top, bot, col in (("J", "F", GREEN), ("E", "A", BLUE)):
        x, y1 = bb.H(top, 4); _, y2 = bb.H(bot, 4)
        s.rect(x - 9, y1 - 9, 18, y2 - y1 + 18, fill="none", stroke=col, sw=2.5, rx=6)
    x, _ = bb.H("J", 4)
    for r, col, t in (("H", GREEN, "J4〜F4"), ("C", BLUE, "E4〜A4")):
        s.rect(x + 12, bb.Y(r) - 10, 66, 34, fill="#fff", stroke="#d6d3d1", sw=1, rx=4)
        s.text(x + 16, bb.Y(r), t + " が", size=11, anchor="start", color=col, weight="bold")
        s.text(x + 16, bb.Y(r) + 14, "つながる", size=11, anchor="start", color=col, weight="bold")
    s.rect(bb.H("F", 20)[0] - 100, bb.Y("F") + P * 0.5 - 8, 200, 16, fill="#fff", stroke="none", rx=4)
    s.text(bb.H("F", 20)[0], bb.Y("F") + P * 0.5 + 1, "中央の溝：F と E はつながらない", size=10, color=MUTED, weight="bold")
    for b, col in (("+5", RED), ("GND", INK)):
        x1, y = bb.H(b, 13); x2, _ = bb.H(b, 17)
        s.rect(x1 - 9, y - 8, x2 - x1 + 18, 16, fill="none", stroke=col, sw=2, rx=6)
        s.text(bb.H(b, 18)[0] + 4, y + 1, "← 横につながる", size=10, anchor="start", color=col, weight="bold")
    return bb
