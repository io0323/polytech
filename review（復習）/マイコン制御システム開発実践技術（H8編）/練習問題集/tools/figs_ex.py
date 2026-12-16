"""マイコン制御システム開発実践技術（H8編）練習問題集：図解 SVG を生成する。
使い方: python3 tools/figs_ex.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import (SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, PURPLE, TEAL,
                    LBLUE, LRED, LGREEN, LYEL, LGRAY, LORANGE, LPURPLE)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


def mono(s, x, y, t, size=13, anchor="middle", color=INK, weight="normal"):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-family="monospace" text-anchor="{anchor}" '
          f'fill="{color}" font-weight="{weight}" dominant-baseline="middle" xml:space="preserve">{t}</text>')


def arrow(s, x1, y1, x2, y2, color=INK, w=2, dash=None):
    mk = {INK: "ahK", BLUE: "ahB", RED: "ahR", GREEN: "ahG", ORANGE: "ahO", PURPLE: "ahP"}.get(color, "ahK")
    s.line(x1, y1, x2, y2, color=color, w=w, marker=mk, dash=dash)


def cell(s, x, y, w, h, t, fill="#fff", stroke=INK, size=13, color=INK, weight="normal", mono_=True):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.2)
    if mono_:
        mono(s, x + w / 2, y + h / 2, t, size=size, color=color, weight=weight)
    else:
        s.text(x + w / 2, y + h / 2, t, size=size, color=color, weight=weight)


def bits(s, x, y, val, w=40, h=34, hl=(), hlfill=LYEL, size=14):
    """8 ビットを bit7 → bit0 の順に並べる"""
    for i in range(8):
        b = 7 - i
        v = (val >> b) & 1
        cell(s, x + i * w, y, w, h, str(v), fill=hlfill if b in hl else "#fff", size=size, weight="bold" if b in hl else "normal")


def bit_header(s, x, y, w=40, size=11):
    for i in range(8):
        s.text(x + i * w + w / 2, y, f"b{7 - i}", size=size, color=MUTED)


# ---------------------------------------------------------------- 1
def ex01_er0():
    s = SVG(900, 300, "ER0 の分け方")
    s.text(450, 26, "ER0 ＝ E0（上位 16 ビット）＋ R0（下位 16 ビット）＝ E0 ＋ R0H ＋ R0L", size=16, weight="bold")
    x0, w = 120, 160
    labels = [("12", "E0"), ("34", "E0"), ("56", "R0H"), ("78", "R0L")]
    s.text(60, 90, "変更前", size=14, weight="bold")
    for i, (v, _) in enumerate(labels):
        cell(s, x0 + i * w, 70, w, 40, "H'" + v, fill=LBLUE if i < 2 else (LORANGE if i == 2 else LGREEN), size=16)
    s.line(x0, 124, x0 + 2 * w - 6, 124, color=BLUE, w=3)
    s.text(x0 + w, 142, "E0 ＝ H'1234", size=13, color=BLUE, weight="bold")
    s.line(x0 + 2 * w + 6, 124, x0 + 4 * w, 124, color=GREEN, w=3)
    s.text(x0 + 3 * w, 142, "R0 ＝ H'5678", size=13, color=GREEN, weight="bold")
    s.text(x0 + 2.5 * w, 58, "R0H", size=12, color=ORANGE, weight="bold")
    s.text(x0 + 3.5 * w, 58, "R0L", size=12, color=GREEN, weight="bold")
    s.text(60, 200, "変更後", size=14, weight="bold")
    for i, v in enumerate(["12", "34", "AB", "78"]):
        cell(s, x0 + i * w, 180, w, 40, "H'" + v, fill=LYEL if i == 2 else "#fff", size=16, weight="bold" if i == 2 else "normal")
    s.text(450, 260, "MOV.B #H'AB,R0H は 8 ビットだけを書き換える → ER0 ＝ H'1234AB78（他の 24 ビットはそのまま）", size=13)
    save(s, "ex01_er0.svg")


def ex02_endian():
    s = SVG(960, 330, "ビッグエンディアンとアクセス幅")
    s.text(480, 26, "同じメモリでも、読む幅（.B・.W・.L）で値が変わる", size=16, weight="bold")
    addrs = ["FB80", "FB81", "FB82", "FB83"]
    vals = ["12", "34", "56", "78"]
    x0 = 100
    for i in range(4):
        mono(s, x0 + 40 + i * 100, 60, "H'" + addrs[i], size=12, color=MUTED)
        cell(s, x0 + i * 100, 72, 80, 36, "H'" + vals[i], fill=LGRAY, size=15)
    rows = [(".B", 1, "H'12", BLUE, LBLUE), (".W", 2, "H'1234", GREEN, LGREEN), (".L", 4, "H'12345678", ORANGE, LORANGE)]
    for j, (n, k, v, c, f) in enumerate(rows):
        y = 140 + j * 56
        s.rect(x0 - 4, y, k * 100 - 16, 36, fill=f, stroke=c, sw=2, rx=6)
        s.text(x0 - 30, y + 18, n, size=15, weight="bold", color=c)
        mono(s, x0 + 460, y + 18, f"{v}（{k} バイト：FB80〜{addrs[k-1]}）" if k > 1 else f"{v}（1 バイト：FB80 のみ）", size=13, anchor="start", color=c)
    s.text(480, 312, "H8 はビッグエンディアン：小さい番地にある H'12 が、いつも値の上位側になる", size=13, color=MUTED)
    save(s, "ex02_endian.svg")


# ---------------------------------------------------------------- 2
def ex03_led6():
    s = SVG(980, 330, "PCR6・PDR6 と内蔵 LED")
    s.text(490, 26, "PCR6 ＝ 向き（1：出力）、PDR6 ＝ 値（負論理：0 で点灯）", size=16, weight="bold")
    x0 = 180
    bit_header(s, x0, 58)
    s.text(150, 82, "PCR6 ← H'11", size=13, anchor="end", weight="bold")
    bits(s, x0, 65, 0x11, hl=(4, 0))
    s.text(x0 + 40 * 8 + 20, 82, "b4・b0 だけ出力（P64・P60）", size=12.5, anchor="start")
    cases = [("橙だけ点灯", 0x10, "b0＝0（橙 ON）、b4＝1（緑 OFF）"), ("緑だけ点灯", 0x01, "b4＝0（緑 ON）、b0＝1（橙 OFF）"),
             ("両方点灯", 0x00, ""), ("両方消灯", 0x11, "")]
    for i, (t, v, n) in enumerate(cases):
        y = 120 + i * 48
        s.text(150, y + 17, f"PDR6 ← H'{v:02X}", size=13, anchor="end", weight="bold")
        bits(s, x0, y, v, hl=(4, 0))
        s.text(x0 + 340, y + 17, t, size=13, anchor="start", weight="bold", color=ORANGE if "橙" in t else (GREEN if "緑" in t else INK))
        if n:
            s.text(x0 + 470, y + 17, n, size=12, anchor="start", color=MUTED)
    s.text(490, 316, "出力にしていないビット（b7〜b5・b3〜b1）の値は端子に出ないので、0 でも 1 でも LED には影響しない", size=12.5, color=MUTED)
    save(s, "ex03_led6.svg")


def ex04_stack():
    s = SVG(1000, 440, "BSR・PUSH.L・POP.L・RTS と SP")
    s.text(500, 26, "スタックは下（小さい番地）へ伸びる。SP は常に「最後に積んだデータ」の番地", size=16, weight="bold")
    addrs = ["FF7A", "FF7B", "FF7C", "FF7D", "FF7E", "FF7F", "FF80"]
    content = ["12", "34", "56", "78", "08", "10", "—"]
    cols = [LORANGE] * 4 + [LBLUE] * 2 + [LGRAY]
    x0, y0 = 90, 100
    for i, (a, c, f) in enumerate(zip(addrs, content, cols)):
        y = y0 + i * 40
        mono(s, x0 - 8, y + 18, "H'" + a, size=12.5, anchor="end", color=MUTED)
        cell(s, x0, y, 120, 36, ("H'" + c) if c != "—" else "（ユーザ RAM の外）", fill=f, size=12.5 if c != "—" else 10)
    s.text(x0 + 60, y0 + 7 * 40 + 16, "ER0 の 4 バイト（上位から）", size=11, color=ORANGE)
    s.text(x0 + 60, y0 + 7 * 40 + 34, "戻り番地 H'0810（2 バイト）", size=11, color=BLUE)
    steps = [("BSR 直前", "FF80", 6), ("BSR 直後", "FF7E", 4), ("PUSH.L 直後", "FF7A", 0), ("POP.L 直後", "FF7E", 4), ("RTS 直後", "FF80", 6)]
    for i, (t, sp, k) in enumerate(steps):
        x = 300 + i * 136
        s.text(x + 55, 62, t, size=12.5, weight="bold")
        mono(s, x + 55, 84, "SP＝H'" + sp, size=12.5, color=RED, weight="bold")
        for r in range(7):
            s.line(x + 10, y0 + r * 40 + 18, x + 100, y0 + r * 40 + 18, color="#e5e7eb", w=1)
        y = y0 + k * 40
        s.rect(x + 20, y + 4, 70, 28, fill=LRED, stroke=RED, sw=1.5, rx=4)
        s.text(x + 55, y + 18, "◀ SP", size=12.5, color=RED, weight="bold")
    s.text(600, 420, "BSR：SP−2 して戻り番地を書く／PUSH.L：SP−4 して ER0 を書く／POP.L：読んで SP＋4／RTS：読んで SP＋2", size=12, color=MUTED)
    save(s, "ex04_stack.svg")


def ex05_timer():
    s = SVG(980, 300, "timer の PUSH・POP")
    s.text(490, 26, "PUSH・POP がないと、呼び出し元の R0L（LED の値）が 0 に変わってしまう", size=16, weight="bold")
    s.rect(40, 54, 430, 220, fill=LGREEN, stroke=GREEN, sw=1.5, rx=10)
    s.text(255, 76, "○ 保存あり", size=14, weight="bold", color=GREEN)
    code1 = ["timer: push.l ER0", "       mov.l  #回数,ER0", "T1:    dec.l  #1,ER0", "       nop", "       bne    T1", "       pop.l  ER0", "       rts"]
    for i, t in enumerate(code1):
        mono(s, 60, 104 + i * 22, t, size=12.5, anchor="start", color=GREEN if "push" in t or "pop" in t else INK)
    s.text(255, 262, "戻ったとき ER0 は呼ぶ前と同じ", size=12.5, color=GREEN, weight="bold")
    s.rect(510, 54, 430, 220, fill=LRED, stroke=RED, sw=1.5, rx=10)
    s.text(725, 76, "✕ PUSH・POP を両方除く", size=14, weight="bold", color=RED)
    code2 = ["timer: mov.l  #回数,ER0", "T1:    dec.l  #1,ER0", "       nop", "       bne    T1", "       rts"]
    for i, t in enumerate(code2):
        mono(s, 530, 104 + i * 22, t, size=12.5, anchor="start")
    s.text(725, 226, "ループが終わるのは ER0 ＝ 0 のとき", size=12.5, color=RED)
    s.text(725, 250, "→ 戻ったとき R0L ＝ H'00（全 LED 点灯の値）", size=12.5, color=RED, weight="bold")
    save(s, "ex05_timer.svg")


# ---------------------------------------------------------------- 3
def ex06_sw_mask():
    s = SVG(1000, 360, "PDR5 の読み値とマスク")
    s.text(500, 26, "AND #H'11 で SW4（b4）と SW0（b0）だけを残す", size=16, weight="bold")
    x0 = 200
    bit_header(s, x0, 56)
    vals = [0xA6, 0xF7, 0x5B, 0xCC]
    for i, v in enumerate(vals):
        y = 66 + i * 52
        s.text(170, y + 17, f"H'{v:02X}", size=14, anchor="end", weight="bold")
        bits(s, x0, y, v, hl=(4, 0))
        m = v & 0x11
        mono(s, x0 + 340, y + 17, f"AND H'11 → H'{m:02X}", size=13, anchor="start")
        sw4 = "ON" if not (v >> 4) & 1 else "OFF"
        sw0 = "ON" if not v & 1 else "OFF"
        s.text(x0 + 520, y + 17, f"SW4 {sw4}・SW0 {sw0}", size=13, anchor="start", weight="bold", color=RED if sw4 == "ON" else MUTED)
    s.text(500, 300, "黄色の 2 ビット（b4・b0）が同じなら、他のビットが違っても結果は同じ", size=13.5, weight="bold")
    s.text(500, 326, "SW は負論理：押していない ＝ 1、押している ＝ 0", size=12.5, color=MUTED)
    save(s, "ex06_sw_mask.svg")


def ex07_polling():
    s = SVG(1000, 300, "ポーリングで読み落とす押下")
    s.text(500, 26, "SW4 を読むのは timer が終わったあとの一瞬だけ", size=16, weight="bold")
    x0, x1 = 80, 940
    s.line(x0, 150, x1, 150, color=MUTED, w=1.5)
    segs = [(80, 260, "timer（点灯）", LORANGE), (270, 450, "timer（消灯）", LGRAY), (470, 650, "timer（点灯）", LORANGE), (660, 840, "timer（消灯）", LGRAY)]
    for a, b, t, f in segs:
        s.rect(a, 100, b - a, 40, fill=f, stroke=MUTED, sw=1, rx=4)
        s.text((a + b) / 2, 120, t, size=12)
    for x in (262, 460, 652, 850):
        s.line(x, 92, x, 160, color=BLUE, w=2.5)
        s.text(x, 176, "SW4 読取り", size=11, color=BLUE)
    s.rect(300, 200, 90, 26, fill=LRED, stroke=RED, sw=1.5, rx=4)
    s.text(345, 213, "短い押下", size=11.5, color=RED, weight="bold")
    s.text(345, 244, "読取りの間に終わる → 見えない", size=11.5, color=RED)
    s.rect(620, 200, 90, 26, fill=LGREEN, stroke=GREEN, sw=1.5, rx=4)
    s.text(665, 213, "長い押下", size=11.5, color=GREEN, weight="bold")
    s.text(665, 244, "読取りの瞬間と重なる → 止まる", size=11.5, color=GREEN)
    s.line(652, 160, 652, 200, color=GREEN, w=1.5, dash="3,3")
    s.text(500, 284, "押している時間が「読取りの間隔（timer 1 回分以上）」より長くないと検出されない", size=13)
    save(s, "ex07_polling.svg")


# ---------------------------------------------------------------- 4
def ex08_led_ports():
    s = SVG(1000, 320, "LED0〜7 の接続信号")
    s.text(500, 26, "ポート 1 には P13 がないので、LED3 だけ P70 を使う", size=16, weight="bold")
    sig = ["P10", "P11", "P12", "P70", "P14", "P15", "P16", "P17"]
    pin = ["8", "7", "6", "1", "5", "4", "3", "2"]
    x0, w = 120, 100
    s.text(100, 80, "LED", size=13, anchor="end", weight="bold")
    s.text(100, 124, "信号", size=13, anchor="end", weight="bold")
    s.text(100, 168, "CN10 ピン", size=13, anchor="end", weight="bold")
    for i in range(8):
        x = x0 + (7 - i) * w
        cell(s, x, 62, w, 36, str(i), fill=LGRAY, size=14, weight="bold")
        cell(s, x, 106, w, 36, sig[i], fill=LYEL if i == 3 else LBLUE, size=14, weight="bold")
        cell(s, x, 150, w, 36, pin[i], size=13)
    s.text(500, 220, "PDR1 の b3（P13）は端子が存在しない → LED3 の値は PDR7 の b0（P70）へ別に書く", size=13.5)
    s.text(500, 250, "書き方：値を NOT したあと PDR1 に書き、同じ値を 3 回右シフトして b3 を b0 へ移してから PDR7 に書く", size=13, color=MUTED)
    s.text(500, 280, "（LED の並びは左が LED7、右が LED0 ＝ ビットの並びと同じ）", size=12, color=MUTED)
    save(s, "ex08_led_ports.svg")


def ex09_shift():
    s = SVG(1000, 430, "シフトと OR で 0 を移動する")
    s.text(500, 26, "初期値 H'CF（b5・b4 ＝ 0）から SHLL → OR #H'01 をくり返す", size=16, weight="bold")
    x0 = 230
    bit_header(s, x0, 56, w=36)
    seq = [(0xCF, "書込み①", "LED5・LED4"), (0x9F, "書込み②", "LED6・LED5"), (0x3F, "書込み③", "LED7・LED6"),
           (0x7F, "書込み④", "LED7 だけ（2 灯 → 1 灯）"), (0xFF, "終了判定", "書かれない（全消灯の値）")]
    for i, (v, t, n) in enumerate(seq):
        y = 66 + i * 58
        s.text(130, y + 17, t, size=13, anchor="end", weight="bold", color=RED if t == "終了判定" else INK)
        mono(s, 200, y + 17, f"H'{v:02X}", size=14, anchor="end", weight="bold")
        zs = tuple(b for b in range(8) if not (v >> b) & 1)
        bits(s, x0, y, v, w=36, h=32, hl=zs, hlfill=LORANGE, size=13)
        s.text(x0 + 300, y + 16, n, size=13, anchor="start", color=RED if t == "終了判定" else INK)
        if i < len(seq) - 1:
            nv = (v << 1) & 0xFF
            mono(s, x0 + 530, y + 40, f"SHLL → H'{nv:02X}、OR #H'01 → H'{nv | 1:02X}", size=11.5, anchor="start", color=MUTED)
    s.text(500, 410, "橙色 ＝ 0 のビット（負論理なので点灯する LED）", size=12.5, color=ORANGE)
    save(s, "ex09_shift.svg")


def ex10_not_shift():
    s = SVG(1000, 330, "論理マスク → NOT → PDR1・PDR7")
    s.text(500, 26, "点灯 ＝ 1 のマスクを NOT で負論理に直し、LED3 だけ 3 回右シフトで P70 へ", size=16, weight="bold")
    x0 = 300
    bit_header(s, x0, 58, w=36)
    rows = [("論理マスク（LED0・2・5・7）", 0xA5, (7, 5, 2, 0), LBLUE), ("NOT → PDR1 へ", 0x5A, (), LYEL),
            ("SHLR ×1", 0x2D, (), "#fff"), ("SHLR ×2", 0x16, (), "#fff"), ("SHLR ×3 → PDR7 へ", 0x0B, (0,), LORANGE)]
    for i, (t, v, hl, f) in enumerate(rows):
        y = 66 + i * 48
        s.text(200, y + 16, t, size=12.5, anchor="end", weight="bold")
        mono(s, 270, y + 16, f"H'{v:02X}", size=14, anchor="end", weight="bold")
        bits(s, x0, y, v, w=36, h=32, hl=hl, hlfill=f, size=13)
    s.text(x0 + 300, 114, "b3＝1 → P13 はないので影響なし", size=12, anchor="start", color=MUTED)
    s.text(x0 + 300, 274, "b0＝1 → P70 ＝ H → LED3 消灯（正しい）", size=12, anchor="start", color=ORANGE)
    s.text(500, 316, "LED3 だけ点灯（論理マスク H'08）なら NOT → H'F7、3 回右シフト → H'1E（b0＝0 で LED3 点灯）", size=12.5)
    save(s, "ex10_not_shift.svg")


# ---------------------------------------------------------------- 5
def ex11_sw8():
    s = SVG(1000, 380, "SW8_DATA の作り方")
    s.text(500, 26, "PDR5 の下位 6 ビット ＋ PDR6 の上位 2 ビット → OR → NOT", size=16, weight="bold")
    x0 = 300
    bit_header(s, x0, 58, w=36)
    rows = [("PDR5 AND H'3F（SW5〜SW0）", 0x3B, (5, 4, 3, 2, 1, 0), LBLUE), ("PDR6 AND H'C0（SW7・SW6）", 0x40, (7, 6), LGREEN),
            ("OR（負論理のまま 1 バイトに）", 0x7B, (), "#fff"), ("NOT → SW8_DATA（押下 ＝ 1）", 0x84, (7, 2), LYEL)]
    for i, (t, v, hl, f) in enumerate(rows):
        y = 66 + i * 54
        s.text(200, y + 16, t, size=12.5, anchor="end", weight="bold")
        mono(s, 270, y + 16, f"H'{v:02X}", size=14, anchor="end", weight="bold")
        bits(s, x0, y, v, w=36, h=32, hl=hl, hlfill=f, size=13)
    s.text(x0 + 300, 66 + 3 * 54 + 16, "b7＝1 → SW7、b2＝1 → SW2 を押している", size=13, anchor="start", color=RED, weight="bold")
    s.text(500, 330, "ビット番号 ＝ SW 番号になるようにまとめると、1 バイトの比較で 8 個の SW を判定できる", size=13)
    s.text(500, 354, "（PDR6 の b5〜b0 は LED など別の用途なので、AND H'C0 で消してから OR する）", size=12, color=MUTED)
    save(s, "ex11_sw8.svg")


def ex12_flags():
    s = SVG(1000, 300, "BEQ は Z フラグしだい")
    s.text(500, 26, "BEQ は「直前に Z フラグを変えた命令」の結果で分岐する", size=16, weight="bold")
    s.box(40, 70, 220, 60, ["off：", "消灯の値を用意"], fill=LGRAY, stroke=MUTED, size=13)
    arrow(s, 262, 100, 318, 100, w=2)
    s.box(320, 60, 300, 80, ["BSR LED8_ON", "（中で NOT・SHLR・MOV.B が", "Z フラグを書き換える）"], fill=LORANGE, stroke=ORANGE, size=12.5)
    arrow(s, 622, 100, 678, 100, w=2)
    s.path("M780,60 L860,100 L780,140 L700,100 Z", fill=LYEL, color=ORANGE, w=1.8)
    s.text(780, 94, "BEQ loop", size=12.5, weight="bold")
    s.text(780, 112, "Z＝1 ？", size=12)
    arrow(s, 862, 100, 960, 100, color=GREEN, w=2)
    s.text(912, 88, "Z＝1", size=11, color=GREEN)
    s.text(960, 120, "loop", size=12, anchor="end", color=GREEN, weight="bold")
    arrow(s, 780, 142, 780, 196, color=RED, w=2)
    s.text(790, 172, "Z＝0", size=11, color=RED, anchor="start")
    s.box(660, 198, 240, 50, ["次の行へ落ちる", "（意図しない処理へ）"], fill=LRED, stroke=RED, size=12.5)
    s.text(320, 196, "直前の値が 0 なら Z＝1、0 以外なら Z＝0", size=13)
    s.text(320, 224, "→ 値によって戻ったり戻らなかったりする", size=13, color=RED)
    s.text(320, 260, "修正案：BEQ loop を BRA loop にする（無条件分岐）", size=13.5, weight="bold", color=GREEN)
    save(s, "ex12_flags.svg")


# ---------------------------------------------------------------- 6
def ex13_vectors():
    s = SVG(980, 360, "リセットベクタと WKP のベクタ")
    s.text(490, 26, "ベクタに入っているのは「番地」。処理が始まるのはその番地から", size=16, weight="bold")
    x0 = 80
    rows = [("H'0000", "リセット", "H'0400", LYEL), ("H'0002〜", "（E8a などが使用）", "", LGRAY), ("…", "", "", "#fff"),
            ("H'0024", "WKP（ベクタ番号 18）", "wkp の番地", LORANGE), ("…", "", "", "#fff")]
    for i, (a, n, v, f) in enumerate(rows):
        y = 60 + i * 40
        mono(s, x0, y + 18, a, size=13, anchor="start", color=MUTED)
        cell(s, x0 + 100, y, 180, 36, v, fill=f, size=13)
        s.text(x0 + 300, y + 18, n, size=12.5, anchor="start")
    s.box(560, 60, 360, 70, ["H'0400：_PowerON_Reset", "SP・CCR・ポートなどの初期設定 → メイン"], fill=LYEL, stroke=ORANGE, size=12.5)
    s.box(560, 196, 360, 70, ["wkp：割込み処理ルーチン", "（最後は RTE で元の場所へ戻る）"], fill=LORANGE, stroke=ORANGE, size=12.5)
    arrow(s, x0 + 282, 78, 556, 95, color=ORANGE, w=2)
    arrow(s, x0 + 282, 198, 556, 231, color=ORANGE, w=2)
    s.text(490, 300, "リセット：PC ← (H'0000)　／　WKP 割込み：PC・CCR をスタックへ退避 → PC ← (H'0024)", size=13)
    s.text(490, 326, "CPU は H'0000 や H'0024 の中身を「命令」として実行するのではない", size=12.5, color=MUTED)
    save(s, "ex13_vectors.svg")


def ex14_edge():
    s = SVG(980, 300, "負論理 SW と立上りエッジ")
    s.text(490, 26, "負論理の SW0：押すと H → L（立下り）、離すと L → H（立上り）", size=16, weight="bold")
    x0, yH, yL = 120, 90, 160
    s.text(100, yH, "H", size=13, anchor="end")
    s.text(100, yL, "L", size=13, anchor="end")
    s.poly([(x0, yH), (330, yH), (330, yL), (620, yL), (620, yH), (880, yH)], color=BLUE, w=3)
    s.text(225, 70, "離している", size=12, color=MUTED)
    s.text(475, 180, "押している", size=12, color=MUTED)
    s.text(750, 70, "離している", size=12, color=MUTED)
    s.rect(300, 200, 60, 26, fill=LGRAY, stroke=MUTED, sw=1, rx=4)
    s.text(330, 213, "立下り", size=12)
    s.text(330, 244, "IEGR2 b0＝0 のとき要求", size=11.5, color=MUTED)
    s.rect(590, 200, 60, 26, fill=LRED, stroke=RED, sw=1.5, rx=4)
    s.text(620, 213, "立上り", size=12, color=RED, weight="bold")
    s.text(620, 244, "IEGR2 b0＝1 のとき要求", size=11.5, color=RED, weight="bold")
    s.line(330, 186, 330, 200, color=MUTED, w=1.2)
    s.line(620, 186, 620, 200, color=RED, w=1.2)
    s.text(490, 282, "b0 ＝ 1 にすると、SW0 を「離した瞬間」に割込み要求が発生する", size=13.5, weight="bold")
    save(s, "ex14_edge.svg")


def ex15_wkp_enable():
    s = SVG(1000, 300, "WKP 割込みの許可条件")
    s.text(500, 26, "3 つのスイッチがすべて「入」で、はじめて CPU が割込みを受け付ける", size=16, weight="bold")
    items = [("PMR5 の b0 ＝ 1", "端子の機能選択", "P50 を WKP0 端子として使う", LBLUE, BLUE),
             ("IENR1 の b5（IENWP）＝ 1", "割込み要因の許可", "WKP 割込みを出してよい", LGREEN, GREEN),
             ("CCR の I ＝ 0", "CPU 全体のマスク", "割込みを受け付ける状態", LORANGE, ORANGE)]
    for i, (a, b, c, f, st) in enumerate(items):
        x = 30 + i * 330
        s.box(x, 60, 280, 110, [a, b, c], fill=f, stroke=st, size=13)
        if i < 2:
            arrow(s, x + 282, 115, x + 328, 115, w=2)
    s.box(330, 196, 340, 56, ["エッジ検出 → IWPR のフラグ → 割込み受付"], fill=LYEL, stroke=ORANGE, size=13)
    s.text(500, 280, "どれか 1 つでも「切」なら、エッジがあっても wkp には飛ばない", size=13, color=MUTED)
    save(s, "ex15_wkp_enable.svg")


def ex16_isr_er0():
    s = SVG(1000, 330, "割込み処理での ER0 の破壊")
    s.text(500, 26, "RTE が戻すのは PC と CCR だけ。ER0 は自分で守る", size=16, weight="bold")
    s.rect(30, 56, 440, 230, fill=LRED, stroke=RED, sw=1.5, rx=10)
    s.text(250, 78, "✕ 今のまま", size=14, weight="bold", color=RED)
    for i, t in enumerate(["割込み直前　ER0 ＝ H'00001234", "wkp:  …（処理）…", "      mov.b #H'20,R0L", "      mov.b R0L,@IENR1", "      rte"]):
        mono(s, 50, 110 + i * 26, t, size=12.5, anchor="start")
    s.text(250, 250, "戻ったあと ER0 ＝ H'00001220", size=13.5, color=RED, weight="bold")
    s.rect(530, 56, 440, 230, fill=LGREEN, stroke=GREEN, sw=1.5, rx=10)
    s.text(750, 78, "○ 修正案", size=14, weight="bold", color=GREEN)
    for i, t in enumerate(["wkp:  push.l ER0", "      …（処理）…", "      mov.b #H'20,R0L", "      mov.b R0L,@IENR1", "      pop.l ER0", "      rte"]):
        mono(s, 550, 110 + i * 24, t, size=12.5, anchor="start", color=GREEN if "push" in t or "pop" in t else INK)
    s.text(750, 264, "戻ったあと ER0 ＝ H'00001234", size=13.5, color=GREEN, weight="bold")
    s.text(500, 314, "割込みはメインのどの命令の途中でも入りうるので、使うレジスタはすべて保存・復帰する", size=12.5, color=MUTED)
    save(s, "ex16_isr_er0.svg")


ALL = [ex01_er0, ex02_endian, ex03_led6, ex04_stack, ex05_timer, ex06_sw_mask, ex07_polling, ex08_led_ports,
       ex09_shift, ex10_not_shift, ex11_sw8, ex12_flags, ex13_vectors, ex14_edge, ex15_wkp_enable, ex16_isr_er0]

if __name__ == "__main__":
    for f in ALL:
        f()
    print(f"{len(ALL)} figures -> {os.path.abspath(OUT)}")
