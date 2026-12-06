import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


# ---------------- fig01 electron vs current ----------------
def fig01():
    s = SVG(760, 305, "電子の流れと電流の向き")
    s.text(380, 30, "電子の流れ と「電気（電流）の流れ」は逆向き", size=19, weight="bold")
    # conductor
    s.rect(80, 95, 600, 80, fill=LGREEN, stroke=GREEN, sw=2, rx=40)
    s.text(380, 75, "導体（銅線など）", size=14, color=GREEN)
    # electrons
    for i, x in enumerate(range(130, 660, 75)):
        s.circle(x, 135, 13, fill=INK, stroke=INK)
        s.text(x, 135, "−", size=16, color="#fff", weight="bold")
    s.line(620, 205, 140, 205, color=MUTED, w=6, marker="ahK")
    s.text(380, 228, "電子（−）の流れ：右 → 左", size=15, color=MUTED, weight="bold")
    s.line(140, 255, 620, 255, color=RED, w=6, marker="ahR")
    s.text(380, 282, "電気（電流 I）の流れ：左 → 右　← 回路計算ではこちらだけ考える", size=15, color=RED, weight="bold")
    s.text(55, 135, "＋側", size=15, color=RED, weight="bold")
    s.text(712, 135, "−側", size=15, color=BLUE, weight="bold")
    save(s, "fig01_electron_vs_current.svg")


# ---------------- fig02 materials ----------------
def fig02():
    s = SVG(820, 330, "導体・半導体・絶縁体")
    s.text(410, 30, "導電率（電気の流れやすさ）で物質を3つに分ける", size=19, weight="bold")
    # gradient bar
    s.add('<defs><linearGradient id="g1" x1="0" x2="1"><stop offset="0" stop-color="#f59e0b"/><stop offset="0.5" stop-color="#a3e635"/><stop offset="1" stop-color="#94a3b8"/></linearGradient></defs>')
    s.rect(60, 60, 700, 34, fill="url(#g1)", stroke="none", rx=17)
    s.text(70, 112, "流れやすい（導電率 高）", size=13, anchor="start", color=ORANGE, weight="bold")
    s.text(750, 112, "流れにくい（導電率 低）", size=13, anchor="end", color=MUTED, weight="bold")
    cols = [
        (60, "導体", ["銀・銅・アルミ・鉄", "用途：電線の芯線", "抵抗 ≒ 0Ω"], LORANGE, ORANGE),
        (300, "半導体", ["シリコン など", "外から力（電圧・光・熱）", "を加えると流れる", "用途：ダイオード・トランジスタ"], LGREEN, GREEN),
        (540, "絶縁体", ["ガラス・紙・ビニル", "ポリエチレン・テフロン", "用途：電線の被覆", "抵抗 ≒ ∞Ω"], LGRAY, MUTED),
    ]
    for x, name, lines, fill, st in cols:
        s.rect(x, 130, 220, 180, fill=fill, stroke=st, sw=2, rx=12)
        s.text(x + 110, 158, name, size=20, weight="bold", color=st)
        for i, l in enumerate(lines):
            s.text(x + 110, 196 + i * 26, l, size=14)
    save(s, "fig02_materials.svg")


# ---------------- fig03 water analogy ----------------
def fig03():
    s = SVG(860, 380, "電圧・電流・抵抗の水路モデル")
    s.text(430, 30, "電圧・電流・抵抗 ＝ 水路にたとえると…", size=19, weight="bold")
    # water loop (left)
    s.rect(50, 70, 340, 230, fill="none", stroke="#60a5fa", sw=18, rx=30)
    s.circle(50, 185, 34, fill=LYEL, stroke=ORANGE, sw=2.5)
    s.text(50, 185, "ポンプ", size=13, weight="bold")
    # narrow pipe at right side
    s.rect(375, 140, 30, 90, fill="#fff", stroke="none")
    s.rect(383, 140, 14, 90, fill="#93c5fd", stroke=INK, sw=1.5)
    s.text(470, 185, "細い管", size=14, weight="bold", anchor="start")
    for x in (150, 250):
        s.line(x - 30, 70, x + 30, 70, color="#1d4ed8", w=3, marker="ahB")
        s.line(x + 30, 300, x - 30, 300, color="#1d4ed8", w=3, marker="ahB")
    s.text(220, 340, "水を押し出す力（水圧）・流れる水の量・管の細さ", size=14, color=MUTED)
    # mapping table right
    rows = [("ポンプの水圧", "電圧 V", "[V] ボルト", "電気を流す“力”", RED, LRED),
            ("流れる水の量", "電流 I", "[A] アンペア", "流れた電気の“量”", BLUE, LBLUE),
            ("管の細さ", "抵抗 R", "[Ω] オーム", "電気の“流れにくさ”", GREEN, LGREEN)]
    for i, (w, e, u, m, c, f) in enumerate(rows):
        y = 70 + i * 92
        s.rect(540, y, 290, 78, fill=f, stroke=c, sw=1.8, rx=10)
        s.text(555, y + 20, w, size=13, anchor="start", color=MUTED)
        s.text(555, y + 47, e, size=20, anchor="start", weight="bold", color=c)
        s.text(660, y + 47, u, size=14, anchor="start")
        s.text(555, y + 68, m, size=12, anchor="start", color=MUTED)
        s.line(520, y + 39, 535, y + 39, color=c, w=2)
    s.line(405, 185, 520, 255, color=GREEN, w=1.5, dash="4 4")
    s.line(85, 185, 520, 109, color=RED, w=1.5, dash="4 4")
    s.line(285, 70, 520, 172, color=BLUE, w=1.5, dash="4 4")
    save(s, "fig03_water_analogy.svg")


