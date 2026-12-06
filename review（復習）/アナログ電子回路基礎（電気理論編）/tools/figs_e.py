"""第8章 追加：GND を使った回路図・ブレッドボード配線"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *
from figs_c import BB, P, psu

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def flag(s, x, y, label, color=RED):
    """power label symbol: small circle + text above"""
    s.circle(x, y, 5, fill="#fff", stroke=color, sw=2.5)
    s.text(x, y - 16, label, size=15, weight="bold", color=color)


def dmm_box(s, x, y, val, color=PURPLE):
    s.rect(x - 46, y - 26, 92, 52, fill="#fde68a", stroke="#a16207", sw=2, rx=8)
    s.rect(x - 36, y - 18, 72, 24, fill="#d1d5db", stroke=INK, sw=1, rx=3)
    s.text(x, y - 6, val, size=14, weight="bold")
    s.text(x - 22, y + 16, "COM", size=9, weight="bold")
    s.text(x + 22, y + 16, "VΩ", size=9, weight="bold", color=RED)
    return (x - 22, y + 26), (x + 22, y + 26)


def fig26():
    s = SVG(880, 400, "GND記号を使った回路図")
    s.text(440, 26, "同じ回路の2つの描き方：GND 記号を使うと「ぐるっと1周」を描かなくてよい", size=17, weight="bold")
    # left: loop
    s.text(190, 62, "① ループで描く", size=15, weight="bold", color=MUTED)
    x1, x2, y1, y2 = 90, 290, 95, 335
    by = 215
    s.poly([(x1, by - 6), (x1, y1), (x2, y1), (x2, 120)])
    s.resistor(x2, 155, length=66, label="R1", value="2 kΩ", lside="left")
    s.line(x2, 188, x2, 242)
    s.resistor(x2, 275, length=66, label="R2", value="3 kΩ", lside="left")
    s.poly([(x2, 308), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by)
    s.text(x1 - 40, by, "5 V", size=15, weight="bold", anchor="end")
    s.text(440, 215, "＝", size=40, weight="bold", color=MUTED)
    # right: GND style
    s.text(690, 62, "② GND 記号で描く", size=15, weight="bold", color=BLUE)
    cx = 760
    flag(s, cx, 110, "+5 V")
    s.line(cx, 115, cx, 122)
    s.resistor(cx, 155, length=66, label="R1", value="2 kΩ", lside="left")
    s.line(cx, 188, cx, 242); s.dot(cx, 215)
    s.line(cx, 215, cx + 50, 215); s.circle(cx + 55, 215, 5, fill="#fff", stroke=PURPLE, sw=2.5)
    s.text(cx + 66, 215, "出力 3 V", size=13, anchor="start", color=PURPLE, weight="bold")
    s.resistor(cx, 275, length=66, label="R2", value="3 kΩ", lside="left")
    s.line(cx, 308, cx, 330); s.gnd(cx, 330)
    # source drawn separately
    sx = 590
    flag(s, sx, 150, "+5 V")
    s.line(sx, 155, sx, 205)
    s.battery(sx, 215)
    s.line(sx, 225, sx, 300); s.gnd(sx, 300)
    s.text(sx, 345, "電源も＋側と GND に分けて描く", size=12, color=MUTED)
    s.box(560, 360, 300, 30, "同じ名前のラベル・GND 記号どうしはつながっている", fill=LYEL, stroke=ORANGE, size=12)
    s.text(190, 370, "電源の−極 ＝ 0 V の基準（GND）", size=13, color=MUTED)
    s.save(os.path.join(OUT, "fig26_gnd_schematic.svg"))


def fig27():
    s = SVG(880, 470, "GNDを使った分圧回路の配線と測定")
    s.text(440, 24, "例1：5 V の分圧回路をブレッドボードに組み、GND を基準に各点を測る", size=17, weight="bold")
    bb = BB(s, 190, 90, 16, top=("+5V", "GND"))
    pp, pm = psu(s, 30, 110, "5.00 V")
    s.poly([pp, (pp[0], 90), bb.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 116), bb.H("-", 1)], color=INK, w=5)
    s.text(85, 205, "黒（−）端子 ＝ GND", size=11, color=INK, weight="bold")
    bb.wire(("+", 3), ("a", 3), RED)
    bb.res(("b", 3), ("b", 8), "2k", "R1 = 2 kΩ", dy=-16)
    bb.res(("c", 8), ("c", 13), "3k", "R2 = 3 kΩ", dy=18)
    bb.wire(("d", 13), ("-", 13), INK)
    for c, lab, col in ((3, "A：5 V", RED), (8, "B：3 V（出力）", PURPLE), (13, "GND：0 V", INK)):
        x, y = bb.H("e", c)
        s.text(x, y + 26, lab, size=12, color=col, weight="bold")
    # DMM
    com, vo = dmm_box(s, 330, 410, "3.00 V")
    g = bb.H("-", 15)
    # black clip to GND rail at col 15: route right side
    s.path(f"M{com[0]},{com[1]} C{com[0]-40},{com[1]+40} 640,470 640,{g[1]+60} L640,{g[1]+10} L{g[0]},{g[1]}", color=INK, w=2.5)
    e8 = bb.H("e", 8)
    s.path(f"M{vo[0]},{vo[1]} C{vo[0]+20},{vo[1]+20} {e8[0]},{e8[1]+90} {e8[0]},{e8[1]}", color=RED, w=2.5)
    s.dot(*g, r=5, color=INK); s.dot(*e8, r=5, color=RED)
    s.box(660, 70, 205, 210, ["DMM の黒（COM）は", "GND レールに", "ワニ口で留めておく", "", "赤を当てる場所を", "変えるだけで", "A・B・GND の電圧が", "順に測れる"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(660, 300, 205, 100, ["赤→ ＋5V レール：5.00 V", "赤→ 列8（B）：3.00 V", "赤→ 列13（GND）：0.00 V"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig27_bb_gnd_divider.svg"))


def fig28():
    s = SVG(880, 560, "±15V電源とGND")
    s.text(440, 24, "例2：±15 V 電源 ― GND は「−端子」ではなく真ん中の端子", size=17, weight="bold")
    # schematic (left)
    cx = 110
    flag(s, cx, 85, "+15 V")
    s.line(cx, 90, cx, 112)
    s.resistor(cx, 147, length=66, label="R1", value="10 kΩ", lside="right")
    s.line(cx, 180, cx, 240); s.dot(cx, 210)
    s.line(cx, 210, cx - 40, 210); s.circle(cx - 45, 210, 5, fill="#fff", stroke=PURPLE, sw=2.5)
    s.text(cx - 45, 192, "M", size=14, weight="bold", color=PURPLE)
    s.resistor(cx, 273, length=66, label="R2", value="10 kΩ", lside="right")
    s.line(cx, 306, cx, 328)
    s.circle(cx, 333, 5, fill="#fff", stroke=BLUE, sw=2.5)
    s.text(cx, 355, "−15 V", size=15, weight="bold", color=BLUE)
    s.text(cx, 395, "GND は回路に直接つながらず", size=11, color=MUTED)
    s.text(cx, 412, "「測る基準」として使う", size=11, color=MUTED)
    # breadboard (right)
    bb = BB(s, 330, 90, 16, top=("+15V", "GND"), bottom=("GND", "−15V"))
    # PSU with 3 terminals
    px, py = 195, 300
    s.rect(px, py, 110, 100, fill=LGRAY, stroke=INK, sw=2, rx=8)
    s.text(px + 55, py + 84, "±15 V 電源", size=11, weight="bold")
    terms = [(px + 22, RED, "+15"), (px + 55, INK, "COM"), (px + 88, BLUE, "−15")]
    for x, c, lab in terms:
        s.circle(x, py + 16, 7, fill=c, stroke=INK, sw=1)
        s.text(x, py + 40, lab, size=11, weight="bold", color=c)
    s.text(px + 55, py + 60, "COM ＝ GND", size=11, weight="bold")
    p15, pc, m15 = (px + 22, py + 9), (px + 55, py + 9), (px + 88, py + 9)
    t1, tg, bm = bb.H("+", 1), bb.H("-", 1), bb.H("b-", 1)
    s.poly([p15, (p15[0], 70), (t1[0] - 30, 70), (t1[0] - 30, t1[1]), t1], color=RED, w=4)
    s.poly([pc, (pc[0], 120), (tg[0] - 20, 120), (tg[0] - 20, tg[1]), tg], color=INK, w=4)
    s.poly([m15, (m15[0], py - 10), (bm[0] - 10, py - 10), (bm[0] - 10, bm[1]), bm], color=BLUE, w=4)
    # link top GND and bottom GND at col 16
    a, b = bb.H("-", 16), bb.H("b+", 16)
    s.poly([a, (a[0] + 16, a[1]), (b[0] + 16, b[1]), b], color=INK, w=4)
    s.dot(*a, r=4, color=INK); s.dot(*b, r=4, color=INK)
    # circuit
    bb.wire(("+", 3), ("a", 3), RED)
    bb.res(("b", 3), ("b", 8), "10k", "R1 = 10 kΩ", dy=-16)
    bb.res(("c", 8), ("c", 13), "10k", "R2 = 10 kΩ", dy=18)
    bb.wire(("e", 13), ("b-", 13), BLUE)
    s.text(bb.H("d", 8)[0], bb.H("d", 8)[1] + 2, "M", size=13, weight="bold", color=PURPLE)
    s.box(330, 430, 250, 116, ["上の GND と下の GND を", "ジャンパでつなぐ（列16の外側）", "", "−15 V は一番低い電位。", "GND（0 V）とは別物"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(600, 430, 265, 116, ["黒（COM）を GND に当てて", "赤→ ＋15V レール： 15.0 V", "赤→ 列8（M）：   0.00 V", "赤→ −15V レール：−15.0 V"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig28_bb_dual_supply.svg"))


if __name__ == "__main__":
    fig26(); fig27(); fig28(); print("ok")
