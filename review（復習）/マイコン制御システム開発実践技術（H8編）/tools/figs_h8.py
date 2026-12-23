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


# ================================================================ テキスト②
def led_sym(s, x, y, down=True, color=INK, light=True):
    """縦向きの LED（アノード上・カソード下）。x,y は三角形の上辺中央"""
    s.poly([(x - 16, y), (x + 16, y), (x, y + 26)], color=color, w=2, fill=LYEL, close=True)
    s.line(x - 16, y + 26, x + 16, y + 26, color=color, w=2.5)
    if light:
        arrow(s, x + 18, y + 10, x + 34, y - 4, color=ORANGE, w=1.5)
        arrow(s, x + 22, y + 20, x + 38, y + 6, color=ORANGE, w=1.5)


def h23_io_port():
    s = SVG(1000, 380, "I/O ポートと周辺回路")
    s.text(500, 26, "CPU は必ず I/O ポートを通して周辺回路（SW・LED）とやり取りする", size=16, weight="bold")
    s.rect(30, 56, 560, 290, fill=LTEAL, stroke=TEAL, sw=2, rx=12)
    s.text(60, 78, "マイコン", size=14, anchor="start", weight="bold", color=TEAL)
    s.box(60, 100, 140, 80, ["CPU"], fill=LGREEN, stroke=GREEN, size=16, weight="bold")
    s.box(60, 230, 140, 80, ["メモリ"], fill=LGREEN, stroke=GREEN, size=16, weight="bold")
    s.rect(270, 90, 40, 240, fill=LYEL, stroke=ORANGE, sw=2, rx=6)
    s.text(290, 210, "バス", size=13, weight="bold")
    s.box(400, 140, 150, 120, ["I/O ポート", "（PCR・PDR）"], fill=LGREEN, stroke=GREEN, size=15, weight="bold")
    arrow(s, 202, 140, 268, 140, color=ORANGE, w=2.5, both=True)
    arrow(s, 202, 270, 268, 270, color=ORANGE, w=2.5, both=True)
    arrow(s, 312, 200, 398, 200, color=ORANGE, w=2.5, both=True)
    s.box(720, 150, 230, 100, ["周辺回路", "（SW・LED）"], fill=LBLUE, stroke=BLUE, size=15, weight="bold")
    arrow(s, 552, 200, 718, 200, color=RED, w=3, both=True)
    s.text(635, 186, "端子", size=12, color=RED, weight="bold")
    s.text(635, 222, "電圧・電流", size=12, color=RED)
    s.text(500, 368, "端子を通るのは電気信号 → マイコンの電気的特性（電圧・電流の定格）を守って回路をつなぐ", size=13, color=MUTED)
    save(s, "h23_io_port.svg")


