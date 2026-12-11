"""デジタル回路：問題文の図と、予想（波形・回路の状態）の図を生成する。
使い方: python3 tools/figs_dc4.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, PURPLE, TEAL, LBLUE, LRED, LGREEN, LYEL, LGRAY
from figs_dc import save, gate
from figs_dc2 import g, wire, dot, label_in, label_out, timing, rs_circuit, ffbox, arrow

F = {"NAND": lambda a, b: 1 - (a & b), "NOR": lambda a, b: 1 - (a | b), "XOR": lambda a, b: a ^ b, "AND": lambda a, b: a & b}


def tie(s, x, y, k):
    """ゲートの 2 入力を束ねる（NOT として使う）"""
    s.line(x - 14, y - 12 * k, x - 14, y + 12 * k, w=2)
    s.line(x - 14, y - 12 * k, x, y - 12 * k, w=2); s.line(x - 14, y + 12 * k, x, y + 12 * k, w=2)
    dot(s, x - 14, y)
    return (x - 14, y)


# ------------------------------------------------------------------ 第3章の問題
def dc46_q_circuits():
    s = SVG(980, 520, "回路図から論理式を求める問題の図")
    s.text(490, 26, "問題の図：論理回路と、選択肢の記号", size=17, weight="bold")
    # 問1 NAND 4 個
    s.text(250, 60, "問1（平成 28 年）NAND 4 個の回路", size=13, weight="bold", color=BLUE)
    A, B = (50, 150), (50, 210)
    label_in(s, *A, "A"); label_in(s, *B, "B")
    s.line(50, 150, 80, 150, w=2); s.line(50, 210, 80, 210, w=2); dot(s, 80, 150); dot(s, 80, 210)
    x = g(s, "NAND", 110, 180, [(80, 150), (80, 210)])
    dot(s, x[0] + 20, 180)
    s.line(x[0], 180, x[0] + 20, 180, w=2)
    u = g(s, "NAND", 240, 110, [(80, 98), (x[0] + 20, 122)])
    s.poly([(80, 150), (80, 98)], w=2)
    d = g(s, "NAND", 240, 250, [(x[0] + 20, 238), (80, 262)])
    s.poly([(80, 210), (80, 262)], w=2)
    s.poly([(x[0] + 20, 180), (x[0] + 20, 122)], w=2); s.poly([(x[0] + 20, 180), (x[0] + 20, 238)], w=2)
    o = g(s, "NAND", 360, 180, [u, d])
    label_out(s, *o, "f")
    for i, (k, n) in enumerate((("OR", "ア"), ("AND", "イ"), ("XOR", "ウ"), ("NOR", "エ"))):
        xx = 70 + i * 105
        gate(s, k, xx, 330, scale=0.7, inputs=True, label=False)
        s.text(xx + 25, 375, n, size=14, weight="bold")
    s.line(490, 50, 490, 500, color="#e5e7eb", w=2)
    # 問3 令和元年
    s.text(730, 60, "問3（令和元年）次の回路の入出力の関係は？", size=13, weight="bold", color=BLUE)
    A, B = (560, 110), (560, 140)
    label_in(s, *A, "A"); label_in(s, *B, "B")
    s.line(560, 110, 600, 110, w=2); s.line(560, 140, 620, 140, w=2); dot(s, 600, 110); dot(s, 620, 140)
    na = g(s, "NOT", 650, 110, [(600, 110)], k=0.55)
    nb = g(s, "NOT", 650, 260, [(620, 260)], k=0.55)
    s.line(620, 140, 620, 260, w=2)
    a1 = g(s, "AND", 740, 122, [na, (720, 134)])
    s.poly([(620, 140), (700, 140), (700, 134), (720, 134)], w=2); s.items.pop()
    s.poly([(620, 140), (720, 140), (720, 134)], w=2)
    a2 = g(s, "AND", 740, 248, [(600, 236), nb])
    s.line(600, 110, 600, 236, w=2)
    o = g(s, "OR", 840, 185, [a1, a2])
    label_out(s, *o, "X")
    opts = {"ア": "0001", "イ": "0110", "ウ": "1000", "エ": "1110"}
    for i, (n, v) in enumerate(opts.items()):
        x0 = 520 + i * 115
        s.text(x0 + 45, 310, n, size=14, weight="bold")
        for r, row in enumerate([("A", "B", "X")] + [(a, b, v[j]) for j, (a, b) in enumerate((("0", "0"), ("0", "1"), ("1", "0"), ("1", "1")))]):
            for c, t in enumerate(row):
                s.rect(x0 + c * 30, 325 + r * 24, 30, 24, fill=LGRAY if r == 0 else "#fff", stroke=INK, sw=1)
                s.text(x0 + 15 + c * 30, 337 + r * 24, t, size=11, weight="bold" if r == 0 else "normal")
    save(s, "dc46_q_circuits.svg")


def dc47_q_timing():
    s = SVG(980, 560, "タイミングチャートの問題（令和 8 年）")
    s.text(490, 26, "問2（令和 8 年）図の回路の A・B に信号を入れたとき、Y のタイミングチャートはどれか", size=15, weight="bold")
    k = 0.75
    A, B = (300, 80), (300, 140)
    label_in(s, *A, "A"); label_in(s, *B, "B")
    s.line(300, 80, 340, 80, w=2); s.line(300, 140, 340, 140, w=2)
    tie(s, 354, 80, k); tie(s, 354, 140, k)
    s.items[-8:] = s.items[-8:]
    n1 = gate(s, "NAND", 354, 80, scale=k, inputs=False, label=False)
    n2 = gate(s, "NAND", 354, 140, scale=k, inputs=False, label=False)
    m = g(s, "NAND", 470, 110, [n1, n2], k=k)
    tie(s, 560, 110, k); s.line(m[0], 110, 546, 110, w=2)
    o = gate(s, "NAND", 560, 110, scale=k, inputs=False, label=False)
    label_out(s, o[0], 110, "Y")
    sets = {"ア": ([0, 0, 1, 0, 1, 0, 1], [1, 0, 1, 0, 1, 0, 0], "NAND"),
            "イ": ([0, 1, 0, 0, 0, 1, 0], [0, 0, 0, 1, 0, 1, 0], "NOR"),
            "ウ": ([0, 1, 0, 0, 0, 1, 0], [0, 0, 0, 1, 0, 1, 0], "XOR"),
            "エ": ([0, 0, 1, 0, 1, 0, 1], [1, 0, 1, 0, 1, 0, 0], "AND")}
    for i, (n, (a, b, f)) in enumerate(sets.items()):
        x0 = 60 + (i % 2) * 470
        y0 = 210 + (i // 2) * 175
        s.text(x0 - 30, y0 + 10, n, size=15, weight="bold")
        y = [F[f](p, q) for p, q in zip(a, b)]
        timing(s, x0 + 30, y0, [("A", a, INK), ("B", b, INK), ("Y", y, RED)], 50, rh=46, h=22, grid=list(range(1, 7)))
    save(s, "dc47_q_timing.svg")


def dc48_q_and():
    s = SVG(900, 230, "AND 回路のタイミングチャート（問題）")
    s.text(450, 26, "問2：AND 回路に次の A・B を入れたときの出力 f を描け", size=16, weight="bold")
    A = [0, 1, 0, 1, 0, 1, 0, 1, 0]
    B = [0, 0, 0, 0, 0, 1, 1, 1, 1]
    timing(s, 160, 55, [("A", A, INK), ("B", B, INK), ("f", [0] * 9, "#cbd5e1")], 50, rh=55, h=30)
    s.text(160 + 9 * 50 + 20, 190, "← ここを描く", size=12, anchor="start", color=MUTED)
    gate(s, "AND", 740, 110, scale=1.0)
    save(s, "dc48_q_and.svg")


def dc49_q_sr():
    s = SVG(960, 260, "シフトレジスタの問題（令和元年）")
    s.text(480, 26, "問題の図：各信号の波形（データ・ストローブ・クロック）", size=16, weight="bold")
    D = [1, 1, 0, 0, 0, 1, 1, 0, 1, 1]
    n = 62
    ck = [1 if (i % 6) in (1, 2, 3) else 0 for i in range(n)]
    dat = [D[min(max((i + 2) // 6, 0), 9)] for i in range(n)]
    stb = [1 if 52 <= i < 56 else 0 for i in range(n)]
    timing(s, 130, 60, [("データ", dat, BLUE), ("ストローブ", stb, ORANGE), ("クロック", ck, INK)], 12, grid=[6 * k + 1 for k in range(10)])
    arrow(s, 130, 235, 130 + 62 * 12, 235, color=INK, w=1.5)
    s.text(130 + 62 * 12 + 10, 235, "時間", size=12, anchor="start")
    save(s, "dc49_q_sr.svg")


# ------------------------------------------------------------------ 第8章の予想
def scope(s, x, y, w=300, h=240, title=None, note=None):
    s.rect(x, y, w, h, fill="#0f172a", stroke=INK, sw=2, rx=4)
    for i in range(1, 10):
        s.line(x + w * i / 10, y, x + w * i / 10, y + h, color="#334155", w=1, dash="2 3")
    for j in range(1, 8):
        s.line(x, y + h * j / 8, x + w, y + h * j / 8, color="#334155", w=1, dash="2 3")
    if title:
        s.text(x + w / 2, y - 14, title, size=13, weight="bold")
    if note:
        s.text(x + w / 2, y + h + 18, note, size=11, color=MUTED)


def wave_on(s, pts, color):
    s.poly(pts, color=color, w=2.2)


def dc50_pred_scope():
    s = SVG(1000, 680, "オシロスコープの予想波形")
    s.text(500, 26, "予想：オシロスコープに映る波形（実測と比べるための目安）", size=17, weight="bold")
    # (1) 74HC14 time domain
    x, y, w, h = 30, 70, 300, 240
    scope(s, x, y, title="8.1 74HC14：CH1 三角波、CH2 出力", note="1 V/div、20 μs/div（10 kHz、1 周期 ＝ 5 div）")
    def vy(v, base): return base - v / 1.0 * (h / 8)
    tri = lambda t: (10 * (t % 1) if (t % 1) < 0.5 else 10 * (1 - t % 1))
    pts = [(x + i, vy(tri(i / 150), y + h - 10)) for i in range(w)]
    wave_on(s, pts, "#facc15")
    out, st, p = [], 1, []
    for i in range(w):
        v = tri(i / 150)
        if v >= 2.7: st = 0
        if v <= 1.6: st = 1
        yy = vy(5 if st else 0, y + h - 10) + 0
        p.append((x + i, yy))
    p2 = []
    for i, (xx, yy) in enumerate(p):
        if i and p[i - 1][1] != yy:
            p2.append((xx, p[i - 1][1]))
        p2.append((xx, yy))
    wave_on(s, [(a, b + 0) for a, b in p2], "#38bdf8")
    s.text(x + 6, y + 14, "CH1", size=11, anchor="start", color="#facc15"); s.text(x + 40, y + 14, "CH2", size=11, anchor="start", color="#38bdf8")
    # (2) XY 74HC14
    x2 = 350
    scope(s, x2, y, title="8.1 XY 表示：74HC14", note="横：入力（CH1）、縦：出力（CH2）、1 V/div")
    X = lambda v: x2 + v / 10 * w * 2 * 0.5 * 1.0 * 1 + 0
    X = lambda v: x2 + 30 + v * 48
    Y = lambda v: y + h - 20 - v * 40
    s.poly([(X(0), Y(5)), (X(2.7), Y(5)), (X(2.7), Y(0)), (X(5), Y(0))], color="#38bdf8", w=2.4)
    s.poly([(X(5), Y(0)), (X(1.6), Y(0)), (X(1.6), Y(5)), (X(0), Y(5))], color="#facc15", w=1.6, dash="5 3")
    s.text(X(2.7) + 4, Y(2.5), "VP 2.7", size=10, anchor="start", color="#38bdf8")
    s.text(X(1.6) - 4, Y(2.5), "VN 1.6", size=10, anchor="end", color="#facc15")
    # (3) XY 74HC04
    x3 = 670
    scope(s, x3, y, title="8.2・8.3 XY 表示：74HC04", note="1 本の線で約 2.5 V で切り替わる（ヒステリシスなし）")
    X = lambda v: x3 + 30 + v * 48
    s.path(f"M{X(0)},{Y(5)} L{X(2.1)},{Y(5)} C{X(2.4)},{Y(5)} {X(2.4)},{Y(0)} {X(2.9)},{Y(0)} L{X(5)},{Y(0)}", color="#38bdf8", w=2.4)
    s.text(X(2.5), Y(5) - 14, "約 2.5 V", size=10, color="#38bdf8")
    # (4) oscillators
    y4 = 390
    for i, (title, note, per, lab) in enumerate((("8.4 TTL 型（1 MHz）", "1 V/div、200 ns/div → 1 周期 ＝ 5 div ＝ 1 μs", 150, "T ＝ 1 μs"),
                                                 ("8.5 CMOS 型（10 MHz）", "1 V/div、20 ns/div → 1 周期 ＝ 5 div ＝ 100 ns", 150, "T ＝ 100 ns"))):
        xx = 30 + i * 340
        scope(s, xx, y4, title=title, note=note)
        p, st = [], 1
        base_h, base_l = y4 + 60, y4 + 190
        for k in range(0, w, per // 2):
            yy = base_h if st else base_l
            if p: p.append((xx + k, p[-1][1]))
            p.append((xx + k, yy)); p.append((xx + min(k + per // 2, w), yy)); st = 1 - st
        wave_on(s, p, "#facc15")
        arrow(s, xx + 0 + 2, y4 + 40, xx + per - 2, y4 + 40, color=ORANGE, w=1.5, both=True)
        s.text(xx + per / 2, y4 + 28, lab, size=11, color="#fde68a", weight="bold")
    s.box(710, 400, 270, 230, ["見るポイント", "・周期 T をカーソルで測り", "　f ＝ 1 ÷ T を確かめる", "・水晶の表示と同じ周波数か",
                               "・波形の上下が 0 V と約 5 V か", "・プローブの容量（CL）で", "　角が少し丸くなる"], fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc50_pred_scope.svg")


def dc51_bounce_scope():
    s = SVG(760, 360, "バウンシングの予想波形")
    s.text(380, 26, "9.7 予想：CH1（スイッチ）と CH2（RS-FF の出力）", size=16, weight="bold")
    x, y, w, h = 120, 60, 520, 240
    scope(s, x, y, w, h, note="2 V/div、横軸 数百 μs/div、トリガは CH1")
    hi1, lo1, hi2, lo2 = y + 30, y + 100, y + 140, y + 210
    p = [(x, hi1), (x + 150, hi1)]
    xx = x + 150
    for d in (12, 10, 14, 8, 16, 6):
        p += [(xx, lo1), (xx + d, lo1), (xx + d, hi1), (xx + d + 6, hi1)]
        xx += d + 6
    p += [(xx, lo1), (x + w, lo1)]
    wave_on(s, p, "#facc15")
    wave_on(s, [(x, hi2), (x + 150, hi2), (x + 150, lo2), (x + w, lo2)], "#38bdf8")
    s.text(x - 8, (hi1 + lo1) / 2, "CH1", size=12, anchor="end", color=ORANGE, weight="bold")
    s.text(x - 8, (hi2 + lo2) / 2, "CH2", size=12, anchor="end", color=BLUE, weight="bold")
    s.text(x + 230, hi1 - 12, "はね返り（数 ms 以内に数回）", size=11, color="#fde68a")
    s.text(x + 300, lo2 - 12, "1 回だけきれいに切り替わる", size=11, color="#bae6fd")
    save(s, "dc51_bounce_scope.svg")


# ------------------------------------------------------------------ 第9章：RS-FF の状態
def dc52_rs_states():
    s = SVG(1000, 830, "RS フリップフロップの紙上シミュレーション")
    s.text(500, 26, "紙上シミュレーション：各番号での回路の値（赤 ＝ 1、青 ＝ 0）", size=16, weight="bold")
    cases = [("番号 2（S＝0, R＝1）", 0, 1, 0, 1, "リセット"), ("番号 2 → 1（S＝0, R＝0）", 0, 0, 0, 1, "Q＝0 を保持"),
             ("番号 3（S＝1, R＝0）", 1, 0, 1, 0, "セット"), ("番号 3 → 1（S＝0, R＝0）", 0, 0, 1, 0, "Q＝1 を保持"),
             ("番号 4（S＝1, R＝1）", 1, 1, 1, 1, "禁止：Q＝Q̄＝1"), ("番号 4 → 1：S が先に 0", 0, 0, 0, 1, "途中で S＝0, R＝1 → Q＝0"),
             ("番号 4 → 1：R が先に 0", 0, 0, 1, 0, "途中で S＝1, R＝0 → Q＝1"), ("番号 2 → 3 → 2", None, None, None, None, "Q：0 → 1 → 0")]
    col = lambda v: RED if v else BLUE
    for i, (t, S, R, Q, Qb, memo) in enumerate(cases):
        x = 60 + (i % 2) * 490
        y = 100 + (i // 2) * 190
        s.text(x + 150, y - 42, t, size=13, weight="bold")
        if S is None:
            s.box(x - 20, y - 5, 380, 110, ["番号 2：Q＝0、Q̄＝1", "↓ S を 1、R を 0 に（番号 3）", "番号 3：Q＝1、Q̄＝0",
                                           "↓ S を 0、R を 1 に（番号 2）", "番号 2：Q＝0、Q̄＝1"], fill=LGRAY, stroke=MUTED, size=12)
            continue
        rs_circuit(s, x, y, label=True)
        def tag(px, py, v):
            s.rect(px - 10, py - 10, 20, 20, fill="#fff", stroke=col(v), sw=1.5, rx=4)
            s.text(px, py + 1, str(v), size=12, weight="bold", color=col(v))
        tag(x + 15, y - 14, S); tag(x + 15, y + 76, R)
        tag(x + 75, y - 14, 1 - S); tag(x + 75, y + 76, 1 - R)
        tag(x + 245, y + 12, Q); tag(x + 245, y + 78, Qb)
        s.text(x + 300, y + 45, memo, size=11, anchor="start", color=MUTED)
    save(s, "dc52_rs_states.svg")


# ------------------------------------------------------------------ 第10章：カウンタの回路
def jk_row(s, n, x0, y0, gap=200, labels=None):
    return [ffbox(s, x0 + i * gap, y0, label=(labels[i] if labels else f"FF{i}")) for i in range(n)]


def one(s, p, key, dx=26):
    s.line(p[key][0] - dx, p[key][1], p[key][0], p[key][1], w=2)
    s.text(p[key][0] - dx - 4, p[key][1], "1", size=12, anchor="end", color=RED, weight="bold")


def dc53_counter_circuits():
    s = SVG(1000, 960, "非同期カウンタの回路（問題の図）")
    s.text(500, 26, "非同期カウンタの回路（JK-FF 74HC107、立ち下がりで動作、/CLR は共通でリセット）", size=15, weight="bold")
    # 10.1
    y = 90
    s.text(40, y - 40, "10.1 8 進カウンタ＋5 パルス検出（AND 7411）", size=13, anchor="start", weight="bold", color=BLUE)
    ps = jk_row(s, 3, 160, y)
    for p in ps:
        one(s, p, "J"); one(s, p, "K")
    s.line(60, ps[0]["CK"][1], ps[0]["CK"][0], ps[0]["CK"][1], w=2); s.text(54, ps[0]["CK"][1], "CK", size=13, anchor="end", weight="bold")
    for a, b in ((0, 1), (1, 2)):
        q = ps[a]["Q"]; c = ps[b]["CK"]
        s.poly([q, (q[0] + 30, q[1]), (q[0] + 30, c[1]), c], w=2); dot(s, q[0] + 30, q[1])
    a = g(s, "AND", 790, 130, [(760, 114), (760, 130), (760, 146)], k=0.8)
    s.poly([ps[0]["Qb"], (ps[0]["Qb"][0] + 15, ps[0]["Qb"][1]), (ps[0]["Qb"][0] + 15, 200), (730, 200), (730, 114), (760, 114)], w=2, color=GREEN)
    s.poly([ps[1]["Qb"], (ps[1]["Qb"][0] + 15, ps[1]["Qb"][1]), (ps[1]["Qb"][0] + 15, 210), (740, 210), (740, 130), (760, 130)], w=2, color=GREEN)
    s.poly([ps[2]["Q"], (ps[2]["Q"][0] + 20, ps[2]["Q"][1]), (ps[2]["Q"][0] + 20, 146), (760, 146)], w=2, color=ORANGE)
    label_out(s, *a, "OUT")
    for i, t in enumerate(("Q0", "Q1", "Q2")):
        s.text(ps[i]["Q"][0] + 6, ps[i]["Q"][1] - 12, t, size=12, anchor="start", weight="bold")
    s.text(780, 230, "OUT ＝ Q̄0・Q̄1・Q2", size=12, color=MUTED)
    # 10.2 / 10.3
    for kind, y in (("5", 410), ("N", 740)):
        if kind == "5":
            s.text(40, y - 80, "10.2 非同期 5 進カウンタ（74HC04・74HC32・74HC08 を追加）", size=13, anchor="start", weight="bold", color=BLUE)
        else:
            s.text(40, y - 80, "10.3 非同期 N 進カウンタ（74HC32・7411 を追加）", size=13, anchor="start", weight="bold", color=BLUE)
        ps = jk_row(s, 3, 160, y, gap=260)
        one(s, ps[0], "K"); one(s, ps[2], "J"); one(s, ps[2], "K")
        if kind == "5":
            one(s, ps[1], "J"); one(s, ps[1], "K")
            tgt, lab = ps[0]["J"], "Q̄2 → J0（74HC04 で Q2 を反転したものと同じ）"
        else:
            one(s, ps[0], "J"); one(s, ps[1], "K")
            tgt, lab = ps[1]["J"], "Q̄2 → J1"
        s.line(60, ps[0]["CK"][1], ps[0]["CK"][0], ps[0]["CK"][1], w=2); s.text(54, ps[0]["CK"][1], "CK", size=13, anchor="end", weight="bold")
        dot(s, 100, ps[0]["CK"][1])
        q = ps[0]["Q"]; c = ps[1]["CK"]
        s.poly([q, (q[0] + 30, q[1]), (q[0] + 30, c[1]), c], w=2)
        ybot = y + 150
        if kind == "5":
            an = g(s, "AND", 470, ybot, [(450, ybot - 12), (450, ybot + 12)], k=0.7)
            s.poly([(100, ps[0]["CK"][1]), (100, ybot + 12), (450, ybot + 12)], w=2)
            q2src = ybot - 12
            memo = "FF2 の CK ＝ Q1 ＋ CK・Q2"
        else:
            an = g(s, "AND", 470, ybot, [(450, ybot - 16), (450, ybot), (450, ybot + 16)], k=0.6)
            s.poly([(100, ps[0]["CK"][1]), (100, ybot - 16), (450, ybot - 16)], w=2)
            dot(s, q[0] + 30, q[1] + 15)
            s.poly([(q[0] + 30, q[1] + 15), (q[0] + 15, q[1] + 15), (q[0] + 15, ybot), (450, ybot)], w=2)
            q2src = ybot + 16
            memo = "FF2 の CK ＝ Q1 ＋ CK・Q0・Q2"
        o = g(s, "OR", 560, y + 45, [(540, y + 33), (540, y + 57)], k=0.7)
        s.poly([ps[1]["Q"], (ps[1]["Q"][0] + 20, ps[1]["Q"][1]), (ps[1]["Q"][0] + 20, y + 33), (540, y + 33)], w=2)
        s.poly([an, (an[0] + 10, ybot), (an[0] + 10, y + 57), (540, y + 57)], w=2)
        s.poly([o, (o[0] + 6, y + 45), ps[2]["CK"]], w=2)
        q2 = ps[2]["Q"]
        s.poly([q2, (q2[0] + 30, q2[1]), (q2[0] + 30, ybot + 35), (430, ybot + 35), (430, q2src), (450, q2src)], w=2, color=ORANGE)
        qb2 = ps[2]["Qb"]
        s.poly([qb2, (qb2[0] + 15, qb2[1]), (qb2[0] + 15, y - 40), (tgt[0] - 40, y - 40), (tgt[0] - 40, tgt[1]), tgt], w=2, color=GREEN)
        s.text(560, y - 50, lab, size=11, color=GREEN)
        s.text(890, ybot - 40, memo, size=12, color=MUTED)
    save(s, "dc53_counter_circuits.svg")


def dc54_ring_circuit():
    s = SVG(900, 330, "3 ビットリングカウンタの回路")
    s.text(450, 26, "12.4 問題の図：D-FF 3 個と NOR のリングカウンタ（右シフト）", size=16, weight="bold")
    ps = [ffbox(s, 220 + i * 200, 110, kind="D", label=l) for i, l in enumerate(("Q2（MSB）", "Q1", "Q0（LSB）"))]
    s.line(60, 270, 700, 270, w=2.5); s.text(54, 270, "CK", size=13, anchor="end", weight="bold")
    for p in ps:
        s.poly([(p["CK"][0] - 20, 270), (p["CK"][0] - 20, p["CK"][1]), p["CK"]], w=2); dot(s, p["CK"][0] - 20, 270)
    for a, b in ((0, 1), (1, 2)):
        q = ps[a]["Q"]; d = ps[b]["D"]
        s.poly([q, (q[0] + 40, q[1]), (q[0] + 40, d[1]), d], w=2)
        dot(s, q[0] + 20, q[1])
    nr = g(s, "NOR", 120, 135, [(100, 123), (100, 147)], k=0.7)
    s.poly([nr, (nr[0] + 10, 135), ps[0]["D"]], w=2, color=PURPLE)
    s.poly([(ps[0]["Q"][0] + 20, ps[0]["Q"][1]), (ps[0]["Q"][0] + 20, 70), (80, 70), (80, 123), (100, 123)], w=2, color=RED)
    s.poly([(ps[1]["Q"][0] + 20, ps[1]["Q"][1]), (ps[1]["Q"][0] + 20, 85), (90, 85), (90, 147), (100, 147)], w=2, color=ORANGE)
    s.text(450, 310, "Q2 の D ＝ NOR(Q2, Q1)、Q1 の D ＝ Q2、Q0 の D ＝ Q1　→ 100 → 010 → 001 → 100", size=12, color=MUTED)
    save(s, "dc54_ring_circuit.svg")


if __name__ == "__main__":
    for f in (dc46_q_circuits, dc47_q_timing, dc48_q_and, dc49_q_sr, dc50_pred_scope, dc51_bounce_scope, dc52_rs_states,
              dc53_counter_circuits, dc54_ring_circuit):
        f()