# ---------------- fig04 ohm triangle ----------------
def fig04():
    s = SVG(780, 330, "オームの法則の三角形")
    s.text(390, 30, "オームの法則 V = I × R ／ 求めたい文字を指で隠す", size=19, weight="bold")
    cx, top, base, half = 180, 60, 290, 140
    s.poly([(cx, top), (cx - half, base), (cx + half, base)], close=True, fill=LYEL, color=ORANGE, w=3)
    s.line(cx - 79, 190, cx + 79, 190, color=ORANGE, w=3)
    s.line(cx, 190, cx, base, color=ORANGE, w=3)
    s.text(cx, 145, "V", size=42, weight="bold", color=RED)
    s.text(cx - 50, 245, "I", size=42, weight="bold", color=BLUE)
    s.text(cx + 50, 245, "R", size=42, weight="bold", color=GREEN)
    s.text(cx, 305, "上下は「÷」、左右は「×」", size=14, color=MUTED)
    items = [("V を求める", "V = I × R", "電流 × 抵抗", RED, LRED),
             ("I を求める", "I = V ÷ R", "電圧 ÷ 抵抗", BLUE, LBLUE),
             ("R を求める", "R = V ÷ I", "電圧 ÷ 電流", GREEN, LGREEN)]
    for i, (a, b, c, col, f) in enumerate(items):
        y = 62 + i * 85
        s.rect(390, y, 360, 72, fill=f, stroke=col, sw=1.8, rx=10)
        s.text(408, y + 22, a, size=14, anchor="start", color=MUTED)
        s.text(408, y + 50, b, size=24, anchor="start", weight="bold", color=col)
        s.text(735, y + 50, c, size=14, anchor="end")
    save(s, "fig04_ohm_triangle.svg")


# ---------------- fig05 symbols ----------------
def fig05():
    s = SVG(860, 430, "回路図記号一覧")
    s.text(430, 30, "この教材で使う回路図記号（JIS C 0617 系）", size=19, weight="bold")
    cells = []
    W, H = 200, 175
    def cell(i, name, sub):
        col, row = i % 4, i // 4
        x, y = 30 + col * W, 55 + row * H
        s.rect(x, y, W - 15, H - 15, fill=LGRAY, stroke="#d1d5db", sw=1.2, rx=10)
        s.text(x + (W - 15) / 2, y + H - 52, name, size=15, weight="bold")
        s.text(x + (W - 15) / 2, y + H - 30, sub, size=11 if len(sub) > 15 else 12, color=MUTED)
        return x + (W - 15) / 2, y + 55
    x, y = cell(0, "直流電圧源（電池）", "長い線が＋、短い線が−")
    s.line(x - 50, y, x - 8, y); s.line(x + 8, y, x + 50, y)
    s.line(x - 8, y - 22, x - 8, y + 22, w=3); s.line(x + 8, y - 11, x + 8, y + 11, w=6)
    s.text(x - 18, y - 30, "+", size=16, color=RED, weight="bold"); s.text(x + 18, y - 30, "−", size=16, color=BLUE, weight="bold")
    x, y = cell(1, "抵抗（新JIS）", "長方形の箱")
    s.line(x - 60, y, x - 32, y); s.line(x + 32, y, x + 60, y); s.resistor(x, y, vertical=False, length=64)
    x, y = cell(2, "抵抗（旧JIS）", "ギザギザ記号も現場で見かける")
    pts = [(x - 60, y), (x - 36, y)]
    for k in range(6):
        pts.append((x - 30 + k * 12, y - 12 if k % 2 == 0 else y + 12))
    pts += [(x + 36, y), (x + 60, y)]
    s.poly(pts)
    x, y = cell(3, "電線（導線）", "抵抗0Ωとみなす")
    s.line(x - 60, y, x + 60, y); s.dot(x, y)
    x, y = cell(4, "グランド（GND）", "0V の基準点")
    s.line(x, y - 25, x, y + 5); s.gnd(x, y + 5)
    x, y = cell(5, "電圧計 / 電流計", "Vは並列、Aは直列につなぐ")
    s.meter(x - 35, y, "V", color=RED); s.meter(x + 35, y, "A", color=BLUE)
    x, y = cell(6, "交流電圧源", "○の中に〜")
    s.line(x - 60, y, x - 22, y); s.line(x + 22, y, x + 60, y); s.ac_source(x, y)
    x, y = cell(7, "コンデンサ C ／ コイル L", "単位 F（ファラド）／ H（ヘンリー）")
    s.line(x - 75, y, x - 50, y); s.line(x - 36, y, x - 12, y); s.capacitor(x - 43, y, vertical=False, gap=7, plate=18)
    s.line(x + 5, y, x + 18, y); s.inductor(x + 42, y, n=3, r=8); s.line(x + 66, y, x + 78, y)
    save(s, "fig05_symbols.svg")


