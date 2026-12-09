"""第8章：ブレッドボード配線図（サンハヤト SRX-42PS）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import *
from bbsrx import SRX, P, tester

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)

NOTE = "SRX-42PS（列 1〜16 を抜き出し）。+5V は SW1 を ON にすると上の内側の列に出る"


def fig21():
    s = SVG(880, 930, "ブレッドボード配線例：抵抗1本")
    s.text(440, 24, "実習 0-5：5 V と 1 kΩ の回路を SRX-42PS に組む", size=18, weight="bold")
    s.text(440, 44, NOTE, size=11, color=MUTED)
    # panel 1
    s.text(30, 72, "① 通常の配線", size=15, weight="bold", anchor="start", color=BLUE)
    bb = SRX(s, 40, 110, 16)
    bb.wire(("+5", 3), ("J", 3), RED)
    bb.res(("I", 3), ("I", 9), "1k", "R = 1 kΩ（茶黒赤金）")
    bb.wire(("F", 9), ("GND", 9), INK)
    s.text(bb.H("J", 3)[0] + 8, bb.Y("H") + 2, "a部", size=12, color=PURPLE, weight="bold", anchor="start")
    s.text(bb.H("F", 9)[0] + 8, bb.Y("C"), "b部", size=12, color=PURPLE, weight="bold", anchor="start")
    s.box(560, 110, 300, 150, ["列3（上） ＝ +5V につながる点", "列9（上） ＝ GND につながる点", "抵抗は列3と列9に“またがせる”",
                               "（同じ列に両足を挿さない）", "F9 → GND 列は、溝と下半分を", "またぐ長めのジャンパ線"], fill=LYEL, stroke=ORANGE, size=12)
    # panel 2
    s.line(20, 482, 860, 482, color="#e5e7eb", w=2)
    s.text(30, 506, "② a部の電流を測る：赤ジャンパを外し、テスター（mA）を間に入れる", size=15, weight="bold", anchor="start", color=BLUE)
    bb2 = SRX(s, 40, 570, 16)
    bb2.res(("I", 3), ("I", 9), "1k")
    bb2.wire(("F", 9), ("GND", 9), INK)
    tx, ty = bb2.H("+5", 7)[0] + 6, 532
    tester(s, tx, ty, "A", BLUE)
    a = bb2.H("+5", 3); b = bb2.H("J", 3)
    s.path(f"M{tx-17},{ty} C{a[0]-10},{ty} {a[0]},{ty+10} {a[0]},{a[1]}", color=RED, w=3)
    s.path(f"M{tx+17},{ty} C{tx+70},{ty} {b[0]+40},{b[1]-40} {b[0]},{b[1]}", color=INK, w=3)
    s.dot(*a, r=4, color=RED); s.dot(*b, r=4, color=INK)
    s.box(560, 570, 300, 110, ["赤リード → +5V 列（列3 の上）", "黒リード → J3（抵抗側）", "表示 5 mA 前後なら OK", "測り終えたらジャンパを戻す"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig21_bb_single_resistor.svg"))


def fig22():
    s = SVG(880, 520, "ブレッドボード配線例：直列")
    s.text(440, 24, "実習 0-4（2-33）：直列回路（2 kΩ＋3 kΩ、5 V）の配線と電圧測定", size=18, weight="bold")
    s.text(440, 44, NOTE, size=11, color=MUTED)
    bb = SRX(s, 40, 90, 16)
    bb.wire(("+5", 3), ("J", 3), RED)
    bb.res(("I", 3), ("I", 8), "2k", "R1 = 2 kΩ")
    bb.res(("H", 8), ("H", 13), "3k", "R2 = 3 kΩ", lpos="below")
    bb.wire(("F", 13), ("GND", 13), INK)
    for c, lab, col in ((3, "A（5 V）", RED), (8, "B（3 V）", PURPLE)):
        x, y = bb.H("G", c)
        s.text(x, y + 2, lab, size=11, color=col, weight="bold")
    s.text(bb.H("G", 13)[0] + 10, bb.Y("G") + 2, "C（0 V）", size=11, color=BLUE, weight="bold", anchor="start")
    tester(s, 200, 490, "V", PURPLE)
    a = bb.H("F", 3); b = bb.H("F", 8)
    s.path(f"M183,490 C{a[0]},490 {a[0]-30},{a[1]+40} {a[0]},{a[1]}", color=RED, w=2.5)
    s.path(f"M217,490 C{b[0]},490 {b[0]+30},{b[1]+60} {b[0]},{b[1]}", color=INK, w=2.5)
    s.dot(*a, r=4, color=RED); s.dot(*b, r=4, color=INK)
    s.text(230, 490, "VR1：赤 → F3、黒 → F8 で 2 V", size=12, color=PURPLE, anchor="start", weight="bold")
    s.box(560, 90, 300, 160, ["直列は「部品どうしが", "同じ列（ノード）で 1 か所ずつつながる」", "", "R1 の右足（I8）と R2 の左足（H8）が",
                              "どちらも列8"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(560, 265, 300, 130, ["VR2 は 列8（赤）と 列13（黒）で 3 V", "", "電流は赤ジャンパ（+5V 列〜J3）を", "外してテスターを挟む"],
          fill=LGRAY, stroke=MUTED, size=12)
    s.save(os.path.join(OUT, "fig22_bb_series.svg"))


def fig23():
    s = SVG(880, 500, "ブレッドボード配線例：並列")
    s.text(440, 24, "実習 0-9：並列回路（1 kΩ ∥ 2 kΩ、5 V）の配線と枝電流の測定", size=18, weight="bold")
    s.text(440, 44, NOTE, size=11, color=MUTED)
    bb = SRX(s, 40, 90, 16)
    bb.wire(("+5", 3), ("J", 3), RED)
    bb.res(("I", 3), ("I", 11), "1k", "R1 = 1 kΩ")
    bb.res(("G", 3), ("G", 11), "2k", "R2 = 2 kΩ", lpos="below")
    bb.wire(("F", 11), ("GND", 11), INK)
    s.text(bb.H("H", 3)[0] - 12, bb.Y("H") + 2, "A", size=12, color=RED, weight="bold", anchor="end")
    s.text(bb.H("H", 11)[0] + 12, bb.Y("H") + 2, "B（GND 側）", size=11, color=BLUE, weight="bold", anchor="start")
    s.box(560, 90, 300, 140, ["並列は「両端が同じ 2 つの列（ノード）」", "", "R1・R2 とも", "列3 と 列11 にまたがる",
                              "（I 段と G 段に分けて挿す）"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(560, 245, 300, 140, ["IR1 を測るには：", "R1 の左足を空いている列（例：列5）へ移し、", "テスターを 列3（赤）〜 列5（黒）に入れる",
                               "→ 5 mA 前後。IR2 も同様で 2.5 mA 前後", "全体 I は赤ジャンパの位置で 7.5 mA 前後"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "fig23_bb_parallel.svg"))


if __name__ == "__main__":
    fig21(); fig22(); fig23()
    print("ok")
