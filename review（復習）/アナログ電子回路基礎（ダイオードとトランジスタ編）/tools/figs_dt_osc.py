"""ダイオードとトランジスタ編：オシロスコープ（第9章）と 2SC1815 データシート（第10章）の図"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


SCR_BG = "#0f172a"
GRID = "#334155"
CH1C = "#facc15"
CH2C = "#38bdf8"


def screen(s, x, y, w=400, h=320, nx=10, ny=8):
    """オシロの画面（横 10 目盛り × 縦 8 目盛り）。(x0, y0, dx, dy) を返す"""
    s.rect(x, y, w, h, fill=SCR_BG, stroke=INK, sw=2, rx=6)
    dx, dy = w / nx, h / ny
    for i in range(1, nx):
        s.line(x + i * dx, y, x + i * dx, y + h, color=GRID, w=1, dash="2 4")
    for j in range(1, ny):
        s.line(x, y + j * dy, x + w, y + j * dy, color=GRID, w=1, dash="2 4")
    s.line(x + w / 2, y, x + w / 2, y + h, color="#475569", w=1.2)
    s.line(x, y + h / 2, x + w, y + h / 2, color="#475569", w=1.2)
    return x, y, dx, dy


def square(x0, ybase, dx, dy, divs_high, period_div, n_period, start=0.5, total=10):
    pts = []
    t = 0
    xstart = x0
    level = 0
    pts.append((xstart, ybase))
    tt = start
    pts.append((x0 + tt * dx, ybase))
    while tt < total:
        pts.append((x0 + tt * dx, ybase - divs_high * dy))
        tt2 = min(tt + period_div / 2, total)
        pts.append((x0 + tt2 * dx, ybase - divs_high * dy))
        if tt2 >= total:
            break
        pts.append((x0 + tt2 * dx, ybase))
        tt3 = min(tt2 + period_div / 2, total)
        pts.append((x0 + tt3 * dx, ybase))
        tt = tt3
    return pts


def marker(s, x, y, label, color):
    s.poly([(x - 14, y - 7), (x - 14, y + 7), (x - 2, y)], close=True, fill=color, color=color, w=1)
    s.text(x - 20, y, label, size=11, anchor="end", color=color, weight="bold")


# ---------- osc01 画面の見方 ----------
def osc01():
    s = SVG(880, 440, "オシロスコープの画面の見方")
    s.text(440, 26, "画面の見方：縦が電圧、横が時間。1 目盛り（div）あたりの値が下に表示される", size=16, weight="bold")
    x0, y0, dx, dy = screen(s, 90, 50, 480, 320)
    # CH1 正弦波（GND は 2 div 上）、CH2 方形波（GND は下から 1 div）
    g1 = y0 + 2.5 * dy
    pts = [(x0 + i * 480 / 300, g1 - 1.2 * dy * math.sin(i / 300 * 2 * math.pi * 2.5)) for i in range(301)]
    s.poly(pts, color=CH1C, w=2.5)
    g2 = y0 + 7 * dy
    s.poly(square(x0, g2, dx, dy, 2.5, 4, 3), color=CH2C, w=2.5)
    marker(s, x0, g1, "1", CH1C); marker(s, x0, g2, "2", CH2C)
    s.text(x0 + 4, y0 + 330 + 20, "CH1 500mV", size=13, anchor="start", color="#a16207", weight="bold")
    s.text(x0 + 130, y0 + 330 + 20, "CH2 5.00V", size=13, anchor="start", color="#0369a1", weight="bold")
    s.text(x0 + 260, y0 + 330 + 20, "M 250μs", size=13, anchor="start", weight="bold")
    s.box(600, 50, 260, 70, ["◀1・◀2 の印", "その CH の GND（0 V）の位置"], fill=LYEL, stroke=ORANGE, size=13)
    s.box(600, 135, 260, 85, ["CH1 500mV", "CH1 の縦 1 目盛り ＝ 500 mV", "（VOLTS/DIV）"], fill="#fef9c3", stroke="#a16207", size=13)
    s.box(600, 235, 260, 70, ["CH2 5.00V", "CH2 の縦 1 目盛り ＝ 5 V"], fill="#e0f2fe", stroke="#0369a1", size=13)
    s.box(600, 320, 260, 85, ["M 250μs", "横 1 目盛り ＝ 250 μs", "（SEC/DIV、全 CH 共通）"], fill=LGRAY, stroke=MUTED, size=13)
    save(s, "dt19_osc_screen.svg")


# ---------- osc02 VOLTS/DIV ----------
def osc02():
    s = SVG(880, 400, "VOLTS/DIV を変えたときの見え方")
    s.text(440, 26, "VOLTS/DIV を変えても、波形の電圧そのものは変わらない（見え方の倍率が変わるだけ）", size=15, weight="bold")
    for k, (ox, vdiv, h, lab) in enumerate(((40, 5.0, 1.0, "5.00 V/div：高さ 1 目盛り"), (470, 2.0, 2.5, "2.00 V/div：高さ 2.5 目盛り"))):
        x0, y0, dx, dy = screen(s, ox, 50, 370, 240)
        g = y0 + 6 * dy
        s.poly(square(x0, g, dx, dy, h, 3, 3), color=CH1C, w=2.5)
        marker(s, x0, g, "1", CH1C)
        s.line(x0 + 2.2 * dx, g, x0 + 2.2 * dx, g - h * dy, color=RED, w=2, marker="ahR", start_marker="ahR")
        s.text(ox + 185, 312, lab, size=14, weight="bold", color=BLUE)
        s.text(ox + 185, 334, f"{vdiv:g} V × {h:g} 目盛り ＝ {vdiv * h:g} V", size=14, weight="bold")
    s.box(140, 352, 600, 36, "どちらも 5 V の方形波。目盛りの値（V/div）× 目盛りの数 ＝ 実際の電圧", fill=LYEL, stroke=ORANGE, size=13)
    save(s, "dt20_osc_volts_div.svg")


# ---------- osc03 結合方式 ----------
def osc03():
    s = SVG(900, 360, "入力結合 GND・DC・AC")
    s.text(450, 26, "入力結合（カップリング）：同じ 0〜5 V の方形波の見え方", size=16, weight="bold")
    titles = [("GND", "GND ラインだけ表示", "0 V の位置を確かめる"), ("DC 結合", "GND から見たそのままの波形", "0〜5 V がそのまま見える"),
              ("AC 結合", "平均値を 0 V として交流分だけ表示", "−2.5〜＋2.5 V に見える")]
    for k, (t, d1, d2) in enumerate(titles):
        ox = 30 + k * 290
        x0, y0, dx, dy = screen(s, ox, 60, 260, 200, nx=10, ny=8)
        g = y0 + 5 * dy
        marker(s, x0, g, "1", CH1C)
        if k == 0:
            s.line(x0, g, x0 + 260, g, color=CH1C, w=2.5)
        elif k == 1:
            s.poly(square(x0, g, dx, dy, 2.5, 4, 2), color=CH1C, w=2.5)
        else:
            s.poly(square(x0, g + 1.25 * dy, dx, dy, 2.5, 4, 2), color=CH1C, w=2.5)
        s.text(ox + 130, 52, t, size=15, weight="bold", color=BLUE)
        s.text(ox + 130, 282, d1, size=12)
        s.text(ox + 130, 300, d2, size=12, color=MUTED)
    s.text(450, 340, "ふだんは DC 結合で測る。AC 結合は、大きな直流に乗った小さな変化（リプルなど）を拡大して見たいときに使う", size=12)
    save(s, "dt21_osc_coupling.svg")


# ---------- osc04 トリガ ----------
def osc04():
    s = SVG(880, 380, "トリガの考え方")
    s.text(440, 26, "トリガ：波形が「レベル」を決めた向き（スロープ）で横切った点をそろえて表示する", size=15, weight="bold")
    x0, y0, dx, dy = screen(s, 40, 50, 460, 280)
    g = y0 + 6 * dy
    pts = [(x0 + i * 460 / 300, g - 2 * dy - 1.8 * dy * math.sin(i / 300 * 2 * math.pi * 2.2)) for i in range(301)]
    s.poly(pts, color=CH1C, w=2.5)
    lv = g - 2 * dy - 0.9 * dy
    s.line(x0, lv, x0 + 460, lv, color=ORANGE, w=1.5, dash="6 4")
    s.text(x0 + 456, lv - 8, "トリガレベル", size=11, anchor="end", color=ORANGE, weight="bold")
    # 立上りで交差する点
    for i in range(300):
        a, b = pts[i][1], pts[i + 1][1]
        if a > lv >= b:
            s.circle(pts[i][0], lv, 6, fill="none", stroke=RED, sw=2.5)
    marker(s, x0, g, "1", CH1C)
    s.box(530, 50, 330, 95, ["ソース：どの CH の波形で合わせるか（CH1 など）", "レベル：波形の最上位と最下位の間に置く",
                             "スロープ：立上り（↑）か立下り（↓）か"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(530, 160, 330, 80, ["○ の点（レベルを立上りで横切る点）が", "毎回同じ位置にそろうので、", "波形が止まって見える"], fill=LBLUE, stroke=BLUE, size=12)
    s.box(530, 255, 330, 75, ["波形が流れて止まらないとき：", "レベルが波形の外にある → 中に戻す", "モードはふだん AUTO（オート）か NORMAL"],
          fill="#fee2e2", stroke=RED, size=12)
    save(s, "dt22_osc_trigger.svg")


# ---------- osc05 プローブ接続 ----------
def probe(s, x, ytip, label, color):
    s.rect(x - 8, 92, 16, 36, fill="#e5e7eb", stroke=INK, sw=1.5, rx=4)
    s.line(x, 128, x, ytip, color=color, w=2.5)
    s.dot(x, ytip, 4, color)
    s.text(x, 84, label, size=12, weight="bold", color=color)


def gclip(s, x0, ylead, xt, yt, label, color):
    """プローブ本体の横から出る GND クリップ線"""
    s.poly([(x0 + 8, ylead), (x0 + 22, ylead), (xt, yt)], color=color, w=2)
    s.dot(xt, yt, 4, color)
    s.text(x0 + 26, ylead - 8, label, size=10, anchor="start", color=color)


def osc05():
    s = SVG(900, 400, "プローブのつなぎ方")
    s.text(450, 26, "プローブのつなぎ方：GND クリップは必ず回路の GND（同じ 1 点）へ", size=16, weight="bold")
    for k, ok in enumerate((True, False)):
        ox = 40 + k * 440
        col = GREEN if ok else RED
        s.rect(ox, 46, 400, 290, fill=LGREEN if ok else "#fee2e2", stroke=col, sw=2, rx=10)
        s.text(ox + 200, 64, "○ 正しい" if ok else "× だめ（ショートする）", size=15, weight="bold", color=col)
        bx = ox + 70
        top, bot, rx = 160, 300, ox + 330
        s.line(bx, top, rx, top); s.line(bx, bot, rx, bot)
        s.text(bx - 6, top, "＋5V", size=12, anchor="end", color=RED, weight="bold")
        s.text(bx - 6, bot, "GND", size=12, anchor="end", weight="bold")
        s.resistor(rx, 195, length=46, label="R1"); s.line(rx, top, rx, 172); s.line(rx, 218, rx, 242)
        s.dot(rx, 230)
        s.resistor(rx, 265, length=46, label="R2"); s.line(rx, 288, rx, bot)
        # CH1：先端 +5V、GND クリップ → GND
        probe(s, bx + 60, top, "CH1", "#a16207")
        gclip(s, bx + 60, 110, bx + 90, bot, "GND", INK)
        # CH2
        if ok:
            probe(s, bx + 170, 230, "CH2", "#0369a1")
            s.line(bx + 170, 230, rx, 230, color="#0369a1", w=2.5)
            gclip(s, bx + 170, 110, bx + 200, bot, "GND", INK)
            s.text(ox + 200, 324, "CH2 の先端を R1・R2 の間、GND は両方とも GND へ", size=11, color=GREEN, weight="bold")
        else:
            probe(s, bx + 170, top, "CH2", "#0369a1")
            gclip(s, bx + 170, 110, rx, 230, "GND（×）", RED)
            s.text(ox + 200, 324, "CH2 の GND を R1・R2 の間へ → R2 がショート", size=11, color=RED, weight="bold")
    s.text(450, 362, "2 本のプローブの GND はオシロの中でつながっている（多くは電源コードのアースとも）", size=12)
    s.text(450, 382, "GND クリップを GND 以外の点に当てると、その点と GND の間がショートして回路を壊すことがある", size=12, color=RED)
    save(s, "dt23_osc_probe.svg")


# ---------- tr01 コレクタ損失 ----------
def tr01():
    s = SVG(880, 430, "2SC1815 の使える範囲")
    s.text(440, 26, "2SC1815 の最大定格から決まる「使ってよい範囲」（Ta ＝ 25℃）", size=16, weight="bold")
    x0, y0, w, h = 90, 380, 460, 320
    X = lambda v: x0 + w * v / 60
    Y = lambda i: y0 - h * i / 180
    s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.5, marker="ahK"); s.line(x0, y0, x0, y0 - h - 10, color=MUTED, w=1.5, marker="ahK")
    for v in range(0, 61, 10):
        s.text(X(v), y0 + 16, str(v), size=11, color=MUTED)
    for i in range(0, 181, 30):
        s.text(x0 - 8, Y(i), str(i), size=11, anchor="end", color=MUTED)
    s.text(x0 + w + 6, y0 + 32, "VCE [V]", size=12, anchor="end", color=MUTED)
    s.text(x0 + 6, y0 - h - 12, "IC [mA]", size=12, anchor="start", color=MUTED)
    # 領域
    pts = [(X(0), Y(150))]
    v = 400 / 150
    pts.append((X(v), Y(150)))
    vv = v
    while vv < 50:
        vv += 0.25
        pts.append((X(vv), Y(400 / vv)))
    pts += [(X(50), Y(400 / 50)), (X(50), Y(0)), (X(0), Y(0))]
    s.poly(pts, close=True, fill=LGREEN, color=GREEN, w=1)
    s.line(X(0), Y(150), X(v), Y(150), color=RED, w=3)
    s.poly([(X(x), Y(400 / x)) for x in [v + i * 0.25 for i in range(int((50 - v) / 0.25))]], color=ORANGE, w=3)
    s.line(X(50), Y(8), X(50), Y(0), color=BLUE, w=3)
    s.text(X(1.5), Y(150) - 12, "IC ≦ 150 mA", size=12, anchor="start", color=RED, weight="bold")
    s.text(X(22), Y(62), "PC ＝ IC × VCE ≦ 400 mW", size=12, anchor="start", color=ORANGE, weight="bold")
    s.text(X(49), Y(30), "VCE ≦ 50 V", size=12, anchor="end", color=BLUE, weight="bold")
    s.text(X(10), Y(15), "この範囲で使う", size=13, anchor="start", color=GREEN, weight="bold")
    for vce, ic, lab in ((5, 80, "5 V・80 mA（400 mW）"), (10, 40, "10 V・40 mA（400 mW）")):
        s.dot(X(vce), Y(ic), 5, ORANGE)
        s.text(X(vce) + 8, Y(ic) - 8, lab, size=11, anchor="start", color=ORANGE)
    s.box(590, 70, 270, 120, ["コレクタ損失 PC", "＝ トランジスタで熱になる電力", "PC ＝ IC × VCE", "（V × mA ＝ mW）"], fill=LYEL, stroke=ORANGE, size=13)
    s.box(590, 205, 270, 150, ["スイッチ ON（飽和）なら", "VCE ≒ 0.1 V と小さいので", "IC ＝ 100 mA でも", "PC ＝ 100 × 0.1 ＝ 10 mW", "→ ほとんど熱くならない"],
          fill=LBLUE, stroke=BLUE, size=13)
    save(s, "dt24_2sc1815_safe_area.svg")


# ---------- tr02 VBE の温度変化 ----------
def tr02():
    s = SVG(880, 400, "VBE の温度による変化")
    s.text(440, 26, "IB－VBE 特性と温度：温度が上がると、同じ IB を流す VBE が小さくなる", size=16, weight="bold")
    x0, y0, w, h = 90, 350, 440, 280
    X = lambda v: x0 + w * (v - 0.3) / 0.7
    s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.5, marker="ahK"); s.line(x0, y0, x0, y0 - h - 10, color=MUTED, w=1.5, marker="ahK")
    for v in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
        s.text(X(v), y0 + 16, f"{v:.1f}", size=11, color=MUTED)
    s.text(x0 + w + 6, y0 + 32, "VBE [V]", size=12, anchor="end", color=MUTED)
    s.text(x0 + 6, y0 - h - 12, "IB（対数目盛り）", size=12, anchor="start", color=MUTED)
    for t, v0, col in ((100, 0.42, RED), (25, 0.55, INK), (-25, 0.63, BLUE)):
        pts = [(X(v0 + 0.12 * k / 40), y0 - h * (k / 40) ** 1.0) for k in range(41)]
        s.poly(pts, color=col, w=3)
        s.text(X(v0 + 0.12) + 4, y0 - h + 12, f"{t}℃".replace("-", "−"), size=12, anchor="start", color=col, weight="bold")
    yl = y0 - h * 0.5
    s.line(x0, yl, x0 + w, yl, color=ORANGE, w=1.5, dash="5 4")
    s.text(x0 + w, yl - 8, "同じ IB", size=11, anchor="end", color=ORANGE, weight="bold")
    s.box(570, 70, 290, 120, ["温度が 1℃ 上がるごとに", "VBE は約 2 mV 小さくなる", "（25℃ → 100℃ で", "約 0.15 V 下がる）"], fill=LYEL, stroke=ORANGE, size=13)
    s.box(570, 205, 290, 120, ["この性質を使うと", "トランジスタやダイオードを", "温度センサとして使える", "（IC 温度センサの原理）"], fill=LBLUE, stroke=BLUE, size=13)
    save(s, "dt25_vbe_temperature.svg")


if __name__ == "__main__":
    for f in (osc01, osc02, osc03, osc04, osc05, tr01, tr02):
        f()
    print("ok")
