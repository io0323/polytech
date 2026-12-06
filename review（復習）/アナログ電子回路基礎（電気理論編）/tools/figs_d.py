"""第9章：デジタルマルチメーター（DMM）の図"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def fig24():
    s = SVG(880, 560, "デジタルマルチメーターの各部")
    s.text(440, 26, "デジタルマルチメーター（DMM）の各部と、レンジ・端子の組み合わせ", size=18, weight="bold")
    # body
    bx, by = 40, 50
    s.rect(bx, by, 300, 490, fill="#fde68a", stroke="#a16207", sw=3, rx=26)
    s.rect(bx + 30, by + 25, 240, 80, fill="#d1d5db", stroke=INK, sw=2, rx=8)
    s.text(bx + 150, by + 66, "5.012", size=40, weight="bold", color=INK)
    s.text(bx + 245, by + 90, "V⎓", size=14, weight="bold", anchor="end")
    s.text(bx + 45, by + 40, "AUTO", size=10, anchor="start", color=MUTED)
    for i, lab in enumerate(["HOLD", "RANGE", "REL", "SELECT"]):
        s.rect(bx + 22 + i * 66, by + 118, 58, 24, fill="#fff", stroke=INK, sw=1.5, rx=6)
        s.text(bx + 51 + i * 66, by + 130, lab, size=10, weight="bold")
    # rotary switch
    cx, cy, r = bx + 150, by + 270, 62
    s.circle(cx, cy, r, fill="#374151", stroke=INK, sw=2)
    s.line(cx, cy, cx - (r - 10) * 0.707, cy - (r - 10) * 0.707, color="#fff", w=6)
    pos = [("OFF", -135, MUTED), ("V〜", -90, RED), ("V⎓", -45, RED), ("mV", -15, RED),
           ("Ω", 15, GREEN), ("•)))▶|", 45, GREEN), ("Hz/F", 80, GREEN), ("mA⎓", 115, BLUE), ("A⎓", 145, BLUE)]
    for lab, ang, col in pos:
        a = math.radians(ang - 90 + 90)
        a = math.radians(ang)
        lx = cx + (r + 34) * math.sin(a); ly = cy - (r + 34) * math.cos(a)
        s.text(lx, ly, lab, size=13, weight="bold", color=col)
    # jacks
    jy = by + 440
    jacks = [("10A", BLUE, "#fff"), ("mA µA", BLUE, "#fff"), ("COM", INK, INK), ("VΩ", RED, RED)]
    for i, (lab, col, fill) in enumerate(jacks):
        x = bx + 45 + i * 70
        s.circle(x, jy, 15, fill=fill if fill != "#fff" else "#fff", stroke=col, sw=3)
        s.circle(x, jy, 6, fill="#111827", stroke="none")
        s.text(x, jy + 30, lab, size=12, weight="bold", color=col)
    # callouts
    rows = [
        ("表示部", "数値・単位・マイナス記号・O.L（範囲外）", LGRAY, MUTED),
        ("ボタン", "HOLD＝値を止める／RANGE＝手動レンジ／REL＝0点合わせ", LGRAY, MUTED),
        ("電圧を測る", "ダイヤル V⎓・V〜・mV ／ 赤＝VΩ、黒＝COM ／ 並列", LRED, RED),
        ("抵抗・導通・ダイオード・容量", "ダイヤル Ω 系 ／ 赤＝VΩ、黒＝COM ／ 電源OFF", LGREEN, GREEN),
        ("電流を測る", "ダイヤル mA⎓・A⎓ ／ 赤＝mA または 10A、黒＝COM ／ 直列", LBLUE, BLUE),
        ("黒リードはいつも COM", "赤リードの挿し口だけを測るものに合わせて替える", LYEL, ORANGE),
    ]
    for i, (t, d, f, c) in enumerate(rows):
        y = 60 + i * 80
        s.rect(370, y, 490, 68, fill=f, stroke=c, sw=1.8, rx=10)
        s.text(388, y + 22, t, size=15, weight="bold", anchor="start", color=c)
        s.text(388, y + 48, d, size=13, anchor="start")
    s.save(os.path.join(OUT, "fig24_dmm_panel.svg"))


def mini_loop(s, ox, oy, w=170, h=150):
    """battery left, two resistor slots on right vertical; returns geometry"""
    x1, x2, y1, y2 = ox, ox + w, oy, oy + h
    by = (y1 + y2) / 2
    s.poly([(x1, by - 6), (x1, y1), (x2, y1), (x2, y1 + 18)])
    s.poly([(x2, y2 - 18), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by)
    return x1, x2, y1, y2, by


def fig25():
    s = SVG(880, 620, "DMMの測定パターン")
    s.text(440, 26, "DMM の基本4パターン：つなぎ方と回路の状態", size=19, weight="bold")
    panels = [(30, 50, "A 電圧（並列）", "電源 ON のまま両端に当てる", RED),
              (460, 50, "B 電流（直列）", "電源 OFF → 回路を切って間に入れる → ON", BLUE),
              (30, 335, "C 抵抗・導通（電源OFF）", "部品の片足を外し、単体にして測る", GREEN),
              (460, 335, "D 間接電流（電圧から計算）", "既知の抵抗の電圧 ÷ 抵抗値 ＝ 電流", PURPLE)]
    for x, y, t, sub, c in panels:
        s.rect(x, y, 390, 270, fill="#fff", stroke=c, sw=2, rx=12)
        s.text(x + 195, y + 24, t, size=16, weight="bold", color=c)
        s.text(x + 195, y + 250, sub, size=12, color=MUTED)
    # A
    x1, x2, y1, y2, by = mini_loop(s, 80, 95)
    s.resistor(x2, y1 + 18 + 35 + 18 + 4, length=70, label="R", lside="left")
    s.poly([(x2, 114), (x2 + 85, 114), (x2 + 85, by - 18)], color=RED, w=2.2)
    s.poly([(x2, y2 - 18 + 0), (x2 + 85, y2 - 18), (x2 + 85, by + 18)], color=INK, w=2.2)
    s.dot(x2, 114, color=RED); s.dot(x2, y2 - 18, color=INK)
    s.meter(x2 + 85, by, "V", color=RED)
    s.text(x2 + 110, by - 30, "赤", size=12, color=RED, anchor="start"); s.text(x2 + 110, by + 30, "黒(COM)", size=12, anchor="start")
    # B
    x1, x2, y1, y2, by = mini_loop(s, 510, 95)
    s.resistor(x2, by, length=70, label="R", lside="left")
    s.line(x2, y1 + 18, x2, by - 35)
    s.line(x2, by + 35, x2, y2 - 18)
    s.poly([(x1 + 50, y1 - 0)], color=BLUE)
    # break top wire and insert meter
    s.rect(x1 + 60, y1 - 4, 60, 8, fill="#fff", stroke="none")
    s.meter(x1 + 90, y1, "A", color=BLUE)
    s.line(x1 + 60, y1, x1 + 72, y1); s.line(x1 + 108, y1, x1 + 120, y1)
    s.text(x1 + 110, 272, "赤（mA端子）＝電源側、黒（COM）＝負荷側", size=12, color=BLUE)
    # C
    cx0, cy0 = 90, 400
    s.rect(cx0, cy0 + 30, 140, 120, fill=LGRAY, stroke="#d1d5db", sw=1, rx=6, dash="4 3")
    s.text(cx0 + 70, cy0 + 45, "回路（電源 OFF）", size=11, color=MUTED)
    s.resistor(cx0 + 220, cy0 + 90, length=70, label="R", lside="left")
    s.line(cx0 + 220, cy0 + 55, cx0 + 220, cy0 + 30, color="#9ca3af", w=2)
    s.line(cx0 + 220, cy0 + 125, cx0 + 140, cy0 + 125, color="#9ca3af", w=2)
    s.text(cx0 + 160, cy0 + 20, "片足を抜く", size=12, color=GREEN, weight="bold")
    s.meter(cx0 + 300, cy0 + 90, "Ω", color=GREEN)
    s.poly([(cx0 + 220, cy0 + 30), (cx0 + 300, cy0 + 30), (cx0 + 300, cy0 + 72)], color=RED, w=2.2)
    s.poly([(cx0 + 220, cy0 + 150), (cx0 + 300, cy0 + 150), (cx0 + 300, cy0 + 108)], color=INK, w=2.2)
    s.line(cx0 + 220, cy0 + 125, cx0 + 220, cy0 + 150, color=INK, w=2)
    # D
    x1, x2, y1, y2, by = mini_loop(s, 510, 375, h=195)
    r1, r2 = y1 + 50, y2 - 50
    s.resistor(x2, r1, length=56, label="R1", value="2 kΩ", lside="left")
    s.resistor(x2, r2, length=56, label="R2", value="3 kΩ", lside="left")
    s.line(x2, y1 + 18, x2, r1 - 28); s.line(x2, r1 + 28, x2, r2 - 28); s.line(x2, r2 + 28, x2, y2 - 18)
    mid = (r1 + r2) / 2
    s.dot(x2, y1 + 18, color=RED); s.dot(x2, mid, color=INK)
    s.poly([(x2, y1 + 18), (x2 + 70, y1 + 18), (x2 + 70, r1 - 18)], color=RED, w=2.2)
    s.poly([(x2, mid), (x2 + 70, mid), (x2 + 70, r1 + 18)], color=INK, w=2.2)
    s.meter(x2 + 70, r1, "V", color=PURPLE)
    s.text(x2 + 96, r1, "2.00 V", size=13, anchor="start", color=PURPLE, weight="bold")
    s.text(x2 + 70, r2 - 6, "I = 2.00 V ÷ 2 kΩ", size=13, anchor="start", color=PURPLE, weight="bold")
    s.text(x2 + 70, r2 + 16, "  = 1.00 mA", size=13, anchor="start", color=PURPLE, weight="bold")
    s.save(os.path.join(OUT, "fig25_dmm_patterns.svg"))


if __name__ == "__main__":
    fig24(); fig25(); print("ok")
