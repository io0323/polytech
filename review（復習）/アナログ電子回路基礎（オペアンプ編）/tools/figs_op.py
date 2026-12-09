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
    s = SVG(860, 300, "アナログ信号とディジタル信号")
    s.text(430, 26, "アナログ信号（連続）とディジタル信号（離散）", size=18, weight="bold")
    for k, (ox, title, col) in enumerate(((40, "アナログ信号：連続的に変化", RED), (460, "ディジタル信号：とびとびの値（H / L）", BLUE))):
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


# --------- full breadboard (a-j) ---------
P = 22


class BBF:
    def __init__(self, s, x0, y0, n=30, rails=None):
        self.s, self.x0, self.y0, self.n = s, x0, y0, n
        rails = rails or {"T+": ("+5V", RED), "T-": ("GND", INK), "B-": ("GND", INK), "B+": ("+5V", RED)}
        W = (n + 1) * P
        s.rect(x0 - 8, y0 - 22, W + 40, 16 * P + 4, fill="#fafaf9", stroke="#d6d3d1", sw=2, rx=10)
        for rr in ("T+", "T-", "B-", "B+"):
            lab, col = rails[rr]
            y = self.Y(rr)
            off = -10 if rr in ("T+", "B-") else 10
            s.line(x0 + 8, y + off, x0 + W - 8, y + off, color=col, w=2)
            s.text(x0 + W + 14, y, lab, size=10, weight="bold", color=col)
            for c in range(1, n + 1):
                self.hole(*self.H(rr, c))
        for c in range(1, n + 1):
            if c % 5 == 0 or c == 1:
                s.text(x0 + c * P, self.Y("a") - 15, str(c), size=9, color=MUTED)
            for r in "abcdefghij":
                self.hole(*self.H(r, c))
        for r in "abcdefghij":
            s.text(x0 + 6, self.Y(r), r, size=10, color=MUTED)
        s.rect(x0 + 14, self.Y("e") + P * 0.5 - 4, W - 24, 8, fill="#e7e5e4", stroke="none")

    def Y(self, r):
        y0 = self.y0
        m = {"T+": 0, "T-": 1, "B-": 14.2, "B+": 15.2}
        if r in m:
            return y0 + m[r] * P
        rows = "abcdefghij"
        i = rows.index(r)
        return y0 + (2.8 + i + (1 if i >= 5 else 0)) * P

    def H(self, r, c):
        return (self.x0 + c * P, self.Y(r))

    def hole(self, x, y):
        self.s.rect(x - 4, y - 4, 8, 8, fill="#e7e5e4", stroke="#a8a29e", sw=1, rx=2)

    def wire(self, h1, h2, color, w=4):
        a, b = self.H(*h1), self.H(*h2)
        self.s.line(a[0], a[1], b[0], b[1], color=color, w=w)
        self.s.dot(*a, r=3.5, color=color); self.s.dot(*b, r=3.5, color=color)

    def res(self, h1, h2, bands, label=None):
        a, b = self.H(*h1), self.H(*h2)
        s = self.s
        s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2.5)
        s.dot(*a, r=3, color="#6b7280"); s.dot(*b, r=3, color="#6b7280")
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        vert = abs(a[0] - b[0]) < 1
        if vert:
            s.rect(mx - 7, my - 18, 14, 36, fill="#e8d3a8", stroke="#a16207", sw=1.2, rx=6)
            for i, c in enumerate(bands):
                s.rect(mx - 7, my - 13 + i * 7 + (3 if i == 3 else 0) - 1.5, 14, 3.5, fill=c, stroke="none")
            if label:
                s.text(mx + 10, my, label, size=10, weight="bold", anchor="start")
        else:
            s.rect(mx - 18, my - 7, 36, 14, fill="#e8d3a8", stroke="#a16207", sw=1.2, rx=6)
            for i, c in enumerate(bands):
                s.rect(mx - 13 + i * 7 + (3 if i == 3 else 0) - 1.5, my - 7, 3.5, 14, fill=c, stroke="none")
            if label:
                s.text(mx, my - 14, label, size=10, weight="bold")


