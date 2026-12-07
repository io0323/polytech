"""ダイオードとトランジスタ編：実習の配線図（ブレッドボード）"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *
import figs_c
from figs_c import BB, P, psu

figs_c.BANDS.update({"300": ["#f97316", "#111827", "#8b4513", "#d4a017"],
                     "330": ["#f97316", "#f97316", "#8b4513", "#d4a017"],
                     "30k": ["#f97316", "#111827", "#f97316", "#d4a017"]})

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def bb_led(bb, s, ca, ck, row="c", color="#fecaca", stroke=RED):
    """LED with anode in column ca, cathode in column ck (adjacent)."""
    a, k = bb.H(row, ca), bb.H(row, ck)
    mx = (a[0] + k[0]) / 2
    top = a[1] - 46
    s.line(a[0], a[1], a[0], top + 26, color="#9ca3af", w=2.5)
    s.line(k[0], k[1], k[0], top + 30, color="#9ca3af", w=2.5)
    s.path(f"M{mx-15},{top+26} L{mx-15},{top+12} A15,15 0 0 1 {mx+15},{top+12} L{mx+15},{top+26} Z", fill=color, color=stroke, w=2)
    s.line(mx - 19, top + 26, mx + 19, top + 26, color=stroke, w=3)
    s.dot(*a, r=3.5, color="#6b7280"); s.dot(*k, r=3.5, color="#6b7280")
    s.text(a[0] - 4, a[1] + 16, "A", size=10, weight="bold", color=RED)
    s.text(k[0] + 4, k[1] + 16, "K", size=10, weight="bold", color=BLUE)


def bb_tr(bb, s, c1, row="c", labels=("E", "C", "B"), name="2SC1815", h=50):
    pts = [bb.H(row, c1 + i) for i in range(3)]
    mx = pts[1][0]
    top = pts[0][1] - h
    for p in pts:
        s.line(p[0], p[1], p[0], top + 24, color="#9ca3af", w=2.5)
        s.dot(*p, r=3.5, color="#6b7280")
    s.path(f"M{mx-26},{top+24} L{mx-26},{top+4} A26,22 0 0 1 {mx+26},{top+4} L{mx+26},{top+24} Z", fill="#1f2937", color=INK, w=1.5)
    s.text(mx, top + 12, name, size=8, color="#fff", weight="bold")
    for p, lab in zip(pts, labels):
        s.text(p[0], p[1] + 16, lab, size=10, weight="bold", color=PURPLE)


def f15_bb_led():
    s = SVG(880, 440, "LED回路の配線")
    s.text(440, 24, "実習：LED 回路（5 V・300 Ω・赤色 LED）の配線と測定", size=17, weight="bold")
    bb = BB(s, 190, 90, 16, top=("+5V", "GND"))
    pp, pm = psu(s, 30, 110, "5.00 V")
    s.poly([pp, (pp[0], 90), bb.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 116), bb.H("-", 1)], color=INK, w=5)
    bb.wire(("+", 3), ("a", 3), RED)
    bb.res(("b", 3), ("b", 9), "300", "R = 300 Ω（橙黒茶金）", dy=-16)
    bb_led(bb, s, 9, 10, row="e")
    bb.wire(("a", 10), ("-", 10), INK)
    for c, lab, col in ((3, "列3：+5 V", RED), (9, "列9：A 側", ORANGE), (10, "", BLUE)):
        x, y = bb.H("e", c)
        if lab:
            s.text(x, y + 30, lab, size=11, color=col, weight="bold")
    s.text(bb.H("e", 10)[0] + 30, bb.H("e", 10)[1] + 30, "列10：K 側 → GND", size=11, color=BLUE, weight="bold", anchor="start")
    s.box(660, 60, 205, 165, ["LED は長い足（A）を", "抵抗側の列9、", "短い足（K）を", "GND 側の列10 に挿す", "", "逆に挿すと光らない"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(40, 330, 810, 92, ["測定（DMM の黒は GND レール）：  赤 → +5V レール：5.00 V  ／  赤 → 列9：約 2 V（LED の VF）",
                             "R の電圧 ＝ 5.00 − 2.0 ＝ 約 3 V  →  電流 I ＝ 3 V ÷ 300 Ω ＝ 10 mA（回路を切らずに求める）"], fill=LBLUE, stroke=BLUE, size=13)
    s.save(os.path.join(OUT, "dt15_bb_led.svg"))


def f16_pinout():
    s = SVG(880, 350, "2SC1815のピン配置")
    s.text(440, 24, "2SC1815（TO-92）のピン配置と、DMM のダイオードテストでの確認", size=17, weight="bold")
    x, y = 170, 70
    s.path(f"M{x-60},{y+110} L{x-60},{y+40} A60,50 0 0 1 {x+60},{y+40} L{x+60},{y+110} Z", fill="#1f2937", color=INK, w=2)
    s.text(x, y + 70, "C1815", size=16, color="#fff", weight="bold")
    s.text(x, y + 92, "Y", size=14, color="#fde68a", weight="bold")
    for i, lab in enumerate(("E", "C", "B")):
        lx = x - 30 + i * 30
        s.line(lx, y + 110, lx, y + 190, color="#9ca3af", w=5)
        s.text(lx, y + 208, lab, size=18, weight="bold", color=PURPLE)
    s.text(x, y + 236, "平らな面（文字がある面）を手前、足を下にして", size=12, color=MUTED)
    s.text(x, y + 254, "左から E・C・B", size=13, weight="bold")
    rows = [("赤 → B、黒 → E", "0.6〜0.7 V", "B−E 間はダイオード（順方向）"),
            ("赤 → B、黒 → C", "0.6〜0.7 V", "B−C 間もダイオード（順方向）"),
            ("赤 → E または C、黒 → B", "O.L", "逆方向なので流れない"),
            ("C − E 間（どちら向きも）", "O.L", "ベース電流がないので OFF")]
    s.text(640, 66, "DMM のダイオードテスト（NPN の場合）", size=14, weight="bold")
    for i, (a, b, c) in enumerate(rows):
        yy = 86 + i * 50
        s.rect(400, yy, 460, 44, fill=LGRAY if i % 2 else "#fff", stroke="#d1d5db", sw=1, rx=6)
        s.text(412, yy + 14, a, size=12, anchor="start", weight="bold")
        s.text(412, yy + 32, c, size=11, anchor="start", color=MUTED)
        s.text(850, yy + 22, b, size=14, anchor="end", weight="bold", color=BLUE if b != "O.L" else RED)
    s.text(630, 312, "この通りなら NPN トランジスタは正常（どこかが 0 V 付近ならショート）", size=11, color=MUTED)
    s.save(os.path.join(OUT, "dt16_2sc1815_pinout.svg"))


def f17_bb_switch():
    s = SVG(880, 470, "トランジスタでLEDをON/OFF")
    s.text(440, 24, "補足実習：トランジスタで LED を ON/OFF する（スイッチング回路）", size=17, weight="bold")
    bb = BB(s, 190, 90, 16, top=("+5V", "GND"))
    pp, pm = psu(s, 30, 110, "5.00 V")
    s.poly([pp, (pp[0], 90), bb.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 116), bb.H("-", 1)], color=INK, w=5)
    # load: +5V -> 330 ohm (col3-col7) -> LED A col7? use LED A col 8, K col 9 -> collector col 10? use jumper
    bb.wire(("+", 3), ("a", 3), RED)
    bb.res(("b", 3), ("b", 7), "330", "330 Ω", dy=-16)
    bb_led(bb, s, 7, 8, row="d")
    bb_tr(bb, s, 10, row="d", labels=("E", "C", "B"))
    bb.wire(("e", 8), ("e", 11), BLUE)  # LED K -> collector (col11)
    bb.wire(("a", 10), ("-", 10), INK)  # emitter -> GND
    bb.res(("b", 12), ("b", 16), "10k", "Rb = 10 kΩ", dy=-16)
    # input switch: jumper from col16 to +5V (ON) or GND (OFF)
    a = bb.H("a", 16)
    s.poly([a, (a[0], bb.H("+", 16)[1] + 6)], color=ORANGE, w=5, dash="8 5")
    s.dot(*bb.H("+", 16), r=5, color=ORANGE)
    s.text(640, 304, "オレンジの線（入力）を +5V レールに挿すと ON、GND レールに挿し替えると OFF", size=12, anchor="end", color=ORANGE, weight="bold")
    s.box(40, 330, 400, 120, ["列の割り当て", "列3：+5V ／ 列7：R と LED の A", "列8：LED の K → 青線で列11（C）",
                              "列10：E → GND ／ 列12：B ／ 列16：入力"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(460, 330, 400, 120, ["計算（3-4 スイッチング回路の方法）", "IC ＝（5 − 2 − 0.2）÷ 330 ≈ 8.5 mA",
                               "必要な IB ＝ 8.5 ÷ 120 ≈ 0.07 mA → 約5倍で 0.35 mA", "Rb ＝ 4.4 ÷ 0.35 mA ≈ 12.6 kΩ → 10 kΩ"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "dt17_bb_switching.svg"))


def res_v(bb, s, top, bottom, val, label=None, side="right"):
    """vertical resistor between two holes in the same column"""
    a, b = bb.H(*top), bb.H(*bottom)
    x = a[0]
    s.line(x, a[1], x, b[1], color="#9ca3af", w=2.5)
    s.dot(*a, r=3.5, color="#6b7280"); s.dot(*b, r=3.5, color="#6b7280")
    my = (a[1] + b[1]) / 2
    s.rect(x - 8, my - 22, 16, 44, fill="#e8d3a8", stroke="#a16207", sw=1.5, rx=7)
    for i, col in enumerate(figs_c.BANDS[val]):
        by = my - 15 + i * 8 + (5 if i == 3 else 0)
        s.rect(x - 8, by - 2, 16, 4, fill=col, stroke="none")
    if label:
        s.text(x + (12 if side == "right" else -12), my, label, size=10, weight="bold", anchor="start" if side == "right" else "end")


def cap(bb, s, h1, h2, label):
    a, b = bb.H(*h1), bb.H(*h2)
    s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2.5)
    s.dot(*a, r=3.5, color="#6b7280"); s.dot(*b, r=3.5, color="#6b7280")
    mx, my = (a[0] + b[0]) / 2, a[1]
    s.add(f'<ellipse cx="{mx}" cy="{my-12}" rx="14" ry="11" fill="#f59e0b" stroke="#92400e" stroke-width="1.5"/>')
    s.text(mx, my - 12, "104", size=8, weight="bold")
    s.text(mx, my - 31, label, size=11, weight="bold", color=PURPLE)


def f18_bb_astable():
    s = SVG(900, 580, "無安定マルチバイブレータの配線")
    s.text(450, 24, "実習：無安定マルチバイブレータのブレッドボード配線（穴番号つき）", size=17, weight="bold")
    bb = BB(s, 150, 110, 24, top=("+5V", "GND"))
    pp, pm = psu(s, 20, 130, "5.00 V")
    s.poly([pp, (pp[0], 110), bb.H("+", 1)], color=RED, w=5)
    s.poly([pm, (pm[0], 136), bb.H("-", 1)], color=INK, w=5)
    # resistors from +rail to row a
    for c, v, lab in ((6, "1k", "RC1"), (7, "30k", "RB1"), (20, "30k", "RB2"), (21, "1k", "RC2")):
        res_v(bb, s, ("+", c), ("a", c), v)
        x = bb.H("+", c)[0]
        s.text(x, 72, lab, size=10, weight="bold")
        s.text(x, 84, "1k" if v == "1k" else "30k", size=9, color=MUTED)
    # GND jumpers (emitters)
    bb.wire(("a", 5), ("-", 5), INK)
    bb.wire(("a", 22), ("-", 22), INK)
    # cross connections (green: C1 side -> C2 -> B2, blue: C2 side -> C1 -> B1)
    bb.wire(("b", 6), ("b", 10), GREEN)
    cap(bb, s, ("d", 10), ("d", 12), "C2")
    bb.wire(("b", 12), ("b", 20), GREEN)
    bb.wire(("c", 21), ("c", 16), BLUE)
    cap(bb, s, ("d", 14), ("d", 16), "C1")
    bb.wire(("c", 14), ("c", 7), BLUE)
    # transistors last (legs in row e)
    bb_tr(bb, s, 5, row="e", labels=("E", "C", "B"), name="Tr1", h=32)
    bb_tr(bb, s, 20, row="e", labels=("B", "C", "E"), name="Tr2", h=32)
    s.box(20, 380, 420, 180, ["緑の線：Tr1 のコレクタ（列6）→ C2 → Tr2 のベース（列20）",
                              "青の線：Tr2 のコレクタ（列21）→ C1 → Tr1 のベース（列7）",
                              "Tr1 は平らな面を手前（左から E・C・B）",
                              "Tr2 は平らな面を奥（左から B・C・E）",
                              "抵抗は＋レールの穴から a 段へ縦に挿す",
                              "黒の線：エミッタ（列5・列22）→ GND レール"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(460, 380, 420, 180, ["オシロの観測点（GND クリップは GND レール）",
                               "VC1：列6 のあいている穴（c6 または d6）",
                               "VB1：列7 のあいている穴（b7）",
                               "VC2：列21 のあいている穴（b21）",
                               "VB2：列20 のあいている穴（c20）"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "dt18_bb_astable.svg"))

if __name__ == "__main__":
    f15_bb_led(); f16_pinout(); f17_bb_switch(); f18_bb_astable(); print("ok")
