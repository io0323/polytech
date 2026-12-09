"""アナログ電子回路基礎（オペアンプ編）：図解 SVG 生成"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


# ---------------- helpers ----------------
def opamp(s, x, y, w=96, h=104, plus_top=True, power=False, color=INK, label=None):
    """triangle with left edge at x, centered y. returns dict of pins."""
    s.poly([(x, y - h / 2), (x, y + h / 2), (x + w, y)], close=True, fill="#fff", color=color, w=2.5)
    ty, by = y - h / 4, y + h / 4
    s.text(x + 13, ty, "+" if plus_top else "−", size=18, weight="bold", color=RED if plus_top else BLUE)
    s.text(x + 13, by, "−" if plus_top else "+", size=18, weight="bold", color=BLUE if plus_top else RED)
    pins = {"top": (x, ty), "bot": (x, by), "out": (x + w, y),
            "vp": (x + w / 2, y - h / 4), "vm": (x + w / 2, y + h / 4)}
    pins["plus"] = pins["top"] if plus_top else pins["bot"]
    pins["minus"] = pins["bot"] if plus_top else pins["top"]
    if label:
        s.text(x + w * 0.42, y, label, size=12, weight="bold", color=MUTED)
    return pins


def terminal(s, x, y, label=None, side="left", color=RED):
    s.circle(x, y, 5, fill="#fff", stroke=color, sw=2.2)
    if label:
        s.text(x + (-10 if side == "left" else 10), y, label, size=14, weight="bold",
               anchor="end" if side == "left" else "start", color=INK)


# ---------------- figures ----------------
def op01_signals():
    s = SVG(860, 300, "アナログ信号とデジタル信号")
    s.text(430, 26, "アナログ信号（連続）とデジタル信号（離散）", size=18, weight="bold")
    for k, (ox, title, col) in enumerate(((40, "アナログ信号：連続的に変化", RED), (460, "デジタル信号：とびとびの値（H / L）", BLUE))):
        s.text(ox + 180, 62, title, size=15, weight="bold", color=col)
        x0, y0, w = ox + 20, 230, 340
        s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.5, marker="ahK")
        s.line(x0, y0 + 10, x0, 80, color=MUTED, w=1.5, marker="ahK")
        s.text(x0 + w + 8, y0 + 16, "時間", size=11, anchor="end", color=MUTED)
        s.text(x0 + 6, 86, "電圧", size=11, anchor="start", color=MUTED)
        if k == 0:
            pts = [(x0 + w * i / 300, y0 - 70 - 45 * math.sin(i / 300 * 2 * math.pi * 1.5) - 20 * math.sin(i / 300 * 2 * math.pi * 4))
                   for i in range(301)]
            s.poly(pts, color=RED, w=3)
        else:
            bits = [1, 0, 1, 1, 0, 0, 1, 0]
            pts = []
            for i, b in enumerate(bits):
                yy = y0 - (110 if b else 20)
                pts += [(x0 + i * w / 8, yy), (x0 + (i + 1) * w / 8, yy)]
            s.poly(pts, color=BLUE, w=3)
            for i, b in enumerate(bits):
                s.text(x0 + (i + 0.5) * w / 8, 260, str(b), size=13, weight="bold", color=BLUE)
    s.text(220, 280, "例：温度・音・光の強さ（センサの出力）", size=12, color=MUTED)
    s.text(640, 280, "例：マイコンの入出力（0 V / 5 V）", size=12, color=MUTED)
    save(s, "op01_analog_digital.svg")


def op02_packages():
    s = SVG(880, 330, "ICの外観とピン配置")
    s.text(440, 26, "IC の外観（パッケージ）と、DIP8 のピン番号の数え方", size=18, weight="bold")
    # DIP8 top view
    x, y = 70, 80
    s.rect(x, y, 150, 190, fill="#374151", stroke=INK, sw=2, rx=8)
    s.path(f"M{x+60},{y} A15,15 0 0 0 {x+90},{y}", fill="#fff", color="#fff", w=2)
    s.circle(x + 22, y + 22, 6, fill="#9ca3af", stroke="none")
    left = ["1", "2", "3", "4"]
    right = ["8", "7", "6", "5"]
    for i in range(4):
        yy = y + 30 + i * 42
        s.rect(x - 22, yy - 6, 22, 12, fill="#d1d5db", stroke=INK, sw=1)
        s.rect(x + 150, yy - 6, 22, 12, fill="#d1d5db", stroke=INK, sw=1)
        s.text(x - 30, yy, left[i], size=14, weight="bold", anchor="end")
        s.text(x + 180, yy, right[i], size=14, weight="bold", anchor="start")
    s.text(x + 75, y + 110, "上から見た図", size=12, color="#fff")
    s.text(x + 75, 300, "切り欠き（または●）の左下が 1 番、反時計回りに数える", size=12, color=MUTED)
    # LM358 pin function
    s.text(530, 62, "例：LM358（デュアル・オペアンプ）", size=14, weight="bold")
    rows = [("1", "OUT1（出力1）"), ("2", "IN1−（反転入力1）"), ("3", "IN1+（非反転入力1）"), ("4", "GND（V−）"),
            ("5", "IN2+（非反転入力2）"), ("6", "IN2−（反転入力2）"), ("7", "OUT2（出力2）"), ("8", "V+（電源）")]
    for i, (n, f) in enumerate(rows):
        col = 0 if i < 4 else 1
        yy = 92 + (i % 4) * 44
        xx = 330 + col * 270
        fill = LBLUE if "IN" in f else (LGREEN if "OUT" in f else LYEL)
        s.rect(xx, yy - 16, 250, 34, fill=fill, stroke="#d1d5db", sw=1, rx=6)
        s.text(xx + 14, yy + 1, n, size=15, weight="bold", anchor="start")
        s.text(xx + 40, yy + 1, f, size=13, anchor="start")
    s.text(600, 280, "※ ピン配置は品種ごとに違うので、必ずデータシートで確認する", size=12, color=MUTED)
    save(s, "op02_dip8_pinout.svg")


def op03_amp_symbol():
    s = SVG(860, 300, "増幅器の記号と増幅率")
    s.text(430, 26, "増幅器の記号と、増幅率 Av・利得 Gv（dB）", size=18, weight="bold")
    p = opamp(s, 120, 150, w=120, h=120, plus_top=True)
    s.add(f'<rect x="100" y="80" width="0" height="0"/>')
    s.line(40, 150, 120, 150); s.line(240, 150, 320, 150)
    s.text(70, 132, "Vi（入力）", size=14, weight="bold", color=BLUE)
    s.text(285, 132, "Vo（出力）", size=14, weight="bold", color=RED)
    s.text(165, 150, "Av", size=18, weight="bold")
    s.box(380, 60, 450, 90, ["増幅率（倍）：Av ＝ Vo ÷ Vi", "利得（dB）：Gv ＝ 20 log₁₀ Av"], fill=LYEL, stroke=ORANGE, size=16, weight="bold")
    rows = [("1 倍", "0 dB"), ("10 倍", "20 dB"), ("100 倍", "40 dB"), ("1000 倍", "60 dB"), ("10⁵ 倍", "100 dB")]
    for i, (a, g) in enumerate(rows):
        xx = 380 + i * 90
        s.rect(xx, 175, 84, 70, fill=LBLUE, stroke=BLUE, sw=1.5, rx=8)
        s.text(xx + 42, 198, a, size=14, weight="bold")
        s.text(xx + 42, 225, g, size=14, weight="bold", color=RED)
    s.text(605, 270, "10倍になるごとに ＋20 dB", size=13, color=MUTED)
    save(s, "op03_amp_symbol_db.svg")


def op04_opamp_terminals():
    s = SVG(880, 370, "オペアンプの記号と電源")
    s.text(440, 26, "オペアンプの記号・入出力端子と電源のつなぎ方", size=18, weight="bold")
    # dual supply
    s.text(220, 62, "対称電源（±電源）", size=15, weight="bold", color=BLUE)
    p = opamp(s, 150, 180, plus_top=True)
    for key, lab in (("top", "Vi+"), ("bot", "Vi−")):
        x, y = p[key]; s.line(x - 60, y, x, y); terminal(s, x - 64, y, lab)
    x, y = p["out"]; s.line(x, y, x + 50, y); terminal(s, x + 55, y, "Vo", side="right")
    x, y = p["vp"]; s.line(x, y, x, 100); s.line(x - 14, 100, x + 14, 100); s.text(x + 18, 100, "V+（例 +15 V）", size=12, anchor="start", color=RED, weight="bold")
    x, y = p["vm"]; s.line(x, y, x, 260); s.line(x - 14, 260, x + 14, 260); s.text(x + 18, 260, "V−（例 −15 V）", size=12, anchor="start", color=BLUE, weight="bold")
    s.text(220, 300, "＋と−の2つの電源が必要", size=13, color=MUTED)
    # single supply
    s.text(640, 62, "単一電源（＋電源と GND）", size=15, weight="bold", color=GREEN)
    p = opamp(s, 570, 180, plus_top=True)
    for key, lab in (("top", "Vi+"), ("bot", "Vi−")):
        x, y = p[key]; s.line(x - 60, y, x, y); terminal(s, x - 64, y, lab)
    x, y = p["out"]; s.line(x, y, x + 50, y); terminal(s, x + 55, y, "Vo", side="right")
    x, y = p["vp"]; s.line(x, y, x, 100); s.line(x - 14, 100, x + 14, 100); s.text(x + 18, 100, "V+（例 +5 V）", size=12, anchor="start", color=RED, weight="bold")
    x, y = p["vm"]; s.line(x, y, x, 250); s.gnd(x, 250)
    s.text(640, 300, "マイコン回路などでよく使う（LM358 など）", size=13, color=MUTED)
    s.box(330, 330, 220, 28, "電源端子は省略して描くことも多い", fill=LGRAY, stroke=MUTED, size=11)
    save(s, "op04_opamp_terminals_power.svg")


def op05_transfer():
    s = SVG(860, 400, "オペアンプの入出力特性")
    s.text(430, 26, "入出力特性：差の電圧を Ao 倍するが、電源電圧付近で飽和する", size=17, weight="bold")
    ox, oy = 330, 210
    s.line(90, oy, 600, oy, color=MUTED, w=1.5, marker="ahK"); s.line(ox, 370, ox, 50, color=MUTED, w=1.5, marker="ahK")
    s.text(600, oy + 20, "Vi+ − Vi−（入力の差）", size=12, anchor="end", color=MUTED)
    s.text(ox + 8, 56, "Vo", size=13, anchor="start", color=MUTED, weight="bold")
    s.line(90, 85, 600, 85, color=RED, w=1.5, dash="6 5"); s.text(84, 85, "V+", size=13, anchor="end", color=RED, weight="bold")
    s.line(90, 335, 600, 335, color=BLUE, w=1.5, dash="6 5"); s.text(84, 335, "V−", size=13, anchor="end", color=BLUE, weight="bold")
    s.poly([(100, 318), (ox - 14, 318), (ox + 14, 102), (590, 102)], color=INK, w=4)
    s.poly([(100, 336), (ox - 16, 336), (ox + 16, 84), (590, 84)], color=GREEN, w=2, dash="3 4")
    s.line(ox + 60, 150, ox + 12, 160, color=ORANGE, w=2, marker="ahO"); s.text(ox + 66, 150, "傾き ＝ Ao（10⁵ 倍以上）", size=13, anchor="start", color=ORANGE, weight="bold")
    s.text(470, 118, "飽和（＋側）", size=12, color=MUTED); s.text(190, 304, "飽和（−側）", size=12, color=MUTED)
    s.box(620, 70, 220, 120, ["黒：一般的なオペアンプ", "電源電圧より少し内側で", "頭打ち（内部の電圧ロス）"], fill=LGRAY, stroke=MUTED, size=12)
    s.box(620, 205, 220, 120, ["緑（点線）：", "レール・ツゥ・レール出力", "電源電圧ぎりぎりまで出る"], fill=LGREEN, stroke=GREEN, size=12)
    s.text(430, 390, "入力の差がわずか（数十 μV）でも出力は飽和する → 単体では増幅回路にならない（負帰還が必要）", size=12)
    save(s, "op05_transfer_characteristic.svg")


def op06_ac_char():
    s = SVG(880, 330, "スルーレートと利得帯域幅積")
    s.text(440, 26, "交流特性：スルーレート（左）と利得帯域幅積（右）", size=18, weight="bold")
    # slew rate
    x0, y0 = 60, 250
    s.line(x0, y0, x0 + 330, y0, color=MUTED, w=1.5, marker="ahK"); s.line(x0, y0 + 10, x0, 70, color=MUTED, w=1.5, marker="ahK")
    s.text(x0 + 330, y0 + 18, "時間", size=11, anchor="end", color=MUTED)
    s.poly([(x0, y0 - 10), (x0 + 80, y0 - 10), (x0 + 80, 100), (x0 + 320, 100)], color=BLUE, w=2, dash="6 4")
    s.poly([(x0, y0 - 10), (x0 + 80, y0 - 10), (x0 + 200, 100), (x0 + 320, 100)], color=RED, w=3.5)
    s.text(x0 + 100, 90, "入力（ステップ）", size=12, color=BLUE, weight="bold")
    s.line(x0 + 200, y0 - 10, x0 + 200, 100, color=ORANGE, w=1.5, dash="3 3")
    s.text(x0 + 205, 180, "ΔV", size=13, anchor="start", color=ORANGE, weight="bold")
    s.line(x0 + 80, y0 + 2, x0 + 200, y0 + 2, color=ORANGE, w=1.5, marker="ahO", start_marker="ahO")
    s.text(x0 + 140, y0 + 18, "Δt", size=13, color=ORANGE, weight="bold")
    s.text(x0 + 255, 160, "出力", size=12, color=RED, weight="bold")
    s.box(x0, 280, 330, 40, "SR ＝ ΔV ÷ Δt  [V/μs]", fill=LYEL, stroke=ORANGE, size=15, weight="bold")
    # GBW
    gx, gy = 500, 250
    s.line(gx, gy, gx + 340, gy, color=MUTED, w=1.5, marker="ahK"); s.line(gx, gy + 10, gx, 70, color=MUTED, w=1.5, marker="ahK")
    s.text(gx + 14, gy - 10, "周波数（対数目盛）→", size=11, anchor="start", color=MUTED)
    s.text(gx + 6, 76, "利得 [dB]", size=11, anchor="start", color=MUTED)
    s.poly([(gx, 90), (gx + 60, 90), (gx + 300, 240)], color=RED, w=3.5)
    for k, lab in enumerate(["10 Hz", "100", "1 k", "10 k", "100 k", "1 M"]):
        xx = gx + 60 + k * 48
        s.text(xx, gy + 16, lab, size=10, color=MUTED)
    s.text(gx - 6, 90, "100", size=10, anchor="end", color=MUTED); s.text(gx - 6, 240, "0", size=10, anchor="end", color=MUTED)
    s.text(gx + 220, 150, "周波数が10倍で", size=12, anchor="start", color=RED)
    s.text(gx + 220, 166, "利得は1/10（−20 dB）", size=12, anchor="start", color=RED)
    s.box(gx, 280, 340, 40, "GBW ＝ 利得（倍）× 周波数 ＝ 一定", fill=LYEL, stroke=ORANGE, size=15, weight="bold")
    save(s, "op06_slew_rate_gbw.svg")


def op07_comparator():
    s = SVG(880, 380, "比較回路")
    s.text(440, 26, "比較回路（コンパレータ）：Vi が Vref より高いか低いか", size=18, weight="bold")
    p = opamp(s, 230, 200, plus_top=True)
    x, y = p["top"]; s.line(70, y, x, y); terminal(s, 66, y, "Vi")
    # divider
    dx = 160
    s.line(dx, 80, p["vp"][0], 80); s.line(p["vp"][0], 80, p["vp"][0], p["vp"][1]); s.dot(p["vp"][0], 80)
    s.line(p["vp"][0], 80, p["vp"][0], 62); s.line(p["vp"][0] - 12, 62, p["vp"][0] + 12, 62); s.text(p["vp"][0] + 16, 62, "V+", size=13, anchor="start", weight="bold", color=RED)
    s.line(dx, 80, dx, 110); s.resistor(dx, 140, length=56, label="R1", lside="left"); s.line(dx, 168, dx, 228)
    x, y = p["bot"]; s.line(dx, y, x, y); s.dot(dx, y)
    s.text(dx + 12, y + 16, "Vref", size=13, anchor="start", weight="bold", color=PURPLE)
    s.line(dx, 228, dx, 248); s.resistor(dx, 278, length=56, label="R2", lside="left"); s.line(dx, 306, dx, 326); s.gnd(dx, 326)
    x, y = p["vm"]; s.line(x, y, x, 300); s.line(x - 12, 300, x + 12, 300); s.text(x + 16, 300, "V−（または GND）", size=12, anchor="start", weight="bold", color=BLUE)
    x, y = p["out"]; s.line(x, y, x + 50, y); terminal(s, x + 55, y, "Vo", side="right")
    s.box(70, 340, 330, 30, "Vref ＝ R2 ÷（R1 ＋ R2）× V+", fill=LYEL, stroke=ORANGE, size=14, weight="bold")
    # characteristic
    gx, gy = 560, 200
    s.line(480, gy, 850, gy, color=MUTED, w=1.5, marker="ahK"); s.line(gx, 330, gx, 60, color=MUTED, w=1.5, marker="ahK")
    s.text(850, gy + 18, "Vi", size=13, anchor="end", color=MUTED, weight="bold"); s.text(gx + 8, 66, "Vo", size=13, anchor="start", color=MUTED, weight="bold")
    vx = 690
    s.poly([(490, 300), (vx, 300), (vx, 100), (840, 100)], color=RED, w=3.5)
    s.text(vx, gy + 18, "Vref", size=13, color=PURPLE, weight="bold")
    s.text(gx - 6, 100, "V+", size=12, anchor="end", color=RED); s.text(gx - 6, 300, "V−", size=12, anchor="end", color=BLUE)
    s.text(770, 82, "Vi ＞ Vref → Vo ＝ V+（H）", size=12, color=RED, weight="bold")
    s.text(600, 322, "Vi ＜ Vref → Vo ＝ V−（L）", size=12, color=BLUE, weight="bold")
    save(s, "op07_comparator.svg")


def block(s, x, y, w, h, t, fill=LBLUE, stroke=BLUE):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=2, rx=6)
    s.text(x + w / 2, y + h / 2, t, size=16, weight="bold")


def op08_feedback():
    s = SVG(880, 330, "帰還と負帰還")
    s.text(440, 26, "帰還：出力の一部（β 倍）を入力に戻す", size=18, weight="bold")
    for k, (ox, title, sign, col, note) in enumerate(((30, "正帰還（発振回路）", "+", ORANGE, "入力を増やす向きに戻す → どんどん大きくなる"),
                                                      (460, "負帰還（増幅回路）", "−", GREEN, "入力を打ち消す向きに戻す → 安定する"))):
        s.text(ox + 195, 62, title, size=15, weight="bold", color=col)
        y = 130
        s.line(ox + 10, y, ox + 90, y, marker="ahK"); s.text(ox + 30, y - 16, "入力", size=12)
        s.circle(ox + 105, y, 15, fill="#fff", stroke=INK, sw=2); s.text(ox + 105, y + 1, "Σ", size=14, weight="bold")
        s.line(ox + 120, y, ox + 165, y, marker="ahK")
        s.poly([(ox + 170, y - 32), (ox + 170, y + 32), (ox + 235, y)], close=True, fill="#fff", color=INK, w=2.5)
        s.text(ox + 192, y, "A", size=15, weight="bold")
        s.line(ox + 235, y, ox + 380, y, marker="ahK"); s.text(ox + 360, y - 16, "出力 Vo", size=12)
        s.poly([(ox + 300, y), (ox + 300, 220), (ox + 250, 220)], marker="ahK")
        block(s, ox + 160, 202, 90, 36, "β", fill=LGRAY, stroke=MUTED)
        s.poly([(ox + 160, 220), (ox + 105, 220), (ox + 105, y + 15)], marker="ahK")
        s.text(ox + 92, y + 28, sign, size=20, weight="bold", color=col)
        s.text(ox + 110, 252, "Vf（帰還電圧）", size=12, color=MUTED, anchor="start")
        s.text(ox + 195, 278, note, size=12, color=col, weight="bold")
    s.box(300, 296, 280, 30, "帰還率 β ＝ Vf ÷ Vo", fill=LYEL, stroke=ORANGE, size=14, weight="bold")
    save(s, "op08_feedback.svg")


def op09_noninv():
    s = SVG(880, 400, "非反転増幅回路")
    s.text(440, 26, "非反転増幅回路：Av ＝（R1 ＋ R2）÷ R2、入力と出力は同じ向き", size=17, weight="bold")
    p = opamp(s, 210, 140, plus_top=True)
    x, y = p["top"]; s.line(80, y, x, y); terminal(s, 76, y, "Vi")
    x, y = p["out"]; ox = x + 60
    s.line(x, y, ox + 60, y); terminal(s, ox + 65, y, "Vo", side="right"); s.dot(ox, y)
    s.line(ox, y, ox, 180); s.resistor(ox, 210, length=56, label="R1", value="9 kΩ"); s.line(ox, 238, ox, 262); s.dot(ox, 262)
    s.line(ox, 262, ox, 282); s.resistor(ox, 312, length=56, label="R2", value="1 kΩ"); s.line(ox, 340, ox, 360); s.gnd(ox, 360)
    x, y = p["bot"]; s.poly([(x, y), (170, y), (170, 262), (ox, 262)])
    s.text(178, 250, "Vf", size=13, weight="bold", color=PURPLE, anchor="start")
    s.text(230, 222, "仮想短絡：Vi− ≈ Vi+", size=12, color=ORANGE, weight="bold", anchor="start")
    s.box(520, 60, 340, 110, ["Vf ＝ R2 ÷（R1 ＋ R2）× Vo（分圧）", "負帰還で Vf ≈ Vi になるので", "Vo ＝（R1 ＋ R2）÷ R2 × Vi"], fill=LYEL, stroke=ORANGE, size=14)
    s.box(520, 185, 340, 90, ["例：R1 ＝ 9 kΩ、R2 ＝ 1 kΩ", "Av ＝（9 ＋ 1）÷ 1 ＝ 10 倍（20 dB）"], fill=LBLUE, stroke=BLUE, size=14)
    # waveform
    x0, y0, w = 540, 350, 300
    s.line(x0, y0, x0 + w + 8, y0, color=MUTED, w=1.2, marker="ahK")
    s.path(sine_path(x0, y0, w, 12, cycles=2), color=BLUE, w=2.5)
    s.path(sine_path(x0, y0, w, 40, cycles=2), color=RED, w=2.5)
    s.text(x0 + w + 10, y0 - 34, "Vo", size=12, color=RED, anchor="start", weight="bold")
    s.text(x0 + w + 10, y0 - 10, "Vi", size=12, color=BLUE, anchor="start", weight="bold")
    s.text(x0 + w / 2, 292, "同じ向き（同相）で大きくなる", size=12, color=MUTED)
    save(s, "op09_noninverting_amp.svg")


def op10_inv():
    s = SVG(880, 400, "反転増幅回路")
    s.text(440, 26, "反転増幅回路：Av ＝ −R2 ÷ R1、出力は入力と逆向き", size=17, weight="bold")
    p = opamp(s, 290, 220, plus_top=False)
    x, y = p["top"]  # minus on top
    s.resistor(190, y, vertical=False, length=64, label="R1", value="10 kΩ")
    s.line(70, y, 158, y); terminal(s, 66, y, "Vi"); s.line(222, y, x, y); s.dot(250, y)
    fy = 120
    s.line(250, y, 250, fy); s.resistor(330, fy, vertical=False, length=64, label="R2", value="100 kΩ"); s.line(250, fy, 298, fy)
    ox = p["out"][0] + 30
    s.line(362, fy, ox, fy); s.line(ox, fy, ox, p["out"][1]); s.dot(ox, p["out"][1])
    s.line(p["out"][0], p["out"][1], ox + 50, p["out"][1]); terminal(s, ox + 55, p["out"][1], "Vo", side="right")
    x2, y2 = p["bot"]; s.line(250, y2, x2, y2); s.line(250, y2, 250, y2 + 30); s.gnd(250, y2 + 30)
    s.text(244, y + 34, "Vi− ≈ 0 V", size=12, color=ORANGE, weight="bold", anchor="end")
    s.line(90, y - 22, 140, y - 22, color=GREEN, w=2.5, marker="ahG"); s.text(115, y - 36, "I", size=13, color=GREEN, weight="bold")
    s.line(300, fy + 26, 360, fy + 26, color=GREEN, w=2.5, marker="ahG"); s.text(330, fy + 42, "同じ I が R2 へ", size=11, color=GREEN, weight="bold")
    s.box(520, 60, 340, 110, ["I ＝ Vi ÷ R1（R1 の両端：Vi と 0 V）", "Vo ＝ 0 − I × R2 ＝ −R2 ÷ R1 × Vi", "入力インピーダンス ＝ R1"], fill=LYEL, stroke=ORANGE, size=14)
    s.box(520, 185, 340, 90, ["例：R1 ＝ 10 kΩ、R2 ＝ 100 kΩ", "Av ＝ −100 ÷ 10 ＝ −10 倍"], fill=LBLUE, stroke=BLUE, size=14)
    x0, y0, w = 540, 350, 300
    s.line(x0, y0, x0 + w + 8, y0, color=MUTED, w=1.2, marker="ahK")
    s.path(sine_path(x0, y0, w, 12, cycles=2), color=BLUE, w=2.5)
    s.path(sine_path(x0, y0, w, 40, cycles=2, phase_deg=180), color=RED, w=2.5)
    s.text(x0 + w / 2, 292, "逆向き（位相が 180° 反転）で大きくなる", size=12, color=MUTED)
    save(s, "op10_inverting_amp.svg")


def op11_follower():
    s = SVG(880, 330, "ボルテージフォロワ")
    s.text(440, 26, "ボルテージフォロワ：Av ＝ 1、インピーダンス変換に使う", size=17, weight="bold")
    p = opamp(s, 220, 170, plus_top=False)
    x, y = p["bot"]; s.line(90, y, x, y); terminal(s, 86, y, "Vi")
    x, y = p["top"]; ox = p["out"][0] + 30
    s.poly([(x, y), (190, y), (190, 80), (ox, 80), (ox, p["out"][1])]); s.dot(ox, p["out"][1])
    s.line(p["out"][0], p["out"][1], ox + 50, p["out"][1]); terminal(s, ox + 55, p["out"][1], "Vo", side="right")
    s.text(260, 70, "出力をそのまま − 入力へ（帰還率 β ＝ 1 ＝ 100%）", size=12, color=MUTED)
    s.box(500, 60, 360, 110, ["非反転増幅で R1 ＝ 0（短絡）、R2 ＝ ∞（開放）", "Av ＝（R1 ＋ R2）÷ R2 → 1", "Vo ＝ Vi（電圧はそのまま）"], fill=LYEL, stroke=ORANGE, size=14)
    s.box(500, 185, 360, 125, ["入力インピーダンス：とても高い", "→ センサから電流をほとんど取らない", "出力インピーダンス：とても低い", "→ 後ろの回路に十分な電流を流せる"], fill=LBLUE, stroke=BLUE, size=14)
    save(s, "op11_voltage_follower.svg")


def op12_lm60():
    s = SVG(880, 380, "LM60の出力特性")
    s.text(440, 26, "IC 温度センサ LM60：Vo ＝ 6.25 mV × T ＋ 424 mV", size=17, weight="bold")
    x0, y0, w, h = 90, 320, 470, 250
    s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.5, marker="ahK"); s.line(x0, y0 + 6, x0, y0 - h - 10, color=MUTED, w=1.5, marker="ahK")
    s.text(x0 + w + 6, y0 + 36, "温度 T [℃]", size=12, anchor="end", color=MUTED)
    s.text(x0 + 6, y0 - h - 10, "Vo [mV]", size=12, anchor="start", color=MUTED)
    X = lambda t: x0 + w * t / 50
    Y = lambda v: y0 - h * (v - 400) / 350
    for t in range(0, 51, 10):
        s.text(X(t), y0 + 16, str(t), size=11, color=MUTED)
    for v in (424, 500, 600, 700):
        s.text(x0 - 6, Y(v), str(v), size=11, anchor="end", color=MUTED)
        s.line(x0, Y(v), x0 + w, Y(v), color="#eef2f7", w=1)
    s.line(X(0), Y(424), X(50), Y(424 + 6.25 * 50), color=RED, w=3.5)
    for t, c in ((25, BLUE), (29, ORANGE)):
        v = 424 + 6.25 * t
        s.line(X(t), y0, X(t), Y(v), color=c, w=1.5, dash="4 4"); s.line(x0, Y(v), X(t), Y(v), color=c, w=1.5, dash="4 4")
        s.dot(X(t), Y(v), 5, c)
        if t == 25:
            s.text(X(t) - 10, Y(v) + 18, f"{t}℃ → {v:.2f} mV", size=12, anchor="end", color=c, weight="bold")
        else:
            s.text(X(t) - 10, Y(v) - 14, f"{t}℃ → {v:.2f} mV", size=12, anchor="end", color=c, weight="bold")
    s.box(600, 60, 260, 120, ["傾き：1℃ あたり 6.25 mV", "切片：0℃ で 424 mV", "電源 Vcc：2.7〜10 V"], fill=LYEL, stroke=ORANGE, size=13)
    s.box(600, 195, 260, 120, ["逆算（電圧 → 温度）", "T ＝（Vo − 424）÷ 6.25", "例：590 mV → 26.6℃"], fill=LBLUE, stroke=BLUE, size=13)
    save(s, "op12_lm60_characteristic.svg")


def op13_alarm():
    s = SVG(880, 440, "29℃でLEDが点灯する回路")
    s.text(440, 26, "設計例：29℃ 以上で LED が点灯する回路（単一電源 5 V）", size=17, weight="bold")
    top, bot = 70, 400
    s.line(60, top, 820, top, w=2.5); s.text(826, top, "+5 V", size=13, anchor="start", weight="bold", color=RED)
    s.line(60, bot, 820, bot, w=2.5); s.text(826, bot, "GND", size=13, anchor="start", weight="bold")
    # LM60
    lx = 110
    s.rect(lx - 35, 170, 70, 70, fill=LGRAY, stroke=INK, sw=2, rx=6); s.text(lx, 205, "LM60", size=14, weight="bold")
    s.line(lx, top, lx, 170); s.dot(lx, top); s.text(lx + 6, 150, "1 Vcc", size=11, anchor="start", color=MUTED)
    s.line(lx, 240, lx, bot); s.dot(lx, bot); s.text(lx + 6, 262, "3 GND", size=11, anchor="start", color=MUTED)
    p = opamp(s, 380, 230, plus_top=True, label="1/2 LM358")
    s.line(lx + 35, 205, p["top"][0], p["top"][1] if False else 205)
    s.line(lx + 35, 205, 250, 205); s.line(250, 205, 250, p["top"][1]); s.line(250, p["top"][1], p["top"][0], p["top"][1])
    s.text(lx + 40, 192, "2 Vo（温度に比例）", size=11, anchor="start", color=MUTED)
    s.text(258, p["top"][1] - 12, "非反転入力（3番ピン）", size=10, anchor="start", color=MUTED)
    # divider
    dx = 310
    s.line(dx, top, dx, 100); s.dot(dx, top); s.resistor(dx, 140, length=70, label="R1", value="16 kΩ", lside="left"); s.line(dx, 175, dx, 272)
    s.line(dx, 272, dx, 292); s.resistor(dx, 330, length=70, label="R2", value="2.2 kΩ", lside="left"); s.line(dx, 365, dx, bot); s.dot(dx, bot)
    s.line(dx, p["bot"][1], p["bot"][0], p["bot"][1]); s.dot(dx, p["bot"][1])
    s.text(dx + 8, p["bot"][1] + 16, "Vref ≈ 0.604 V", size=12, anchor="start", color=PURPLE, weight="bold")
    s.text(dx + 8, p["bot"][1] + 32, "（反転入力 2番ピン）", size=10, anchor="start", color=MUTED)
    # power to opamp
    s.line(p["vp"][0], p["vp"][1], p["vp"][0], top); s.dot(p["vp"][0], top); s.text(p["vp"][0] + 6, 110, "8", size=11, anchor="start", color=MUTED)
    s.line(p["vm"][0], p["vm"][1], p["vm"][0], bot); s.dot(p["vm"][0], bot); s.text(p["vm"][0] + 6, 320, "4", size=11, anchor="start", color=MUTED)
    # output -> R -> LED -> GND
    ox = p["out"][0]
    s.line(ox, 230, 560, 230); s.text(ox + 4, 216, "1 OUT", size=11, anchor="start", color=MUTED)
    s.resistor(560, 260, length=56, label="R3", value="220 Ω"); s.line(560, 230, 560, 232)
    s.line(560, 288, 560, 310)
    s.poly([(546, 310), (574, 310), (560, 330)], close=True, fill="#fecaca", color=RED, w=2)
    s.line(546, 330, 574, 330, color=RED, w=3); s.line(570, 316, 584, 302, color=ORANGE, w=2, marker="ahO")
    s.line(560, 330, 560, bot); s.dot(560, bot)
    s.text(590, 320, "LED", size=12, anchor="start", weight="bold", color=RED)
    # bypass cap
    s.line(470, top, 470, 100); s.capacitor(470, 110, gap=5, plate=12); s.line(470, 115, 470, 130)
    s.text(486, 108, "0.1 μF", size=11, anchor="start", color=MUTED)
    s.text(486, 124, "（パスコン、GNDへ）", size=10, anchor="start", color=MUTED)
    s.box(640, 150, 220, 210, ["動作", "温度 28.9℃ 未満", "  LM60 の電圧 ＜ Vref", "  → 出力 L → LED 消灯", "温度 ≧ 28.9℃", "  LM60 の電圧 ≧ Vref", "  → 出力 H → LED 点灯"], fill=LBLUE, stroke=BLUE, size=12)
    save(s, "op13_temperature_alarm.svg")


def op19_ranges():
    s = SVG(880, 420, "LM358の入力・出力の範囲")
    s.text(440, 26, "LM358 が扱える電圧の範囲（入力：同相入力電圧範囲、出力：振れる範囲の目安）", size=16, weight="bold")
    for k, (ox, title, vmin, vmax, ticks, inp, outp) in enumerate((
            (70, "単一電源 ＋5 V", 0.0, 5.0, [0, 1, 2, 3, 3.5, 4, 5], (0.0, 3.5), (0.005, 3.5)),
            (480, "対称電源 ±12 V", -12.0, 12.0, [-12, -6, 0, 6, 10.5, 12], (-12.0, 10.5), (-11.9, 10.5)))):
        top, bot = 70, 360
        Y = lambda v: bot - (v - vmin) / (vmax - vmin) * (bot - top)
        s.text(ox + 150, 50, title, size=15, weight="bold", color=BLUE if k else GREEN)
        s.line(ox + 40, top, ox + 40, bot, color=MUTED, w=1.5)
        for t in ticks:
            s.line(ox + 34, Y(t), ox + 46, Y(t), color=MUTED, w=1.2)
            s.text(ox + 30, Y(t), f"{t:g} V".replace("-", "−"), size=11, anchor="end", color=MUTED)
        s.line(ox + 40, Y(vmax), ox + 330, Y(vmax), color=RED, w=1.5, dash="5 4")
        s.line(ox + 40, Y(vmin), ox + 330, Y(vmin), color=INK, w=1.5, dash="5 4")
        s.text(ox + 334, Y(vmax), "V＋（8番）", size=11, anchor="start", color=RED, weight="bold")
        s.text(ox + 334, Y(vmin), "GND（4番）" if k == 0 else "V−（4番）", size=11, anchor="start", weight="bold")
        s.rect(ox + 80, Y(inp[1]), 80, Y(inp[0]) - Y(inp[1]), fill=LGREEN, stroke=GREEN, sw=2, rx=4)
        s.text(ox + 120, (Y(inp[1]) + Y(inp[0])) / 2 - 10, "入力", size=13, weight="bold", color=GREEN)
        s.text(ox + 120, (Y(inp[1]) + Y(inp[0])) / 2 + 10, "OK", size=13, weight="bold", color=GREEN)
        s.rect(ox + 80, Y(vmax), 80, Y(inp[1]) - Y(vmax), fill="#fee2e2", stroke=RED, sw=1.5, rx=4, dash="4 3")
        s.text(ox + 120, (Y(vmax) + Y(inp[1])) / 2, "範囲外", size=11, color=RED, weight="bold")
        s.rect(ox + 200, Y(outp[1]), 80, Y(outp[0]) - Y(outp[1]), fill=LBLUE, stroke=BLUE, sw=2, rx=4)
        s.text(ox + 240, (Y(outp[1]) + Y(outp[0])) / 2 - 10, "出力", size=13, weight="bold", color=BLUE)
        s.text(ox + 240, (Y(outp[1]) + Y(outp[0])) / 2 + 10, "の目安", size=12, weight="bold", color=BLUE)
        s.text(ox + 286, Y(outp[1]) + 12, "V＋ − 1.5 V", size=10, anchor="start", color=BLUE)
        s.text(ox + 286, Y(outp[1]) + 26, "程度まで", size=10, anchor="start", color=BLUE)
    s.text(440, 392, "入力の上限は V＋ − 1.5 V（25℃）。下限は V−（GND）まで。GND より 0.3 V 以上低い電圧は入れない", size=12)
    s.text(440, 410, "出力の上限は負荷と電源電圧で変わる（重い負荷ほど低い）。L 側は軽い負荷なら V− の数 mV 上まで下がる", size=12, color=MUTED)
    save(s, "op19_lm358_ranges.svg")


def op25_lm60_pinout():
    s = SVG(900, 460, "LM60 のピン配置と内部")
    s.text(450, 26, "LM60（TO-92）のピン配置と内部のしくみ", size=17, weight="bold")
    # 正面図
    x, y = 120, 70
    s.path(f"M{x-55},{y+110} L{x-55},{y+40} A55,45 0 0 1 {x+55},{y+40} L{x+55},{y+110} Z", fill="#1f2937", color=INK, w=2)
    s.text(x, y + 70, "LM60", size=15, color="#fff", weight="bold")
    s.text(x, y + 92, "BIZ", size=12, color="#fde68a", weight="bold")
    for i, (lab, col) in enumerate((("1 +Vs", RED), ("2 Vo", PURPLE), ("3 GND", INK))):
        lx = x - 30 + i * 30
        s.line(lx, y + 110, lx, y + 190, color="#9ca3af", w=5)
        s.text(lx, y + 208 + (i % 2) * 16, lab, size=12, weight="bold", color=col)
    s.text(x, y + 262, "正面（平らな面）を手前、足を下", size=12, color=MUTED)
    s.text(x, y + 280, "左から 1・2・3", size=13, weight="bold")
    # 底面図
    bx, by = 330, 150
    s.path(f"M{bx-70},{by} L{bx+70},{by} A70,70 0 0 1 {bx-70},{by} Z", fill="#e5e7eb", color=INK, w=2)
    for i, lab in enumerate(("+Vs", "Vout", "GND")):
        px = bx - 34 + i * 34
        s.rect(px - 8, by + 8, 16, 12, fill="#fff", stroke=INK, sw=1.5)
        s.text(px, by - 10, lab, size=11, weight="bold")
    s.text(bx, by + 92, "底面図（データシートの描き方）", size=12, color=MUTED)
    s.text(bx, by + 110, "平らな面が上。左から +Vs・Vout・GND", size=12, color=MUTED)
    s.text(bx, by + 128, "→ 正面図と左右は同じ", size=12, weight="bold", color=BLUE)
    # 内部ブロック
    ox, oy = 520, 60
    s.rect(ox, oy + 20, 340, 250, fill="#fff", stroke=INK, sw=2, rx=8)
    s.text(ox + 30, oy + 12, "+Vs", size=12, weight="bold", color=RED)
    s.line(ox + 40, oy + 20, ox + 40, oy + 60)
    s.rect(ox + 20, oy + 60, 120, 90, fill=LBLUE, stroke=BLUE, sw=1.5, rx=6)
    s.text(ox + 80, oy + 80, "温度を感じる", size=11, weight="bold", color=BLUE)
    s.text(ox + 80, oy + 96, "トランジスタ", size=11, weight="bold", color=BLUE)
    s.text(ox + 80, oy + 120, "（VBE が温度で", size=10, color=MUTED)
    s.text(ox + 80, oy + 134, "　変わる）", size=10, color=MUTED)
    s.line(ox + 80, oy + 150, ox + 80, oy + 185); s.dot(ox + 80, oy + 170)
    s.circle(ox + 80, oy + 205, 18, fill="#fff", stroke=INK, sw=2)
    s.line(ox + 80, oy + 195, ox + 80, oy + 215, color=INK, w=2, marker="ahK")
    s.text(ox + 110, oy + 205, "定電流", size=10, anchor="start", color=MUTED)
    s.line(ox + 80, oy + 223, ox + 80, oy + 270)
    s.text(ox + 80, oy + 290, "GND", size=12, weight="bold")
    s.line(ox + 80, oy + 170, ox + 190, oy + 170)
    s.poly([(ox + 190, oy + 145), (ox + 190, oy + 195), (ox + 245, oy + 170)], close=True, fill="#fff", color=INK, w=2)
    s.text(ox + 205, oy + 170, "×", size=12, weight="bold")
    s.line(ox + 245, oy + 170, ox + 340, oy + 170)
    terminal(s, ox + 345, oy + 170, "Vo", side="right", color=PURPLE)
    s.text(ox + 220, oy + 120, "増幅して", size=11, color=MUTED)
    s.text(ox + 220, oy + 136, "6.25 mV/℃＋424 mV に", size=11, color=MUTED)
    s.box(20, 392, 860, 56, ["TO-92 の LM60：1 番 ＋Vs（電源 2.7〜10 V）、2 番 Vo（温度に比例した電圧）、3 番 GND",
                             "逆に挿すと電源が逆向きにかかり、センサが熱くなって壊れる → 通電直後に指で触って確認"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "op25_lm60_pinout.svg")


def op26_lm60_range():
    s = SVG(880, 400, "LM60 の全温度範囲の出力")
    s.text(440, 26, "LM60 の出力：−40〜＋125℃ で 174〜1205 mV（マイナスの温度でも出力はプラス）", size=15, weight="bold")
    x0, y0, w, h = 90, 340, 480, 270
    X = lambda t: x0 + w * (t + 50) / 200
    Y = lambda v: y0 - h * v / 1400
    s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.5, marker="ahK"); s.line(x0, y0 + 6, x0, y0 - h - 10, color=MUTED, w=1.5, marker="ahK")
    for t in range(-50, 151, 25):
        s.text(X(t), y0 + 16, f"{t}".replace("-", "−"), size=10, color=MUTED)
        s.line(X(t), y0, X(t), y0 - h, color="#eef2f7", w=1)
    for v in range(0, 1401, 200):
        s.text(x0 - 8, Y(v), str(v), size=10, anchor="end", color=MUTED)
        s.line(x0, Y(v), x0 + w, Y(v), color="#eef2f7", w=1)
    s.line(X(0), y0, X(0), y0 - h, color=MUTED, w=1.2, dash="4 3")
    s.text(x0 + w + 6, y0 + 32, "温度 T [℃]", size=12, anchor="end", color=MUTED)
    s.text(x0 + 6, y0 - h - 12, "Vo [mV]", size=12, anchor="start", color=MUTED)
    s.line(X(-40), Y(174), X(125), Y(1205.25), color=RED, w=3.5)
    for t, v, c in ((-40, 174, BLUE), (0, 424, INK), (25, 580.25, GREEN), (125, 1205.25, ORANGE)):
        s.dot(X(t), Y(v), 5, c)
        s.text(X(t) + 8, Y(v) + (14 if t < 100 else -10), f"{t}℃ → {v:g} mV".replace("-", "−"), size=11, anchor="start" if t < 100 else "end", color=c, weight="bold")
    s.box(600, 60, 260, 110, ["Vo ＝ 6.25 mV × T ＋ 424 mV", "0℃ でも 424 mV 出る", "（オフセット）"], fill=LYEL, stroke=ORANGE, size=13)
    s.box(600, 185, 260, 140, ["−40℃：6.25 × (−40) ＝ −250", "　−250 ＋ 424 ＝ 174 mV", "→ マイナスの電源なしで", "　 マイナスの温度が測れる"],
          fill=LBLUE, stroke=BLUE, size=13)
    save(s, "op26_lm60_range.svg")


def op27_lm60_amp():
    s = SVG(880, 380, "LM60 の出力を増幅する")
    s.text(440, 26, "応用：LM60 の出力を非反転増幅（3 倍）して、1℃ あたりの電圧を大きくする", size=15, weight="bold")
    lx = 100
    s.rect(lx - 40, 140, 80, 70, fill=LGRAY, stroke=INK, sw=2, rx=6); s.text(lx, 175, "LM60", size=14, weight="bold")
    s.line(lx, 140, lx, 90); s.text(lx + 6, 86, "+5 V", size=12, anchor="start", color=RED, weight="bold")
    s.line(lx, 210, lx, 300); s.gnd(lx, 300)
    p = opamp(s, 300, 175, plus_top=True, label="LM358")
    s.line(lx + 40, 175, 220, 175); s.line(220, 175, 220, p["top"][1]); s.line(220, p["top"][1], p["top"][0], p["top"][1])
    s.text(lx + 46, 162, "6.25 mV/℃ ＋ 424 mV", size=11, anchor="start", color=PURPLE)
    ox = p["out"][0] + 50
    s.line(p["out"][0], 175, ox + 70, 175); s.dot(ox, 175); terminal(s, ox + 75, 175, "Vo", side="right", color=PURPLE)
    s.line(ox, 175, ox, 205); s.resistor(ox, 232, length=50, label="R1", value="2 kΩ"); s.line(ox, 257, ox, 280); s.dot(ox, 280)
    s.line(ox, 280, ox, 295); s.resistor(ox, 320, length=46, label="R2", value="1 kΩ"); s.line(ox, 343, ox, 355); s.gnd(ox, 355)
    s.poly([p["bot"], (270, p["bot"][1]), (270, 280), (ox, 280)])
    s.box(600, 60, 260, 150, ["Av ＝ 1 ＋ 2 ÷ 1 ＝ 3 倍", "Vo ＝ 3 ×（6.25T ＋ 424）", "　 ＝ 18.75 mV × T ＋ 1272 mV",
                              "25℃ → 1.741 V", "29℃ → 1.816 V"], fill=LYEL, stroke=ORANGE, size=13)
    s.box(600, 225, 260, 120, ["1℃ あたり 6.25 mV →", "18.75 mV に（3 倍）", "DMM の 1 mV ＝ 約 0.05℃", "→ 細かく読める"], fill=LBLUE, stroke=BLUE, size=13)
    save(s, "op27_lm60_amplifier.svg")


def op28_two_stage():
    s = SVG(1000, 520, "非反転増幅＋比較回路の温度スイッチ")
    s.text(500, 26, "16P 課題：LM60 → 非反転増幅（3 倍）→ 比較回路 → LED（29℃ 以上で点灯）", size=16, weight="bold")
    top, bot = 70, 470
    s.line(330, top, 780, top, w=2.5, color="#ca8a04"); s.text(786, top, "+15 V", size=12, anchor="start", weight="bold", color="#ca8a04")
    s.line(40, bot, 780, bot, w=2.5); s.text(786, bot, "GND", size=12, anchor="start", weight="bold")
    # LM60 (+5V)
    lx = 90
    s.rect(lx - 38, 210, 76, 76, fill=LGRAY, stroke=INK, sw=2, rx=6)
    s.text(lx, 240, "LM60", size=14, weight="bold"); s.text(lx, 260, "温度センサ", size=10, color=MUTED)
    s.line(lx, 210, lx, 140); s.circle(lx, 135, 5, fill="#fff", stroke=RED, sw=2.5)
    s.text(lx, 118, "+5 V", size=13, weight="bold", color=RED)
    s.text(lx + 8, 160, "※ +15 V は不可", size=10, anchor="start", color=RED, weight="bold")
    s.text(lx + 8, 174, "（最大 10 V）", size=10, anchor="start", color=RED)
    s.line(lx, 286, lx, bot); s.dot(lx, bot)
    s.text(lx + 42, 236, "Vout", size=11, anchor="start", color=PURPLE, weight="bold")
    # amp1
    p1 = opamp(s, 250, 260, plus_top=True, label="①")
    s.line(lx + 38, 248, 200, 248); s.line(200, 248, 200, p1["top"][1]); s.line(200, p1["top"][1], p1["top"][0], p1["top"][1])
    o1 = p1["out"][0] + 30
    s.line(p1["out"][0], 260, o1, 260); s.dot(o1, 260)
    s.line(o1, 260, o1, 350); s.line(o1, 350, o1 - 40, 350)
    s.resistor(o1 - 70, 350, vertical=False, length=56, label="R1", value="2 kΩ")
    s.line(o1 - 98, 350, 220, 350); s.dot(220, 350)
    s.line(220, p1["bot"][1], p1["bot"][0], p1["bot"][1]); s.line(220, p1["bot"][1], 220, 380)
    s.resistor(220, 408, length=46, label="R2", value="1 kΩ", lside="left"); s.line(220, 431, 220, bot); s.dot(220, bot)
    s.text(250, 450, "〈非反転増幅回路〉 Av ＝ 1 ＋ 2 ÷ 1 ＝ 3", size=12, anchor="start", color=BLUE, weight="bold")
    s.text(o1 + 6, 248, "VA", size=12, anchor="start", color=PURPLE, weight="bold")
    # amp2
    p2 = opamp(s, 560, 260, plus_top=True, label="②")
    s.line(o1, 260, 520, 260); s.line(520, 260, 520, p2["top"][1]); s.line(520, p2["top"][1], p2["top"][0], p2["top"][1])
    # VR（+15V から下ろす線は VA の線を「またぐ」）
    vx = 470
    s.line(vx, top, vx, 250); s.path(f"M{vx},250 A10,10 0 0 1 {vx},270", color=INK, w=2); s.line(vx, 270, vx, 330); s.dot(vx, top)
    s.resistor(vx, 360, length=56, label="VR", value="10 kΩ", lside="left")
    s.line(vx - 20, 385, vx + 20, 335, color=INK, w=1.8, marker="ahK")
    s.line(vx, 388, vx, bot); s.dot(vx, bot)
    s.line(vx + 14, 360, 500, 360); s.line(500, 360, 500, p2["bot"][1]); s.line(500, p2["bot"][1], p2["bot"][0], p2["bot"][1])
    s.text(505, 340, "Vref", size=12, anchor="start", color=PURPLE, weight="bold")
    s.text(560, 450, "〈比較回路〉", size=12, anchor="start", color=BLUE, weight="bold")
    # output LED
    ox = p2["out"][0] + 50
    s.line(p2["out"][0], 260, ox, 260); s.line(ox, 260, ox, 290)
    s.resistor(ox, 318, length=50, label="R4", value="1 kΩ"); s.line(ox, 343, ox, 370)
    s.poly([(ox - 14, 370), (ox + 14, 370), (ox, 392)], close=True, fill="#fecaca", color=RED, w=2)
    s.line(ox - 14, 392, ox + 14, 392, color=RED, w=3); s.line(ox + 10, 376, ox + 24, 362, color=ORANGE, w=2, marker="ahO")
    s.text(ox + 26, 384, "LED", size=12, anchor="start", weight="bold", color=RED)
    s.line(ox, 392, ox, bot); s.dot(ox, bot)
    s.box(830, 90, 160, 130, ["VA ＝ 3 × Vout", "＝ 18.75T＋1272", "　　　　[mV]", "29℃ → 1.816 V", "Vref を 1.816 V に"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(830, 235, 160, 95, ["VA ＞ Vref → H", "→ LED 点灯", "VA ＜ Vref", "→ 消灯"], fill=LBLUE, stroke=BLUE, size=12)
    s.box(830, 345, 160, 110, ["LM358 の電源", "（図では省略）", "8 番 → +15 V", "4 番 → GND"], fill=LGRAY, stroke=MUTED, size=12)
    s.text(450, 500, "①②は 1 個の LM358 の中の 2 回路（① ピン 1〜3、② ピン 5〜7）", size=12, color=MUTED)
    save(s, "op28_two_stage_schematic.svg")


if __name__ == "__main__":
    for f in (op01_signals, op02_packages, op03_amp_symbol, op04_opamp_terminals, op05_transfer, op06_ac_char,
              op07_comparator, op08_feedback, op09_noninv, op10_inv, op11_follower, op12_lm60, op13_alarm, op19_ranges, op25_lm60_pinout, op26_lm60_range, op27_lm60_amp, op28_two_stage):
        f()
    print("ok")