C = {"bk": "#111827", "br": "#8b4513", "rd": "#dc2626", "or": "#f97316", "gd": "#d4a017"}


def op14_bb():
    s = SVG(900, 580, "温度センサ回路のブレッドボード配線")
    s.text(450, 22, "29℃ で LED が点灯する回路の配線（穴番号つき）", size=17, weight="bold")
    bb = BBF(s, 60, 70, 30)
    # PSU leads
    s.poly([(30, bb.Y("T+")), bb.H("T+", 1)], color=RED, w=4)
    s.poly([(30, bb.Y("T-")), bb.H("T-", 1)], color=INK, w=4)
    s.text(26, bb.Y("T+"), "＋", size=12, anchor="end", color=RED, weight="bold"); s.text(26, bb.Y("T-"), "−", size=12, anchor="end", weight="bold")
    # link top/bottom rails
    bb.wire(("T+", 30), ("B+", 30), RED, w=3); bb.wire(("T-", 29), ("B-", 29), INK, w=3)
    # LM60 at c3 c4 c5 (pins 1,2,3)
    for i, lab in enumerate(("1", "2", "3")):
        x, y = bb.H("c", 3 + i)
        s.line(x, y, x, y - 30, color="#9ca3af", w=2.5); s.dot(x, y, 3, "#6b7280")
        s.text(x, y + 13, lab, size=9, weight="bold", color=PURPLE)
    x, y = bb.H("c", 4)
    s.path(f"M{x-28},{y-30} L{x-28},{y-44} A28,18 0 0 1 {x+28},{y-44} L{x+28},{y-30} Z", fill="#1f2937", color=INK, w=1.5)
    s.text(x, y - 40, "LM60", size=9, color="#fff", weight="bold")
    bb.wire(("a", 3), ("T+", 3), RED, w=3)
    bb.wire(("a", 5), ("T-", 5), INK, w=3)
    # LM358 straddling: pins 1-4 at f10..f13, 8-5 at e10..e13
    xa, ya = bb.H("e", 10); xb, yb = bb.H("f", 13)
    s.rect(xa - 10, ya - 2, (xb - xa) + 20, (yb - ya) + 4, fill="#374151", stroke=INK, sw=1.5, rx=3)
    s.path(f"M{xa-10},{(ya+yb)/2-7} A7,7 0 0 1 {xa-10},{(ya+yb)/2+7}", fill="#fafaf9", color="#fafaf9", w=1)
    s.text((xa + xb) / 2, (ya + yb) / 2, "LM358", size=10, color="#fff", weight="bold")
    for i in range(4):
        s.text(bb.H("f", 10 + i)[0], bb.Y("f") + 13, str(1 + i), size=9, color=PURPLE, weight="bold")
        s.text(bb.H("e", 10 + i)[0], bb.Y("e") - 12, str(8 - i), size=9, color=PURPLE, weight="bold")
        s.dot(*bb.H("f", 10 + i), r=3, color="#d1d5db"); s.dot(*bb.H("e", 10 + i), r=3, color="#d1d5db")
    bb.wire(("a", 10), ("T+", 10), RED, w=3)                      # pin8 V+
    bb.wire(("j", 13), ("B-", 13), INK, w=3)                      # pin4 GND
    # unused amp B: follower with IN2+ to GND (pin7-pin6 tied, pin5 -> GND)
    bb.wire(("c", 11), ("c", 12), TEAL, w=3)
    bb.wire(("a", 13), ("T-", 13), INK, w=3)
    # bypass cap between top rails at col 12
    a, b = bb.H("T+", 12), bb.H("T-", 12)
    s.line(a[0], a[1], b[0], b[1], color="#9ca3af", w=2)
    s.add(f'<ellipse cx="{a[0]+13}" cy="{(a[1]+b[1])/2}" rx="9" ry="7" fill="#f59e0b" stroke="#92400e" stroke-width="1.2"/>')
    s.line(a[0], (a[1] + b[1]) / 2, a[0] + 5, (a[1] + b[1]) / 2, color="#9ca3af", w=2)
    s.text(a[0] + 26, (a[1] + b[1]) / 2, "0.1μF", size=9, anchor="start", color=MUTED, weight="bold")
    # sensor out (col4 upper) -> IN+ pin3 (col12 lower)
    bb.wire(("d", 4), ("h", 12), GREEN, w=3)
    # output: R3 i10 -> i6, LED A h6 / K h5, j5 -> GND
    bb.res(("i", 10), ("i", 6), ["#dc2626", "#dc2626", "#8b4513", "#d4a017"], None)
    s.text(bb.H("i", 8)[0], bb.Y("i") + 18, "R3", size=10, weight="bold")
    a, k = bb.H("h", 6), bb.H("h", 5)
    mx = (a[0] + k[0]) / 2
    s.line(a[0], a[1], mx + 4, a[1] - 8, color="#9ca3af", w=2); s.line(k[0], k[1], mx - 4, k[1] - 8, color="#9ca3af", w=2)
    s.circle(mx, a[1] - 14, 9, fill="#fecaca", stroke=RED, sw=2)
    s.dot(*a, r=3, color="#6b7280"); s.dot(*k, r=3, color="#6b7280")
    s.text(a[0] + 9, a[1] - 3, "A", size=9, weight="bold", color=RED, anchor="start")
    s.text(k[0] - 9, k[1] - 3, "K", size=9, weight="bold", color=BLUE, anchor="end")
    bb.wire(("j", 5), ("B-", 5), INK, w=3)
    # divider: R1 B+17 -> j17, R2 i17 -> i21, j21 -> GND, Vref g17 -> g11
    bb.res(("B+", 17), ("j", 17), ["#8b4513", "#3b82f6", "#f97316", "#d4a017"], None)
    s.text(bb.H("j", 17)[0] + 12, bb.Y("B-") + 2, "R1", size=10, weight="bold", anchor="start")
    bb.res(("i", 17), ("i", 21), ["#dc2626", "#dc2626", "#dc2626", "#d4a017"], None)
    s.text(bb.H("i", 19)[0], bb.Y("i") + 18, "R2", size=10, weight="bold")
    bb.wire(("j", 21), ("B-", 21), INK, w=3)
    bb.wire(("g", 17), ("g", 11), PURPLE, w=3)
    s.box(40, 450, 410, 100, ["緑：LM60 の出力 d4 → LM358 の 3番の列 h12", "紫：Vref の列 g17 → LM358 の 2番の列 g11",
                              "R1 16 kΩ（茶青橙金）：下の＋レール → j17", "R2 2.2 kΩ（赤赤赤金）：i17 〜 i21、j21 → GND"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(470, 450, 410, 118, ["LM358：切り欠きを左に、1〜4番を f10〜f13、8〜5番を e10〜e13", "R3 220 Ω（赤赤茶金）：i10 〜 i6",
                               "LED：A（長い足）→ h6、K → h5、j5 → GND", "上下のレールは列29（GND）・列30（＋）でつなぐ", "青緑：使わない B 回路の処理（c11–c12、a13 → GND）"], fill=LBLUE, stroke=BLUE, size=12)
    save(s, "op14_bb_temperature_alarm.svg")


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


if __name__ == "__main__":
    for f in (op01_signals, op02_packages, op03_amp_symbol, op04_opamp_terminals, op05_transfer, op06_ac_char,
              op07_comparator, op08_feedback, op09_noninv, op10_inv, op11_follower, op12_lm60, op13_alarm, op14_bb, op19_ranges):
        f()
    print("ok")
