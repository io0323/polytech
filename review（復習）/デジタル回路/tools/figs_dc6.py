"""デジタル回路：出力の H・L・開放の図、論理代数の年表、論理式の読み方、バッファ回路の図を生成する。
使い方: python3 tools/figs_dc6.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, LYEL
from figs_dc import save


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


if __name__ == "__main__":
    dc59_output_states()
    dc60_pullup()
    dc61_timeline()
    dc62_overline()
    dc63_buffer()
