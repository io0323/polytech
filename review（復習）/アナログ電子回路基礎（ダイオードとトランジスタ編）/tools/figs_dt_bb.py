"""ダイオードとトランジスタ編：実習の配線図（ブレッドボード）"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *
from bbsrx import SRX, P

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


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


NOTE = "SRX-42PS（列を抜き出し）。+5V は SW1 を ON にすると上の内側の列に、GND は下の内側の列"


def f15_bb_led():
    s = SVG(880, 560, "LED回路の配線")
    s.text(440, 24, "実習：LED 回路（5 V・300 Ω・赤色 LED）の配線と測定（SRX-42PS）", size=17, weight="bold")
    s.text(440, 44, NOTE, size=11, color=MUTED)
    bb = SRX(s, 40, 90, 16)
    bb.wire(("+5", 3), ("J", 3), RED)
    bb.res(("I", 3), ("I", 9), "300", "R = 300 Ω（橙黒茶金）")
    bb.led(9, 10, "G")
    bb.wire(("F", 10), ("GND", 10), INK)
    bb.mark(("F", 9), "VF", side="left", color=PURPLE)
    s.box(560, 90, 300, 175, ["LED は長い足（A）を", "抵抗側の列9（G9）、", "短い足（K）を", "GND 側の列10（G10）に挿す", "",
                              "F10 → GND 列は長めのジャンパ", "逆に挿すと光らない"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(40, 480, 820, 66, ["測定（DMM の黒は GND 列）：赤 → +5V 列：5.00 V ／ 赤 → F9：約 2 V（LED の VF）",
                             "R の電圧 ＝ 5.00 − 2.0 ＝ 約 3 V  →  電流 I ＝ 3 V ÷ 300 Ω ＝ 10 mA（回路を切らずに求める）"], fill=LBLUE, stroke=BLUE, size=13)
    s.save(os.path.join(OUT, "dt15_bb_led.svg"))


def f17_bb_switch():
    s = SVG(880, 600, "トランジスタでLEDをON/OFF")
    s.text(440, 24, "補足実習：トランジスタで LED を ON/OFF する（スイッチング回路、SRX-42PS）", size=17, weight="bold")
    s.text(440, 44, NOTE, size=11, color=MUTED)
    bb = SRX(s, 40, 90, 18)
    bb.wire(("+5", 3), ("J", 3), RED)
    bb.res(("I", 3), ("I", 7), "330", "330 Ω")
    bb.led(7, 8, "G")
    bb.tr(10, "G", labels=("E", "C", "B"))
    bb.wire(("J", 8), ("J", 11), BLUE)            # LED K → コレクタ
    bb.wire(("F", 10), ("GND", 10), INK)          # エミッタ → GND
    bb.res(("I", 12), ("I", 16), "10k", "Rb = 10 kΩ")
    bb.wire(("J", 16), ("+5", 16), ORANGE, dash="7 4")   # 入力：ON
    s.text(bb.H("+5", 16)[0] + 10, bb.Y("J") - 2, "入力（ON）", size=11, anchor="start", color=ORANGE, weight="bold")
    s.box(560, 90, 300, 200, ["列の割り当て", "列3：+5V ／ 列7：R と LED の A", "列8：LED の K → 青線 J8→J11（C）",
                              "列10：E → F10 から GND 列", "列12：B ／ 列16：入力", "", "オレンジ（入力）を +5V 列に挿すと ON、",
                              "抜いて F16 → GND 列にすると OFF"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(40, 480, 820, 100, ["計算（3-4 スイッチング回路の方法）：IC ＝（5 − 2 − 0.2）÷ 330 ≈ 8.5 mA",
                              "必要な IB ＝ 8.5 ÷ 120 ≈ 0.07 mA → 約5倍で 0.35 mA → Rb ＝ 4.4 ÷ 0.35 mA ≈ 12.6 kΩ → 10 kΩ"],
          fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "dt17_bb_switching.svg"))


def f18_bb_astable():
    s = SVG(900, 650, "無安定マルチバイブレータの配線")
    s.text(450, 24, "実習：無安定マルチバイブレータの配線（SRX-42PS、穴番号つき）", size=17, weight="bold")
    s.text(450, 44, NOTE, size=11, color=MUTED)
    bb = SRX(s, 40, 100, 26)
    for c, v, lab in ((7, "1k", "RC1"), (8, "30k", "RB1"), (21, "30k", "RB2"), (22, "1k", "RC2")):
        bb.res(("+5", c), ("J", c), v)
        x = bb.H("J", c)[0]
        s.text(x, 64, lab, size=10, weight="bold")
        s.text(x, 76, v, size=9, color=MUTED)
    bb.wire(("I", 7), ("I", 11), GREEN)
    bb.cap(("G", 11), ("G", 13), "C2")
    bb.wire(("I", 13), ("I", 21), GREEN)
    bb.wire(("H", 22), ("H", 17), BLUE)
    bb.cap(("G", 15), ("G", 17), "C1")
    bb.wire(("H", 15), ("H", 8), BLUE)
    bb.wire(("H", 6), ("H", 5), INK); bb.wire(("F", 5), ("GND", 5), INK)
    bb.wire(("H", 23), ("H", 25), INK); bb.wire(("F", 25), ("GND", 25), INK)
    bb.tr(6, "F", labels=("E", "C", "B"), name="Tr1")
    bb.tr(21, "F", labels=("B", "C", "E"), name="Tr2")
    s.box(20, 500, 430, 135, ["緑：Tr1 の C（列7）I7→I11 → C2 → I13→I21 → Tr2 の B",
                              "青：Tr2 の C（列22）H22→H17 → C1 → H15→H8 → Tr1 の B",
                              "Tr1 は平らな面を手前（F6・F7・F8 に E・C・B）",
                              "Tr2 は平らな面を奥（F21・F22・F23 に B・C・E）",
                              "抵抗は +5V 列から J 段へ縦に挿す",
                              "黒：エミッタ H6→H5・F5→GND、H23→H25・F25→GND"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(460, 500, 420, 135, ["オシロの観測点（GND クリップは GND 列）",
                               "VC1：列7 のあいている穴（H7）",
                               "VB1：列8 のあいている穴（I8）",
                               "VC2：列22 のあいている穴（I22）",
                               "VB2：列21 のあいている穴（H21）"], fill=LBLUE, stroke=BLUE, size=12)
    s.save(os.path.join(OUT, "dt18_bb_astable.svg"))


if __name__ == "__main__":
    f15_bb_led(); f16_pinout(); f17_bb_switch(); f18_bb_astable(); print("ok")
