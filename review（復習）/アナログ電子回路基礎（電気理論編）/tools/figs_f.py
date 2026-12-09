"""アナログ電子回路基礎（電気理論編）：抵抗のイラスト（向き・代表的な値）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


COL = {"黒": "#111827", "茶": "#8b4513", "赤": "#dc2626", "橙": "#f97316", "黄": "#facc15",
       "緑": "#16a34a", "青": "#2563eb", "紫": "#7c3aed", "灰": "#9ca3af", "白": "#ffffff",
       "金": "#d4a017", "銀": "#c0c0c0"}
DIGIT = {"黒": 0, "茶": 1, "赤": 2, "橙": 3, "黄": 4, "緑": 5, "青": 6, "紫": 7, "灰": 8, "白": 9}


def resistor(s, cx, cy, names, w=150, h=40, lead=40, gap_last=True, body="#e8d3a8", label=True):
    """4本帯（または5本帯）の抵抗を描く。最後の帯（許容差）は少し離す。"""
    x0, x1 = cx - w / 2, cx + w / 2
    s.line(x0 - lead, cy, x0, cy, color="#9ca3af", w=4)
    s.line(x1, cy, x1 + lead, cy, color="#9ca3af", w=4)
    s.rect(x0, cy - h / 2, w, h, fill=body, stroke="#a16207", sw=2, rx=h / 2)
    n = len(names)
    bw = w * 0.075
    # 数字・乗数の帯は左寄り、許容差の帯は右端に離して置く
    start = x0 + w * 0.17
    step = w * 0.13
    xs = [start + i * step for i in range(n - 1)] + [x0 + w * 0.82]
    for x, nm in zip(xs, names):
        s.rect(x - bw / 2, cy - h / 2, bw, h, fill=COL[nm], stroke="#6b7280" if nm in ("白", "黄", "銀") else "none", sw=0.8)
    if label:
        s.text(cx, cy + h / 2 + 16, "・".join(names), size=12, color=MUTED)
    return xs


def value_text(names):
    """4本帯 → 表示用の抵抗値"""
    v = (DIGIT[names[0]] * 10 + DIGIT[names[1]]) * 10 ** DIGIT[names[2]]
    if v >= 10 ** 6:
        t = f"{v / 10**6:g} MΩ"
    elif v >= 1000:
        t = f"{v / 1000:g} kΩ"
    else:
        t = f"{v:g} Ω"
    return v, t


# ---------------- fig29 向き ----------------
def fig29():
    s = SVG(880, 470, "抵抗の向きと読む方向")
    s.text(440, 28, "どっち向きに読む？ ― 金（銀）の帯を右に置いて、左から読む", size=18, weight="bold")

    # 正しい向き
    s.rect(30, 50, 400, 250, fill=LGREEN, stroke=GREEN, sw=2, rx=12)
    s.text(230, 74, "○ 正しい向き", size=16, weight="bold", color=GREEN)
    xs = resistor(s, 230, 150, ["茶", "黒", "赤", "金"], w=230, h=60, lead=50, label=False)
    for x, t in zip(xs, ["1", "0", "×10²", "±5%"]):
        s.text(x, 198, t, size=15, weight="bold", color=BLUE)
    s.line(xs[0] - 6, 108, xs[2] + 6, 108, color=GREEN, w=2.5, marker="ahG")
    s.text((xs[0] + xs[2]) / 2, 96, "左から読む →", size=12, color=GREEN, weight="bold")
    s.text(xs[3], 96, "離れた帯", size=11, color="#92400e")
    s.text(230, 236, "10 × 10² ＝ 1000 Ω ＝ 1 kΩ（±5%）", size=15, weight="bold")
    s.text(230, 264, "帯が詰まっている側が「読み始め」", size=12, color=MUTED)
    s.text(230, 282, "金・銀は 1本目には来ない", size=12, color=MUTED)

    # 逆向き
    s.rect(450, 50, 400, 250, fill="#fee2e2", stroke=RED, sw=2, rx=12)
    s.text(650, 74, "× 逆向きに読むと", size=16, weight="bold", color=RED)
    xr = resistor(s, 650, 150, ["茶", "黒", "赤", "金"], w=230, h=60, lead=50, label=False)
    order = ["金", "赤", "黒", "茶"]
    xs2 = xr[::-1]
    for i, (x, nm) in enumerate(zip(xs2, order)):
        s.text(x, 198, f"{i + 1}", size=14, weight="bold", color=RED)
    s.line(xs2[0] + 6, 108, xs2[3] - 6, 108, color=RED, w=2.5, marker="ahR")
    s.text(650, 96, "← 右から読んでしまう", size=12, color=RED, weight="bold")
    s.text(650, 236, "1本目が「金」→ 数字がない → おかしい！", size=14, weight="bold", color=RED)
    s.text(650, 264, "金・銀が左に来たら、向きが逆", size=12, color=MUTED)
    s.text(650, 282, "（抵抗を 180° 回して読み直す）", size=12, color=MUTED)

    # 挿す向き
    s.box(30, 316, 820, 140, ["抵抗には ＋・− の向き（極性）がない", "ブレッドボードや回路には、どちら向きに挿しても同じように働く",
                              "向きが関係するのは「色を読むとき」だけ（読みやすいように、そろえて挿すと点検が楽）",
                              "※ LED・ダイオード・電解コンデンサには向きがあるので注意"], fill=LBLUE, stroke=BLUE, size=14)
    save(s, "fig29_resistor_direction.svg")


# ---------------- fig30 代表的な値 ----------------
GROUPS = [
    ("3本目が 茶 → 数百 Ω（×10）", "茶", [["茶", "黒", "茶", "金"], ["赤", "赤", "茶", "金"], ["橙", "橙", "茶", "金"], ["黄", "紫", "茶", "金"]]),
    ("3本目が 赤 → 数 kΩ（×100）", "赤", [["茶", "黒", "赤", "金"], ["赤", "黒", "赤", "金"], ["赤", "赤", "赤", "金"], ["黄", "紫", "赤", "金"]]),
    ("3本目が 橙 → 数十 kΩ（×1000）", "橙", [["茶", "黒", "橙", "金"], ["茶", "青", "橙", "金"], ["赤", "黒", "橙", "金"], ["橙", "黒", "橙", "金"]]),
    ("3本目が 黄・緑 → 数百 kΩ・MΩ", "黄", [["茶", "黒", "黄", "金"], ["黄", "紫", "黄", "金"], ["茶", "黒", "緑", "金"], ["赤", "赤", "緑", "金"]]),
]


def fig30():
    s = SVG(900, 790, "よく使う抵抗の色と値")
    s.text(450, 28, "よく使う抵抗の「色」と「値」 ― 3本目の色でおおよその大きさが決まる", size=18, weight="bold")
    y = 60
    for title, c3, items in GROUPS:
        s.rect(20, y, 860, 165, fill="#fafaf9", stroke="#d6d3d1", sw=1.5, rx=10)
        s.rect(20, y, 12, 165, fill=COL[c3], stroke="none", rx=4)
        s.text(46, y + 22, title, size=15, weight="bold", anchor="start")
        for i, names in enumerate(items):
            cx = 125 + i * 215
            resistor(s, cx, y + 80, names, w=120, h=34, lead=28)
            v, t = value_text(names)
            s.text(cx, y + 132, t, size=18, weight="bold", color=BLUE)
            d = DIGIT[names[0]] * 10 + DIGIT[names[1]]
            s.text(cx, y + 152, f"{d} × 10^{DIGIT[names[2]]} ＝ {v:,} Ω".replace("^0", "⁰").replace("^1", "¹").replace("^2", "²").replace("^3", "³").replace("^4", "⁴").replace("^5", "⁵"),
                   size=11, color=MUTED)
        y += 175
    s.text(450, 775, "金の帯（右端）はすべて ±5%。値は E24 系列などで決まっていて、この中から選んで使う", size=12, color=MUTED)
    save(s, "fig30_resistor_values.svg")


# ---------------- fig31 3本目の色 → 大きさの早見 ----------------
def fig31():
    s = SVG(880, 300, "3本目の色と抵抗の大きさ")
    s.text(440, 28, "3本目（乗数）の色 ＝ 後ろに付く 0 の数 ＝ 単位のめやす", size=18, weight="bold")
    rows = [("黒", "0個", "10〜99 Ω", "数十 Ω"), ("茶", "1個", "100〜990 Ω", "数百 Ω"), ("赤", "2個", "1〜9.9 kΩ", "数 kΩ"),
            ("橙", "3個", "10〜99 kΩ", "数十 kΩ"), ("黄", "4個", "100〜990 kΩ", "数百 kΩ"), ("緑", "5個", "1〜9.9 MΩ", "数 MΩ")]
    x0, wcol = 40, 135
    for i, (c, z, rng, kind) in enumerate(rows):
        x = x0 + i * wcol
        s.rect(x, 52, wcol - 10, 220, fill="#fff", stroke="#d6d3d1", sw=1.5, rx=10)
        resistor(s, x + (wcol - 10) / 2, 92, ["茶", "黒", c, "金"], w=84, h=26, lead=14, label=False)
        s.text(x + (wcol - 10) / 2, 132, f"3本目：{c}", size=14, weight="bold")
        s.text(x + (wcol - 10) / 2, 158, f"0 を {z}", size=13, color=MUTED)
        s.text(x + (wcol - 10) / 2, 192, rng, size=14, weight="bold", color=BLUE)
        s.rect(x + 12, 214, wcol - 34, 34, fill=LYEL, stroke=ORANGE, sw=1.5, rx=8)
        s.text(x + (wcol - 10) / 2, 231, kind, size=14, weight="bold", color="#92400e")
    s.text(440, 290, "例：茶・黒・赤 → 「10」＋ 0 が 2個 → 1000 Ω ＝ 1 kΩ", size=13)
    save(s, "fig31_multiplier_guide.svg")


if __name__ == "__main__":
    fig29(); fig30(); fig31()
    print("ok")
