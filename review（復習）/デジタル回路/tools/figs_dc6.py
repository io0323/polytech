"""デジタル回路：出力の H・L・開放の図、論理代数の年表、論理式の読み方、バッファ回路、汎用論理ゲート（XNOR ほか）、CMOS の記号の図を生成する。
使い方: python3 tools/figs_dc6.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, LYEL
from figs_dc import save, gate


def sw(s, x, y1, y2, closed, color=INK):
    """縦向きのスイッチ（y1 が上の端子、y2 が下の端子）。"""
    s.circle(x, y1, 4, fill="white", stroke=color)
    s.circle(x, y2, 4, fill="white", stroke=color)
    if closed:
        s.line(x, y1 + 4, x, y2 - 4, color=color, w=3)
    else:
        s.line(x, y2 - 4, x + 22, y1 + 8, color=color, w=3)


def vcc(s, x, y, label="＋5 V"):
    s.line(x - 14, y, x + 14, y, w=3)
    s.text(x, y - 8, label, size=12, weight="bold")


def panel(s, x, y, title, upper, up_closed, lo_closed, state, scol, pull=False, note=""):
    s.rect(x, y, 220, 330, fill="#f8fafc", stroke="#cbd5e1", rx=10)
    s.text(x + 110, y + 24, title, size=13, weight="bold")
    cx, oy = x + 80, y + 175          # 出力の節点
    if upper:
        vcc(s, cx, y + 60)
        s.line(cx, y + 60, cx, y + 95)
        sw(s, cx, y + 95, y + 145, up_closed, BLUE if up_closed else INK)
        s.line(cx, y + 145, cx, oy)
        s.text(cx - 14, y + 124, "上", size=11, anchor="end", color=MUTED)
    elif pull:
        vcc(s, cx, y + 60)
        s.line(cx, y + 60, cx, y + 62)
        s.resistor(cx, y + 97, length=70, label="R", lside="left")
        s.line(cx, y + 132, cx, oy)
    else:
        s.text(cx, y + 110, "（上のスイッチなし）", size=11, color=MUTED)
    s.line(cx, oy, cx, oy + 30)
    sw(s, cx, oy + 30, oy + 80, lo_closed, RED if lo_closed else INK)
    s.line(cx, oy + 80, cx, oy + 100)
    s.gnd(cx, oy + 100)
    s.text(cx - 14, oy + 58, "下", size=11, anchor="end", color=MUTED)
    s.circle(cx, oy, 4, fill=INK, stroke=INK)
    s.line(cx, oy, cx + 60, oy)
    s.circle(cx + 64, oy, 4, fill="white")
    s.text(cx + 64, oy - 12, "出力", size=11)
    s.text(x + 172, oy + 38, state, size=20, weight="bold", color=scol)
    if note:
        s.text(x + 110, y + 318, note, size=11, color=MUTED)


def dc59_output_states():
    s = SVG(1000, 810, "出力の H・L・開放")
    s.text(500, 28, "出力の中身をスイッチで考える（H・L・開放）", size=17, weight="bold")
    s.text(40, 66, "① ふつうの出力（74HC00 など）：上か下のどちらか一方が必ずつながる", size=14, weight="bold", anchor="start")
    panel(s, 40, 80, "出力 H", True, True, False, "H", BLUE, note="上だけ ON → 約 5 V")
    panel(s, 280, 80, "出力 L", True, False, True, "L", RED, note="下だけ ON → 約 0 V")
    s.box(520, 100, 440, 290, [
        "H と L のどちらかを「自分で」出す", "",
        "・H（High）：電源側とつながり、約 5 V", "・L（Low）：GND 側とつながり、約 0 V",
        "・1・0 と同じ意味（正論理：H ＝ 1、L ＝ 0）", "",
        "上と下が同時に ON になることはない", "（なったら電源がショートする）",
        "→ 出力どうしをつないではいけない"], fill="#eff6ff", stroke=BLUE, size=12)
    s.text(40, 436, "② オープンコレクタ出力（74LS06 など）：下のスイッチしかない", size=14, weight="bold", anchor="start")
    panel(s, 40, 410 + 40, "下 ON", False, False, True, "L", RED, note="GND につながる → 約 0 V")
    panel(s, 280, 410 + 40, "下 OFF", False, False, False, "開放", ORANGE, note="どこにもつながらない（浮く）")
    s.box(520, 470, 440, 270, [
        "自分では H を出せない（L か「開放」）", "",
        "・開放：電圧が決まらない状態", "　（テスターでは 0 V に見えることも）",
        "・プルアップ抵抗 R を＋電源につなぐと、", "　開放のとき R を通して H になる",
        "・R の先の電源は 5 V でなくてよい", "　（74LS06 は最大 30 V まで）→ リレー駆動",
        "・出力どうしをつないでも壊れない", "　（どれか 1 つが L なら L ＝ ワイヤード AND）"], fill="#fff7ed", stroke=ORANGE, size=12)
    save(s, "dc59_output_states.svg")


def dc60_pullup():
    s = SVG(1000, 400, "プルアップ抵抗をつけたオープンコレクタ")
    s.text(500, 28, "プルアップ抵抗をつけると「開放」が H になる", size=17, weight="bold")
    panel(s, 40, 40, "下 ON（プルアップあり）", False, False, True, "L", RED, pull=True, note="R に電流が流れ、出力は約 0 V")
    panel(s, 280, 40, "下 OFF（プルアップあり）", False, False, False, "H", BLUE, pull=True, note="R を通して約 5 V に引き上げ")
    s.box(520, 60, 440, 290, [
        "プルアップ抵抗の役目", "",
        "・開放のときに出力を電源側へ「引き上げる」",
        "・L のときは R に電流 I ＝ V ÷ R が流れる", "　例：5 V、4.7 kΩ → 約 1.1 mA",
        "・R が小さいほど H への切り替わりが速いが、", "　L のときの電流と消費電力が増える",
        "・リレーの場合はコイルそのものが R の役", "　（ON のとき約 20 mA 流れる）",
        "・GND 側へ引く抵抗は「プルダウン」"], fill="#ecfdf5", stroke=GREEN, size=12)
    save(s, "dc60_pullup.svg")


def dc61_timeline():
    s = SVG(1000, 330, "論理代数からデジタル回路へ")
    s.text(500, 30, "論理代数からデジタル回路へ", size=18, weight="bold")
    y = 120
    s.line(60, y, 950, y, color=MUTED, w=3, marker="ah")
    items = [
        ("紀元前 4 世紀", "アリストテレス", ["三段論法", "（論理学の基礎）"], "#ede9fe", "#7c3aed"),
        ("1847 年・1854 年", "ジョージ・ブール", ["論理を 0 と 1 で", "表す代数（ブール代数）"], "#dbeafe", BLUE),
        ("1937 年", "クロード・シャノン", ["ブール代数を", "リレー回路に応用"], "#dcfce7", GREEN),
        ("現在", "コンピュータ", ["ブール代数で設計した", "論理回路で動く"], "#fef3c7", ORANGE),
    ]
    for i, (when, who, what, fill, col) in enumerate(items):
        cx = 150 + i * 230
        s.circle(cx, y, 9, fill=col, stroke=col)
        s.text(cx, y - 24, when, size=14, weight="bold", color=col)
        s.line(cx, y + 9, cx, y + 40, color=col, w=2)
        s.box(cx - 100, y + 40, 200, 140, [who, ""] + what, fill=fill, stroke=col, size=13)
    save(s, "dc61_timeline.svg")


def dc62_overline():
    s = SVG(1000, 420, "上線の範囲で意味が変わる")
    s.text(500, 30, "上線（NOT）の範囲で意味が変わる：A ＝ 1、B ＝ 0 のとき", size=17, weight="bold")
    cols = [
        ("A・B 全体に 1 本の上線（NAND）", ["① 線の下を先に計算", "A・B ＝ 1・0 ＝ 0", "② 最後に反転", "0 → 1"], "1", BLUE, "#eff6ff"),
        ("A と B に別々の上線", ["① それぞれ先に反転", "Ā ＝ 0、B̄ ＝ 1", "② そのあと AND", "0・1 ＝ 0"], "0", RED, "#fef2f2"),
        ("別々の上線を OR でつなぐ", ["① それぞれ先に反転", "Ā ＝ 0、B̄ ＝ 1", "② そのあと OR", "0 ＋ 1 ＝ 1"], "1", GREEN, "#ecfdf5"),
    ]
    for i, (title, lines, ans, col, fill) in enumerate(cols):
        x = 40 + i * 315
        s.rect(x, 55, 290, 340, fill=fill, stroke=col, rx=10)
        s.text(x + 145, 82, title, size=13, weight="bold", color=col)
        # 式（上線を線で描く）
        y = 140
        if i == 0:
            s.text(x + 145, y, "f ＝ A ・ B", size=24, weight="bold")
            s.line(x + 140, y - 26, x + 205, y - 26, w=2.5)
        else:
            op = "・" if i == 1 else "＋"
            s.text(x + 145, y, f"f ＝ A {op} B", size=24, weight="bold")
            s.line(x + 140, y - 26, x + 158, y - 26, w=2.5)
            s.line(x + 187, y - 26, x + 205, y - 26, w=2.5)
        for k, t in enumerate(lines):
            s.text(x + 145, 190 + k * 30, t, size=14, color=INK if k % 2 else MUTED)
        s.text(x + 145, 345, f"答え f ＝ {ans}", size=20, weight="bold", color=col)
    s.text(500, 412, "左と右は同じ答え（ド・モルガンの定理）。真ん中だけ違う ＝ 上線は「どこまでかかっているか」が大事", size=12, color=MUTED)
    save(s, "dc62_overline.svg")


def buf(s, x, y, k=1.0, bubble=False, en=False):
    """バッファ（三角形）。x,y は左端中央。出力端の x を返す。"""
    s.poly([(x, y - 22 * k), (x, y + 22 * k), (x + 40 * k, y)], close=True, fill="#fff", w=2.2)
    ox = x + 40 * k
    if bubble:
        s.circle(ox + 5 * k, y, 5 * k, fill="#fff", stroke=INK, sw=2.2)
        ox += 10 * k
    return ox


def dc63_buffer():
    s = SVG(1000, 640, "バッファ回路")
    s.text(500, 30, "バッファ回路：入力をそのまま出す（f ＝ A）", size=17, weight="bold")
    # ① 記号と真理値表
    s.rect(30, 50, 300, 270, fill="#f8fafc", stroke="#cbd5e1", rx=10)
    s.text(180, 76, "① バッファの記号（MIL）", size=13, weight="bold")
    s.line(70, 140, 110, 140, w=2); s.text(62, 140, "A", size=14, anchor="end", weight="bold")
    ox = buf(s, 110, 140, 1.2)
    s.line(ox, 140, ox + 40, 140, w=2); s.text(ox + 48, 140, "f", size=14, anchor="start", weight="bold", italic=True)
    s.text(180, 188, "丸（○）がない ＝ 反転しない", size=12, color=MUTED)
    for r, (a, f) in enumerate((("A", "f"), ("0", "0"), ("1", "1"))):
        yy = 222 + r * 28
        s.rect(130, yy - 14, 50, 28, fill="#e2e8f0" if r == 0 else "#fff", stroke="#94a3b8", sw=1)
        s.rect(180, yy - 14, 50, 28, fill="#e2e8f0" if r == 0 else "#fff", stroke="#94a3b8", sw=1)
        s.text(155, yy + 5, a, size=13, weight="bold" if r == 0 else "normal")
        s.text(205, yy + 5, f, size=13, weight="bold" if r == 0 else "normal", color=BLUE if r else INK)
    # ② NOT との比較
    s.rect(350, 50, 300, 270, fill="#f8fafc", stroke="#cbd5e1", rx=10)
    s.text(500, 76, "② NOT（インバータ）との違い", size=13, weight="bold")
    for i, (bub, lab, tt) in enumerate(((False, "バッファ", "0 → 0、1 → 1"), (True, "NOT", "0 → 1、1 → 0"))):
        y = 130 + i * 90
        s.line(390, y, 420, y, w=2)
        ox = buf(s, 420, y, 1.0, bubble=bub)
        s.line(ox, y, ox + 30, y, w=2)
        s.text(560, y - 8, lab, size=13, weight="bold", anchor="start", color=BLUE if not bub else RED)
        s.text(560, y + 12, tt, size=12, anchor="start")
    s.text(500, 300, "記号の違いは出力の丸だけ", size=12, color=MUTED)
    # ③ NOT 2 個 ＝ バッファ
    s.rect(670, 50, 300, 270, fill="#f8fafc", stroke="#cbd5e1", rx=10)
    s.text(820, 76, "③ NOT を 2 つ重ねるとバッファ", size=13, weight="bold")
    s.line(690, 150, 710, 150, w=2); s.text(686, 150, "A", size=13, anchor="end", weight="bold")
    ox = buf(s, 710, 150, 0.9, bubble=True)
    s.line(ox, 150, ox + 30, 150, w=2)
    s.text(ox + 15, 136, "Ā", size=13, weight="bold", color=RED)
    ox2 = buf(s, ox + 30, 150, 0.9, bubble=True)
    s.line(ox2, 150, ox2 + 24, 150, w=2); s.text(ox2 + 28, 150, "f", size=13, anchor="start", weight="bold", italic=True)
    s.text(820, 220, "f ＝ （A の否定）の否定 ＝ A", size=13)
    s.text(820, 248, "（復元の法則）", size=12, color=MUTED)
    s.text(820, 290, "74HC04 の 2 回路で代用できる", size=12, color=MUTED)
    # ④ 3 ステートバッファ
    s.rect(30, 340, 940, 280, fill="#fff7ed", stroke=ORANGE, rx=10)
    s.text(500, 366, "④ 3 ステートバッファ（例：74HC125）：イネーブル入力で「つなぐ／切り離す」", size=13, weight="bold")
    y = 460
    s.line(80, y, 130, y, w=2); s.text(72, y, "A", size=14, anchor="end", weight="bold")
    ox = buf(s, 130, y, 1.3)
    s.line(ox, y, ox + 50, y, w=2); s.text(ox + 58, y, "Y", size=14, anchor="start", weight="bold")
    s.line(130 + 26, y + 60, 130 + 26, y + 16, w=2)
    s.circle(156, y + 21, 5, fill="#fff", stroke=INK, sw=2)
    s.text(156, y + 80, "/OE（L で有効）", size=12, weight="bold")
    rows = [("/OE", "A", "Y"), ("L", "0", "0（L）"), ("L", "1", "1（H）"), ("H", "×", "Z（開放）")]
    for r, row in enumerate(rows):
        yy = 410 + r * 32
        for c, v in enumerate(row):
            s.rect(330 + c * 80, yy - 16, 80, 32, fill="#e2e8f0" if r == 0 else "#fff", stroke="#94a3b8", sw=1)
            s.text(370 + c * 80, yy + 5, v, size=13, weight="bold" if r == 0 else "normal",
                   color=ORANGE if (r == 3 and c == 2) else INK)
    s.text(450, 560, "× ＝ 0 でも 1 でもよい", size=11, color=MUTED)
    s.box(600, 395, 350, 200, [
        "Z（ハイインピーダンス）＝ 開放と同じ", "",
        "・/OE ＝ L：ふつうのバッファ（Y ＝ A）",
        "・/OE ＝ H：出力を切り離す",
        "・複数の IC の出力を 1 本の線（バス）に",
        "　つなぎ、1 つだけ /OE ＝ L にして使う",
        "・8 回路入りの 74HC244 も同じ考え方"], fill="#fff", stroke=ORANGE, size=12)
    save(s, "dc63_buffer.svg")


def four_gate(s, G, x, y, col, k=0.7):
    """同じゲート 4 個の XOR／XNOR 構成。x,y は入力の左端と中央。出力点と各ゲートの出力を返す。"""
    nor = 5 * k if G == "NOR" else 0
    g1 = gate(s, G, x + 90, y, scale=k, inputs=False, label=False)
    g2 = gate(s, G, x + 210, y - 40, scale=k, inputs=False, label=False)
    g3 = gate(s, G, x + 210, y + 45, scale=k, inputs=False, label=False)
    g4 = gate(s, G, x + 320, y, scale=k, inputs=False, label=False)
    ya, yb = y - 48, y + 53
    s.line(x, ya, x + 210 + nor, ya, w=2); s.line(x, yb, x + 210 + nor, yb, w=2)
    s.text(x - 6, ya, "A", size=13, anchor="end", weight="bold"); s.text(x - 6, yb, "B", size=13, anchor="end", weight="bold")
    s.line(x + 50, ya, x + 50, y - 8, w=2); s.line(x + 50, y - 8, x + 90 + nor, y - 8, w=2); s.circle(x + 50, ya, 3, fill=INK, stroke=INK, sw=1)
    s.line(x + 65, yb, x + 65, y + 8, w=2); s.line(x + 65, y + 8, x + 90 + nor, y + 8, w=2); s.circle(x + 65, yb, 3, fill=INK, stroke=INK, sw=1)
    s.line(g1[0], y, x + 180, y, w=2); s.line(x + 180, y - 32, x + 180, y + 37, w=2); s.circle(x + 180, y, 3, fill=INK, stroke=INK, sw=1)
    s.line(x + 180, y - 32, x + 210 + nor, y - 32, w=2); s.line(x + 180, y + 37, x + 210 + nor, y + 37, w=2)
    s.line(g2[0], y - 40, x + 295, y - 40, w=2); s.line(x + 295, y - 40, x + 295, y - 8, w=2); s.line(x + 295, y - 8, x + 320 + nor, y - 8, w=2)
    s.line(g3[0], y + 45, x + 295, y + 45, w=2); s.line(x + 295, y + 45, x + 295, y + 8, w=2); s.line(x + 295, y + 8, x + 320 + nor, y + 8, w=2)
    for i, (gx, gy) in enumerate(((x + 90, y), (x + 210, y - 40), (x + 210, y + 45), (x + 320, y))):
        s.text(gx + 18 * k, gy + 32 * k + 12, f"G{i + 1}", size=10, color=col)
    return g4


def dc64_universal_xnor():
    s = SVG(1000, 560, "汎用論理ゲートで XNOR を作る")
    s.text(500, 30, "汎用論理ゲートで XNOR（一致回路）を作る", size=17, weight="bold")
    s.line(515, 50, 515, 400, color="#e5e7eb", w=2)
    # NAND 5 個
    s.text(250, 64, "NAND だけ：5 個（XOR の 4 個 ＋ NOT 1 個）", size=14, weight="bold", color=BLUE)
    o = four_gate(s, "NAND", 30, 200, BLUE)
    s.line(o[0], 200, o[0] + 12, 200, w=2)
    s.text(o[0] + 2, 184, "A⊕B", size=11, anchor="start", color=MUTED)
    tx = o[0] + 36
    s.line(tx - 26 * 0.7, 192, tx - 26 * 0.7, 208, w=2)
    s.line(o[0] + 12, 200, tx - 26 * 0.7, 200, w=2)
    s.circle(tx - 26 * 0.7, 200, 3, fill=INK, stroke=INK, sw=1)
    s.line(tx - 26 * 0.7, 192, tx, 192, w=2); s.line(tx - 26 * 0.7, 208, tx, 208, w=2)
    o5 = gate(s, "NAND", tx, 200, scale=0.7, inputs=False, label=False)
    s.text(tx + 18 * 0.7, 200 + 32 * 0.7 + 12, "G5", size=10, color=BLUE)
    s.line(o5[0], 200, o5[0] + 12, 200, w=2)
    s.text(o5[0] + 16, 200, "f", size=14, anchor="start", weight="bold", italic=True)
    s.text(250, 300, "G1〜G4 で XOR（A⊕B）を作り、", size=12, color=MUTED)
    s.text(250, 320, "G5（入力をつないだ NAND ＝ NOT）で反転する", size=12, color=MUTED)
    # NOR 4 個
    s.text(770, 64, "NOR だけ：4 個（XOR の NAND 版と同じ形）", size=14, weight="bold", color=GREEN)
    o = four_gate(s, "NOR", 580, 200, GREEN)
    s.line(o[0], 200, o[0] + 20, 200, w=2)
    s.text(o[0] + 26, 200, "f", size=14, anchor="start", weight="bold", italic=True)
    s.text(770, 300, "NAND 4 個で XOR になる形を、", size=12, color=MUTED)
    s.text(770, 320, "そのまま NOR に置きかえると XNOR になる", size=12, color=MUTED)
    # 途中の信号の表
    s.text(500, 420, "NOR 4 個の途中の信号（G1 ＝ A と B の NOR）", size=13, weight="bold")
    rows = [("A", "B", "G1", "G2", "G3", "f"), ("0", "0", "1", "0", "0", "1"), ("0", "1", "0", "1", "0", "0"),
            ("1", "0", "0", "0", "1", "0"), ("1", "1", "0", "0", "0", "1")]
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            x, y = 290 + c * 70, 448 + r * 22
            s.rect(x, y - 11, 70, 22, fill="#e2e8f0" if r == 0 else "#fff", stroke="#94a3b8", sw=1)
            s.text(x + 35, y + 1, v, size=12, weight="bold" if (r == 0 or c == 5) else "normal",
                   color=GREEN if (c == 5 and r) else INK)
    save(s, "dc64_universal_xnor.svg")


def inv_gate(s, G, x, y, k=0.6):
    """入力 2 本をつないだ G（＝ NOT）。x,y は本体左端・中央。出力端を返す。"""
    nor = 5 * k if G == "NOR" else 0
    tx = x - 18 * k
    s.line(tx, y - 12 * k, tx, y + 12 * k, w=2)
    s.circle(tx, y, 3, fill=INK, stroke=INK, sw=1)
    s.line(tx, y - 12 * k, x + nor, y - 12 * k, w=2); s.line(tx, y + 12 * k, x + nor, y + 12 * k, w=2)
    return gate(s, G, x, y, scale=k, inputs=False, label=False)


def neg_in_neg_out(s, G, x, y, col, title, out_label):
    """各入力を NOT → G → NOT（4 個）。"""
    k = 0.6
    nor = 5 * 0.7 if G == "NOR" else 0
    s.text(x - 10, y - 70, title, size=13, anchor="start", weight="bold", color=col)
    for yy, n in ((y - 30, "A"), (y + 30, "B")):
        s.line(x, yy, x + 40, yy, w=2)
        s.text(x - 6, yy, n, size=13, anchor="end", weight="bold")
        inv_gate(s, G, x + 58, yy, k)
    xo = x + 58 + (40 if G == "NAND" else 42) * k
    g2 = gate(s, G, x + 170, y, scale=0.7, inputs=False, label=False)
    for yy, ty in ((y - 30, y - 8), (y + 30, y + 8)):
        s.line(xo + (6 * k), yy, x + 145, yy, w=2); s.line(x + 145, yy, x + 145, ty, w=2)
        s.line(x + 145, ty, x + 170 + nor, ty, w=2)
    s.line(g2[0], y, g2[0] + 12, y, w=2)
    o = inv_gate(s, G, g2[0] + 30, y, k)
    s.line(o[0], y, o[0] + 14, y, w=2)
    s.text(o[0] + 18, y, out_label, size=13, anchor="start", weight="bold")
    return o


def dc65_universal_rest():
    s = SVG(1100, 650, "汎用論理ゲート：残りの回路")
    s.text(550, 30, "汎用論理ゲート：NOR・NAND・XOR・バッファも 1 種類で作る", size=17, weight="bold")
    s.text(250, 62, "NAND だけで作る", size=15, weight="bold", color=BLUE)
    s.text(800, 62, "NOR だけで作る", size=15, weight="bold", color=GREEN)
    s.line(500, 50, 500, 640, color="#e5e7eb", w=2)
    # 1 段目：NOR（NAND 4 個）／NAND（NOR 4 個）
    neg_in_neg_out(s, "NAND", 70, 170, BLUE, "NOR（NAND 4 個）", "A NOR B")
    neg_in_neg_out(s, "NOR", 580, 170, GREEN, "NAND（NOR 4 個）", "A NAND B")
    s.text(250, 250, "A・B を反転 → NAND で A＋B → 反転", size=12, color=MUTED)
    s.text(790, 250, "A・B を反転 → NOR で A・B → 反転", size=12, color=MUTED)
    # 2 段目：XOR（NOR 5 個）
    s.text(570, 300, "XOR（NOR 5 個 ＝ XNOR の 4 個 ＋ NOT）", size=13, anchor="start", weight="bold", color=GREEN)
    o = four_gate(s, "NOR", 600, 410, GREEN, k=0.6)
    s.line(o[0], 410, o[0] + 12, 410, w=2)
    o5 = inv_gate(s, "NOR", o[0] + 32, 410, 0.6)
    s.line(o5[0], 410, o5[0] + 12, 410, w=2)
    s.text(o5[0] + 16, 410, "A⊕B", size=13, anchor="start", weight="bold")
    s.text(800, 510, "G1〜G4 で XNOR、最後の NOR（＝ NOT）で反転", size=12, color=MUTED)
    # 左 2 段目：XOR は既出の案内
    s.box(40, 300, 420, 200, ["XOR（NAND 4 個）は前の図", "XNOR（NAND 5 個）は「XNOR を作る」の図", "",
                              "NAND で XOR、NOR で XNOR が 4 個。", "反対側はどちらも 4 個 ＋ NOT 1 個 ＝ 5 個"],
          fill=LYEL, stroke=ORANGE, size=13)
    # 3 段目：バッファ
    for side, G, col in ((0, "NAND", BLUE), (1, "NOR", GREEN)):
        x = 70 + side * 510
        y = 590
        s.text(x - 10, y - 50, f"バッファ（{G} 2 個 ＝ NOT を 2 回）", size=13, anchor="start", weight="bold", color=col)
        s.line(x, y, x + 40, y, w=2); s.text(x - 6, y, "A", size=13, anchor="end", weight="bold")
        g1 = inv_gate(s, G, x + 58, y)
        s.line(g1[0], y, g1[0] + 30, y, w=2)
        s.text(g1[0] + 15, y - 14, "Ā", size=12, weight="bold", color=RED)
        g2 = inv_gate(s, G, g1[0] + 48, y)
        s.line(g2[0], y, g2[0] + 14, y, w=2)
        s.text(g2[0] + 18, y, "A", size=13, anchor="start", weight="bold")
        s.text(x + 235, y, "NOT 2 回で元に戻る（復元の法則）", size=11, anchor="start", color=MUTED)
    save(s, "dc65_universal_rest.svg")


def _mos(s, x, y, ch, color):
    from figs_dc2 import mos
    return mos(s, x, y, ch, color)


def _dot(s, x, y):
    s.circle(x, y, 3.5, fill=INK, stroke=INK, sw=1)


def dc66_cmos_symbols():
    s = SVG(1000, 600, "CMOS の図の記号と略語")
    s.text(500, 30, "5-2 の図に出てくる記号の読み方", size=17, weight="bold")
    # ① N-ch
    for i, (ch, col, fill, title, cond, on, off) in enumerate((
            ("N", GREEN, "#ecfdf5", "N-ch MOSFET（GND 側）", "ゲートが H で ON", "G ＝ H：D と S がつながる", "G ＝ L：切れる"),
            ("P", BLUE, "#eff6ff", "P-ch MOSFET（電源側）", "ゲートが L で ON（○ ＝ 反対）", "G ＝ L：S と D がつながる", "G ＝ H：切れる"))):
        x0 = 30 + i * 330
        s.rect(x0, 50, 310, 280, fill=fill, stroke=col, rx=10)
        s.text(x0 + 155, 76, title, size=14, weight="bold", color=col)
        gx, gy = x0 + 60, 160
        a, b = _mos(s, gx, gy, ch, col)
        s.line(a[0], a[1], a[0], a[1] - 30, w=2, color=col); s.line(b[0], b[1], b[0], b[1] + 30, w=2, color=col)
        s.line(gx - 30, gy, gx, gy, w=2, color=col)
        s.text(gx - 36, gy, "G", size=14, anchor="end", weight="bold")
        top, bot = ("D", "S") if ch == "N" else ("S", "D")
        s.text(a[0] + 10, a[1] - 26, top, size=14, anchor="start", weight="bold")
        s.text(b[0] + 10, b[1] + 26, bot, size=14, anchor="start", weight="bold")
        s.text(x0 + 155, 230, cond, size=13, weight="bold", color=col)
        # スイッチで考える
        for k, (txt, closed) in enumerate(((on, True), (off, False))):
            yy = 262 + k * 32
            sx = x0 + 40
            s.circle(sx, yy, 3, fill="#fff", stroke=INK, sw=1.5); s.circle(sx + 34, yy, 3, fill="#fff", stroke=INK, sw=1.5)
            if closed:
                s.line(sx + 3, yy, sx + 31, yy, w=2.5, color=col)
            else:
                s.line(sx + 3, yy, sx + 28, yy - 12, w=2.5)
            s.text(sx + 46, yy, txt, size=12, anchor="start")
    # ③ 電源・GND・接続点
    x0 = 690
    s.rect(x0, 50, 280, 280, fill="#f8fafc", stroke="#cbd5e1", rx=10)
    s.text(x0 + 140, 76, "電源・GND・線の記号", size=14, weight="bold")
    s.line(x0 + 30, 115, x0 + 70, 115, w=3); s.line(x0 + 50, 115, x0 + 50, 135, w=2)
    s.text(x0 + 50, 104, "VDD", size=11, color=RED)
    s.text(x0 + 90, 120, "電源（＋5 V）", size=12, anchor="start")
    s.line(x0 + 50, 160, x0 + 50, 175, w=2); s.gnd(x0 + 50, 175)
    s.text(x0 + 90, 180, "GND（0 V）", size=12, anchor="start")
    s.line(x0 + 30, 235, x0 + 70, 235, w=2); s.line(x0 + 50, 215, x0 + 50, 255, w=2); _dot(s, x0 + 50, 235)
    s.text(x0 + 90, 235, "● あり：つながっている", size=12, anchor="start")
    s.line(x0 + 30, 290, x0 + 70, 290, w=2); s.line(x0 + 50, 270, x0 + 50, 310, w=2)
    s.text(x0 + 90, 290, "● なし：交差だけ", size=12, anchor="start")
    # ④ 略語の表
    rows = [("略・記号", "読み方", "意味"),
            ("CMOS", "シーモス", "Complementary MOS。P-ch と N-ch を組（相補）にして使う回路"),
            ("MOSFET", "モスフェット", "電圧（ゲート）で ON／OFF するトランジスタ。金属・酸化膜・半導体の構造"),
            ("P-ch／N-ch", "ピーチャネル／エヌチャネル", "電流の通り道（チャネル）の種類。P-ch は L で、N-ch は H で ON"),
            ("G・D・S", "ゲート・ドレイン・ソース", "G：制御する端子。S：電流の出発側。D：電流の到着側"),
            ("VDD", "ブイディーディー", "CMOS の電源（＋側）。TTL の VCC と同じ"),
            ("In／Out", "イン／アウト", "入力／出力"),
            ("×2", "2 個", "同じ MOSFET を 2 個使う（並列：横に並べる、直列：縦につなぐ）")]
    for r, row in enumerate(rows):
        y = 360 + r * 28
        for c, (v, w) in enumerate(zip(row, (130, 210, 600))):
            x = 30 + (0, 130, 340)[c]
            s.rect(x, y - 14, w, 28, fill="#e2e8f0" if r == 0 else "#fff", stroke="#94a3b8", sw=1)
            s.text(x + (w / 2 if c < 2 else 10), y + 1, v, size=12, anchor="middle" if c < 2 else "start",
                   weight="bold" if r == 0 or c == 0 else "normal")
    save(s, "dc66_cmos_symbols.svg")


def dc67_cmos_nand_nor():
    s = SVG(1060, 470, "CMOS の NAND・NOR（トランジスタの中身）")
    s.text(530, 30, "5-2 の NAND・NOR を MOSFET 4 個で描く（A・B はそれぞれのゲートにつながる）", size=16, weight="bold")
    for i, name in enumerate(("NAND", "NOR")):
        x0 = 40 + i * 520
        s.text(x0 + 210, 62, name, size=15, weight="bold", color=BLUE)
        s.text(x0 + 210, 84, "VDD", size=11, color=RED)
        s.line(x0 + 100, 92, x0 + 320, 92, w=3)
        out_y = 235
        if name == "NAND":
            # P 並列
            for k, (gx, lab) in enumerate(((x0 + 80, "A"), (x0 + 220, "B"))):
                a, b = _mos(s, gx, 150, "P", BLUE)
                s.line(a[0], 92, a[0], a[1], w=2); s.line(b[0], b[1], b[0], out_y, w=2)
                s.text(gx - 6, 150, lab, size=13, anchor="end", weight="bold")
            s.line(x0 + 126, out_y, x0 + 266, out_y, w=2)
            # N 直列
            nx = x0 + 150
            a, b = _mos(s, nx, 280, "N", GREEN); s.line(a[0], out_y, a[0], a[1], w=2)
            s.text(nx - 6, 280, "A", size=13, anchor="end", weight="bold")
            c, d = _mos(s, nx, 350, "N", GREEN); s.line(b[0], b[1], c[0], c[1], w=2)
            s.text(nx - 6, 350, "B", size=13, anchor="end", weight="bold")
            s.line(d[0], d[1], d[0], 395, w=2); s.gnd(d[0], 395)
            outx = a[0]
            _dot(s, outx, out_y)
            memo = ["上：並列（どちらかが L なら H へ）", "下：直列（両方 H のときだけ L へ）"]
        else:
            # P 直列
            px = x0 + 150
            a, b = _mos(s, px, 130, "P", BLUE); s.line(a[0], 92, a[0], a[1], w=2)
            s.text(px - 6, 130, "A", size=13, anchor="end", weight="bold")
            c, d = _mos(s, px, 195, "P", BLUE); s.line(b[0], b[1], c[0], c[1], w=2)
            s.text(px - 6, 195, "B", size=13, anchor="end", weight="bold")
            s.line(d[0], d[1], d[0], out_y, w=2)
            # N 並列
            for k, (gx, lab) in enumerate(((x0 + 80, "A"), (x0 + 220, "B"))):
                e, f = _mos(s, gx, 300, "N", GREEN)
                s.line(e[0], out_y, e[0], e[1], w=2); s.line(f[0], f[1], f[0], 360, w=2)
                s.text(gx - 6, 300, lab, size=13, anchor="end", weight="bold")
            s.line(x0 + 126, out_y, x0 + 266, out_y, w=2)
            s.line(x0 + 126, 360, x0 + 266, 360, w=2)
            s.line(x0 + 196, 360, x0 + 196, 395, w=2); s.gnd(x0 + 196, 395); _dot(s, x0 + 196, 360)
            outx = d[0]
            _dot(s, outx, out_y)
            memo = ["上：直列（両方 L のときだけ H へ）", "下：並列（どちらかが H なら L へ）"]
        s.line(x0 + 266, out_y, x0 + 330, out_y, w=2)
        s.text(x0 + 336, out_y, "Out", size=13, anchor="start", weight="bold")
        s.box(x0 + 290, 280, 210, 90, memo, fill="#f8fafc", stroke="#94a3b8", size=11)
    s.text(530, 455, "P-ch（青）は ○ 付きで L で ON、N-ch（緑）は H で ON。上と下が同時に ON にならないのが CMOS のしくみ", size=12, color=MUTED)
    save(s, "dc67_cmos_nand_nor.svg")


if __name__ == "__main__":
    dc59_output_states()
    dc60_pullup()
    dc61_timeline()
    dc62_overline()
    dc63_buffer()
    dc64_universal_xnor()
    dc65_universal_rest()
    dc66_cmos_symbols()
    dc67_cmos_nand_nor()