# ---------------- generic simple loop ----------------
def simple_loop(s, x1, y1, x2, y2, vlabel, rlabel, rvalue, ilabel=None, vtext=None):
    """battery on left side, resistor on right side"""
    by = (y1 + y2) / 2
    s.poly([(x1, by - 6), (x1, y1), (x2, y1), (x2, by - 35)])
    s.poly([(x2, by + 35), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by)
    s.resistor(x2, by, label=rlabel, value=rvalue)
    s.varrow(x1 + 34, by + 40, by - 40, vlabel, color=RED)
    if ilabel:
        s.line(x1 + 60, y1 - 14, x1 + 140, y1 - 14, color=BLUE, w=2.5, marker="ahB")
        s.text(x1 + 150, y1 - 14, ilabel, size=15, anchor="start", color=BLUE, weight="bold")


def fig06():
    s = SVG(780, 330, "豆電球回路の回路図")
    s.text(390, 28, "豆電球回路を回路図にすると（電球 ＝ 抵抗とみなす）", size=18, weight="bold")
    simple_loop(s, 110, 80, 400, 290, "V = 1.5 V", "R", "100 Ω", "I = 0.015 A (=15 mA)")
    s.box(460, 75, 290, 60, ["乾電池 → 直流電圧源", "（電気を押し出すポンプ）"], fill=LRED, stroke=RED)
    s.box(460, 150, 290, 60, ["電球のフィラメント → 抵抗R", "（流れを絞る部分）"], fill=LGREEN, stroke=GREEN)
    s.box(460, 225, 290, 60, ["電線の抵抗は 0Ω として", "計算するのが基本"], fill=LGRAY, stroke=MUTED)
    save(s, "fig06_basic_circuit.svg")


# ---------------- fig07 color code ----------------
def fig07():
    s = SVG(860, 340, "抵抗のカラーコードの読み方")
    s.text(430, 28, "カラーコード（4本帯）の読み方：例 赤・黒・橙・金", size=19, weight="bold")
    s.line(90, 110, 240, 110, w=4); s.line(620, 110, 770, 110, w=4)
    s.rect(240, 70, 380, 80, fill="#e8d3a8", stroke="#a16207", sw=2.5, rx=36)
    bands = [(285, "#dc2626", "赤", "第1色帯", "1桁目", "2"), (365, "#111827", "黒", "第2色帯", "2桁目", "0"),
             (445, "#f97316", "橙", "第3色帯", "乗数", "×10³"), (565, "#d4a017", "金", "第4色帯", "許容差", "±5%")]
    for x, c, n, role, role2, v in bands:
        s.rect(x - 13, 70, 26, 80, fill=c, stroke="none")
        s.line(x, 158, x, 182, color=MUTED, w=1.5)
        s.text(x, 196, n, size=16, weight="bold")
        s.text(x, 216, role, size=12, color=MUTED)
        s.text(x, 232, role2, size=12, color=MUTED)
        s.text(x, 258, v, size=20, weight="bold", color=BLUE)
    s.box(120, 282, 620, 44, "2 0 × 10³ = 20 × 1000 = 20,000 Ω = 20 kΩ（±5%）", fill=LYEL, stroke=ORANGE, size=18, weight="bold")
    s.text(700, 216, "許容差の帯は", size=12, color="#92400e", anchor="start")
    s.text(700, 232, "少し離れている", size=12, color="#92400e", anchor="start")
    save(s, "fig07_color_code.svg")


# ---------------- fig08 prefix ladder ----------------
def fig08():
    s = SVG(860, 390, "接頭語のものさし")
    s.text(430, 28, "接頭語のものさし：1段ごとに 1000倍（10³）", size=19, weight="bold")
    pre = [("p", "ピコ", "10⁻¹²"), ("n", "ナノ", "10⁻⁹"), ("μ", "マイクロ", "10⁻⁶"), ("m", "ミリ", "10⁻³"),
           ("（なし）", "基本単位", "10⁰ = 1"), ("k", "キロ", "10³"), ("M", "メガ", "10⁶"), ("G", "ギガ", "10⁹"), ("T", "テラ", "10¹²")]
    x0, dx, y = 60, 92, 150
    s.line(40, y, 820, y, w=3)
    for i, (sym, name, e) in enumerate(pre):
        x = x0 + i * dx
        base = (sym == "（なし）")
        s.circle(x, y, 9, fill=ORANGE if base else "#fff", stroke=ORANGE if base else INK, sw=2.5)
        s.text(x, y - 55, sym, size=24 if not base else 14, weight="bold", color=ORANGE if base else INK)
        s.text(x, y - 28, name, size=13, color=MUTED)
        s.text(x, y + 30, e, size=14, weight="bold", color=BLUE)
    s.path(f"M{x0+4*dx+10},{y+60} C{x0+4*dx+40},{y+90} {x0+5*dx-40},{y+90} {x0+5*dx-10},{y+60}", color=RED, w=2, marker="ahR")
    s.text(x0 + 4.5 * dx, y + 100, "÷1000", size=13, color=RED, weight="bold")
    s.path(f"M{x0+4*dx-10},{y+60} C{x0+4*dx-40},{y+90} {x0+3*dx+40},{y+90} {x0+3*dx+10},{y+60}", color=GREEN, w=2, marker="ahG")
    s.text(x0 + 3.5 * dx, y + 100, "×1000", size=13, color=GREEN, weight="bold")
    s.box(40, 280, 380, 90, ["大きい接頭語へ（右へ）：数字は ÷1000", "5000 Ω = 5 kΩ", "6600 V = 6.6 kV"], fill=LRED, stroke=RED, size=14)
    s.box(440, 280, 380, 90, ["小さい接頭語へ（左へ）：数字は ×1000", "0.002 A = 2 mA", "0.000068 A = 68 μA"], fill=LGREEN, stroke=GREEN, size=14)
    save(s, "fig08_prefix_ladder.svg")


# ---------------- fig09 meter connection ----------------
def fig09():
    s = SVG(860, 360, "電圧計は並列、電流計は直列")
    s.text(430, 28, "テスターのつなぎ方：電圧は「並列」、電流は「直列」", size=19, weight="bold")
    # left: voltmeter parallel across R
    s.text(210, 62, "① 電圧の測定（並列）", size=16, weight="bold", color=RED)
    x1, y1, x2, y2 = 70, 95, 300, 285
    by = 190
    s.poly([(x1, by - 6), (x1, y1), (x2, y1), (x2, by - 35)])
    s.poly([(x2, by + 35), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by); s.resistor(x2, by, label="R", lside="left")
    s.poly([(x2, y1 + 30), (x2 + 70, y1 + 30), (x2 + 70, by - 18)], color=RED)
    s.poly([(x2, y2 - 30), (x2 + 70, y2 - 30), (x2 + 70, by + 18)], color=RED)
    s.dot(x2, y1 + 30, color=RED); s.dot(x2, y2 - 30, color=RED)
    s.meter(x2 + 70, by, "V", color=RED)
    s.text(210, 320, "測りたい部品の“両端”に当てる", size=13, color=MUTED)
    s.text(210, 340, "黒リード＝基準（低い側）、赤リード＝測定点", size=13, color=MUTED)
    # right: ammeter series
    s.text(640, 62, "② 電流の測定（直列）", size=16, weight="bold", color=BLUE)
    x1, x2 = 500, 760
    s.poly([(x1, by - 6), (x1, y1), (600, y1)])
    s.meter(618, y1, "A", color=BLUE)
    s.poly([(636, y1), (x2, y1), (x2, by - 35)])
    s.poly([(x2, by + 35), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by); s.resistor(x2, by, label="R", lside="left")
    s.line(560, y1 - 20, 590, y1 - 20, color=BLUE, w=2, marker="ahB")
    s.text(640, 320, "回路を一度切って、間にテスターを入れる", size=13, color=MUTED)
    s.text(640, 340, "＋（赤）から流れ込むと＋表示、逆なら−表示", size=13, color=MUTED)
    save(s, "fig09_meter_connection.svg")


# ---------------- fig10 breadboard ----------------
def fig10():
    s = SVG(860, 380, "ブレッドボードの内部接続")
    s.text(430, 26, "ブレッドボード：内部でつながっている穴（色付き線）", size=19, weight="bold")
    s.rect(40, 50, 780, 300, fill="#fafaf9", stroke="#d6d3d1", sw=2, rx=12)
    # power rails
    for y, c, lab in ((80, RED, "電源（＋）ライン：横一列がつながる"), (320, BLUE, "GND（−）ライン：横一列がつながる")):
        for k in range(30):
            s.rect(80 + k * 24, y - 5, 10, 10, fill="#e7e5e4", stroke="#a8a29e", sw=1)
        s.line(75, y + 14 if y < 200 else y - 14, 795, y + 14 if y < 200 else y - 14, color=c, w=4)
        s.text(430, y - 18 if y < 200 else y + 22, lab, size=14, color=c, weight="bold")
    # terminal strips
    for blk, y0 in ((0, 125), (1, 215)):
        for col in range(22):
            x = 85 + col * 24
            for r in range(5):
                s.rect(x - 5, y0 + r * 15, 10, 10, fill="#e7e5e4", stroke="#a8a29e", sw=1)
            if col % 1 == 0:
                s.line(x, y0 - 2, x, y0 + 4 * 15 + 12, color=ORANGE, w=2.5)
    s.rect(70, 200, 540, 10, fill="#d6d3d1", stroke="none")
    s.box(625, 118, 185, 66, ["縦5穴がひとまとまり", "（実験回路用）", "横どうしは別"], fill=LORANGE, stroke=ORANGE, size=13)
    s.box(625, 192, 185, 36, "← 中央の溝で上下は分離", fill=LGRAY, stroke=MUTED, size=12)
    s.box(625, 238, 185, 66, ["ICは溝をまたいで", "挿すと各ピンが", "別々の列になる"], fill=LGRAY, stroke=MUTED, size=12)
    save(s, "fig10_breadboard.svg")


# ---------------- fig11 voltage reference ----------------
def fig11():
    s = SVG(860, 390, "電圧の基準")
    s.text(430, 26, "電圧は「基準（0 V）からの高さ」で表す", size=19, weight="bold")
    # mountain analogy
    s.line(40, 210, 420, 210, color=TEAL, w=2.5)
    s.text(395, 225, "海抜0m（基準）", size=12, color=TEAL, anchor="end")
    s.poly([(70, 210), (150, 90), (230, 210)], close=True, fill="#bfdbfe", color=BLUE, w=2)
    s.text(150, 120, "富士山", size=13, weight="bold")
    s.line(255, 210, 255, 92, color=RED, w=2, marker="ahR"); s.text(262, 140, "+3776 m", size=14, anchor="start", color=RED, weight="bold")
    s.poly([(290, 210), (350, 310), (410, 210)], close=True, fill="#e0f2fe", color=TEAL, w=2)
    s.text(350, 245, "日本海溝", size=12, weight="bold")
    s.line(275, 210, 275, 305, color=BLUE, w=2, marker="ahB"); s.text(268, 290, "−8020 m", size=14, anchor="end", color=BLUE, weight="bold")
    # circuit
    x1, y1, x2, y2 = 520, 80, 760, 290
    by = 185
    s.poly([(x1, by - 6), (x1, y1), (x2, y1), (x2, by - 35)])
    s.poly([(x2, by + 35), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by); s.resistor(x2, by, label="R", lside="left")
    s.varrow(x1 + 34, by + 40, by - 40, "10 V", color=RED)
    s.box(560, 50, 160, 26, "ここは基準から +10 V", fill=LRED, stroke=RED, size=12)
    s.line(640, y2, 640, y2 + 18); s.dot(640, y2); s.gnd(640, y2 + 18)
    s.box(670, 300, 170, 30, "ここを基準 0 V とする", fill=LBLUE, stroke=BLUE, size=12)
    s.text(640, 365, "テスターの黒リードを当てた所が基準（GND）", size=13, color=MUTED)
    save(s, "fig11_voltage_reference.svg")


if __name__ == "__main__":
    for f in (fig01, fig02, fig03, fig04, fig05, fig06, fig07, fig08, fig09, fig10, fig11):
        f()
    print("ok")
