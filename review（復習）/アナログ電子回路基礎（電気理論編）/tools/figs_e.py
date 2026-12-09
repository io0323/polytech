"""第8章 追加：GND を使った回路図・ブレッドボード配線"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *
from bbsrx import SRX, P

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
    s = SVG(880, 560, "GNDを使った分圧回路の配線と測定")
    s.text(440, 24, "例1：5 V の分圧回路を SRX-42PS に組み、GND を基準に各点を測る", size=17, weight="bold")
    s.text(440, 44, "+5V は上の内側の列、GND は下の内側の列（本体の中でつながっている）", size=11, color=MUTED)
    bb = SRX(s, 40, 90, 16)
    bb.wire(("+5", 3), ("J", 3), RED)
    bb.res(("I", 3), ("I", 8), "2k", "R1 = 2 kΩ")
    bb.res(("H", 8), ("H", 13), "3k", "R2 = 3 kΩ", lpos="below")
    bb.wire(("F", 13), ("GND", 13), INK)
    for c, lab, col in ((3, "A：5 V", RED), (8, "B：3 V（出力）", PURPLE)):
        x, y = bb.H("G", c)
        s.text(x, y + 2, lab, size=11, color=col, weight="bold")
    com, vo = dmm_box(s, 330, 500, "3.00 V")
    g = bb.H("GND", 15)
    s.path(f"M{com[0]},{com[1]} C{com[0]-30},{com[1]+30} {g[0]+60},{g[1]+80} {g[0]},{g[1]}", color=INK, w=2.5)
    f8 = bb.H("F", 8)
    s.path(f"M{vo[0]},{vo[1]} C{vo[0]+40},{vo[1]+20} {f8[0]-80},{f8[1]+60} {f8[0]},{f8[1]}", color=RED, w=2.5)
    s.dot(*g, r=5, color=INK); s.dot(*f8, r=5, color=RED)
    s.box(560, 90, 300, 190, ["DMM の黒（COM）は", "下の GND 列に", "ワニ口で留めておく", "", "赤を当てる場所を変えるだけで",
                              "A・B・GND の電圧が順に測れる"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(560, 300, 300, 100, ["赤 → +5V 列：5.00 V", "赤 → 列8（F8 など）：3.00 V", "赤 → 列13（F13）：0.00 V"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig27_bb_gnd_divider.svg"))


def fig28():
    s = SVG(880, 600, "±15V電源とGND")
    s.text(440, 24, "例2：±15 V と GND ― GND は −15 V の列ではなく、下の内側の列", size=17, weight="bold")
    s.text(440, 44, "SRX-42PS：SW2 を ON、SW3 を ±15V に。+15V は上の外側、−15V は下の外側", size=11, color=MUTED)
    cx = 90
    flag(s, cx, 105, "+15 V")
    s.line(cx, 110, cx, 132)
    s.resistor(cx, 167, length=66, label="R1", value="10 kΩ", lside="right")
    s.line(cx, 200, cx, 260); s.dot(cx, 230)
    s.line(cx, 230, cx - 40, 230); s.circle(cx - 45, 230, 5, fill="#fff", stroke=PURPLE, sw=2.5)
    s.text(cx - 45, 212, "M", size=14, weight="bold", color=PURPLE)
    s.resistor(cx, 293, length=66, label="R2", value="10 kΩ", lside="right")
    s.line(cx, 326, cx, 348)
    s.circle(cx, 353, 5, fill="#fff", stroke=BLUE, sw=2.5)
    s.text(cx, 375, "−15 V", size=15, weight="bold", color=BLUE)
    s.text(cx, 410, "GND は回路に直接つながらず", size=11, color=MUTED)
    s.text(cx, 427, "「測る基準」として使う", size=11, color=MUTED)
    bb = SRX(s, 220, 90, 16, used=("+15", "GND", "-15"))
    bb.wire(("J", 3), ("+15", 3), "#ca8a04")
    bb.res(("I", 3), ("I", 8), "10k", "R1 = 10 kΩ")
    bb.res(("H", 8), ("H", 13), "10k", "R2 = 10 kΩ", lpos="below")
    bb.wire(("F", 13), ("-15", 14), BLUE)
    s.text(bb.H("G", 8)[0], bb.Y("G") + 2, "M", size=13, weight="bold", color=PURPLE)
    s.box(220, 480, 300, 110, ["+15V（上の外側）と +5V（上の内側）、", "GND（下の内側）と −15V（下の外側）を", "取り違えない", "",
                               "−15 V は一番低い電位。GND（0 V）とは別物"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(540, 480, 320, 110, ["黒（COM）を GND 列に当てて", "赤 → +15V 列：15.0 V", "赤 → 列8（M）：0.00 V", "赤 → −15V 列：−15.0 V"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig28_bb_dual_supply.svg"))


if __name__ == "__main__":
    fig26(); fig27(); fig28(); print("ok")
