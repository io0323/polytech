"""マイコン制御システム開発実践技術（H8編）：図解 SVG を生成する。
使い方: python3 tools/figs_h8.py [出力フォルダ]（省略時は images/）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svglib import (SVG, INK, MUTED, BLUE, RED, GREEN, ORANGE, PURPLE, TEAL,
                    LBLUE, LRED, LGREEN, LYEL, LGRAY, LORANGE, LPURPLE)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)
LTEAL = "#ccfbf1"


def save(s, name):
    s.save(os.path.join(OUT, name))


def mono(s, x, y, t, size=13, anchor="middle", color=INK, weight="normal"):
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-family="monospace" text-anchor="{anchor}" '
          f'fill="{color}" font-weight="{weight}" dominant-baseline="middle">{t}</text>')


def arrow(s, x1, y1, x2, y2, color=INK, w=2, both=False, dash=None):
    mk = {INK: "ahK", BLUE: "ahB", RED: "ahR", GREEN: "ahG", ORANGE: "ahO", PURPLE: "ahP"}.get(color, "ahK")
    s.line(x1, y1, x2, y2, color=color, w=w, marker=mk, start_marker=mk if both else None, dash=dash)


def cell(s, x, y, w, h, t, fill="#fff", stroke=INK, size=13, color=INK, weight="normal", mono_=False):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.2)
    if mono_:
        mono(s, x + w / 2, y + h / 2, t, size=size, color=color, weight=weight)
    else:
        s.text(x + w / 2, y + h / 2, t, size=size, color=color, weight=weight)


# ---------------------------------------------------------------- 第1章
def h01_mcu():
    s = SVG(980, 360, "マイコンとは")
    s.text(490, 26, "コンピュータの 5 つの機能を 1 個の IC に入れたものがワンチップマイコン", size=17, weight="bold")
    funcs = [("入力機能", "SW・センサ"), ("出力機能", "LED・モータ"), ("記憶機能", "ROM・RAM"), ("演算機能", "ALU"), ("制御機能", "命令の解読")]
    for i, (a, b) in enumerate(funcs):
        y = 60 + i * 56
        s.box(40, y, 200, 44, [a], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
        s.text(255, y + 22, b, size=12, anchor="start", color=MUTED)
    s.path("M380,62 C400,62 400,200 420,200 C400,200 400,334 380,334", color=MUTED, w=2)
    arrow(s, 440, 200, 520, 200, color=BLUE, w=4)
    s.rect(540, 90, 300, 220, fill="#374151", stroke=INK, sw=2, rx=10)
    for k in range(8):
        s.rect(556 + k * 34, 76, 12, 14, fill="#9ca3af", stroke="none")
        s.rect(556 + k * 34, 310, 12, 14, fill="#9ca3af", stroke="none")
    s.text(690, 140, "ワンチップマイコン", size=16, color="#fff", weight="bold")
    s.text(690, 166, "（H8/36064 など）", size=12, color="#e5e7eb")
    for i, t in enumerate(("CPU", "ROM", "RAM", "I/O")):
        s.box(560 + i * 70, 200, 60, 70, [t], fill=LTEAL, stroke=TEAL, size=14, weight="bold")
    s.text(870, 200, "機器に組み込む", size=12, anchor="start", color=MUTED)
    s.text(870, 220, "小型コンピュータ", size=12, anchor="start", color=MUTED)
    save(s, "h01_mcu.svg")


def h02_io_flow():
    s = SVG(980, 250, "入力 → 判断・処理 → 出力")
    s.text(490, 26, "マイコンを使った製品の共通点：入力 → 判断・処理 → 出力", size=17, weight="bold")
    items = [("入力", ["温度センサ", "ボタン・SW"], LBLUE, BLUE), ("判断・処理", ["マイコン（プログラム）"], LYEL, ORANGE),
             ("出力", ["モータ・ヒータ", "LED"], LGREEN, GREEN)]
    for i, (t, sub, f, c) in enumerate(items):
        x = 60 + i * 310
        s.box(x, 60, 240, 60, [t], fill=f, stroke=c, size=17, weight="bold")
        for k, u in enumerate(sub):
            s.text(x + 120, 145 + k * 20, u, size=13, color=MUTED)
        if i < 2:
            arrow(s, x + 248, 90, x + 302, 90, color=INK, w=3)
    s.text(490, 215, "例：エアコン（温度 → 判断 → 運転を調整）、洗濯機（ボタン → 判断 → モータ）。実習では SW → マイコン → LED", size=13)
    save(s, "h02_io_flow.svg")


# ---------------------------------------------------------------- 第2章
def h03_bus():
    s = SVG(980, 430, "マイコンのアーキテクチャ（バス）")
    s.text(490, 26, "CPU・ROM・RAM・I/O は 3 種類のバスでつながっている", size=17, weight="bold")
    s.box(40, 90, 150, 220, ["CPU", "", "（算術論理", "演算器を内蔵）"], fill=LTEAL, stroke=TEAL, size=15, weight="bold")
    blocks = [("ROM", 300), ("RAM", 500), ("I/O", 700)]
    for t, x in blocks:
        s.box(x, 160, 140, 110, [t], fill=LTEAL, stroke=TEAL, size=18, weight="bold")
    # データバス
    s.line(190, 80, 900, 80, color=BLUE, w=4)
    s.text(560, 66, "データバス（何を：データ・命令。双方向）", size=13, color=BLUE, weight="bold")
    for t, x in blocks:
        arrow(s, x + 40, 80, x + 40, 158, color=BLUE, w=2, both=True)
    arrow(s, 115, 88, 115, 80, color=BLUE, w=2)
    s.line(115, 80, 190, 80, color=BLUE, w=4)
    # アドレスバス
    s.line(190, 130, 860, 130, color=RED, w=4)
    s.text(560, 116, "アドレスバス（どこ：番地。CPU → 各部）", size=13, color=RED, weight="bold")
    for t, x in blocks:
        arrow(s, x + 100, 130, x + 100, 158, color=RED, w=2)
    # コントロールバス
    s.line(115, 310, 115, 360, color=GREEN, w=4)
    s.line(115, 360, 860, 360, color=GREEN, w=4)
    s.text(560, 380, "コントロールバス（どうする：読む・書く・タイミングなどの制御信号）", size=13, color=GREEN, weight="bold")
    for t, x in blocks:
        arrow(s, x + 70, 360, x + 70, 272, color=GREEN, w=2, both=True)
    arrow(s, 840, 215, 930, 215, color=INK, w=3)
    s.text(935, 205, "外部へ", size=12, anchor="start")
    s.text(935, 225, "（端子）", size=12, anchor="start")
    s.text(490, 412, "H8/300H の CPU は演算器が 16 ビット幅 → 8 ビット CPU より大きな数を一度に計算できる", size=12, color=MUTED)
    save(s, "h03_bus.svg")


def h04_hw_sw():
    s = SVG(980, 330, "ハードウェアとソフトウェアの関係")
    s.text(490, 26, "プログラムが I/O レジスタに書くと、端子の電圧が変わり、LED が点く", size=17, weight="bold")
    s.box(30, 70, 190, 110, ["ソフトウェア", "MOV.B R0L,@PDR6"], fill=LYEL, stroke=ORANGE, size=14, weight="bold")
    arrow(s, 226, 125, 290, 125, w=3)
    s.text(258, 108, "書き込み", size=11, color=MUTED)
    s.rect(296, 70, 230, 110, fill=LTEAL, stroke=TEAL, sw=1.5, rx=10)
    s.text(411, 90, "I/O レジスタ PDR6", size=14, weight="bold")
    for k in range(8):
        v = "1" if k == 7 else "0"
        cell(s, 306 + k * 26, 110, 26, 30, v, fill=LRED if v == "1" else "#fff", size=13, weight="bold")
        s.text(319 + k * 26, 154, str(7 - k), size=10, color=MUTED)
    s.text(411, 170, "ビット 0 が 1", size=11, color=RED)
    arrow(s, 532, 125, 600, 125, w=3)
    s.box(606, 70, 150, 110, ["端子 P60", "0 V → 5 V"], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    arrow(s, 762, 125, 820, 125, w=3)
    s.circle(860, 125, 26, fill="#fecaca", stroke=RED, sw=3)
    s.text(860, 125, "LED", size=12, weight="bold", color=RED)
    s.text(860, 170, "点灯", size=13, weight="bold", color=RED)
    s.box(60, 220, 860, 80, ["ハードウェア：CPU・メモリ・SW・LED などの物理的な部品　　ソフトウェア：CPU に実行させる命令の集まり",
                              "どのビットがどの端子か、どの LED につながるかは、ハードウェアマニュアル・回路図で調べる"],
          fill=LGRAY, stroke=MUTED, size=13)
    save(s, "h04_hw_sw.svg")


# ---------------------------------------------------------------- 第3章
def h05_cycle():
    s = SVG(980, 360, "CPU の工程動作")
    s.text(490, 26, "CPU は 5 つの工程をくり返してプログラムを実行する", size=17, weight="bold")
    steps = [("① 命令フェッチ", "メモリから命令を取り出す", 120, 120), ("② 命令デコード", "命令の意味を解読", 400, 120),
             ("③ 読み取り", "レジスタ・メモリから値を読む", 700, 120), ("④ 演算", "ALU で計算・転送", 700, 270),
             ("⑤ 書き込み", "結果をレジスタ・メモリへ", 400, 270)]
    for t, sub, x, y in steps:
        s.add(f'<ellipse cx="{x + 90}" cy="{y}" rx="110" ry="38" fill="{LBLUE}" stroke="{BLUE}" stroke-width="2"/>')
        s.text(x + 90, y - 9, t, size=14, weight="bold")
        s.text(x + 90, y + 12, sub, size=11, color=MUTED)
    arrow(s, 322, 120, 378, 120, w=3)
    arrow(s, 602, 120, 678, 120, w=3)
    arrow(s, 790, 160, 790, 230, w=3)
    arrow(s, 678, 270, 602, 270, w=3)
    s.path("M378,270 C250,270 210,220 210,160", color=INK, w=3, marker="ahK")
    s.text(255, 236, "次の命令へ", size=12, color=MUTED)
    s.text(490, 335, "取り出す命令の番地は PC（プログラムカウンタ）が示す。命令を取り出すたびに PC は次の命令の番地へ進む", size=13)
    save(s, "h05_cycle.svg")


def h06_cpu_detail():
    s = SVG(980, 520, "CPU とメモリのやり取り")
    s.text(490, 26, "1 つの命令を実行するときの流れ（番号は工程の順）", size=17, weight="bold")
    # メモリ
    s.text(150, 60, "メモリ", size=14, weight="bold")
    rows = [("0000 番地", ""), ("…", ""), ("1000 番地", "命令（オペコード）"), ("1001 番地", "オペランド"), ("1002 番地", "オペランド"),
            ("…", ""), ("1500 番地", "データ"), ("…", ""), ("FFFF 番地", "")]
    for i, (a, v) in enumerate(rows):
        y = 72 + i * 40
        s.text(90, y + 20, a, size=11, anchor="end", color=MUTED)
        fill = LYEL if "命令" in v or "オペ" in v else (LGREEN if v == "データ" else "#fff")
        cell(s, 100, y, 170, 40, v, fill=fill, size=12)
    s.rect(98, 150, 174, 124, fill="none", stroke=ORANGE, sw=2.5, dash="6 4")
    s.text(285, 212, "1 つの命令", size=11, anchor="start", color=ORANGE)
    # PC
    s.box(20, 440, 120, 50, ["PC ＝ 1000"], fill=LPURPLE, stroke=PURPLE, size=13, weight="bold")
    arrow(s, 140, 465, 180, 465, color=PURPLE)
    s.text(185, 465, "次に取り出す命令の番地", size=11, anchor="start", color=PURPLE)
    # CPU
    s.rect(420, 60, 530, 430, fill=LGRAY, stroke=INK, sw=2, rx=12)
    s.text(685, 80, "CPU", size=15, weight="bold")
    s.box(440, 100, 200, 160, ["レジスタ", "", "命令レジスタ", "オペランド", "データ"], fill="#fff", stroke=MUTED, size=13)
    s.box(720, 110, 200, 80, ["制御装置", "（デコーダ）"], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    s.poly([(740, 300), (900, 300), (860, 380), (780, 380)], fill=LORANGE, color=ORANGE, w=2, close=True)
    s.text(820, 335, "ALU", size=15, weight="bold")
    s.text(820, 357, "（演算装置）", size=11)
    s.box(440, 320, 200, 60, ["結果"], fill="#fff", stroke=MUTED, size=13)
    arrow(s, 272, 190, 438, 140, color=RED, w=2.5)
    s.text(330, 140, "① フェッチ", size=12, color=RED, weight="bold")
    arrow(s, 642, 140, 718, 150, color=RED, w=2.5)
    s.text(680, 125, "② デコード", size=12, color=RED, weight="bold")
    arrow(s, 642, 205, 438 + 330, 300, color=BLUE, w=2.5)
    s.text(705, 258, "③ アドレス計算", size=11, color=BLUE, weight="bold")
    arrow(s, 272, 332, 438, 230, color=GREEN, w=2.5)
    s.text(300, 300, "④ データ取り出し", size=12, color=GREEN, weight="bold")
    arrow(s, 820, 192, 820, 298, color=ORANGE, w=2.5)
    s.text(828, 250, "⑤ 実行", size=12, color=ORANGE, anchor="start", weight="bold")
    arrow(s, 780, 380, 642, 355, color=PURPLE, w=2.5)
    s.text(700, 400, "⑥ 結果の格納", size=12, color=PURPLE, weight="bold")
    s.text(685, 455, "結果はレジスタやメモリに書き戻される", size=12, color=MUTED)
    save(s, "h06_cpu_detail.svg")


def h07_languages():
    s = SVG(980, 300, "プログラミング言語")
    s.text(490, 26, "言語の種類：人間に近いほど書きやすく、機械に近いほど細かく制御できる", size=17, weight="bold")
    rows = [("C 言語（高級言語）", "PDR6 = 0x01;", "人間の言葉に近い。組込みソフトでよく使う", LGREEN, GREEN),
            ("アセンブリ言語", "MOV.B #H'01,R0L", "機械語と 1 対 1。命令の名前（ニーモニック）で書く", LYEL, ORANGE),
            ("機械語", "1111 1000 0000 0001", "CPU が直接理解する 0 と 1 の並び", LRED, RED)]
    for i, (a, code, b, f, c) in enumerate(rows):
        y = 60 + i * 72
        s.box(40, y, 210, 56, [a], fill=f, stroke=c, size=14, weight="bold")
        s.rect(270, y, 260, 56, fill="#f8fafc", stroke=MUTED, sw=1)
        mono(s, 400, y + 28, code, size=14)
        s.text(550, y + 28, b, size=13, anchor="start")
    arrow(s, 20, 70, 20, 250, color=MUTED, w=2)
    s.text(490, 285, "アセンブラが アセンブリ言語 → 機械語 に、コンパイラが C 言語 → 機械語 に変換する（例の機械語は MOV.B #H'01,R0L の命令コード）", size=12, color=MUTED)
    save(s, "h07_languages.svg")


def h08_sizes():
    s = SVG(980, 330, "ビット・バイト・ワード・ロングワード")
    s.text(490, 26, "データの大きさ：命令の .B ／ .W ／ .L が扱う大きさを表す", size=17, weight="bold")
    rows = [("ビット", "", 1, "0 または 1", ""), ("バイト", ".B", 8, "例 H'12", "12"), ("ワード", ".W", 16, "例 H'1234", "1234"),
            ("ロングワード", ".L", 32, "例 H'12345678", "12345678")]
    for i, (n, sfx, bits, ex, hx) in enumerate(rows):
        y = 60 + i * 64
        s.text(110, y + 22, n, size=15, anchor="end", weight="bold")
        s.text(130, y + 22, sfx, size=15, anchor="start", color=BLUE, weight="bold")
        w = 15
        for k in range(bits):
            s.rect(180 + k * w, y + 8, w, 28, fill=[LBLUE, LGREEN, LYEL, LORANGE][(k // 8) % 4] if bits > 1 else LPURPLE, stroke=MUTED, sw=0.8)
        s.text(180 + bits * w + 12, y + 22, f"{bits} ビット", size=13, anchor="start")
        s.text(180 + bits * w + 76, y + 22, ex, size=13, anchor="start", color=MUTED)
        for b in range(len(hx) // 2):
            s.text(180 + b * 8 * w + 4 * w, y + 22, hx[2 * b:2 * b + 2], size=12, weight="bold")
    s.text(490, 312, "16 進数 2 桁 ＝ 1 バイト（8 ビット）。H' は「16 進数」、D' は「10 進数」、B' は「2 進数」を表す", size=13)
    save(s, "h08_sizes.svg")


def h09_memtypes():
    s = SVG(980, 360, "ROM と RAM の種類")
    s.text(490, 26, "メモリの種類：電源を切って消えるか（揮発性）で 2 つに分かれる", size=17, weight="bold")
    s.box(60, 60, 400, 70, ["ROM（Read Only Memory）", "不揮発性。プログラムを置く"], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    s.box(520, 60, 400, 70, ["RAM（Random Access Memory）", "揮発性。データの一時記憶・スタック"], fill=LGREEN, stroke=GREEN, size=14, weight="bold")
    roms = [("マスク ROM", "工場で書き込み済み（量産用）"), ("UV-EPROM", "紫外線で消して書き直す"),
            ("EEPROM", "電気的に消して書き直す"), ("フラッシュメモリ", "EEPROM の一括消去型（H8/36064 はこれ）")]
    for i, (a, b) in enumerate(roms):
        y = 160 + i * 46
        s.line(100, 130, 100, y + 18, color=BLUE, w=1.5)
        s.line(100, y + 18, 120, y + 18, color=BLUE, w=1.5)
        s.box(120, y, 150, 36, [a], fill="#fff", stroke=BLUE, size=13, weight="bold")
        s.text(280, y + 18, b, size=12, anchor="start", color=RED if "36064" in b else INK)
    s.text(190, 352, "（EPROM・EEPROM・フラッシュは「PROM」＝書き込みできる ROM）", size=11, color=MUTED)
    rams = [("SRAM（スタティック）", "フリップフロップで記憶。高速・回路が複雑で容量小"),
            ("DRAM（ダイナミック）", "コンデンサに電荷を蓄える。リフレッシュが必要・容量大")]
    for i, (a, b) in enumerate(rams):
        y = 160 + i * 70
        s.line(560, 130, 560, y + 18, color=GREEN, w=1.5)
        s.line(560, y + 18, 580, y + 18, color=GREEN, w=1.5)
        s.box(580, y, 200, 36, [a], fill="#fff", stroke=GREEN, size=13, weight="bold")
        s.text(600, y + 52, b, size=11, anchor="start")
    save(s, "h09_memtypes.svg")


def h10_regs():
    s = SVG(980, 470, "H8/300H の汎用レジスタ")
    s.text(490, 26, "汎用レジスタ ER0〜ER7（32 ビット × 8）：分けて呼べる", size=17, weight="bold")
    x0, w16 = 140, 280
    s.text(x0, 60, "31", size=11, color=MUTED); s.text(x0 + w16, 60, "16 15", size=11, color=MUTED)
    s.text(x0 + w16 + 150, 60, "8 7", size=11, color=MUTED); s.text(x0 + 2 * w16, 60, "0", size=11, color=MUTED)
    for i in range(8):
        y = 72 + i * 40
        s.text(x0 - 20, y + 20, f"ER{i}", size=14, anchor="end", weight="bold")
        cell(s, x0, y, w16, 40, f"E{i}", fill=LBLUE, size=14)
        cell(s, x0 + w16, y, 150, 40, f"R{i}H", fill=LGREEN, size=14)
        cell(s, x0 + w16 + 150, y, 150, 40, f"R{i}L", fill=LYEL, size=14)
    s.text(x0 + 2 * w16 + 20, 72 + 7 * 40 + 20, "← ER7 は SP（スタックポインタ）", size=13, anchor="start", color=RED, weight="bold")
    s.text(x0 + w16 / 2, 412, "上位 16 ビット：E0〜E7", size=13, color=BLUE)
    s.text(x0 + w16 + 150, 412, "下位 16 ビット：R0〜R7（＝ RnH ＋ RnL）", size=13, color=GREEN)
    s.text(490, 445, "32 ビット ERn、16 ビット En・Rn、8 ビット RnH・RnL。例：R0L は ER0 のいちばん下の 8 ビット", size=13)
    save(s, "h10_regs.svg")


def h11_ccr():
    s = SVG(980, 330, "CCR（コンディションコードレジスタ）")
    s.text(490, 26, "CCR：演算結果の状態を 1 ビットずつ記録する 8 ビットのレジスタ", size=17, weight="bold")
    bits = [("I", "割込みマスク", PURPLE), ("UI", "ユーザ／割込み", PURPLE), ("H", "ハーフキャリー", ORANGE),
            ("U", "ユーザビット", MUTED), ("N", "ネガティブ", BLUE), ("Z", "ゼロ", BLUE), ("V", "オーバフロー", BLUE), ("C", "キャリー", BLUE)]
    for i, (b, n, c) in enumerate(bits):
        x = 90 + i * 100
        s.text(x + 50, 62, str(7 - i), size=12, color=MUTED)
        cell(s, x, 72, 100, 50, b, fill=LGRAY if c == MUTED else "#fff", size=18, weight="bold", color=c)
        s.text(x + 50, 140, n, size=11, color=c)
    rows = ["N：結果の最上位ビット（符号）が 1 なら 1（負の数）", "Z：結果がゼロなら 1",
            "V：符号付きの計算で範囲を超えたら 1", "C：最上位ビットからの桁上がり（引き算では桁借り）があれば 1",
            "H：バイトならビット 3 からの桁上がり（BCD の補正などに使う）"]
    for k, t in enumerate(rows):
        s.text(110, 180 + k * 26, t, size=13, anchor="start")
    s.text(490, 316, "条件分岐命令（BEQ・BNE など）は、これらのフラグを見て分岐するかを決める", size=12, color=MUTED)
    save(s, "h11_ccr.svg")


def h12_sfr():
    s = SVG(980, 300, "SFR（スペシャルファンクションレジスタ）")
    s.text(490, 26, "SFR：I/O や A/D などの機能ごとにある「設定用」のレジスタ", size=17, weight="bold")
    s.rect(40, 60, 620, 210, fill=LGREEN, stroke=GREEN, sw=2, rx=10)
    s.text(60, 80, "マイコン（1 チップ）", size=12, anchor="start", weight="bold")
    s.box(60, 100, 180, 150, ["CPU"], fill="#fff", stroke=MUTED, size=15, weight="bold")
    for k, (t, f) in enumerate((("I/O 用 SFR", LBLUE), ("A/D 用 SFR", LBLUE), ("割込み用 SFR", LBLUE))):
        s.box(260, 100 + k * 52, 160, 44, [t], fill=f, stroke=BLUE, size=13, weight="bold")
    blocks = [("I/O ポート", 100), ("A/D コンバータ", 152), ("割込みコントローラ", 204)]
    for t, y in blocks:
        s.box(460, y, 180, 44, [t], fill=LTEAL, stroke=TEAL, size=13)
        arrow(s, 422, y + 22, 458, y + 22, color=BLUE)
    s.box(690, 80, 260, 170, ["使い方", "", "① 使いたい機能の SFR を調べる", "（ハードウェアマニュアル）", "② 設定値を SFR に書く",
                              "③ 機能がその設定で動く"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "h12_sfr.svg")


# ---------------------------------------------------------------- 第4章
def h13_memmap():
    s = SVG(980, 580, "H8/36064 のメモリマップ")
    s.text(490, 26, "メモリマップ：どの番地に何があるか（ノーマルモード、64K バイト）", size=17, weight="bold")
    x, w = 330, 260
    # 大きさは比例していない（小さい領域を見やすく拡大）
    areas = [("H'0000", "H'0041", "割込みベクタ", LORANGE, ORANGE, 40), ("H'0042", "H'7FFF", "プログラム（内蔵 ROM）", LBLUE, BLUE, 150),
             (None, None, "（なにもない）", "#fff", MUTED, 80), ("H'F700", "H'F77F", "内部 I/O レジスタ", LPURPLE, PURPLE, 40),
             ("H'F780", "H'FB7F", "フラッシュ書き換え用ワークエリア", LGRAY, MUTED, 44), ("H'FB80", "H'FF7F", "ユーザエリア", LGREEN, GREEN, 60),
             ("H'FF80", "H'FFFF", "内部 I/O レジスタ", LPURPLE, PURPLE, 40)]
    y = 60
    pos = {}
    for a, b, t, f, c, h in areas:
        s.rect(x, y, w, h, fill=f, stroke=c, sw=1.5, dash="5 4" if a is None else None)
        s.text(x + w / 2, y + h / 2, t, size=13, color=INK, weight="bold" if a else "normal")
        if a:
            mono(s, x - 10, y + 8, a, size=12, anchor="end")
            mono(s, x - 10, y + h - 8, b, size=12, anchor="end", color=MUTED)
        pos[t + str(y)] = (y, y + h)
        if t == "割込みベクタ":
            rom0 = y
        if t == "プログラム（内蔵 ROM）":
            rom1 = y + h
        if t == "フラッシュ書き換え用ワークエリア":
            ram0 = y
        if t == "ユーザエリア":
            ram1 = y + h
        y += h
    def brace(y0, y1, col):
        m = (y0 + y1) / 2
        s.path(f"M{x + w + 10},{y0} C{x + w + 30},{y0} {x + w + 20},{m} {x + w + 40},{m} C{x + w + 20},{m} {x + w + 30},{y1} {x + w + 10},{y1}",
               color=col, w=1.5)
        return m
    m = brace(rom0, rom1, BLUE)
    s.text(x + w + 50, m - 10, "内蔵 ROM（フラッシュ）32K バイト", size=13, anchor="start", color=BLUE, weight="bold")
    mono(s, x + w + 50, m + 12, "H'0000〜H'7FFF", size=12, anchor="start", color=BLUE)
    m = brace(ram0, ram1, GREEN)
    s.text(x + w + 50, m - 10, "内蔵 RAM 2K バイト", size=13, anchor="start", color=GREEN, weight="bold")
    mono(s, x + w + 50, m + 12, "H'F780〜H'FF7F", size=12, anchor="start", color=GREEN)
    s.text(x + w + 50, m + 32, "自由に使えるのはユーザエリア H'FB80〜H'FF7F", size=11, anchor="start", color=GREEN)
    s.text(490, 540, "図の高さは実際の大きさに比例していない（小さい領域を拡大して描いている）", size=12, color=MUTED)
    s.text(490, 562, "番地は 16 ビット（H'0000〜H'FFFF）。PDR6 などの I/O レジスタも番地をもつ（メモリマップド I/O）", size=12, color=MUTED)
    save(s, "h13_memmap.svg")


def h14_endian():
    s = SVG(980, 300, "バイトの並び順（エンディアン）")
    s.text(490, 26, "16 ビット値 H'1234 をメモリの N 番地から置く", size=17, weight="bold")
    for i, (t, a, b, c, note) in enumerate((("ビッグエンディアン（H8）", "12", "34", BLUE, "上位バイトを小さい番地に"),
                                            ("リトルエンディアン（x86 など）", "34", "12", ORANGE, "下位バイトを小さい番地に"))):
        x = 80 + i * 450
        s.text(x + 150, 70, t, size=15, weight="bold", color=c)
        s.text(x + 40, 110, "N 番地", size=12, anchor="end", color=MUTED)
        s.text(x + 40, 160, "N＋1 番地", size=12, anchor="end", color=MUTED)
        cell(s, x + 50, 90, 140, 40, f"H'{a}", fill=LBLUE if i == 0 else LORANGE, size=16, weight="bold")
        cell(s, x + 50, 140, 140, 40, f"H'{b}", fill=LBLUE if i == 0 else LORANGE, size=16, weight="bold")
        s.text(x + 120, 210, note, size=13, color=c)
    s.text(490, 260, "1 バイトのデータには並び順の違いはない。H8 でメモリを 1 バイトずつ見ると「12 → 34」の順に並ぶ", size=13)
    save(s, "h14_endian.svg")


def h15_mem_vs_reg():
    s = SVG(980, 300, "メモリとレジスタ")
    s.text(490, 26, "MOV.B @H'FB80,R0L：メモリの H'FB80 番地の値をレジスタ R0L へコピー", size=17, weight="bold")
    s.text(160, 64, "メモリ（RAM）", size=14, weight="bold")
    for i, (a, v) in enumerate((("H'FB7F", "…"), ("H'FB80", "H'12"), ("H'FB81", "H'34"), ("H'FB82", "…"))):
        yy = 80 + i * 44
        mono(s, 90, yy + 22, a, size=12, anchor="end")
        cell(s, 100, yy, 120, 44, v, fill=LYEL if a == "H'FB80" else "#fff", size=15, weight="bold")
    s.text(160, 270, "番地（場所）と中身（値）は別物", size=12, color=MUTED)
    s.rect(560, 90, 340, 120, fill=LGRAY, stroke=INK, sw=2, rx=10)
    s.text(730, 110, "CPU のレジスタ", size=14, weight="bold")
    cell(s, 600, 140, 120, 44, "R0H", fill=LGREEN, size=14)
    cell(s, 720, 140, 120, 44, "H'12", fill=LYEL, size=16, weight="bold")
    s.text(780, 198, "R0L", size=12, color=MUTED)
    arrow(s, 222, 146, 716, 160, color=RED, w=3)
    s.text(470, 135, "コピー（H'FB80 番地の値は変わらない）", size=12, color=RED)
    s.box(560, 230, 340, 50, ["レジスタ：速いが少ない／メモリ：遅いが大きい"], fill=LBLUE, stroke=BLUE, size=13)
    save(s, "h15_mem_vs_reg.svg")


# ---------------------------------------------------------------- 第5章
def h16_build():
    s = SVG(980, 330, "アセンブラとリンカ")
    s.text(490, 26, "ソースファイルが機械語ファイルになるまで（HEW のビルド）", size=17, weight="bold")
    files = [("ソース", ".src／.asm", 40, 80), ("インクルード", ".inc", 40, 200), ("オブジェクト", ".obj", 470, 80),
             ("ライブラリ", ".lib", 470, 200), ("機械語ファイル", ".abs／.mot", 820, 80)]
    for t, ext, x, y in files:
        s.poly([(x, y), (x + 110, y), (x + 130, y + 20), (x + 130, y + 70), (x, y + 70)], fill=LYEL, color=ORANGE, w=1.5, close=True)
        s.text(x + 65, y + 28, t, size=13, weight="bold")
        mono(s, x + 65, y + 50, ext, size=12)
    for t, x in (("アセンブラ", 250), ("リンカ", 650)):
        s.add(f'<ellipse cx="{x + 60}" cy="115" rx="70" ry="34" fill="{LGREEN}" stroke="{GREEN}" stroke-width="2"/>')
        s.text(x + 60, 115, t, size=14, weight="bold")
    arrow(s, 172, 115, 238, 115, w=2.5)
    s.poly([(172, 235), (310, 235), (310, 152)], w=2.5, marker="ahK")
    arrow(s, 382, 115, 468, 115, w=2.5)
    arrow(s, 602, 115, 638, 115, w=2.5)
    s.poly([(602, 235), (710, 235), (710, 152)], w=2.5, marker="ahK")
    arrow(s, 782, 115, 818, 115, w=2.5)
    s.text(490, 295, "アセンブラ：アセンブリ言語 → 機械語（オブジェクト）　リンカ：オブジェクトとライブラリをつなぎ、番地を決めて 1 つにまとめる", size=12)
    save(s, "h16_build.svg")


def h17_addressing():
    s = SVG(980, 360, "#・@・レジスタ名の違い")
    s.text(490, 26, "オペランドの書き方で「何を」転送するかが変わる", size=17, weight="bold")
    rows = [("MOV.B #H'12,R0L", "#：即値", "数値 H'12 そのものを R0L へ", LPURPLE, PURPLE),
            ("MOV.B @H'FB80,R0L", "@：番地", "H'FB80 番地の中身を R0L へ", LYEL, ORANGE),
            ("MOV.B R1L,R0L", "レジスタ名", "R1L の中身を R0L へ", LGREEN, GREEN),
            ("MOV.B R0L,@PDR6", "@ ＋ 名前", "R0L の中身を PDR6（.EQU で決めた番地）へ", LBLUE, BLUE)]
    for i, (code, k, mean, f, c) in enumerate(rows):
        y = 62 + i * 66
        s.rect(40, y, 300, 50, fill="#f8fafc", stroke=MUTED, sw=1, rx=6)
        mono(s, 190, y + 25, code, size=15, weight="bold")
        s.box(360, y + 5, 130, 40, [k], fill=f, stroke=c, size=13, weight="bold")
        s.text(510, y + 25, mean, size=14, anchor="start")
    s.text(490, 335, "転送の向きは「左（転送元） → 右（転送先）」。転送元の値はそのまま残る", size=13, color=RED)
    save(s, "h17_addressing.svg")


def h18_reg_change():
    s = SVG(980, 330, "汎用レジスタの値が変化する仕組み")
    s.text(490, 26, "ER0 ＝ H'12345678 のとき、大きさ（.B／.W／.L）で書き換わる範囲が違う", size=17, weight="bold")
    base = "12345678"
    rows = [("実行前", "", base, 0), ("MOV.B #H'AB,R0L", "R0L（下位 8 ビット）", "123456AB", 2),
            ("MOV.W #H'ABCD,R0", "R0（下位 16 ビット）", "1234ABCD", 4), ("MOV.L #H'ABCDEF01,ER0", "ER0（32 ビット全部）", "ABCDEF01", 8)]
    for i, (code, area, val, n) in enumerate(rows):
        y = 60 + i * 62
        mono(s, 260, y + 22, code, size=14, anchor="end", weight="bold")
        for k in range(4):
            changed = k >= 4 - n // 2
            cell(s, 290 + k * 70, y, 70, 44, val[2 * k:2 * k + 2], fill=LRED if changed else "#fff", size=16, weight="bold",
                 color=RED if changed else INK)
        s.text(590, y + 22, area, size=13, anchor="start", color=RED if n else MUTED)
    for k, t in enumerate(("E0 上位", "E0 下位", "R0H", "R0L")):
        s.text(325 + k * 70, 312, t, size=11, color=MUTED)
    save(s, "h18_reg_change.svg")


# ---------------------------------------------------------------- 第6章
def h19_reset():
    s = SVG(980, 340, "リセットベクタ")
    s.text(490, 26, "リセットすると、CPU は H'0000 番地に書かれた番地から実行を始める", size=17, weight="bold")
    s.rect(300, 60, 260, 50, fill=LORANGE, stroke=ORANGE, sw=2)
    mono(s, 430, 85, "H'0400", size=16, weight="bold", color=RED)
    mono(s, 290, 85, "H'0000", size=13, anchor="end")
    s.text(580, 85, "リセットベクタ（.DATA.W main）", size=13, anchor="start", color=ORANGE, weight="bold")
    s.rect(300, 110, 260, 60, fill="#fff", stroke=MUTED, sw=1)
    s.text(430, 140, "…", size=14, color=MUTED)
    s.rect(300, 170, 260, 130, fill=LBLUE, stroke=BLUE, sw=2)
    mono(s, 290, 180, "H'0400", size=13, anchor="end")
    mono(s, 320, 192, "main:", size=14, anchor="start", weight="bold")
    mono(s, 340, 222, "（初期化）", size=13, anchor="start")
    mono(s, 340, 252, "（処理）", size=13, anchor="start")
    mono(s, 340, 282, "JMP @main", size=13, anchor="start")
    s.path("M560,85 C680,85 680,190 562,192", color=RED, w=3, marker="ahR")
    s.text(690, 140, "① ベクタの値（H'0400）を PC に入れる", size=13, anchor="start", color=RED)
    s.text(690, 162, "② PC が指す main から実行", size=13, anchor="start", color=RED)
    s.text(580, 245, "プログラム領域", size=13, anchor="start", color=BLUE, weight="bold")
    s.text(490, 325, "ベクタには「プログラムそのもの」ではなく「プログラムの先頭番地」を置く（実習ではリセット後 PC ＝ H'0400）", size=12, color=MUTED)
    save(s, "h19_reset.svg")


def h20_jmp_bra():
    s = SVG(980, 330, "JMP と BRA")
    s.text(490, 26, "どちらも条件なしで処理を移す命令：番地の指定のしかたが違う", size=17, weight="bold")
    for i, (code, t1, t2, c) in enumerate((("JMP @LOOP", "絶対番地へジャンプ", "LOOP の番地そのものを PC に入れる", BLUE),
                                            ("BRA LOOP", "PC 相対の分岐", "今の PC に「差（ずれ）」を足して移る", GREEN))):
        x = 40 + i * 470
        s.rect(x, 60, 430, 210, fill="#f8fafc", stroke=c, sw=2, rx=10)
        mono(s, x + 215, 86, code, size=17, weight="bold", color=c)
        s.text(x + 215, 112, t1, size=14, weight="bold")
        mono(s, x + 30, 150, "LOOP:", size=14, anchor="start", weight="bold")
        mono(s, x + 110, 150, "NOP", size=14, anchor="start")
        mono(s, x + 110, 180, "…", size=14, anchor="start")
        mono(s, x + 110, 210, code, size=14, anchor="start")
        s.path(f"M{x + 270},{210} C{x + 330},{210} {x + 330},{150} {x + 172},{150}", color=c, w=2.5,
               marker="ahB" if c == BLUE else "ahG")
        s.text(x + 215, 250, t2, size=12)
    s.text(490, 300, "BRA は離れすぎた所へは分岐できない（範囲は命令の仕様で決まる）。JMP は 64K バイトのどこへでも移れる", size=13)
    save(s, "h20_jmp_bra.svg")


def h21_devflow():
    s = SVG(980, 340, "開発の流れとシミュレーション・エミュレーション")
    s.text(490, 26, "HEW での開発の流れ：シミュレータで確かめてから実機（E8a）で動かす", size=17, weight="bold")
    steps = [("入力", "ソースを書く"), ("ビルド", "アセンブル・リンク"), ("ダウンロード", "機械語を送る"), ("実行・停止", "ステップ実行"),
             ("確認", "レジスタ・LED")]
    for i, (a, b) in enumerate(steps):
        x = 30 + i * 192
        s.box(x, 60, 160, 64, [a, b], fill=LBLUE, stroke=BLUE, size=13)
        if i < 4:
            arrow(s, x + 164, 92, x + 188, 92, w=2.5)
    s.box(80, 170, 380, 120, ["シミュレーション", "", "パソコンの中で CPU の動きをまねる", "レジスタ・メモリの変化を確認", "実機なしで使える"],
          fill=LGREEN, stroke=GREEN, size=13)
    s.box(520, 170, 380, 120, ["エミュレーション（E8a）", "", "エミュレータで実機のマイコンを動かす", "書き込み・実行・停止・デバッグ", "LED・SW の本当の動きが分かる"],
          fill=LORANGE, stroke=ORANGE, size=13)
    s.text(490, 320, "E8a は拡張基板のデバッガ端子を通して CPU ボードにつなぐ", size=12, color=MUTED)
    save(s, "h21_devflow.svg")


def h22_steprun():
    s = SVG(1080, 380, "初期プログラムのステップ実行")
    s.text(540, 26, "実習の初期プログラム：リセット → main → サブルーチン → 無限ループ", size=17, weight="bold")
    s.rect(60, 60, 330, 280, fill="#f8fafc", stroke=MUTED, sw=1, rx=8)
    lines = [("H'0000", ".DATA.W main", ORANGE), ("", "", INK), ("H'0400", "main: （初期化）", BLUE), ("", "      JSR @sub", BLUE),
             ("", "loop: BRA loop", BLUE), ("", "", INK), ("H'0800", "sub:  （処理）", GREEN), ("", "      RTS", GREEN)]
    for i, (a, code, c) in enumerate(lines):
        y = 82 + i * 32
        mono(s, 130, y, a, size=13, anchor="end", color=MUTED)
        mono(s, 145, y, code, size=14, anchor="start", color=c, weight="bold" if code else "normal")
    s.path("M330,82 C380,82 380,146 312,146", color=ORANGE, w=2.5, marker="ahO")
    s.text(392, 110, "① リセット", size=12, anchor="start", color=ORANGE)
    s.path("M300,178 C430,178 430,274 312,274", color=BLUE, w=2.5, marker="ahB")
    s.text(432, 230, "② JSR", size=12, anchor="start", color=BLUE)
    s.path("M240,306 C470,330 470,210 312,210", color=GREEN, w=2.5, marker="ahG")
    s.text(470, 300, "③ RTS で戻る", size=12, anchor="start", color=GREEN)
    s.path("M290,214 C320,240 250,240 280,214", color=BLUE, w=2, marker="ahB")
    s.text(255, 248, "④ ここで止まる", size=11, color=BLUE)
    rows = [("リセット直後", "PC ＝ H'0400（ベクタの値）"), ("JSR を実行", "戻り番地をスタックに積む → SP が減る、PC ＝ H'0800"),
            ("RTS を実行", "スタックから戻り番地を取る → SP が元に戻る"), ("BRA loop", "同じ番地をくり返す（無限ループ）")]
    for i, (a, b) in enumerate(rows):
        y = 80 + i * 64
        s.box(540, y, 140, 48, [a], fill=LYEL, stroke=ORANGE, size=13, weight="bold")
        s.text(690, y + 24, b, size=12, anchor="start")
    s.text(540, 365, "ステップ実行では 1 命令ごとに PC・SP（ER7）・CCR の変化を記録する（ソースは複製してから使う）", size=12, color=MUTED)
    save(s, "h22_steprun.svg")


ALL = [h01_mcu, h02_io_flow, h03_bus, h04_hw_sw, h05_cycle, h06_cpu_detail, h07_languages, h08_sizes, h09_memtypes,
       h10_regs, h11_ccr, h12_sfr, h13_memmap, h14_endian, h15_mem_vs_reg, h16_build, h17_addressing, h18_reg_change,
       h19_reset, h20_jmp_bra, h21_devflow, h22_steprun]

if __name__ == "__main__":
    for f in ALL:
        f()
    print("ok", len(ALL))