def h24_out_spec():
    s = SVG(1000, 380, "出力電圧・出力電流")
    s.text(500, 26, "VOH・VOL（電圧）と IOH・IOL（電流）", size=17, weight="bold")
    # left: H output (source)
    s.rect(30, 56, 450, 300, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(255, 80, "H を出力（ソース側）", size=14, weight="bold", color=RED)
    s.rect(60, 120, 120, 160, fill=LTEAL, stroke=TEAL, sw=2, rx=6)
    s.text(120, 200, "マイコン", size=13, weight="bold")
    s.line(180, 160, 300, 160, w=2)
    s.text(240, 146, "端子 ＝ H", size=12)
    s.resistor(300, 200, vertical=True, length=50)
    s.line(300, 160, 300, 175, w=2)
    s.line(300, 225, 300, 240, w=2)
    led_sym(s, 300, 240)
    s.line(300, 266, 300, 290, w=2)
    s.gnd(300, 290)
    arrow(s, 220, 176, 270, 176, color=RED, w=2)
    s.text(360, 186, "IOH：端子から流れ出す", size=12, anchor="start", color=RED)
    s.text(360, 206, "（吐き出し）", size=12, anchor="start", color=RED)
    s.text(255, 334, "VOH(min)：この電流でも H はこれ以上の電圧", size=12.5, color=RED)
    # right: L output (sink)
    s.rect(520, 56, 450, 300, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(745, 80, "L を出力（シンク側）", size=14, weight="bold", color=BLUE)
    s.rect(550, 120, 120, 160, fill=LTEAL, stroke=TEAL, sw=2, rx=6)
    s.text(610, 200, "マイコン", size=13, weight="bold")
    s.text(790, 108, "Vcc", size=12, weight="bold")
    s.line(790, 116, 790, 130, w=2)
    s.resistor(790, 155, vertical=True, length=50)
    s.line(790, 180, 790, 194, w=2)
    led_sym(s, 790, 194)
    s.line(790, 220, 790, 250, w=2)
    s.line(790, 250, 670, 250, w=2)
    s.text(730, 266, "端子 ＝ L", size=12)
    arrow(s, 760, 236, 700, 236, color=BLUE, w=2)
    s.text(845, 206, "IOL：端子へ流れ込む", size=12, anchor="start", color=BLUE)
    s.text(845, 226, "（吸い込み）", size=12, anchor="start", color=BLUE)
    s.text(745, 334, "VOL(max)：この電流でも L はこれ以下の電圧", size=12.5, color=BLUE)
    save(s, "h24_out_spec.svg")


def h25_led_logic():
    s = SVG(1000, 400, "ハイアクティブとローアクティブ")
    s.text(500, 26, "LED のつなぎ方で「点灯させる値」が逆になる", size=17, weight="bold")
    for i, (title, col, fill) in enumerate([("ハイアクティブ（正論理）：H で点灯", RED, LRED), ("ローアクティブ（負論理）：L で点灯", BLUE, LBLUE)]):
        x0 = 30 + i * 490
        s.rect(x0, 50, 450, 330, fill=fill, stroke=col, sw=1.5, rx=10)
        s.text(x0 + 225, 74, title, size=14, weight="bold", color=col)
        s.rect(x0 + 30, 110, 110, 220, fill=LTEAL, stroke=TEAL, sw=2, rx=6)
        s.text(x0 + 85, 220, "マイコン", size=13, weight="bold")
        if i == 0:
            s.line(x0 + 140, 140, x0 + 260, 140, w=2)
            s.text(x0 + 200, 126, "端子 ＝ H（3.3 V）", size=12, color=RED, weight="bold")
            s.line(x0 + 260, 140, x0 + 260, 160, w=2)
            s.resistor(x0 + 260, 185, vertical=True, length=50)
            s.line(x0 + 260, 210, x0 + 260, 228, w=2)
            led_sym(s, x0 + 260, 228)
            s.line(x0 + 260, 254, x0 + 260, 290, w=2)
            s.gnd(x0 + 260, 290)
            s.path(f"M{x0+235},150 L{x0+235},270", color=RED, w=2, marker="ahR")
            s.text(x0 + 300, 330, "PDR のビット ＝ 1 → 点灯", size=13, color=RED, weight="bold")
        else:
            s.text(x0 + 300, 100, "Vcc ＝ 3.3 V", size=12, weight="bold")
            s.line(x0 + 300, 108, x0 + 300, 126, w=2)
            s.resistor(x0 + 300, 151, vertical=True, length=50)
            s.line(x0 + 300, 176, x0 + 300, 192, w=2)
            led_sym(s, x0 + 300, 192)
            s.line(x0 + 300, 218, x0 + 300, 260, w=2)
            s.line(x0 + 300, 260, x0 + 140, 260, w=2)
            s.text(x0 + 210, 292, "端子 ＝ L（0 V）", size=12, color=BLUE, weight="bold")
            s.path(f"M{x0+330},130 L{x0+330},240 L{x0+300},270 L{x0+160},270", color=BLUE, w=2, marker="ahB")
            s.text(x0 + 300, 330, "PDR のビット ＝ 0 → 点灯（基板内蔵 LED）", size=13, color=BLUE, weight="bold")
        s.text(x0 + 225, 358, "電流制限抵抗は必ず入れる", size=12, color=MUTED)
    save(s, "h25_led_logic.svg")


def h26_mmio():
    s = SVG(1000, 340, "メモリマップド I/O")
    s.text(500, 26, "メモリマップド I/O：「番地に書く」と「端子から出る」が同じこと", size=16, weight="bold")
    s.rect(30, 56, 440, 250, fill=LGRAY, stroke=MUTED, sw=1.5, rx=12)
    s.text(250, 80, "プログラム（ソフトウェア）から見ると", size=14, weight="bold")
    segs = [("H'0000〜", "ROM", LBLUE), ("H'F780〜", "RAM", LGREEN), ("H'FFD8", "PDR5", LORANGE), ("H'FFD9", "PDR6", LYEL), ("…", "I/O", LGRAY)]
    for k, (a, n, f) in enumerate(segs):
        y = 100 + k * 38
        mono(s, 150, y + 17, a, size=12, anchor="end", color=MUTED)
        cell(s, 160, y, 140, 34, n, fill=f, size=13, weight="bold" if "PDR" in n else "normal")
    s.text(380, 230, "mov.b R0L,@PDR6", size=13, color=ORANGE, weight="bold")
    s.text(380, 252, "＝ H'FFD9 番地へ書く", size=12, color=MUTED)
    arrow(s, 320, 230, 304, 230, color=ORANGE, w=2)
    s.rect(530, 56, 440, 250, fill=LTEAL, stroke=TEAL, sw=1.5, rx=12)
    s.text(750, 80, "回路（ハードウェア）から見ると", size=14, weight="bold")
    s.box(560, 110, 140, 130, ["CPU"], fill="#fff", stroke=TEAL, size=15, weight="bold")
    s.box(700, 140, 90, 70, ["PDR6"], fill=LYEL, stroke=ORANGE, size=13, weight="bold")
    arrow(s, 792, 175, 900, 175, color=ORANGE, w=4)
    s.text(850, 160, "P60〜P67", size=12, weight="bold")
    s.text(850, 196, "端子の H・L", size=12)
    s.text(750, 280, "書いた値の各ビットが、そのまま端子の電圧になる", size=12.5, color=MUTED)
    save(s, "h26_mmio.svg")


def h27_pcr_pdr():
    s = SVG(1000, 330, "PCR6・PDR6 と内蔵 LED")
    s.text(500, 26, "PCR6 ＝ 向き（1：出力）→ PDR6 ＝ 値（負論理：0 で点灯）", size=16, weight="bold")
    x0, w = 260, 70
    for i in range(8):
        b = 7 - i
        s.text(x0 + i * w + w / 2, 58, f"bit{b}", size=12, color=MUTED)
        s.text(x0 + i * w + w / 2, 76, f"P6{b}", size=11, color=MUTED)
    def row(y, label, v, hl, note):
        s.text(240, y + 18, label, size=14, anchor="end", weight="bold")
        for i in range(8):
            b = 7 - i
            bit = (v >> b) & 1
            cell(s, x0 + i * w, y, w, 36, str(bit), fill=LYEL if b in hl else "#fff", size=15, weight="bold" if b in hl else "normal")
        s.text(x0 + 8 * w + 14, y + 18, note, size=12.5, anchor="start")
    row(90, "PCR6 ← H'11", 0x11, (4, 0), "bit4・bit0 だけ出力")
    row(150, "PDR6 ← B'11101110", 0xEE, (4, 0), "bit4・bit0 ＝ 0")
    s.text(x0 + 3 * w + w / 2, 210, "▲ 緑（P64）", size=13, color=GREEN, weight="bold")
    s.text(x0 + 7 * w + w / 2, 210, "▲ 橙（P60）", size=13, color=ORANGE, weight="bold")
    s.rect(60, 232, 880, 80, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
    s.text(80, 254, "PDR6 ＝ H'EE（1110 1110）でも H'00 でも、bit4・bit0 が 0 なので両方点灯（他のビットは入力なので影響しない）", size=12.5, anchor="start")
    s.text(80, 282, "順番：① PCR で出力に設定 → ② PDR に値を書く → ③ 端子の H・L に応じて LED の電流が変わる", size=12.5, anchor="start", color=BLUE)
    save(s, "h27_pcr_pdr.svg")


def h28_dec_loop():
    s = SVG(1000, 420, "DEC と BNE による時間待ちループ")
    s.text(500, 26, "DEC.L で 1 減らし、Z フラグが 0 のあいだ BNE で戻る", size=16, weight="bold")
    s.box(60, 60, 260, 50, ["mov.l #d'150000,ER0"], fill=LBLUE, stroke=BLUE, size=13)
    arrow(s, 190, 112, 190, 140, w=2)
    s.box(60, 142, 260, 50, ["T1: dec.l #1,ER0"], fill=LORANGE, stroke=ORANGE, size=13)
    arrow(s, 190, 194, 190, 220, w=2)
    s.box(60, 222, 260, 50, ["nop（何もしない）"], fill=LGRAY, stroke=MUTED, size=13)
    arrow(s, 190, 274, 190, 296, w=2)
    s.path("M190,298 L280,334 L190,370 L100,334 Z", fill=LYEL, color=ORANGE, w=1.8)
    s.text(190, 328, "bne T1", size=13, weight="bold")
    s.text(190, 346, "Z ＝ 0？", size=12)
    s.path("M282,334 L360,334 L360,167 L322,167", color=ORANGE, w=2, marker="ahO")
    s.text(368, 250, "Z ＝ 0（まだ 0 でない）→ T1 へ", size=12, anchor="start", color=ORANGE)
    arrow(s, 190, 372, 190, 404, color=GREEN, w=2)
    s.text(200, 392, "Z ＝ 1（0 になった）→ 次へ", size=12, anchor="start", color=GREEN)
    hdr = ["ER0（実行後）", "Z"]
    x0 = 620
    s.text(780, 66, "DEC.B R0L の例（初期値 H'03）", size=13, weight="bold")
    rows = [("H'03 → H'02", "0"), ("H'02 → H'01", "0"), ("H'01 → H'00", "1")]
    cell(s, x0, 80, 220, 32, "R0L", fill=LGRAY, weight="bold", mono_=False)
    cell(s, x0 + 220, 80, 100, 32, "Z", fill=LGRAY, weight="bold", mono_=False)
    for k, (a, z) in enumerate(rows):
        cell(s, x0, 112 + k * 32, 220, 32, a, mono_=True)
        cell(s, x0 + 220, 112 + k * 32, 100, 32, z, fill=LYEL if z == "1" else "#fff", mono_=True, weight="bold" if z == "1" else "normal")
    s.text(780, 248, "BNE：Z ＝ 0 で分岐　BEQ：Z ＝ 1 で分岐", size=13, color=BLUE, weight="bold")
    s.text(780, 276, "回数 150000 は 0 になるまで 150000 回くり返す", size=12.5)
    s.text(780, 300, "1 周 ＝ dec.l 2 ＋ nop 2 ＋ bne 4 ＝ 8 ステート", size=12.5)
    s.text(780, 324, "150000 × 8 × 83.3 ns ≒ 0.1 秒", size=12.5, color=RED, weight="bold")
    save(s, "h28_dec_loop.svg")


def h29_stack():
    s = SVG(1000, 400, "PUSH と SP の動き")
    s.text(500, 26, "SP（ER7）は保存するたびに小さい番地へ動く（初期値 H'FF80 は空のスタック）", size=15, weight="bold")
    addrs = ["FF7A", "FF7B", "FF7C", "FF7D", "FF7E", "FF7F", "FF80"]
    cases = [("初期状態", 6, []), ("PUSH.W 後", 4, [4, 5]), ("PUSH.L 後", 2, [2, 3, 4, 5])]
    for c, (t, spk, filled) in enumerate(cases):
        x = 60 + c * 310
        s.text(x + 120, 62, t, size=14, weight="bold")
        for k, a in enumerate(addrs):
            y = 76 + k * 38
            mono(s, x + 60, y + 17, "H'" + a, size=12, anchor="end", color=MUTED)
            f = (LBLUE if c == 1 else LORANGE) if k in filled else ("#f3f4f6" if k == 6 else "#fff")
            cell(s, x + 70, y, 110, 34, "（I/O）" if k == 6 else ("データ" if k in filled else ""), fill=f, size=11, mono_=False)
        y = 76 + spk * 38
        s.rect(x + 188, y + 4, 70, 26, fill=LRED, stroke=RED, sw=1.5, rx=4)
        s.text(x + 223, y + 17, "◀ SP", size=12, color=RED, weight="bold")
        mono(s, x + 120, 352, f"SP ＝ H'{addrs[spk]}", size=13, color=RED, weight="bold")
    s.text(500, 388, "PUSH.W は 2 バイト、PUSH.L は 4 バイト減る（どちらも H'FF80 から始めた例）。POP で元に戻る", size=12, color=MUTED)
    save(s, "h29_stack.svg")


def h30_state_calc():
    s = SVG(1000, 340, "時間待ちの計算")
    s.text(500, 26, "12 MHz で 10 ms 待つ回数（cnt）を求める", size=17, weight="bold")
    steps = [("① 1 ステートの時間", "T ＝ 1 ÷ (12 × 10⁶) ≒ 0.0833 µs", LBLUE, BLUE),
             ("② 必要なステート数", "S ＝ 10 × 10⁻³ ÷ T ＝ 120000 ステート", LGREEN, GREEN),
             ("③ 回数を逆算", "120000 ＝ 6 ＋ (2 ＋ 2 ＋ 4) × cnt ＋ 8 → cnt ≒ 14998", LORANGE, ORANGE)]
    for k, (a, b, f, c) in enumerate(steps):
        y = 56 + k * 74
        s.box(40, y, 220, 56, [a], fill=f, stroke=c, size=13.5, weight="bold")
        s.rect(270, y, 690, 56, fill="#fff", stroke=c, sw=1.5, rx=8)
        s.text(290, y + 28, b, size=14, anchor="start")
    s.text(500, 300, "mov.l（6）は最初に 1 回、rts（8）は最後に 1 回。くり返すのは dec.l（2）・nop（2）・bne（4）の 8 ステート", size=12.5, color=MUTED)
    s.text(500, 324, "同じ考え方で：150000 回 → 0.1 秒、750000 回 → 約 0.5 秒", size=13, color=RED, weight="bold")
    save(s, "h30_state_calc.svg")


def h31_blink_compare():
    s = SVG(1000, 440, "asm02_led02〜04 の点滅の違い")
    s.text(500, 26, "LED の端子（P60）の電圧の変化：L ＝ 点灯（負論理）", size=16, weight="bold")
    rows = [("asm02_led02", "待ちなし", "数マイクロ秒ごとに切り替わる → 目には点きっぱなし（少し暗い）", RED),
            ("asm02_led03", "待ちループをその場に 2 つ", "約 0.1 秒ごと → 点滅（1 秒に約 5 回）", BLUE),
            ("asm02_led04", "待ちをサブルーチン timer に", "約 0.1 秒ごと → led03 と同じ見え方", GREEN)]
    for k, (name, how, note, c) in enumerate(rows):
        y0 = 60 + k * 118
        s.text(30, y0 + 10, name, size=14, anchor="start", weight="bold", color=c)
        s.text(160, y0 + 10, how, size=12.5, anchor="start", color=MUTED)
        yH, yL = y0 + 34, y0 + 70
        s.text(60, yH, "H", size=12, color=MUTED)
        s.text(60, yL, "L", size=12, color=MUTED)
        x0, x1 = 80, 960
        pts = []
        if k == 0:
            n = 88
            w = (x1 - x0) / n
            lvl = yL
            for i in range(n):
                pts += [(x0 + i * w, lvl), (x0 + (i + 1) * w, lvl)]
                lvl = yH if lvl == yL else yL
        else:
            w = (x1 - x0) / 8
            lvl = yL if k == 2 else yH
            for i in range(8):
                pts += [(x0 + i * w, lvl), (x0 + (i + 1) * w, lvl)]
                lvl = yH if lvl == yL else yL
        s.poly(pts, color=c, w=2 if k == 0 else 2.5)
        s.text(520, y0 + 92, note, size=12.5, color=c)
    s.line(80, 404, 960, 404, color=MUTED, w=1.2, marker="ahK")
    s.text(520, 424, "時間 →（led03・led04 の 1 マス ≒ 0.1 秒）", size=11.5, color=MUTED)
    save(s, "h31_blink_compare.svg")


# ================================================================ テキスト③
def h32_pullup():
    s = SVG(1000, 400, "スイッチ回路とプルアップ抵抗")
    s.text(500, 26, "プルアップ抵抗つきのスイッチ回路（負論理：押すと L）", size=16, weight="bold")
    for i, (title, on) in enumerate([("SW OFF（離している）", False), ("SW ON（押している）", True)]):
        x0 = 30 + i * 490
        col = BLUE if not on else RED
        s.rect(x0, 50, 450, 330, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
        s.text(x0 + 225, 74, title, size=14, weight="bold", color=col)
        s.text(x0 + 250, 102, "Vcc（3.3 V）", size=12, weight="bold")
        s.line(x0 + 250, 110, x0 + 250, 128, w=2)
        s.resistor(x0 + 250, 158, vertical=True, length=60)
        s.text(x0 + 275, 158, "プルアップ抵抗", size=12, anchor="start")
        s.line(x0 + 250, 188, x0 + 250, 220, w=2)
        s.dot(x0 + 250, 220)
        s.line(x0 + 250, 220, x0 + 150, 220, w=2)
        s.rect(x0 + 40, 196, 110, 48, fill=LTEAL, stroke=TEAL, sw=2, rx=6)
        s.text(x0 + 95, 220, "入力端子", size=12, weight="bold")
        s.line(x0 + 250, 220, x0 + 250, 256, w=2)
        if on:
            s.line(x0 + 250, 256, x0 + 250, 292, w=2.5)
        else:
            s.line(x0 + 250, 256, x0 + 272, 288, w=2.5)
        s.circle(x0 + 250, 256, 3, fill=INK)
        s.circle(x0 + 250, 292, 3, fill=INK)
        s.text(x0 + 285, 276, "SW", size=12, anchor="start")
        s.line(x0 + 250, 292, x0 + 250, 312, w=2)
        s.gnd(x0 + 250, 312)
        if on:
            s.path(f"M{x0+228},130 L{x0+228},300", color=RED, w=2, marker="ahR")
            s.text(x0 + 95, 270, "入力 ＝ L（0）", size=14, color=RED, weight="bold")
            s.text(x0 + 225, 362, "GND とつながり L。抵抗が電流を制限する", size=12, color=MUTED)
        else:
            s.text(x0 + 95, 270, "入力 ＝ H（1）", size=14, color=BLUE, weight="bold")
            s.text(x0 + 225, 362, "電流は流れず、抵抗を通して Vcc の電圧が見える", size=12, color=MUTED)
    save(s, "h32_pullup.svg")


def h33_mask05():
    s = SVG(1000, 380, "AND #H'05 で SW0・SW2 を取り出す")
    s.text(500, 26, "PDR5 を読み、AND #H'05 で bit2（SW2）と bit0（SW0）だけ残す", size=16, weight="bold")
    x0, w = 330, 46
    for i in range(8):
        s.text(x0 + i * w + w / 2, 58, f"b{7-i}", size=11, color=MUTED)
    rows = [("両方 OFF", 0xFF), ("SW0 のみ ON", 0xFE), ("SW2 のみ ON", 0xFB), ("両方 ON", 0xFA)]
    for k, (t, v) in enumerate(rows):
        y = 70 + k * 56
        s.text(150, y + 18, t, size=13.5, anchor="end", weight="bold")
        mono(s, 230, y + 18, f"PDR5＝H'{v:02X}", size=12, anchor="middle", color=MUTED)
        for i in range(8):
            b = 7 - i
            bit = (v >> b) & 1
            keep = b in (2, 0)
            cell(s, x0 + i * w, y, w, 36, str(bit) if keep else "×", fill=LYEL if keep else "#f3f4f6", size=14,
                 weight="bold" if keep else "normal", color=INK if keep else MUTED)
        r = v & 0x05
        mono(s, x0 + 8 * w + 20, y + 18, f"→ H'{r:02X}", size=15, anchor="start", weight="bold", color=RED)
    s.text(500, 312, "× ＝ AND で 0 に消されるビット（つながっていない端子などで値が決まらなくても影響しない）", size=12.5, color=MUTED)
    s.text(500, 340, "SW は負論理：離している ＝ 1、押している ＝ 0", size=13, weight="bold")
    save(s, "h33_mask05.svg")


def h34_bld_bst():
    s = SVG(1000, 330, "BLD・BST で bit2 を bit4 へ写す")
    s.text(500, 26, "asm02_sw01：BLD #2 → C フラグ → BST #4（SW2 の状態を緑 LED のビットへ）", size=15, weight="bold")
    x0, w = 260, 64
    for i in range(8):
        s.text(x0 + i * w + w / 2, 58, f"b{7-i}", size=12, color=MUTED)
    def row(y, label, vals, hl):
        s.text(240, y + 18, label, size=13, anchor="end", weight="bold")
        for i, v in enumerate(vals):
            b = 7 - i
            cell(s, x0 + i * w, y, w, 36, v, fill=hl.get(b, "#fff"), size=14)
    row(70, "R0L ← PDR5（SW2 のみ ON）", list("11111011"), {2: LYEL, 0: LBLUE})
    s.circle(x0 + 5 * w + w / 2, 164, 22, fill=LORANGE, stroke=ORANGE, sw=2)
    s.text(x0 + 5 * w + w / 2, 164, "C＝0", size=12, weight="bold")
    arrow(s, x0 + 5 * w + w / 2, 108, x0 + 5 * w + w / 2, 140, color=ORANGE, w=2)
    s.text(x0 + 5 * w + w / 2 + 30, 124, "BLD #2,R0L（読む）", size=12, anchor="start", color=ORANGE)
    row(220, "BST #4,R0L のあと", list("11101011"), {4: LYEL, 0: LBLUE})
    s.path(f"M{x0+5*w+w/2-22},164 C{x0+3*w+w/2},164 {x0+3*w+w/2},190 {x0+3*w+w/2},216", color=ORANGE, w=2, marker="ahO")
    s.text(x0 + 3 * w + w / 2 - 10, 190, "BST #4（書く）", size=12, anchor="end", color=ORANGE)
    s.text(500, 288, "bit4 ＝ SW2、bit0 ＝ SW0 のまま PDR6 へ → 押した SW の LED が点く（緑 ＝ SW2、橙 ＝ SW0）", size=13)
    s.text(500, 312, "PDR6 で出力にしているのは bit4・bit0 だけなので、ほかのビットの値は端子に出ない", size=12, color=MUTED)
    save(s, "h34_bld_bst.svg")


def h35_sw04_flow():
    s = SVG(1000, 440, "asm02_sw04 の流れ")
    s.text(500, 26, "asm02_sw04：SW0 で点滅開始、SW2 で停止（SW2 は 1 周に 1 回だけ読む）", size=15, weight="bold")
    s.box(40, 60, 200, 50, ["両 LED 消灯"], fill=LGRAY, stroke=MUTED, size=13)
    arrow(s, 140, 112, 140, 136, w=2)
    s.path("M140,138 L230,178 L140,218 L50,178 Z", fill=LYEL, color=ORANGE, w=1.8)
    s.text(140, 172, "loop：SW0 ON？", size=12.5, weight="bold")
    s.text(140, 190, "AND 01・CMP 00", size=11, color=MUTED)
    s.path("M50,178 L20,178 L20,160", color=INK, w=1.6)
    s.path("M20,160 L20,124 L38,124", color=INK, w=1.6, marker="ahK")
    s.text(16, 200, "いいえ", size=11, anchor="start")
    arrow(s, 232, 178, 300, 178, color=GREEN, w=2)
    s.text(266, 166, "はい", size=11, color=GREEN)
    steps = [("tenmetu：両 LED 点灯", LORANGE), ("timer（約 0.1 秒）", LGRAY), ("両 LED 消灯", LGRAY), ("timer（約 0.1 秒）", LGRAY)]
    for k, (t, f) in enumerate(steps):
        y = 60 + k * 64
        s.box(302, y + 0, 220, 48, [t], fill=f, stroke=ORANGE if k == 0 else MUTED, size=13)
        if k < 3:
            arrow(s, 412, y + 50, 412, y + 62, w=1.8)
    arrow(s, 412, 302, 412, 324, w=1.8)
    s.path("M412,326 L502,366 L412,406 L322,366 Z", fill=LYEL, color=ORANGE, w=1.8)
    s.text(412, 360, "SW2 ON？", size=12.5, weight="bold")
    s.text(412, 378, "AND 04・CMP 00", size=11, color=MUTED)
    s.path("M322,366 L282,366 L282,84 L298,84", color=ORANGE, w=1.8, marker="ahO")
    s.text(276, 300, "いいえ（点滅を続ける）", size=11, anchor="end", color=ORANGE)
    arrow(s, 504, 366, 600, 366, color=RED, w=2)
    s.text(552, 354, "はい", size=11, color=RED)
    s.box(602, 342, 200, 48, ["syoutou：両 LED 消灯"], fill=LRED, stroke=RED, size=13)
    s.path("M802,366 L840,366 L840,40 L140,40 L140,58", color=RED, w=1.8, marker="ahR")
    s.text(850, 200, "loop へ", size=12, anchor="start", color=RED)
    s.rect(600, 80, 220, 160, fill=LRED, stroke=RED, sw=1, rx=8)
    for i, t in enumerate(["注意", "SW2 を読むのは timer 2 回", "（約 0.2 秒）ごとに 1 回だけ", "→ 短い押下は見逃すことがある"]):
        s.text(612, 104 + i * 26, t, size=12.5, anchor="start", weight="bold" if i == 0 else "normal")
    save(s, "h35_sw04_flow.svg")


# ================================================================ ブレッドボード（EIC-102B）・テスター
class BB:
    """EIC-102B（830 穴）の座標系。c ＝ 列 1〜63、r ＝ 'T+','T-','a'〜'j','B+','B-'"""
    def __init__(self, x0, y0, p=15, cols=63):
        self.x0, self.y0, self.p, self.cols = x0, y0, p, cols
        ys, y = {}, y0 + 22
        for r in ("T+", "T-"):
            ys[r] = y; y += p
        y += p * 0.9
        for r in "abcde":
            ys[r] = y; y += p
        y += p * 1.1
        for r in "fghij":
            ys[r] = y; y += p
        y += p * 0.9
        for r in ("B+", "B-"):
            ys[r] = y; y += p
        self.ys, self.h = ys, y - y0 + 10
        self.w = (cols - 1) * p + 70

    def x(self, c):
        return self.x0 + 40 + (c - 1) * self.p

    def y(self, r):
        return self.ys[r]

    def rail_col(self, c):
        return 2 <= c <= self.cols - 1 and (c - 2) % 6 != 5

    def draw(self, s, labels=True, numbers=(1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60)):
        p = self.p
        s.rect(self.x0, self.y0, self.w, self.h, fill="#f8f7f2", stroke="#9ca3af", sw=1.5, rx=6)
        # 中央の溝
        gy = (self.y("e") + self.y("f")) / 2
        s.rect(self.x0 + 6, gy - 4, self.w - 12, 8, fill="#e5e7eb", stroke="none")
        # 電源レールの線
        for r, col in (("T+", RED), ("T-", BLUE), ("B+", RED), ("B-", BLUE)):
            yy = self.y(r) + (-p * 0.55 if r in ("T+", "B+") else p * 0.55)
            s.line(self.x(2) - 4, yy, self.x(self.cols - 1) + 4, yy, color=col, w=1.5)
            if labels:
                s.text(self.x0 + 18, self.y(r), "+" if "+" in r else "−", size=13, color=col, weight="bold")
                s.text(self.x0 + self.w - 18, self.y(r), "+" if "+" in r else "−", size=13, color=col, weight="bold")
        for r in ("T+", "T-", "B+", "B-"):
            for c in range(1, self.cols + 1):
                if self.rail_col(c):
                    s.rect(self.x(c) - 2.5, self.y(r) - 2.5, 5, 5, fill="#4b5563", stroke="none")
        for r in "abcdefghij":
            for c in range(1, self.cols + 1):
                s.rect(self.x(c) - 2.5, self.y(r) - 2.5, 5, 5, fill="#4b5563", stroke="none")
            if labels:
                s.text(self.x0 + 18, self.y(r), r, size=10, color=MUTED)
                s.text(self.x0 + self.w - 18, self.y(r), r, size=10, color=MUTED)
        if labels:
            for c in numbers:
                if c <= self.cols:
                    s.text(self.x(c), self.y("a") - p * 0.75, str(c), size=9, color=MUTED)
                    s.text(self.x(c), self.y("j") + p * 0.75, str(c), size=9, color=MUTED)

    def strip(self, s, c, half, color, op=0.28):
        r1, r2 = ("a", "e") if half == "top" else ("f", "j")
        s.rect(self.x(c) - 5, self.y(r1) - 6, 10, self.y(r2) - self.y(r1) + 12, fill=color, stroke=color, sw=1.5, rx=4)

    def rail(self, s, r, color, c1=2, c2=None):
        c2 = c2 or self.cols - 1
        s.rect(self.x(c1) - 6, self.y(r) - 5, self.x(c2) - self.x(c1) + 12, 10, fill=color, stroke=color, sw=1.5, rx=4)

    def wire(self, s, c1, r1, c2, r2, color, w=4, via=None):
        x1, y1, x2, y2 = self.x(c1), self.y(r1), self.x(c2), self.y(r2)
        if via:
            d = f"M{x1},{y1} " + " ".join(f"L{a},{b}" for a, b in via) + f" L{x2},{y2}"
        else:
            d = f"M{x1},{y1} L{x2},{y2}"
        s.path(d, color=color, w=w)
        s.circle(x1, y1, 3.5, fill=color, stroke="#111", sw=1)
        s.circle(x2, y2, 3.5, fill=color, stroke="#111", sw=1)


def tact_sw(s, bb, c, label, color="#374151"):
    """4 本足タクトスイッチを中央の溝にまたがせる（足：e c・e c+2・f c・f c+2）"""
    x1, x2 = bb.x(c), bb.x(c + 2)
    y1, y2 = bb.y("e"), bb.y("f")
    s.rect(x1 - 7, y1 - 7, x2 - x1 + 14, y2 - y1 + 14, fill="#d1d5db", stroke=color, sw=2, rx=3)
    s.circle((x1 + x2) / 2, (y1 + y2) / 2, 8, fill="#111827", stroke="#111827", sw=1)
    for xx in (x1, x2):
        for yy in (y1, y2):
            s.circle(xx, yy, 3, fill="#9ca3af", stroke="#111", sw=1)
    s.text((x1 + x2) / 2, y2 + 24, label, size=12, weight="bold")


def bb_resistor(s, xa, ya, xb, yb, label=None):
    """ブレッドボードに挿した抵抗（足 2 本＋本体）"""
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    s.line(xa, ya, xb, yb, color="#6b7280", w=2)
    if abs(xb - xa) > abs(yb - ya):
        s.rect(mx - 14, my - 6, 28, 12, fill="#e9c98f", stroke="#92400e", sw=1.5, rx=5)
        for k, col in enumerate(("#facc15", "#7c3aed", "#dc2626", "#d4a017")):
            s.rect(mx - 9 + k * 5, my - 6, 2.5, 12, fill=col, stroke="none")
    else:
        s.rect(mx - 6, my - 14, 12, 28, fill="#e9c98f", stroke="#92400e", sw=1.5, rx=5)
        for k, col in enumerate(("#facc15", "#7c3aed", "#dc2626", "#d4a017")):
            s.rect(mx - 6, my - 9 + k * 5, 12, 2.5, fill=col, stroke="none")
    s.circle(xa, ya, 3, fill="#9ca3af", stroke="#111", sw=1)
    s.circle(xb, yb, 3, fill="#9ca3af", stroke="#111", sw=1)
    if label:
        s.text(mx + 12, my, label, size=11, anchor="start", weight="bold")


def h36_bb_overview():
    s = SVG(1100, 520, "ブレッドボード EIC-102B の構造")
    s.text(550, 26, "ブレッドボード EIC-102B（830 穴）：穴の下でつながっている向き", size=16, weight="bold")
    # 金属ベース板と端子
    s.rect(40, 50, 1020, 390, fill="#374151", stroke="#111827", sw=2, rx=10)
    for k, (col, t) in enumerate(((RED, "電源 ＋"), ("#111827", "GND"), ("#eab308", "予備"))):
        cx = 110 + k * 70
        s.circle(cx, 78, 13, fill=col, stroke="#e5e7eb", sw=2)
        s.circle(cx, 78, 4, fill="#9ca3af", stroke="none")
        s.text(cx, 104, t, size=11, color="#fff")
    s.text(330, 80, "← 端子（バインディングポスト）3 個：外部電源をつなぐ", size=12, anchor="start", color="#fff")
    bb = BB(60, 118, p=15)
    bb.draw(s)
    # 接続の例を色で示す
    bb.rail(s, "T+", "rgba(220,38,38,0.25)")
    bb.rail(s, "T-", "rgba(37,99,235,0.25)")
    bb.strip(s, 8, "top", "rgba(22,163,74,0.30)")
    bb.strip(s, 8, "bottom", "rgba(234,88,12,0.30)")
    bb.strip(s, 40, "top", "rgba(22,163,74,0.30)")
    # 説明（下）
    y = 455
    items = [("rgba(220,38,38,0.35)", "電源レール ＋：横 1 列が全部つながる（端から端まで）"),
             ("rgba(37,99,235,0.35)", "電源レール −：同じく横 1 列が全部つながる"),
             ("rgba(22,163,74,0.40)", "端子列：縦 5 穴（a〜e）が 1 組でつながる"),
             ("rgba(234,88,12,0.40)", "f〜j も縦 5 穴で 1 組。中央の溝をまたいではつながらない")]
    for k, (c, t) in enumerate(items):
        xx = 60 + (k % 2) * 520
        yy = y + (k // 2) * 28
        s.rect(xx, yy - 8, 26, 16, fill=c, stroke="none", rx=3)
        s.text(xx + 36, yy, t, size=12.5, anchor="start")
    for c, t in ((8, "8 列の a〜e"), (40, "40 列の a〜e（8 列とは別）")):
        s.rect(bb.x(c) + 10, bb.y("c") - 10, 11 * len(t) + 4, 20, fill="#fff", stroke=GREEN, sw=1, rx=4)
        s.text(bb.x(c) + 16, bb.y("c"), t, size=11, anchor="start", color=GREEN, weight="bold")
    s.rect(bb.x(8) + 10, bb.y("h") - 10, 100, 20, fill="#fff", stroke=ORANGE, sw=1, rx=4)
    s.text(bb.x(8) + 16, bb.y("h"), "8 列の f〜j", size=11, anchor="start", color=ORANGE, weight="bold")
    save(s, "h36_bb_overview.svg")


def h37_bb_tactsw():
    s = SVG(1000, 470, "タクトスイッチの足とブレッドボードへの挿し方")
    s.text(500, 26, "4 本足タクトスイッチ：中央の溝をまたいで挿す", size=16, weight="bold")
    # 左：内部のつながり
    s.rect(30, 50, 400, 405, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(230, 74, "スイッチの中のつながり", size=14, weight="bold")
    x1, x2, y1, y2 = 140, 320, 120, 270
    s.rect(x1 - 20, y1 - 20, x2 - x1 + 40, y2 - y1 + 40, fill="#d1d5db", stroke=INK, sw=2, rx=6)
    s.circle((x1 + x2) / 2, (y1 + y2) / 2, 36, fill="#111827", stroke="#111827")
    s.line(x1, y1, x1, y2, color=BLUE, w=5)
    s.line(x2, y1, x2, y2, color=BLUE, w=5)
    for xx in (x1, x2):
        for yy in (y1, y2):
            s.circle(xx, yy, 9, fill="#9ca3af", stroke=INK, sw=2)
    s.text(x1 - 32, (y1 + y2) / 2, "A", size=15, weight="bold", color=BLUE)
    s.text(x2 + 32, (y1 + y2) / 2, "B", size=15, weight="bold", color=BLUE)
    s.line(x1 + 10, (y1 + y2) / 2, x2 - 10, (y1 + y2) / 2, color=RED, w=3, dash="6,4")
    s.text(230, (y1 + y2) / 2 - 46, "押すと A ↔ B", size=12, color=RED, weight="bold")
    s.text(230, 318, "青：いつもつながっている足の組", size=12, color=BLUE)
    # 右：ブレッドボード上
    s.rect(460, 50, 510, 405, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(715, 74, "ブレッドボードに挿したところ", size=14, weight="bold")
    bb = BB(478, 86, p=16, cols=25)
    bb.draw(s, numbers=(1, 5, 10, 15, 20))
    tact_sw(s, bb, 9, "SW")
    bb.strip(s, 9, "top", "rgba(37,99,235,0.25)")
    bb.strip(s, 11, "top", "rgba(220,38,38,0.25)")
    s.text(bb.x(9) - 16, bb.y("c"), "A", size=13, anchor="end", color=BLUE, weight="bold")
    s.text(bb.x(11) + 16, bb.y("c"), "B", size=13, anchor="start", color=RED, weight="bold")
    s.text(715, 432, "上下（e と f）の足はつながっている組。押すと 9 列と 11 列がつながる", size=11.5, color=MUTED)
    save(s, "h37_bb_tactsw.svg")


CN5_PINS = {26: "GND", 25: "+3V3", 24: "VBATT", 23: "+5V", 22: "NMI", 21: "RES", 20: "P34", 19: "P35",
            18: "P36", 17: "P37", 16: "P50", 15: "P51", 14: "P52", 13: "P53", 12: "P54", 11: "P55",
            10: "P63", 9: "P65", 8: "P66", 7: "P67", 6: "P85", 5: "P86", 4: "P87", 3: "PB4", 2: "PB5", 1: "PB6"}


def header26(s, x, y, p=22, hl=None, names=True):
    """26 ピンコネクタ（2 列 × 13 段）。マイコン側から見て左列 ＝ 偶数（26〜2）、右列 ＝ 奇数（25〜1）。返り値：ピン番号 → 座標"""
    hl = hl or {}
    s.rect(x - 16, y - 16, p + 32, 12 * p + 32, fill="#111827", stroke="#6b7280", sw=2, rx=4)
    pos = {}
    for k in range(13):
        odd, even = 25 - 2 * k, 26 - 2 * k
        for n, xx in ((even, x), (odd, x + p)):
            yy = y + k * p
            pos[n] = (xx, yy)
            col = hl.get(n)
            s.rect(xx - 6, yy - 6, 12, 12, fill=col or "#d1d5db", stroke="#fff" if col else "#9ca3af", sw=1.5)
            if names == "left":
                pass
            elif names:
                if xx == x:
                    s.text(x - 24, yy, f"{CN5_PINS[n]} {n}", size=10.5, anchor="end",
                           color=col if col else MUTED, weight="bold" if col else "normal")
                else:
                    s.text(x + p + 24, yy, f"{n} {CN5_PINS[n]}", size=10.5, anchor="start",
                           color=col if col else MUTED, weight="bold" if col else "normal")
        if names == "left":
            yy = y + k * p
            c1, c2 = hl.get(odd), hl.get(even)
            s.text(x - 24, yy, f"{odd} {CN5_PINS[odd]}", size=10, anchor="end",
                   color=c1 or "#9ca3af", weight="bold" if c1 else "normal")
            s.text(x - 84, yy, f"{CN5_PINS[even]} {even} ／", size=10, anchor="end",
                   color=c2 or "#9ca3af", weight="bold" if c2 else "normal")
    return pos


def h38_bb_sw_wiring():
    s = SVG(1180, 600, "SW0・SW2 のブレッドボード配線例")
    s.text(590, 26, "H8（CN5）とブレッドボードの配線例：外付け SW0・SW2（プルアップ・負論理）", size=16, weight="bold")
    s.rect(20, 46, 250, 380, fill="#1f2937", stroke=INK, sw=2, rx=10)
    s.text(145, 68, "CPU ボード CN5（26 ピン）", size=13, color="#fff", weight="bold")
    YEL = "#eab308"
    pos = header26(s, 206, 110, p=23, hl={25: RED, 26: "#e5e7eb", 16: YEL, 14: GREEN, 23: "#f87171"}, names="left")
    s.text(145, 84, "（左列 ／ 右列 の順に表示）", size=9.5, color="#9ca3af")
    s.text(145, 412, "＋5V（23 番）は使わない", size=11, color="#fca5a5", weight="bold")
    bb = BB(330, 70, p=17, cols=40)
    bb.draw(s, numbers=(1, 5, 10, 15, 20, 25, 30, 35, 40))

    def jw(n, c, r, col, dx):
        x1, y1 = pos[n]
        x2, y2 = bb.x(c), bb.y(r)
        if n % 2 == 0:
            y1 -= 12
            s.line(pos[n][0], pos[n][1], x1, y1, color=col, w=4)
        d = f"M{x1},{y1} L{x1 + dx},{y1} C{x1 + dx + 60},{y1} {x2 - 40},{y2} {x2},{y2}"
        s.path(d, color="#fff", w=8)
        s.path(d, color=col, w=4)
        s.circle(x2, y2, 3.5, fill=col, stroke="#111", sw=1)

    # 電源：25 番 → ＋レール、26 番 → −レール
    jw(25, 2, "T+", RED, 60)
    jw(26, 3, "B-", "#111827", 36)
    for c0, name, col, n in ((10, "SW0", YEL, 16), (22, "SW2", GREEN, 14)):
        tact_sw(s, bb, c0, name)
        bb.wire(s, c0, "j", c0, "B-", "#111827", w=3)
        bb_resistor(s, bb.x(c0 + 2), bb.y("T+"), bb.x(c0 + 2), bb.y("b"), label="4.7 kΩ")
        jw(n, c0 + 2, "c", col, 40 if name == "SW0" else 52)
    # 凡例
    ly = 450
    leg = [(RED, "赤：25 番（+3V3）→ 上の＋レール"), ("#111827", "黒：26 番（GND）→ 下の −レール ／ SW の GND 側（j 段）→ 下の −レール"),
           (YEL, "黄：SW0 の信号側の列 → 16 番（P50）"), (GREEN, "緑：SW2 の信号側の列 → 14 番（P52）")]
    for k, (c, t) in enumerate(leg):
        xx = 40 + (k % 2) * 560
        yy = ly + (k // 2) * 28
        s.line(xx, yy, xx + 34, yy, color=c, w=4)
        s.text(xx + 44, yy, t, size=12.5, anchor="start")
    s.text(40, ly + 66, "抵抗：＋レール ↔ SW の信号側の列（プルアップ、4.7 kΩ ＝ 黄・紫・赤・金）。SW0：列 10（GND 側）・列 12（信号側）、SW2：列 22・列 24（列は一例）", size=12, anchor="start")
    s.text(40, ly + 92, "CN5 の並び：マイコン側から見て左 ＝ 26 番（GND）、右 ＝ 25 番（+3V3）。以下、左列 ＝ 偶数番、右列 ＝ 奇数番", size=12, anchor="start", color=MUTED)
    s.text(40, ly + 118, "配線は必ず給電を止めた状態で行い、テスターで確認してから給電する", size=12, anchor="start", color=RED, weight="bold")
    save(s, "h38_bb_sw_wiring.svg")


def h42_cn5_map():
    s = SVG(1000, 470, "CN5（26 ピン）で使う端子")
    s.text(500, 26, "CN5（26 ピンコネクタ）の端子と、テキスト③で使うピン", size=16, weight="bold")
    s.rect(330, 46, 340, 400, fill="#1f2937", stroke=INK, sw=2, rx=10)
    YEL = "#eab308"
    header26(s, 478, 84, p=26, hl={25: RED, 26: "#9ca3af", 16: YEL, 14: GREEN, 23: "#f87171", 24: "#f87171"})
    rows = [(RED, "25 番 +3V3", "外付け回路の電源（＋レール）"), ("#6b7280", "26 番 GND", "−レール（0 V の基準）"),
            (YEL, "16 番 P50", "SW0（PDR5 の bit0）"), (GREEN, "14 番 P52", "SW2（PDR5 の bit2）"),
            (INK, "信号は 16・14 番だけ", "左列の上から 6・7 段目")]
    for k, (c, a, b) in enumerate(rows):
        y = 90 + k * 58
        s.rect(20, y - 18, 290, 46, fill="#fff", stroke=c, sw=2, rx=8)
        s.text(34, y - 2, a, size=13, anchor="start", weight="bold", color=c)
        s.text(34, y + 17, b, size=11.5, anchor="start")
    warn = [("23 番 +5V", "マイコンの端子・ブレッドボードに使わない"), ("24 番 VBATT", "電池などの電源系。つながない"),
            ("21・22 番 RES・NMI", "リセット・割込み。触らない"), ("4〜6 番 P85〜P87", "E8a の通信に使う。使わない")]
    for k, (a, b) in enumerate(warn):
        y = 90 + k * 70
        s.rect(690, y - 18, 290, 56, fill=LRED, stroke=RED, sw=1.5, rx=8)
        s.text(704, y, a, size=13, anchor="start", weight="bold", color=RED)
        s.text(704, y + 22, b, size=11.5, anchor="start")
    s.text(500, 460, "マイコン側から見て左列 ＝ 偶数番（いちばん上が 26 番 GND）、右列 ＝ 奇数番（いちばん上が 25 番 +3V3）", size=12, color=MUTED)
    save(s, "h42_cn5_map.svg")


def h43_led_wiring():
    s = SVG(1180, 560, "外付け LED の配線例（参考）")
    s.text(590, 26, "参考：外付け LED（負論理）の配線例　＋レール → 抵抗 → LED → 端子（CN10）", size=16, weight="bold")
    # CN10（10 ピン）
    s.rect(20, 60, 250, 230, fill="#1f2937", stroke=INK, sw=2, rx=10)
    s.text(145, 82, "CPU ボード CN10（10 ピン）", size=13, color="#fff", weight="bold")
    cn = {9: "空き", 10: "空き", 7: "P11", 8: "P10", 5: "P14", 6: "P12", 3: "P16", 4: "P15", 1: "P70", 2: "P17"}
    pos = {}
    for k in range(5):
        for n, xx in ((10 - 2 * k, 150), (9 - 2 * k, 174)):
            yy = 112 + k * 30
            pos[n] = (xx, yy)
            hl = n in (8, 7)
            s.rect(xx - 6, yy - 6, 12, 12, fill=ORANGE if hl else "#d1d5db", stroke="#fff", sw=1.5)
        yy = 112 + k * 30
        o, e = 9 - 2 * k, 10 - 2 * k
        hl = o in (7,)
        s.text(110, yy, f"{cn[e]} {e} ／ {o} {cn[o]}", size=10, anchor="end",
               color="#fdba74" if hl else "#9ca3af", weight="bold" if hl else "normal")
    s.text(145, 276, "電源は CN5 の 25・26 番から取る", size=10.5, color="#fca5a5")
    bb = BB(330, 70, p=17, cols=40)
    bb.draw(s, numbers=(1, 5, 10, 15, 20, 25, 30, 35, 40))
    # 電源（CN5 から：簡略表示）
    s.text(250, 330, "CN5 25 番（+3V3）", size=11, anchor="end", color=RED, weight="bold")
    s.text(250, 352, "CN5 26 番（GND）", size=11, anchor="end", color=INK, weight="bold")
    for yy, col, c, r in ((330, RED, 2, "T+"), (352, "#111827", 3, "B-")):
        d = f"M256,{yy} C300,{yy} {bb.x(c) - 30},{bb.y(r)} {bb.x(c)},{bb.y(r)}"
        s.path(d, color="#fff", w=8); s.path(d, color=col, w=4)
        s.circle(bb.x(c), bb.y(r), 3.5, fill=col, stroke="#111", sw=1)
    for c0, n, lab in ((12, 8, "LED0"), (24, 7, "LED1")):
        # 抵抗：＋レール → 列 c0（縦）
        bb_resistor330(s, bb.x(c0), bb.y("T+"), bb.x(c0), bb.y("b"))
        # LED：アノード c0 列 d、カソード c0+2 列 d
        xa, xk, yy = bb.x(c0), bb.x(c0 + 2), bb.y("d")
        s.line(xa, yy, xa, yy + 16, color="#6b7280", w=2)
        s.line(xk, yy, xk, yy + 16, color="#6b7280", w=2)
        s.circle((xa + xk) / 2, yy + 26, 12, fill="#f87171", stroke="#991b1b", sw=2)
        s.circle(xa, yy, 3, fill="#9ca3af", stroke="#111", sw=1); s.circle(xk, yy, 3, fill="#9ca3af", stroke="#111", sw=1)
        s.text(xa - 6, yy - 12, "A", size=10, anchor="end", color=RED, weight="bold")
        s.text(xk + 6, yy - 12, "K", size=10, anchor="start", color=BLUE, weight="bold")
        s.text((xa + xk) / 2, yy + 52, lab, size=11, weight="bold")
        x1, y1 = pos[n]
        x2, y2 = bb.x(c0 + 2), bb.y("b")
        d = f"M{x1},{y1} L{x1 + 50 + (12 if n == 7 else 0)},{y1} C{x1 + 140},{y1} {x2 - 60},{y2 - 60} {x2},{y2}"
        s.path(d, color="#fff", w=8); s.path(d, color=ORANGE, w=4)
        s.circle(x2, y2, 3.5, fill=ORANGE, stroke="#111", sw=1)
    s.text(40, 400, "流れる向き：＋レール（3.3 V）→ 抵抗 → LED のアノード（A・長い足）→ カソード（K・短い足）→ CN10 の端子 → マイコンが L を出すと点灯", size=12.5, anchor="start")
    s.text(40, 426, "LED の 2 本の足は別の列に挿す（同じ列だと短絡）。抵抗は LED 1 個に 1 本", size=12.5, anchor="start")
    s.text(40, 452, "抵抗値：VOL の保証条件 IOL ＝ 0.4 mA を超えないよう R ≧ 3.3 V ÷ 0.4 mA ＝ 8.25 kΩ → 10 kΩ（茶・黒・橙・金、最大 0.33 mA）", size=12.5, anchor="start")
    s.text(40, 478, "CN10 の 1 番ピンは P70（LED3）。配布コードも LED3 を PDR7 の bit0 に出力している", size=12, anchor="start", color=MUTED)
    s.text(40, 504, "図の列番号・抵抗値は一例。実際の部品と値は指定に従う", size=12, anchor="start", color=MUTED)
    save(s, "h43_led_wiring.svg")


def bb_resistor330(s, xa, ya, xb, yb):
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    s.line(xa, ya, xb, yb, color="#6b7280", w=2)
    s.rect(mx - 6, my - 14, 12, 28, fill="#e9c98f", stroke="#92400e", sw=1.5, rx=5)
    for k, col in enumerate(("#8b4513", "#111111", "#f97316", "#d4a017")):
        s.rect(mx - 6, my - 9 + k * 5, 12, 2.5, fill=col, stroke="none")
    s.circle(xa, ya, 3, fill="#9ca3af", stroke="#111", sw=1)
    s.circle(xb, yb, 3, fill="#9ca3af", stroke="#111", sw=1)
    s.text(mx + 10, my, "10 kΩ", size=10.5, anchor="start", weight="bold")


def tester(s, x, y, mode, display, scale=1.0):
    """デジタルテスター（本体・表示・つまみ・端子）。返り値：COM・VΩ 端子の座標"""
    w, h = 190, 300
    s.rect(x, y, w, h, fill="#facc15", stroke="#a16207", sw=2.5, rx=16)
    s.rect(x + 14, y + 14, w - 28, h - 28, fill="#374151", stroke="none", rx=10)
    s.rect(x + 28, y + 28, w - 56, 56, fill="#d9f99d", stroke="#4d7c0f", sw=2, rx=4)
    mono(s, x + w / 2, y + 58, display, size=22, weight="bold", color="#1a2e05")
    cx, cy = x + w / 2, y + 160
    s.circle(cx, cy, 40, fill="#111827", stroke="#9ca3af", sw=2)
    pos = {"OFF": -90, "DCV": -40, "ACV": 0, "Ω": 40, "導通": 90, "A": 140}
    import math
    for t, a in pos.items():
        r = math.radians(a - 90)
        tx, ty = cx + 58 * math.cos(r), cy + 58 * math.sin(r)
        s.text(tx, ty, t, size=10.5, color="#fde047" if t == mode else "#e5e7eb", weight="bold" if t == mode else "normal")
    r = math.radians(pos[mode] - 90)
    s.line(cx, cy, cx + 34 * math.cos(r), cy + 34 * math.sin(r), color="#fde047", w=5)
    com = (x + 60, y + 258)
    vo = (x + 130, y + 258)
    for (px, py), t, c in ((com, "COM", "#111"), (vo, "VΩ", RED)):
        s.circle(px, py, 11, fill=c, stroke="#e5e7eb", sw=2)
        s.text(px, py - 22, t, size=10, color="#fff", weight="bold")
    return com, vo


def probe(s, start, end, color, label=None, ctrl=None):
    (x1, y1), (x2, y2) = start, end
    c = ctrl or ((x1 + x2) / 2, max(y1, y2) + 60)
    s.path(f"M{x1},{y1} Q{c[0]},{c[1]} {x2},{y2 + 26}", color=color, w=3.5)
    s.rect(x2 - 5, y2 + 6, 10, 26, fill=color, stroke="#111", sw=1, rx=3)
    s.line(x2, y2 + 6, x2, y2, color="#9ca3af", w=2.5)
    if label:
        s.text(x2 + 10, y2 + 22, label, size=11, anchor="start", color=color, weight="bold")


def h39_tester_continuity():
    s = SVG(1100, 480, "テスター：導通チェック")
    s.text(550, 26, "テスターの使い方①　導通チェック（電源 OFF）：配線とスイッチを確かめる", size=16, weight="bold")
    com, vo = tester(s, 40, 70, "導通", "ピッ 0Ω")
    bb = BB(300, 80, p=18, cols=26)
    bb.draw(s, numbers=(1, 5, 10, 15, 20, 25))
    tact_sw(s, bb, 10, "SW0")
    bb.wire(s, 10, "j", 10, "B-", "#111827", w=3)
    probe(s, com, (bb.x(10), bb.y("c")), "#111", "黒", ctrl=(260, 420))
    probe(s, vo, (bb.x(12), bb.y("c")), RED, "赤", ctrl=(330, 440))
    s.rect(820, 70, 260, 250, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    rows = ["つまみを「導通」（ブザー記号）", "赤・黒の棒を SW の両側の列へ",
            "押していない → 鳴らない", "押している → ピッと鳴る（≒ 0 Ω）",
            "鳴りっぱなし → 向きが 90° 違う", "ジャンパ線も両端を当てて確認"]
    for k, t in enumerate(rows):
        s.text(836, 100 + k * 36, f"{k+1}. {t}", size=12.5, anchor="start", weight="bold" if k in (2, 3) else "normal",
               color=RED if k == 4 else INK)
    s.rect(300, 400, 780, 60, fill=LRED, stroke=RED, sw=1.5, rx=8)
    s.text(690, 420, "導通・抵抗の測定は必ず電源を切った状態で行う", size=13.5, weight="bold", color=RED)
    s.text(690, 444, "電圧がかかった回路で測ると、正しく測れないうえにテスターを傷めることがある", size=12, color=RED)
    save(s, "h39_tester_continuity.svg")


def h40_tester_resistance():
    s = SVG(1000, 420, "テスター：抵抗の測定")
    s.text(500, 26, "テスターの使い方②　抵抗の測定（電源 OFF・回路から外して測る）", size=16, weight="bold")
    com, vo = tester(s, 40, 70, "Ω", "4.70 kΩ")
    # 抵抗単体
    bb_resistor(s, 420, 160, 620, 160, label=None)
    s.text(520, 130, "プルアップ抵抗（単体）", size=13, weight="bold")
    probe(s, com, (420, 160), "#111", "黒", ctrl=(300, 380))
    probe(s, vo, (620, 160), RED, "赤", ctrl=(420, 400))
    s.rect(680, 70, 300, 290, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    rows = ["つまみを「Ω」へ", "抵抗の両足に赤・黒を当てる", "向き（赤・黒）は関係ない",
            "表示が指定の値に近いか確認", "（4.7 kΩ ±5 % なら 4.47〜4.94 kΩ）", "指で両足を同時につままない",
            "回路に挿したままだと別の経路の", "抵抗も一緒に測ってしまう"]
    for k, t in enumerate(rows):
        s.text(696, 100 + k * 32, t, size=12.5, anchor="start", color=MUTED if k in (4, 6, 7) else INK)
    s.text(500, 400, "色帯（カラーコード）を読むのと合わせて確認すると、取り違えを防げる", size=12.5, color=MUTED)
    save(s, "h40_tester_resistance.svg")


def h41_tester_voltage():
    s = SVG(1100, 520, "テスター：電圧の測定")
    s.text(550, 26, "テスターの使い方③　直流電圧の測定（電源 ON）：入力端子の H・L を確かめる", size=16, weight="bold")
    for k, (pressed, disp) in enumerate(((False, "3.30 V"), (True, "0.00 V"))):
        ox = 20 + k * 545
        s.rect(ox, 50, 525, 400, fill=LGRAY if not pressed else LRED, stroke=MUTED, sw=1, rx=10)
        s.text(ox + 262, 74, "SW0 を離している" if not pressed else "SW0 を押している", size=14, weight="bold",
               color=BLUE if not pressed else RED)
        com, vo = tester(s, ox + 14, 96, "DCV", disp)
        bb = BB(ox + 222, 108, p=14, cols=16)
        s.text(ox + 232, 96, "黒：下の −レール", size=11, anchor="start", weight="bold")
        s.text(ox + 372, 96, "赤：P50 の列（信号側）", size=11, anchor="start", color=RED, weight="bold")
        bb.draw(s, labels=False)
        tact_sw(s, bb, 6, "SW0")
        bb.wire(s, 6, "j", 6, "B-", "#111827", w=3)
        bb_resistor(s, bb.x(8), bb.y("T+"), bb.x(8), bb.y("b"))
        if pressed:
            s.circle((bb.x(6) + bb.x(8)) / 2, (bb.y("e") + bb.y("f")) / 2, 10, fill="none", stroke=RED, sw=3)
        probe(s, com, (bb.x(13), bb.y("B-")), "#111", None, ctrl=(ox + 200, 470))
        probe(s, vo, (bb.x(8), bb.y("c")), RED, None, ctrl=(ox + 260, 480))
        s.text(ox + 262, 430, "H（1）と読める電圧" if not pressed else "L（0）と読める電圧", size=13, weight="bold",
               color=BLUE if not pressed else RED)
    s.text(550, 482, "つまみは直流電圧（DCV）。黒は GND（下の −レール）、赤は測りたい点。まず上の＋レールと下の −レールの間が 3.3 V（5 V ではない）かを確かめる", size=12, color=MUTED)
    s.text(550, 504, "表示の値は一例。実機ではプログラムを動かしていなくても、SW を押す・離すで電圧が切り替わることを確認できる", size=12, color=MUTED)
    save(s, "h41_tester_voltage.svg")


def h44_color_code():
    s = SVG(1100, 560, "抵抗のカラーコード（4.7 kΩ）")
    s.text(550, 26, "抵抗のカラーコード：プルアップ抵抗 4.7 kΩ の読み方", size=16, weight="bold")
    COL = [("黒", "#111111", 0), ("茶", "#8b4513", 1), ("赤", "#dc2626", 2), ("橙", "#f97316", 3), ("黄", "#facc15", 4),
           ("緑", "#16a34a", 5), ("青", "#2563eb", 6), ("紫", "#7c3aed", 7), ("灰", "#9ca3af", 8), ("白", "#ffffff", 9)]
    cmap = {n: c for n, c, _ in COL}
    cmap["金"] = "#d4a017"

    def body(x, y, bands, w=360, h=64):
        s.line(x - 60, y, x + w + 30, y, color="#9ca3af", w=4)
        s.rect(x, y - h / 2, w, h, fill="#e9c98f", stroke="#92400e", sw=2, rx=26)
        xs = []
        n = len(bands)
        for k, b in enumerate(bands):
            bx = x + 44 + k * 54 if k < n - 1 else x + w - 58
            s.rect(bx, y - h / 2, 18, h, fill=cmap[b], stroke="#555" if b in ("白", "黄") else "none", sw=1)
            xs.append(bx + 9)
        return xs

    # 4 本帯
    s.text(40, 70, "4 本帯（炭素皮膜抵抗、誤差 ±5 %）", size=14, anchor="start", weight="bold")
    xs = body(110, 130, ["黄", "紫", "赤", "金"])
    labs = [("黄", "4", "1 桁目"), ("紫", "7", "2 桁目"), ("赤", "× 10²", "倍率"), ("金", "±5 %", "誤差")]
    for x, (c, v, t) in zip(xs, labs):
        s.line(x, 164, x, 184, color=MUTED, w=1.5)
        s.text(x, 198, c, size=13, weight="bold")
        s.text(x, 218, v, size=13, color=BLUE, weight="bold")
        s.text(x, 238, t, size=10.5, color=MUTED)
    s.text(560, 120, "4・7 × 100 ＝ 4700 Ω ＝ 4.7 kΩ", size=17, anchor="start", weight="bold", color=BLUE)
    s.text(560, 148, "誤差 ±5 % → 4.47〜4.94 kΩ ならよい", size=13, anchor="start")
    # 5 本帯
    s.text(40, 290, "5 本帯（金属皮膜抵抗、誤差 ±1 %）", size=14, anchor="start", weight="bold")
    xs = body(110, 350, ["黄", "紫", "黒", "茶", "茶"])
    labs = [("黄", "4", "1 桁目"), ("紫", "7", "2 桁目"), ("黒", "0", "3 桁目"), ("茶", "× 10¹", "倍率"), ("茶", "±1 %", "誤差")]
    for x, (c, v, t) in zip(xs, labs):
        s.line(x, 384, x, 404, color=MUTED, w=1.5)
        s.text(x, 418, c, size=13, weight="bold")
        s.text(x, 438, v, size=13, color=BLUE, weight="bold")
        s.text(x, 458, t, size=10.5, color=MUTED)
    s.text(560, 340, "4・7・0 × 10 ＝ 4700 Ω ＝ 4.7 kΩ", size=17, anchor="start", weight="bold", color=BLUE)
    s.text(560, 368, "誤差 ±1 % → 4.65〜4.75 kΩ ならよい", size=13, anchor="start")
    # 色と数字の表
    s.text(560, 205, "色と数字", size=13, anchor="start", weight="bold")
    for k, (n, c, v) in enumerate(COL):
        x = 560 + k * 52
        s.rect(x, 218, 44, 26, fill=c, stroke="#555", sw=1, rx=3)
        s.text(x + 22, 231, n, size=12, color="#fff" if v in (0, 1, 2, 5, 6, 7) else INK, weight="bold")
        s.text(x + 22, 258, str(v), size=13, weight="bold")
    s.rect(560, 270, 44, 0.1, fill="none", stroke="none")
    s.text(560, 290 - 4, "", size=1)
    # 注意
    s.rect(40, 482, 1020, 64, fill=LYEL, stroke=ORANGE, sw=1.5, rx=8)
    s.text(56, 502, "読む向き：誤差の帯（金・茶など）は片側に離れて付いている → その帯を右にして左から読む", size=12.5, anchor="start")
    s.text(56, 526, "黄と橙、赤と茶は見分けにくい。迷ったらテスターの Ω で測る（4.7 kΩ と 47 kΩ・470 Ω の取り違えに注意：倍率の帯が赤か橙か茶か）", size=12.5, anchor="start")
    save(s, "h44_color_code.svg")


def h45_system():
    s = SVG(1200, 520, "H8 とブレッドボードの接続（全体）")
    s.text(600, 26, "全体の接続：パソコン → E8a → H8 基板（CPU ボード＋拡張基板）→ CN5 → ブレッドボード", size=16, weight="bold")
    # PC
    s.rect(20, 80, 150, 100, fill=LGRAY, stroke=INK, sw=2, rx=8)
    s.rect(34, 92, 122, 64, fill="#bfdbfe", stroke=BLUE, sw=1.5)
    s.text(95, 124, "HEW", size=14, weight="bold", color=BLUE)
    s.text(95, 196, "パソコン", size=13, weight="bold")
    # E8a
    s.rect(230, 96, 130, 70, fill="#e5e7eb", stroke=INK, sw=2, rx=8)
    s.text(295, 124, "E8a", size=15, weight="bold")
    s.circle(340, 108, 5, fill=GREEN, stroke="none")
    s.text(295, 148, "エミュレータ", size=11, color=MUTED)
    s.path("M170,130 L230,130", color=INK, w=4)
    s.text(200, 118, "USB", size=11, weight="bold")
    s.text(200, 152, "③ 最後", size=10.5, color=RED)
    # 基板
    s.rect(430, 60, 330, 330, fill="#065f46", stroke=INK, sw=2, rx=10)
    s.text(595, 82, "CPU ボード VS-WRC003LV（下）", size=12.5, color="#fff", weight="bold")
    s.rect(450, 96, 290, 120, fill="#166534", stroke="#bbf7d0", sw=1.5, rx=6, dash="6,4")
    s.text(595, 116, "拡張基板 VS-WRC004LV（上に重ねる）", size=12, color="#dcfce7", weight="bold")
    s.rect(470, 132, 80, 34, fill="#111827", stroke="#fff", sw=1.5, rx=3)
    s.text(510, 149, "14 ピン", size=11, color="#fff")
    s.path("M360,140 C400,140 420,149 470,149", color="#6b7280", w=6)
    s.text(392, 190, "② 14 ピン", size=10.5, color=INK, weight="bold")
    s.rect(580, 230, 70, 46, fill="#374151", stroke="#fff", sw=1.5, rx=4)
    s.text(615, 246, "H8/", size=10, color="#fff")
    s.text(615, 262, "36064", size=10, color="#fff")
    # 内蔵 LED
    for k, (c, t) in enumerate((("#f97316", "橙 P60"), ("#22c55e", "緑 P64"))):
        s.circle(480 + k * 50, 300, 9, fill=c, stroke="#fff", sw=1.5)
        s.text(480 + k * 50, 322, t, size=10, color="#fff")
    s.text(505, 344, "内蔵 LED（負論理）", size=10.5, color="#dcfce7")
    # CN5
    s.rect(690, 220, 40, 150, fill="#111827", stroke="#fff", sw=1.5, rx=3)
    for k in range(7):
        s.rect(697, 230 + k * 20, 10, 10, fill="#d1d5db", stroke="none")
        s.rect(713, 230 + k * 20, 10, 10, fill="#d1d5db", stroke="none")
    s.text(702, 214, "26", size=9, color="#fff"); s.text(718, 214, "25", size=9, color="#fff")
    s.text(710, 384, "CN5", size=12, color="#fff", weight="bold")
    # ジャンパ線
    YEL = "#eab308"
    cols = [(RED, "25 +3V3"), ("#111827", "26 GND"), (YEL, "16 P50"), (GREEN, "14 P52")]
    starts = [(718, 235), (702, 235), (702, 335), (702, 355)]
    for k, (c, t) in enumerate(cols):
        sx, y1 = starts[k]
        y2 = 140 + k * 42
        d = f"M{sx},{y1} C800,{y1} 800,{y2} 860,{y2}"
        s.path(d, color="#fff", w=8); s.path(d, color=c, w=4)
        s.text(852, y2 - 10, t, size=10.5, color=c if c != "#111827" else INK, weight="bold", anchor="end")
    # ブレッドボード
    bb = BB(860, 70, p=11, cols=28)
    bb.draw(s, labels=False)
    s.text(1020, 400, "ブレッドボード EIC-102B", size=12.5, weight="bold")
    s.text(1020, 420, "SW0・SW2・4.7 kΩ × 2", size=11, color=MUTED)
    # 電源の流れ
    s.rect(20, 440, 1160, 64, fill=LYEL, stroke=ORANGE, sw=1.5, rx=8)
    s.text(36, 462, "電源の流れ：パソコン（USB）→ E8a → 14 ピンケーブル → 基板（3.3 V、最大 300 mA）→ CN5 の 25 番 → ブレッドボードの＋レール", size=12.5, anchor="start")
    s.text(36, 488, "つなぐ順：① 基板を組む・ブレッドボードを配線 → ② 14 ピンケーブル → ③ USB（最後）。外すときは USB が最初", size=12.5, anchor="start", weight="bold")
    save(s, "h45_system.svg")


def h46_schematic():
    s = SVG(1200, 560, "回路図：H8 とブレッドボードの回路")
    s.text(600, 26, "回路図：どこまでが基板で、どこからがブレッドボードか", size=16, weight="bold")
    # 領域
    s.rect(20, 50, 520, 460, fill="#f0fdf4", stroke=GREEN, sw=1.5, rx=10, dash="8,5")
    s.text(280, 72, "H8 基板（CPU ボード）の中", size=13.5, weight="bold", color=GREEN)
    s.rect(640, 50, 540, 460, fill="#fffbeb", stroke=ORANGE, sw=1.5, rx=10, dash="8,5")
    s.text(910, 72, "ブレッドボードに組む回路", size=13.5, weight="bold", color=ORANGE)
    # マイコン
    s.rect(180, 120, 170, 300, fill="#374151", stroke=INK, sw=2, rx=6)
    s.text(265, 140, "H8/36064", size=13, color="#fff", weight="bold")
    pins_r = [("P50", 190), ("P52", 280)]
    for t, y in pins_r:
        s.line(350, y, 380, y, w=2.5)
        s.text(340, y, t, size=12, anchor="end", color="#fff", weight="bold")
        s.text(358, y - 10, "入力", size=9.5, anchor="start", color=MUTED)
    pins_l = [("P60", 200, "#f97316", "橙"), ("P64", 330, "#22c55e", "緑")]
    for t, y, c, n in pins_l:
        s.line(150, y, 180, y, w=2.5)
        s.text(190, y, t, size=12, anchor="start", color="#fff", weight="bold")
        # LED（負論理）：+3V3 → R → LED → 端子
        s.line(70, y - 60, 70, y - 48, w=2)
        s.text(70, y - 68, "+3V3", size=10.5, weight="bold", color=RED)
        s.resistor(70, y - 30, vertical=True, length=36)
        s.line(70, y - 12, 70, y - 6, w=2)
        s.poly([(58, y - 6), (82, y - 6), (70, y + 10)], fill=c, color=INK, w=1.5, close=True)
        s.line(58, y + 10, 82, y + 10, w=2)
        s.line(70, y + 10, 70, y + 26, w=2)
        s.line(70, y + 26, 150, y + 26, w=2)
        s.line(150, y + 26, 150, y, w=2)
        s.text(100, y - 2, f"LED（{n}）", size=10.5, anchor="start")
    s.text(100, 450, "内蔵 LED と抵抗は基板上にある（配線不要）", size=11, color=MUTED, anchor="start")
    # CN5（境界）
    s.rect(560, 100, 60, 360, fill="#111827", stroke=INK, sw=2, rx=4)
    s.text(590, 92, "CN5", size=13, weight="bold")
    cn = [(25, "+3V3", 130, RED), (16, "P50", 190, "#eab308"), (14, "P52", 280, GREEN), (26, "GND", 430, "#111827")]
    for n, t, y, c in cn:
        s.rect(582, y - 7, 16, 14, fill="#d1d5db", stroke="#fff", sw=1)
        s.text(574, y - 14, f"{n}", size=10, color="#fff", anchor="end", weight="bold")
    s.line(380, 190, 582, 190, w=2.5); s.line(380, 280, 582, 280, w=2.5)
    s.line(450, 130, 582, 130, color=RED, w=2.5); s.text(450, 120, "基板の +3V3", size=10.5, anchor="start", color=RED)
    s.line(470, 430, 582, 430, w=2.5); s.line(470, 430, 470, 446, w=2.5); s.gnd(470, 446)
    # ブレッドボード側
    YEL = "#eab308"
    s.line(598, 130, 1100, 130, color=RED, w=3)
    s.text(1110, 130, "＋レール", size=11.5, anchor="start", color=RED, weight="bold")
    s.line(598, 430, 1100, 430, color="#111827", w=3)
    s.text(1110, 430, "−レール", size=11.5, anchor="start", weight="bold")
    for k, (name, y, c, xr) in enumerate((("SW0", 190, YEL, 760), ("SW2", 280, GREEN, 960))):
        s.line(598, y, xr, y, color=c, w=3)
        s.dot(xr, y, r=5, color=c)
        # プルアップ
        s.line(xr, 130, xr, 140, w=2)
        s.resistor(xr, 162, vertical=True, length=44)
        s.text(xr + 18, 158, "4.7 kΩ", size=11.5, anchor="start", weight="bold")
        s.text(xr + 18, 174, "黄紫赤金", size=10, anchor="start", color=MUTED)
        s.line(xr, 184, xr, y, w=2)
        # SW
        s.line(xr, y, xr, 340, w=2)
        s.line(xr, 340, xr + 18, 372, w=2.5)
        s.circle(xr, 340, 3, fill=INK); s.circle(xr, 376, 3, fill=INK)
        s.text(xr + 24, 360, name, size=12, anchor="start", weight="bold")
        s.line(xr, 376, xr, 430, w=2)
        s.dot(xr, 430)
        s.text(xr - 10, y + 16, "信号側の列", size=10, anchor="end", color=c)
        s.text(xr - 10, 400, "GND 側の列", size=10, anchor="end", color=MUTED)
    s.text(600, 540, "外付けするのはプルアップ抵抗とスイッチだけ。LED は基板内蔵のものを使う（asm02_sw01〜04）", size=12.5, weight="bold")
    save(s, "h46_schematic.svg")


def h47_steps():
    s = SVG(1200, 800, "配線の手順（6 ステップ）")
    s.text(600, 26, "ブレッドボードの配線手順（給電を止めた状態で ① → ⑥）", size=16, weight="bold")
    YEL = "#eab308"
    steps = ["① タクトスイッチを溝をまたいで挿す", "② SW の GND 側の列（下半分）→ 下の −",
             "③ 4.7 kΩ：＋レール → 信号側の列", "④ テスターで確認（電源 OFF）",
             "⑤ 電源：25 番 → 上の＋、26 番 → 下の−", "⑥ 信号線：16 番 → SW0、14 番 → SW2"]
    notes = ["SW0：列 6・8、SW2：列 16・18（一例）", "黒の短いジャンパ線 2 本（j 段 → 下の −レール）",
             "色：黄・紫・赤・金。足は折り曲げて挿す", "導通：押したときだけ鳴る／Ω：4.47〜4.94 kΩ",
             "赤 → 上の＋、黒 → 下の−。23 番（+5V）は不可", "黄 ＝ P50、緑 ＝ P52 → 見直してから給電"]
    for i in range(6):
        ox, oy = 20 + (i % 3) * 395, 50 + (i // 3) * 375
        s.rect(ox, oy, 380, 360, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
        s.text(ox + 14, oy + 22, steps[i], size=13, anchor="start", weight="bold")
        bb = BB(ox + 30, oy + 40, p=11, cols=24)
        bb.draw(s, numbers=(1, 5, 10, 15, 20))
        if i >= 0:
            tact_sw(s, bb, 6, "SW0"); tact_sw(s, bb, 16, "SW2")
        if i >= 1:
            bb.wire(s, 6, "j", 6, "B-", "#111827", w=2.5)
            bb.wire(s, 16, "j", 16, "B-", "#111827", w=2.5)
        if i >= 2:
            bb_resistor(s, bb.x(8), bb.y("T+"), bb.x(8), bb.y("b"))
            bb_resistor(s, bb.x(18), bb.y("T+"), bb.x(18), bb.y("b"))
        if i == 3:
            for (c, col) in ((6, "#111"), (8, RED)):
                s.line(bb.x(c), bb.y("c"), bb.x(c) + (-30 if c == 6 else 30), bb.y("c") + 150, color=col, w=3)
                s.rect(bb.x(c) - 3, bb.y("c"), 6, 16, fill=col, stroke="#111", sw=1)
            s.text(ox + 190, oy + 300, "テスターの棒を SW0 の両側の列へ", size=11, color=MUTED)
        if i >= 4:
            ly = oy + 280
            for k, (c, r, col, t) in enumerate(((2, "T+", RED, "CN5 25 番"), (3, "B-", "#111827", "CN5 26 番"))):
                x2, y2 = bb.x(c), bb.y(r)
                tx = ox + 40 + k * 90
                d = f"M{x2},{y2} C{x2 - 30},{y2 + 80} {tx},{ly - 60} {tx},{ly}"
                s.path(d, color="#fff", w=7); s.path(d, color=col, w=3.5)
                s.circle(x2, y2, 3, fill=col, stroke="#111", sw=1)
                s.text(tx, ly + 14, t, size=10.5, weight="bold", color=col)
        if i >= 5:
            ly = oy + 280
            for k, (c, col, t) in enumerate(((8, YEL, "CN5 16 番"), (18, GREEN, "CN5 14 番"))):
                x2, y2 = bb.x(c), bb.y("c")
                tx = ox + 230 + k * 90
                d = f"M{x2},{y2} C{x2 + 40},{y2 + 40} {tx},{ly - 80} {tx},{ly}"
                s.path(d, color="#fff", w=7); s.path(d, color=col, w=3.5)
                s.circle(x2, y2, 3, fill=col, stroke="#111", sw=1)
                s.text(tx, ly + 14, t, size=10.5, weight="bold", color=col if col != YEL else "#a16207")
        s.text(ox + 190, oy + 338, notes[i], size=11.5, color=RED if i in (4,) else INK)
    save(s, "h47_steps.svg")


def h48_vih_vil():
    s = SVG(1100, 430, "入力電圧の判定：VIH と VIL")
    s.text(550, 26, "Vcc ＝ 3.3 V の入力端子：H は 2.64 V 以上、L は 0.66 V 以下", size=16, weight="bold")
    x0, x1, y0, h = 120, 960, 120, 70
    def X(v):
        return x0 + (x1 - x0) * v / 3.6
    s.rect(X(0), y0, X(0.66) - X(0), h, fill=LBLUE, stroke=BLUE, sw=2)
    s.rect(X(0.66), y0, X(2.64) - X(0.66), h, fill="#f3f4f6", stroke=MUTED, sw=2, dash="6,4")
    s.rect(X(2.64), y0, X(3.6) - X(2.64), h, fill=LRED, stroke=RED, sw=2)
    s.text((X(0) + X(0.66)) / 2, y0 + 28, "L（0）", size=16, weight="bold", color=BLUE)
    s.text((X(0) + X(0.66)) / 2, y0 + 52, "0〜0.66 V", size=12, color=BLUE)
    s.text((X(0.66) + X(2.64)) / 2, y0 + 28, "H とも L とも決まらない（不定）", size=15, weight="bold", color=MUTED)
    s.text((X(0.66) + X(2.64)) / 2, y0 + 52, "0.66〜2.64 V：この範囲の電圧を入れない", size=12, color=MUTED)
    s.text((X(2.64) + X(3.6)) / 2, y0 + 28, "H（1）", size=16, weight="bold", color=RED)
    s.text((X(2.64) + X(3.6)) / 2, y0 + 52, "2.64〜3.6 V", size=12, color=RED)
    for v, t, c in ((0, "0 V", INK), (0.66, "VIL（最大）＝ 3.3 × 0.2 ＝ 0.66 V", BLUE), (2.64, "VIH（最小）＝ 3.3 × 0.8 ＝ 2.64 V", RED),
                    (3.3, "Vcc 3.3 V", INK), (3.6, "Vcc ＋ 0.3 ＝ 3.6 V（上限）", ORANGE)):
        s.line(X(v), y0 - 8, X(v), y0 + h + 10, color=c, w=2)
        if v in (0.66, 3.3):
            s.text(X(v), y0 + h + 28, t, size=12, color=c, weight="bold")
        elif v == 0:
            s.text(X(v), y0 + h + 28, t, size=12, color=c)
        else:
            s.text(X(v), y0 - 18, t, size=12, color=c, weight="bold")
    # SW 回路での実際の電圧
    s.rect(60, 260, 980, 150, fill="#fff", stroke=MUTED, sw=1, rx=10)
    s.text(80, 284, "プルアップ 4.7 kΩ の SW 回路では", size=14, anchor="start", weight="bold")
    for k, (name, v, txt, c) in enumerate((("SW を押している", 0.0, "≒ 0 V（GND に直結）→ 0.66 V 以下なので確実に L", BLUE),
                                          ("SW を離している", 3.3, "≒ 3.3 V（漏れ電流 × 4.7 kΩ の電圧降下はごくわずか）→ 2.64 V 以上なので確実に H", RED))):
        y = 318 + k * 40
        s.text(80, y, name, size=13, anchor="start", weight="bold", color=c)
        s.text(240, y, txt, size=12.5, anchor="start")
    s.text(80, 396, "抵抗がない（フローティング）と、電圧が不定の範囲をさまよい、H と L がでたらめに読める", size=12, anchor="start", color=MUTED)
    save(s, "h48_vih_vil.svg")


def h49_p5_dc():
    s = SVG(1150, 600, "P50〜P57 の DC 特性（Vcc ＝ 3.3 V）")
    s.text(575, 26, "P50〜P57 の DC 特性を電圧の目盛りで見る（Vcc ＝ 3.3 V）", size=16, weight="bold")
    y0, y1 = 520, 80          # 0 V → y0、3.6 V → y1
    def Y(v):
        return y0 - (y0 - y1) * v / 3.6
    # 目盛り
    for v in (0, 0.4, 0.66, 1.3, 2.64, 2.8, 3.3, 3.6):
        s.line(70, Y(v), 80, Y(v), w=1.5)
        s.text(64, Y(v), f"{v:g} V", size=11, anchor="end", color=MUTED)
    s.line(80, Y(0), 80, Y(3.6), w=1.5)
    # 出力側（左の柱）
    s.text(230, 60, "出力（この端子が出す電圧）", size=13, weight="bold")
    s.rect(160, Y(3.3), 140, Y(2.8) - Y(3.3), fill=LRED, stroke=RED, sw=2)
    s.text(230, (Y(3.3) + Y(2.8)) / 2, "H 出力 P50〜P55", size=11.5, weight="bold", color=RED)
    s.text(230, (Y(3.3) + Y(2.8)) / 2 + 16, "VOH ≥ Vcc − 0.5 ＝ 2.8 V", size=10.5, color=RED)
    s.rect(160, Y(3.3), 140, Y(1.3) - Y(3.3), fill="none", stroke=ORANGE, sw=2, dash="6,4")
    s.text(230, (Y(2.8) + Y(1.3)) / 2, "H 出力 P56・P57", size=11.5, weight="bold", color=ORANGE)
    s.text(230, (Y(2.8) + Y(1.3)) / 2 + 16, "VOH ≥ Vcc − 2.0 ＝ 1.3 V", size=10.5, color=ORANGE)
    s.rect(160, Y(0.4), 140, Y(0) - Y(0.4), fill=LBLUE, stroke=BLUE, sw=2)
    s.text(230, (Y(0.4) + Y(0)) / 2, "L 出力 VOL ≤ 0.4 V", size=11.5, weight="bold", color=BLUE)
    s.text(230, Y(0) + 20, "（IOH・IOL ＝ 0.1・0.4 mA の条件）", size=10.5, color=MUTED)
    # 入力側（右の柱）
    s.text(560, 60, "入力（この端子がどう読むか）", size=13, weight="bold")
    s.rect(490, Y(3.6), 140, Y(2.64) - Y(3.6), fill=LRED, stroke=RED, sw=2)
    s.text(560, (Y(3.6) + Y(2.64)) / 2 - 8, "H と読む", size=12, weight="bold", color=RED)
    s.text(560, (Y(3.6) + Y(2.64)) / 2 + 10, "VIH：2.64〜3.6 V", size=10.5, color=RED)
    s.rect(490, Y(2.64), 140, Y(0.66) - Y(2.64), fill="#f3f4f6", stroke=MUTED, sw=1.5, dash="6,4")
    s.text(560, (Y(2.64) + Y(0.66)) / 2, "不定", size=13, weight="bold", color=MUTED)
    s.rect(490, Y(0.66), 140, Y(0) - Y(0.66), fill=LBLUE, stroke=BLUE, sw=2)
    s.text(560, (Y(0.66) + Y(0)) / 2 - 8, "L と読む", size=12, weight="bold", color=BLUE)
    s.text(560, (Y(0.66) + Y(0)) / 2 + 10, "VIL：−0.3〜0.66 V", size=10.5, color=BLUE)
    # マージン
    s.line(300, Y(2.8), 490, Y(2.8), color=RED, w=1, dash="3,3")
    s.line(300, Y(0.4), 490, Y(0.4), color=BLUE, w=1, dash="3,3")
    arrow(s, 395, Y(2.8), 395, Y(2.64), color=RED, w=1.6, both=True)
    s.text(402, Y(2.72) - 14, "余裕 0.16 V", size=10.5, anchor="start", color=RED, weight="bold")
    arrow(s, 395, Y(0.4), 395, Y(0.66), color=BLUE, w=1.6, both=True)
    s.text(402, Y(0.53) - 2, "余裕 0.26 V", size=10.5, anchor="start", color=BLUE, weight="bold")
    s.line(300, Y(1.3), 490, Y(1.3), color=ORANGE, w=1, dash="3,3")
    s.text(395, Y(1.3) + 16, "1.3 V は H と読めない", size=10.5, color=ORANGE, weight="bold")
    # 電流の表
    s.rect(680, 70, 450, 450, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(905, 94, "電流の規格（Vcc ＝ 3.3 V で使える値）", size=13, weight="bold")
    rows = [("入力リーク電流 |IIL|", "1.0 µA 以下"), ("プルアップ MOS 電流（P50〜P55）", "約 60 µA（参考値）"),
            ("P56・P57 のプルアップ MOS", "なし"), ("入力容量 CIN", "15 pF 以下"),
            ("出力 L 許容電流 IOL（1 端子）", "0.5 mA まで"), ("出力 H 許容電流 −IOH（1 端子）", "0.2 mA まで"),
            ("IOL 総和（ポート 6 等以外）", "20 mA まで"), ("−IOH 総和（全出力端子）", "8.0 mA まで"),
            ("参考：ポート 6 の IOL（1 端子）", "10 mA まで")]
    for k, (a, b) in enumerate(rows):
        y = 128 + k * 40
        s.rect(694, y - 15, 422, 32, fill="#fff", stroke="#e5e7eb", sw=1, rx=4)
        s.text(704, y, a, size=11.5, anchor="start")
        s.text(1106, y, b, size=12, anchor="end", weight="bold", color=PURPLE if k == 8 else INK)
    s.text(905, 498, "Vcc ＝ 4.0〜5.5 V の条件の行は 3.3 V では使わない", size=11, color=MUTED)
    s.text(575, 576, "出典：ハードウェアマニュアル 21.2.2 DC 特性（表 21.2）の P50〜P57 に当てはまる行を Vcc ＝ 3.3 V で計算", size=11.5, color=MUTED)
    save(s, "h49_p5_dc.svg")


# ================================================================ テキスト④⑤⑥
CN10_PINS = {10: "空き", 9: "空き", 8: "P10", 7: "P11", 6: "P12", 5: "P14", 4: "P15", 3: "P16", 2: "P17", 1: "P70"}
LED_PIN = {0: 8, 1: 7, 2: 6, 3: 1, 4: 5, 5: 4, 6: 3, 7: 2}
LED_SIG = {0: "P10", 1: "P11", 2: "P12", 3: "P70", 4: "P14", 5: "P15", 6: "P16", 7: "P17"}
LCOL = ["#e11d48", "#ea580c", "#ca8a04", "#16a34a", "#0891b2", "#2563eb", "#7c3aed", "#db2777"]


def header10(s, x, y, p=24, hl=None, title="CN10（10 ピン）"):
    hl = hl or {}
    s.rect(x - 150, y - 46, 200, 5 * p + 66, fill="#1f2937", stroke=INK, sw=2, rx=8)
    s.text(x - 50, y - 26, title, size=12.5, color="#fff", weight="bold")
    s.rect(x - 16, y - 16, p + 32, 4 * p + 32, fill="#111827", stroke="#6b7280", sw=1.5, rx=3)
    pos = {}
    for k in range(5):
        ev, od = 10 - 2 * k, 9 - 2 * k
        yy = y + k * p
        for n, xx in ((ev, x), (od, x + p)):
            pos[n] = (xx, yy)
            c = hl.get(n)
            s.rect(xx - 6, yy - 6, 12, 12, fill=c or "#d1d5db", stroke="#fff", sw=1.2)
        c1, c2 = hl.get(ev), hl.get(od)
        s.text(x - 84, yy, f"{CN10_PINS[ev]} {ev} ／", size=10, anchor="end", color=c1 or "#9ca3af", weight="bold" if c1 else "normal")
        s.text(x - 24, yy, f"{od} {CN10_PINS[od]}", size=10, anchor="end", color=c2 or "#9ca3af", weight="bold" if c2 else "normal")
    return pos


def bb_led_v(s, bb, c, color, label, small=False):
    """溝をまたいで縦に挿した LED（アノード ＝ e 段、カソード ＝ f 段）"""
    x, ya, yk = bb.x(c), bb.y("e"), bb.y("f")
    s.line(x, ya, x, yk, color="#6b7280", w=2)
    s.circle(x, (ya + yk) / 2, 9, fill=color, stroke="#111", sw=1.5)
    s.circle(x, ya, 3, fill="#9ca3af", stroke="#111", sw=1)
    s.circle(x, yk, 3, fill="#9ca3af", stroke="#111", sw=1)
    if small:
        s.text(x, (ya + yk) / 2, label.replace("LED", ""), size=10, weight="bold", color="#fff")
        return
    s.rect(x + 12, (ya + yk) / 2 - 9, 40, 18, fill="#fff", stroke=color, sw=1, rx=3)
    s.text(x + 32, (ya + yk) / 2, label, size=10, weight="bold", color=color)


def bb_res27(s, bb, c):
    xa, ya, xb, yb = bb.x(c), bb.y("T+"), bb.x(c), bb.y("c")
    mx, my = xa, (ya + yb) / 2
    s.line(xa, ya, xb, yb, color="#6b7280", w=2)
    s.rect(mx - 5, my - 13, 10, 26, fill="#e9c98f", stroke="#92400e", sw=1.2, rx=4)
    for k, col in enumerate(("#8b4513", "#111111", "#f97316", "#d4a017")):
        s.rect(mx - 5, my - 8 + k * 4.6, 10, 2.2, fill=col, stroke="none")
    s.circle(xa, ya, 2.6, fill="#9ca3af", stroke="#111", sw=1)
    s.circle(xb, yb, 2.6, fill="#9ca3af", stroke="#111", sw=1)


def h50_led8_wiring():
    s = SVG(1250, 640, "外付け LED 8 灯の配線（CN10）")
    s.text(625, 26, "外付け LED 8 灯の配線例：上の＋レール → 10 kΩ → LED（A → K）→ CN10（負論理：L で点灯）", size=15, weight="bold")
    bb = BB(300, 60, p=14, cols=60)
    bb.draw(s, numbers=(1, 10, 20, 30, 40, 50, 60))
    pos = header10(s, 190, 430, hl={LED_PIN[i]: LCOL[i] for i in range(8)})
    # 電源
    s.text(140, 112, "CN5 25 番（+3V3）", size=11.5, anchor="middle", color=RED, weight="bold")
    d = f"M150,130 C150,{bb.y('T+')} {bb.x(2) - 40},{bb.y('T+')} {bb.x(2)},{bb.y('T+')}"
    s.path(d, color="#fff", w=8); s.path(d, color=RED, w=4); s.circle(bb.x(2), bb.y("T+"), 3.5, fill=RED, stroke="#111", sw=1)
    cols = {7: 12, 6: 18, 5: 24, 4: 30, 3: 36, 2: 42, 1: 48, 0: 54}
    for i in range(8):
        c = cols[i]
        bb_res27(s, bb, c)
        bb_led_v(s, bb, c, LCOL[i], f"LED{i}")
        x1, y1 = bb.x(c), bb.y("j")
        px, py = pos[LED_PIN[i]]
        lane = bb.y("B-") + 70 + i * 9
        dd = f"M{x1},{y1} L{x1},{lane} L{px + 70 + i * 6},{lane} L{px + 70 + i * 6},{py} L{px},{py}"
        s.path(dd, color="#fff", w=6); s.path(dd, color=LCOL[i], w=2.8)
        s.circle(x1, y1, 3, fill=LCOL[i], stroke="#111", sw=1)
    s.rect(300, 560, 930, 70, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
    s.text(316, 580, "LED は溝をまたいで縦に挿す：アノード（A・長い足）＝ 上半分（e 段）、カソード（K・短い足）＝ 下半分（f 段）", size=12, anchor="start")
    s.text(316, 602, "抵抗 10 kΩ（茶・黒・橙・金）：上の＋レール ↔ アノードの列（上半分）。カソードの列（下半分の j 段）から CN10 へ", size=12, anchor="start")
    s.text(316, 624, "4 灯演習は LED4〜7（CN10 の 5・4・3・2 番）だけ配線すればよい。LED の電流は 1 個 最大 0.33 mA（VF・VOL を 0 V とした上限。IOL ＝ 0.4 mA の保証条件以内）", size=12, anchor="start", color=MUTED)
    save(s, "h50_led8_wiring.svg")


def h51_shift():
    s = SVG(1150, 560, "シフト命令と順次点灯のデータ")
    s.text(575, 26, "シフト命令（論理シフト）と、順次点灯のデータの作り方", size=16, weight="bold")
    def row(x, y, bits, w=34, hl=None, label=None):
        hl = hl or {}
        for i, b in enumerate(bits):
            cell(s, x + i * w, y, w, 30, b, fill=hl.get(i, "#fff"), size=14, mono_=True)
        if label:
            s.text(x - 12, y + 15, label, size=12.5, anchor="end", weight="bold")
    s.text(220, 62, "SHLL.B R0L：左へ 1 ビット", size=13.5, weight="bold", color=BLUE)
    row(100, 76, list("00000001"), label="前")
    row(100, 130, list("00000010"), hl={7: LYEL}, label="後")
    for i in range(1, 8):
        arrow(s, 100 + i * 34 + 17, 107, 100 + (i - 1) * 34 + 17, 129, color=BLUE, w=1.3)
    s.text(100 + 7 * 34 + 17, 176, "空いた bit0 に 0", size=11, color=ORANGE)
    s.text(100, 176, "bit7 は C へ", size=11, color=MUTED, anchor="start")
    s.text(760, 62, "SHLR.B R0L：右へ 1 ビット", size=13.5, weight="bold", color=BLUE)
    row(640, 76, list("10000000"), label="前")
    row(640, 130, list("01000000"), hl={0: LYEL}, label="後")
    for i in range(0, 7):
        arrow(s, 640 + i * 34 + 17, 107, 640 + (i + 1) * 34 + 17, 129, color=BLUE, w=1.3)
    s.text(640 + 17, 176, "空いた bit7 に 0", size=11, color=ORANGE)
    s.text(640 + 8 * 34, 176, "bit0 は C へ", size=11, color=MUTED, anchor="end")
    # 4 灯
    s.rect(20, 200, 540, 340, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(290, 222, "4 灯（負論理データ）：SHLL のあと OR 0FH", size=13.5, weight="bold")
    seq = ["EF", "DF", "BF", "7F", "EF"]
    for k, v in enumerate(seq):
        y = 244 + k * 56
        b = format(int(v, 16), "08b")
        row(150, y, list(b), w=30, hl={i: LRED for i in range(4) if b[i] == "0"}, label=f"H'{v}")
        on = [7 - i for i in range(4) if b[i] == "0"]
        s.text(420, y + 15, f"LED{on[0]} 点灯" if on else "", size=12, anchor="start", color=RED, weight="bold")
        if k < 4:
            s.text(470, y + 44, "SHLL → OR 0F" if k < 3 else "SHLL → OR 0F ＝ FF → EF へ", size=10.5, anchor="middle", color=MUTED)
    # 8 灯
    s.rect(580, 200, 550, 340, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(855, 222, "8 灯（点灯マスク：点灯させたい bit ＝ 1）：SHLL", size=13.5, weight="bold")
    for k in range(8):
        v = 1 << k
        y = 240 + k * 34
        b = format(v, "08b")
        for i, ch in enumerate(b):
            cell(s, 700 + i * 26, y, 26, 26, ch, fill=LYEL if ch == "1" else "#fff", size=12, mono_=True)
        mono(s, 680, y + 13, f"{v:02X}", size=13, anchor="end", weight="bold")
        s.text(918, y + 13, f"LED{k}", size=11.5, anchor="start")
    s.text(1000, 300, "80 の次は", size=12, anchor="start")
    s.text(1000, 320, "SHLL で 00", size=12, anchor="start")
    s.text(1000, 340, "→ 01 へ戻す", size=12, anchor="start", color=RED, weight="bold")
    s.text(1000, 400, "出力の前に", size=12, anchor="start")
    s.text(1000, 420, "NOT で反転", size=12, anchor="start", weight="bold", color=BLUE)
    s.text(1000, 440, "（負論理へ）", size=12, anchor="start")
    save(s, "h51_shift.svg")


def h52_two_ports():
    s = SVG(1150, 470, "8 ビットの点灯データを 2 ポートへ出力")
    s.text(575, 26, "LED8_DATA（8 ビット）を PDR1 と PDR7 の 2 つのポートへ分けて出力する", size=16, weight="bold")
    w, x0 = 56, 300
    def bits(y, label, vals, colors, note=None):
        s.text(x0 - 16, y + 18, label, size=13, anchor="end", weight="bold")
        for i in range(8):
            cell(s, x0 + i * w, y, w, 36, vals[i], fill=colors[i], size=12.5)
        if note:
            s.text(x0 + 8 * w + 16, y + 18, note, size=12, anchor="start", color=MUTED)
    lab = [f"LED{7 - i}" for i in range(8)]
    for i in range(8):
        s.text(x0 + i * w + w / 2, 60, f"b{7 - i}", size=11, color=MUTED)
    bits(72, "LED8_DATA（FB80H）", ["0", "0", "0", "0", "1", "0", "0", "0"], [LGRAY] * 4 + [LYEL] + [LGRAY] * 3, "例：08H（LED3 を点灯）")
    for i in range(8):
        s.text(x0 + i * w + w / 2, 124, lab[i], size=10.5, color=MUTED)
    arrow(s, 560, 134, 560, 160, w=2)
    s.text(580, 148, "not.b R0L", size=12, anchor="start", weight="bold", color=BLUE)
    bits(164, "R0L", ["1", "1", "1", "1", "0", "1", "1", "1"], ["#fff"] * 4 + [LRED] + ["#fff"] * 3, "F7H（負論理）")
    arrow(s, 430, 202, 430, 236, w=2)
    s.text(410, 220, "mov.b R0L,@PDR1", size=11.5, anchor="end", color=BLUE)
    sig1 = ["P17", "P16", "P15", "P14", "なし", "P12", "P11", "P10"]
    bits(240, "PDR1", sig1, [LBLUE] * 4 + ["#f3f4f6"] + [LBLUE] * 3)
    s.text(x0 + 4 * w + w / 2, 292, "bit3 は端子に出ない", size=11, color=RED)
    arrow(s, 760, 202, 900, 300, w=2, color=ORANGE)
    s.text(860, 236, "shlr.b × 3 回", size=12, anchor="start", weight="bold", color=ORANGE)
    bits(320, "R0L（3 回右シフト後）", ["0", "0", "0", "1", "1", "1", "1", "0"], ["#fff"] * 7 + [LRED], "元の bit3 が bit0 へ")
    arrow(s, x0 + 7 * w + w / 2, 358, x0 + 7 * w + w / 2, 388, w=2)
    s.text(x0 + 7 * w + w / 2 - 12, 374, "mov.b R0L,@PDR7", size=11.5, anchor="end", color=BLUE)
    bits(392, "PDR7", ["—", "—", "—", "—", "—", "—", "—", "P70"], ["#f3f4f6"] * 7 + [LBLUE], "PCR7 ＝ 01H：bit0 だけ出力")
    s.text(575, 456, "P13 はマイコンに存在しないので、LED3 だけ別のポート（P70）を使う。LED8_ON は ER0 を PUSH・POP で保護する", size=12.5, color=MUTED)
    save(s, "h52_two_ports.svg")


def h53_sw8_wiring():
    s = SVG(1250, 640, "8 個の SW の配線（CN5）")
    s.text(625, 26, "8 個の SW（SW0〜SW7）の配線例：4.7 kΩ でプルアップ、負論理。SW6・SW7 はポート 6（P66・P67）", size=15, weight="bold")
    bb = BB(300, 60, p=14, cols=60)
    bb.draw(s, numbers=(1, 10, 20, 30, 40, 50, 60))
    sigs = [(0, "P50", 16), (1, "P51", 15), (2, "P52", 14), (3, "P53", 13), (4, "P54", 12), (5, "P55", 11), (6, "P66", 8), (7, "P67", 7)]
    hl = {n: LCOL[i] for i, _, n in sigs}
    hl[25] = RED; hl[26] = "#e5e7eb"
    s.rect(20, 46, 250, 420, fill="#1f2937", stroke=INK, sw=2, rx=10)
    s.text(145, 68, "CPU ボード CN5（26 ピン）", size=12.5, color="#fff", weight="bold")
    pos = header26(s, 206, 104, p=24, hl=hl, names="left")
    # 電源
    for n, c, r, col in ((25, 2, "T+", RED), (26, 3, "B-", "#111827")):
        x1, y1 = pos[n]; x2, y2 = bb.x(c), bb.y(r)
        if n % 2 == 0:
            y1 -= 12
        d = f"M{x1},{y1} C{x1 + 60},{y1} {x2 - 40},{y2} {x2},{y2}"
        s.path(d, color="#fff", w=8); s.path(d, color=col, w=4); s.circle(x2, y2, 3.5, fill=col, stroke="#111", sw=1)
    for i, sig, n in sigs:
        c0 = 6 + i * 7
        tact_sw(s, bb, c0, f"SW{i}")
        bb.wire(s, c0, "j", c0, "B-", "#111827", w=2.5)
        xr, yr1, yr2 = bb.x(c0 + 2), bb.y("T+"), bb.y("b")
        s.line(xr, yr1, xr, yr2, color="#6b7280", w=2)
        s.rect(xr - 5, (yr1 + yr2) / 2 - 12, 10, 24, fill="#e9c98f", stroke="#92400e", sw=1.2, rx=4)
        for k, col in enumerate(("#facc15", "#7c3aed", "#dc2626", "#d4a017")):
            s.rect(xr - 5, (yr1 + yr2) / 2 - 8 + k * 4.4, 10, 2.2, fill=col, stroke="none")
        x1, y1 = bb.x(c0 + 2), bb.y("c")
        px, py = pos[n]
        lane = 44 + i * 2
        dd = f"M{x1},{y1} L{x1 + 10},{y1} L{x1 + 10},{lane} L{px + 40 + i * 5},{lane} L{px + 40 + i * 5},{py} L{px},{py}"
        s.path(dd, color="#fff", w=6); s.path(dd, color=LCOL[i], w=2.6)
        s.circle(x1, y1, 3, fill=LCOL[i], stroke="#111", sw=1)
        s.text(bb.x(c0 + 1), 60 + bb.h + 16, f"{sig}・{n} 番", size=10.5, color=LCOL[i], weight="bold")
    s.rect(300, 500, 930, 128, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
    rows = ["各 SW：上半分の右の列 ＝ 信号側（4.7 kΩ で上の＋レールへプルアップ、c 段から CN5 へ）、下半分の左の列（j 段）→ 下の −レール",
            "SW0〜SW5 ＝ P50〜P55（CN5 16〜11 番、PDR5 の bit0〜5）、SW6・SW7 ＝ P66・P67（CN5 8・7 番、PDR6 の bit6・7）",
            "ポート 6 にはプルアップ MOS がないので SW6・SW7 も外付け 4.7 kΩ が必要。P56・P57 は使わない",
            "P54・P55・P66・P67 は拡張基板のモータ制御にも使われる → 接続点・競合を事前に確認する"]
    for k, t in enumerate(rows):
        s.text(316, 522 + k * 28, t, size=12, anchor="start", color=RED if k == 3 else INK)
    save(s, "h53_sw8_wiring.svg")


def h54_sw_scan():
    s = SVG(1150, 470, "SW_SCAN：2 つのポートを 1 バイトにまとめる")
    s.text(575, 26, "SW_SCAN：PDR5 の bit0〜5 と PDR6 の bit6・7 を 1 バイトにまとめ、NOT で「押した ＝ 1」にする", size=15, weight="bold")
    w, x0 = 60, 320
    for i in range(8):
        s.text(x0 + i * w + w / 2, 58, f"b{7 - i}", size=11, color=MUTED)
    def bits(y, label, vals, fills, note=None, code=None):
        s.text(x0 - 16, y + 17, label, size=12.5, anchor="end", weight="bold")
        for i in range(8):
            cell(s, x0 + i * w, y, w, 34, vals[i], fill=fills[i], size=12)
        if note:
            s.text(x0 + 8 * w + 16, y + 17, note, size=12, anchor="start", color=MUTED)
        if code:
            mono(s, x0 - 16, y + 34, code, size=11, anchor="end", color=BLUE)
    W, G, Y = "#fff", "#f3f4f6", LYEL
    bits(70, "PDR5", ["?", "?", "1", "1", "0", "1", "1", "1"], [G, G] + [LBLUE] * 6, "SW0〜5（例：SW3 を押している）")
    bits(120, "AND 3FH", ["0", "0", "1", "1", "0", "1", "1", "1"], [W, W] + [Y] * 6, "bit0〜5 を残す", "and.b #h'3f,R0L")
    bits(190, "PDR6", ["1", "1", "?", "?", "?", "?", "?", "?"], [LBLUE] * 2 + [G] * 6, "SW6・7（離している）")
    bits(240, "AND C0H", ["1", "1", "0", "0", "0", "0", "0", "0"], [Y] * 2 + [W] * 6, "bit6・7 を残す", "and.b #h'c0,R0H")
    bits(310, "OR", ["1", "1", "1", "1", "0", "1", "1", "1"], [Y] * 8, "1 バイトに結合（負論理）", "or.b R0H,R0L")
    bits(370, "NOT → SW8_DATA", ["0", "0", "0", "0", "1", "0", "0", "0"], [W] * 4 + [LRED] + [W] * 3, "08H ＝ SW3 だけ ON", "not.b R0L")
    for i in range(8):
        s.text(x0 + i * w + w / 2, 420, f"SW{7 - i}", size=11, color=MUTED)
    s.text(575, 452, "同時押し（例：SW0 と SW3 → 09H）は 01H・02H・… のどれとも一致しないので、asm04_sw03 では何もしない", size=12.5, color=MUTED)
    save(s, "h54_sw_scan.svg")


def h55_polling_interrupt():
    s = SVG(1150, 430, "ポーリングと割込み")
    s.text(575, 26, "ポーリング処理と割込み処理の違い", size=16, weight="bold")
    for k, (title, col) in enumerate((("ポーリング：メインループで入力を繰り返し確認", BLUE), ("割込み：要求が受理されると所定の処理へ移る", RED))):
        y0 = 60 + k * 180
        s.text(40, y0 + 6, title, size=14, anchor="start", weight="bold", color=col)
        x = 40
        if k == 0:
            for j in range(6):
                for t, ww, f in (("SW を読む", 80, LYEL), ("LED 処理・時間待ち（SW は見ていない）", 90, LGRAY)):
                    s.rect(x, y0 + 26, ww, 44, fill=f, stroke=MUTED, sw=1)
                    if j < 2:
                        s.text(x + ww / 2, y0 + 48, t if ww == 80 else "待ち", size=10.5)
                    x += ww
            s.line(470, y0 + 18, 470, y0 + 90, color=RED, w=3)
            s.text(470, y0 + 104, "ここで SW を押して", size=11, color=RED)
            s.text(470, y0 + 120, "すぐ離すと見逃す", size=11, color=RED, weight="bold")
            s.text(640, y0 + 104, "→ 確認は「次に SW を読むとき」まで遅れる", size=12, anchor="start")
        else:
            s.rect(40, y0 + 26, 430, 44, fill=LGRAY, stroke=MUTED, sw=1)
            s.text(255, y0 + 48, "通常処理（LED 点滅など）", size=12)
            s.rect(470, y0 + 26, 220, 44, fill=LRED, stroke=RED, sw=1.5)
            s.text(580, y0 + 48, "割込み処理（wkp）", size=12, weight="bold")
            s.rect(690, y0 + 26, 400, 44, fill=LGRAY, stroke=MUTED, sw=1)
            s.text(890, y0 + 48, "通常処理の続き（RTE で戻る）", size=12)
            s.line(470, y0 + 18, 470, y0 + 90, color=RED, w=3)
            s.text(470, y0 + 104, "SW0 の立下りで要求", size=11, color=RED, weight="bold")
            s.text(470, y0 + 120, "→ すぐ割込み処理へ", size=11, color=RED)
            s.text(760, y0 + 110, "通常処理は入力を見なくてよい", size=12, anchor="start")
    s.rect(40, 390 - 6, 1070, 40, fill=LYEL, stroke=ORANGE, sw=1, rx=8)
    s.text(575, 398 + 6, "ポーリングは処理の流れが追いやすい ／ 割込みは許可設定・優先順位・復帰処理（レジスタの保護）が必要", size=13)
    save(s, "h55_polling_interrupt.svg")


def h56_rts_rte():
    s = SVG(1150, 470, "JSR・RTS と 割込み・RTE")
    s.text(575, 26, "サブルーチン（JSR・RTS）と割込み（受理・RTE）でスタックに積まれるもの", size=16, weight="bold")
    def stack(x, y, items, title, col):
        s.text(x + 110, y - 14, title, size=13.5, weight="bold", color=col)
        for i, (t, f) in enumerate(items):
            cell(s, x, y + i * 40, 220, 40, t, fill=f, size=12.5)
        s.text(x - 10, y + 20, "SP →", size=12, anchor="end", weight="bold")
    stack(120, 90, [("戻り番地（PC）2 バイト", LYEL), ("（呼び出し前のスタック）", LGRAY)], "JSR で積まれる", BLUE)
    s.text(230, 200, "RTS：PC だけを取り出して戻る", size=13, weight="bold", color=BLUE)
    s.text(230, 224, "CCR（フラグ）は戻らない", size=12, color=MUTED)
    stack(700, 90, [("CCR（＋未使用 1 バイト）", LORANGE), ("戻り番地（PC）2 バイト", LYEL), ("（割込み前のスタック）", LGRAY)], "割込み受理で CPU が積む", RED)
    s.text(810, 240, "RTE：CCR と PC を取り出して戻る", size=13, weight="bold", color=RED)
    s.text(810, 264, "I ビットも元に戻る（割込みが再び受け付けられる）", size=12, color=MUTED)
    s.rect(40, 300, 1070, 150, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    rows = [("割込み処理の流れ", True), ("① 初期設定：ベクタ（0024H）、端子機能（PMR5）、要因（IEGR2・IWPR）、許可（IENR1・CCR の I ＝ 0）", False),
            ("② 要求：外部入力のエッジ（SW0 の立下り）で割込み要求が発生 ／ ③ 受理：CPU が PC・CCR を保存し、I ＝ 1 にして割込み処理へ", False),
            ("④ 復帰：必要なレジスタを復帰し、要因フラグ（IWPR）をクリアして RTE で戻る", False),
            ("RTE が戻すのは PC と CCR だけ。割込み処理で使う ER0 などは自分で PUSH・POP しないと、通常処理の値が壊れる", True)]
    for k, (t, b) in enumerate(rows):
        s.text(60, 324 + k * 28, t, size=12.5, anchor="start", weight="bold" if b else "normal", color=RED if k == 4 else INK)
    save(s, "h56_rts_rte.svg")


def h57_int01_timeline():
    s = SVG(1150, 470, "asm05_int01：割込みの前後で LED がどう変わるか")
    s.text(575, 26, "asm05_int01：SW0 を押すと、通常の点滅を中断して「緑のみ 2 秒」→ RTE で点滅に戻る", size=15, weight="bold")
    y = 90
    LG = "#dcfce7"
    segs = [(40, 150, "両方点灯 1 秒", LORANGE, "PDR6 ＝ 00H"), (190, 150, "両方消灯 1 秒", LGRAY, "PDR6 ＝ 11H"),
            (340, 90, "両方点灯…", LORANGE, "PDR6 ＝ 00H")]
    for x, w, t, f, sub in segs:
        s.rect(x, y, w, 56, fill=f, stroke=MUTED, sw=1); s.text(x + w / 2, y + 22, t, size=12, weight="bold"); s.text(x + w / 2, y + 42, sub, size=10.5)
    s.rect(430, y, 300, 56, fill=LG, stroke=GREEN, sw=2)
    s.text(580, y + 22, "wkp：緑（P64）のみ点灯 約 2 秒", size=12.5, weight="bold", color=GREEN)
    s.text(580, y + 42, "PDR6 ＝ 01H、timer1s を 2 回", size=10.5)
    s.rect(730, y, 130, 56, fill=LG, stroke=GREEN, sw=1, dash="5,3")
    s.text(795, y + 22, "緑のみの続き", size=11.5, weight="bold")
    s.text(795, y + 42, "中断した待ちの残り", size=10.5)
    s.rect(860, y, 125, 56, fill=LGRAY, stroke=MUTED, sw=1); s.text(922, y + 22, "両方消灯 1 秒", size=11.5, weight="bold"); s.text(922, y + 42, "PDR6 ＝ 11H", size=10.5)
    s.rect(985, y, 125, 56, fill=LORANGE, stroke=MUTED, sw=1); s.text(1047, y + 22, "両方点灯 1 秒", size=11.5, weight="bold"); s.text(1047, y + 42, "点滅を再開", size=10.5)
    arrow(s, 430, y - 22, 430, y - 2, color=RED, w=2)
    s.text(430, y - 30, "SW0 を押す（WKP0 の立下り）→ 割込み受理", size=11.5, color=RED, weight="bold")
    arrow(s, 730, y + 80, 730, y + 60, color=BLUE, w=2)
    s.text(730, y + 96, "RTE：割込み前の PC・CCR に戻る", size=11.5, color=BLUE, weight="bold")
    s.text(40, y + 130, "・wkp の中で使う timer1s・timer は ER0 を PUSH・POP するので、通常処理の待ちカウンタ（ER0）はそのまま残る", size=12.5, anchor="start")
    s.text(40, y + 156, "・RTE 後は中断した 1 秒待ちの残りを数え終えてから、次の PDR6 への書込み（11H）で通常の点滅に戻る", size=12.5, anchor="start")
    s.text(40, y + 182, "・そのため「緑のみ」は 2 秒 ＋（中断した待ちの残り）続いて見える。最大で約 3 秒", size=12.5, anchor="start")
    s.rect(40, 300, 1070, 150, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(60, 324, "wkp の流れ（配布ソース）", size=13.5, anchor="start", weight="bold")
    code = [("wkp:    mov.b #h'00,R0L ／ mov.b R0L,@IENR1", "まず割込みを禁止"),
            ("        mov.b #h'01,R0L ／ mov.b R0L,@PDR6", "P60 ＝ 1（橙 消灯）、P64 ＝ 0（緑 点灯）"),
            ("        jsr @timer1s ／ jsr @timer1s", "約 2 秒待つ"),
            ("        mov.b #h'00,R0L ／ mov.b R0L,@IWPR", "WKP0 の要因フラグをクリア"),
            ("        mov.b #b'00100000,R0L ／ mov.b R0L,@IENR1 ／ rte", "割込みを再び許可して復帰")]
    for k, (c, t) in enumerate(code):
        lead = len(c) - len(c.lstrip(" "))
        mono(s, 70 + lead * 7.2, 352 + k * 21, c.lstrip(" ").replace(" ", "\u00a0"), size=12, anchor="start")
        s.text(640, 352 + k * 21, "; " + t, size=12, anchor="start", color=MUTED)
    save(s, "h57_int01_timeline.svg")


def h65_wkp_dc():
    s = SVG(1150, 470, "WKP0 と汎用入力 P50 のしきい値（Vcc ＝ 3.3 V）")
    s.text(575, 26, "同じ P50 でも、WKP0（割込み機能）として使うと判定の電圧が厳しくなる（Vcc ＝ 3.3 V）", size=15, weight="bold")
    x0, x1 = 200, 1060
    def X(v):
        return x0 + (x1 - x0) * v / 3.6
    rows = (("汎用入力 P50", 0.66, 2.64, "3.3 × 0.2", "3.3 × 0.8", 90), ("WKP0（割込み）", 0.33, 2.97, "3.3 × 0.1", "3.3 × 0.9", 220))
    for name, lo, hi, flo, fhi, y in rows:
        h = 60
        s.text(x0 - 16, y + h / 2, name, size=14, anchor="end", weight="bold")
        s.rect(X(0), y, X(lo) - X(0), h, fill=LBLUE, stroke=BLUE, sw=2)
        s.rect(X(lo), y, X(hi) - X(lo), h, fill="#f3f4f6", stroke=MUTED, sw=2, dash="6,4")
        s.rect(X(hi), y, X(3.6) - X(hi), h, fill=LRED, stroke=RED, sw=2)
        s.text((X(0) + X(lo)) / 2, y + h / 2, "L", size=15, weight="bold", color=BLUE)
        s.text((X(lo) + X(hi)) / 2, y + h / 2, "判定保証なし（この範囲を避ける）", size=13, color=MUTED, weight="bold")
        s.text((X(hi) + X(3.2953)) / 2, y + h / 2, "H", size=15, weight="bold", color=RED)
        s.text(X(lo), y + h + 18, f"VIL ≦ {flo} ＝ {lo:.2f} V", size=11.5, color=BLUE, weight="bold")
        s.text(X(hi), y - 12, f"VIH ≧ {fhi} ＝ {hi:.2f} V", size=11.5, color=RED, weight="bold")
    for v, t in ((0, "押す ≒ 0 V"), (3.2953, "離す ≒ 3.2953 V")):
        s.line(X(v), 70, X(v), 300, color=GREEN, w=2.5, dash="5,3")
        s.text(X(v), 322, t, size=12, color=GREEN, weight="bold", anchor="end" if v > 1 else "start")
    s.rect(40, 345, 1070, 110, fill="#fff", stroke=MUTED, sw=1, rx=10)
    s.text(60, 370, "4.7 kΩ プルアップで確認", size=13.5, anchor="start", weight="bold")
    s.text(60, 398, "離す：3.3 − 4700 × 1.0 μA ＝ 3.3 − 0.0047 ＝ 3.2953 V ≧ 2.97 V → H（余裕は約 0.33 V。汎用入力のときの約 0.66 V より小さい）", size=12.5, anchor="start")
    s.text(60, 424, "押す：GND に直結してほぼ 0 V ≦ 0.33 V → L。押下電流は 3.3 ÷ 4700 ≒ 0.70 mA", size=12.5, anchor="start")
    save(s, "h65_wkp_dc.svg")


# ================================================================ プログラム別の配線図
SW_SIG = {0: ("P50", 16), 1: ("P51", 15), 2: ("P52", 14), 3: ("P53", 13), 4: ("P54", 12), 5: ("P55", 11), 6: ("P66", 8), 7: ("P67", 7)}


def wiring_combo(fname, title, sws=(), leds=(), note=None):
    W = 1600
    s = SVG(W, 720, title)
    s.text(W / 2, 26, title, size=16, weight="bold")
    bb = BB(330, 62, p=14, cols=63)
    bb.draw(s, numbers=(1, 10, 20, 30, 40, 50, 60))
    top = 62
    bottom = 62 + bb.h
    # CN5
    s.rect(20, 46, 260, 360, fill="#1f2937", stroke=INK, sw=2, rx=10)
    s.text(150, 66, "CPU ボード CN5（26 ピン）", size=12.5, color="#fff", weight="bold")
    hl = {25: RED, 26: "#e5e7eb"}
    for k in sws:
        hl[SW_SIG[k][1]] = LCOL[k]
    pos5 = header26(s, 214, 100, p=22, hl=hl, names="left")
    for n, c, r, col in ((25, 2, "T+", RED), (26, 3, "B-", "#111827")):
        x1, y1 = pos5[n]; x2, y2 = bb.x(c), bb.y(r)
        if n % 2 == 0:
            y1 -= 11
            s.line(pos5[n][0], pos5[n][1], x1, y1, color=col, w=4)
        d = f"M{x1},{y1} C{x1 + 70},{y1} {x2 - 50},{y2} {x2},{y2}"
        s.path(d, color="#fff", w=8); s.path(d, color=col, w=4)
        s.circle(x2, y2, 3.5, fill=col, stroke="#111", sw=1)
    # SW
    for k_i, k in enumerate(sws):
        c0 = 5 + k_i * 4
        tact_sw(s, bb, c0, f"SW{k}")
        bb.wire(s, c0, "j", c0, "B-", "#111827", w=2.5)
        xr, yr1, yr2 = bb.x(c0 + 2), bb.y("T+"), bb.y("b")
        s.line(xr, yr1, xr, yr2, color="#6b7280", w=2)
        s.rect(xr - 5, (yr1 + yr2) / 2 - 12, 10, 24, fill="#e9c98f", stroke="#92400e", sw=1.2, rx=4)
        for kk, col in enumerate(("#facc15", "#7c3aed", "#dc2626", "#d4a017")):
            s.rect(xr - 5, (yr1 + yr2) / 2 - 8 + kk * 4.4, 10, 2.2, fill=col, stroke="none")
        x1, y1 = bb.x(c0 + 2), bb.y("c")
        px, py = pos5[SW_SIG[k][1]]
        lane = 40 + k_i * 2.4
        dd = f"M{x1},{y1} L{x1 + 9},{y1} L{x1 + 9},{lane} L{px + 40 + k_i * 5},{lane} L{px + 40 + k_i * 5},{py} L{px},{py}"
        s.path(dd, color="#fff", w=6); s.path(dd, color=LCOL[k], w=2.6)
        s.circle(x1, y1, 3, fill=LCOL[k], stroke="#111", sw=1)
        s.text(bb.x(c0 + 1), bottom + 16, f"{SW_SIG[k][0]}・{SW_SIG[k][1]}", size=9.5, color=LCOL[k], weight="bold")
    # LED
    if leds:
        pos10 = header10(s, 190, 470, p=22, hl={LED_PIN[i]: LCOL[i] for i in leds})
        order = sorted(leds, reverse=True)
        for j, i in enumerate(order):
            c = 40 + j * 3
            bb_res27(s, bb, c)
            bb_led_v(s, bb, c, LCOL[i], f"LED{i}", small=True)
            s.text(bb.x(c), top + 10, f"LED{i}", size=9, color=LCOL[i], weight="bold")
            x1, y1 = bb.x(c), bb.y("j")
            px, py = pos10[LED_PIN[i]]
            lane = bottom + 30 + j * 8
            off = 60 + j * 6
            dd = f"M{x1},{y1} L{x1},{lane} L{px + off},{lane} L{px + off},{py} L{px},{py}"
            s.path(dd, color="#fff", w=6); s.path(dd, color=LCOL[i], w=2.6)
            s.circle(x1, y1, 3, fill=LCOL[i], stroke="#111", sw=1)
    else:
        s.rect(40, 440, 240, 70, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
        s.text(160, 466, "外付け LED なし", size=13, weight="bold")
        s.text(160, 488, "（内蔵 LED を使う）" if sws else "", size=11.5, color=MUTED)
    # 部品表
    y0 = 600
    s.rect(330, y0 - 18, 1250, 118, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
    parts = []
    def names(pre, xs):
        xs = sorted(xs)
        if len(xs) > 2 and xs == list(range(xs[0], xs[-1] + 1)):
            return f"{pre}{xs[0]}〜{pre}{xs[-1]}"
        return "・".join(f"{pre}{v}" for v in xs)
    if sws:
        parts.append(f"タクト SW {len(sws)} 個（{names('SW', sws)}）＋ 4.7 kΩ（黄・紫・赤・金）{len(sws)} 本")
    if leds:
        parts.append(f"LED {len(leds)} 個（{names('LED', leds)}）＋ 10 kΩ（茶・黒・橙・金）{len(leds)} 本")
    s.text(346, y0, "部品：" + " ／ ".join(parts), size=12.5, anchor="start", weight="bold")
    s.text(346, y0 + 24, "電源：CN5 25 番（+3V3）→ 上の＋レール、26 番（GND）→ 下の −レール。23 番（+5V）・24 番（VBATT）にはつながない", size=12, anchor="start")
    if sws:
        s.text(346, y0 + 46, "SW：上半分の右の列 ＝ 信号側（4.7 kΩ で上の＋レールへ、c 段から CN5 へ）／ 下半分の左の列（j 段）→ 下の −レール", size=12, anchor="start")
    if leds:
        s.text(346, y0 + (68 if sws else 46), "LED：溝をまたいで縦に挿す（A ＝ 上半分・10 kΩ で上の＋レールへ、K ＝ 下半分・j 段から CN10 へ）", size=12, anchor="start")
    if note:
        s.text(346, y0 + 90, note, size=12, anchor="start", color=RED)
    save(s, fname)


def h58_w_sw2():
    wiring_combo("h58_w_sw2.svg", "配線図：asm02_sw01〜04（第10・11章）── SW0・SW2 ＋ 内蔵 LED", sws=(0, 2),
                 note="出力は基板の内蔵 LED（橙 P60・緑 P64）なので、外付け LED は不要")


def h59_w_led4():
    wiring_combo("h59_w_led4.svg", "配線図：asm03_led01・012・013（第12章）── 外付け LED 4 灯（LED4〜7）", leds=(4, 5, 6, 7),
                 note="GND（26 番）は LED には使わないが、後の SW の実習に備えて下の −レールにつないでおいてよい")


def h60_w_led8():
    wiring_combo("h60_w_led8.svg", "配線図：asm03_led02・03・03ex（第12章）── 外付け LED 8 灯（LED0〜7）", leds=tuple(range(8)),
                 note="LED3 だけ P70（CN10 の 1 番）。4 灯の配線に LED0〜3 を 4 組追加する")


def h61_w_sw01():
    wiring_combo("h61_w_sw01.svg", "配線図：asm04_sw01（第13章）── SW0・SW2 ＋ 外付け LED 8 灯", sws=(0, 2), leds=tuple(range(8)),
                 note="SW0 ＝ 右方向、SW2 ＝ 左方向（マスク 05H）")


def h62_w_sw01ex():
    wiring_combo("h62_w_sw01ex.svg", "配線図：asm04_sw01ex（第13章）── SW0・SW1・SW2 ＋ 外付け LED 8 灯", sws=(0, 1, 2), leds=tuple(range(8)),
                 note="SW0 ＝ 右方向、SW2 ＝ 左方向、SW1 ＝ 全消灯。SW1（P51・15 番）を 1 個追加する")


def h63_w_sw8():
    wiring_combo("h63_w_sw8.svg", "配線図：asm04_sw02・03・04（第13章）── SW0〜SW7 ＋ 外付け LED 8 灯", sws=tuple(range(8)), leds=tuple(range(8)),
                 note="SW6・SW7 はポート 6（P66・P67、CN5 の 8・7 番）。P54・P55・P66・P67 はモータ制御との競合を確認")


def h64_w_int01():
    wiring_combo("h64_w_int01.svg", "配線図：asm05_int01（第14章）── SW0（WKP0）＋ 内蔵 LED", sws=(0,),
                 note="SW0 を押した瞬間（立下り）に割込み。表示は内蔵 LED（PDR6）")


ALL = [h01_mcu, h02_io_flow, h03_bus, h04_hw_sw, h05_cycle, h06_cpu_detail, h07_languages, h08_sizes, h09_memtypes,
       h10_regs, h11_ccr, h12_sfr, h13_memmap, h14_endian, h15_mem_vs_reg, h16_build, h17_addressing, h18_reg_change,
       h19_reset, h20_jmp_bra, h21_devflow, h22_steprun,
       h23_io_port, h24_out_spec, h25_led_logic, h26_mmio, h27_pcr_pdr, h28_dec_loop, h29_stack, h30_state_calc, h31_blink_compare,
       h32_pullup, h33_mask05, h34_bld_bst, h35_sw04_flow,
       h36_bb_overview, h37_bb_tactsw, h38_bb_sw_wiring, h39_tester_continuity, h40_tester_resistance, h41_tester_voltage,
       h42_cn5_map, h43_led_wiring, h44_color_code,
       h45_system, h46_schematic, h47_steps, h48_vih_vil, h49_p5_dc,
       h50_led8_wiring, h51_shift, h52_two_ports, h53_sw8_wiring, h54_sw_scan, h55_polling_interrupt, h56_rts_rte, h57_int01_timeline,
       h58_w_sw2, h59_w_led4, h60_w_led8, h61_w_sw01, h62_w_sw01ex, h63_w_sw8, h64_w_int01, h65_wkp_dc]

if __name__ == "__main__":
    for f in ALL:
        f()
    print("ok", len(ALL))
