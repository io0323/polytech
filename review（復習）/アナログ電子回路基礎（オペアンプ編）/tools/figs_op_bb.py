"""アナログ電子回路基礎（オペアンプ編）：ブレッドボード配線サンプル（SRX-42PS）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figs_op import *  # noqa: F401,F403  (SVG, BBF, colors, save)

R2K = ["#dc2626", "#111827", "#dc2626", "#d4a017"]   # 赤黒赤金
R1K = ["#8b4513", "#111827", "#dc2626", "#d4a017"]   # 茶黒赤金

RAIL_5 = {"T+": ("+5V", RED), "T-": ("GND", INK), "B-": ("GND", INK), "B+": ("+5V", RED)}
RAIL_12 = {"T+": ("+12V", RED), "T-": ("GND", INK), "B-": ("GND", INK), "B+": ("−12V", BLUE)}


def lead(s, bb, hole, text, color):
    x, y = bb.H(*hole)
    s.line(54, y, x, y, color=color, w=4)
    s.dot(x, y, r=3.5, color=color)
    s.text(50, y, text, size=10, anchor="end", color=color, weight="bold")


def chip(s, bb):
    xa, ya = bb.H("e", 10); xb, yb = bb.H("f", 13)
    s.rect(xa - 10, ya - 2, (xb - xa) + 20, (yb - ya) + 4, fill="#374151", stroke=INK, sw=1.5, rx=3)
    s.path(f"M{xa-10},{(ya+yb)/2-7} A7,7 0 0 1 {xa-10},{(ya+yb)/2+7}", fill="#fafaf9", color="#fafaf9", w=1)
    s.text((xa + xb) / 2, (ya + yb) / 2, "LM358", size=10, color="#fff", weight="bold")
    for i in range(4):
        s.text(bb.H("f", 10 + i)[0], bb.Y("f") + 13, str(1 + i), size=9, color=PURPLE, weight="bold")
        s.text(bb.H("e", 10 + i)[0], bb.Y("e") - 12, str(8 - i), size=9, color=PURPLE, weight="bold")
        s.dot(*bb.H("f", 10 + i), r=3, color="#d1d5db"); s.dot(*bb.H("e", 10 + i), r=3, color="#d1d5db")


def pot(s, bb):
    """半固定抵抗：端子1=c3、ワイパ2=c4、端子3=c5"""
    for i, lab in enumerate(("1", "2", "3")):
        x, y = bb.H("c", 3 + i)
        s.line(x, y, x, y - 14, color="#9ca3af", w=2.5); s.dot(x, y, 3, "#6b7280")
        s.text(x, y + 13, lab, size=9, weight="bold", color=PURPLE)
    x, y = bb.H("c", 4)
    s.rect(x - 30, y - 38, 60, 24, fill="#1d4ed8", stroke=INK, sw=1.5, rx=4)
    s.circle(x, y - 26, 8, fill="#e5e7eb", stroke=INK, sw=1.2)
    s.line(x - 6, y - 26, x + 6, y - 26, color=INK, w=2)
    s.text(x + 36, y - 26, "VR", size=10, anchor="start", weight="bold", color=BLUE)


def common_unused_b(bb):
    bb.wire(("c", 11), ("c", 12), TEAL, w=3)      # pin7-pin6
    bb.wire(("a", 13), ("T-", 13), INK, w=3)     # pin5 -> GND


def legend(s, y, left, right):
    s.box(30, y, 420, 22 + 17 * len(left), left, fill=LYEL, stroke=ORANGE, size=12)
    s.box(470, y, 420, 22 + 17 * len(right), right, fill=LBLUE, stroke=BLUE, size=12)


def board(title, rails, h=560):
    s = SVG(930, h, title)
    s.text(465, 22, title, size=17, weight="bold")
    bb = BBF(s, 92, 80, 30, rails=rails)
    return s, bb


def power_pm12(s, bb):
    lead(s, bb, ("T+", 1), "+12V", RED)
    lead(s, bb, ("T-", 1), "GND", INK)
    lead(s, bb, ("B+", 1), "−12V", BLUE)
    bb.wire(("T-", 29), ("B-", 29), INK, w=3)       # GND 同士を連結
    lead(s, bb, ("a", 3), "+5V", ORANGE)              # VR 用 +5V（本体の +5V 端子から）
    bb.wire(("a", 5), ("T-", 5), INK, w=3)           # VR 端子3 → GND
    bb.wire(("a", 10), ("T+", 10), RED, w=3)         # pin8 → +12V
    bb.wire(("j", 13), ("B+", 13), BLUE, w=3)        # pin4 → −12V


def bb_comparator():
    s, bb = board("比較回路のサンプル配線（単一電源 +5 V）", RAIL_5)
    lead(s, bb, ("T+", 1), "+5V", RED); lead(s, bb, ("T-", 1), "GND", INK)
    bb.wire(("T+", 30), ("B+", 30), RED, w=3); bb.wire(("T-", 29), ("B-", 29), INK, w=3)
    pot(s, bb)
    bb.wire(("a", 3), ("T+", 3), RED, w=3); bb.wire(("a", 5), ("T-", 5), INK, w=3)
    chip(s, bb)
    bb.wire(("a", 10), ("T+", 10), RED, w=3); bb.wire(("j", 13), ("B-", 13), INK, w=3)
    common_unused_b(bb)
    bb.wire(("d", 4), ("h", 12), GREEN, w=3)                 # Vi -> pin3
    bb.res(("B+", 17), ("j", 17), R2K); s.text(bb.H("j", 17)[0] + 12, bb.Y("B-") + 2, "2kΩ", size=10, weight="bold", anchor="start")
    bb.res(("i", 17), ("i", 21), R1K); s.text(bb.H("i", 19)[0], bb.Y("i") + 18, "1kΩ", size=10, weight="bold")
    bb.wire(("j", 21), ("B-", 21), INK, w=3)
    bb.wire(("g", 17), ("g", 11), PURPLE, w=3)               # Vref -> pin2
    s.circle(*bb.H("g", 10), 7, fill="none", stroke=ORANGE, sw=2.5)
    s.text(bb.H("g", 10)[0] - 10, bb.Y("g") + 2, "Vo", size=10, anchor="end", color=ORANGE, weight="bold")
    legend(s, 470, ["VR：端子1 → c3（+5V）、ワイパ → c4、端子3 → c5（GND）", "緑：Vi（d4）→ 3番の列（h12）",
                    "2 kΩ：下の+5Vレール → j17、1 kΩ：i17〜i21、j21 → GND", "紫：Vref（g17）→ 2番の列（g11）"],
           ["LM358：1〜4番 f10〜f13、8〜5番 e10〜e13", "8番：a10 → +5V、4番：j13 → GND",
            "青緑：使わない B 回路（c11–c12、a13 → GND）", "DMM：Vo は g10（○）、Vi は b4、Vref は h17"])
    save(s, "op15_bb_comparator.svg")


def bb_noninv():
    s, bb = board("非反転増幅回路のサンプル配線（±12 V、Av ＝ 3）", RAIL_12)
    pot(s, bb); power_pm12(s, bb); chip(s, bb); common_unused_b(bb)
    bb.wire(("d", 4), ("h", 12), GREEN, w=3)                 # Vi -> pin3 (+)
    bb.wire(("g", 11), ("g", 14), PURPLE, w=3)               # pin2 (−) -> col14
    bb.res(("i", 10), ("i", 14), R2K); s.text(bb.H("i", 12)[0], bb.Y("i") + 18, "R1 2kΩ", size=10, weight="bold")
    bb.res(("h", 14), ("h", 18), R1K); s.text(bb.H("h", 16)[0], bb.Y("h") - 14, "R2 1kΩ", size=10, weight="bold")
    bb.wire(("j", 18), ("B-", 18), INK, w=3)
    s.circle(*bb.H("g", 10), 7, fill="none", stroke=ORANGE, sw=2.5)
    s.text(bb.H("g", 10)[0] - 10, bb.Y("g") + 2, "Vo", size=10, anchor="end", color=ORANGE, weight="bold")
    legend(s, 470, ["電源：+12V → 上の外側、GND → 上の内側、−12V → 下の外側", "上下の GND を列29でつなぐ／+5V は a3 へ直接",
                    "緑：Vi（d4）→ ＋入力 3番の列（h12）", "紫：−入力 2番（g11）→ 列14（g14）"],
           ["R1 2 kΩ（帰還）：出力の列 i10 〜 列14 i14", "R2 1 kΩ：h14 〜 h18、j18 → GND",
            "8番：a10 → +12V、4番：j13 → −12V（GND ではない）", "DMM：Vo は g10（○）、Vi は b4"])
    save(s, "op16_bb_noninverting.svg")


def bb_inv():
    s, bb = board("反転増幅回路のサンプル配線（±12 V、Av ＝ −2）", RAIL_12)
    pot(s, bb); power_pm12(s, bb); chip(s, bb); common_unused_b(bb)
    bb.wire(("d", 4), ("h", 7), GREEN, w=3)                  # Vi -> col7
    bb.res(("i", 7), ("i", 11), R1K); s.text(bb.H("i", 9)[0], bb.Y("i") + 18, "R1 1kΩ", size=10, weight="bold")
    bb.wire(("j", 12), ("B-", 12), INK, w=3)                 # pin3 (+) -> GND
    bb.wire(("g", 11), ("g", 16), PURPLE, w=3)               # pin2 (−) -> col16
    bb.res(("h", 10), ("h", 16), R2K); s.text(bb.H("h", 14.5)[0], bb.Y("i") + 2, "R2 2kΩ", size=10, weight="bold")
    s.circle(*bb.H("g", 10), 7, fill="none", stroke=ORANGE, sw=2.5)
    s.text(bb.H("g", 10)[0] - 10, bb.Y("g") + 2, "Vo", size=10, anchor="end", color=ORANGE, weight="bold")
    legend(s, 470, ["電源：+12V → 上の外側、GND → 上の内側、−12V → 下の外側", "上下の GND を列29でつなぐ／+5V は a3 へ直接",
                    "緑：Vi（d4）→ 列7（h7）", "R1 1 kΩ：i7 〜 i11（−入力 2番の列）"],
           ["＋入力 3番：j12 → GND", "紫：−入力（g11）→ 列16（g16）、R2 2 kΩ：h10 〜 h16",
            "8番：a10 → +12V、4番：j13 → −12V", "DMM：Vo は g10（○）、Vi は g7（R1 の入口）"])
    save(s, "op17_bb_inverting.svg")


def bb_follower():
    s, bb = board("ボルテージフォロワのサンプル配線（±12 V、負荷 1 kΩ）", RAIL_12)
    pot(s, bb); power_pm12(s, bb); chip(s, bb); common_unused_b(bb)
    bb.wire(("d", 4), ("h", 12), GREEN, w=3)                 # Vi -> pin3
    bb.wire(("g", 10), ("g", 11), PURPLE, w=3)               # out -> (−)
    bb.res(("i", 10), ("i", 15), R1K); s.text(bb.H("i", 12.5)[0], bb.Y("i") + 18, "負荷 1kΩ", size=10, weight="bold")
    bb.wire(("j", 15), ("B-", 15), INK, w=3)
    s.circle(*bb.H("h", 10), 7, fill="none", stroke=ORANGE, sw=2.5)
    s.text(bb.H("h", 10)[0] - 10, bb.Y("h") + 2, "Vo", size=10, anchor="end", color=ORANGE, weight="bold")
    legend(s, 470, ["電源：+12V → 上の外側、GND → 上の内側、−12V → 下の外側", "上下の GND を列29でつなぐ／+5V は a3 へ直接",
                    "緑：Vi（d4）→ ＋入力 3番の列（h12）", "紫：出力 1番（g10）→ −入力 2番（g11）"],
           ["負荷 1 kΩ：i10 〜 i15、j15 → GND", "8番：a10 → +12V、4番：j13 → −12V",
            "比較実験：1 kΩ を b4 と上の GND レールの間に直接挿す", "DMM：Vo は h10（○）、Vi は b4"])
    save(s, "op18_bb_follower.svg")


if __name__ == "__main__":
    for f in (bb_comparator, bb_noninv, bb_inv, bb_follower):
        f()
    print("ok")
