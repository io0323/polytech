"""デジタル回路（第3章後半〜第12章）：図解 SVG を生成する。
使い方: python3 tools/figs_dc2.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import (SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, PURPLE, TEAL,
                    LBLUE, LRED, LGREEN, LYEL, LGRAY, LORANGE, LPURPLE)
from figs_dc import save, bits, brace, gate, track, axis_bottom, axis_under

MK = {INK: "ahK", BLUE: "ahB", RED: "ahR", GREEN: "ahG", ORANGE: "ahO", PURPLE: "ahP"}


def arrow(s, x1, y1, x2, y2, color=INK, w=2, both=False, dash=None):
    m = MK.get(color, "ahK")
    s.line(x1, y1, x2, y2, color=color, w=w, marker=m, start_marker=m if both else None, dash=dash)


def mono(s, x, y, t, size=13, anchor="middle", color=INK, weight="normal"):
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-family="monospace" text-anchor="{anchor}" '
          f'fill="{color}" font-weight="{weight}" dominant-baseline="middle">{t}</text>')


# ------------------------------------------------------------------ 共通部品
def pins_of(kind, x, y, k, n=2):
    base = {"NAND": "AND", "NOR": "OR", "XNOR": "XOR"}.get(kind, kind)
    if base == "NOT":
        return [(x, y)]
    dx = 6 * k if base == "OR" else (4 * k if base == "XOR" else 0)
    if n == 3:
        return [(x + dx, y - 16 * k), (x + dx, y), (x + dx, y + 16 * k)]
    return [(x + dx, y - 12 * k), (x + dx, y + 12 * k)]


def g(s, kind, x, y, srcs, k=0.8, n=None):
    """ゲートを描き、srcs（入力元の座標）から入力ピンへ配線する。出力座標を返す。"""
    n = n or len(srcs)
    if n == 3:
        kk = k * 1.25
        o = gate(s, kind, x, y, scale=kk, inputs=False, label=False)
        pins = pins_of(kind, x, y, k, 3)
    else:
        o = gate(s, kind, x, y, scale=k, inputs=False, label=False)
        pins = pins_of(kind, x, y, k, n)
    for src, p in zip(srcs, pins):
        wire(s, src, p)
    return o


def wire(s, p, q, color=INK, xm=None):
    (x1, y1), (x2, y2) = p, q
    if abs(y1 - y2) < 0.5:
        s.line(x1, y1, x2, y2, w=2, color=color)
        return
    xm = xm if xm is not None else x2 - 14
    s.poly([(x1, y1), (xm, y1), (xm, y2), (x2, y2)], w=2, color=color)


def dot(s, x, y):
    s.circle(x, y, 3.5, fill=INK, stroke=INK, sw=1)


def label_in(s, x, y, t, color=INK):
    s.text(x - 6, y, t, size=14, anchor="end", weight="bold", color=color)


def label_out(s, x, y, t, color=INK):
    s.line(x, y, x + 20, y, w=2, color=color)
    s.text(x + 26, y, t, size=14, anchor="start", weight="bold", color=color)


def timing(s, x0, y0, rows, unit, rh=52, h=24, grid=None, marks=None, mark_y=None, lw=70):
    """rows: [(名前, [値…], 色)]。値は 0/1。grid: 縦の点線を引く位置（単位数）のリスト。"""
    n = max(len(v) for _, v, _ in rows)
    if grid:
        for gx in grid:
            s.line(x0 + gx * unit, y0 - 18, x0 + gx * unit, y0 + rh * len(rows) - 10, color="#cbd5e1", w=1, dash="3 4")
    if marks:
        for gx, t in marks:
            s.text(x0 + gx * unit, (mark_y or y0 - 26), t, size=11, color=MUTED)
    for r, (name, vals, col) in enumerate(rows):
        y = y0 + r * rh + h
        s.text(x0 - 12, y - h / 2, name, size=13, anchor="end", weight="bold", color=col)
        pts, prev = [], None
        for i, v in enumerate(vals):
            yy = y - h if v else y
            x = x0 + i * unit
            if prev is not None and prev != v:
                pts.append((x, y - h if prev else y))
            pts += [(x, yy), (x + unit, yy)]
            prev = v
        s.poly(pts, color=col, w=2.2)
    track(s, x0, x0 + n * unit, y0 + (len(rows) - 1) * rh + h)
    return x0 + n * unit


def state_diagram(s, nodes, edges, r=24, unused=()):
    for a, b, *opt in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        dash = "6 4" if (a in unused) else None
        col = RED if a in unused else INK
        if a == b:
            s.path(f"M{x1 - 10},{y1 - r + 2} C{x1 - 40},{y1 - r - 50} {x1 + 40},{y1 - r - 50} {x1 + 10},{y1 - r + 2}",
                   color=col, w=2, marker=MK[col], dash=dash)
            continue
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / L, dy / L
        bend = opt[0] if opt else 0
        sx, sy, ex, ey = x1 + ux * r, y1 + uy * r, x2 - ux * (r + 2), y2 - uy * (r + 2)
        if bend:
            mx, my = (sx + ex) / 2 - uy * bend, (sy + ey) / 2 + ux * bend
            s.path(f"M{sx},{sy} Q{mx},{my} {ex},{ey}", color=col, w=2, marker=MK[col], dash=dash)
        else:
            s.line(sx, sy, ex, ey, color=col, w=2, marker=MK[col], dash=dash)
    for k, (x, y) in nodes.items():
        un = k in unused
        s.circle(x, y, r, fill=LRED if un else LBLUE, stroke=RED if un else BLUE, sw=2)
        s.text(x, y + 1, k, size=14, weight="bold")


def ffbox(s, x, y, kind="JK", label=None, w=70, h=90):
    """左上 (x,y) の FF。ピン座標の辞書を返す。"""
    s.rect(x, y, w, h, fill="#fff", stroke=INK, sw=2)
    if label:
        s.text(x + w / 2, y - 10, label, size=12, weight="bold", color=MUTED)
    p = {}
    if kind == "JK":
        for t, yy in (("J", y + 20), ("K", y + 70)):
            s.text(x + 10, yy, t, size=12, anchor="start", weight="bold"); p[t] = (x, yy)
        s.poly([(x, y + 38), (x + 10, y + 45), (x, y + 52)], w=1.8)
        s.circle(x - 5, y + 45, 5, fill="#fff", stroke=INK, sw=1.8)
        p["CK"] = (x - 10, y + 45)
    else:
        s.text(x + 10, y + 25, "D", size=12, anchor="start", weight="bold"); p["D"] = (x, y + 25)
        s.poly([(x, y + 55), (x + 10, y + 62), (x, y + 69)], w=1.8)
        p["CK"] = (x, y + 62)
    s.text(x + w - 8, y + 20, "Q", size=12, anchor="end", weight="bold"); p["Q"] = (x + w, y + 20)
    s.text(x + w - 8, y + 70, "Q̄", size=12, anchor="end", weight="bold"); p["Qb"] = (x + w, y + 70)
    p["CLR"] = (x + w / 2, y + h)
    return p


def dip(s, x, y, name, top, bot, w=230, h=86, color="#374151", note=None):
    """14 ピン DIP。top：14→8 の信号名、bot：1→7 の信号名"""
    s.rect(x, y, w, h, fill=color, stroke=INK, sw=1.5, rx=6)
    s.path(f"M{x},{y + h / 2 - 12} A12,12 0 0 1 {x},{y + h / 2 + 12}", fill="#fff", color=INK, w=1.5)
    s.text(x + w / 2, y + h / 2, name, size=15, color="#fff", weight="bold")
    if note:
        s.text(x + w / 2, y + h / 2 + 20, note, size=10, color="#e5e7eb")
    pitch = w / 7
    for i in range(7):
        px = x + pitch * (i + 0.5)
        s.rect(px - 6, y + h, 12, 12, fill="#d1d5db", stroke=INK, sw=1)
        s.text(px, y + h + 22, str(i + 1), size=10, weight="bold")
        s.text(px, y + h + 37, bot[i], size=10, color=RED if bot[i] == "GND" else INK)
        s.rect(px - 6, y - 12, 12, 12, fill="#d1d5db", stroke=INK, sw=1)
        s.text(px, y - 22, str(14 - i), size=10, weight="bold")
        s.text(px, y - 37, top[i], size=10, color=RED if top[i] == "VCC" else INK)


# ------------------------------------------------------------------ 第3章（続き）
def dc12_shift():
    s = SVG(900, 400, "論理シフト")
    s.text(450, 26, "論理シフト：あふれたビットは消え、空いたビットは 0 で埋める", size=17, weight="bold")
    cw = 40
    for row, (title, src, dst, off, col, m) in enumerate((
            ("左へ 2 ビット（× 4）", "00011100", "01110000", -2, GREEN, "28 → 112"),
            ("右へ 2 ビット（÷ 4）", "00011100", "00000111", 2, ORANGE, "28 → 7"))):
        y = 75 + row * 160
        x0 = 250
        s.text(40, y + 17, title, size=14, anchor="start", weight="bold", color=col)
        bits(s, x0, y, src, cw=cw, ch=34, size=16)
        bits(s, x0, y + 85, dst, cw=cw, ch=34, size=16,
             colors=[LYEL if ((off < 0 and i >= 8 + off) or (off > 0 and i < off)) else "#fff" for i in range(8)])
        for i in range(8):
            j = i - off * -1 if False else i - (-off) if off < 0 else i + off
            j = i + off
            if 0 <= j < 8:
                arrow(s, x0 + i * cw + 20, y + 36, x0 + j * cw + 20, y + 83, color=col, w=1.4)
            else:
                xx = x0 + j * cw + 20
                arrow(s, x0 + i * cw + 20, y + 36, xx, y + 70, color=MUTED, w=1.2, dash="3 3")
                s.text(xx, y + 80, "×", size=16, color=RED, weight="bold")
        s.text(x0 + 8 * cw + 30, y + 17, "元の値", size=12, anchor="start", color=MUTED)
        s.text(x0 + 8 * cw + 30, y + 102, m, size=15, anchor="start", weight="bold", color=col)
    s.text(450, 385, "黄色：0 で埋めた桁　× ：あふれて消えた桁　n ビット左 ＝ 2ⁿ 倍、n ビット右 ＝ 1/2ⁿ 倍", size=12, color=MUTED)
    save(s, "dc12_shift.svg")


def dc13_serial():
    s = SVG(960, 330, "シリアル通信とシフトレジスタ")
    s.text(480, 26, "シリアル通信：8 本の並列データを 1 本の線で 1 ビットずつ送る", size=17, weight="bold")
    s.box(30, 80, 90, 180, "CPU", fill=LPURPLE, stroke=PURPLE, size=16, weight="bold")
    s.rect(170, 70, 150, 200, fill=LBLUE, stroke=BLUE, rx=6)
    s.text(245, 88, "PISO", size=13, weight="bold", color=BLUE)
    for i in range(8):
        y = 110 + i * 19
        arrow(s, 122, y, 168, y, color=INK, w=1.4)
        s.text(185, y, f"D{7 - i}", size=10, anchor="start")
    s.text(245, 290, "並列入力・直列出力", size=12, color=BLUE)
    s.rect(640, 70, 150, 200, fill=LGREEN, stroke=GREEN, rx=6)
    s.text(715, 88, "SIPO", size=13, weight="bold", color=GREEN)
    for i in range(8):
        y = 110 + i * 19
        arrow(s, 792, y, 838, y, color=INK, w=1.4)
        s.text(775, y, f"D{7 - i}", size=10, anchor="end")
    s.text(715, 290, "直列入力・並列出力", size=12, color=GREEN)
    s.box(840, 80, 90, 180, "CPU", fill=LPURPLE, stroke=PURPLE, size=16, weight="bold")
    arrow(s, 322, 200, 638, 200, color=RED, w=3)
    for i, b in enumerate("10110010"):
        s.box(345 + i * 34, 150, 28, 28, b, fill=LYEL, stroke=ORANGE, size=13, weight="bold", rx=4)
    s.text(480, 225, "シリアルライン（有線／無線）　D0（LSB）から順に送る", size=12, color=RED)
    arrow(s, 600, 120, 360, 120, color=MUTED, w=1.5)
    s.text(480, 108, "クロック CK・ストローブ STB で受け取りのタイミングをそろえる", size=11, color=MUTED)
    save(s, "dc13_serial.svg")


def dc14_sr_answer():
    s = SVG(960, 420, "シフトレジスタの確認問題（解答）")
    s.text(480, 26, "解答：クロックの立ち上がりごとにデータを取り込み、ストローブで確定", size=17, weight="bold")
    unit = 12
    D = [1, 1, 0, 0, 0, 1, 1, 0, 1, 1]
    n = 62
    ck = [1 if (i % 6) in (1, 2, 3) else 0 for i in range(n)]
    dat = [D[min(max((i + 2) // 6, 0), 9)] for i in range(n)]
    stb = [1 if 52 <= i < 56 else 0 for i in range(n)]
    x0, y0 = 120, 70
    timing(s, x0, y0, [("データ", dat, BLUE), ("ストローブ", stb, ORANGE), ("クロック", ck, INK)], unit,
           grid=[6 * k + 1 for k in range(10)])
    x0 = 120
    for k in range(10):
        x = x0 + (6 * k + 1) * unit
        s.text(x, 245, f"{k + 1}", size=11, color=MUTED)
        s.box(x - 13, 255, 26, 26, str(D[k]), fill=LYEL if k >= 1 and k <= 8 else LGRAY, stroke=ORANGE if 1 <= k <= 8 else MUTED,
              size=13, weight="bold", rx=4)
    s.text(x0 - 12, 268, "取り込む値", size=12, anchor="end", weight="bold")
    s.rect(x0 + 7 * unit - 20, 250, 48 * unit + 40, 36, stroke=RED, sw=2, dash="6 4", rx=6)
    s.text(x0 + 31 * unit, 302, "ストローブの直前に取り込んだ 8 ビット（2〜9 回目）", size=12, color=RED)
    s.text(40, 345, "レジスタは上位へシフトし、新しいビットが最下位に入る →", size=14, anchor="start")
    bits(s, 480, 330, "10001101", cw=34, ch=30, size=15)
    s.text(770, 345, "＝ 8D₍₁₆₎（イ）", size=16, anchor="start", weight="bold", color=PURPLE)
    s.text(480, 390, "1 回目の 1 は 9 ビット目になり、レジスタの外へ押し出される", size=12, color=MUTED)
    axis_bottom(s)
    save(s, "dc14_sr_answer.svg")


# ------------------------------------------------------------------ 第4・5章
def dc15_trainer():
    s = SVG(900, 470, "IC トレーナーの構成")
    s.text(450, 26, "IC トレーナー（CT-311S）のおもな機能（配置は模式図）", size=17, weight="bold")
    s.rect(30, 50, 840, 400, fill="#f8fafc", stroke=INK, sw=2, rx=12)
    s.rect(50, 70, 560, 230, fill="#fff", stroke=MUTED, sw=1.5, rx=6)
    s.text(330, 90, "② ブレッドボード（IC と配線を挿す）", size=13, weight="bold")
    for r in range(4):
        y = 115 + r * 46
        for c in range(40):
            s.circle(70 + c * 13, y, 2.2, fill="#cbd5e1", stroke="#cbd5e1", sw=0.5)
    s.rect(240, 160, 140, 40, fill="#374151", stroke=INK, rx=4); s.text(310, 180, "IC", size=12, color="#fff", weight="bold")
    s.box(630, 70, 220, 60, ["① 電源", "電池ボックス・DC ジャック・スイッチ"], fill=LRED, stroke=RED, size=12)
    s.box(630, 140, 220, 60, ["① 電源出力端子", "＋5 V・＋V（可変）・GND"], fill=LRED, stroke=RED, size=12)
    s.box(630, 210, 220, 90, ["⑧ 7 セグメント LED", "（NLED1・NLED2）", "⑨ スピーカ回路"], fill=LPURPLE, stroke=PURPLE, size=12)
    items = [("③ プッシュスイッチ", "P0〜P9（押す間だけ）", LBLUE, BLUE), ("④ データスイッチ", "S0〜S9（トグル）", LBLUE, BLUE),
             ("⑤ データ LED", "L0〜L9（H で点灯）", LGREEN, GREEN), ("⑥ パルス発生回路", "DA・DB（チャタリングなし）", LYEL, ORANGE),
             ("⑦ クロック発生回路", "CLK（周波数を切り替え）", LYEL, ORANGE)]
    for i, (a, b, f, c) in enumerate(items):
        x = 50 + i * 164
        s.box(x, 320, 154, 110, [a, b], fill=f, stroke=c, size=12)
    s.text(450, 462, "スイッチ・LED・クロックの端子からブレッドボードへジャンパ線で配線する", size=12, color=MUTED)
    save(s, "dc15_trainer.svg")


def mos(s, x, y, ch, color=INK):
    """MOSFET を簡略化して描く。x,y：ゲート端。ch="P"/"N"。ドレイン上下の座標を返す"""
    s.line(x, y, x + 14, y, w=2, color=color)
    if ch == "P":
        s.circle(x + 18, y, 4, fill="#fff", stroke=color, sw=1.8)
        gx = x + 22
    else:
        s.line(x + 14, y, x + 22, y, w=2, color=color)
        gx = x + 22
    s.line(gx, y - 14, gx, y + 14, w=2.2, color=color)
    s.line(gx + 6, y - 16, gx + 6, y + 16, w=2.2, color=color)
    s.line(gx + 6, y - 12, gx + 24, y - 12, w=2, color=color)
    s.line(gx + 6, y + 12, gx + 24, y + 12, w=2, color=color)
    return (gx + 24, y - 12), (gx + 24, y + 12)


def dc16_cmos():
    s = SVG(980, 420, "CMOS の NOT・NAND・NOR")
    s.text(490, 26, "CMOS の論理回路：P-ch（上）と N-ch（下）の MOSFET を組み合わせる", size=17, weight="bold")
    # NOT
    x = 90
    s.text(x + 60, 60, "NOT", size=15, weight="bold", color=BLUE)
    s.text(x + 60, 80, "VDD", size=11, color=RED); s.line(x + 60, 88, x + 60, 113)
    a, b = mos(s, x + 14, 125, "P", BLUE)
    c, d = mos(s, x + 14, 245, "N", GREEN)
    s.line(x + 60, 113, a[0], 113); s.line(a[0], 113, a[0], a[1])
    s.line(b[0], b[1], c[0], c[1]); dot(s, b[0], 185)
    s.line(b[0], 185, x + 130, 185); s.text(x + 136, 185, "Out", size=12, anchor="start", weight="bold")
    s.line(d[0], d[1], d[0], 300); s.gnd(d[0], 300)
    s.line(x - 20, 185, x + 14, 185); s.line(x + 14, 125, x + 14, 245); dot(s, x + 14, 185)
    s.text(x - 26, 185, "In", size=12, anchor="end", weight="bold")
    s.box(x - 30, 330, 200, 70, ["In ＝ L → 上が ON → Out ＝ H", "In ＝ H → 下が ON → Out ＝ L"], fill=LGRAY, stroke=MUTED, size=11)
    # NAND & NOR as block descriptions
    for i, (t, up, dn, memo) in enumerate((("NAND", "並列", "直列", ["A・B が両方 H のときだけ", "下の直列が ON → Out ＝ L"]),
                                          ("NOR", "直列", "並列", ["A か B が H なら", "下の並列が ON → Out ＝ L"]))):
        x = 400 + i * 300
        s.text(x + 90, 60, t, size=15, weight="bold", color=BLUE)
        s.text(x + 90, 80, "VDD", size=11, color=RED)
        s.rect(x + 20, 95, 140, 80, fill=LBLUE, stroke=BLUE, rx=8)
        s.text(x + 90, 125, f"P-ch × 2", size=13, weight="bold"); s.text(x + 90, 150, f"（{up}）", size=13, color=BLUE)
        s.line(x + 90, 175, x + 90, 205); dot(s, x + 90, 190)
        s.line(x + 90, 190, x + 200, 190); s.text(x + 206, 190, "Out", size=12, anchor="start", weight="bold")
        s.rect(x + 20, 205, 140, 80, fill=LGREEN, stroke=GREEN, rx=8)
        s.text(x + 90, 235, f"N-ch × 2", size=13, weight="bold"); s.text(x + 90, 260, f"（{dn}）", size=13, color=GREEN)
        s.line(x + 90, 285, x + 90, 300); s.gnd(x + 90, 300)
        s.text(x + 10, 140, "A, B →", size=12, anchor="end"); s.text(x + 10, 250, "A, B →", size=12, anchor="end")
        s.box(x, 330, 200, 70, memo, fill=LGRAY, stroke=MUTED, size=11)
    save(s, "dc16_cmos.svg")


def dc17_levels():
    s = SVG(900, 420, "TTL と CMOS の電圧レベル")
    s.text(450, 26, "入出力の電圧レベル：VOH ≧ VIH、VOL ≦ VIL なら正しく伝わる", size=17, weight="bold")
    fams = [("5 V TTL", 5.0, 2.4, 2.0, 0.8, 0.4), ("5 V CMOS（HC）", 5.0, 4.44, 3.5, 1.5, 0.5),
            ("3.3 V LVTTL", 3.3, 2.4, 2.0, 0.8, 0.4)]
    y0, sc = 360, 58
    for i, (n, vcc, voh, vih, vil, vol) in enumerate(fams):
        x = 110 + i * 270
        s.rect(x, y0 - vcc * sc, 46, vcc * sc, fill="#fff", stroke=INK, sw=1.5)
        s.rect(x, y0 - vcc * sc, 46, (vcc - vih) * sc, fill=LRED, stroke="none")
        s.rect(x, y0 - vil * sc, 46, vil * sc, fill=LBLUE, stroke="none")
        s.rect(x, y0 - vih * sc, 46, (vih - vil) * sc, fill=LGRAY, stroke="none")
        s.rect(x, y0 - vcc * sc, 46, vcc * sc, stroke=INK, sw=1.5)
        for v, t, c in ((vcc, "VCC", INK), (voh, "VOH", RED), (vih, "VIH", RED), (vil, "VIL", BLUE), (vol, "VOL", BLUE)):
            yy = y0 - v * sc
            s.line(x - 6, yy, x + 52, yy, w=1.2, color=c, dash=None if t == "VCC" else "4 3")
            s.text(x - 10, yy, f"{v}", size=11, anchor="end", color=c)
            s.text(x + 58, yy, t, size=11, anchor="start", color=c, weight="bold")
        s.text(x + 23, y0 + 20, n, size=13, weight="bold")
        s.text(x + 23, y0 - 3, "0", size=10, color=MUTED)
    s.box(560, 60, 320, 70, ["赤：H と判定される範囲（VIH 以上）", "青：L と判定される範囲（VIL 以下）", "灰：不定（使わない）"],
          fill="#fff", stroke=MUTED, size=12)
    s.text(450, 405, "例：TTL の出力（H は 2.4 V 以上）を 5 V CMOS の入力（H は 3.5 V 以上）につなぐと H と認識されないことがある", size=11, color=MUTED)
    save(s, "dc17_levels.svg")


def dc18_pinouts():
    s = SVG(1000, 560, "実験で使うゲート IC のピン配置")
    s.text(500, 26, "実験で使うゲート IC のピン配置（上から見た図、7 番 GND・14 番 VCC）", size=17, weight="bold")
    chips = [("74HC08", "AND × 4", ["VCC", "4B", "4A", "4Y", "3B", "3A", "3Y"], ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND"]),
             ("74HC32", "OR × 4", ["VCC", "4B", "4A", "4Y", "3B", "3A", "3Y"], ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND"]),
             ("74HC04", "NOT × 6", ["VCC", "6A", "6Y", "5A", "5Y", "4A", "4Y"], ["1A", "1Y", "2A", "2Y", "3A", "3Y", "GND"]),
             ("74HC10", "3 入力 NAND × 3", ["VCC", "1C", "1Y", "3C", "3B", "3A", "3Y"], ["1A", "1B", "2A", "2B", "2C", "2Y", "GND"]),
             ("74HC02", "NOR × 4（向き注意）", ["VCC", "4Y", "4B", "4A", "3Y", "3B", "3A"], ["1Y", "1A", "1B", "2Y", "2A", "2B", "GND"]),
             ("74HC00", "NAND × 4", ["VCC", "4B", "4A", "4Y", "3B", "3A", "3Y"], ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND"])]
    for i, (n, memo, top, bot) in enumerate(chips):
        x = 50 + (i % 3) * 320
        y = 110 + (i // 3) * 230
        dip(s, x, y, n, top, bot, note=memo, color="#7c2d12" if n == "74HC02" else "#374151")
    s.text(500, 545, "74HC02 だけは 1 番が出力（1Y）。入力と出力の位置がほかと逆なので配線に注意", size=13, color=RED, weight="bold")
    save(s, "dc18_pinouts.svg")


def dc19_wiring():
    s = SVG(900, 380, "74HC08 の配線（AND 回路の実験）")
    s.text(450, 26, "6.1 AND 回路の配線：VCC・GND をつなぎ、スイッチを入力、LED を出力に", size=17, weight="bold")
    pitch = 230 / 7
    px = lambda i: 330 + pitch * (i + 0.5)
    s.line(px(0), 70, px(0), 138, color=RED, w=2.5); s.text(px(0), 62, "＋5 V", size=13, color=RED, weight="bold")
    for i, (lab, col, yy) in enumerate((("S1（A）", BLUE, 320), ("S0（B）", BLUE, 345))):
        s.poly([(px(i), 248), (px(i), yy), (160, yy)], color=col, w=2.5)
        s.text(150, yy, lab, size=13, anchor="end", weight="bold", color=col)
    s.poly([(px(2), 248), (px(2), 300), (720, 300)], color=GREEN, w=2.5)
    s.text(730, 300, "L0（Y）", size=13, anchor="start", weight="bold", color=GREEN)
    s.poly([(px(6), 248), (px(6), 280), (620, 280), (620, 288)], color=INK, w=2.5); s.gnd(620, 290)
    s.text(640, 276, "GND", size=12, anchor="start", weight="bold")
    for i in range(7):
        s.rect(px(i) - 13, 260, 26, 30, fill="#fff", stroke="none")
    for i in range(1, 7):
        s.rect(px(i) - 13, 100, 26, 26, fill="#fff", stroke="none")
    dip(s, 330, 150, "74HC08", ["VCC", "4B", "4A", "4Y", "3B", "3A", "3Y"], ["1A", "1B", "1Y", "2A", "2B", "2Y", "GND"])
    s.box(620, 70, 260, 110, ["① 14 番 → ＋5 V、7 番 → GND", "② 1 番 → S1、2 番 → S0", "③ 3 番 → L0", "④ 電源を入れてスイッチを操作"],
          fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc19_wiring.svg")


# ------------------------------------------------------------------ 第6・7章：回路設計の解答
def dc20_designs():
    s = SVG(980, 400, "ゲートの組み合わせ（6.7〜6.9 の解答例）")
    s.text(490, 26, "解答例：2 入力ゲートを組み合わせて多入力・別の論理を作る", size=17, weight="bold")
    # 4 入力 OR
    s.text(160, 60, "6.7 4 入力 OR（74HC32 × 3 回路）", size=13, weight="bold", color=BLUE)
    ins = {n: (40, y) for n, y in zip("ABCD", (110, 140, 220, 250))}
    for n, p in ins.items():
        label_in(s, *p, n)
    o1 = g(s, "OR", 110, 125, [ins["A"], ins["B"]])
    o2 = g(s, "OR", 110, 235, [ins["C"], ins["D"]])
    o3 = g(s, "OR", 210, 180, [o1, o2])
    label_out(s, *o3, "f")
    s.text(160, 300, "f ＝ (A＋B)＋(C＋D)", size=13, weight="bold")
    # NAND = AND + NOT
    s.text(490, 60, "6.8 NAND（74HC08 ＋ 74HC04）", size=13, weight="bold", color=BLUE)
    a, b = (390, 160), (390, 190)
    label_in(s, *a, "A"); label_in(s, *b, "B")
    o = g(s, "AND", 450, 175, [a, b])
    o = g(s, "NOT", 530, 175, [o])
    label_out(s, *o, "f")
    s.text(490, 300, "f ＝ (A・B) の否定", size=13, weight="bold")
    # 3 input NOR
    s.text(820, 60, "6.9 3 入力 NOR（74HC32 ＋ 74HC04）", size=13, weight="bold", color=BLUE)
    a, b, c = (690, 130), (690, 160), (690, 230)
    for n, p in zip("ABC", (a, b, c)):
        label_in(s, *p, n)
    o1 = g(s, "OR", 750, 145, [a, b])
    o2 = g(s, "OR", 830, 190, [o1, c])
    o3 = g(s, "NOT", 900, 190, [o2], k=0.6)
    label_out(s, *o3, "f")
    s.text(820, 300, "f ＝ (A＋B＋C) の否定", size=13, weight="bold")
    s.text(490, 360, "74HC02（NOR）を使うなら：NOR(A,B) → NOT → NOR(…, C) でも 3 入力 NOR になる", size=12, color=MUTED)
    save(s, "dc20_designs.svg")


def dc21_combo():
    s = SVG(980, 380, "組み合わせ回路（7.1・7.2 の解答例）")
    s.text(490, 26, "解答例：f ＝ A・B ＋ B・C・D と XOR（不一致回路）", size=17, weight="bold")
    s.text(230, 60, "7.1 f ＝ A・B ＋ B・C・D", size=13, weight="bold", color=BLUE)
    A, B, C, D = (50, 100), (50, 150), (50, 210), (50, 260)
    for n, p in zip("ABCD", (A, B, C, D)):
        label_in(s, *p, n)
    s.line(50, 150, 110, 150, w=2); dot(s, 110, 150)
    o1 = g(s, "AND", 150, 112, [A, (110, 150)])
    o2 = g(s, "AND", 150, 200, [(110, 150), C])
    o3 = g(s, "AND", 250, 240, [o2, D])
    o4 = g(s, "OR", 360, 170, [o1, o3])
    label_out(s, *o4, "f")
    s.text(230, 320, "74HC08 × 3 回路 ＋ 74HC32 × 1 回路", size=12, color=MUTED)
    s.text(230, 345, "B・C・D は 2 入力 AND を 2 段にして作る", size=12, color=MUTED)
    x0 = 560
    s.text(760, 60, "7.2 XOR：f ＝ A・B̄ ＋ Ā・B", size=13, weight="bold", color=BLUE)
    label_in(s, x0, 100, "A"); label_in(s, x0, 250, "B")
    s.line(x0, 100, x0 + 125, 100, w=2); s.line(x0, 250, x0 + 105, 250, w=2)
    dot(s, x0 + 25, 100); dot(s, x0 + 25, 250)
    s.poly([(x0 + 25, 100), (x0 + 25, 140), (x0 + 45, 140)], w=2)
    s.poly([(x0 + 25, 250), (x0 + 25, 210), (x0 + 45, 210)], w=2)
    na = gate(s, "NOT", x0 + 45, 140, scale=0.6, inputs=False, label=False)
    nb = gate(s, "NOT", x0 + 45, 210, scale=0.6, inputs=False, label=False)
    k = 0.8
    gate(s, "AND", x0 + 150, 125, scale=k, inputs=False, label=False)
    gate(s, "AND", x0 + 150, 225, scale=k, inputs=False, label=False)
    wire(s, (x0 + 125, 100), (x0 + 150, 125 - 12 * k), xm=x0 + 125)
    wire(s, nb, (x0 + 150, 125 + 12 * k), xm=x0 + 115)
    wire(s, na, (x0 + 150, 225 - 12 * k), xm=x0 + 132)
    wire(s, (x0 + 105, 250), (x0 + 150, 225 + 12 * k), xm=x0 + 105)
    o = g(s, "OR", x0 + 250, 175, [(x0 + 150 + 40, 125), (x0 + 150 + 40, 225)])
    label_out(s, *o, "f")
    s.text(x0 + 70, 128, "Ā", size=12, color=MUTED); s.text(x0 + 70, 228, "B̄", size=12, color=MUTED)
    s.text(760, 320, "74HC04 ＋ 74HC08 × 2 ＋ 74HC32 × 1", size=12, color=MUTED)
    save(s, "dc21_combo.svg")


def dc22_demorgan():
    s = SVG(980, 340, "ド・モルガンの定理を回路で確かめる")
    s.text(490, 26, "ド・モルガンの定理：左辺と右辺の回路は同じ真理値表になる", size=17, weight="bold")
    panels = [("7.4", "NAND", "OR", "f1 ＝ (A・B) の否定", "f2 ＝ Ā ＋ B̄"), ("7.5", "NOR", "AND", "f1 ＝ (A＋B) の否定", "f2 ＝ Ā・B̄")]
    for i, (no, g1, g2, t1, t2) in enumerate(panels):
        x0 = 40 + i * 480
        s.text(x0 + 200, 60, f"{no}", size=14, weight="bold", color=BLUE)
        A, B = (x0 + 40, 110), (x0 + 40, 140)
        label_in(s, *A, "A"); label_in(s, *B, "B")
        o = g(s, g1, x0 + 100, 125, [A, B])
        label_out(s, *o, "f1")
        s.text(x0 + 110, 180, t1, size=12)
        A, B = (x0 + 240, 110), (x0 + 240, 150)
        label_in(s, *A, "A"); label_in(s, *B, "B")
        na = g(s, "NOT", x0 + 280, 110, [A], k=0.55)
        nb = g(s, "NOT", x0 + 280, 150, [B], k=0.55)
        o = g(s, g2, x0 + 350, 130, [na, nb])
        label_out(s, *o, "f2")
        s.text(x0 + 330, 180, t2, size=12)
        rows = [("A B", "f1", "f2")] + [(f"{a} {b}", str(v), str(v)) for (a, b), v in
                                        zip(((0, 0), (0, 1), (1, 0), (1, 1)), ((1, 1, 1, 0) if g1 == "NAND" else (1, 0, 0, 0)))]
        for r, row in enumerate(rows):
            for c, t in enumerate(row):
                s.rect(x0 + 110 + c * 70, 205 + r * 24, 70, 24, fill=LGRAY if r == 0 else (LYEL if c else "#fff"), stroke=INK, sw=1)
                s.text(x0 + 145 + c * 70, 217 + r * 24, t, size=12, weight="bold" if r == 0 else "normal")
    save(s, "dc22_demorgan.svg")


def kmap(s, x, y, title, rows_lbl, cols_lbl, vals, rv, cv, groups=(), cw=44):
    s.text(x + (len(cols_lbl) + 1) * cw / 2, y - 14, title, size=13, weight="bold", color=BLUE)
    s.rect(x, y, cw, cw, fill=LGRAY, stroke=INK, sw=1)
    s.line(x, y, x + cw, y + cw, w=1)
    s.text(x + cw - 8, y + 12, cv, size=10, anchor="end"); s.text(x + 6, y + cw - 10, rv, size=10, anchor="start")
    for j, c in enumerate(cols_lbl):
        s.rect(x + (j + 1) * cw, y, cw, cw, fill=LGRAY, stroke=INK, sw=1)
        s.text(x + (j + 1.5) * cw, y + cw / 2, c, size=12, weight="bold")
    for i, r in enumerate(rows_lbl):
        s.rect(x, y + (i + 1) * cw, cw, cw, fill=LGRAY, stroke=INK, sw=1)
        s.text(x + cw / 2, y + (i + 1.5) * cw, r, size=12, weight="bold")
        for j in range(len(cols_lbl)):
            v = vals[i][j]
            s.rect(x + (j + 1) * cw, y + (i + 1) * cw, cw, cw, fill="#fff", stroke=INK, sw=1)
            s.text(x + (j + 1.5) * cw, y + (i + 1.5) * cw, v, size=14, weight="bold" if v == "1" else "normal",
                   color=INK if v == "1" else MUTED)
    cols = [RED, GREEN, ORANGE, PURPLE, BLUE, TEAL]
    for k, (r0, c0, nr, nc) in enumerate(groups):
        s.rect(x + (c0 + 1) * cw + 4, y + (r0 + 1) * cw + 4, nc * cw - 8, nr * cw - 8, stroke=cols[k % 6], sw=2.4, rx=12)


def dc23_kmaps():
    s = SVG(980, 360, "カルノー図（7.6・7.7 の解答）")
    s.text(490, 26, "カルノー図：隣り合う 1 を 2・4・8 個の長方形で囲むと式が簡単になる", size=17, weight="bold")
    order = ["00", "01", "11", "10"]
    def f(a, b, c, d): return int((a and (b or c or d)) or (b and c and d))
    vals = [[str(f(int(ab[0]), int(ab[1]), int(cd[0]), int(cd[1]))) for cd in order] for ab in order]
    kmap(s, 40, 80, "7.6 決裁 f", order, order, vals, "AB", "CD",
         groups=[(2, 0, 2, 4), (2, 1, 2, 2), (1, 2, 2, 1), (2, 2, 2, 2)])
    s.text(150, 330, "f ＝ AB ＋ AC ＋ AD ＋ BCD", size=14, weight="bold", color=PURPLE)
    cols3 = ["0", "1"]
    X = [[str(int(a and b and not c)) for c in (0, 1)] for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))]
    Y = [[str(int((a and b) or (a and not c) or (b and not c))) for c in (0, 1)] for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))]
    kmap(s, 380, 80, "7.7 X", order, cols3, X, "AB", "C", groups=[(2, 0, 1, 1)])
    s.text(450, 330, "X ＝ A・B・C̄", size=14, weight="bold", color=PURPLE)
    kmap(s, 600, 80, "7.7 Y", order, cols3, Y, "AB", "C", groups=[(1, 0, 2, 1), (2, 0, 2, 1), (2, 0, 1, 2)])
    s.text(680, 330, "Y ＝ AB ＋ AC̄ ＋ BC̄", size=14, weight="bold", color=PURPLE)
    s.box(790, 90, 170, 190, ["囲み方のルール", "・1 を全部囲む", "・大きく囲む", "・端どうしもつながる", "・重なってもよい"],
          fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc23_kmaps.svg")


def bus_inputs(s, names, x0, ytop, ybot, gap=22):
    xs = {}
    for i, n in enumerate(names):
        x = x0 + i * gap
        s.text(x, ytop - 12, n, size=13, weight="bold")
        s.line(x, ytop, x, ybot, w=2)
        xs[n] = x
    return xs


def tap(s, x, y):
    dot(s, x, y)
    return (x, y)


def dc24_vote():
    s = SVG(980, 440, "決裁回路と結婚回路（解答例）")
    s.text(490, 26, "解答例：多数決型の論理回路（縦線から必要な信号を取り出す）", size=17, weight="bold")
    s.text(240, 60, "7.6 f ＝ A(B＋C＋D) ＋ BCD", size=13, weight="bold", color=BLUE)
    X = bus_inputs(s, "ABCD", 50, 95, 400)
    k = 0.8
    o1 = g(s, "OR", 170, 130, [tap(s, X["B"], 120), tap(s, X["C"], 140)], k=k)
    o2 = g(s, "OR", 250, 150, [o1, tap(s, X["D"], 170)], k=k)
    o3 = g(s, "AND", 330, 120, [tap(s, X["A"], 110), o2], k=k)
    a1 = g(s, "AND", 170, 280, [tap(s, X["B"], 270), tap(s, X["C"], 290)], k=k)
    a2 = g(s, "AND", 250, 300, [a1, tap(s, X["D"], 320)], k=k)
    o4 = g(s, "OR", 380, 210, [o3, a2], k=k)
    label_out(s, *o4, "f")
    s.text(240, 420, "上：A・(B＋C＋D)　下：B・C・D", size=12, color=MUTED)
    s.text(720, 60, "7.7 X ＝ A・B・C̄、Y ＝ AB ＋ AC̄ ＋ BC̄", size=13, weight="bold", color=BLUE)
    X = bus_inputs(s, "ABC", 540, 95, 400)
    s.text(606, 83, "C̄", size=13, weight="bold", color=GREEN)
    nc = gate(s, "NOT", 600, 380, scale=0.5, inputs=False, label=False)
    s.poly([(X["C"], 400), (X["C"], 410), (585, 410), (585, 380), (600, 380)], w=2)
    s.poly([nc, (nc[0] + 6, 380), (nc[0] + 6, 95)], w=2, color=GREEN)
    xc = nc[0] + 6
    a = g(s, "AND", 680, 120, [tap(s, X["A"], 110), tap(s, X["B"], 130)], k=k)
    x1 = g(s, "AND", 760, 135, [a, tap(s, xc, 145)], k=k)
    label_out(s, *x1, "X")
    b1 = g(s, "AND", 680, 210, [tap(s, X["A"], 200), tap(s, X["B"], 220)], k=k)
    b2 = g(s, "AND", 680, 270, [tap(s, X["A"], 260), tap(s, xc, 280)], k=k)
    b3 = g(s, "AND", 680, 330, [tap(s, X["B"], 320), tap(s, xc, 340)], k=k)
    y1 = g(s, "OR", 770, 240, [b1, b2], k=k)
    y2 = g(s, "OR", 850, 285, [y1, b3], k=k)
    label_out(s, *y2, "Y")
    save(s, "dc24_vote.svg")


# ------------------------------------------------------------------ 第8章
def dc25_schmitt():
    s = SVG(980, 400, "シュミットトリガと普通のインバータ")
    s.text(490, 26, "三角波を入れたときの出力（74HC14：シュミット、74HC04：普通）", size=17, weight="bold")
    x0, y0, W = 60, 90, 520
    s.text(x0, 60, "時間波形", size=13, anchor="start", weight="bold")
    def tri(t):  # 0..1 周期 → 0..5 V
        t = t % 1
        return 10 * t if t < 0.5 else 10 * (1 - t)
    vy = lambda v, base: base - v * 14
    pts = [(x0 + i, vy(tri(i / 260), 170)) for i in range(W)]
    s.poly(pts, color=BLUE, w=2)
    s.text(x0 - 8, 130, "入力", size=12, anchor="end", color=BLUE, weight="bold")
    for v, t, c in ((2.7, "VT＋ ≒ 2.7 V", RED), (1.6, "VT− ≒ 1.6 V", GREEN), (2.5, "", MUTED)):
        if t:
            s.line(x0, vy(v, 170), x0 + W, vy(v, 170), color=c, dash="5 4", w=1.2)
            s.text(x0 + W + 6, vy(v, 170), t, size=11, anchor="start", color=c)
    # outputs
    for row, (name, hi, lo, col) in enumerate((("74HC14", 2.7, 1.6, PURPLE), ("74HC04", 2.5, 2.5, ORANGE))):
        base = 250 + row * 70
        out, st = [], 1
        for i in range(W):
            v = tri(i / 260)
            if v >= hi: st = 0
            if v <= lo: st = 1
            out.append(st)
        p, prev = [], None
        for i, v in enumerate(out):
            yy = base - 30 if v else base
            if prev is not None and prev != v:
                p.append((x0 + i, base - 30 if prev else base))
            p.append((x0 + i, yy)); prev = v
        s.poly(p, color=col, w=2)
        s.text(x0 - 8, base - 15, name, size=12, anchor="end", color=col, weight="bold")
    s.text(x0 + W / 2, 375, "74HC04 はしきい値付近のノイズで出力が何度も反転しやすい。74HC14 は幅（ヒステリシス）があるので 1 回だけ切り替わる",
           size=11, color=MUTED)
    # XY
    gx, gy, gs = 720, 90, 220
    s.rect(gx, gy, gs, gs, fill="#fff", stroke=INK)
    s.text(gx + gs / 2, gy - 12, "XY 表示（74HC14 の入出力伝達特性）", size=12, weight="bold")
    X = lambda v: gx + v / 5 * gs
    Y = lambda v: gy + gs - v / 5 * gs
    s.poly([(X(0), Y(5)), (X(2.7), Y(5))], color=PURPLE, w=2.5)
    s.poly([(X(1.6), Y(0)), (X(5), Y(0))], color=PURPLE, w=2.5)
    arrow(s, X(2.7), Y(5), X(2.7), Y(0) - 4, color=PURPLE, w=2.2)
    arrow(s, X(1.6), Y(0), X(1.6), Y(5) + 4, color=PURPLE, w=2.2)
    s.text(gx + gs / 2, gy + gs + 18, "入力 [V]（CH1）", size=11)
    s.text(gx - 10, gy + gs / 2, "出力", size=11, anchor="end")
    s.text(X(2.7) + 4, Y(2.5), "上昇時", size=10, anchor="start", color=PURPLE)
    s.text(X(1.6) - 4, Y(2.5), "下降時", size=10, anchor="end", color=PURPLE)
    save(s, "dc25_schmitt.svg")


def dc26_osc():
    s = SVG(980, 330, "水晶発振回路")
    s.text(490, 26, "水晶発振回路：インバータの帰還に水晶振動子を入れて、決まった周波数で発振させる", size=16, weight="bold")
    # TTL type
    s.text(230, 60, "8.4 TTL 型（74LS04 × 3、1 MHz）", size=13, weight="bold", color=BLUE)
    y = 160
    s.resistor(80, y, vertical=False, length=40, width=14, label="220")
    s.line(40, y, 60, y); s.line(100, y, 120, y); dot(s, 120, y)
    g1 = gate(s, "NOT", 125, y, scale=0.6, inputs=False, label=False); s.line(120, y, 125, y)
    s.line(g1[0], y, 190, y); dot(s, 190, y)
    s.poly([(120, y), (120, 110), (140, 110)]); s.resistor(155, 110, vertical=False, length=30, width=12, label="560")
    s.poly([(170, 110), (190, 110), (190, y)])
    s.resistor(220, y, vertical=False, length=40, width=14, label="220"); s.line(190, y, 200, y); s.line(240, y, 260, y); dot(s, 260, y)
    g2 = gate(s, "NOT", 265, y, scale=0.6, inputs=False, label=False); s.line(260, y, 265, y)
    s.line(g2[0], y, 330, y); dot(s, 330, y)
    s.poly([(260, y), (260, 110), (280, 110)]); s.resistor(295, 110, vertical=False, length=30, width=12, label="1.8k")
    s.poly([(310, 110), (330, 110), (330, y)])
    g3 = gate(s, "NOT", 340, y, scale=0.6, inputs=False, label=False); s.line(330, y, 340, y)
    label_out(s, g3[0], y, "Out")
    s.poly([(40, y), (40, 230), (170, 230)]); s.poly([(190, 230), (330, 230), (330, y)])
    s.rect(172, 220, 16, 20, fill=LYEL, stroke=INK, sw=1.5); s.text(180, 255, "水晶 1 MHz", size=11)
    s.text(230, 290, "周期 T ＝ 1 ÷ 1 MHz ＝ 1 μs", size=13, weight="bold", color=PURPLE)
    # CMOS type
    x0 = 560
    s.text(x0 + 180, 60, "8.5 CMOS 型（74HCU04 × 2、10 MHz）", size=13, weight="bold", color=BLUE)
    y = 160
    s.line(x0 + 40, y, x0 + 70, y); dot(s, x0 + 50, y)
    g1 = gate(s, "NOT", x0 + 70, y, scale=0.6, inputs=False, label=False)
    s.line(g1[0], y, x0 + 160, y); dot(s, x0 + 150, y)
    g2 = gate(s, "NOT", x0 + 160, y, scale=0.6, inputs=False, label=False)
    label_out(s, g2[0], y, "Out")
    s.poly([(x0 + 50, y), (x0 + 50, 105), (x0 + 85, 105)]); s.resistor(x0 + 100, 105, vertical=False, length=30, width=12, label="1 MΩ")
    s.poly([(x0 + 115, 105), (x0 + 150, 105), (x0 + 150, y)])
    s.poly([(x0 + 50, y), (x0 + 50, 215), (x0 + 92, 215)]); s.poly([(x0 + 108, 215), (x0 + 150, 215), (x0 + 150, y)])
    s.rect(x0 + 92, 205, 16, 20, fill=LYEL, stroke=INK, sw=1.5); s.text(x0 + 100, 192, "水晶 10 MHz", size=11)
    for xx in (x0 + 50, x0 + 150):
        s.line(xx, 215, xx, 235); s.capacitor(xx, 245); s.line(xx, 253, xx, 262); s.gnd(xx, 262)
    s.text(x0 + 180, 290, "周期 T ＝ 1 ÷ 10 MHz ＝ 100 ns", size=13, weight="bold", color=PURPLE)
    s.text(x0 + 260, 230, "1 MΩ：バイアス抵抗", size=11, anchor="start", color=MUTED)
    s.text(x0 + 260, 250, "C：負荷容量（数十 pF）", size=11, anchor="start", color=MUTED)
    save(s, "dc26_osc.svg")


def dc27_relay():
    s = SVG(980, 420, "オープンコレクタでリレーを駆動")
    s.text(490, 26, "オープンコレクタ出力でリレー（24 V）を駆動し、ベルトコンベヤを正転・逆転", size=16, weight="bold")
    A, B = (50, 140), (50, 240)
    label_in(s, *A, "A"); label_in(s, *B, "B")
    na = g(s, "NOT", 100, 190, [(80, 190)], k=0.55)
    nb = g(s, "NOT", 100, 290, [(80, 290)], k=0.55)
    s.poly([(50, 140), (80, 140), (80, 190)]); s.poly([(50, 240), (70, 240), (70, 290), (80, 290)]); s.items.pop()
    s.poly([(50, 240), (80, 240), (80, 290)])
    f = g(s, "AND", 190, 150, [(150, 138), nb], k=0.7)
    s.line(50, 140, 150, 140); s.line(150, 140, 150, 138)
    r = g(s, "AND", 190, 250, [na, (160, 262)], k=0.7)
    s.poly([(80, 240), (160, 240), (160, 262)])
    for (ox, oy), name, col, dx in ((f, "正転", GREEN, 0), (r, "逆転", ORANGE, 230)):
        o = g(s, "NOT", ox + 40, oy, [(ox, oy)], k=0.55)
        s.text(ox + 60, oy - 26, "74LS06", size=10, color=MUTED)
        x = o[0] + 40 + dx
        s.line(o[0], oy, x + 100, oy, w=2)
        s.line(x + 100, oy, x + 100, oy - 30)
        s.rect(x + 85, oy - 75, 30, 45, fill=LYEL, stroke=INK, sw=2)
        s.text(x + 100, oy - 52, "RY", size=11, weight="bold")
        s.line(x + 100, oy - 75, x + 100, oy - 95)
        s.text(x + 100, oy - 105, "＋24 V", size=11, color=RED, weight="bold")
        s.line(x + 135, oy - 85, x + 135, oy - 20, w=1.5)
        s.poly([(x + 128, oy - 45), (x + 142, oy - 45), (x + 135, oy - 58)], close=True, fill="#fff", color=INK, w=1.5)
        s.line(x + 128, oy - 58, x + 142, oy - 58, w=1.5)
        s.line(x + 100, oy - 85, x + 135, oy - 85, w=1.5); s.line(x + 100, oy - 20, x + 135, oy - 20, w=1.5)
        s.text(x + 150, oy - 50, "D（逆起電力の吸収）", size=10, anchor="start", color=MUTED)
        s.text(x + 100, oy + 18, f"{name}リレー", size=12, weight="bold", color=col)
    s.box(650, 290, 310, 110, ["A B　動作", "0 0　停止　　0 1　逆転", "1 0　正転　　1 1　停止",
                               "正転 ＝ A・B̄、逆転 ＝ Ā・B"], fill=LGRAY, stroke=MUTED, size=12)
    s.text(320, 395, "06 は反転出力：入力 H → 出力 L（トランジスタ ON）→ コイルに電流 → リレー ON", size=12, color=MUTED)
    save(s, "dc27_relay.svg")


SEG = {"a": ((6, 0), (26, 0)), "b": ((32, 4), (32, 26)), "c": ((32, 34), (32, 56)), "d": ((6, 60), (26, 60)),
       "e": ((0, 34), (0, 56)), "f": ((0, 4), (0, 26)), "g": ((6, 30), (26, 30))}


def seg7(s, x, y, on, k=1.0, col=RED):
    for n, ((x1, y1), (x2, y2)) in SEG.items():
        s.line(x + x1 * k, y + y1 * k, x + x2 * k, y + y2 * k, color=col if n in on else "#f1f5f9", w=5 * k)


def dc28_7seg():
    s = SVG(980, 400, "7 セグメント LED の表示パターン")
    s.text(490, 26, "7 セグメント LED：a〜g の点灯の組み合わせで数字を表す", size=17, weight="bold")
    seg7(s, 60, 70, "abcdefg", k=2.0, col=INK)
    for n, ((x1, y1), (x2, y2)) in SEG.items():
        s.text(60 + (x1 + x2) * 1.0 + (14 if n in "bc" else -14 if n in "ef" else 0),
               70 + (y1 + y2) * 1.0 + (-10 if n in "a" else 12 if n == "d" else 0) - (8 if n == "g" else 0), n, size=13, color=BLUE, weight="bold")
    dec = {0: "abcdef", 1: "bc", 2: "abdeg", 3: "abcdg", 4: "bcfg", 5: "acdfg", 6: "cdefg", 7: "abc", 8: "abcdefg", 9: "abcfg"}
    s.text(560, 60, "8.7 10 進（74LS47 と同じ形：6 と 9 は尻尾なし）", size=13, weight="bold", color=BLUE)
    for i in range(10):
        x = 190 + i * 76
        seg7(s, x, 80, dec[i], k=1.3)
        s.text(x + 21, 175, str(i), size=13, weight="bold")
    hx = {0: "abcdef", 1: "bc", 2: "abdeg", 3: "abcdg", 4: "bcfg", 5: "acdfg", 6: "acdefg", 7: "abc", 8: "abcdefg",
          9: "abcdfg", 10: "abcefg", 11: "cdefg", 12: "adef", 13: "bcdeg", 14: "adefg", 15: "aefg"}
    s.text(490, 210, "8.8 16 進（b と 6 を区別するため、6 と 9 は尻尾あり）", size=13, weight="bold", color=BLUE)
    for i in range(16):
        x = 40 + i * 58
        seg7(s, x, 230, hx[i], k=1.1)
        s.text(x + 17, 315, "0123456789AbCdEF"[i], size=13, weight="bold")
    s.text(490, 350, "入力 DCBA（D が最上位）→ 組み合わせ回路 → a〜g。アノードコモンの LED では L で点灯するので出力を反転して使う",
           size=11, color=MUTED)
    s.text(490, 372, "A-551SRD：コモン 3・8 番、a 7・b 6・c 4・d 2・e 1・f 9・g 10・DP 5 番", size=11, color=MUTED)
    save(s, "dc28_7seg.svg")


# ------------------------------------------------------------------ 第9章
def rs_circuit(s, x, y, k=0.8, label=True):
    """NOT ＋ NAND 2 個の RS-FF。S 入力・R 入力の左端座標と Q・Q̄ の右端を返す"""
    ns = gate(s, "NOT", x + 30, y, scale=0.5, inputs=False, label=False)
    nr = gate(s, "NOT", x + 30, y + 90, scale=0.5, inputs=False, label=False)
    s.line(x, y, x + 30, y); s.line(x, y + 90, x + 30, y + 90)
    q = gate(s, "NAND", x + 110, y + 12, scale=k, inputs=False, label=False)
    qb = gate(s, "NAND", x + 110, y + 78, scale=k, inputs=False, label=False)
    s.line(ns[0], y, x + 110, y + 12 - 12 * k); s.items.pop(); s.poly([(ns[0], y), (x + 100, y), (x + 100, y + 12 - 12 * k), (x + 110, y + 12 - 12 * k)])
    s.poly([(nr[0], y + 90), (x + 100, y + 90), (x + 100, y + 78 + 12 * k), (x + 110, y + 78 + 12 * k)])
    s.line(q[0], y + 12, q[0] + 50, y + 12); s.line(qb[0], y + 78, qb[0] + 50, y + 78)
    dot(s, q[0] + 20, y + 12); dot(s, qb[0] + 20, y + 78)
    s.poly([(q[0] + 20, y + 12), (q[0] + 20, y + 34), (x + 90, y + 56), (x + 90, y + 78 - 12 * k), (x + 110, y + 78 - 12 * k)], w=2)
    s.poly([(qb[0] + 20, y + 78), (qb[0] + 20, y + 56), (x + 95, y + 34), (x + 95, y + 12 + 12 * k), (x + 110, y + 12 + 12 * k)], w=2)
    if label:
        label_in(s, x, y, "S"); label_in(s, x, y + 90, "R")
        s.text(q[0] + 56, y + 12, "Q", size=14, anchor="start", weight="bold")
        s.text(qb[0] + 56, y + 78, "Q̄", size=14, anchor="start", weight="bold")
    return q[0] + 50


def dc29_rs():
    s = SVG(980, 330, "RS フリップフロップ")
    s.text(490, 26, "RS フリップフロップ：NAND 2 個をたすきがけにすると「記憶」できる", size=17, weight="bold")
    rs_circuit(s, 60, 90)
    rows = [("番号", "S", "R", "Q", "Q̄", "動作"), ("1", "0", "0", "前の Q", "前の Q̄", "保持（記憶）"), ("2", "0", "1", "0", "1", "リセット"),
            ("3", "1", "0", "1", "0", "セット"), ("4", "1", "1", "1", "1", "禁止（Q＝Q̄）")]
    ws = [50, 40, 40, 70, 70, 140]
    for r, row in enumerate(rows):
        x = 400
        for c, t in enumerate(row):
            s.rect(x, 70 + r * 34, ws[c], 34, fill=LGRAY if r == 0 else (LRED if r == 4 else "#fff"), stroke=INK, sw=1)
            s.text(x + ws[c] / 2, 87 + r * 34, t, size=12, weight="bold" if r == 0 or c >= 3 else "normal")
            x += ws[c]
    s.text(610, 270, "4 → 1 と戻すと、S と R のどちらが先に 0 になるかで Q が決まる（不定）", size=12, color=RED)
    s.text(610, 295, "NAND は「入力に 1 つでも 0 があれば出力 1」がポイント", size=12, color=MUTED)
    save(s, "dc29_rs.svg")


def dc30_rs_timing():
    s = SVG(960, 330, "RS フリップフロップのタイミングチャート（解答）")
    s.text(480, 26, "9.2 解答：S で Q ＝ 1 にセット、R で Q ＝ 0 にリセット。どちらも 0 の間は保持", size=16, weight="bold")
    n = 30
    S = [1 if 4 <= i < 10 else 0 for i in range(n)]
    R = [1 if 16 <= i < 19 else 0 for i in range(n)]
    Q, q = [], 0
    for i in range(n):
        if S[i] and not R[i]: q = 1
        if R[i] and not S[i]: q = 0
        Q.append(q)
    timing(s, 110, 60, [("S", S, BLUE), ("R", R, ORANGE), ("Q", Q, RED), ("Q̄", [1 - v for v in Q], PURPLE)], 26, grid=[4, 10, 16, 19])
    s.text(110 + 7 * 26, 300, "セット → 保持", size=12, color=MUTED)
    s.text(110 + 17.5 * 26, 300, "リセット → 保持", size=12, color=MUTED)
    axis_bottom(s)
    save(s, "dc30_rs_timing.svg")


def dc31_crs():
    s = SVG(960, 360, "クロック付き RS フリップフロップ（解答）")
    s.text(480, 26, "9.3 解答：クロックが 1 の間だけ S・R を受け付ける", size=16, weight="bold")
    n, u = 34, 22
    S = [1 if 6 <= i < 12 else 0 for i in range(n)]
    R = [1 if 23 <= i < 26 else 0 for i in range(n)]
    CK = [1 if (i % 6) in (2, 3) else 0 for i in range(n)]
    Q, q = [], 0
    for i in range(n):
        if CK[i]:
            if S[i] and not R[i]: q = 1
            if R[i] and not S[i]: q = 0
        Q.append(q)
    timing(s, 110, 60, [("S", S, BLUE), ("R", R, ORANGE), ("Clock", CK, INK), ("Q", Q, RED), ("Q̄", [1 - v for v in Q], PURPLE)], u,
           marks=[(6 * k + 3, f"t{k + 1}") for k in range(5)], mark_y=50)
    s.text(480, 335, "t1：保持（Q＝0）　t2：セット（Q＝1）　t3：保持　t4：リセット（Q＝0）　t5：保持", size=12, color=MUTED)
    axis_bottom(s)
    save(s, "dc31_crs.svg")


def dc32_d_jk():
    s = SVG(980, 560, "D フリップフロップと JK フリップフロップ（解答）")
    s.text(490, 26, "解答：D は立ち上がり ↑ で D をそのまま、JK は立ち下がり ↓ で J・K に従う", size=16, weight="bold")
    n, u = 28, 26
    CK = [1 if (i % 4) in (0, 1) and i >= 4 else 0 for i in range(n)]
    D = [1 if (3 <= i < 5) or (11 <= i < 19) or (21 <= i < 22) or i >= 25 else 0 for i in range(n)]
    Q, q = [], 0
    for i in range(n):
        if i > 0 and CK[i] and not CK[i - 1]:
            q = D[i]
        Q.append(q)
    s.text(60, 55, "9.4 D フリップフロップ（74HC74）", size=13, anchor="start", weight="bold", color=BLUE)
    timing(s, 110, 70, [("CK", CK, INK), ("D", D, BLUE), ("Q", Q, RED)], u, rh=44, grid=[4, 8, 12, 16, 20, 24])
    J = [1 if (3 <= i < 5) or (11 <= i < 19) or (20 <= i < 21) or i >= 25 else 0 for i in range(n)]
    Q2, q = [], 0
    for i in range(n):
        if i > 0 and not CK[i] and CK[i - 1]:
            q = {0: 0, 1: 1 - q}[J[i - 1]]
        Q2.append(q)
    s.text(60, 225, "9.5（1）JK フリップフロップ（74HC107、K ＝ 1）", size=13, anchor="start", weight="bold", color=BLUE)
    timing(s, 110, 240, [("CK", CK, INK), ("J", J, BLUE), ("Q", Q2, RED)], u, rh=44, grid=[6, 10, 14, 18, 22, 26])
    Q3, q = [], 0
    for i in range(n):
        if i > 0 and not CK[i] and CK[i - 1]:
            q = 1 - q
        Q3.append(q)
    s.text(60, 395, "9.5（2）J ＝ K ＝ 1：T（トグル）フリップフロップ", size=13, anchor="start", weight="bold", color=BLUE)
    timing(s, 110, 410, [("CK", CK, INK), ("Q", Q3, RED)], u, rh=44, grid=[6, 10, 14, 18, 22, 26])
    s.box(860, 90, 110, 120, ["J K 動作", "0 0 保持", "0 1 0", "1 0 1", "1 1 反転"], fill=LYEL, stroke=ORANGE, size=11)
    s.text(490, 540, "T フリップフロップの Q は CK の 1/2 の周波数になる（分周）", size=12, color=MUTED)
    axis_bottom(s)
    save(s, "dc32_d_jk.svg")


def dc33_debounce():
    s = SVG(980, 440, "バウンシング防止回路（解答）")
    s.text(490, 26, "9.6 解答：スイッチがはね返っても Q は 1 回だけきれいに切り替わる", size=16, weight="bold")
    n, u = 40, 20
    Sb = [0] * 4 + [1, 0, 1, 0, 1, 0] + [1] * 30
    Rb = [1] * 22 + [0, 1, 0, 1, 0, 1] + [0] * 12
    Q, q = [], 1
    for i in range(n):
        if Sb[i] == 0 and Rb[i] == 1: q = 1
        elif Sb[i] == 1 and Rb[i] == 0: q = 0
        Q.append(q)
    timing(s, 120, 70, [("/S", Sb, BLUE), ("/R", Rb, ORANGE), ("Q", Q, RED)], u, grid=[4, 10, 22, 28])
    for a, b, t in ((0, 4, "前"), (4, 10, "切り離し"), (10, 22, "中間状態"), (22, 28, "接続"), (28, 40, "事後")):
        x1, x2 = 120 + a * u, 120 + b * u
        arrow(s, x1 + 4, 250, x2 - 4, 250, color=MUTED, w=1.4, both=True)
        s.text((x1 + x2) / 2, 268, t, size=12, color=MUTED)
    rows = [("/S", "/R", "Q"), ("0", "0", "1（禁止）"), ("0", "1", "1"), ("1", "0", "0"), ("1", "1", "保持")]
    for r, row in enumerate(rows):
        for c, t in enumerate(row):
            s.rect(700 + [0, 40, 80][c], 290 + r * 26, [40, 40, 90][c], 26, fill=LGRAY if r == 0 else "#fff", stroke=INK, sw=1)
            s.text(700 + [20, 60, 125][c], 303 + r * 26, t, size=11, weight="bold" if r == 0 else "normal")
    s.text(380, 330, "最初に /R が 0 になった瞬間に Q ＝ 0", size=12, color=MUTED)
    s.text(380, 352, "/R がはね返って 1 に戻っても、/S＝/R＝1 は「保持」", size=12, color=MUTED)
    s.text(380, 374, "→ Q は 1 回だけ切り替わる（74HC279 の RS-FF）", size=12, color=MUTED)
    s.text(490, 1000, "最初に /R が 0 になった瞬間に Q ＝ 0。そのあと /R が 1 に戻っても（はね返り）、/S＝/R＝1 は「保持」なので Q は変わらない",
           size=11, color=MUTED)
    axis_bottom(s)
    save(s, "dc33_debounce.svg")


# ------------------------------------------------------------------ 第10章：非同期カウンタ
def dc34_async8():
    s = SVG(980, 470, "非同期 8 進カウンタの波形（伝搬遅延 25 ns）")
    s.text(490, 26, "10.1 解答：各段が 25 ns ずつ遅れて変わり、5→6・7→0 で一瞬だけ 4（100）を通る", size=16, weight="bold")
    T = 8  # 1 単位 25 ns、1 周期 200 ns ＝ 8 単位
    n = 8 * 9
    CK = [1 if (i % 8) < 4 and i >= 4 else 0 for i in range(n)]
    CK = [0] * 4 + [1 if (i % 8) < 4 else 0 for i in range(n - 4)]
    q = [0, 0, 0]
    Q0, Q1, Q2 = [], [], []
    ev = {}  # 時刻 → 変化

    def sched(t, k, v):
        ev.setdefault(t, []).append((k, v))
    state = [0, 0, 0]
    for t in range(n):
        for k, v in ev.get(t, []):
            prev = state[k]
            state[k] = v
            if prev == 1 and v == 0 and k < 2:
                sched(t + 1, k + 1, 1 - state[k + 1])
        if t > 0 and CK[t - 1] == 1 and CK[t] == 0:
            sched(t + 1, 0, 1 - state[0])
        Q0.append(state[0]); Q1.append(state[1]); Q2.append(state[2])
    OUT = [int((not a) and (not b) and c) for a, b, c in zip(Q0, Q1, Q2)]
    timing(s, 100, 70, [("CK", CK, INK), ("Q0", Q0, BLUE), ("Q1", Q1, GREEN), ("Q2", Q2, ORANGE), ("OUT", OUT, RED)], 12,
           rh=56, grid=[8 * k + 8 for k in range(8)], marks=[(8 * k + 6, str(k + 1)) for k in range(8)], mark_y=58)
    s.text(490, 375, "OUT ＝ Q̄0・Q̄1・Q2（カウント 4 のとき H）→ リセット後、5 個目のパルスの間だけ H", size=12)
    s.text(490, 400, "5（101）→6（110）と 7（111）→0（000）では途中で一瞬 100 になり、OUT に 25 ns のヒゲ（グリッチ）が出る",
           size=12, color=RED)
    s.text(490, 425, "1 マス ＝ 25 ns、クロック 1 周期 ＝ 200 ns（5 MHz）。段数が増えるほど遅れが積み重なるのが非同期式の弱点", size=11, color=MUTED)
    axis_bottom(s)
    save(s, "dc34_async8.svg")


def counter_wave(seq):
    """状態列（クロックごと）→ Q0..Q2 の波形（1 クロック ＝ 2 単位、立ち下がりで変化）"""
    CK, Q = [0], [[], [], []]
    for v in seq:
        pass
    return None


def dc35_async5():
    s = SVG(980, 540, "非同期 5 進カウンタ（解答）")
    s.text(490, 26, "10.2 解答：0→1→2→3→4→0 をくり返す。6 に入ると抜け出せない（ロックアウト）", size=16, weight="bold")
    seq = [0, 1, 2, 3, 4, 0, 1, 2, 3]
    u = 22
    CK = [0, 0] + [1, 1, 0, 0] * 8 + [0]
    vals = [[], [], []]
    J0 = []
    for i in range(len(CK)):
        k = max(0, (i - 2) // 4 + (1 if (i - 2) % 4 >= 2 else 0)) if i >= 4 else 0
        k = (i - 4) // 4 + 1 if i >= 4 else 0
        v = seq[min(k, len(seq) - 1)]
        for b in range(3):
            vals[b].append((v >> b) & 1)
        J0.append(1 - ((v >> 2) & 1))
    timing(s, 100, 70, [("CK", CK, INK), ("Q0", vals[0], BLUE), ("Q1", vals[1], GREEN), ("Q2", vals[2], ORANGE), ("J0", J0, PURPLE)], u,
           rh=48, grid=[4 * k + 4 for k in range(8)], marks=[(4 * k + 3, str(k + 1)) for k in range(8)], mark_y=58)
    nodes = {"0": (150, 410), "1": (250, 360), "2": (360, 360), "3": (450, 420), "4": (300, 480), "5": (550, 360), "6": (640, 450), "7": (60, 490)}
    state_diagram(s, nodes, [("0", "1"), ("1", "2"), ("2", "3"), ("3", "4"), ("4", "0"), ("5", "2"), ("6", "6"), ("7", "0")],
                  unused=("5", "6", "7"))
    s.box(720, 380, 245, 130, ["遷移表（次の状態）", "0→1　1→2　2→3", "3→4　4→0", "5→2　7→0", "6→6（ロックアウト）"], fill=LYEL, stroke=ORANGE, size=12)
    axis_under(s, 16)
    save(s, "dc35_async5.svg")


def dc36_asyncN():
    s = SVG(980, 520, "非同期 N 進カウンタ（解答）")
    s.text(490, 26, "10.3 解答：0→1→2→3→4→5→0 の 6 進カウンタ（6→7→0 で戻るのでロックアウトなし）", size=16, weight="bold")
    seq = [0, 1, 2, 3, 4, 5, 0, 1, 2]
    u = 22
    CK = [0, 0] + [1, 1, 0, 0] * 8 + [0]
    vals = [[], [], []]
    for i in range(len(CK)):
        k = (i - 4) // 4 + 1 if i >= 4 else 0
        v = seq[min(k, len(seq) - 1)]
        for b in range(3):
            vals[b].append((v >> b) & 1)
    timing(s, 100, 70, [("CK", CK, INK), ("Q0", vals[0], BLUE), ("Q1", vals[1], GREEN), ("Q2", vals[2], ORANGE)], u,
           rh=50, grid=[4 * k + 4 for k in range(8)], marks=[(4 * k + 3, str(k + 1)) for k in range(8)], mark_y=58)
    nodes = {"0": (200, 350), "1": (300, 320), "2": (400, 350), "3": (400, 440), "4": (300, 470), "5": (200, 440), "6": (70, 440), "7": (70, 340)}
    state_diagram(s, nodes, [("0", "1"), ("1", "2"), ("2", "3"), ("3", "4"), ("4", "5"), ("5", "0"), ("6", "7"), ("7", "0")],
                  unused=("6", "7"))
    s.box(560, 320, 400, 150, ["J1 ＝ Q̄2：カウント 5 で Q1 を 0 に", "Q2 のクロック ＝ Q1 ＋ CK・Q0・Q2",
                               "→ 5 の次は 000 に戻る", "", "※ 5→0 では Q0 と Q2 が同時に変わる", "（遅れの差で 2 に飛ぶことがある）"],
          fill=LYEL, stroke=ORANGE, size=11)
    axis_under(s, 16)
    save(s, "dc36_asyncN.svg")


def dc37_async3():
    s = SVG(980, 420, "非同期 3 進カウンタの設計例")
    s.text(490, 26, "10.4 設計例：3 になった瞬間に NAND でクリアする方法", size=16, weight="bold")
    p0 = ffbox(s, 140, 80, label="FF0（74HC107）")
    p1 = ffbox(s, 320, 80, label="FF1")
    for p in (p0, p1):
        for t in ("J", "K"):
            s.line(p[t][0] - 22, p[t][1], p[t][0], p[t][1])
            s.text(p[t][0] - 26, p[t][1], "1", size=12, anchor="end", color=RED, weight="bold")
    s.line(60, p0["CK"][1], p0["CK"][0], p0["CK"][1]); s.text(54, p0["CK"][1], "CK", size=13, anchor="end", weight="bold")
    s.poly([p0["Q"], (240, p0["Q"][1]), (240, p1["CK"][1]), p1["CK"]])
    dot(s, 240, p0["Q"][1])
    s.line(p1["Q"][0], p1["Q"][1], 470, p1["Q"][1])
    s.text(476, p1["Q"][1], "Q1", size=13, anchor="start", weight="bold")
    s.text(248, p0["Q"][1] - 10, "Q0", size=13, anchor="start", weight="bold")
    nd = g(s, "NAND", 400, 230, [(240, 218), (450, 242)], k=0.8)
    s.line(240, 100, 240, 218); s.poly([(450, 100), (450, 242)]); dot(s, 450, 100)
    s.poly([nd, (nd[0] + 20, 230), (nd[0] + 20, 270), (175, 270), (175, 170)], color=RED)
    s.line(355, 270, 355, 170, color=RED); dot(s, 355, 270)
    s.text(nd[0] + 26, 255, "/CLR", size=12, anchor="start", color=RED, weight="bold")
    u = 22
    seq = [0, 1, 2, 0, 1, 2, 0, 1]
    CK = [0, 0] + [1, 1, 0, 0] * 7
    v0, v1 = [], []
    for i in range(len(CK)):
        k = (i - 4) // 4 + 1 if i >= 4 else 0
        v = seq[min(k, 7)]
        v0.append(v & 1); v1.append(v >> 1)
    timing(s, 600, 90, [("CK", CK, INK), ("Q0", v0, BLUE), ("Q1", v1, GREEN)], 12, rh=50, grid=[4 * k + 4 for k in range(7)])
    s.box(560, 270, 400, 120, ["0 → 1 → 2 →（3 になった瞬間に /CLR）→ 0", "Q0・Q1 ＝ 1・1 で NAND の出力が L", "→ 2 つの FF を同時に 0 にクリア",
                               "3 はごく短い時間だけ現れる（ヒゲ）"], fill=LYEL, stroke=ORANGE, size=12)
    s.text(300, 320, "FF1 のクロック ＝ Q0（Q0 の立ち下がりで反転）", size=12, color=MUTED)
    s.text(300, 345, "どちらも J ＝ K ＝ 1（T フリップフロップ）", size=12, color=MUTED)
    axis_under(s, 16)
    save(s, "dc37_async3.svg")


# ------------------------------------------------------------------ 第11章：同期カウンタ
def sync_jk_row(s, ps, x, y, jexpr, kexpr, name):
    pass


def dc38_sync3():
    s = SVG(980, 380, "同期式 3 進カウンタ（解答）")
    s.text(490, 26, "11.1 解答：J1 ＝ Q0、K1 ＝ 1、J0 ＝ Q̄1、K0 ＝ 1。クロックは全部共通", size=16, weight="bold")
    p0 = ffbox(s, 160, 90, label="FF0")
    p1 = ffbox(s, 380, 90, label="FF1")
    s.line(60, 290, 470, 290, w=2.5)
    s.text(54, 290, "CK", size=13, anchor="end", weight="bold")
    for p in (p0, p1):
        s.poly([(p["CK"][0] - 20, 290), (p["CK"][0] - 20, p["CK"][1]), p["CK"]])
        dot(s, p["CK"][0] - 20, 290)
        s.line(p["K"][0] - 30, p["K"][1], p["K"][0], p["K"][1]); s.text(p["K"][0] - 36, p["K"][1], "1", size=12, anchor="end", color=RED, weight="bold")
    s.poly([p0["Q"], (290, p0["Q"][1]), (290, p1["J"][1]), p1["J"]], color=BLUE)
    s.poly([p1["Qb"], (480, p1["Qb"][1]), (480, 70), (120, 70), (120, p0["J"][1]), p0["J"]], color=GREEN)
    s.text(300, 62, "Q̄1 → J0", size=11, color=GREEN)
    s.text(470, 110, "Q1", size=12, anchor="start", weight="bold"); s.text(250, 103, "Q0", size=12, anchor="start", weight="bold")
    nodes = {"0": (640, 120), "1": (760, 120), "2": (700, 220), "3": (850, 220)}
    state_diagram(s, nodes, [("0", "1"), ("1", "2"), ("2", "0"), ("3", "0", 40)], unused=("3",))
    s.box(560, 280, 400, 80, ["3（11）の次：J1・K1 ＝ 1・1 → Q1 ＝ 0、J0・K0 ＝ 0・1 → Q0 ＝ 0",
                              "→ 0 に戻るのでロックアウトなし"], fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc38_sync3.svg")


def dc39_sync5():
    s = SVG(980, 400, "同期式 5 進カウンタ（解答）")
    s.text(490, 26, "11.2 解答：J2 ＝ Q1・Q0、K2 ＝ 1、J1 ＝ K1 ＝ Q0、J0 ＝ Q̄2、K0 ＝ 1", size=16, weight="bold")
    ps = [ffbox(s, 140 + i * 190, 100, label=f"FF{i}") for i in range(3)]
    s.line(50, 300, 600, 300, w=2.5); s.text(44, 300, "CK", size=13, anchor="end", weight="bold")
    for p in ps:
        s.poly([(p["CK"][0] - 16, 300), (p["CK"][0] - 16, p["CK"][1]), p["CK"]]); dot(s, p["CK"][0] - 16, 300)
    s.line(ps[0]["K"][0] - 30, ps[0]["K"][1], ps[0]["K"][0], ps[0]["K"][1]); s.text(ps[0]["K"][0] - 36, ps[0]["K"][1], "1", size=12, anchor="end", color=RED, weight="bold")
    s.line(ps[2]["K"][0] - 30, ps[2]["K"][1], ps[2]["K"][0], ps[2]["K"][1]); s.text(ps[2]["K"][0] - 36, ps[2]["K"][1], "1", size=12, anchor="end", color=RED, weight="bold")
    q0x = ps[0]["Q"][0] + 25
    s.line(*ps[0]["Q"], q0x, ps[0]["Q"][1], color=BLUE); dot(s, q0x, ps[0]["Q"][1])
    s.poly([(q0x, ps[0]["Q"][1]), (q0x, ps[1]["K"][1]), ps[1]["K"]], color=BLUE)
    s.line(q0x, ps[1]["J"][1], ps[1]["J"][0], ps[1]["J"][1], color=BLUE); dot(s, q0x, ps[1]["J"][1])
    a = g(s, "AND", 445, 250, [(q0x, 238), (ps[1]["Q"][0] + 20, 262)], k=0.6)
    s.poly([(q0x, ps[1]["K"][1]), (q0x, 238)], color=BLUE)
    s.poly([ps[1]["Q"], (ps[1]["Q"][0] + 20, ps[1]["Q"][1]), (ps[1]["Q"][0] + 20, 262)], color=GREEN)
    s.poly([a, (a[0] + 10, 250), (a[0] + 10, ps[2]["J"][1]), ps[2]["J"]])
    s.poly([ps[2]["Qb"], (ps[2]["Qb"][0] + 20, ps[2]["Qb"][1]), (ps[2]["Qb"][0] + 20, 70), (110, 70), (110, ps[0]["J"][1]), ps[0]["J"]], color=ORANGE)
    s.text(330, 62, "Q̄2 → J0", size=11, color=ORANGE)
    nodes = {"0": (720, 90), "1": (820, 130), "2": (800, 230), "3": (690, 250), "4": (640, 160), "5": (900, 300), "6": (790, 330), "7": (690, 340)}
    state_diagram(s, nodes, [("0", "1"), ("1", "2"), ("2", "3"), ("3", "4"), ("4", "0"), ("5", "2"), ("6", "2"), ("7", "0", -30)],
                  unused=("5", "6", "7"))
    s.text(300, 360, "5・6 → 2、7 → 0：使わない状態からも正規のループに戻る", size=12, color=MUTED)
    save(s, "dc39_sync5.svg")


def dc40_bcd():
    s = SVG(980, 360, "BCD 10 進カウンタの状態遷移図")
    s.text(490, 26, "11.3 解答：0〜9 をくり返し、10〜15 に入っても数クロックで戻る", size=16, weight="bold")
    import math
    nodes = {}
    for i in range(10):
        a = -math.pi / 2 + i * 2 * math.pi / 10
        nodes[str(i)] = (250 + 150 * math.cos(a), 190 + 130 * math.sin(a))
    extra = {"10": (560, 110), "11": (660, 110), "12": (560, 210), "13": (660, 210), "14": (560, 300), "15": (660, 300)}
    nodes.update(extra)
    edges = [(str(i), str((i + 1) % 10)) for i in range(10)] + [("10", "11"), ("11", "4", 0), ("12", "13"), ("13", "4", 0), ("14", "15"), ("15", "0", 0)]
    state_diagram(s, nodes, edges, r=20, unused=tuple(extra))
    s.box(740, 90, 230, 230, ["J3 ＝ Q2・Q1・Q0", "K3 ＝ Q0", "J2 ＝ K2 ＝ Q1・Q0", "J1 ＝ Q̄3・Q0", "K1 ＝ Q0", "J0 ＝ K0 ＝ 1", "",
                              "10→11→4", "12→13→4", "14→15→0"], fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc40_bcd.svg")


# ------------------------------------------------------------------ 第12章
def dc41_sipo():
    s = SVG(980, 560, "8 ビット直列入力並列出力（解答）")
    s.text(490, 26, "12.1 解答：D ＝ 11010000 を MSB から入れると、各段は 1 クロックずつ遅れて同じ形になる", size=15, weight="bold")
    u = 22
    data = "11010000"
    CK = [0, 0] + [1, 1, 0, 0] * 9
    n = len(CK)
    D = []
    for i in range(n):
        k = (i - 1) // 4 if i >= 1 else 0
        D.append(int(data[k]) if k < 8 else 0)
    rows = [("クロック", CK, INK), ("データ D", D, BLUE)]
    stages = [[0] * n for _ in range(8)]
    q = [0] * 8
    for i in range(n):
        if i > 0 and CK[i] and not CK[i - 1]:
            q = [D[i]] + q[:-1]
        for k in range(8):
            stages[k][i] = q[k]
    cols = [RED, ORANGE, GREEN, TEAL, BLUE, PURPLE, RED, ORANGE]
    rows += [(f"Q{k + 1}", stages[k], cols[k]) for k in range(8)]
    timing(s, 110, 60, rows, u, rh=46, h=20, grid=[4 * k + 2 for k in range(9)], marks=[(4 * k + 3, str(k + 1)) for k in range(8)], mark_y=52)
    s.text(490, 540, "8 回目の立ち上がりの後：Q1〜Q8 ＝ 0,0,0,0,1,0,1,1（最初に入れた 1 が Q8 に届く）", size=12, color=MUTED)
    axis_bottom(s)
    save(s, "dc41_sipo.svg")


def dc42_ring():
    s = SVG(980, 330, "リングカウンタの状態遷移図")
    s.text(490, 26, "12.4 解答：100→010→001→100。ほかの状態からも必ず戻る（ロックアウトなし）", size=16, weight="bold")
    nodes = {"100": (160, 110), "010": (300, 200), "001": (160, 270), "000": (520, 110), "011": (520, 270), "110": (660, 270),
             "111": (800, 270), "101": (660, 110)}
    state_diagram(s, nodes, [("100", "010"), ("010", "001"), ("001", "100"), ("000", "100"), ("011", "001"), ("110", "011"),
                             ("111", "011", 40), ("101", "010")], r=26, unused=("000", "011", "110", "111", "101"))
    s.box(700, 70, 260, 90, ["Q2 の D ＝ NOR(Q2, Q1)", "Q1 の D ＝ Q2、Q0 の D ＝ Q1", "（Q2：MSB、Q0：LSB）"], fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc42_ring.svg")


if __name__ == "__main__":
    for f in (dc12_shift, dc13_serial, dc14_sr_answer, dc15_trainer, dc16_cmos, dc17_levels, dc18_pinouts, dc19_wiring,
              dc20_designs, dc21_combo, dc22_demorgan, dc23_kmaps, dc24_vote, dc25_schmitt, dc26_osc, dc27_relay, dc28_7seg,
              dc29_rs, dc30_rs_timing, dc31_crs, dc32_d_jk, dc33_debounce, dc34_async8, dc35_async5, dc36_asyncN, dc37_async3,
              dc38_sync3, dc39_sync5, dc40_bcd, dc41_sipo, dc42_ring):
        f()
