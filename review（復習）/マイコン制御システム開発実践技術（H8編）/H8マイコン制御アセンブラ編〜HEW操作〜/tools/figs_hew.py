"""H8マイコン制御アセンブラ編〜HEW操作〜：図解 SVG を生成する。
使い方: python3 tools/figs_hew.py [出力フォルダ]（省略時は images/）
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
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" font-family="monospace" text-anchor="{anchor}" '
          f'fill="{color}" font-weight="{weight}" dominant-baseline="middle" xml:space="preserve">{t}</text>')


def arrow(s, x1, y1, x2, y2, color=INK, w=2, both=False, dash=None):
    mk = {INK: "ahK", BLUE: "ahB", RED: "ahR", GREEN: "ahG", ORANGE: "ahO", PURPLE: "ahP"}.get(color, "ahK")
    s.line(x1, y1, x2, y2, color=color, w=w, marker=mk, start_marker=mk if both else None, dash=dash)


def cell(s, x, y, w, h, t, fill="#fff", stroke=INK, size=13, color=INK, weight="normal", mono_=False):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.2)
    if mono_:
        mono(s, x + w / 2, y + h / 2, t, size=size, color=color, weight=weight)
    else:
        s.text(x + w / 2, y + h / 2, t, size=size, color=color, weight=weight)


def chain(s, x, y, items, w, h, gap, fill, stroke, size=12, color=INK):
    """横に並んだ箱を矢印でつなぐ"""
    for i, t in enumerate(items):
        xx = x + i * (w + gap)
        s.box(xx, y, w, h, t if isinstance(t, list) else [t], fill=fill, stroke=stroke, size=size)
        if i < len(items) - 1:
            arrow(s, xx + w + 2, y + h / 2, xx + w + gap - 2, y + h / 2, color=color, w=1.6)


# ---------------------------------------------------------------- 第1章
def hw01_overview():
    s = SVG(1100, 560, "HEW 操作の全体像")
    s.text(550, 26, "HEW 操作の全体像：場面ごとの手順の流れ", size=17, weight="bold")
    rows = [
        ("初回の準備", LBLUE, BLUE, ["ワークスペース・", "ソース作成", "プロジェクト", "ビルド"],
         [["ワークスペース・", "プロジェクト作成"], ["ソース作成・", "保存"], ["プロジェクト", "に追加"], "ビルド"]),
        ("シミュレーション", LGREEN, GREEN, None, ["シミュレータ選択", "ダウンロード", "CPU リセット", "ステップ実行", "レジスタ確認"]),
        ("実機の操作", LORANGE, ORANGE, None, ["機器の接続", ["エミュレータ", "に接続"], "ダウンロード", "CPU リセット", ["実行・停止", "LED・SW 確認"]]),
        ("2 本目以降", LPURPLE, PURPLE, None, ["停止", ["ソース変更・", "切り替え"], "保存・ビルド", "再ダウンロード", "CPU リセット → 実行"]),
        ("外付け回路の変更", LYEL, ORANGE, None, ["停止", "接続解除", "給電停止", ["回路の組み立て・", "配線確認"], "再接続 → DL → 実行"]),
        ("実習終了", LRED, RED, None, ["停止・保存", "接続解除", "給電停止", "ケーブル取り外し", "HEW 終了・片付け"]),
        ("翌日以降の再開", LTEAL, TEAL, None, ["HEW 起動", ["作成済みの", "ワークスペースを開く"], ["必要なソース", "を開く"], ["実習内容に", "応じた操作"]]),
    ]
    for i, (name, fill, stroke, _, items) in enumerate(rows):
        y = 50 + i * 72
        s.rect(20, y, 150, 56, fill=stroke, stroke="none", rx=8)
        s.text(95, y + 28, name, size=13, color="#fff", weight="bold")
        chain(s, 190, y + 4, items, 160, 48, 22, fill, stroke, size=12, color=stroke)
    save(s, "hw01_overview.svg")


# ---------------------------------------------------------------- 第2章
def hw02_wizard():
    s = SVG(1100, 330, "プロジェクト作成ウィザードの流れ")
    s.text(550, 26, "新規ワークスペース作成の流れ（ウィザードなしの Empty Application）", size=17, weight="bold")
    steps = [
        ("起動", ["「ようこそ!」", "新規プロジェクト", "ワークスペースの作成"], LGRAY, MUTED),
        ("種類と名前", ["Empty Application", "ワークスペース名 asm01", "プロジェクト名 asm01"], LBLUE, BLUE),
        ("1/4 CPU", ["CPU シリーズ", "300H"], LBLUE, BLUE),
        ("2/4 オプション", ["グローバル", "オプションは", "デフォルト"], LGRAY, MUTED),
        ("3/4 デバッガ", ["E8a SYSTEM 300H", "＋ 300HN Simulator", "CPU：36064"], LORANGE, ORANGE),
        ("概要", ["内容を確認して", "[OK]"], LGREEN, GREEN),
    ]
    w, gap = 160, 24
    for i, (hd, lines, fill, st) in enumerate(steps):
        x = 20 + i * (w + gap)
        s.text(x + w / 2, 70, hd, size=13, weight="bold", color=st)
        s.box(x, 84, w, 110, lines, fill=fill, stroke=st, size=12)
        if i < len(steps) - 1:
            arrow(s, x + w + 2, 139, x + w + gap - 2, 139, w=1.8)
    s.text(550, 230, "3/4 で [完了] を押すと 4/4（デバッガオプション）は省略される。[次へ] を押した場合は設定を変えずに [次へ] → [完了]", size=13, color=MUTED)
    s.rect(140, 252, 820, 56, fill=LYEL, stroke=ORANGE, sw=1.5, rx=8)
    s.text(550, 270, "この段階でできるのはワークスペースとプロジェクト（入れ物）だけ", size=14, weight="bold")
    s.text(550, 292, "プログラムを書くソースファイル（.asm）は、このあと自分で作ってプロジェクトに追加する", size=13)
    save(s, "hw02_wizard.svg")


def hw03_targets():
    s = SVG(1000, 330, "2 つのターゲット")
    s.text(500, 26, "ターゲットを 2 つ選んでおくと、セッションの切り替えだけで行き先を変えられる", size=16, weight="bold")
    # PC
    s.rect(30, 60, 440, 240, fill=LGRAY, stroke=MUTED, sw=1.5, rx=12)
    s.text(250, 84, "パソコンの中だけで完結", size=14, weight="bold")
    s.box(60, 104, 380, 56, ["H8/300HN Simulator"], fill=LGREEN, stroke=GREEN, size=15, weight="bold")
    s.box(60, 176, 170, 100, ["HEW", "（ソフト）"], fill="#fff", stroke=MUTED, size=13)
    s.box(270, 176, 170, 100, ["仮想の", "マイコン・メモリ"], fill=LGREEN, stroke=GREEN, size=13)
    arrow(s, 232, 226, 268, 226, color=GREEN, w=2, both=True)
    # Real
    s.rect(530, 60, 440, 240, fill=LORANGE, stroke=ORANGE, sw=1.5, rx=12)
    s.text(750, 84, "本物のマイコンで動かす", size=14, weight="bold")
    s.box(560, 104, 380, 56, ["H8 Tiny/Super Low Power E8a SYSTEM 300H"], fill="#fff", stroke=ORANGE, size=13, weight="bold")
    s.box(560, 186, 100, 80, ["HEW"], fill="#fff", stroke=MUTED, size=13)
    s.box(700, 186, 100, 80, ["E8a"], fill="#fff", stroke=ORANGE, size=13, weight="bold")
    s.box(840, 186, 100, 80, ["実機の", "マイコン"], fill="#fff", stroke=ORANGE, size=13)
    arrow(s, 662, 226, 698, 226, color=ORANGE, w=2, both=True)
    arrow(s, 802, 226, 838, 226, color=ORANGE, w=2, both=True)
    s.text(680, 280, "USB", size=11, color=MUTED)
    s.text(820, 280, "14 ピン", size=11, color=MUTED)
    save(s, "hw03_targets.svg")


def hw04_workspace():
    s = SVG(960, 470, "ワークスペース・プロジェクト・ファイルの関係")
    s.text(480, 26, "ワークスペース ⊃ プロジェクト ⊃ ファイル", size=17, weight="bold")
    s.rect(40, 50, 880, 400, fill=LGRAY, stroke=MUTED, sw=2, rx=16)
    s.text(70, 78, "ワークスペース（asm01）… 実習で使う開発環境全体　管理ファイル：.hws", size=14, anchor="start", weight="bold")
    s.rect(80, 100, 800, 330, fill=LBLUE, stroke=BLUE, sw=2, rx=14)
    s.text(110, 126, "プロジェクト（asm01）… ビルドの単位　管理ファイル：.hwp", size=14, anchor="start", weight="bold", color=BLUE)
    s.box(260, 150, 440, 60, ["asm01_file01.asm", "人が入力するプログラム（ソースファイル）"], fill="#fff", stroke=BLUE, size=13)
    arrow(s, 480, 212, 480, 262, w=2.2)
    s.text(500, 238, "ビルド", size=13, anchor="start", weight="bold")
    s.box(330, 264, 300, 46, [".obj（中間ファイル）"], fill="#fff", stroke=MUTED, size=13)
    s.line(480, 310, 480, 334, w=2)
    s.line(290, 334, 670, 334, w=2)
    arrow(s, 290, 334, 290, 356, w=2)
    arrow(s, 670, 334, 670, 356, w=2)
    s.box(160, 358, 260, 54, ["asm01.abs", "デバッグ・実行用（DL する）"], fill=LGREEN, stroke=GREEN, size=13)
    s.box(540, 358, 260, 54, ["asm01.mot", "機械語データ（S レコード）"], fill="#fff", stroke=MUTED, size=13)
    save(s, "hw04_workspace.svg")


def hw05_window():
    s = SVG(980, 520, "HEW の画面構成")
    s.text(490, 26, "HEW の画面構成（模式図）", size=17, weight="bold")
    x0, y0, W = 160, 46, 660
    s.rect(x0, y0, W, 450, fill="#fff", stroke=INK, sw=2, rx=6)
    s.rect(x0, y0, W, 30, fill=BLUE, stroke="none", rx=6)
    s.text(x0 + 14, y0 + 15, "asm01 - High-performance Embedded Workshop", size=12, anchor="start", color="#fff")
    s.rect(x0, y0 + 30, W, 26, fill=LGRAY, stroke="none")
    s.text(x0 + 14, y0 + 43, "ファイル  編集  表示  プロジェクト  ビルド  デバッグ  基本設定  ツール  ウィンドウ  ヘルプ", size=11, anchor="start")
    s.rect(x0, y0 + 56, W, 34, fill="#e5e7eb", stroke="none")
    for k in range(10):
        s.rect(x0 + 12 + k * 26, y0 + 63, 20, 20, fill="#fff", stroke=MUTED, sw=1)
    s.rect(x0 + 420, y0 + 63, 90, 20, fill="#fff", stroke=MUTED, sw=1)
    s.text(x0 + 465, y0 + 73, "Debug", size=11)
    s.rect(x0 + 520, y0 + 63, 130, 20, fill="#fff", stroke=MUTED, sw=1)
    s.text(x0 + 585, y0 + 73, "DefaultSession", size=11)
    s.rect(x0 + 8, y0 + 98, 190, 230, fill=LGRAY, stroke=MUTED, sw=1)
    for i, (ind, t) in enumerate([(0, "▣ asm01"), (1, "▣ asm01"), (2, "▢ Assembly source file"), (3, "・asm01_file01.asm"), (2, "▢ Download modules"), (2, "▢ Dependencies")]):
        s.text(x0 + 16 + ind * 14, y0 + 116 + i * 20, t, size=10.5, anchor="start")
    s.rect(x0 + 206, y0 + 98, 446, 230, fill="#fff", stroke=MUTED, sw=1)
    for i in range(8):
        mono(s, x0 + 226, y0 + 116 + i * 22, str(i + 1), size=11, color=MUTED)
    mono(s, x0 + 250, y0 + 116, "; asm01_file01.asm", size=11, anchor="start", color=GREEN)
    mono(s, x0 + 264, y0 + 160, ".cpu    300hn", size=11, anchor="start", color=RED)
    s.rect(x0 + 8, y0 + 336, W - 16, 86, fill=LGRAY, stroke=MUTED, sw=1)
    mono(s, x0 + 20, y0 + 356, "Build Finished", size=11, anchor="start")
    mono(s, x0 + 20, y0 + 374, "0 Errors, 0 Warnings", size=11, anchor="start")
    s.text(x0 + 20, y0 + 404, "Build │ Debug │ Find in Files 1 │ …", size=10.5, anchor="start", color=MUTED)
    s.rect(x0, y0 + 428, W, 22, fill="#e5e7eb", stroke="none")
    s.text(x0 + 14, y0 + 439, "Ready", size=10.5, anchor="start")
    labels_l = [("タイトルバー", y0 + 15), ("メニューバー", y0 + 43), ("ツールバー", y0 + 73), ("ワークスペース", y0 + 200), ("ウィンドウ", y0 + 218), ("アウトプット", y0 + 370), ("ウィンドウ", y0 + 388), ("ステータスバー", y0 + 439)]
    for t, y in labels_l:
        s.text(x0 - 12, y, t, size=12, anchor="end", weight="bold")
    s.text(x0 + W + 12, y0 + 200, "エディタ", size=12, anchor="start", weight="bold")
    s.text(x0 + W + 12, y0 + 218, "ウィンドウ", size=12, anchor="start", weight="bold")
    s.text(x0 + W + 12, y0 + 64, "構成", size=12, anchor="start", weight="bold", color=BLUE)
    s.text(x0 + W + 12, y0 + 82, "セッション", size=12, anchor="start", weight="bold", color=ORANGE)
    save(s, "hw05_window.svg")


# ---------------------------------------------------------------- 第3章
def hw06_source():
    s = SVG(1060, 620, "asm01_file01.asm の構成")
    s.text(530, 26, "asm01_file01.asm：行ごとの役割", size=17, weight="bold")
    lines = [
        ("1", "; asm01_file01.asm", "c"), ("2", ";", "c"), ("3", "        .cpu     300hn", "p"), ("4", "", ""),
        ("5", "        .section $vect0,data,locate=h'0000", "p"), ("6", "        .data.w  _PowerON_Reset", "p"), ("7", "", ""),
        ("8", "        .section PResetPRG,code,locate=h'0400", "p"), ("9", "", ""),
        ("10", "CCR_Init .equ    b'10000000", "p"), ("11", "_PowerON_Reset:", "l"),
        ("12", "        mov.l    #h'ff80,sp", "i"), ("13", "        ldc.b    #CCR_Init,ccr", "i"), ("14", "        jsr      @_main", "i"), ("15", "", ""),
        ("16", "_loop:", "l"), ("17", "        bra      _loop    ; BRAnch", "i"), ("18", "", ""),
        ("19", "        .section P,code,locate=h'0800", "p"), ("20", "_main:", "l"), ("21", "        rts", "i"), ("22", "", ""), ("23", "        .end", "p")]
    col = {"c": GREEN, "p": PURPLE, "l": ORANGE, "i": BLUE, "": INK}
    s.rect(20, 46, 560, 536, fill="#fff", stroke=MUTED, sw=1.5, rx=6)
    for i, (n, t, k) in enumerate(lines):
        y = 62 + i * 22.8
        mono(s, 46, y, n, size=12, color=MUTED, anchor="end")
        mono(s, 60, y, t, size=12.5, anchor="start", color=col[k])
    notes = [
        (62, 85, "コメント（; から行末まで）", GREEN, "アセンブラは無視する"),
        (108, 108, "CPU の種類を宣言", PURPLE, "300hn ＝ H8/300H ノーマルモード"),
        (153, 176, "ベクタ領域：H'0000 に", PURPLE, "_PowerON_Reset の番地を 2 バイトで置く"),
        (222, 222, "リセット後の処理を H'0400 から", PURPLE, "（コード領域の配置）"),
        (267, 267, "CCR_Init を B'10000000 の別名に", PURPLE, ".EQU は名前を付けるだけ（メモリは使わない）"),
        (290, 358, "スタックポインタと CCR を設定し", BLUE, "_main をサブルーチンとして呼ぶ"),
        (404, 449, "_main から戻ったら", ORANGE, "ここで止まって回り続ける（無限ループ）"),
        (495, 540, "_main は H'0800 から", BLUE, "今は何もせず RTS で戻るだけ"),
        (563, 563, "ソースの終わり", PURPLE, "（プログラムを止める命令ではない）"),
    ]
    for y1, y2, a, c, b in notes:
        s.line(588, y1, 600, y1, color=c, w=2)
        s.line(600, y1, 600, y2, color=c, w=2)
        s.line(588, y2, 600, y2, color=c, w=2)
        ym = (y1 + y2) / 2
        s.text(612, ym - 8, a, size=12.5, anchor="start", color=c, weight="bold")
        s.text(612, ym + 10, b, size=11.5, anchor="start", color=INK)
    leg = [("コメント", GREEN), ("疑似命令", PURPLE), ("ラベル", ORANGE), ("命令", BLUE)]
    for i, (t, c) in enumerate(leg):
        s.rect(612 + i * 108, 596, 14, 14, fill=c, stroke="none", rx=2)
        s.text(632 + i * 108, 603, t, size=12, anchor="start", color=c, weight="bold")
    save(s, "hw06_source.svg")


def hw07_add():
    s = SVG(980, 330, "保存とプロジェクトへの追加の違い")
    s.text(490, 26, "保存しただけではビルドの対象にならない", size=17, weight="bold")
    # left: saved only
    s.rect(30, 56, 430, 250, fill=LRED, stroke=RED, sw=1.5, rx=12)
    s.text(245, 80, "✕ 保存しただけ", size=15, weight="bold", color=RED)
    s.box(60, 100, 170, 180, ["フォルダ", "（ディスク）", "", "asm01_file01.asm", "がある"], fill="#fff", stroke=MUTED, size=12)
    s.box(260, 100, 170, 180, ["プロジェクト", "", "▢ Dependencies", "", "（.asm がない）"], fill="#fff", stroke=RED, size=12)
    s.text(245, 296, "ビルドしても何も作られない", size=12, color=RED)
    # right
    s.rect(520, 56, 430, 250, fill=LGREEN, stroke=GREEN, sw=1.5, rx=12)
    s.text(735, 80, "○ プロジェクトに追加済み", size=15, weight="bold", color=GREEN)
    s.box(550, 100, 170, 180, ["フォルダ", "（ディスク）", "", "asm01_file01.asm", "がある"], fill="#fff", stroke=MUTED, size=12)
    s.box(750, 100, 170, 180, ["プロジェクト", "", "▢ Assembly source file", "・asm01_file01.asm", "▢ Dependencies"], fill="#fff", stroke=GREEN, size=12)
    arrow(s, 722, 190, 748, 190, color=GREEN, w=2)
    s.text(735, 296, "エディタで右クリック →「プロジェクトにファイルの追加」", size=12, color=GREEN)
    save(s, "hw07_add.svg")


def hw08_build_error():
    s = SVG(1000, 390, "ビルドエラーの直し方")
    s.text(500, 26, "ビルド → エラー → 修正 のループ", size=17, weight="bold")
    s.box(40, 60, 170, 56, ["ビルド", "（F7）"], fill=LBLUE, stroke=BLUE, size=14, weight="bold")
    arrow(s, 212, 88, 278, 88, w=2)
    s.path("M380,56 L470,88 L380,120 L290,88 Z", fill=LYEL, color=ORANGE, w=1.8)
    s.text(380, 82, "0 Errors", size=13, weight="bold")
    s.text(380, 100, "か？", size=12)
    arrow(s, 472, 88, 560, 88, color=GREEN, w=2)
    s.text(516, 76, "はい", size=12, color=GREEN)
    s.box(562, 60, 200, 56, ["ダウンロードへ進む"], fill=LGREEN, stroke=GREEN, size=14, weight="bold")
    arrow(s, 380, 122, 380, 170, color=RED, w=2)
    s.text(396, 146, "いいえ", size=12, color=RED, anchor="start")
    steps = ["① 最初のエラーを見る", "② その行と前後を見る", "③ 配布プログラムと照合", "④ 修正して保存"]
    for i, t in enumerate(steps):
        x = 40 + i * 230
        s.box(x, 174, 200, 48, [t], fill=LRED, stroke=RED, size=13)
        if i < 3:
            arrow(s, x + 202, 198, x + 228, 198, color=RED, w=1.8)
    s.path("M932,198 L960,198 L960,240 L20,240 L20,88 L38,88", color=RED, w=1.8, dash="6,4", marker="ahR")
    s.text(940, 254, "⑤ 再ビルド", size=12, color=RED, anchor="end")
    s.rect(40, 272, 920, 100, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
    tips = ["・示される行は「アセンブラが気づいた行」。本当の誤りはその前の行にあることもある",
            "・1 か所の誤りから複数のエラーが連鎖することがある（例：アセンブル失敗 → .obj がない → リンクも失敗）",
            "・ラベルは大文字・小文字を区別する。エラーが残ったまま DL すると、前回の古い .abs が書き込まれることがある"]
    for i, t in enumerate(tips):
        s.text(60, 296 + i * 26, t, size=12.5, anchor="start")
    save(s, "hw08_build_error.svg")


# ---------------------------------------------------------------- 第4章
def hw09_session():
    s = SVG(980, 300, "セッションの切り替え")
    s.text(490, 26, "セッション ＝ どのターゲットとつながるか（右上のドロップダウン）", size=16, weight="bold")
    s.rect(60, 60, 300, 32, fill="#fff", stroke=MUTED, sw=1.5)
    s.text(76, 76, "DefaultSession", size=13, anchor="start")
    s.text(340, 76, "▼", size=12)
    opts = [("DefaultSession", "どこにもつながっていない（初期状態）", LGRAY, MUTED),
            ("SimSessionH8-300HN", "シミュレータ：パソコンの中の仮想マイコン", LGREEN, GREEN),
            ("SessionH8_Tiny_Super_Low_Power_E8_SYSTEM_300H", "E8a エミュレータ経由で実機", LORANGE, ORANGE)]
    for i, (a, b, f, c) in enumerate(opts):
        y = 110 + i * 54
        s.rect(60, y, 440, 40, fill=f, stroke=c, sw=1.5, rx=4)
        mono(s, 72, y + 20, a, size=11.5, anchor="start")
        arrow(s, 506, y + 20, 556, y + 20, color=c, w=1.8)
        s.text(566, y + 20, b, size=13, anchor="start")
    s.text(490, 282, "構成（Debug）はそのまま。切り替え時に保存の確認が出たら「はい」", size=13, color=MUTED)
    save(s, "hw09_session.svg")


def hw10_exec_order():
    s = SVG(1000, 520, "電源投入・リセット後の実行順序")
    s.text(500, 26, "リセット → ベクタ → _PowerON_Reset → _main → RTS → _loop", size=17, weight="bold")
    x, w = 60, 520
    hdr = ["番地", "セクション", "ラベル", "中身"]
    ws = [90, 120, 140, 170]
    xx = x
    for t, ww in zip(hdr, ws):
        cell(s, xx, 50, ww, 30, t, fill=LGRAY, weight="bold")
        xx += ww
    rows = [
        (80, "H'0000", "$vect0", "", "H'0400（番地）", LYEL),
        (150, "H'0400", "PResetPRG", "_PowerON_Reset", "MOV.L #H'FF80,ER7", LBLUE),
        (180, "H'0406", "", "", "LDC.B #H'80,CCR", LBLUE),
        (210, "H'0408", "", "", "JSR @_main", LBLUE),
        (240, "H'040C", "", "_loop", "BRA _loop", LORANGE),
        (330, "H'0800", "P", "_main", "RTS", LGREEN),
    ]
    for y, a, sec, lab, body, f in rows:
        xx = x
        for t, ww, m in zip((a, sec, lab, body), ws, (True, True, True, True)):
            cell(s, xx, y, ww, 30, t, fill=f, size=12, mono_=m)
            xx += ww
    for y in (110, 270, 360):
        s.text(x + 260, y + 18, "⋮", size=16, color=MUTED)
    # arrows on right
    rx = x + sum(ws)
    s.path(f"M{rx+4},95 C{rx+70},95 {rx+70},165 {rx+8},165", color=RED, w=2.2, marker="ahR")
    s.text(rx + 80, 125, "① リセットで H'0000 の値（H'0400）を PC へ", size=12.5, anchor="start", color=RED)
    s.path(f"M{rx+4},225 C{rx+110},225 {rx+110},345 {rx+8},345", color=BLUE, w=2.2, marker="ahB")
    s.text(rx + 118, 270, "② SP（ER7）と CCR を設定して", size=12.5, anchor="start", color=BLUE)
    s.text(rx + 118, 290, "　 JSR で _main へ（戻り番地 H'040C を積む）", size=12.5, anchor="start", color=BLUE)
    s.path(f"M{x-4},345 C{x-50},345 {x-50},255 {x-8},255", color=GREEN, w=2.2, marker="ahG")
    s.text(rx + 118, 370, "③ RTS で戻り番地 H'040C へ戻る", size=12.5, anchor="start", color=GREEN)
    s.path(f"M{rx+4},250 C{rx+40},250 {rx+40},262 {rx+4},262", color=ORANGE, w=2, marker="ahO")
    s.text(rx + 118, 400, "④ _loop の BRA で同じ場所を回り続ける", size=12.5, anchor="start", color=ORANGE)
    s.rect(60, 420, 880, 80, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
    s.text(80, 444, "逆アセンブル表示で確認できる中身（オブジェクトコード）", size=13, anchor="start", weight="bold")
    mono(s, 80, 472, "0400: 7A07 0000FF80   0406: 0780   0408: 5E000800   040C: 40FE   0800: 5470", size=12.5, anchor="start")
    save(s, "hw10_exec_order.svg")


def hw11_step_trace():
    s = SVG(1000, 330, "ステップ実行でのレジスタの変化")
    s.text(500, 26, "ステップイン（F11）1 回ごとの PC・ER7・CCR", size=17, weight="bold")
    hdr = ["", "次に実行する命令（黄色の行）", "PC", "ER7（SP）", "CCR"]
    ws = [150, 330, 110, 150, 140]
    rows = [
        ("CPU リセット直後", "mov.l #h'ff80,sp", "000400", "0000FF7E ※", "10000000"),
        ("1 回目のあと", "ldc.b #CCR_Init,ccr", "000406", "0000FF80", "10000000"),
        ("2 回目のあと", "jsr @_main", "000408", "0000FF80", "10000000"),
        ("3 回目のあと", "rts（_main）", "000800", "0000FF7E", "10000000"),
        ("4 回目のあと", "bra _loop", "00040C", "0000FF80", "10000000"),
    ]
    x0, y0 = 60, 50
    xx = x0
    for t, w in zip(hdr, ws):
        cell(s, xx, y0, w, 32, t, fill=LGRAY, weight="bold", size=12.5)
        xx += w
    for i, r in enumerate(rows):
        xx = x0
        y = y0 + 32 + i * 34
        for j, (t, w) in enumerate(zip(r, ws)):
            f = "#fff"
            if i > 0 and j >= 2 and t != rows[i - 1][j]:
                f = LYEL
            cell(s, xx, y, w, 34, t, fill=f, size=12.5, mono_=(j > 0))
            xx += w
    s.text(60, 276, "黄色 ＝ 直前のステップから変わった値。JSR で SP が 2 減り（戻り番地を積む）、RTS で 2 増える。", size=12.5, anchor="start")
    s.text(60, 300, "※ リセット直後の ER7 は表示上の初期値（環境により異なる）。mov.l を実行して初めて H'FF80 になる。", size=12.5, anchor="start", color=MUTED)
    save(s, "hw11_step_trace.svg")


def hw12_debug_windows():
    s = SVG(1060, 370, "デバッグ用の 3 つのウィンドウ")
    s.text(530, 26, "レジスタ・メモリ・I/O の 3 つの窓", size=17, weight="bold")
    # register
    s.rect(20, 50, 320, 300, fill="#fff", stroke=BLUE, sw=1.5, rx=8)
    s.text(180, 72, "レジスタ（R1 アイコン）", size=14, weight="bold", color=BLUE)
    regs = [("ER0", "00000000"), ("…", ""), ("ER6", "00000000"), ("ER7", "0000FF80"), ("PC", "000406"), ("CCR", "10000000")]
    for i, (a, b) in enumerate(regs):
        mono(s, 60, 104 + i * 30, a, size=13, anchor="start")
        mono(s, 140, 104 + i * 30, b, size=13, anchor="start")
    s.text(180, 300, "ER0〜ER7・PC・CCR", size=12, color=MUTED)
    s.text(180, 322, "値を書き換えて試すこともできる", size=12, color=MUTED)
    # memory
    s.rect(370, 50, 340, 300, fill="#fff", stroke=GREEN, sw=1.5, rx=8)
    s.text(540, 72, "メモリ（表示開始アドレスを指定）", size=14, weight="bold", color=GREEN)
    mono(s, 390, 104, "Address  +0   +2   +4   +6", size=12, anchor="start", color=MUTED)
    mono(s, 390, 130, "0000    0400 0000 0000 0000", size=12, anchor="start")
    mono(s, 390, 156, "0010    0000 0000 0000 0000", size=12, anchor="start")
    s.rect(444, 120, 36, 20, fill="none", stroke=RED, sw=2)
    s.text(540, 196, "2 バイト表示にすると、H'0000 に", size=12)
    s.text(540, 216, "リセットベクタ H'0400 が見える", size=12)
    s.text(540, 300, "自分で確保したデータ領域の確認に使う", size=12, color=MUTED)
    # io
    s.rect(740, 50, 300, 300, fill="#fff", stroke=ORANGE, sw=1.5, rx=8)
    s.text(890, 72, "I/O（IO の表示）", size=14, weight="bold", color=ORANGE)
    io = [("PDR1", "FFD4"), ("PCR1", "FFE4"), ("PUCR1", "FFD0"), ("PMR1", "FFE0"), ("PDR2", "FFD5")]
    for i, (a, b) in enumerate(io):
        mono(s, 770, 104 + i * 28, a, size=12.5, anchor="start")
        mono(s, 880, 104 + i * 28, "H'" + b, size=12.5, anchor="start")
    s.text(890, 260, "I/O ポートなどの内蔵機能の", size=12, color=MUTED)
    s.text(890, 280, "レジスタ（SFR）の値", size=12, color=MUTED)
    s.text(890, 310, "シミュレータでは I/O ファイル", size=12, color=RED)
    s.text(890, 330, "（H836064f.io）の読込みが必要", size=12, color=RED)
    save(s, "hw12_debug_windows.svg")


# ---------------------------------------------------------------- 第5章
def hw13_connection():
    s = SVG(1000, 470, "実機の構成と接続順")
    s.text(500, 26, "実機の構成：①→②→③ の順に下からつなぐ", size=17, weight="bold")
    boxes = [("パソコン", "HEW", LBLUE, BLUE), ("E8a エミュレータ", "", LORANGE, ORANGE),
             ("拡張基板", "VS-WRC004LV", LGREEN, GREEN), ("CPU ボード", "VS-WRC003LV", LGREEN, GREEN)]
    links = ["③ USB ケーブル", "② 14 ピンケーブル", "① 基板の取り付け"]
    for i, (a, b, f, c) in enumerate(boxes):
        y = 50 + i * 102
        s.box(300, y, 400, 64, [a, b] if b else [a], fill=f, stroke=c, size=15, weight="bold")
        if i < 3:
            s.line(500, y + 64, 500, y + 102, w=2.5)
            s.text(520, y + 84, links[i], size=13, anchor="start", weight="bold")
    s.rect(30, 70, 230, 120, fill=LYEL, stroke=ORANGE, sw=1.2, rx=8)
    for i, t in enumerate(["接続前の確認", "・電池スイッチ OFF", "・USB は未接続", "・外付け回路は先に組む"]):
        s.text(46, 94 + i * 26, t, size=12.5, anchor="start", weight="bold" if i == 0 else "normal")
    s.rect(740, 260, 240, 130, fill=LGRAY, stroke=MUTED, sw=1.2, rx=8)
    for i, t in enumerate(["注意", "・通電中に基板・配線を触らない", "・コネクタの向きを確認", "・無理に押し込まない", "・抜くときはコネクタを持つ"]):
        s.text(756, 282 + i * 24, t, size=12, anchor="start", weight="bold" if i == 0 else "normal")
    s.text(500, 456, "USB を挿したら E8a 本体の緑色 LED を確認 → HEW からエミュレータに接続", size=13, color=MUTED)
    save(s, "hw13_connection.svg")


def hw14_power():
    s = SVG(980, 340, "エミュレータからの給電")
    s.text(490, 26, "「エミュレータから電源供給」：給電元は USB → E8a の 1 系統だけ", size=16, weight="bold")
    s.box(60, 70, 200, 60, ["パソコン"], fill=LBLUE, stroke=BLUE, size=15, weight="bold")
    s.box(390, 70, 200, 60, ["E8a"], fill=LORANGE, stroke=ORANGE, size=15, weight="bold")
    s.box(390, 220, 260, 70, ["CPU ボード・拡張基板", "マイコン・LED 等"], fill=LGREEN, stroke=GREEN, size=14)
    s.box(60, 225, 200, 60, ["電池ボックス", "OFF"], fill=LGRAY, stroke=MUTED, size=14)
    arrow(s, 262, 100, 388, 100, color=GREEN, w=2.5)
    s.text(325, 88, "USB 給電", size=12, color=GREEN)
    arrow(s, 490, 132, 490, 218, color=GREEN, w=2.5)
    s.text(500, 176, "3.3 V（最大 300 mA）", size=13, anchor="start", color=GREEN, weight="bold")
    s.line(262, 255, 388, 255, color=MUTED, w=2, dash="6,4")
    s.text(325, 255, "✕", size=26, color=RED, weight="bold")
    s.rect(680, 60, 280, 230, fill=LYEL, stroke=ORANGE, sw=1.2, rx=8)
    for i, t in enumerate(["守ること", "・電源電圧は 3.3 V のまま", "　（自己判断で 5.0 V にしない）", "・電池からの給電を足さない", "・電池が必要なときは", "　接続処理が終わってから", "　スイッチを入れる", "　（先に入れるとブートエラー）"]):
        s.text(696, 84 + i * 26, t, size=12.5, anchor="start", weight="bold" if i == 0 else "normal")
    save(s, "hw14_power.svg")


def hw15_e8a_area():
    s = SVG(980, 500, "E8a が使うメモリ領域")
    s.text(490, 26, "E8a のプログラムが使う領域（自分のプログラムで使わない）", size=16, weight="bold")
    x, w = 120, 260
    segs = [("H'0000", "ベクタ（一部を E8a が使う）", LYEL, 50, ORANGE),
            ("H'0042", "ROM（ユーザプログラム）", LBLUE, 120, BLUE),
            ("H'7000", "E8a 用プログラム", LRED, 60, RED),
            ("", "（中略）", "#fff", 30, MUTED),
            ("H'F700", "I/O レジスタ", LGRAY, 26, MUTED),
            ("H'F780", "E8a 用ワーク（内蔵 RAM）", LRED, 50, RED),
            ("H'FB80", "ユーザ RAM（スタックもここ）", LGREEN, 60, GREEN),
            ("H'FF80", "I/O レジスタ", LGRAY, 26, MUTED)]
    y = 50
    for a, t, f, h, c in segs:
        s.rect(x, y, w, h, fill=f, stroke=c, sw=1.5)
        s.text(x + w / 2, y + h / 2, t, size=12.5, color=INK)
        if a:
            mono(s, x - 10, y + 2, a, size=12, anchor="end")
        y += h
    mono(s, x - 10, y, "H'FFFF", size=12, anchor="end")
    s.text(x + w + 10, y - 13, "（図は比率どおりではない）", size=11, anchor="start", color=MUTED)
    s.rect(470, 70, 480, 200, fill=LRED, stroke=RED, sw=1.2, rx=8)
    rows = [("E8a 用プログラムの占有領域", ""), ("フラッシュメモリ", "H'7000〜H'7FFF"), ("内蔵 RAM", "H'F780〜H'FB7F"),
            ("ベクタ等", "H'0002〜H'0007"), ("", "H'000E〜H'000F"), ("", "H'0018〜H'0019")]
    for i, (a, b) in enumerate(rows):
        s.text(490, 96 + i * 30, a, size=13, anchor="start", weight="bold" if i == 0 else "normal")
        mono(s, 700, 96 + i * 30, b, size=13, anchor="start")
    s.rect(470, 290, 480, 110, fill=LGREEN, stroke=GREEN, sw=1.2, rx=8)
    for i, t in enumerate(["今回のプログラムは安全", "・ベクタは H'0000〜H'0001（リセット）だけ", "・コードは H'0400〜 と H'0800〜", "・スタックは H'FF80 から下（ユーザ RAM 内）"]):
        s.text(490, 314 + i * 26, t, size=12.5, anchor="start", weight="bold" if i == 0 else "normal")
    save(s, "hw15_e8a_area.svg")


def hw16_stop_levels():
    s = SVG(1000, 420, "停止・接続解除・給電停止の違い")
    s.text(500, 26, "「止める」には段階がある", size=17, weight="bold")
    lv = [("停止", "プログラムの実行を止める", "マイコンの電源は入ったまま。LED は点いたままのことも", LBLUE, BLUE),
          ("接続解除", "HEW と E8a のデバッグ接続を終える", "接続状態アイコンをクリック", LPURPLE, PURPLE),
          ("給電停止", "機器への電源を止める", "E8a の USB を抜く（電池も OFF）。ここで初めて配線を触れる", LORANGE, ORANGE),
          ("14 ピン取り外し", "E8a と基板を切り離す", "拡張基板の取り外しや片付けのときだけ", LRED, RED)]
    for i, (a, b, c, f, st) in enumerate(lv):
        y = 54 + i * 82
        x = 40 + i * 40
        s.rect(x, y, 920 - i * 40, 68, fill=f, stroke=st, sw=1.5, rx=8)
        s.text(x + 18, y + 24, f"{i+1}. {a}", size=15, anchor="start", weight="bold", color=st)
        s.text(x + 18, y + 50, b, size=13, anchor="start")
        s.text(x + 330, y + 50, c, size=12.5, anchor="start", color=MUTED)
    s.text(500, 398, "停止をクリックしても電源は切れない。LED が消えていても電源が切れているとは限らない", size=13, color=RED, weight="bold")
    save(s, "hw16_stop_levels.svg")


# ---------------------------------------------------------------- 第6章
def hw17_change_flow():
    s = SVG(1060, 300, "実習途中で外付け回路を変更する手順")
    s.text(530, 26, "外付け回路の変更：止める → 切る → 変える → 戻す", size=17, weight="bold")
    a = [["停止"], ["ソース保存"], ["接続解除"], ["USB を抜く", "（他の給電も停止）"], ["給電停止を確認"], ["回路の追加・", "変更・取り外し"]]
    b = [["配線を確認"], ["10 秒ほど待って", "USB を再接続"], ["HEW から", "再接続"], ["必要なら", "ソース変更・ビルド"], ["DL・", "CPU リセット"], ["実行"]]
    chain(s, 20, 60, a, 150, 60, 22, LORANGE, ORANGE, size=12.5, color=ORANGE)
    chain(s, 20, 180, b, 150, 60, 22, LGREEN, GREEN, size=12.5, color=GREEN)
    s.path("M935,122 L935,150 L95,150 L95,178", color=INK, w=1.8, marker="ahK")
    s.text(530, 274, "外付け回路だけの変更なら、14 ピンケーブルや拡張基板は外さない。HEW も終了しない", size=13, color=MUTED)
    save(s, "hw17_change_flow.svg")


def hw18_breakpoint():
    s = SVG(980, 330, "ブレークポイント")
    s.text(490, 26, "ブレークポイント：指定した命令の手前で自動的に止める", size=17, weight="bold")
    code = [("T1:", "dec.l  #1,ER0", False), ("", "nop", False), ("", "bne    T1", False), ("", "pop.l  ER0", True), ("", "rts", False)]
    s.rect(60, 54, 460, 200, fill="#fff", stroke=MUTED, sw=1.5, rx=6)
    s.rect(60, 54, 40, 200, fill=LGRAY, stroke="none")
    for i, (l, c, bp) in enumerate(code):
        y = 80 + i * 36
        if bp:
            s.rect(100, y - 16, 420, 32, fill=LYEL, stroke="none")
            s.circle(80, y, 9, fill=RED, stroke="none")
            s.text(530, y, "◀ ここで停止（まだ実行していない）", size=12.5, anchor="start", color=RED, weight="bold")
        mono(s, 112, y, l, size=13, anchor="start")
        mono(s, 170, y, c, size=13, anchor="start")
    s.path("M520,98 C600,98 600,160 520,160", color=BLUE, w=2, marker="ahB")
    s.text(606, 128, "15 万回などの繰り返しは", size=12.5, anchor="start", color=BLUE)
    s.text(606, 148, "F11 で 1 回ずつ進めなくてよい", size=12.5, anchor="start", color=BLUE)
    s.text(490, 280, "設定：行の左の欄をダブルクリック（● が付く）→ [実行] → 止まったらレジスタを確認 → F11 で 1 命令ずつ", size=12.5)
    s.text(490, 304, "コメント・ラベルだけの行・疑似命令には置けないことがある。終わったら同じ欄をもう一度ダブルクリックして外す", size=12.5, color=MUTED)
    save(s, "hw18_breakpoint.svg")


# ---------------------------------------------------------------- 第7章
def hw19_cn1():
    s = SVG(1060, 560, "CPU ボードの I/O 端子")
    s.text(530, 26, "CPU ボードのコネクタと端子の割り当て（新たに描き起こした配置図）", size=16, weight="bold")
    left = ["GND", "VBATT", "NMI", "P34", "P36", "P50", "P52", "P54", "P63", "P66", "P85", "P87", "PB5"]
    right = ["+3V3", "+5V", "RES", "P35", "P37", "P51", "P53", "P55", "P65", "P67", "P86", "PB4", "PB6"]
    x0, y0, rh = 300, 70, 32
    s.text(x0 + 60, y0 - 16, "26 ピンコネクタ（CN1）", size=14, weight="bold")
    s.rect(x0, y0, 120, 13 * rh + 10, fill=LGRAY, stroke=INK, sw=2, rx=4)
    for i in range(13):
        y = y0 + 5 + i * rh + rh / 2
        ln, rn = 26 - 2 * i, 25 - 2 * i
        s.rect(x0 + 18, y - 6, 22, 12, fill=RED, stroke="none", rx=2)
        s.rect(x0 + 80, y - 6, 22, 12, fill=RED, stroke="none", rx=2)
        mono(s, x0 - 8, y, str(ln), size=12, anchor="end", color=MUTED)
        mono(s, x0 + 128, y, str(rn), size=12, anchor="start", color=MUTED)
        cl = BLUE if left[i].startswith("P") else (RED if left[i] in ("GND", "VBATT") else INK)
        cr = BLUE if right[i].startswith("P") else (RED if right[i].startswith("+") else INK)
        s.line(x0 - 36, y, x0 - 110, y, color=MUTED, w=1)
        s.text(x0 - 116, y, left[i], size=13, anchor="end", color=cl, weight="bold")
        s.line(x0 + 156, y, x0 + 230, y, color=MUTED, w=1)
        s.text(x0 + 236, y, right[i], size=13, anchor="start", color=cr, weight="bold")
    s.text(x0 + 60, y0 + 13 * rh + 34, "P85・P86・P87 は 33 kΩ で +3V3 へプルアップ", size=12, color=MUTED)
    # CN2
    cx, cy = 720, 110
    s.text(cx + 130, cy - 64, "10 ピンコネクタ（CN2）", size=14, weight="bold")
    s.rect(cx, cy, 260, 80, fill=LGRAY, stroke=INK, sw=2, rx=4)
    top = [("9", "—"), ("7", "P11"), ("5", "P14"), ("3", "P16"), ("1", "P20")]
    bot = [("10", "—"), ("8", "P10"), ("6", "P12"), ("4", "P15"), ("2", "P17")]
    for i in range(5):
        x = cx + 30 + i * 50
        s.rect(x - 6, cy + 14, 12, 20, fill=RED, stroke="none", rx=2)
        s.rect(x - 6, cy + 46, 12, 20, fill=RED, stroke="none", rx=2)
        s.text(x, cy - 34, top[i][1], size=12.5, color=BLUE, weight="bold")
        mono(s, x, cy - 12, top[i][0], size=12, color=MUTED)
        mono(s, x, cy + 94, bot[i][0], size=12, color=MUTED)
        s.text(x, cy + 116, bot[i][1], size=12.5, color=BLUE, weight="bold")
    s.text(cx + 130, cy + 150, "上段：奇数ピン／下段：偶数ピン", size=12, color=MUTED)
    s.text(cx + 130, cy + 172, "9・10 番は未接続", size=12, color=MUTED)
    s.rect(cx - 20, cy + 290, 300, 110, fill=LYEL, stroke=ORANGE, sw=1.2, rx=8)
    for i, t in enumerate(["色の意味", "青：I/O ポート（P□□）", "赤：電源・GND", "黒：制御（NMI・RES）"]):
        s.text(cx - 4, cy + 314 + i * 24, t, size=12.5, anchor="start", weight="bold" if i == 0 else "normal")
    save(s, "hw19_cn1.svg")


def hw20_srec():
    s = SVG(1060, 520, "mot ファイル（S レコード）の読み方")
    s.text(530, 26, "asm01.mot を分解する（S レコード形式）", size=17, weight="bold")
    recs = [("S0", "0E", "0000", "61736D30312020206D6F74", "9F", "ヘッダ：ファイル名 \"asm01   mot\""),
            ("S1", "05", "0000", "0400", "F6", "H'0000 にリセットベクタ H'0400"),
            ("S1", "11", "0400", "7A070000FF8007805E00080040FE", "BF", "H'0400〜：_PowerON_Reset と _loop"),
            ("S1", "05", "0800", "5470", "2E", "H'0800：_main の RTS"),
            ("S9", "03", "0000", "", "FC", "終了レコード（開始番地 H'0000）")]
    cols = [(GREEN, LGREEN), (MUTED, LGRAY), (ORANGE, LYEL), (BLUE, LBLUE), (RED, LRED)]
    cw = 9.2
    for i, r in enumerate(recs):
        y = 66 + i * 50
        x = 40
        for j in range(5):
            t = r[j]
            if not t:
                continue
            w = len(t) * cw + 10
            s.rect(x, y - 15, w, 30, fill=cols[j][1], stroke=cols[j][0], sw=1.2, rx=3)
            mono(s, x + w / 2, y, t, size=14, color=INK)
            x += w + 2
        s.text(1020, y, r[5], size=12.5, anchor="end", color=INK)
    leg = [("種類", "S0 ヘッダ／S1 データ（16 ビット番地）／S9 終了"), ("長さ", "この後ろのバイト数（番地＋データ＋チェックサム）"),
           ("番地", "データを書き込む先頭番地"), ("データ", "機械語（ビッグエンディアンの並びそのまま）"),
           ("チェックサム", "長さ〜データの全バイトの和の下位 8 ビットを反転（1 の補数）")]
    for i, (a, b) in enumerate(leg):
        y = 330 + i * 32
        s.rect(40, y - 12, 24, 24, fill=cols[i][1], stroke=cols[i][0], sw=1.2, rx=3)
        s.text(76, y, a, size=13, anchor="start", weight="bold")
        s.text(180, y, b, size=13, anchor="start")
    s.text(40, 496, "例：2 行目　05＋00＋00＋04＋00 ＝ H'09　→　反転して H'F6", size=13, anchor="start", color=RED)
    save(s, "hw20_srec.svg")


def hw21_led_sw():
    s = SVG(1000, 400, "外付け LED と SW の負論理")
    s.text(500, 26, "外付け LED・SW はどちらも「L がオン」（負論理）", size=17, weight="bold")
    # LED
    s.rect(20, 50, 470, 330, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(255, 74, "LED：出力端子を L にすると点灯", size=14, weight="bold", color=ORANGE)
    s.text(110, 110, "+3V3", size=13, weight="bold", color=RED)
    s.line(110, 120, 110, 140, w=2)
    s.resistor(110, 170, vertical=True, length=60)
    s.text(130, 170, "電流制限抵抗", size=12, anchor="start")
    s.line(110, 200, 110, 220, w=2)
    s.poly([(92, 220), (128, 220), (110, 250)], fill=LYEL, close=True, w=2)
    s.line(92, 250, 128, 250, w=2.5)
    s.text(150, 228, "アノード", size=11, anchor="start", color=MUTED)
    s.text(150, 252, "カソード", size=11, anchor="start", color=MUTED)
    arrow(s, 132, 232, 152, 214, color=ORANGE, w=1.5)
    s.line(110, 250, 110, 300, w=2)
    s.rect(80, 300, 60, 40, fill="#fff", stroke=BLUE, sw=2)
    s.text(110, 320, "P1x", size=12, color=BLUE, weight="bold")
    s.text(110, 360, "出力端子", size=11, color=MUTED)
    rows = [("端子", "電流", "LED"), ("L（0）", "流れる", "点灯"), ("H（1）", "流れない", "消灯")]
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            cell(s, 250 + j * 76, 140 + i * 34, 76, 34, t, fill=LGRAY if i == 0 else ("#fff" if i == 2 else LYEL), size=12.5, weight="bold" if i == 0 else "normal")
    # SW
    s.rect(510, 50, 470, 330, fill=LGRAY, stroke=MUTED, sw=1, rx=10)
    s.text(745, 74, "SW：押すと入力端子が L になる", size=14, weight="bold", color=GREEN)
    s.text(600, 110, "+3V3", size=13, weight="bold", color=RED)
    s.line(600, 120, 600, 140, w=2)
    s.resistor(600, 170, vertical=True, length=60)
    s.text(620, 170, "プルアップ抵抗", size=12, anchor="start")
    s.line(600, 200, 600, 240, w=2)
    s.dot(600, 240)
    s.line(600, 240, 540, 240, w=2)
    s.rect(500, 225, 40, 30, fill="#fff", stroke=BLUE, sw=2)
    s.text(520, 240, "P5x", size=11, color=BLUE, weight="bold")
    s.line(600, 240, 600, 262, w=2)
    s.line(600, 262, 620, 292, w=2)
    s.line(600, 296, 600, 316, w=2)
    s.text(630, 280, "SW", size=12, anchor="start")
    s.gnd(600, 316)
    rows = [("SW", "端子", "読む値"), ("押していない", "H", "1"), ("押している", "L", "0")]
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            cell(s, 690 + j * 92, 210 + i * 34, 92, 34, t, fill=LGRAY if i == 0 else ("#fff" if i == 1 else LYEL), size=12.5, weight="bold" if i == 0 else "normal")
    save(s, "hw21_led_sw.svg")


def hw22_scene_table():
    s = SVG(1000, 440, "作業内容ごとに必要な操作")
    s.text(500, 26, "作業内容と必要な操作（○ ＝ 必要）", size=17, weight="bold")
    hdr = ["作業内容", "停止", "接続解除", "給電停止", "14 ピン取り外し"]
    ws = [300, 130, 130, 130, 170]
    rows = [("同じプログラムの再実行", "○", "—", "—", "—"), ("プログラムの修正", "○", "—", "—", "—"), ("別のプログラムへ変更", "○", "—", "—", "—"),
            ("LED・SW・抵抗の追加・変更", "○", "○", "○", "—"), ("ジャンプワイヤの変更", "○", "○", "○", "—"),
            ("拡張基板の取り外し", "○", "○", "○", "○"), ("実習終了・機材の片付け", "○", "○", "○", "○")]
    x0, y0 = 70, 50
    xx = x0
    for t, w in zip(hdr, ws):
        cell(s, xx, y0, w, 36, t, fill=LGRAY, weight="bold", size=13)
        xx += w
    for i, r in enumerate(rows):
        xx = x0
        y = y0 + 36 + i * 40
        band = LBLUE if i < 3 else (LORANGE if i < 5 else LRED)
        for j, (t, w) in enumerate(zip(r, ws)):
            cell(s, xx, y, w, 40, t, fill=band if j == 0 else "#fff", size=13, color=(GREEN if t == "○" else (MUTED if t == "—" else INK)), weight="bold" if t == "○" else "normal")
            xx += w
    s.text(500, 400, "ソフトだけの変更は「停止」だけ。ハードに触るなら必ず「給電停止」まで", size=13.5, weight="bold", color=RED)
    save(s, "hw22_scene_table.svg")


# ---------------------------------------------------------------- 第3章 詳解
def hw23_memory_image():
    s = SVG(1060, 430, "asm01 のメモリの中身（機械語）")
    s.text(530, 26, "ビルド・ダウンロード後のメモリの中身（1 マス ＝ 1 バイト）", size=17, weight="bold")
    def row(y, start, items, title):
        s.text(40, y - 14, title, size=13, anchor="start", weight="bold")
        x = 120
        addr = start
        for txt, nbytes, fill, stroke in items:
            mono(s, x - 2, y + 44, f"{addr:04X}", size=11, anchor="start", color=MUTED)
            for k in range(nbytes):
                cell(s, x + k * 44, y, 44, 30, txt[k], fill=fill, stroke=stroke, size=13, mono_=True)
            x += nbytes * 44 + 10
            addr += nbytes
        return x
    row(56, 0x0000, [(["04", "00"], 2, LYEL, ORANGE)], "H'0000〜　$vect0（データ）")
    s.text(232, 72, "← リセットベクタ ＝ H'0400（番地のデータ）", size=12.5, anchor="start", color=ORANGE)
    items = [(["7A", "07", "00", "00", "FF", "80"], 6, LBLUE, BLUE), (["07", "80"], 2, LGREEN, GREEN),
             (["5E", "00", "08", "00"], 4, LPURPLE, PURPLE), (["40", "FE"], 2, LORANGE, ORANGE)]
    row(156, 0x0400, items, "H'0400〜　PResetPRG（コード）")
    labels = [(120, 6, "MOV.L #H'FF80,ER7", BLUE), (120 + 6 * 44 + 10, 2, "LDC.B #H'80,CCR", GREEN),
              (120 + 8 * 44 + 20, 4, "JSR @_main", PURPLE), (120 + 12 * 44 + 30, 2, "BRA _loop", ORANGE)]
    for x, n, t, c in labels:
        s.text(x + n * 44 / 2, 228, t, size=12, color=c, weight="bold")
    row(286, 0x0800, [(["54", "70"], 2, LBLUE, BLUE)], "H'0800〜　P（コード）")
    s.text(232, 302, "← RTS（_main）", size=12.5, anchor="start", color=BLUE)
    s.rect(40, 350, 980, 64, fill=LGRAY, stroke=MUTED, sw=1, rx=8)
    s.text(60, 370, "命令の長さはまちまち（2・4・6 バイト）。次の命令の番地 ＝ 今の番地 ＋ 今の命令のバイト数", size=13, anchor="start")
    s.text(60, 394, "0400 ＋ 6 ＝ 0406、0406 ＋ 2 ＝ 0408、0408 ＋ 4 ＝ 040C、040C ＋ 2 ＝ 040E", size=13, anchor="start", color=MUTED)
    save(s, "hw23_memory_image.svg")


def hw24_jsr_rts():
    s = SVG(1060, 420, "JSR と RTS でのスタック")
    s.text(530, 26, "JSR で戻り番地を積み、RTS で取り出して戻る", size=17, weight="bold")
    cols = [("JSR 実行前", "0408", "FF80", None), ("JSR 実行後（_main の中）", "0800", "FF7E", ("04", "0C")),
            ("RTS 実行後", "040C", "FF80", ("04", "0C"))]
    for i, (t, pc, sp, data) in enumerate(cols):
        x = 40 + i * 340
        s.text(x + 140, 64, t, size=14, weight="bold")
        mono(s, x + 140, 90, f"PC ＝ H'{pc}　SP ＝ H'{sp}", size=13, color=RED, weight="bold")
        for k, a in enumerate(["FF7C", "FF7D", "FF7E", "FF7F", "FF80"]):
            y = 112 + k * 42
            mono(s, x + 60, y + 19, "H'" + a, size=12, anchor="end", color=MUTED)
            if a in ("FF7E", "FF7F") and data:
                v = data[0] if a == "FF7E" else data[1]
                f = LPURPLE if i == 1 else "#f3f4f6"
                cell(s, x + 70, y, 120, 38, "H'" + v, fill=f, size=13, color=INK if i == 1 else MUTED)
            elif a == "FF80":
                cell(s, x + 70, y, 120, 38, "（I/O 領域）", fill=LGRAY, size=10.5, mono_=False)
            else:
                cell(s, x + 70, y, 120, 38, "", fill="#fff")
            if a == sp:
                s.rect(x + 200, y + 5, 70, 28, fill=LRED, stroke=RED, sw=1.5, rx=4)
                s.text(x + 235, y + 19, "◀ SP", size=12.5, color=RED, weight="bold")
    arrow(s, 330, 240, 372, 240, color=PURPLE, w=2.2)
    s.text(351, 226, "JSR", size=12, color=PURPLE, weight="bold")
    arrow(s, 670, 240, 712, 240, color=BLUE, w=2.2)
    s.text(691, 226, "RTS", size=12, color=BLUE, weight="bold")
    s.text(530, 352, "JSR：① SP を 2 減らす → ② 戻り番地 H'040C を FF7E・FF7F に書く → ③ PC ＝ H'0800", size=13)
    s.text(530, 376, "RTS：① FF7E・FF7F から H'040C を読む → ② SP を 2 増やす → ③ PC ＝ H'040C", size=13)
    s.text(530, 400, "RTS のあともメモリの 04 0C は残っているが、SP より上なので「空き」として扱われる（灰色）", size=12, color=MUTED)
    save(s, "hw24_jsr_rts.svg")


ALL = [hw01_overview, hw02_wizard, hw03_targets, hw04_workspace, hw05_window, hw06_source, hw07_add,
       hw08_build_error, hw09_session, hw10_exec_order, hw11_step_trace, hw12_debug_windows,
       hw13_connection, hw14_power, hw15_e8a_area, hw16_stop_levels, hw17_change_flow, hw18_breakpoint,
       hw19_cn1, hw20_srec, hw21_led_sw, hw22_scene_table, hw23_memory_image, hw24_jsr_rts]

if __name__ == "__main__":
    for f in ALL:
        f()
    print(f"{len(ALL)} figures -> {os.path.abspath(OUT)}")
