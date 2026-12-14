"""デジタル回路（第7章）：IC トレーナー MODEL CT-311S での配線例を生成する。
使い方: python3 tools/figs_dc8.py [出力フォルダ]（省略時は images/）
図の描き方は figs_dc7.py（第6章）と同じ。配線表から回路をシミュレーションし、
LED の結果が論理式と一致することを確かめてから図を保存する。
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import LYEL, ORANGE
from figs_dc7 import CT311S

# ゲート：出力ピン → (関数, 入力ピン)
AND = lambda *v: int(all(v))
OR = lambda *v: int(any(v))
NAND = lambda *v: 1 - AND(*v)
NOR = lambda *v: 1 - OR(*v)
NOT = lambda v: 1 - v
QUAD = lambda f: {3: (f, (1, 2)), 6: (f, (4, 5)), 8: (f, (9, 10)), 11: (f, (12, 13))}
GATES = {
    "74HC08": QUAD(AND), "74HC32": QUAD(OR), "74HC00": QUAD(NAND),
    "74HC02": {1: (NOR, (2, 3)), 4: (NOR, (5, 6)), 10: (NOR, (8, 9)), 13: (NOR, (11, 12))},
    "74HC04": {2: (NOT, (1,)), 4: (NOT, (3,)), 6: (NOT, (5,)), 8: (NOT, (9,)), 10: (NOT, (11,)), 12: (NOT, (13,))},
}


class Build:
    def __init__(self, title, chips):
        self.t = CT311S(title)
        self.chips = dict(chips)
        for n, c0 in chips:
            self.t.chip(n, c0)
        for n, _ in chips:
            self.t.power(n)
        self.used = {}
        self.sw, self.led, self.links = [], [], []

    def row(self, chip, pin):
        key = (chip, pin)
        order = ["a", "b", "c", "d"] if pin <= 7 else ["j", "i", "h", "g"]
        k = self.used.get(key, 0)
        self.used[key] = k + 1
        return order[k + 1] if (pin in (1, 2, 3, 4, 5, 6) and False) else order[min(k + 1, 3)] if False else order[k] if k < 4 else order[-1]

    def switch(self, chip, pin, n, k=0):
        self.t.to_switch(chip, pin, n, self.row(chip, pin), k)
        self.sw.append((chip, pin, n))

    def out(self, chip, pin, n, k=0):
        self.t.to_led(chip, pin, n, self.row(chip, pin), k)
        self.led.append((chip, pin, n))

    def link(self, c1, p1, c2, p2, bow=None):
        r1, r2 = self.row(c1, p1), self.row(c2, p2)
        if bow is None:
            top1, top2 = p1 > 7, p2 > 7
            bow = -24 if (not top1 and not top2) else 30 if (top1 and top2) else 0
        self.t.link(c1, p1, r1, c2, p2, r2, bow)
        self.links.append(((c1, p1), (c2, p2)))

    # --- シミュレーション
    def simulate(self, nsw):
        """スイッチ S(nsw-1)…S0 の全組み合わせについて LED の値を返す。"""
        res = {}
        for bits in itertools.product((0, 1), repeat=nsw):
            sv = {nsw - 1 - i: b for i, b in enumerate(bits)}
            val = {}
            for chip, pin, n in self.sw:
                val[(chip, pin)] = sv[n]
            for _ in range(10):
                for (a, b) in self.links:
                    for x, y in ((a, b), (b, a)):
                        if x in val:
                            val[y] = val[x]
                for chip in self.chips:
                    for op, (f, ins) in GATES[chip].items():
                        if all((chip, p) in val for p in ins):
                            val[(chip, op)] = f(*[val[(chip, p)] for p in ins])
            res[bits] = {n: val[(chip, pin)] for chip, pin, n in self.led}
        return res

    def check(self, nsw, expect):
        for bits, leds in self.simulate(nsw).items():
            for n, f in expect.items():
                assert leds[n] == f(*bits), (self.t.s, bits, n, leds[n])

    def save(self, fname, steps):
        t = self.t
        t.s.h = 760
        half = (len(steps) + 1) // 2
        t.s.box(40, 686, 920, 26 + 17 * half, [], fill=LYEL, stroke=ORANGE)
        for i, st in enumerate(steps):
            t.s.text(60 + (i // half) * 460, 704 + (i % half) * 17, st, size=12, anchor="start")
        t.finish(fname, steps)


def f71():
    b = Build("7-1 f ＝ A・B ＋ B・C・D（74HC08 ＋ 74HC32）：CT-311S での配線例", [("74HC08", 3), ("74HC32", 17)])
    b.switch("74HC08", 1, 3)
    b.switch("74HC08", 2, 2)
    b.switch("74HC08", 5, 1)
    b.switch("74HC08", 10, 0, 0)
    b.link("74HC08", 2, "74HC08", 4)
    b.link("74HC08", 6, "74HC08", 9)
    b.link("74HC08", 3, "74HC32", 1)
    b.link("74HC08", 8, "74HC32", 2)
    b.out("74HC32", 3, 9)
    b.check(4, {9: lambda A, B, C, D: (A & B) | (B & C & D)})
    b.save("dc77_ct311s_w71_combo.svg", [
        "① 2 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC08：1 番 → S3（A）、2 番 → S2（B）",
        "③ 74HC08：5 番 → S1（C）、10 番 → S0（D）", "④ 74HC08 の 2 番 → 4 番（B を 2 回路目にも）",
        "⑤ 74HC08 の 6 番（B・C）→ 9 番", "⑥ 74HC08 の 3 番（A・B）→ 74HC32 の 1 番",
        "⑦ 74HC08 の 8 番（B・C・D）→ 74HC32 の 2 番", "⑧ 74HC32 の 3 番（f）→ L9"])


def xor_like(fname, title, xnor):
    b = Build(title, [("74HC04", 2), ("74HC08", 13), ("74HC32", 24)])
    b.switch("74HC04", 1, 1)
    b.switch("74HC04", 3, 0)
    if not xnor:
        b.link("74HC04", 2, "74HC08", 1)       # Ā
        b.link("74HC04", 3, "74HC08", 2)       # B
        b.link("74HC04", 1, "74HC08", 4)       # A
        b.link("74HC04", 4, "74HC08", 5)       # B̄
    else:
        b.link("74HC04", 1, "74HC08", 1)       # A
        b.link("74HC04", 3, "74HC08", 2)       # B
        b.link("74HC04", 2, "74HC08", 4)       # Ā
        b.link("74HC04", 4, "74HC08", 5)       # B̄
    b.link("74HC08", 3, "74HC32", 1)
    b.link("74HC08", 6, "74HC32", 2)
    b.out("74HC32", 3, 9)
    b.check(2, {9: (lambda A, B: A ^ B) if not xnor else (lambda A, B: 1 - (A ^ B))})
    t1, t2 = ("Ā", "B") if not xnor else ("A", "B")
    t3, t4 = ("A", "B̄") if not xnor else ("Ā", "B̄")
    b.save(fname, [
        "① 3 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC04：1 番 → S1（A）、3 番 → S0（B）",
        "③ 74HC04 の 2 番が Ā、4 番が B̄",
        f"④ 74HC08 の 1 番 ← {t1}、2 番 ← {t2}",
        f"⑤ 74HC08 の 4 番 ← {t3}、5 番 ← {t4}",
        "⑥ 74HC08 の 3 番 → 74HC32 の 1 番、6 番 → 2 番", "⑦ 74HC32 の 3 番（f）→ L9"])


def f72():
    xor_like("dc78_ct311s_w72_xor.svg", "7-2 EX-OR 回路（74HC04 ＋ 74HC08 ＋ 74HC32）：CT-311S での配線例", False)


def f73():
    xor_like("dc79_ct311s_w73_xnor.svg", "7-3 EX-NOR 回路（74HC04 ＋ 74HC08 ＋ 74HC32）：CT-311S での配線例", True)


def demorgan(fname, title, first, second, f1, f2, steps):
    b = Build(title, [(first, 2), ("74HC04", 13), (second, 24)])
    a_pin, b_pin, o_pin = (1, 2, 3) if first == "74HC00" else (2, 3, 1)
    b.switch(first, a_pin, 1)
    b.switch(first, b_pin, 0)
    b.out(first, o_pin, 9)
    b.link(first, a_pin, "74HC04", 1)
    b.link(first, b_pin, "74HC04", 3)
    b.link("74HC04", 2, second, 1)
    b.link("74HC04", 4, second, 2)
    b.out(second, 3, 8)
    b.check(2, {9: f1, 8: f2})
    b.save(fname, steps)


def f74():
    demorgan("dc80_ct311s_w74_demorgan1.svg", "7-4 ド・モルガンの定理（1）（74HC00 ＋ 74HC04 ＋ 74HC32）：CT-311S での配線例",
             "74HC00", "74HC32", lambda A, B: 1 - (A & B), lambda A, B: (1 - A) | (1 - B), [
                 "① 3 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC00：1 番 → S1（A）、2 番 → S0（B）",
                 "③ 74HC00 の 3 番（f1）→ L9", "④ 74HC00 の 1 番 → 74HC04 の 1 番、2 番 → 3 番",
                 "⑤ 74HC04 の 2 番（Ā）→ 74HC32 の 1 番", "⑥ 74HC04 の 4 番（B̄）→ 74HC32 の 2 番",
                 "⑦ 74HC32 の 3 番（f2）→ L8", "⑧ L9 と L8 が全行で同じなら成功"])


def f75():
    demorgan("dc81_ct311s_w75_demorgan2.svg", "7-5 ド・モルガンの定理（2）（74HC02 ＋ 74HC04 ＋ 74HC08）：CT-311S での配線例",
             "74HC02", "74HC08", lambda A, B: 1 - (A | B), lambda A, B: (1 - A) & (1 - B), [
                 "① 3 個とも 14 番 → ＋ 列、7 番 → － 列", "② 74HC02：2 番 → S1（A）、3 番 → S0（B）",
                 "③ 74HC02 の 1 番（f1）→ L9　※ 1 番が出力", "④ 74HC02 の 2 番 → 74HC04 の 1 番、3 番 → 3 番",
                 "⑤ 74HC04 の 2 番（Ā）→ 74HC08 の 1 番", "⑥ 74HC04 の 4 番（B̄）→ 74HC08 の 2 番",
                 "⑦ 74HC08 の 3 番（f2）→ L8", "⑧ L9 と L8 が全行で同じなら成功"])


def f76():
    b = Build("7-6 会社の決裁 f ＝ A(B＋C＋D) ＋ BCD（74HC32 ＋ 74HC08）：CT-311S での配線例", [("74HC32", 3), ("74HC08", 18)])
    b.switch("74HC08", 1, 3)
    b.switch("74HC32", 1, 2)
    b.switch("74HC32", 2, 1)
    b.switch("74HC32", 5, 0)
    b.link("74HC32", 3, "74HC32", 4)
    b.link("74HC32", 6, "74HC08", 2)
    b.link("74HC32", 1, "74HC08", 4)
    b.link("74HC32", 2, "74HC08", 5)
    b.link("74HC08", 6, "74HC08", 9)
    b.link("74HC32", 5, "74HC08", 10)
    b.link("74HC08", 3, "74HC32", 9)
    b.link("74HC08", 8, "74HC32", 10)
    b.out("74HC32", 8, 9, 0)
    b.check(4, {9: lambda A, B, C, D: (A & (B | C | D)) | (B & C & D)})
    b.save("dc82_ct311s_w76_vote.svg", [
        "① 2 個とも 14 番 → ＋ 列、7 番 → － 列", "② A：S3 → 74HC08 の 1 番",
        "③ B：S2 → 74HC32 の 1 番（→ 74HC08 の 4 番へも）", "④ C：S1 → 74HC32 の 2 番（→ 74HC08 の 5 番へも）",
        "⑤ D：S0 → 74HC32 の 5 番（→ 74HC08 の 10 番へも）", "⑥ 74HC32：3 番 → 4 番、6 番（B＋C＋D）→ 74HC08 の 2 番",
        "⑦ 74HC08：6 番（BC）→ 9 番。3 番 → 74HC32 の 9 番、8 番 → 10 番", "⑧ 74HC32 の 8 番（f）→ L9"])


def f77():
    b = Build("7-7 結婚の条件 X・Y（74HC04 ＋ 74HC08 ＋ 74HC32）：CT-311S での配線例", [("74HC04", 2), ("74HC08", 13), ("74HC32", 24)])
    b.switch("74HC08", 1, 2)
    b.switch("74HC08", 2, 1)
    b.switch("74HC04", 1, 0)
    b.link("74HC08", 3, "74HC08", 4)
    b.link("74HC04", 2, "74HC08", 5)
    b.out("74HC08", 6, 9)
    b.link("74HC08", 1, "74HC08", 9)
    b.link("74HC04", 2, "74HC08", 10)
    b.link("74HC08", 2, "74HC08", 12)
    b.link("74HC04", 2, "74HC08", 13)
    b.link("74HC08", 3, "74HC32", 1)
    b.link("74HC08", 8, "74HC32", 2)
    b.link("74HC32", 3, "74HC32", 4)
    b.link("74HC08", 11, "74HC32", 5)
    b.out("74HC32", 6, 8)
    b.check(3, {9: lambda A, B, C: A & B & (1 - C), 8: lambda A, B, C: (A & B) | (A & (1 - C)) | (B & (1 - C))})
    b.save("dc83_ct311s_w77_marriage.svg", [
        "① 3 個とも 14 番 → ＋ 列、7 番 → － 列", "② A：S2 → 74HC08 の 1 番（→ 9 番へも）",
        "③ B：S1 → 74HC08 の 2 番（→ 12 番へも）", "④ C：S0 → 74HC04 の 1 番。2 番が C̄",
        "⑤ C̄ → 74HC08 の 5・10・13 番", "⑥ 74HC08：3 番（AB）→ 4 番、6 番（X）→ L9",
        "⑦ 74HC32：1 番 ← 08 の 3 番、2 番 ← 08 の 8 番、3 番 → 4 番、5 番 ← 08 の 11 番", "⑧ 74HC32 の 6 番（Y）→ L8"])


if __name__ == "__main__":
    for f in (f71, f72, f73, f74, f75, f76, f77):
        f()
    print("ok")
