"""デジタル回路（第13章 データシート）：図解 SVG を生成する。
使い方: python3 tools/figs_dc3.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, PURPLE, LBLUE, LRED, LGREEN, LYEL, LGRAY
from figs_dc import save


def dipn(s, x, y, name, pins, note=None, w=None, h=86, color="#374151"):
    """pins：1 番から順の信号名（偶数本）"""
    n = len(pins) // 2
    w = w or n * 33
    s.rect(x, y, w, h, fill=color, stroke=INK, sw=1.5, rx=6)
    s.path(f"M{x},{y + h / 2 - 12} A12,12 0 0 1 {x},{y + h / 2 + 12}", fill="#fff", color=INK, w=1.5)
    s.text(x + w / 2, y + h / 2 - (6 if note else 0), name, size=15, color="#fff", weight="bold")
    if note:
        s.text(x + w / 2, y + h / 2 + 16, note, size=10, color="#e5e7eb")
    pitch = w / n
    for i in range(n):
        px = x + pitch * (i + 0.5)
        b, t = pins[i], pins[len(pins) - 1 - i]
        for lab, num, yy, ty, ny in ((b, i + 1, y + h, y + h + 37, y + h + 22), (t, len(pins) - i, y - 12, y - 37, y - 22)):
            s.rect(px - 6, yy, 12, 12, fill="#d1d5db", stroke=INK, sw=1)
            s.text(px, ny, str(num), size=10, weight="bold")
            c = RED if lab in ("VCC", "GND") else (PURPLE if ("CK" in lab or "CLR" in lab or "PR" in lab or lab == "S/L̄") else INK)
            s.text(px, ty, lab, size=10, color=c, weight="bold" if c != INK else "normal")


def dc43_ff_pinouts():
    s = SVG(1000, 700, "フリップフロップ・シフトレジスタ IC のピン配置")
    s.text(500, 26, "FF・シフトレジスタ IC のピン配置（上から見た図）：ゲート IC と並びが違うので注意", size=16, weight="bold")
    chips = [
        ("74HC74", "D-FF × 2（↑）", ["1CLR̄", "1D", "1CK", "1PR̄", "1Q", "1Q̄", "GND", "2Q̄", "2Q", "2PR̄", "2CK", "2D", "2CLR̄", "VCC"]),
        ("74HC107", "JK-FF × 2（↓）", ["1J", "1Q̄", "1Q", "1K", "2Q", "2Q̄", "GND", "2J", "2CK̄", "2CLR̄", "2K", "1CK̄", "1CLR̄", "VCC"]),
        ("74HC112", "JK-FF × 2（↓、PR 付き）", ["1CK̄", "1K", "1J", "1PR̄", "1Q", "1Q̄", "2Q̄", "GND", "2Q", "2PR̄", "2J", "2K", "2CK̄", "2CLR̄", "1CLR̄", "VCC"]),
        ("74HC164", "8 ビット S-IN／P-OUT", ["A", "B", "QA", "QB", "QC", "QD", "GND", "CK", "CLR̄", "QE", "QF", "QG", "QH", "VCC"]),
        ("74HC166", "8 ビット P-IN／S-OUT", ["SI", "A", "B", "C", "D", "CK INH", "CK", "GND", "CLR̄", "E", "F", "G", "QH", "H", "S/L̄", "VCC"]),
        ("74HC14", "シュミット NOT × 6", ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND", "4Y", "4A", "5Y", "5A", "6Y", "6A", "VCC"]),
    ]
    for i, (n, note, pins) in enumerate(chips):
        x = 40 + (i % 2) * 490
        y = 100 + (i // 2) * 205
        dipn(s, x, y, n, pins, note=note, w=33 * len(pins) // 2 + (40 if len(pins) == 16 else 60))
    s.text(500, 685, "赤：電源　紫：クロック・クリア・プリセット（上線 ̄ は L で有効）　16 ピンの IC は 8 番が GND、16 番が VCC", size=12, color=MUTED)
    save(s, "dc43_ff_pinouts.svg")


def dc44_levels():
    s = SVG(980, 420, "電源電圧としきい値")
    s.text(490, 26, "電源電圧としきい値：74HC00（左）と 74HC14（右）の入力レベル（Ta ＝ 25℃）", size=16, weight="bold")
    y0, sc = 360, 48
    data = [(2.0, 1.50, 0.50), (4.5, 3.15, 1.35), (6.0, 4.20, 1.80)]
    for i, (v, vih, vil) in enumerate(data):
        x = 80 + i * 130
        s.rect(x, y0 - v * sc, 50, v * sc, fill=LGRAY, stroke=INK, sw=1.2)
        s.rect(x, y0 - v * sc, 50, (v - vih) * sc, fill=LRED, stroke="none")
        s.rect(x, y0 - vil * sc, 50, vil * sc, fill=LBLUE, stroke="none")
        s.rect(x, y0 - v * sc, 50, v * sc, stroke=INK, sw=1.2)
        s.text(x + 58, y0 - vih * sc, f"VIH {vih}", size=11, anchor="start", color=RED)
        s.text(x + 58, y0 - vil * sc, f"VIL {vil}", size=11, anchor="start", color=BLUE)
        s.text(x + 25, y0 + 18, f"VCC {v} V", size=12, weight="bold")
    s.text(230, 60, "74HC00：H は VCC の 70% 以上、L は 30% 以下（最小保証）", size=12, weight="bold", color=BLUE)
    hy = [(2.0, 1.25, 0.65), (4.5, 2.7, 1.6), (6.0, 3.5, 2.3)]
    for i, (v, vp, vn) in enumerate(hy):
        x = 560 + i * 130
        s.rect(x, y0 - v * sc, 50, v * sc, fill="#fff", stroke=INK, sw=1.2)
        s.rect(x, y0 - vp * sc, 50, (vp - vn) * sc, fill=LYEL, stroke=ORANGE, sw=1)
        s.text(x + 58, y0 - vp * sc, f"VP {vp}", size=11, anchor="start", color=RED)
        s.text(x + 58, y0 - vn * sc, f"VN {vn}", size=11, anchor="start", color=GREEN)
        s.text(x + 25, y0 - (vp + vn) / 2 * sc, f"{vp - vn:.2g}", size=11, weight="bold", color=ORANGE)
        s.text(x + 25, y0 + 18, f"VCC {v} V", size=12, weight="bold")
    s.text(730, 60, "74HC14：VP で H と判断、VN で L と判断（標準値）", size=12, weight="bold", color=ORANGE)
    s.text(730, 80, "黄色の幅 ＝ ヒステリシス電圧 VH", size=11, color=MUTED)
    s.text(490, 405, "どちらもしきい値は電源電圧に比例して変わる。5 V 付近の値を覚えておくと実験で役立つ", size=12, color=MUTED)
    save(s, "dc44_levels.svg")


if __name__ == "__main__":
    dc43_ff_pinouts()
    dc44_levels()
