"""1週間でC言語の基礎が学べる：図（SVG）を生成する。 python3 tools/figs_c.py"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
INK, MUTED, BLUE, LBLUE, GREEN, LGREEN, RED, LRED, ORANGE, LORANGE, LGRAY = (
    "#1f2937", "#6b7280", "#2563eb", "#dbeafe", "#16a34a", "#dcfce7", "#dc2626", "#fee2e2", "#ea580c", "#ffedd5", "#f3f4f6")
FONT = "'Noto Sans CJK JP','Hiragino Sans','Yu Gothic',sans-serif"
MONO = "'DejaVu Sans Mono','Consolas',monospace"


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class SVG:
    def __init__(self, w, h, title):
        self.w, self.h, self.p = w, h, []
        self.p.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">')
        self.p.append(f'<title>{esc(title)}</title><rect width="{w}" height="{h}" fill="#fff"/>')
        self.p.append('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>')

    def rect(self, x, y, w, h, fill="#fff", stroke=INK, sw=1.5, rx=6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, t, size=14, anchor="middle", color=INK, weight="normal", mono=False):
        f = f' font-family="{MONO}"' if mono else ""
        self.p.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" dominant-baseline="middle"{f}>{esc(t)}</text>')

    def line(self, x1, y1, x2, y2, color=INK, w=1.5, arrow=False, dash=None):
        a = ' marker-end="url(#ar)"' if arrow else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"{a}{d}/>')

    def path(self, d, color=INK, w=1.5, arrow=True, fill="none"):
        a = ' marker-end="url(#ar)"' if arrow else ""
        self.p.append(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="{fill}"{a}/>')

    def save(self, name):
        self.p.append("</svg>")
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write("\n".join(self.p))


def cells(s, x, y, vals, w=40, h=36, fills=None, label=None, idx=True, mono=True):
    for i, v in enumerate(vals):
        f = fills[i] if fills else "#fff"
        s.rect(x + i * w, y, w, h, fill=f, rx=0, sw=1.2)
        s.text(x + i * w + w / 2, y + h / 2, v, size=14, mono=mono)
        if idx:
            s.text(x + i * w + w / 2, y + h + 13, str(i), size=11, color=MUTED)
    if label:
        s.text(x - 12, y + h / 2, label, size=15, anchor="end", weight="bold", mono=True)


def c01_compile():
    s = SVG(960, 360, "コンパイラとインタプリタの違い")
    s.text(480, 26, "コンパイラ：先に全部を変換してから実行 ／ インタプリタ：1 行ずつ変換しながら実行", size=16, weight="bold")
    y = 80
    s.text(40, y + 30, "コンパイラ", size=16, anchor="start", weight="bold", color=BLUE)
    s.rect(160, y, 170, 60, fill=LGRAY); s.text(245, y + 22, "ソースコード", size=14); s.text(245, y + 42, "main.c（全部）", size=12, color=MUTED)
    s.rect(380, y, 170, 60, fill=LBLUE, stroke=BLUE); s.text(465, y + 22, "コンパイル", size=14, weight="bold"); s.text(465, y + 42, "まとめてマシン語へ", size=12)
    s.rect(600, y, 150, 60, fill=LGRAY); s.text(675, y + 22, "実行ファイル", size=14); s.text(675, y + 42, "マシン語", size=12, color=MUTED)
    s.rect(800, y, 120, 60, fill=LGREEN, stroke=GREEN); s.text(860, y + 30, "実行", size=15, weight="bold")
    for a, b in ((330, 380), (550, 600), (750, 800)):
        s.line(a + 2, y + 30, b - 2, y + 30, arrow=True)
    s.text(540, y + 90, "変換は 1 回だけ。実行が速い（C 言語はこちら）", size=13, color=BLUE)
    y = 220
    s.text(40, y + 30, "インタプリタ", size=16, anchor="start", weight="bold", color=ORANGE)
    s.rect(160, y, 170, 60, fill=LGRAY); s.text(245, y + 22, "ソースコード", size=14); s.text(245, y + 42, "1 行目・2 行目・…", size=12, color=MUTED)
    for k in range(3):
        x = 380 + k * 185
        s.rect(x, y, 160, 60, fill=LORANGE, stroke=ORANGE); s.text(x + 80, y + 22, f"{k + 1} 行目を変換", size=13, weight="bold"); s.text(x + 80, y + 42, "→ すぐ実行", size=12)
        s.line(x - 23 if k else 332, y + 30, x - 2, y + 30, arrow=True)
    s.text(540, y + 90, "実行のたびに変換するので遅いが、書いてすぐ試せる（Python・JavaScript など）", size=13, color=ORANGE)
    s.save("c01_compile_interpret.svg")


def c03_swap():
    s = SVG(960, 300, "tmp を使った 2 つの変数の入れ替え")
    s.text(480, 26, "a ＞ b のとき、tmp を使って a と b を入れ替える（a ＝ 5、b ＝ 2 の例）", size=16, weight="bold")
    steps = [("はじめ", ("5", "2", "?")), ("tmp = a;", ("5", "2", "5")), ("a = b;", ("2", "2", "5")), ("b = tmp;", ("2", "5", "5"))]
    for k, (t, (a, b, tmp)) in enumerate(steps):
        x = 40 + k * 230
        s.text(x + 95, 72, t, size=15, weight="bold", mono=True, color=BLUE if k else INK)
        for j, (n, v) in enumerate((("a", a), ("b", b), ("tmp", tmp))):
            yy = 100 + j * 52
            hl = (k == 1 and n == "tmp") or (k == 2 and n == "a") or (k == 3 and n == "b")
            s.text(x + 40, yy + 20, n, size=15, anchor="end", mono=True)
            s.rect(x + 52, yy, 90, 40, fill=LORANGE if hl else "#fff", stroke=ORANGE if hl else INK)
            s.text(x + 97, yy + 20, v, size=17, mono=True, weight="bold")
        if k < 3:
            s.line(x + 160, 170, x + 215, 170, arrow=True, color=MUTED)
    s.text(480, 275, "いきなり a = b; とすると、a の元の値（5）が消えてしまう。先に tmp へ避難させるのがポイント", size=14, color=RED)
    s.save("c03_swap.svg")


def c03_checker():
    s = SVG(960, 330, "(i + j) % 2 で □ と ■ を切り替える")
    s.text(480, 26, "外側 i（行）× 内側 j（列）の 2 重ループ。(i + j) が偶数なら □、奇数なら ■", size=16, weight="bold")
    x0, y0, w = 100, 70, 46
    for j in range(8):
        s.text(x0 + j * w + w / 2, y0 - 12, f"j={j}", size=12, color=BLUE, mono=True)
    for i in range(5):
        s.text(x0 - 14, y0 + i * w + w / 2, f"i={i}", size=12, anchor="end", color=ORANGE, mono=True)
        for j in range(8):
            black = (i + j) % 2
            s.rect(x0 + j * w, y0 + i * w, w, w, fill=INK if black else "#fff", rx=0, sw=1)
            s.text(x0 + j * w + w / 2, y0 + i * w + w / 2, str(i + j), size=13, color="#fff" if black else MUTED, mono=True)
    tx = 510
    rows = [("マスの数字", "i + j の値"), ("偶数（% 2 ＝ 0）", "□ を表示"), ("奇数（% 2 ＝ 1）", "■ を表示"),
            ("内側の j ループが終わるたび", "printf(\"\\n\") で改行"), ("行の先頭の記号", "i が偶数なら □、奇数なら ■")]
    for k, (a, b) in enumerate(rows):
        s.text(tx, 90 + k * 42, a, size=14, anchor="start", weight="bold")
        s.text(tx + 215, 90 + k * 42, "→ " + b, size=14, anchor="start")
    s.save("c03_checker.svg")


def c04_split():
    s = SVG(960, 380, "ファイル分割：triangle.h・triangle.c・main.c")
    s.text(480, 26, "宣言はヘッダファイル、定義は .c ファイル。使う側は #include \"triangle.h\" で宣言だけを取り込む", size=15, weight="bold")
    s.rect(360, 60, 240, 110, fill=LORANGE, stroke=ORANGE)
    s.text(480, 82, "triangle.h（宣言だけ）", size=14, weight="bold")
    for k, t in enumerate(("#ifndef _TRIANGLE_H_", "#define _TRIANGLE_H_", "void showStars(int);", "void showTriangle(int);")):
        s.text(380, 106 + k * 16, t, size=12, anchor="start", mono=True)
    s.rect(60, 220, 300, 110, fill=LBLUE, stroke=BLUE)
    s.text(210, 242, "triangle.c（定義）", size=14, weight="bold")
    for k, t in enumerate(('#include "triangle.h"', "void showStars(int n) {…}", "void showTriangle(int n) {…}")):
        s.text(80, 268 + k * 20, t, size=12, anchor="start", mono=True)
    s.rect(600, 220, 300, 110, fill=LGREEN, stroke=GREEN)
    s.text(750, 242, "main.c（呼び出す側）", size=14, weight="bold")
    for k, t in enumerate(('#include "triangle.h"', "int main(…) {", "    showTriangle(num); }")):
        s.text(620, 268 + k * 20, t, size=12, anchor="start", mono=True)
    s.path("M 400 172 L 250 218", color=ORANGE)
    s.path("M 560 172 L 710 218", color=ORANGE)
    s.text(480, 205, "#include で取り込む", size=13, color=ORANGE)
    s.text(480, 355, "ビルド：gcc main.c triangle.c（2 つの .c を一緒にコンパイルしてリンク）", size=14, mono=False)
    s.save("c04_file_split.svg")


def c05_copy():
    s = SVG(960, 360, "ポインタで 1 文字ずつコピーする")
    s.text(480, 26, "cp1 が読む位置、cp2 が書く位置。1 文字コピーするたびに両方を ++ で 1 つ進める", size=16, weight="bold")
    x = 150
    cells(s, x, 70, list("ABC") + ["\\0"], label="s1", fills=["#fff"] * 3 + [LGRAY])
    cells(s, x + 320, 70, list("DEF") + ["\\0"], label="s2", fills=["#fff"] * 3 + [LGRAY])
    fills = [LBLUE] * 3 + [LGREEN] * 3 + [LORANGE]
    cells(s, x, 230, list("ABCDEF") + ["\\0"], label="s", fills=fills)
    s.path(f"M {x + 20} 108 C {x + 20} 160, {x + 20} 180, {x + 20} 228", color=BLUE)
    s.path(f"M {x + 340} 108 C {x + 300} 170, {x + 160} 180, {x + 140} 228", color=GREEN)
    s.text(x + 470, 160, "① cp1 = s1; cp2 = s;  → A・B・C をコピー", size=13, anchor="start", color=BLUE)
    s.text(x + 470, 184, "② cp1 = s2;（cp2 はそのまま）→ D・E・F を続けて", size=13, anchor="start", color=GREEN)
    s.text(x + 470, 208, "③ 最後に *cp2 = '\\0';", size=13, anchor="start", color=ORANGE)
    s.text(480, 320, "while (*cp1 != '\\0') の条件で止まるので、'\\0' 自体はコピーされない → ③ で自分で付ける", size=14, color=RED)
    s.save("c05_pointer_copy.svg")


def c06_argv():
    s = SVG(960, 330, "コマンドライン引数 argc と argv")
    s.text(480, 26, "./a.out 1 2 3 4 5 と実行したとき：argc ＝ 6、argv[0] はプログラム名", size=16, weight="bold")
    s.text(120, 90, "argv", size=16, anchor="end", weight="bold", mono=True)
    names = ["./a.out", "\"1\"", "\"2\"", "\"3\"", "\"4\"", "\"5\""]
    for i, n in enumerate(names):
        x = 140 + i * 120
        s.rect(x, 70, 100, 40, fill=LGRAY if i == 0 else LBLUE, stroke=MUTED if i == 0 else BLUE, rx=0)
        s.text(x + 50, 90, f"argv[{i}]", size=13, mono=True)
        s.line(x + 50, 112, x + 50, 168, arrow=True, color=MUTED if i == 0 else BLUE)
        s.rect(x + 5, 170, 90, 36, fill="#fff", stroke=MUTED if i == 0 else BLUE)
        s.text(x + 50, 188, n, size=14, mono=True)
        if i:
            s.text(x + 50, 228, f"atoi → {i}", size=12, color=GREEN)
    s.text(480, 270, "argv[1]〜argv[argc − 1] は「文字列」。atoi で整数に変換してから足す", size=14)
    s.text(480, 296, "for (i = 1; i < argc; i++) と 1 から始めるのは、argv[0] がプログラム名だから", size=14, color=RED)
    s.save("c06_argv.svg")


def c06_malloc():
    s = SVG(960, 300, "malloc で確保したメモリを配列として使う")
    s.text(480, 26, "a は「確保した領域の先頭」を指すポインタ。a[i] と書けば配列と同じように使える", size=16, weight="bold")
    s.rect(60, 90, 140, 60, fill=LORANGE, stroke=ORANGE)
    s.text(130, 112, "int* a", size=15, mono=True, weight="bold")
    s.text(130, 134, "（先頭の番地）", size=12)
    s.line(202, 120, 268, 120, arrow=True, color=ORANGE, w=2)
    cells(s, 270, 102, [str(i + 1) for i in range(10)], w=56, fills=[LGREEN] * 10)
    s.text(270 + 280, 82, "malloc(sizeof(int) * 10)：int 10 個分（4 バイト × 10 ＝ 40 バイト）", size=13)
    s.text(480, 200, "使い終わったら free(a); で返す。返さないとメモリリーク（使えないメモリが残る）", size=14, color=RED)
    s.text(480, 232, "確保に失敗すると malloc は NULL を返す。本来は使う前に if (a == NULL) で確かめる", size=14)
    s.save("c06_malloc.svg")


def c07_swap_ptr():
    s = SVG(960, 400, "文字列の並べ替えはポインタの入れ替え")
    s.text(480, 26, "char* a[] の中身は文字列の「番地」。入れ替えるのは番地だけで、文字列そのものは動かない", size=16, weight="bold")
    words = ["banana", "apple", "orange", "lemon", "pineapple"]
    for k, title, order in ((0, "入れ替え前", [0, 1, 2, 3, 4]), (1, "a[0] と a[1] を入れ替えた後", [1, 0, 2, 3, 4])):
        x0 = 60 + k * 460
        s.text(x0 + 180, 66, title, size=15, weight="bold", color=BLUE if k else INK)
        for w, word in enumerate(words):
            y = 96 + w * 46
            s.rect(x0 + 230, y, 140, 34, fill="#fff", stroke=MUTED)
            s.text(x0 + 300, y + 17, f'"{word}"', size=13, mono=True)
        for i in range(5):
            y = 96 + i * 46
            hl = k and i < 2
            s.rect(x0, y, 80, 34, fill=LBLUE if hl else LGRAY, stroke=BLUE if hl else MUTED, rx=0)
            s.text(x0 + 40, y + 17, f"a[{i}]", size=13, mono=True)
            ty = 96 + order[i] * 46 + 17
            s.line(x0 + 82, y + 17, x0 + 226, ty, arrow=True, color=BLUE if hl else "#9ca3af", w=2 if hl else 1.3)
    s.text(480, 350, "char* tmp = a[i]; a[i] = a[j]; a[j] = tmp; ── 3 行の入れ替えは int のときと同じ形", size=14)
    s.text(480, 376, "文字列の中身（文字の並び）をコピーし直す必要はない。番地は 1 回の代入で入れ替えられる", size=14, color=MUTED)
    s.save("c07_pointer_swap.svg")


def gate_and(s, x, y, w=90, h=60, label="AND"):
    s.path(f"M {x} {y} L {x + w - h / 2} {y} A {h / 2} {h / 2} 0 0 1 {x + w - h / 2} {y + h} L {x} {y + h} Z",
           color=GREEN, w=2, arrow=False, fill=LGREEN)
    s.text(x + w / 2 - 8, y + h / 2, label, size=14, weight="bold", color=GREEN)
    return (x, y + h * 0.3), (x, y + h * 0.7), (x + w, y + h / 2)


def gate_or(s, x, y, w=95, h=64):
    s.path(f"M {x} {y} Q {x + 25} {y + h / 2} {x} {y + h} Q {x + w * 0.6} {y + h} {x + w} {y + h / 2} "
           f"Q {x + w * 0.6} {y} {x} {y} Z", color=BLUE, w=2, arrow=False, fill=LBLUE)
    s.text(x + w / 2 + 4, y + h / 2, "OR", size=14, weight="bold", color=BLUE)
    return (x + 14, y + h * 0.3), (x + 14, y + h * 0.7), (x + w, y + h / 2)


def gate_not(s, x, y, w=60, h=40):
    s.path(f"M {x} {y} L {x + w - 10} {y + h / 2} L {x} {y + h} Z", color=ORANGE, w=2, arrow=False, fill=LORANGE)
    s.p.append(f'<circle cx="{x + w - 5}" cy="{y + h / 2}" r="5" fill="#fff" stroke="{ORANGE}" stroke-width="2"/>')
    s.text(x + 20, y + h / 2, "NOT", size=11, weight="bold", color=ORANGE)
    return (x, y + h / 2), (x + w, y + h / 2)


def c01_half_adder():
    s = SVG(960, 470, "半加算器（1 ビットの足し算を行う回路）")
    s.text(480, 26, "半加算器：S ＝ A・B̄ ＋ Ā・B ＝ A ⊕ B（和）、C ＝ A・B（桁上がり）", size=16, weight="bold")
    yA, yB = 88, 150
    s.text(40, yA, "A", size=20, weight="bold"); s.text(40, yB, "B", size=20, weight="bold")
    dot = lambda x, y: s.p.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>')
    # gates
    a1i1, a1i2, a1o = gate_and(s, 380, 70)          # A・B̄
    a2i1, a2i2, a2o = gate_and(s, 380, 210)         # Ā・B
    a3i1, a3i2, a3o = gate_and(s, 380, 350)         # A・B
    n1i, n1o = gate_not(s, 240, a1i2[1] - 20)       # NOT B
    n2i, n2o = gate_not(s, 240, a2i1[1] - 20)       # NOT A
    oi1, oi2, oo = gate_or(s, 620, 145)
    # input rails
    s.line(55, yA, 160, yA); s.line(55, yB, 140, yB)
    # A: to AND1 in1, NOT A, AND3 in1
    xa, xb = 160, 140
    dot(xa, yA); s.line(xa, yA, xa, a3i1[1])
    s.line(xa, yA, a1i1[0], yA, arrow=True)
    s.line(xa, n2i[1], n2i[0], n2i[1], arrow=True); dot(xa, n2i[1])
    s.line(xa, a3i1[1], a3i1[0], a3i1[1], arrow=True)
    # B: to NOT B, AND2 in2, AND3 in2
    dot(xb, yB); s.line(xb, n1i[1], xb, a3i2[1]); dot(xb, n1i[1])
    s.line(xb, n1i[1], n1i[0], n1i[1], arrow=True)
    s.line(xb, a2i2[1], a2i2[0], a2i2[1], arrow=True); dot(xb, a2i2[1])
    s.line(xb, a3i2[1], a3i2[0], a3i2[1], arrow=True)
    # NOT outputs
    s.line(n1o[0], n1o[1], a1i2[0], a1i2[1], arrow=True)
    s.line(n2o[0], n2o[1], a2i1[0], a2i1[1], arrow=True)
    # to OR
    s.path(f"M {a1o[0]} {a1o[1]} L 580 {a1o[1]} L 580 {oi1[1]} L {oi1[0]} {oi1[1]}", color=INK)
    s.path(f"M {a2o[0]} {a2o[1]} L 580 {a2o[1]} L 580 {oi2[1]} L {oi2[0]} {oi2[1]}", color=INK)
    s.line(oo[0], oo[1], oo[0] + 60, oo[1], arrow=True); s.text(oo[0] + 78, oo[1], "S", size=20, weight="bold")
    s.line(a3o[0], a3o[1], a3o[0] + 60, a3o[1], arrow=True); s.text(a3o[0] + 78, a3o[1], "C", size=20, weight="bold")
    # labels
    s.text(a1o[0] + 40, a1o[1] - 14, "A・B̄", size=13, color=GREEN, weight="bold")
    s.text(a2o[0] + 40, a2o[1] + 16, "Ā・B", size=13, color=GREEN, weight="bold")
    s.text(n1o[0] + 10, n1o[1] + 18, "B̄", size=12, color=ORANGE)
    s.text(n2o[0] + 10, n2o[1] - 16, "Ā", size=12, color=ORANGE)
    # truth table
    tx, ty = 780, 260
    hdr = ["A", "B", "S", "C"]
    rows = [("0", "0", "0", "0"), ("0", "1", "1", "0"), ("1", "0", "1", "0"), ("1", "1", "0", "1")]
    for j, h in enumerate(hdr):
        s.rect(tx + j * 40, ty, 40, 28, fill=LGRAY, rx=0, sw=1); s.text(tx + j * 40 + 20, ty + 14, h, size=14, weight="bold")
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            s.rect(tx + j * 40, ty + 28 + i * 28, 40, 28, fill="#fff", rx=0, sw=1)
            s.text(tx + j * 40 + 20, ty + 42 + i * 28, v, size=14, mono=True,
                   color=RED if (j >= 2 and v == "1") else INK, weight="bold" if j >= 2 else "normal")
    s.text(tx + 80, ty + 160, "1 ＋ 1 ＝ 10（2 進数）", size=13, color=RED)
    s.save("c01_half_adder.svg")


ALL = [c01_compile, c01_half_adder, c03_swap, c03_checker, c04_split, c05_copy, c06_argv, c06_malloc, c07_swap_ptr]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in ALL:
        f()
    print("ok", len(ALL))
