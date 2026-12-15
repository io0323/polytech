"""デジタル回路（第9〜12章）：IC トレーナー MODEL CT-311S での配線例を生成する。
使い方: python3 tools/figs_dc9.py [出力フォルダ]（省略時は images/）

描き方は figs_dc7.py（第6章）と同じ。次の点を広げている。
- 16 ピンの IC（74HC166・74HC279）
- 電源列は上下とも使う（上下の ＋ 列どうし、－ 列どうしを左端でつなぐ）
- 入力にパルス発生回路 DA・DB、クロック発生回路 CLK を使う
- ブレッドボードに抵抗・切り替えスイッチを挿す（バウンシングの実験）
配線表から回路をシミュレーションし、LED の動きが本文の答えと一致することを確かめてから図を保存する。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, LYEL
from figs_dc import save

PURPLE = "#7c3aed"
P = 20
X0 = 70
NCOL = 36
ROWS = {"j": 132, "i": 150, "h": 168, "g": 186, "f": 204, "e": 240, "d": 258, "c": 276, "b": 294, "a": 312}
TOP_N, TOP_P = 88, 106
BOT_N, BOT_P = 338, 356
PH_X = 900
PH_Y = {"＋V": 160, "＋5 V": 190, "GND": 220}
HX0, HDX = 200, 52
HY = {"L": 430, "S": 450, "P": 470}
SRC = {"DB": (742, 440), "DA": (768, 440), "CLK": (812, 440)}

NPIN = {"74HC166": 16, "74HC279": 16}


def colx(c):
    return X0 + (c - 1) * P


def hx(n):
    return HX0 + (9 - n) * HDX


def npins(chip):
    return NPIN.get(chip, 14)


# ---------------------------------------------------------------- 図
class Board:
    def __init__(self, title):
        self.s = SVG(1000, 680, title)
        self.wires = []
        self.parts = []
        self.chips = []
        self.used = {}
        self.net = []            # (端点 1, 端点 2) … シミュレーション用
        s = self.s
        s.text(500, 24, title, size=16, weight="bold")
        s.rect(20, 44, 960, 600, fill="#f8fafc", stroke="#94a3b8", sw=1.5, rx=12)
        s.rect(40, 66, 790, 304, fill="#fff", stroke="#9ca3af", sw=1.5, rx=8)
        s.text(46, 58, "ブレッドボード", size=11, anchor="start", color=MUTED)
        for y, col in ((TOP_N - 9, BLUE), (TOP_P + 9, RED), (BOT_N - 9, BLUE), (BOT_P + 9, RED)):
            s.line(X0 - 10, y, colx(NCOL) + 10, y, color=col, w=1.5)
        for y in (TOP_N, TOP_P, BOT_N, BOT_P):
            for c in range(1, NCOL + 1):
                if c % 6 != 0:
                    self.hole(colx(c), y)
        for y, t, col in ((TOP_N, "－", BLUE), (TOP_P, "＋", RED), (BOT_N, "－", BLUE), (BOT_P, "＋", RED)):
            s.text(X0 - 24, y, t, size=12, color=col, weight="bold")
        s.rect(X0 - 10, 213, colx(NCOL) - X0 + 20, 18, fill="#e5e7eb", stroke="none")
        for r, y in ROWS.items():
            s.text(X0 - 24, y, r, size=10, color=MUTED)
            for c in range(1, NCOL + 1):
                self.hole(colx(c), y)
        for c in (1, 5, 10, 15, 20, 25, 30, 35):
            s.text(colx(c), 122, str(c), size=8, color=MUTED)
        s.rect(PH_X - 40, 140, 80, 100, fill="#1f2937", stroke=INK, sw=1, rx=6)
        s.text(PH_X, 128, "電源出力端子", size=11, color=MUTED)
        for n, y in PH_Y.items():
            s.rect(PH_X - 30, y - 7, 14, 14, fill="#000", stroke="#6b7280", sw=1)
            s.text(PH_X + 4, y, n, size=11, anchor="start", color="#fff", weight="bold")
        s.rect(HX0 - 30, HY["L"] - 30, hx(0) - HX0 + 60, 86, fill="#1f2937", stroke=INK, sw=1, rx=6)
        s.text(HX0 - 36, HY["L"] - 26, "入出力端子（左から 9 … 0）", size=11, anchor="end", color=MUTED)
        s.text(HX0 - 36, HY["L"], "L（LED）", size=11, anchor="end", weight="bold", color=GREEN)
        s.text(HX0 - 36, HY["S"], "S（スイッチ）", size=11, anchor="end", weight="bold", color=BLUE)
        s.text(HX0 - 36, HY["P"], "P（プッシュ）", size=11, anchor="end", weight="bold", color=PURPLE)
        for n in range(10):
            x = hx(n)
            for r, y in HY.items():
                s.rect(x - 6, y - 6, 12, 12, fill="#000", stroke="#6b7280", sw=1)
            s.text(x, HY["L"] - 18, str(n), size=11, color="#cbd5e1", weight="bold")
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
        # パルス発生回路・クロック発生回路（使う）と 7 セグ・スピーカ（使わない）
        s.rect(720, 410, 72, 220, fill="#1f2937", stroke=INK, sw=1, rx=6)
        s.text(756, 422, "パルス", size=10, color="#e5e7eb")
        for n in ("DB", "DA"):
            x, y = SRC[n]
            s.rect(x - 6, y - 6, 12, 12, fill="#000", stroke="#6b7280", sw=1)
            s.text(x, y + 18, n, size=10, color="#e5e7eb", weight="bold")
            s.rect(x - 7, 590, 14, 14, fill="#d1d5db", stroke="#6b7280", sw=1, rx=2)
            s.text(x, 616, n, size=9, color="#e5e7eb")
        s.rect(798, 410, 56, 220, fill="#1f2937", stroke=INK, sw=1, rx=6)
        s.text(826, 422, "クロック", size=10, color="#e5e7eb")
        x, y = SRC["CLK"]
        s.rect(x - 6, y - 6, 12, 12, fill="#000", stroke="#6b7280", sw=1)
        s.text(x, y + 18, "CLK", size=10, color="#e5e7eb", weight="bold")
        for k, f in enumerate(("1 kHz", "100 Hz", "10 Hz", "1 Hz")):
            s.text(x + 12, 490 + k * 14, f, size=8, color="#cbd5e1")
        s.rect(x - 10, 484, 10, 50, fill="#e5e7eb", stroke="none", rx=2)
        s.rect(x - 9, 520, 8, 12, fill="#374151", stroke="none", rx=1)
        s.text(826, 560, "FREQ SEL", size=8, color="#cbd5e1")
        for i, (t1, t2) in enumerate((("NLED", "7 セグ"), ("SP", "スピーカ"))):
            x = 860 + i * 58
            s.rect(x, 410, 52, 220, fill="#f1f5f9", stroke="#cbd5e1", sw=1, rx=6)
            s.text(x + 26, 500, t1, size=10, color="#9ca3af")
            s.text(x + 26, 516, t2, size=10, color="#9ca3af")

    def hole(self, x, y):
        self.s.rect(x - 3, y - 3, 6, 6, fill="#d1d5db", stroke="none")

    # --- IC
    def chip(self, name, c0, tag=None):
        tag = tag or name
        self.chips.append((tag, name, c0))
        n = npins(name)
        self.wire(self.hole_of(tag, n, "j"), (self.hx_of(tag, n), TOP_P), RED, net=((tag, n), "+"))
        self.wire(self.hole_of(tag, n // 2, "a"), (self.hx_of(tag, n // 2), BOT_N), INK, net=((tag, n // 2), "-"))
        self.used[(tag, n)] = 1
        self.used[(tag, n // 2)] = 1
        return tag

    def hx_of(self, tag, pin):
        return colx(self.pin_col(tag, pin))

    def info(self, tag):
        for t, n, c0 in self.chips:
            if t == tag:
                return n, c0
        raise KeyError(tag)

    def pin_col(self, tag, pin):
        name, c0 = self.info(tag)
        h = npins(name) // 2
        return c0 + (pin - 1 if pin <= h else npins(name) - pin)

    def top(self, tag, pin):
        return pin > npins(self.info(tag)[0]) // 2

    def hole_of(self, tag, pin, row):
        return colx(self.pin_col(tag, pin)), ROWS[row]

    def row(self, tag, pin):
        order = ["j", "i", "h", "g"] if self.top(tag, pin) else ["a", "b", "c", "d"]
        k = self.used.get((tag, pin), 0)
        self.used[(tag, pin)] = k + 1
        return order[min(k, 3)]

    def end(self, tag, pin):
        return self.hole_of(tag, pin, self.row(tag, pin))

    # --- 線
    def wire(self, p1, p2, col, side=None, bow=0, net=None):
        (x1, y1), (x2, y2) = p1, p2
        if side is not None:
            d = f"M{x1},{y1} C{side},{y1} {side},{min(y2, 330)} {x2},{y2}"
        elif bow:
            d = f"M{x1},{y1} C{x1},{y1 - bow} {x2},{y2 - bow} {x2},{y2}"
        else:
            my = (y1 + y2) / 2
            d = f"M{x1},{y1} C{x1},{my} {x2},{my} {x2},{y2}"
        self.wires.append((d, col, p1, p2))
        if net:
            self.net.append(net)

    def right_of(self, tag, k=0):
        name, c0 = self.info(tag)
        return colx(c0 + npins(name) // 2 - 1) + 40 + k * 16

    def _dst(self, where):
        kind, n = where
        if kind in ("S", "L", "P"):
            return (hx(n), HY[kind])
        return SRC[kind]

    def src(self, tag, pin, where, k=0):
        """スイッチ・プッシュ・DA・DB・CLK → IC のピン"""
        col = {"S": BLUE, "P": PURPLE}.get(where[0], BLUE)
        side = self.right_of(tag, k) if self.top(tag, pin) else None
        self.wire(self.end(tag, pin), self._dst(where), col, side=side, net=((tag, pin), where))

    def led(self, tag, pin, n, k=0):
        side = self.right_of(tag, k) if self.top(tag, pin) else None
        self.wire(self.end(tag, pin), self._dst(("L", n)), GREEN, side=side, net=((tag, pin), ("L", n)))

    def tie(self, tag, pin, level):
        """ピンを ＋5 V（level＝1）または GND（level＝0）の列へ"""
        x, y = self.end(tag, pin)
        top = self.top(tag, pin)
        ry = (TOP_P if level else TOP_N) if top else (BOT_P if level else BOT_N)
        # 下の列から ＋ 列へは、－ 列をまたぐので少しずらす
        self.wire((x, y), (x + (6 if (not top and level) else 0), ry), RED if level else INK, net=((tag, pin), "+" if level else "-"))

    def link(self, t1, p1, t2, p2, bow=None):
        a, b = self.end(t1, p1), self.end(t2, p2)
        top1, top2 = self.top(t1, p1), self.top(t2, p2)
        if bow is None:
            bow = -24 if (not top1 and not top2) else 30 if (top1 and top2) else 0
        self.wire(a, b, ORANGE, bow=bow, net=((t1, p1), (t2, p2)))

    def header_link(self, a, b, col=GREEN):
        """入出力端子どうし（例：CLK → L9 で、クロックを LED でも見る）"""
        p1, p2 = self._dst(a), self._dst(b)
        d = f"M{p1[0]},{p1[1]} C{p1[0]},{p1[1] - 50} {p2[0]},{p2[1] - 50} {p2[0]},{p2[1]}"
        self.wires.append((d, col, p1, p2))
        self.net.append((a, b))

    # --- 部品
    def resistor(self, c, row, to, label="4.7 kΩ"):
        """列 c・行 row の穴から ＋ 列（to＝'+'）へ縦に挿す抵抗"""
        x, y = colx(c), ROWS[row]
        y2 = BOT_P if row in "abcde" else TOP_P
        self.parts.append(("R", x, y, x + 6, y2, label))

    def spdt(self, c, row):
        """3 列（c, c+1, c+2）に挿す切り替えスイッチ。中央が共通端子"""
        self.parts.append(("SW", colx(c), ROWS[row]))

    def jumper(self, p1, p2, col=ORANGE, bow=0):
        self.wire(p1, p2, col, bow=bow)

    def probe(self, x, y, name, col):
        self.parts.append(("PR", x, y, name, col))

    # --- 仕上げ
    def finish(self, fname, steps):
        s = self.s
        # 電源（電源出力端子 → 上の ＋ 列、下の － 列。左端で上下の列をつなぐ）
        pre = [(f"M{PH_X - 23},{PH_Y['＋5 V']} C840,{PH_Y['＋5 V']} 860,{TOP_P} {colx(NCOL)},{TOP_P}", RED,
                (PH_X - 23, PH_Y['＋5 V']), (colx(NCOL), TOP_P)),
               (f"M{PH_X - 23},{PH_Y['GND']} C850,{PH_Y['GND']} 860,{BOT_N} {colx(NCOL)},{BOT_N}", INK,
                (PH_X - 23, PH_Y['GND']), (colx(NCOL), BOT_N)),
               (f"M{X0},{TOP_P} C{X0 - 50},{TOP_P} {X0 - 50},{BOT_P} {X0},{BOT_P}", RED, (X0, TOP_P), (X0, BOT_P)),
               (f"M{X0 + 20},{BOT_N} C{X0 - 34},{BOT_N} {X0 - 34},{TOP_N} {X0 + 20},{TOP_N}", INK, (X0 + 20, BOT_N), (X0 + 20, TOP_N))]
        self.wires = pre + self.wires
        for p in self.parts:
            if p[0] == "R":
                _, x, y, x2, y2, label = p
                s.line(x, y, x, (y + y2) / 2 - 12, color="#6b7280", w=1.5)
                s.line(x2, (y + y2) / 2 + 12, x2, y2, color="#6b7280", w=1.5)
                s.rect(min(x, x2) - 5, (y + y2) / 2 - 12, 16, 24, fill="#fde68a", stroke="#92400e", sw=1.2, rx=4)
                s.text(x2 + 14, (y + y2) / 2, label, size=9, anchor="start", color="#92400e", weight="bold")
                for (px, py) in ((x, y), (x2, y2)):
                    s.circle(px, py, 3, fill="#92400e", stroke="#fff", sw=1)
            elif p[0] == "SW":
                _, x, y = p
                s.rect(x - 8, y - 10, 2 * P + 16, 20, fill="#374151", stroke=INK, sw=1, rx=3)
                s.line(x + P, y, x + P + 10, y - 16, color="#e5e7eb", w=3)
                for k in range(3):
                    s.circle(x + k * P, y, 3, fill="#e5e7eb", stroke="none")
                s.text(x + P, y + 22, "切り替え SW", size=9, color=INK, weight="bold")
        for tag, name, c0 in self.chips:
            n = npins(name)
            h = n // 2
            x = colx(c0) - P / 2 + 2
            w = h * P - 4
            s.rect(x, 197, w, 50, fill="#374151", stroke=INK, sw=1.5, rx=4)
            s.path(f"M{x},{214} A8,8 0 0 1 {x},{230}", fill="#fff", color=INK, w=1.2)
            s.text(x + w / 2, 222, name if tag == name else f"{name}（{tag[-1]}）", size=11, color="#fff", weight="bold")
            for i in range(h):
                cx = colx(c0 + i)
                s.rect(cx - 4, 197, 8, 6, fill="#d1d5db", stroke="none")
                s.rect(cx - 4, 241, 8, 6, fill="#d1d5db", stroke="none")
                s.text(cx, 236, str(i + 1), size=8, color="#e5e7eb")
                s.text(cx, 208, str(n - i), size=8, color="#e5e7eb")
        for d, col, p1, p2 in self.wires:
            s.path(d, color="#fff", w=6)
            s.path(d, color=col, w=3)
            for (x, y) in (p1, p2):
                s.circle(x, y, 3.5, fill=col, stroke="#fff", sw=1)
        for p in self.parts:
            if p[0] == "PR":
                _, x, y, name, col = p
                dx = -1 if name == "CH1" else 1
                s.path(f"M{x},{y} L{x + 30 * dx},{y - 46}", color=col, w=3)
                bx = x + 30 * dx - (44 if dx < 0 else 0)
                s.rect(bx, y - 64, 44, 18, fill=col, stroke="none", rx=4)
                s.text(bx + 22, y - 55, name, size=10, color="#fff", weight="bold")
        s.text(500, 664, "赤：＋5 V　黒：GND　青：S／DA／CLK → 入力　紫：P → 入力　緑：出力 → L　橙：IC どうし　● は挿す穴",
               size=11, color=MUTED)
        s.h = 760
        half = (len(steps) + 1) // 2
        s.box(40, 686, 920, 26 + 17 * half, [], fill=LYEL, stroke=ORANGE)
        for i, st in enumerate(steps):
            s.text(60 + (i // half) * 460, 704 + (i % half) * 17, st, size=12, anchor="start")
        save(s, fname)


# ---------------------------------------------------------------- シミュレーション
AND = lambda *v: int(all(v))
OR = lambda *v: int(any(v))
NAND = lambda *v: 1 - AND(*v)
NOR = lambda *v: 1 - OR(*v)
NOT = lambda v: 1 - v
QUAD = lambda f: {3: (f, (1, 2)), 6: (f, (4, 5)), 8: (f, (9, 10)), 11: (f, (12, 13))}
COMB = {
    "74HC08": QUAD(AND), "74HC32": QUAD(OR), "74HC00": QUAD(NAND),
    "74HC02": {1: (NOR, (2, 3)), 4: (NOR, (5, 6)), 10: (NOR, (8, 9)), 13: (NOR, (11, 12))},
    "74HC04": {2: (NOT, (1,)), 4: (NOT, (3,)), 6: (NOT, (5,)), 8: (NOT, (9,)), 10: (NOT, (11,)), 12: (NOT, (13,))},
    "74HC11": {12: (AND, (1, 2, 13)), 6: (AND, (3, 4, 5)), 8: (AND, (9, 10, 11))},
}
# FF：(種類, 端子) … JK は立ち下がり、D は立ち上がり
FFS = {
    "74HC107": [("JK", dict(J=1, K=4, CK=12, CLR=13, Q=3, QB=2)), ("JK", dict(J=8, K=11, CK=9, CLR=10, Q=5, QB=6))],
    "74HC74": [("D", dict(D=2, CK=3, CLR=1, PR=4, Q=5, QB=6)), ("D", dict(D=12, CK=11, CLR=13, PR=10, Q=9, QB=8))],
}


class Sim:
    def __init__(self, board):
        self.b = board
        self.parent = {}
        for a, c in board.net:
            self.union(a, c)
        self.ffs = []
        for tag, name, _ in board.chips:
            for kind, pins in FFS.get(name, []):
                self.ffs.append([tag, kind, pins, 0, None])   # Q、前回の CK
        self.inputs = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, c):
        self.parent[self.find(a)] = self.find(c)

    def settle(self):
        """単位遅延モデル：ゲートは 1 ステップ、FF は 2 ステップ遅れて出力が変わる。"""
        v = dict(getattr(self, "v", {}))
        pend = []                                  # (残りステップ, ff, 新しい Q)
        quiet = 0
        for step in range(400):
            v[self.find("+")], v[self.find("-")] = 1, 0
            for k, val in self.inputs.items():
                v[self.find(k)] = val
            for ff in self.ffs:
                tag, kind, pins, q, _ = ff
                v[self.find((tag, pins["Q"]))] = q
                v[self.find((tag, pins["QB"]))] = 1 - q
            nv = dict(v)
            for tag, name, _ in self.b.chips:
                for o, (f, ins) in COMB.get(name, {}).items():
                    nv[self.find((tag, o))] = f(*[v.get(self.find((tag, p)), 0) for p in ins])
            # FF：入力は今のステップの値で判定
            for ff in self.ffs:
                tag, kind, pins, q, prev = ff
                g = lambda n: v.get(self.find((tag, pins[n])), 0)
                ck = g("CK")
                nq = None
                if g("CLR") == 0:
                    nq = 0
                elif kind == "D" and g("PR") == 0:
                    nq = 1
                elif prev is not None:
                    if kind == "JK" and prev == 1 and ck == 0:
                        nq = {(0, 0): q, (0, 1): 0, (1, 0): 1, (1, 1): 1 - q}[(g("J"), g("K"))]
                    if kind == "D" and prev == 0 and ck == 1:
                        nq = g("D")
                ff[4] = ck
                if nq is not None and nq != q and not any(p[1] is ff for p in pend):
                    pend.append([2, ff, nq])
            for p_ in pend:
                p_[0] -= 1
            for p_ in [p_ for p_ in pend if p_[0] <= 0]:
                p_[1][3] = p_[2]
                pend.remove(p_)
            changed = nv != v
            v = nv
            quiet = 0 if (changed or pend) else quiet + 1
            if quiet >= 4:
                self.v = v
                return v
        raise RuntimeError("回路が落ち着かない")

    def led(self, n):
        return self.v.get(self.find(("L", n)))

    def set(self, **kw):
        for k, val in kw.items():
            key = (k[0], int(k[1:])) if k[0] in "SP" and k[1:].isdigit() else (k, 0)
            self.inputs[key] = val
        return self.settle()

    def pulse(self, src="CLK", **kw):
        self.set(**{src: 0}, **kw)
        self.set(**{src: 1})
        self.set(**{src: 0})


def leds(sim, ns):
    return "".join(str(sim.led(n)) for n in ns)


# ---------------------------------------------------------------- 第9章
def w92():
    b = Board("9-2 RS フリップフロップ（74HC04 ＋ 74HC00）：CT-311S での配線例")
    b.chip("74HC04", 4)
    b.chip("74HC00", 18)
    b.src("74HC04", 1, ("S", 1))
    b.src("74HC04", 3, ("S", 0))
    b.link("74HC04", 2, "74HC00", 1)
    b.link("74HC04", 4, "74HC00", 5)
    b.link("74HC00", 3, "74HC00", 4)
    b.link("74HC00", 6, "74HC00", 2)
    b.led("74HC00", 3, 9)
    b.led("74HC00", 6, 8)
    sim = Sim(b)
    sim.set(S1=0, S0=1); assert leds(sim, (9, 8)) == "01"
    sim.set(S1=0, S0=0); assert leds(sim, (9, 8)) == "01"
    sim.set(S1=1, S0=0); assert leds(sim, (9, 8)) == "10"
    sim.set(S1=0, S0=0); assert leds(sim, (9, 8)) == "10"
    sim.set(S1=1, S0=1); assert leds(sim, (9, 8)) == "11"
    b.finish("dc84_ct311s_w92_rs.svg", [
        "① 2 個とも 14 番 → ＋ 列、7 番 → － 列", "② S：S1 → 74HC04 の 1 番、R：S0 → 3 番",
        "③ 74HC04 の 2 番（S̄）→ 74HC00 の 1 番", "④ 74HC04 の 4 番（R̄）→ 74HC00 の 5 番",
        "⑤ たすきがけ：00 の 3 番 → 4 番、6 番 → 2 番", "⑥ 3 番（Q）→ L9、6 番（Q̄）→ L8"])


def w93():
    b = Board("9-3 クロック付き RS フリップフロップ（74HC00）：CT-311S での配線例")
    b.chip("74HC00", 10)
    b.src("74HC00", 1, ("S", 1))
    b.src("74HC00", 2, ("S", 2))
    b.src("74HC00", 13, ("S", 0), k=0)
    b.link("74HC00", 2, "74HC00", 12)
    b.link("74HC00", 3, "74HC00", 4)
    b.link("74HC00", 11, "74HC00", 10)
    b.link("74HC00", 6, "74HC00", 9)
    b.link("74HC00", 8, "74HC00", 5)
    b.led("74HC00", 6, 9)
    b.led("74HC00", 8, 8, k=1)
    sim = Sim(b)
    sim.set(S2=1, S1=0, S0=1); sim.set(S2=0, S0=0); assert leds(sim, (9, 8)) == "01"
    sim.set(S1=1); assert leds(sim, (9, 8)) == "01"           # Clock 0 の間は受け付けない
    sim.set(S2=1); assert leds(sim, (9, 8)) == "10"           # Clock 1 でセット
    sim.set(S2=0, S1=0); assert leds(sim, (9, 8)) == "10"
    sim.set(S0=1, S2=1); assert leds(sim, (9, 8)) == "01"
    b.finish("dc85_ct311s_w93_crs.svg", [
        "① 14 番 → ＋ 列、7 番 → － 列", "② Clock：S2 → 2 番（→ 12 番へも）",
        "③ S：S1 → 1 番、R：S0 → 13 番（上の列）", "④ 3 番（S と Clock の NAND）→ 4 番",
        "⑤ 11 番（R と Clock の NAND）→ 10 番", "⑥ たすきがけ：6 番 → 9 番、8 番 → 5 番",
        "⑦ 6 番（Q）→ L9、8 番（Q̄）→ L8", "⑧ S2 を 0 にしている間は、S・R を変えても Q は変わらない"])


def w94():
    b = Board("9-4 D フリップフロップ（74HC74）：CT-311S での配線例")
    b.chip("74HC74", 12)
    b.src("74HC74", 2, ("S", 0))
    b.src("74HC74", 3, ("DA", 0))
    b.tie("74HC74", 1, 1)
    b.tie("74HC74", 4, 1)
    b.led("74HC74", 5, 9)
    b.led("74HC74", 6, 8)
    b.header_link(("DA", 0), ("L", 7))
    sim = Sim(b)
    seq = []
    for d in (1, 0, 1, 1, 0, 0):
        sim.set(S0=d); sim.pulse("DA"); seq.append(sim.led(9))
    assert seq == [1, 0, 1, 1, 0, 0], seq
    b.finish("dc86_ct311s_w94_dff.svg", [
        "① 14 番 → ＋ 列、7 番 → － 列", "② D：S0 → 2 番", "③ CK：DA（パルス発生回路）→ 3 番",
        "④ 1 番（/CLR）・4 番（/PR）→ ＋ 列（使わないので H に）", "⑤ 5 番（Q）→ L9、6 番（Q̄）→ L8",
        "⑥ DA → L7 もつなぐと、CK の瞬間が LED で見える", "⑦ DA のボタンを押した瞬間（↑）の D が Q に写る"])


def w95():
    b = Board("9-5 JK フリップフロップ（74HC107）：CT-311S での配線例")
    b.chip("74HC107", 12)
    b.src("74HC107", 1, ("S", 1))
    b.src("74HC107", 4, ("S", 0))
    b.src("74HC107", 12, ("DA", 0), k=0)
    b.tie("74HC107", 13, 1)
    b.led("74HC107", 3, 9)
    b.led("74HC107", 2, 8)
    b.header_link(("DA", 0), ("L", 7))
    sim = Sim(b)
    sim.set(S1=0, S0=1, DA=0)
    out = []
    for j in (0, 0, 1, 1, 0, 1):
        sim.set(S1=j); sim.set(DA=1); sim.set(DA=0); out.append(sim.led(9))
    assert out == [0, 0, 1, 0, 0, 1], out
    sim.set(S1=1, S0=1)
    t = []
    for _ in range(4):
        sim.pulse("DA"); t.append(sim.led(9))
    assert t == [0, 1, 0, 1], t
    b.finish("dc87_ct311s_w95_jkff.svg", [
        "① 14 番 → ＋ 列、7 番 → － 列", "② J：S1 → 1 番、K：S0 → 4 番",
        "③ CK：DA → 12 番（上の列）", "④ 13 番（/CLR）→ ＋ 列", "⑤ 3 番（Q）→ L9、2 番（Q̄）→ L8",
        "⑥ DA → L7 もつなぐ（CK の確認用）", "⑦ DA を離した瞬間（↓）に変化する", "⑧ S1・S0 を両方 1 にすると押すたびに反転"])


def debounce(fname, title, ic, steps):
    b = Board(title)
    if ic == "74HC279":
        b.chip("74HC279", 6)
        sb, rb, q = ("74HC279", 2), ("74HC279", 1), ("74HC279", 4)
        b.tie("74HC279", 3, 1)
    else:
        b.chip("74HC00", 6)
        sb, rb, q = ("74HC00", 1), ("74HC00", 5), ("74HC00", 3)
        b.link("74HC00", 3, "74HC00", 4)
        b.link("74HC00", 6, "74HC00", 2)
    b.spdt(24, "c")
    # スイッチの共通端子 → GND、両側 → /S・/R
    b.jumper((colx(25), ROWS["a"]), (colx(25) + 6, BOT_N), INK)
    b.jumper((colx(24), ROWS["b"]), b.end(*sb), ORANGE, bow=-30)
    b.jumper((colx(26), ROWS["b"]), b.end(*rb), ORANGE, bow=-40)
    cs, cr = b.pin_col(*sb), b.pin_col(*rb)
    b.resistor(cs, "d", "+")
    b.resistor(cr, "d", "+")
    b.led(*q, 9)
    if ic == "74HC00":
        b.led("74HC00", 6, 8)
    b.probe(colx(cs), ROWS["d"], "CH1", "#ca8a04")
    b.probe(b.hole_of(*q, "d")[0], ROWS["d"], "CH2", "#0284c7")
    b.finish(fname, steps)


def w96():
    debounce("dc88_ct311s_w96_debounce279.svg", "9-6 バウンシング防止（74HC279）：CT-311S での配線例", "74HC279", [
        "① 16 番 → ＋ 列、8 番 → － 列", "② 切り替えスイッチ（3 本足）をブレッドボードに挿す",
        "③ 中央（共通端子）→ － 列（GND）", "④ 片側 → 2 番（/S）、反対側 → 1 番（/R）",
        "⑤ 2 番・1 番の列から 4.7 kΩ で ＋ 列へ（プルアップ）", "⑥ 3 番（2 本目の /S）→ ＋ 列",
        "⑦ 4 番（Q）→ L9", "⑧ CH1・CH2 はオシロスコープを当てる場所（9-7）"])


def w97():
    debounce("dc89_ct311s_w97_debounce00.svg", "9-7 バウンシング防止（74HC00）とオシロスコープ：CT-311S での配線例", "74HC00", [
        "① 14 番 → ＋ 列、7 番 → － 列", "② 切り替えスイッチの中央 → － 列（GND）",
        "③ 片側 → 1 番（/S）、反対側 → 5 番（/R）", "④ 1 番・5 番の列から 4.7 kΩ で ＋ 列へ",
        "⑤ たすきがけ：3 番 → 4 番、6 番 → 2 番", "⑥ 3 番（Q）→ L9、6 番（Q̄）→ L8",
        "⑦ CH1：1 番の列（スイッチ側）、CH2：3 番の列（Q）", "⑧ プローブの GND クリップは － 列へ"])


# ---------------------------------------------------------------- 第10章
def counter_common(b, ffs):
    """ffs：[(tag, 番号 1 or 2), …] の /CLR を ＋ 列へ"""
    for tag, k in ffs:
        b.tie(tag, 13 if k == 1 else 10, 1)


def ff_pins(k):
    return dict(J=1, K=4, CK=12, CLR=13, Q=3, QB=2) if k == 1 else dict(J=8, K=11, CK=9, CLR=10, Q=5, QB=6)


def count_seq(sim, ns=(2, 1, 0), n=10):
    out = [int(leds(sim, ns), 2)]
    for _ in range(n):
        sim.pulse("CLK")
        out.append(int(leds(sim, ns), 2))
    return out


def w101():
    b = Board("10-1 非同期 8 進カウンタ ＋ 5 パルス検出（74HC107 × 2 ＋ 74HC11）：CT-311S での配線例")
    A = b.chip("74HC107", 2, "74HC107A")
    B = b.chip("74HC107", 12, "74HC107B")
    b.chip("74HC11", 23)
    for t, k in ((A, 1), (A, 2), (B, 1)):
        p = ff_pins(k)
        b.tie(t, p["J"], 1); b.tie(t, p["K"], 1); b.tie(t, p["CLR"], 1)
    b.src(A, 12, ("CLK", 0), k=0)
    b.link(A, 3, A, 9)          # Q0 → FF1 の CK
    b.link(A, 5, B, 12)         # Q1 → FF2 の CK
    b.link(A, 2, "74HC11", 1)   # Q̄0
    b.link(A, 6, "74HC11", 2)   # Q̄1
    b.link(B, 3, "74HC11", 13)  # Q2
    b.led(A, 3, 0); b.led(A, 5, 1); b.led(B, 3, 2)
    b.led("74HC11", 12, 8, k=0)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b)
    sim.set(CLK=0)
    seq = count_seq(sim)
    assert seq == [0, 1, 2, 3, 4, 5, 6, 7, 0, 1, 2], seq
    sim2 = Sim(b); sim2.set(CLK=0)
    det = []
    for i in range(8):
        det.append(sim2.led(8)); sim2.pulse("CLK")
    assert det == [0, 0, 0, 0, 1, 0, 0, 0], det
    b.finish("dc90_ct311s_w101_async8.svg", [
        "① 3 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC107 A の FF1・FF2、B の FF1 は J・K・/CLR を ＋ 列へ",
        "③ CLK（1 Hz）→ A の 12 番（FF0 の CK）", "④ A の 3 番（Q0）→ A の 9 番（FF1 の CK）",
        "⑤ A の 5 番（Q1）→ B の 12 番（FF2 の CK）", "⑥ Q0・Q1・Q2 → L0・L1・L2、CLK → L9",
        "⑦ 74HC11：1 番 ← Q̄0（A の 2 番）、2 番 ← Q̄1（A の 6 番）", "⑧ 13 番 ← Q2（B の 3 番）、12 番（出力）→ L8"])


def w102():
    b = Board("10-2 非同期 5 進カウンタ（74HC107 × 2 ＋ 74HC08 ＋ 74HC32）：CT-311S での配線例")
    A = b.chip("74HC107", 1, "74HC107A")
    B = b.chip("74HC107", 9, "74HC107B")
    b.chip("74HC08", 17)
    b.chip("74HC32", 25)
    b.tie(A, 4, 1); b.tie(A, 13, 1)                          # FF0：K0 ＝ 1
    b.tie(A, 8, 1); b.tie(A, 11, 1); b.tie(A, 10, 1)         # FF1：J ＝ K ＝ 1
    b.tie(B, 1, 1); b.tie(B, 4, 1); b.tie(B, 13, 1)          # FF2：J ＝ K ＝ 1
    b.link(B, 2, A, 1)                                       # J0 ＝ Q̄2
    b.src(A, 12, ("CLK", 0), k=0)
    b.link(A, 3, A, 9)                                       # FF1 の CK ＝ Q0
    b.src("74HC08", 1, ("CLK", 0))                           # CK・Q2
    b.link(B, 3, "74HC08", 2)
    b.link(A, 5, "74HC32", 1)                                # Q1 ＋ CK・Q2
    b.link("74HC08", 3, "74HC32", 2)
    b.link("74HC32", 3, B, 12)                               # FF2 の CK
    b.led(A, 3, 0); b.led(A, 5, 1); b.led(B, 3, 2)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b); sim.set(CLK=0)
    seq = count_seq(sim)
    assert seq == [0, 1, 2, 3, 4, 0, 1, 2, 3, 4, 0], seq
    b.finish("dc91_ct311s_w102_async5.svg", [
        "① 4 個とも 14 番 → ＋ 列、7 番 → － 列", "② FF0（A の 1 回路目）：K0（4 番）・/CLR（13 番）→ ＋ 列",
        "③ J0（A の 1 番）← Q̄2（B の 2 番）", "④ FF1（A の 2 回路目）・FF2（B の 1 回路目）：J・K・/CLR → ＋ 列",
        "⑤ CLK → A の 12 番、と 74HC08 の 1 番", "⑥ A の 3 番（Q0）→ A の 9 番（FF1 の CK）",
        "⑦ 08：2 番 ← Q2。32：1 番 ← Q1、2 番 ← 08 の 3 番、3 番 → B の 12 番", "⑧ Q0〜Q2 → L0〜L2、CLK → L9"])


def w103():
    b = Board("10-3 非同期 N 進カウンタ（74HC107 × 2 ＋ 74HC11 ＋ 74HC32）：CT-311S での配線例")
    A = b.chip("74HC107", 1, "74HC107A")
    B = b.chip("74HC107", 9, "74HC107B")
    b.chip("74HC11", 17)
    b.chip("74HC32", 25)
    b.tie(A, 1, 1); b.tie(A, 4, 1); b.tie(A, 13, 1)          # FF0：J ＝ K ＝ 1
    b.tie(A, 11, 1); b.tie(A, 10, 1)                         # FF1：K ＝ 1
    b.link(B, 2, A, 8)                                       # J1 ＝ Q̄2
    b.tie(B, 1, 1); b.tie(B, 4, 1); b.tie(B, 13, 1)          # FF2
    b.src(A, 12, ("CLK", 0), k=0)
    b.link(A, 3, A, 9)                                       # FF1 の CK ＝ Q0
    b.src("74HC11", 1, ("CLK", 0))                           # CK・Q0・Q2
    b.link(A, 3, "74HC11", 2)
    b.link(B, 3, "74HC11", 13)
    b.link(A, 5, "74HC32", 1)
    b.link("74HC11", 12, "74HC32", 2)
    b.link("74HC32", 3, B, 12)
    b.led(A, 3, 0); b.led(A, 5, 1); b.led(B, 3, 2)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b); sim.set(CLK=0)
    seq = count_seq(sim, n=12)
    assert seq[:13] == [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4, 5, 0], seq
    b.finish("dc92_ct311s_w103_asyncN.svg", [
        "① 4 個とも 14 番 → ＋ 列、7 番 → － 列", "② FF0（A の 1 回路目）：J・K・/CLR → ＋ 列",
        "③ FF1：K（A の 11 番）・/CLR（10 番）→ ＋ 列、J1（8 番）← Q̄2（B の 2 番）", "④ FF2（B の 1 回路目）：J・K・/CLR → ＋ 列",
        "⑤ CLK → A の 12 番、と 74HC11 の 1 番", "⑥ A の 3 番（Q0）→ A の 9 番、と 11 の 2 番",
        "⑦ 11：13 番 ← Q2、12 番 → 32 の 2 番。32：1 番 ← Q1、3 番 → B の 12 番", "⑧ Q0〜Q2 → L0〜L2、CLK → L9"])


def w104():
    b = Board("10-4 非同期 3 進カウンタ（74HC107 ＋ 74HC00）：CT-311S での配線例")
    A = b.chip("74HC107", 6)
    b.chip("74HC00", 20)
    for p in (1, 4, 8, 11):
        b.tie(A, p, 1)
    b.src(A, 12, ("CLK", 0), k=0)
    b.link(A, 3, A, 9)
    b.link(A, 3, "74HC00", 1)
    b.link(A, 5, "74HC00", 2)
    b.link("74HC00", 3, A, 13)
    b.link("74HC00", 3, A, 10)
    b.led(A, 3, 0); b.led(A, 5, 1)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b); sim.set(CLK=0)
    seq = count_seq(sim, ns=(1, 0), n=9)
    assert seq == [0, 1, 2, 0, 1, 2, 0, 1, 2, 0], seq
    b.finish("dc93_ct311s_w104_async3.svg", [
        "① 2 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC107：J・K（1・4・8・11 番）→ ＋ 列",
        "③ CLK → 12 番（FF0 の CK）", "④ 3 番（Q0）→ 9 番（FF1 の CK）、と 74HC00 の 1 番",
        "⑤ 5 番（Q1）→ 74HC00 の 2 番", "⑥ 74HC00 の 3 番 → 107 の 13 番・10 番（両方の /CLR）",
        "⑦ Q0 → L0、Q1 → L1、CLK → L9", "⑧ 3（11）になった瞬間にクリアされ 0 に戻る"])


# ---------------------------------------------------------------- 第11章
def w111():
    b = Board("11-1 同期式 3 進カウンタ（74HC107）：CT-311S での配線例")
    A = b.chip("74HC107", 12)
    b.tie(A, 4, 1); b.tie(A, 11, 1); b.tie(A, 13, 1); b.tie(A, 10, 1)
    b.src(A, 12, ("CLK", 0), k=0)
    b.link(A, 12, A, 9)                  # クロックを共通に
    b.link(A, 3, A, 8)                   # J1 ＝ Q0
    b.link(A, 6, A, 1)                   # J0 ＝ Q̄1
    b.led(A, 3, 0); b.led(A, 5, 1)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b); sim.set(CLK=0)
    assert count_seq(sim, ns=(1, 0), n=6) == [0, 1, 2, 0, 1, 2, 0]
    b.finish("dc94_ct311s_w111_sync3.svg", [
        "① 14 番 → ＋ 列、7 番 → － 列", "② K0（4 番）・K1（11 番）・/CLR（13・10 番）→ ＋ 列",
        "③ CLK → 12 番、12 番 → 9 番（2 つの FF のクロックを共通に）", "④ J1（8 番）← Q0（3 番）",
        "⑤ J0（1 番）← Q̄1（6 番）", "⑥ Q0 → L0、Q1 → L1、CLK → L9"])


def w112():
    b = Board("11-2 同期式 5 進カウンタ（74HC107 × 2 ＋ 74HC08）：CT-311S での配線例")
    A = b.chip("74HC107", 2, "74HC107A")
    B = b.chip("74HC107", 13, "74HC107B")
    b.chip("74HC08", 24)
    b.tie(A, 4, 1); b.tie(A, 13, 1); b.tie(A, 10, 1); b.tie(B, 4, 1); b.tie(B, 13, 1)
    b.src(A, 12, ("CLK", 0), k=0)
    b.link(A, 12, A, 9)
    b.link(A, 12, B, 12)
    b.link(A, 3, A, 8)                   # J1 ＝ Q0
    b.link(A, 3, A, 11)                  # K1 ＝ Q0
    b.link(B, 2, A, 1)                   # J0 ＝ Q̄2
    b.link(A, 3, "74HC08", 1)
    b.link(A, 5, "74HC08", 2)
    b.link("74HC08", 3, B, 1)            # J2 ＝ Q1・Q0
    b.led(A, 3, 0); b.led(A, 5, 1); b.led(B, 3, 2)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b); sim.set(CLK=0)
    assert count_seq(sim) == [0, 1, 2, 3, 4, 0, 1, 2, 3, 4, 0]
    b.finish("dc95_ct311s_w112_sync5.svg", [
        "① 3 個とも 14 番 → ＋ 列、7 番 → － 列", "② K0・K2（両方の 4 番）、/CLR → ＋ 列",
        "③ CLK → A の 12 番 → A の 9 番・B の 12 番（共通）", "④ J1・K1（A の 8・11 番）← Q0（A の 3 番）",
        "⑤ J0（A の 1 番）← Q̄2（B の 2 番）", "⑥ 08：1 番 ← Q0、2 番 ← Q1、3 番 → J2（B の 1 番）",
        "⑦ Q0〜Q2 → L0〜L2、CLK → L9"])


def w113():
    b = Board("11-3 BCD 10 進カウンタ（74HC107 × 2 ＋ 74HC08 ＋ 74HC11）：CT-311S での配線例")
    A = b.chip("74HC107", 1, "74HC107A")   # FF0・FF1
    B = b.chip("74HC107", 9, "74HC107B")   # FF2・FF3
    b.chip("74HC08", 17)
    b.chip("74HC11", 25)
    b.tie(A, 1, 1); b.tie(A, 4, 1)                         # J0 ＝ K0 ＝ 1
    for t in (A, B):
        b.tie(t, 13, 1); b.tie(t, 10, 1)
    b.src(A, 12, ("CLK", 0), k=0)
    b.link(A, 12, A, 9); b.link(A, 12, B, 12); b.link(A, 12, B, 9)
    b.link(A, 3, A, 11)                                    # K1 ＝ Q0
    b.link(B, 6, "74HC08", 1); b.link(A, 3, "74HC08", 2)   # J1 ＝ Q̄3・Q0
    b.link("74HC08", 3, A, 8)
    b.link(A, 5, "74HC08", 4); b.link(A, 3, "74HC08", 5)   # J2 ＝ K2 ＝ Q1・Q0
    b.link("74HC08", 6, B, 1); b.link("74HC08", 6, B, 4)
    b.link(B, 3, "74HC11", 1); b.link(A, 5, "74HC11", 2); b.link(A, 3, "74HC11", 13)   # J3 ＝ Q2・Q1・Q0
    b.link("74HC11", 12, B, 8)
    b.link(A, 3, B, 11)                                    # K3 ＝ Q0
    b.led(A, 3, 0); b.led(A, 5, 1); b.led(B, 3, 2); b.led(B, 5, 3)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b); sim.set(CLK=0)
    assert count_seq(sim, ns=(3, 2, 1, 0), n=12) == [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2]
    b.finish("dc96_ct311s_w113_bcd.svg", [
        "① 4 個とも 14 番 → ＋ 列、7 番 → － 列", "② J0・K0（A の 1・4 番）、4 つの /CLR → ＋ 列",
        "③ CLK → A の 12 番 → A の 9 番・B の 12 番・B の 9 番", "④ K1（A の 11 番）・K3（B の 11 番）← Q0",
        "⑤ 08 の 1 回路目：Q̄3・Q0 → J1（A の 8 番）", "⑥ 08 の 2 回路目：Q1・Q0 → J2・K2（B の 1・4 番）",
        "⑦ 11：Q2・Q1・Q0 → J3（B の 8 番）", "⑧ Q0〜Q3 → L0〜L3、CLK → L9"])


# ---------------------------------------------------------------- 第12章
def w122():
    b = Board("12-2 直列入力並列出力（74HC164）：CT-311S での配線例")
    b.chip("74HC164", 12)
    b.src("74HC164", 8, ("CLK", 0), k=0)
    b.tie("74HC164", 9, 1)
    b.src("74HC164", 1, ("P", 0))
    b.link("74HC164", 1, "74HC164", 2)
    for pin, n in ((3, 0), (4, 1), (5, 2), (6, 3)):
        b.led("74HC164", pin, n)
    for k, (pin, n) in enumerate(((10, 4), (11, 5), (12, 6), (13, 7))):
        b.led("74HC164", pin, n, k=k + 1)
    b.finish("dc97_ct311s_w122_164.svg", [
        "① 14 番 → ＋ 列、7 番 → － 列", "② Clock（8 番）← CLK（1 Hz）",
        "③ Clear（9 番）→ ＋ 列", "④ 入力 A（1 番）← P0、1 番 → 2 番（B）",
        "⑤ QA〜QD（3〜6 番）→ L0〜L3", "⑥ QE〜QH（10〜13 番）→ L4〜L7"])


def w123():
    b = Board("12-3 並列入力直列出力（74HC166）：CT-311S での配線例")
    b.chip("74HC166", 12)
    b.src("74HC166", 7, ("CLK", 0))
    b.tie("74HC166", 1, 0)
    b.tie("74HC166", 6, 0)
    b.tie("74HC166", 9, 1)
    b.src("74HC166", 15, ("P", 0), k=0)
    for k, (pin, n) in enumerate(((2, 7), (3, 6), (4, 5), (5, 4))):
        b.src("74HC166", pin, ("S", n))
    for k, (pin, n) in enumerate(((10, 3), (11, 2), (12, 1), (14, 0))):
        b.src("74HC166", pin, ("S", n), k=k + 1)
    b.led("74HC166", 13, 9, k=6)
    b.finish("dc98_ct311s_w123_166.svg", [
        "① 16 番 → ＋ 列、8 番 → － 列", "② Clock（7 番）← CLK（1 Hz）",
        "③ Serial Input（1 番）・Clock Inhibit（6 番）→ － 列", "④ Clear（9 番）→ ＋ 列",
        "⑤ Shift/Load（15 番）← P0", "⑥ A〜D（2〜5 番）← S7〜S4、E〜G（10〜12 番）← S3〜S1、H（14 番）← S0",
        "⑦ QH（13 番）→ L9"])


def w124():
    b = Board("12-4 3 ビットリングカウンタ（74HC74 × 2 ＋ 74HC02）：CT-311S での配線例")
    A = b.chip("74HC74", 3, "74HC74A")
    B = b.chip("74HC74", 14, "74HC74B")
    b.chip("74HC02", 25)
    for t in (A,):
        for p in (1, 4, 10, 13):
            b.tie(t, p, 1)
    b.tie(B, 1, 1); b.tie(B, 4, 1)
    b.src(A, 3, ("CLK", 0))
    b.link(A, 3, A, 11)
    b.link(A, 3, B, 3)
    b.link("74HC02", 1, A, 2)      # D2 ＝ NOR(Q2, Q1)
    b.link(A, 5, "74HC02", 2)
    b.link(A, 9, "74HC02", 3)
    b.link(A, 5, A, 12)            # D1 ＝ Q2
    b.link(A, 9, B, 2)             # D0 ＝ Q1
    b.led(A, 5, 2); b.led(A, 9, 1, k=0); b.led(B, 5, 0)
    b.header_link(("CLK", 0), ("L", 9))
    sim = Sim(b); sim.set(CLK=0)
    seq = [leds(sim, (2, 1, 0))]
    for _ in range(7):
        sim.pulse("CLK"); seq.append(leds(sim, (2, 1, 0)))
    assert seq == ["000", "100", "010", "001", "100", "010", "001", "100"], seq
    b.finish("dc99_ct311s_w124_ring.svg", [
        "① 3 個とも 14 番 → ＋ 列、7 番 → － 列", "② 使う 3 つの FF の /CLR・/PR → ＋ 列",
        "③ CLK → A の 3 番 → A の 11 番・B の 3 番（共通）", "④ D2（A の 2 番）← NOR の 1 番",
        "⑤ NOR：2 番 ← Q2（A の 5 番）、3 番 ← Q1（A の 9 番）", "⑥ D1（A の 12 番）← Q2、D0（B の 2 番）← Q1",
        "⑦ Q2・Q1・Q0 → L2・L1・L0、CLK → L9"])


FIGS = (w92, w93, w94, w95, w96, w97, w101, w102, w103, w104, w111, w112, w113, w122, w123, w124)

if __name__ == "__main__":
    for f in FIGS:
        f()
    print("ok", len(FIGS))
