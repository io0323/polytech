import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


# ---------------- fig12 voltage drop ----------------
def fig12():
    s = SVG(860, 375, "電圧降下")
    s.text(430, 26, "電圧降下：抵抗を通ると“電圧（高さ）”が下がる", size=19, weight="bold")
    x1, y1, x2, y2 = 70, 80, 300, 300
    by = 190
    s.poly([(x1, by - 6), (x1, y1), (x2, y1), (x2, by - 40)])
    s.poly([(x2, by + 40), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by)
    s.resistor(x2, by, length=80, label="R", lside="left")
    s.varrow(x1 + 34, by + 40, by - 40, "1.5 V", color=RED)
    s.line(150, y1 - 14, 220, y1 - 14, color=BLUE, w=2.5, marker="ahB"); s.text(230, y1 - 14, "I", size=16, anchor="start", color=BLUE, weight="bold")
    s.box(310, 60, 90, 30, "1.5 V", fill=LRED, stroke=RED, size=14, weight="bold")
    s.box(310, 290, 90, 30, "0 V", fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    s.line(x2 + 6, y1, 308, 75, color=MUTED, w=1, dash="3 3"); s.line(x2 + 6, y2, 308, 305, color=MUTED, w=1, dash="3 3")
    s.gnd(x1, y2 + 18); s.line(x1, y2, x1, y2 + 18)
    # potential bar
    s.text(560, 62, "高さ（電位）で見ると…", size=15, weight="bold")
    s.line(470, 300, 820, 300, color=MUTED, w=1.5)
    s.line(470, 100, 470, 300, color=MUTED, w=1.5)
    s.text(462, 100, "1.5V", size=12, anchor="end", color=MUTED); s.text(462, 300, "0V", size=12, anchor="end", color=MUTED)
    s.poly([(480, 100), (600, 100), (700, 300), (810, 300)], color=ORANGE, w=4)
    s.text(540, 88, "電池の＋側〜Rの上端", size=12, color=MUTED)
    s.text(760, 316, "Rの下端〜電池の−側", size=12, color=MUTED)
    s.line(715, 100, 715, 290, color=RED, w=2, marker="ahR", start_marker="ahR")
    s.text(725, 190, "Rでの電圧降下", size=14, anchor="start", color=RED, weight="bold")
    s.text(725, 212, "1.5 − 0 = 1.5 V", size=14, anchor="start", color=RED, weight="bold")
    s.text(650, 352, "電線（0Ω）では高さは変わらない → 抵抗の所だけで下がる", size=13, color=MUTED)
    save(s, "fig12_voltage_drop.svg")


# ---------------- fig13 series ----------------
def fig13():
    s = SVG(860, 400, "直列回路と分圧")
    s.text(430, 26, "直列回路：電流は共通、電圧を分け合う（分圧）", size=19, weight="bold")
    x1, y1, x2, y2 = 80, 70, 330, 350
    by = 210
    s.poly([(x1, by - 6), (x1, y1), (x2, y1), (x2, 105)])
    s.resistor(x2, 140, length=70, label="R1", value="2 kΩ", lside="left")
    s.line(x2, 175, x2, 245)
    s.resistor(x2, 280, length=70, label="R2", value="3 kΩ", lside="left")
    s.poly([(x2, 315), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by)
    s.varrow(x1 + 34, by + 40, by - 40, "V = 5 V", color=RED)
    s.line(140, y1 - 14, 220, y1 - 14, color=BLUE, w=2.5, marker="ahB"); s.text(230, y1 - 14, "I = 1 mA", size=15, anchor="start", color=BLUE, weight="bold")
    s.line(x2 + 18, 120, x2 + 18, 160, color=BLUE, w=2, marker="ahB"); s.line(x2 + 18, 260, x2 + 18, 300, color=BLUE, w=2, marker="ahB")
    s.text(x2 + 26, 140, "1 mA", size=12, anchor="start", color=BLUE); s.text(x2 + 26, 280, "1 mA", size=12, anchor="start", color=BLUE)
    s.varrow(x2 + 85, 175, 105, "VR1 = 2 V", color=PURPLE)
    s.varrow(x2 + 85, 315, 245, "VR2 = 3 V", color=GREEN)
    s.dot(x2, 210)
    # potential staircase
    gx, gy0, gy1 = 560, 330, 90
    def Y(v): return gy0 - (gy0 - gy1) * v / 5
    s.text(690, 62, "電位の変化（下が 0 V）", size=15, weight="bold")
    s.line(gx, gy0, 830, gy0, color=MUTED, w=1.5); s.line(gx, gy1 - 10, gx, gy0, color=MUTED, w=1.5)
    for v in (0, 3, 5):
        s.text(gx - 8, Y(v), f"{v} V", size=12, anchor="end", color=MUTED)
        s.line(gx, Y(v), 830, Y(v), color="#e5e7eb", w=1)
    s.poly([(gx + 10, Y(5)), (620, Y(5)), (680, Y(3)), (720, Y(3)), (780, Y(0)), (820, Y(0))], color=ORANGE, w=4)
    s.text(650, Y(4) - 6, "R1で −2 V", size=13, anchor="start", color=PURPLE, weight="bold")
    s.text(752, Y(1.5) - 6, "R2で −3 V", size=13, anchor="start", color=GREEN, weight="bold")
    s.box(570, 350, 260, 34, "2 V + 3 V = 5 V（電源電圧と一致）", fill=LYEL, stroke=ORANGE, size=13, weight="bold")
    save(s, "fig13_series_divider.svg")


# ---------------- fig14 parallel ----------------
def fig14():
    s = SVG(860, 380, "並列回路と分流")
    s.text(430, 26, "並列回路：電圧は共通、電流を分け合う（分流）", size=19, weight="bold")
    x1, y1, x2, y2 = 80, 80, 480, 320
    by = 200
    xa, xb = 300, 440
    s.poly([(x1, by - 6), (x1, y1), (xb, y1), (xb, by - 35)])
    s.line(xa, y1, xa, by - 35)
    s.resistor(xa, by, label="R1", value="1 kΩ", lside="left")
    s.resistor(xb, by, label="R2", value="2 kΩ", lside="left")
    s.poly([(xb, by + 35), (xb, y2), (x1, y2), (x1, by + 6)])
    s.line(xa, by + 35, xa, y2)
    s.dot(xa, y1); s.dot(xa, y2)
    s.battery(x1, by)
    s.varrow(x1 + 34, by + 40, by - 40, "V = 5 V", color=RED)
    s.line(130, y1 - 16, 230, y1 - 16, color=BLUE, w=5, marker="ahB")
    s.text(180, y1 - 36, "I = 7.5 mA", size=15, color=BLUE, weight="bold")
    s.line(xa + 20, 130, xa + 20, 170, color=BLUE, w=4, marker="ahB")
    s.text(xa + 28, 120, "IR1 = 5 mA", size=13, anchor="start", color=BLUE, weight="bold")
    s.line(xb + 20, 130, xb + 20, 170, color=BLUE, w=2, marker="ahB")
    s.text(xb + 28, 120, "IR2 = 2.5 mA", size=13, anchor="start", color=BLUE, weight="bold")
    s.line(230, y2 + 16, 130, y2 + 16, color=BLUE, w=5, marker="ahB")
    s.text(180, y2 + 36, "合流して 7.5 mA が戻る", size=13, color=BLUE)
    s.box(560, 80, 270, 80, ["R1 にも R2 にも", "同じ 5 V がかかる"], fill=LRED, stroke=RED, size=15, weight="bold")
    s.box(560, 175, 270, 80, ["抵抗が小さい方に", "たくさん流れる（逆比）"], fill=LBLUE, stroke=BLUE, size=15, weight="bold")
    s.box(560, 270, 270, 60, "5 mA + 2.5 mA = 7.5 mA", fill=LYEL, stroke=ORANGE, size=15, weight="bold")
    save(s, "fig14_parallel_divider.svg")


# ---------------- waveform helpers ----------------
def axes(s, x0, y0, w, amp, xlabel="時間 t", ylabel="", color=MUTED):
    s.line(x0, y0, x0 + w + 15, y0, color=color, w=1.5, marker="ahK")
    s.line(x0, y0 + amp + 15, x0, y0 - amp - 25, color=color, w=1.5, marker="ahK")
    s.text(x0 + w + 10, y0 + 16, xlabel, size=12, anchor="end", color=MUTED)
    if ylabel:
        s.text(x0 + 6, y0 - amp - 30, ylabel, size=12, anchor="start", color=MUTED)


def fig15():
    s = SVG(860, 335, "直流と交流の波形")
    s.text(430, 26, "直流（DC）と交流（AC）：時間 t に対する電圧の変化", size=19, weight="bold")
    # DC
    s.text(215, 62, "直流 DC：ずっと一定", size=16, weight="bold", color=BLUE)
    x0, y0 = 50, 200
    axes(s, x0, y0, 330, 90, ylabel="電圧 V")
    s.line(x0, 120, x0 + 330, 120, color=BLUE, w=3.5)
    s.text(x0 + 165, 105, "例：DC 24 V（電池・直流安定化電源）", size=13, color=BLUE)
    s.text(x0 - 6, y0, "0", size=12, anchor="end", color=MUTED)
    # AC
    s.text(645, 62, "交流 AC：＋と−を周期的にくり返す", size=16, weight="bold", color=RED)
    x0 = 470
    axes(s, x0, y0, 340, 80, ylabel="電圧 v")
    s.path(sine_path(x0, y0, 330, 70, cycles=2), color=RED, w=3)
    s.text(x0 + 40, y0 - 40, "＋", size=18, color=RED, weight="bold"); s.text(x0 + 125, y0 + 45, "−", size=20, color=BLUE, weight="bold")
    s.text(x0 - 6, y0, "0", size=12, anchor="end", color=MUTED)
    s.text(645, 318, "例：コンセントの AC 100 V（正弦波交流、50 / 60 Hz）", size=13, color=RED)
    save(s, "fig15_dc_vs_ac.svg")


def fig16():
    s = SVG(860, 320, "回転と正弦波")
    s.text(430, 26, "正弦波 ＝ 回転する棒の“先端の高さ”をグラフにしたもの", size=19, weight="bold")
    cx, cy, r = 140, 175, 90
    s.circle(cx, cy, r, stroke="#cbd5e1", sw=2)
    s.line(cx - r - 10, cy, cx + r + 10, cy, color=MUTED, w=1)
    s.line(cx, cy - r - 10, cx, cy + r + 10, color=MUTED, w=1)
    ang = 50
    px, py = cx + r * math.cos(math.radians(ang)), cy - r * math.sin(math.radians(ang))
    s.line(cx, cy, px, py, color=RED, w=4); s.dot(px, py, 6, RED)
    s.path(f"M{cx+30},{cy} A30,30 0 0 0 {cx+30*math.cos(math.radians(ang)):.1f},{cy-30*math.sin(math.radians(ang)):.1f}", color=ORANGE, w=2)
    s.text(cx + 45, cy - 16, "θ", size=16, color=ORANGE, weight="bold")
    s.path(f"M{cx+r+5},{cy-40} A{r+5},{r+5} 0 0 0 {cx+30},{cy-r-2}", color=PURPLE, w=2, marker="ahP")
    s.text(cx + r + 10, cy - r + 5, "ω で回転", size=13, color=PURPLE, anchor="start", weight="bold")
    for d, lab in ((0, "0°"), (90, "90°"), (180, "180°"), (270, "270°")):
        lx = cx + (r + 22) * math.cos(math.radians(d)); ly = cy - (r + 22) * math.sin(math.radians(d))
        s.text(lx, ly, lab, size=12, color=MUTED)
    # graph
    gx, w = 330, 500
    s.line(gx, cy, gx + w + 10, cy, color=MUTED, w=1.5, marker="ahK")
    s.path(sine_path(gx, cy, w, r, cycles=1.25), color=RED, w=3)
    s.line(px, py, gx + w * (ang / 450), py, color=RED, w=1.2, dash="4 4")
    s.dot(gx + w * (ang / 450), py, 5, RED)
    for k in range(0, 451, 90):
        x = gx + w * k / 450
        s.line(x, cy - 4, x, cy + 4, color=MUTED, w=1.5); s.text(x, cy + 18, f"{k}°", size=11, color=MUTED)
    s.text(gx + w / 2, 300, "1回転（360° = 2π rad）で1周期。1秒あたりの回転角が角速度 ω [rad/s]", size=13, color=INK)
    save(s, "fig16_rotation_sine.svg")


def fig17():
    s = SVG(860, 360, "交流の各種値")
    s.text(430, 26, "交流の大きさの表し方と周期", size=19, weight="bold")
    x0, y0, w, A = 70, 190, 500, 120
    axes(s, x0, y0, w, A, ylabel="v または i")
    s.path(sine_path(x0, y0, w * 0.96, A, cycles=1.25), color=BLUE, w=3)
    rms = A / math.sqrt(2)
    s.line(x0, y0 - rms, x0 + w, y0 - rms, color=RED, w=2.5, dash="8 5")
    s.text(x0 + w + 4, y0 - rms, "実効値 ≈ 0.707 Vm", size=13, anchor="start", color=RED, weight="bold")
    xp = x0 + w * 0.96 * 0.25 / 1.25
    s.line(xp, y0, xp, y0 - A, color=ORANGE, w=2, marker="ahO", start_marker="ahO")
    s.text(xp + 8, y0 - A / 2 + 20, "0-P（最大値 Vm）", size=13, anchor="start", color=ORANGE, weight="bold")
    xq = x0 + w * 0.96 * 0.75 / 1.25
    s.line(xp - 30, y0 - A, xq + 40, y0 - A, color=MUTED, w=1, dash="3 3")
    s.line(xq + 40, y0 + A, xq - 30, y0 + A, color=MUTED, w=1, dash="3 3")
    s.line(xq + 30, y0 - A, xq + 30, y0 + A, color=PURPLE, w=2, marker="ahP", start_marker="ahP")
    s.text(xq + 38, y0 + 40, "P-P", size=14, anchor="start", color=PURPLE, weight="bold")
    s.text(xq + 38, y0 + 60, "＝ 2 × Vm", size=12, anchor="start", color=PURPLE)
    xT = x0 + w * 0.96 * 1.0 / 1.25
    s.line(x0, y0 + A + 25, xT, y0 + A + 25, color=GREEN, w=2, marker="ahG", start_marker="ahG")
    s.text((x0 + xT) / 2, y0 + A + 42, "周期 T [s]（1回分の時間）  ／  周波数 f = 1 / T [Hz]", size=13, color=GREEN, weight="bold")
    s.box(640, 215, 200, 92, ["AC 100 V の場合", "実効値 100 V", "最大値 ≈ 141 V", "P-P ≈ 283 V"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "fig17_ac_values.svg")


def fig18():
    s = SVG(860, 440, "交流の13ステップ")
    s.text(430, 24, "AC 100 V を 1 Ω の抵抗につないだときの電圧・電流の変化", size=18, weight="bold")
    x0, y0, w, A = 60, 210, 720, 115
    s.add(f'<rect x="{x0}" y="{y0-A-30}" width="{w/2}" height="{A+30}" fill="{LRED}" opacity="0.5"/>')
    s.add(f'<rect x="{x0+w/2}" y="{y0}" width="{w/2}" height="{A+30}" fill="{LBLUE}" opacity="0.5"/>')
    axes(s, x0, y0, w, A, xlabel="")
    s.text(830, 60, "縦軸：v [V] ＝ i [A]（R=1Ωなので数値が同じ）", size=12, anchor="end", color=MUTED)
    s.text(x0 + w + 20, y0 + 22, "θ", size=13, color=MUTED)
    s.path(sine_path(x0, y0, w, A, cycles=1), color=RED, w=3)
    vals = [0, 20, 70, 141, 70, 20, 0, -20, -70, -141, -70, -20, 0]
    marks = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬"
    for k, v in enumerate(vals):
        th = math.degrees(math.asin(abs(v) / 141.42)) if v != 0 else 0
        base = [0, th, th, 90, 180 - th, 180 - th, 180, 180 + th, 180 + th, 270, 360 - th, 360 - th, 360][k]
        x = x0 + w * base / 360
        y = y0 - A * math.sin(math.radians(base))
        s.dot(x, y, 5, INK)
        dy = -22 if v >= 0 else 22
        if k in (0, 6, 12):
            dy = -18
        s.text(x + (12 if k in (1, 7) else (-12 if k in (5, 11) else 0)), y + dy, marks[k], size=15, weight="bold")
        s.text(x + (12 if k in (1, 7) else (-12 if k in (5, 11) else 0)), y + dy + (-16 if v >= 0 else 16), f"{v:+d}" if v else "0", size=11, color=MUTED)
    for d in (90, 180, 270, 360):
        x = x0 + w * d / 360
        s.text(x, y0 + 14, f"{d}°", size=11, color=MUTED)
    s.box(80, 382, 330, 46, "①〜⑦：＋（プラス方向に流れる）", fill=LRED, stroke=RED, size=14, weight="bold")
    s.box(450, 382, 330, 46, "⑦〜⑬：−（逆向きに流れる）", fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    save(s, "fig18_ac_13steps.svg")


def fig19():
    s = SVG(860, 380, "周波数とリアクタンス")
    s.text(430, 24, "周波数 f と「電気の通りにくさ」：R・コイル XL・コンデンサ XC", size=18, weight="bold")
    x0, y0, w, h = 80, 320, 460, 250
    s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.5, marker="ahK")
    s.line(x0, y0, x0, y0 - h - 10, color=MUTED, w=1.5, marker="ahK")
    s.text(x0 + w + 5, y0 + 20, "周波数 f [Hz]", size=13, anchor="end", color=MUTED)
    s.text(x0 + 8, y0 - h - 10, "通りにくさ [Ω]", size=13, anchor="start", color=MUTED)
    s.text(x0 - 8, y0 + 4, "0", size=12, anchor="end", color=MUTED)
    s.line(x0, y0 - 110, x0 + w, y0 - 110, color=INK, w=3)
    s.text(x0 + w + 8, y0 - 110, "R（一定）", size=13, anchor="start", weight="bold")
    s.line(x0, y0, x0 + w, y0 - h + 15, color=GREEN, w=3.5)
    s.text(x0 + w + 8, y0 - h + 15, "XL = 2πfL", size=14, anchor="start", color=GREEN, weight="bold")
    pts = []
    for i in range(1, 200):
        f = i / 200
        y = min(h, 12 / f)
        pts.append((x0 + w * f, y0 - y))
    s.poly(pts, color=PURPLE, w=3.5)
    s.text(x0 + w + 8, pts[-1][1], "XC = 1/(2πfC)", size=14, anchor="start", color=PURPLE, weight="bold")
    s.text(x0 + 18, y0 - h + 30, "f→0（直流）で XC→∞", size=12, anchor="start", color=PURPLE)
    s.text(x0 + 70, y0 - 8, "f=0 で XL=0", size=12, anchor="start", color=GREEN)
    s.box(650, 60, 195, 120, ["コイル L", "周波数↑ → 通りにくい", "直流はそのまま通す", "高周波ノイズを止める"], fill=LGREEN, stroke=GREEN, size=13)
    s.box(650, 195, 195, 120, ["コンデンサ C", "周波数↑ → 通りやすい", "直流は通さない", "交流分だけ通す"], fill=LPURPLE, stroke=PURPLE, size=13)
    save(s, "fig19_reactance_vs_freq.svg")


def phase_panel(s, ox, title, color, lead, vlab, ilab, memo):
    s.text(ox + 200, 62, title, size=16, weight="bold", color=color)
    x0, y0, w, A = ox + 20, 175, 330, 80
    axes(s, x0, y0, w, A, xlabel="θ")
    s.path(sine_path(x0, y0, w, A, cycles=1.25), color=RED, w=3)
    s.path(sine_path(x0, y0, w, A * 0.65, cycles=1.25, phase_deg=90 if lead else -90), color=BLUE, w=3, dash="9 6")
    s.text(x0 + 52, y0 - A - 10, vlab, size=14, color=RED, weight="bold")
    # peak markers
    px_v = x0 + w * (90 / 450)
    px_i = x0 + w * ((0 if lead else 180) / 450)
    s.text(x0 + w - 10, y0 + 60, ilab, size=14, color=BLUE, weight="bold", anchor="end")
    s.line(x0 + w * (90 / 450), y0 + A + 18, x0 + w * ((0 if lead else 180) / 450), y0 + A + 18, color=ORANGE, w=2, marker="ahO")
    s.text(x0 + w * (90 / 450) + (8 if not lead else -8), y0 + A + 36, "電流は90°" + ("進む" if lead else "遅れる"), size=13, color=ORANGE, weight="bold", anchor="start" if not lead else "middle")
    s.box(ox + 20, 310, 360, 44, memo, fill=LYEL, stroke=ORANGE, size=14, weight="bold")


def fig20():
    s = SVG(860, 370, "コンデンサとコイルの位相")
    s.text(430, 24, "電圧（実線）と電流（破線）のずれ＝位相差 90°", size=19, weight="bold")
    phase_panel(s, 20, "コンデンサ C（容量負荷）", PURPLE, True, "vC", "iC", "コンデンサは“あわてんぼう”：電流が先")
    phase_panel(s, 440, "コイル L（誘導負荷）", GREEN, False, "vL", "iL", "コイルは“のんびり屋”：電流が後")
    s.line(430, 50, 430, 300, color="#e5e7eb", w=2)
    save(s, "fig20_phase_C_L.svg")


if __name__ == "__main__":
    for f in (fig12, fig13, fig14, fig15, fig16, fig17, fig18, fig19, fig20):
        f()
    print("ok")
