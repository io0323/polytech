"""組込ソフトウェア・マイコン 概要：図解 SVG を生成する。
使い方: python3 tools/figs_eb.py [出力フォルダ]（省略時は images/）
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
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-family="monospace" text-anchor="{anchor}" '
          f'fill="{color}" font-weight="{weight}" dominant-baseline="middle">{t}</text>')


def arrow(s, x1, y1, x2, y2, color=INK, w=2, both=False, dash=None):
    mk = {INK: "ahK", BLUE: "ahB", RED: "ahR", GREEN: "ahG", ORANGE: "ahO", PURPLE: "ahP"}.get(color, "ahK")
    s.line(x1, y1, x2, y2, color=color, w=w, marker=mk, start_marker=mk if both else None, dash=dash)


def pulse(s, x, y, n=4, w=10, h=14, color=PURPLE):
    pts = []
    for k in range(n):
        pts += [(x, y), (x, y - h), (x + w, y - h), (x + w, y), (x + 2 * w, y)]
        x += 2 * w
    s.poly(pts, color=color, w=1.8)


# ---------------------------------------------------------------- 第1章
def eb01_pc_vs_mcu():
    s = SVG(980, 470, "パソコンと組込みシステムの構成の違い")
    s.text(490, 26, "パソコンと組込みシステム：つながる相手と接続方法が違う", size=17, weight="bold")
    # PC
    s.text(200, 62, "パソコン", size=15, weight="bold", color=BLUE)
    s.box(130, 200, 140, 70, "パソコン", fill=LBLUE, stroke=BLUE, size=16, weight="bold")
    devs = [(72, 100, "ディスプレイ", "HDMI など"), (200, 100, "LAN", ""), (328, 100, "USB 機器", ""),
            (72, 360, "プリンタ", ""), (200, 360, "キーボード・マウス", "USB"), (328, 360, "SSD・光学ドライブ", "SATA")]
    for x, y, n, i in devs:
        s.box(x - 62, y - 22, 124, 44, [n] + ([i] if i else []), fill="#fff", stroke=MUTED, size=12)
        arrow(s, x, y + 24 if y < 200 else y - 24, 200 + (x - 200) * 0.3, 198 if y < 200 else 272, color=BLUE, w=1.8, both=True)
    s.text(200, 430, "決まった規格のインタフェース＋デバイスドライバ", size=12, color=MUTED)
    s.text(200, 450, "相手はおもに「人」", size=12, color=MUTED)
    s.line(430, 55, 430, 455, color="#e5e7eb", w=2)
    # MCU
    s.text(710, 62, "組込みシステム（マイコン）", size=15, weight="bold", color=GREEN)
    s.box(650, 200, 120, 70, "マイコン", fill=LGREEN, stroke=GREEN, size=16, weight="bold")
    ins = [("温度センサ", "電圧（アナログ）"), ("照度センサ", "電圧（アナログ）"), ("リードスイッチ", "High／Low"),
           ("人感センサ", "High／Low"), ("湿度センサ", "1-Wire"), ("気圧センサ", "I²C")]
    for k, (n, how) in enumerate(ins):
        y = 95 + k * 52
        s.box(450, y - 18, 100, 36, n, fill=LYEL, stroke=ORANGE, size=11)
        arrow(s, 552, y, 648, 215 + k * 8, color=ORANGE, w=1.6)
        s.text(600, y + (8 if k < 3 else -8) - (k - 2.5) * 3 - 10, how, size=9, color=ORANGE)
    outs = [("モーター", "PWM"), ("LED", "High／Low"), ("ブザー", "High／Low"), ("液晶表示器", "パラレル")]
    for k, (n, how) in enumerate(outs):
        y = 140 + k * 60
        s.box(860, y - 18, 100, 36, n, fill=LORANGE, stroke=RED, size=12)
        arrow(s, 772, 225 + k * 8, 858, y, color=RED, w=1.6)
        s.text(815, y - 14 + (0 if k < 2 else 10), how, size=9, color=RED)
    for k, n in enumerate(("LAN", "USB", "RS-232C")):
        x = 650 + k * 60
        s.box(x - 26, 100, 52, 30, n, fill="#fff", stroke=MUTED, size=10)
        arrow(s, x, 132, x + 10, 198, color=MUTED, w=1.5, both=True)
    s.text(710, 430, "センサ・モーターなど「もの」と、さまざまな方式でつながる", size=12, color=MUTED)
    s.text(710, 450, "→ 電子回路・機械の知識も必要", size=12, color=MUTED)
    save(s, "eb01_pc_vs_mcu.svg")


def eb02_requirements():
    s = SVG(900, 330, "組込みソフトウェアに求められること")
    s.text(450, 26, "組込みソフトウェアに求められる 4 つのこと", size=17, weight="bold")
    items = [("外界への対応", ["路面・気温・傾きなど", "自然の変化に合わせる"], LGREEN, GREEN),
             ("リアルタイム性", ["決められた時間内に", "確実に処理する"], LBLUE, BLUE),
             ("組込み拘束", ["必要最小限の", "メモリ・CPU で動かす"], LYEL, ORANGE),
             ("高い信頼性", ["長時間止まらない", "壊れても危険にしない"], LRED, RED)]
    for k, (t, d, f, c) in enumerate(items):
        x = 30 + k * 215
        s.rect(x, 60, 195, 200, fill=f, stroke=c, rx=12)
        s.text(x + 97, 95, t, size=17, weight="bold", color=c)
        for j, l in enumerate(d):
            s.text(x + 97, 150 + j * 26, l, size=13)
    s.text(450, 295, "相手が「人」ではなく「もの・自然」なので、ソフトウェアの中だけでは完結しない", size=13, color=MUTED)
    save(s, "eb02_requirements.svg")


# ---------------------------------------------------------------- 第2章
def eb03_cross():
    s = SVG(960, 330, "クロス開発環境の例")
    s.text(480, 26, "クロス開発環境：パソコンで作り、マイコンボードで動かす", size=17, weight="bold")
    s.rect(40, 80, 220, 150, fill=LBLUE, stroke=BLUE, rx=10)
    s.text(150, 100, "開発マシン（パソコン）", size=13, weight="bold", color=BLUE)
    for j, t in enumerate(["統合開発環境（IDE）", "エディタ・コンパイラ", "リンカ・デバッガ"]):
        s.box(60, 118 + j * 34, 180, 28, t, fill="#fff", stroke=BLUE, size=12)
    s.text(150, 250, "① プログラムを作る", size=13, weight="bold")
    s.box(390, 140, 140, 50, ["JTAG", "デバッガ"], fill=LYEL, stroke=ORANGE, size=13, weight="bold")
    s.line(262, 165, 388, 165, w=3); s.text(325, 150, "USB", size=12, color=MUTED)
    s.line(532, 165, 660, 165, w=3); s.text(595, 150, "JTAG", size=12, color=MUTED)
    arrow(s, 280, 95, 640, 95, color=GREEN, w=3); s.text(460, 80, "② プログラムを転送（書き込み）", size=13, color=GREEN, weight="bold")
    arrow(s, 640, 235, 280, 235, color=PURPLE, w=3); s.text(460, 255, "デバッグ（実行を止める・変数を見る）", size=13, color=PURPLE, weight="bold")
    s.rect(662, 70, 260, 190, fill=LGREEN, stroke=GREEN, rx=10)
    s.text(792, 90, "ターゲット（マイコンボード）", size=13, weight="bold", color=GREEN)
    s.box(690, 115, 90, 70, ["マイコン"], fill="#fff", stroke=INK, size=13, weight="bold")
    s.box(800, 115, 100, 70, ["フラッシュ", "メモリ"], fill="#fff", stroke=INK, size=12)
    s.box(690, 200, 210, 40, "センサ・LED などの回路", fill="#fff", stroke=MUTED, size=12)
    s.text(792, 290, "③ プログラムを実行", size=13, weight="bold")
    save(s, "eb03_cross.svg")


def eb04_flows():
    s = SVG(980, 300, "開発方式ごとの作業の流れ")
    s.text(490, 26, "開発方式ごとの作業の流れ（1 回の修正で行うこと）", size=17, weight="bold")
    rows = [("セルフ開発", ["プログラム修正", "コンパイル", "動作準備", "動作確認"], LBLUE, BLUE),
            ("クロス開発", ["プログラム修正", "コンパイル", "転送準備", "転送", "ターゲットの動作準備", "ターゲットで動作確認"], LORANGE, ORANGE),
            ("エミュレータ", ["プログラム修正", "コンパイル", "エミュレータの動作準備", "エミュレータで動作確認"], LGREEN, GREEN)]
    for r, (name, steps, f, c) in enumerate(rows):
        y = 70 + r * 75
        s.text(20, y + 22, name, size=14, anchor="start", weight="bold", color=c)
        x = 130
        for k, t in enumerate(steps):
            w = 30 + 13 * len(t)
            s.box(x, y, w, 44, t, fill=f, stroke=c, size=12)
            if k < len(steps) - 1:
                arrow(s, x + w + 2, y + 22, x + w + 20, y + 22, color=c)
            x += w + 22
    s.text(490, 285, "クロス開発は転送のぶん手間が多い。エミュレータを使うと開発マシンだけで試せる（最後は実機で確認）", size=12, color=MUTED)
    save(s, "eb04_flows.svg")


def hbar(s, x0, y0, data, scale, color, fill, maxw=None):
    for k, (n, v) in enumerate(data):
        y = y0 + k * 28
        s.text(x0 - 8, y + 10, n, size=12, anchor="end")
        s.rect(x0, y, v * scale, 20, fill=fill, stroke=color, sw=1.2)
        s.text(x0 + v * scale + 6, y + 10, f"{v}%", size=12, anchor="start", weight="bold", color=color)


def eb05_os_chart():
    data = [("ITRON 仕様", 29.7), ("使用していない", 26.9), ("Linux", 20.9), ("Windows（CE 以外）", 18.7),
            ("その他", 14.8), ("Windows CE", 7.7), ("自社独自", 6.0), ("POSIX／UNIX（Linux 以外）", 3.3),
            ("DOS 系", 1.6), ("T-Engine 仕様", 1.1), ("その他の TRON 仕様", 1.1)]
    s = SVG(820, 420, "組込みシステムで使われる OS")
    s.text(410, 26, "組込みシステムのターゲット OS（2012 年の調査より）", size=17, weight="bold")
    hbar(s, 260, 55, data, 15, BLUE, LBLUE)
    s.text(410, 375, "TRON 系（ITRON など）が最も多く、約 4 分の 1 は OS を使っていない", size=13, color=MUTED)
    s.text(410, 398, "出典：経済産業省「2012 年版 組込みソフトウェア産業実態調査」（複数回答のため合計は 100% を超える）", size=11, color=MUTED)
    save(s, "eb05_os_chart.svg")


def eb06_lang_chart():
    s = SVG(960, 360, "組込み系とエンタプライズ系の開発言語")
    s.text(480, 26, "人手でプログラムを書くときに使う言語の割合", size=17, weight="bold")
    emb = [("C", 57.4), ("C++／C#", 24.3), ("Java", 7.4), ("その他", 6.5), ("アセンブリ言語", 3.6), ("Ruby", 0.5), ("COBOL", 0.4)]
    ent = [("Java", 35.2), ("その他", 25.3), ("C++／C#", 16.0), ("COBOL", 14.3), ("C", 6.5), ("アセンブリ言語", 2.4), ("Ruby", 0.4)]
    s.text(240, 62, "組込み系", size=15, weight="bold", color=GREEN)
    hbar(s, 130, 80, emb, 5, GREEN, LGREEN)
    s.text(720, 62, "エンタプライズ系（業務ソフトウェア）", size=15, weight="bold", color=BLUE)
    hbar(s, 610, 80, ent, 5, BLUE, LBLUE)
    s.text(480, 305, "組込み系では C 言語が半分以上。業務系では Java が最も多い", size=13, color=MUTED)
    s.text(480, 330, "出典：情報処理推進機構「ソフトウェア産業の実態把握に関する調査」（平成 22 年度）", size=11, color=MUTED)
    save(s, "eb06_lang_chart.svg")


# ---------------------------------------------------------------- 第3章
def eb07_bus():
    s = SVG(900, 380, "CPU と 3 種類のバス")
    s.text(450, 26, "CPU と周辺回路は 3 種類のバスでつながる", size=17, weight="bold")
    s.box(40, 60, 100, 170, "CPU", fill=LPURPLE, stroke=PURPLE, size=18, weight="bold")
    buses = [(80, "アドレスバス（どこと？）", ORANGE, False), (130, "コントロールバス（読む？書く？いつ？）", RED, False),
             (180, "データバス（データそのもの）", BLUE, True)]
    for y, t, c, both in buses:
        arrow(s, 142, y, 860, y, color=c, w=5, both=both)
        s.text(600, y - 14, t, size=13, color=c, weight="bold")
    xs = [(260, "メモリ"), (450, "入力ポート"), (640, "出力ポート")]
    for x, n in xs:
        s.box(x - 60, 250, 120, 44, n, fill=LGRAY, stroke=INK, size=14, weight="bold")
        arrow(s, x - 30, 82, x - 30, 248, color=ORANGE)
        arrow(s, x, 132, x, 248, color=RED)
        arrow(s, x + 30, 182, x + 30, 248, color=BLUE, both=True)
    s.box(390, 320, 120, 40, "入力装置", fill=LGREEN, stroke=GREEN, size=13)
    arrow(s, 450, 318, 450, 296, color=GREEN)
    s.box(580, 320, 120, 40, "出力装置", fill=LORANGE, stroke=ORANGE, size=13)
    arrow(s, 640, 296, 640, 318, color=ORANGE)
    save(s, "eb07_bus.svg")


def eb08_iomap():
    s = SVG(860, 380, "I/O マップド I/O とメモリマップド I/O")
    s.text(430, 26, "アドレス空間の分け方", size=17, weight="bold")
    s.text(220, 62, "I/O マップド I/O", size=15, weight="bold", color=BLUE)
    s.rect(80, 80, 120, 240, fill=LBLUE, stroke=BLUE); s.text(140, 200, "メモリ空間", size=14, weight="bold")
    s.rect(240, 80, 120, 110, fill=LORANGE, stroke=ORANGE); s.text(300, 135, "I/O 空間", size=14, weight="bold")
    s.text(220, 345, "メモリと I/O を別々のアドレスで管理（専用の入出力命令を使う）", size=12, color=MUTED)
    s.text(640, 62, "メモリマップド I/O", size=15, weight="bold", color=GREEN)
    s.rect(580, 80, 120, 240, fill=LBLUE, stroke=GREEN)
    s.rect(580, 80, 120, 70, fill=LORANGE, stroke=ORANGE)
    s.text(640, 105, "I/O", size=13, weight="bold"); s.text(640, 128, "（レジスタ）", size=11)
    s.text(640, 235, "メモリ", size=14, weight="bold")
    s.text(720, 115, "← 特定の番地に", size=12, anchor="start", color=ORANGE); s.text(720, 135, "　I/O を割り当てる", size=12, anchor="start", color=ORANGE)
    s.text(640, 345, "I/O をメモリの一部として扱う（ほとんどのマイコン）", size=12, color=MUTED)
    for x in (70, 570):
        s.text(x, 84, "0 番地", size=11, anchor="end", color=MUTED); s.text(x, 316, "最後", size=11, anchor="end", color=MUTED)
    save(s, "eb08_iomap.svg")


def eb09_cpu():
    s = SVG(860, 340, "CPU の内部構成")
    s.text(430, 26, "CPU の中身：命令解読部・レジスタ群・演算器・バス制御部", size=17, weight="bold")
    s.box(30, 90, 150, 200, ["外部", "（メモリ、", "I/O ポート等）"], fill=LGRAY, stroke=MUTED, size=13)
    s.rect(240, 60, 580, 260, fill=LPURPLE, stroke=PURPLE, rx=12, dash="6 4"); s.text(530, 78, "CPU", size=14, weight="bold", color=PURPLE)
    s.box(280, 100, 140, 50, "命令解読部", fill="#fff", stroke=PURPLE, size=14, weight="bold")
    s.box(500, 100, 140, 50, "レジスタ群", fill="#fff", stroke=PURPLE, size=14, weight="bold")
    s.poly([(510, 200), (630, 200), (600, 250), (540, 250)], close=True, fill=LYEL, color=ORANGE, w=2)
    s.text(570, 222, "演算器（ALU）", size=13, weight="bold")
    s.box(280, 240, 140, 50, "バス制御部", fill="#fff", stroke=PURPLE, size=14, weight="bold")
    arrow(s, 182, 125, 278, 125, color=BLUE, w=2.5); s.text(230, 112, "命令", size=11, color=BLUE)
    arrow(s, 422, 125, 498, 125, color=PURPLE, w=2.5)
    arrow(s, 570, 152, 570, 198, color=ORANGE, w=2.5)
    s.poly([(600, 250), (600, 275), (700, 275), (700, 125), (642, 125)], color=ORANGE, w=2.5, marker="ahO")
    arrow(s, 540, 152, 182, 190, color=BLUE, w=2.5, both=True); s.text(330, 200, "データ", size=11, color=BLUE)
    arrow(s, 182, 265, 278, 265, color=INK, w=2.5, both=True)
    s.text(760, 200, "結果を", size=11, color=ORANGE); s.text(760, 216, "レジスタへ", size=11, color=ORANGE)
    save(s, "eb09_cpu.svg")


def eb10_cycle():
    s = SVG(820, 360, "命令実行のサイクル")
    s.text(410, 26, "命令実行のサイクル（各状態はクロックに同期して進む）", size=17, weight="bold")
    st = [(250, 110, "命令取り込み", "（フェッチ）", BLUE), (530, 110, "命令解読", "（デコード）", PURPLE),
          (620, 230, "データ取り込み・演算", "（エグゼキュート）", ORANGE), (250, 280, "データ保存", "（ターミネーション）", GREEN)]
    for x, y, a, b, c in st:
        s.rect(x - 100, y - 32, 200, 64, fill="#fff", stroke=c, sw=2.5, rx=32)
        s.text(x, y - 9, a, size=14, weight="bold", color=c); s.text(x, y + 12, b, size=12, color=MUTED)
    arrow(s, 352, 110, 428, 110, w=2.5)
    s.path("M630,110 Q700,120 690,195", w=2.5, marker="ahK")
    s.path("M560,262 Q450,300 352,290", w=2.5, marker="ahK")
    arrow(s, 210, 246, 210, 145, w=2.5)
    s.text(80, 70, "リセット", size=13, weight="bold", color=RED)
    s.path("M100,80 Q120,110 148,108", color=RED, w=2.5, marker="ahR")
    s.text(410, 340, "F → D → E → T をくり返す。分岐命令などでは次に読む命令の場所が変わる", size=12, color=MUTED)
    save(s, "eb10_cycle.svg")


def eb11_pipeline():
    s = SVG(960, 400, "パイプライン処理")
    s.text(480, 26, "パイプライン：4 つの段を時間差で重ねて動かす", size=17, weight="bold")
    cw, ch = 36, 30
    cols = {"F": LBLUE, "D": LPURPLE, "E": LORANGE, "T": LGREEN}
    s.text(30, 70, "パイプラインなし（1 命令 4 クロック）", size=14, anchor="start", weight="bold")
    for k in range(16):
        c = "FDET"[k % 4]
        s.rect(60 + k * cw, 85, cw, ch, fill=cols[c], stroke=INK, sw=1)
        s.text(60 + k * cw + cw / 2, 100, c, size=13, weight="bold")
    s.text(60 + 16 * cw + 12, 100, "→ 16 クロックで 4 命令", size=13, anchor="start", color=RED, weight="bold")
    s.text(30, 155, "パイプラインあり（1 クロックずつずらして重ねる）", size=14, anchor="start", weight="bold")
    for r in range(4):
        for k in range(16):
            c = "FDET"[k % 4]
            x = 60 + (k + r) * cw; y = 170 + r * ch
            s.rect(x, y, cw, ch, fill=cols[c], stroke=INK, sw=1)
            s.text(x + cw / 2, y + 15, c, size=13, weight="bold")
    s.text(60 + 20 * cw + 10, 215, "→ 1 クロックごとに", size=13, anchor="start", color=GREEN, weight="bold")
    s.text(60 + 20 * cw + 10, 235, "　1 命令が完了", size=13, anchor="start", color=GREEN, weight="bold")
    s.rect(60 + 3 * cw, 165, cw, 4 * ch + 10, stroke=RED, sw=2.5, dash="5 4")
    s.text(60 + 3.5 * cw, 310, "同じ時刻に F・D・E・T が全部動いている", size=12, color=RED)
    s.text(480, 345, "F：フェッチ　D：デコード　E：エグゼキュート　T：ターミネーション", size=13)
    s.text(480, 372, "分岐やジャンプで先読みが外れると、読んだ命令を捨ててやり直す（パイプラインの乱れ）", size=12, color=MUTED)
    save(s, "eb11_pipeline.svg")


# ---------------------------------------------------------------- 第4章
def eb12_mcu():
    s = SVG(900, 400, "マイコン（マイクロコントローラ）の中身")
    s.text(450, 26, "マイクロコントローラ：1 つのチップにコンピュータ一式", size=17, weight="bold")
    s.rect(180, 60, 540, 290, fill="#f8fafc", stroke=INK, sw=3, rx=14)
    s.text(450, 78, "1 個の IC（ワンチップマイコン）", size=13, color=MUTED, weight="bold")
    s.box(210, 100, 130, 70, ["CPU"], fill=LPURPLE, stroke=PURPLE, size=16, weight="bold")
    s.box(360, 100, 160, 70, ["フラッシュメモリ", "（プログラム）"], fill=LBLUE, stroke=BLUE, size=13)
    s.box(540, 100, 150, 70, ["RAM", "（データ）"], fill=LBLUE, stroke=BLUE, size=13)
    s.rect(210, 185, 480, 8, fill=MUTED, stroke=MUTED); s.text(450, 205, "内部バス", size=11, color=MUTED)
    per = ["入出力ポート", "タイマ", "A/D 変換", "シリアル通信", "PWM", "EEPROM"]
    for k, p in enumerate(per):
        x = 210 + (k % 3) * 165; y = 225 + (k // 3) * 60
        s.box(x, y, 150, 46, p, fill=LGREEN, stroke=GREEN, size=13, weight="bold")
    for y, t in ((140, "電源"), (250, "クロック（発振子）")):
        arrow(s, 60, y, 178, y); s.text(60, y - 14, t, size=12, anchor="start")
    for y, t in ((250, "LED・モーター"), (310, "センサ・スイッチ")):
        arrow(s, 722, y, 860, y, color=GREEN, both=True); s.text(860, y - 14, t, size=12, anchor="end", color=GREEN)
    s.text(450, 380, "CPU・メモリ・周辺回路を 1 つにまとめたもの（SoC）→ 小型・安価・低消費電力", size=13, color=MUTED)
    save(s, "eb12_mcu.svg")


def eb13_harvard():
    s = SVG(900, 330, "ノイマン型とハーバード型")
    s.text(450, 26, "メモリのつなぎ方：ノイマン型とハーバード型", size=17, weight="bold")
    s.text(220, 62, "ノイマン型（パソコンの CPU など）", size=15, weight="bold", color=BLUE)
    s.box(60, 130, 100, 70, "CPU", fill=LPURPLE, stroke=PURPLE, size=16, weight="bold")
    s.box(280, 110, 140, 110, ["メモリ", "（命令＋データ）"], fill=LBLUE, stroke=BLUE, size=13)
    arrow(s, 162, 165, 278, 165, color=BLUE, w=4, both=True); s.text(220, 150, "バス 1 本", size=12, color=BLUE)
    s.text(220, 260, "命令とデータを同じバスで順番に運ぶ", size=12, color=MUTED)
    s.text(680, 62, "ハーバード型（PIC など）", size=15, weight="bold", color=GREEN)
    s.box(500, 130, 100, 70, "CPU", fill=LPURPLE, stroke=PURPLE, size=16, weight="bold")
    s.box(720, 80, 150, 70, ["プログラムメモリ", "（14 ビット幅）"], fill=LBLUE, stroke=BLUE, size=13)
    s.box(720, 180, 150, 70, ["データメモリ", "（8 ビット幅）"], fill=LGREEN, stroke=GREEN, size=13)
    arrow(s, 718, 115, 602, 150, color=BLUE, w=4); s.text(660, 112, "命令", size=12, color=BLUE)
    arrow(s, 602, 180, 718, 215, color=GREEN, w=4, both=True); s.text(660, 222, "データ", size=12, color=GREEN)
    s.text(680, 280, "命令とデータを別のバスで同時に運べる → 速い", size=12, color=MUTED)
    s.text(680, 300, "命令幅とデータ幅を別々に決められる", size=12, color=MUTED)
    save(s, "eb13_harvard.svg")


def eb14_pic():
    s = SVG(960, 545, "PIC16F88 のおおまかな構成")
    s.text(480, 26, "PIC16F88 のおおまかな構成（ブロック図を簡略化）", size=17, weight="bold")
    s.box(40, 70, 150, 90, ["フラッシュ", "プログラムメモリ", "4K × 14 ビット"], fill=LBLUE, stroke=BLUE, size=12)
    s.box(225, 70, 200, 40, "プログラムカウンタ（13 ビット）", fill="#fff", stroke=INK, size=11)
    s.box(230, 125, 160, 40, "スタック（8 レベル）", fill="#fff", stroke=INK, size=12)
    arrow(s, 310, 112, 310, 123, both=True)
    arrow(s, 228, 90, 192, 100)
    s.box(40, 200, 150, 40, "命令レジスタ", fill="#fff", stroke=INK, size=12)
    arrow(s, 115, 162, 115, 198); s.text(130, 180, "14", size=11, anchor="start", color=MUTED)
    s.box(40, 290, 150, 60, ["命令デコード", "＆制御"], fill=LPURPLE, stroke=PURPLE, size=12, weight="bold")
    arrow(s, 115, 242, 115, 288)
    s.box(40, 380, 150, 46, ["タイミング生成", "（OSC1・OSC2）"], fill="#fff", stroke=INK, size=11)
    s.box(450, 70, 150, 80, ["RAM", "ファイルレジスタ", "368 × 8 ビット"], fill=LGREEN, stroke=GREEN, size=12)
    s.box(450, 175, 150, 34, "FSR・STATUS レジスタ", fill="#fff", stroke=INK, size=11)
    s.poly([(440, 260), (610, 260), (575, 310), (475, 310)], close=True, fill=LYEL, color=ORANGE, w=2)
    s.text(525, 282, "ALU（演算器）", size=13, weight="bold")
    s.box(475, 330, 100, 34, "W レジスタ", fill="#fff", stroke=ORANGE, size=12, weight="bold")
    arrow(s, 525, 312, 525, 328, color=ORANGE)
    s.rect(650, 55, 12, 440, fill=LBLUE, stroke=BLUE); s.text(656, 48, "データバス（8 ビット）", size=11, color=BLUE)
    for y in (110, 192, 280, 347):
        s.line(602 if y < 300 else 577, y, 648, y, color=BLUE, w=2)
    s.box(720, 70, 210, 150, ["PORTA（RA0〜RA7）", "AN0〜AN6 など", "", "PORTB（RB0〜RB7）", "SDA・SCL・TX・RX など"], fill=LORANGE, stroke=ORANGE, size=12)
    arrow(s, 664, 140, 718, 140, color=BLUE, both=True)
    per = ["Timer0", "Timer1", "Timer2", "CCP1（PWM）", "AUSART（シリアル）", "SSP（I²C・SPI）", "A/D 変換", "コンパレータ", "データ EEPROM 256 バイト"]
    for k, p in enumerate(per):
        x = 700 + (k % 2) * 125; y = 250 + (k // 2) * 46
        w = 115 if k < 8 else 240
        s.box(x, y, w, 36, p, fill=LGRAY, stroke=MUTED, size=11)
    arrow(s, 664, 330, 698, 330, color=BLUE, both=True)
    s.box(230, 380, 200, 110, ["リセット・監視回路", "パワーアップタイマ", "ウォッチドッグタイマ", "ブラウンアウトリセット"], fill=LRED, stroke=RED, size=11)
    s.text(480, 528, "命令（14 ビット）とデータ（8 ビット）が別のメモリ・別のバス ＝ ハーバード型", size=12, color=MUTED)
    save(s, "eb14_pic.svg")


if __name__ == "__main__":
    for f in (eb01_pc_vs_mcu, eb02_requirements, eb03_cross, eb04_flows, eb05_os_chart, eb06_lang_chart,
              eb07_bus, eb08_iomap, eb09_cpu, eb10_cycle, eb11_pipeline, eb12_mcu, eb13_harvard, eb14_pic):
        f()
