"""デジタル回路：測定結果（期待値）の図を生成する。
使い方: python3 tools/figs_dc5.py [出力フォルダ]（省略時は images/）
実物の測定でよく見られる様子（エッジの丸み・リンギング・しきい値のばらつき）を含めた目安の波形。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, LYEL
from figs_dc import save
from figs_dc2 import arrow
from figs_dc4 import scope, wave_on
from figs_dc2 import seg7

Y1, C2 = "#facc15", "#38bdf8"


def readout(s, x, y, lines):
    for i, t in enumerate(lines):
        s.text(x, y + i * 15, t, size=10, anchor="start", color="#e2e8f0")


def dc55_meas_gates():
    s = SVG(1000, 700, "測定結果（期待値）：74HC14 と 74HC04")
    s.text(500, 26, "測定結果（期待値）：VCC ＝ 5 V、三角波 10 kHz（0〜5 V）、1 V/div、20 μs/div", size=16, weight="bold")
    w, h = 300, 240
    tri = lambda t: (10 * (t % 1) if (t % 1) < 0.5 else 10 * (1 - t % 1))
    for row, (name, vp, vn, chatter) in enumerate((("74HC14", 2.9, 1.8, False), ("74HC04", 2.45, 2.35, True))):
        y = 70 + row * 320
        x = 30
        scope(s, x, y, w, h, title=f"{name}：CH1 入力（黄）・CH2 出力（青）")
        base = y + h - 10
        vy = lambda v: base - v * (h / 8)
        wave_on(s, [(x + i, vy(tri(i / 150))) for i in range(w)], Y1)
        st, p, prev = 1, [], None
        for i in range(w):
            v = tri(i / 150)
            if chatter and 2.25 < v < 2.55:
                st2 = 1 if (i % 2 == 0) else 0
            else:
                if v >= vp: st = 0
                if v <= vn: st = 1
                st2 = st
            yy = vy(4.95 if st2 else 0.02)
            if prev is not None and prev != yy:
                p.append((x + i, prev))
            p.append((x + i, yy)); prev = yy
        wave_on(s, p, C2)
        readout(s, x + 8, y + 14, ["CH1 1.00V", "CH2 1.00V", "M 20.0μs"])
        # XY
        x2 = 360
        scope(s, x2, y, w, h, title=f"{name}：XY 表示（横 CH1、縦 CH2）")
        X = lambda v: x2 + 30 + v * 48
        Y = lambda v: y + h - 20 - v * 40
        if not chatter:
            s.poly([(X(0), Y(5)), (X(vp), Y(5)), (X(vp), Y(0)), (X(5), Y(0))], color=C2, w=2.4)
            s.poly([(X(5), Y(0)), (X(vn), Y(0)), (X(vn), Y(5)), (X(0), Y(5))], color=C2, w=2.4)
            s.text(X(vp) + 4, Y(2.5), f"VP ≒ {vp} V", size=10, anchor="start", color=C2)
            s.text(X(vn) - 4, Y(2.5), f"VN ≒ {vn} V", size=10, anchor="end", color=C2)
        else:
            s.poly([(X(0), Y(5)), (X(2.25), Y(5))], color=C2, w=2.4)
            s.poly([(X(2.55), Y(0)), (X(5), Y(0))], color=C2, w=2.4)
            for k in range(9):
                xx = X(2.25 + k * 0.0375)
                s.line(xx, Y(5), xx + 3, Y(0), color=C2, w=1.2)
            s.text(X(2.4), Y(5) - 14, "2.3〜2.5 V で何度も上下", size=10, color=C2)
        # 読み取り表
        bx = 690
        if not chatter:
            lines = [f"{name} の読み取り例", f"VP（上昇時）：約 {vp} V", f"VN（下降時）：約 {vn} V", f"VH ＝ VP − VN ≒ {vp - vn:.1f} V",
                     "出力の H：約 5.0 V、L：約 0 V", "切り替わりは 1 回だけ"]
        else:
            lines = [f"{name} の読み取り例", "しきい値：約 2.4 V（VCC の半分）", "ヒステリシス：なし",
                     "しきい値付近で出力が", "細かく振動することがある", "（ノイズ・電源のゆれ）"]
        s.box(bx, y + 20, 290, 190, lines, fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc55_meas_gates.svg")


def edge(t, tr, period, hi, lo, ring=0.0):
    ph = t % period
    half = period / 2
    if ph < half:
        u = ph
        v = lo + (hi - lo) * (1 - math.exp(-u / tr))
        if ring: v += ring * math.exp(-u / (tr * 2)) * math.sin(u / tr * 3)
    else:
        u = ph - half
        v = hi - (hi - lo) * (1 - math.exp(-u / tr))
        if ring: v -= ring * math.exp(-u / (tr * 2)) * math.sin(u / tr * 3)
    return v


def dc56_meas_osc():
    s = SVG(1000, 380, "測定結果（期待値）：水晶発振回路")
    s.text(500, 26, "測定結果（期待値）：水晶発振回路の出力（CH1、1 V/div）", size=16, weight="bold")
    w, h = 300, 240
    for i, (title, per, tr, hi, lo, ring, rd) in enumerate((
            ("8.4 TTL 型（74LS04）：200 ns/div", 150, 2.0, 3.6, 0.2, 0.35, ["CH1 1.00V", "M 200ns", "f ≒ 1.000 MHz"]),
            ("8.5 CMOS 型（74HCU04）：20 ns/div", 150, 9.0, 4.9, 0.05, 0.0, ["CH1 1.00V", "M 20.0ns", "f ≒ 10.00 MHz"]))):
        x, y = 30 + i * 340, 70
        scope(s, x, y, w, h, title=title)
        base = y + h - 30
        vy = lambda v: base - v * (h / 8)
        wave_on(s, [(x + k, vy(edge(k + 1000, tr, per, hi, lo, ring))) for k in range(w)], Y1)
        readout(s, x + 8, y + 14, rd)
        arrow(s, x + 2, y + h - 12, x + per - 2, y + h - 12, color=ORANGE, w=1.5, both=True)
        s.text(x + per / 2, y + h - 22, "1 周期 ＝ 5 div", size=10, color="#fde68a")
    s.box(710, 80, 270, 230, ["読み取り例", "TTL 型：H 約 3.4〜3.8 V、", "　L 約 0.2 V（TTL の出力）", "　角にリンギングが出やすい",
                               "CMOS 型：0〜5 V だが", "　20 ns/div では角が丸く、", "　台形に近い形に見える", "周波数は水晶とほぼ同じ",
                               "（ずれは ±0.01% 以下）"], fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc56_meas_osc.svg")


def dc57_meas_bounce():
    s = SVG(1000, 380, "測定結果（期待値）：バウンシング")
    s.text(500, 26, "9.7 測定結果（期待値）：CH1 スイッチ側、CH2 RS-FF の出力（2 V/div）", size=16, weight="bold")
    x, y, w, h = 30, 60, 600, 260
    scope(s, x, y, w, h, note="横軸 100 μs/div。はね返りの数・間隔は押すたびに変わる")
    hi1, lo1 = y + 60, y + 120
    import random
    random.seed(3)
    p = [(x, hi1), (x + 120, hi1)]
    xx = x + 120
    for d in (4, 9, 3, 14, 6, 22, 5, 30):
        lv = lo1 if len(p) % 4 == 2 else lo1 + random.randint(-12, 0)
        p += [(xx, lv), (xx + d, lv), (xx + d, hi1 + random.randint(0, 25)), (xx + d + 3, hi1 + random.randint(0, 25))]
        xx += d + 3 + random.randint(2, 10)
    p += [(xx, lo1), (x + w, lo1)]
    wave_on(s, p, Y1)
    wave_on(s, [(x, y + 160), (x + 124, y + 160), (x + 126, y + 230), (x + w, y + 230)], C2)
    readout(s, x + 8, y + 14, ["CH1 2.00V", "CH2 2.00V", "M 100μs"])
    s.text(x + 300, y + 140, "↑ はね返り：約 0.1〜1 ms の間に数回〜十数回", size=11, color="#fde68a")
    s.text(x + 300, y + 215, "↑ 最初の接触で 1 回だけ切り替わる", size=11, color="#bae6fd")
    s.box(660, 70, 320, 250, ["読み取り例", "・CH1：はね返りの幅は 1 回ごと", "　にばらばら（数 μs〜数十 μs）",
                               "・はね返りが終わるまで", "　0.1〜数 ms かかる", "・CH2：最初の変化で確定し、", "　以後はまったく変化しない",
                               "・スイッチを戻すときも同じ", "　（CH1 が 0 → 5 V 側）"], fill=LYEL, stroke=ORANGE, size=12)
    save(s, "dc57_meas_bounce.svg")


def dc58_7seg_10_15():
    s = SVG(900, 230, "10〜15 を入力したときの表示（期待値）")
    s.text(450, 26, "8.7 測定結果（期待値）：第8章の論理式で 10〜15 を入力したときの表示", size=15, weight="bold")
    shown = {10: "abdefg", 11: "abcdfg", 12: "abcfg", 13: "acdfg", 14: "acdefg", 15: "abcfg"}
    for i, (n, segs) in enumerate(shown.items()):
        x = 70 + i * 135
        seg7(s, x, 60, segs, k=1.6)
        s.text(x + 26, 175, f"{n}（{n:04b}）", size=13, weight="bold")
    s.text(450, 210, "10：c が欠けた 8、11：尻尾付きの 9、12・15：9、13：5、14：尻尾付きの 6。ドントケアの囲み方で形は変わる", size=12, color=MUTED)
    save(s, "dc58_7seg_10_15.svg")


if __name__ == "__main__":
    dc55_meas_gates()
    dc56_meas_osc()
    dc57_meas_bounce()
    dc58_7seg_10_15()
