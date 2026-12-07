"""ダイオードとトランジスタ編：図解 SVG 生成"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "images"
os.makedirs(OUT, exist_ok=True)


def save(s, name):
    s.save(os.path.join(OUT, name))


# ---------- symbol helpers ----------
def diode(s, x, y, horizontal=True, size=18, color=INK, fill=INK, flip=False):
    """anode on left (or top), cathode right (or bottom). flip reverses."""
    h = size
    if horizontal:
        d = -1 if flip else 1
        ax, kx = x - d * h * 0.6, x + d * h * 0.6
        s.poly([(ax, y - h * 0.7), (ax, y + h * 0.7), (kx, y)], close=True, fill=fill, color=color, w=2)
        s.line(kx, y - h * 0.7, kx, y + h * 0.7, color=color, w=3)
    else:
        d = -1 if flip else 1
        ay, ky = y - d * h * 0.6, y + d * h * 0.6
        s.poly([(x - h * 0.7, ay), (x + h * 0.7, ay), (x, ky)], close=True, fill=fill, color=color, w=2)
        s.line(x - h * 0.7, ky, x + h * 0.7, ky, color=color, w=3)


def led_rays(s, x, y, color=ORANGE):
    for dx in (0, 10):
        s.line(x + dx, y, x + dx + 12, y - 12, color=color, w=2, marker="ahO")


def npn(s, x, y, r=26, pnp=False, labels=True, color=INK):
    """circle centered (x,y). base lead to the left, C up-right, E down-right. returns pins."""
    s.circle(x, y, r, fill="#fff", stroke=color, sw=2.2)
    bx = x - 8
    s.line(bx, y - 14, bx, y + 14, color=color, w=3.5)
    s.line(x - r - 16, y, bx, y, color=color, w=2.5)
    cx, cy = x + 12, y - r - 4
    ex, ey = x + 12, y + r + 4
    s.line(bx, y - 6, x + 12, y - 18, color=color, w=2.5)
    s.line(x + 12, y - 18, cx, cy, color=color, w=2.5)
    if not pnp:
        s.line(bx, y + 6, x + 10, y + 17, color=color, w=2.5, marker="ahK")
    else:
        s.line(x + 10, y + 17, bx + 2, y + 7, color=color, w=2.5, marker="ahK")
    s.line(x + 11, y + 17, ex, ey, color=color, w=2.5)
    if labels:
        s.text(x - r - 20, y - 10, "B", size=13, weight="bold", anchor="end")
        s.text(cx + 8, cy + 4, "C", size=13, weight="bold", anchor="start")
        s.text(ex + 8, ey - 4, "E", size=13, weight="bold", anchor="start")
    return (x - r - 16, y), (cx, cy), (ex, ey)


def zigzag(s, x, y1, y2, color=INK):
    """vertical JIS box resistor between y1 and y2 (centered)."""
    s.resistor(x, (y1 + y2) / 2, length=abs(y2 - y1) * 0.6, color=color)
    s.line(x, y1, x, (y1 + y2) / 2 - abs(y2 - y1) * 0.3, color=color)
    s.line(x, (y1 + y2) / 2 + abs(y2 - y1) * 0.3, x, y2, color=color)


# ---------- figures ----------
def f01_atoms():
    s = SVG(860, 340, "原子構造")
    s.text(430, 26, "原子の構造：原子核のまわりを電子が「殻」に分かれて回っている", size=18, weight="bold")
    def atom(cx, cy, shells, name, sub):
        for i, n in enumerate(shells):
            r = 28 + i * 22
            s.circle(cx, cy, r, stroke="#94a3b8", sw=1.5)
            for k in range(n):
                a = 2 * math.pi * k / n - math.pi / 2
                outer = (i == len(shells) - 1)
                s.circle(cx + r * math.cos(a), cy + r * math.sin(a), 4.5 if outer else 3.5,
                         fill=ORANGE if outer else INK, stroke="none", sw=0)
        s.circle(cx, cy, 16, fill=LRED, stroke=RED, sw=2)
        s.text(cx, cy, "核", size=12, weight="bold", color=RED)
        s.text(cx, 290, name, size=15, weight="bold")
        s.text(cx, 312, sub, size=12, color=MUTED)
    atom(150, 160, [2, 8, 4], "シリコン Si（原子番号 14）", "K:2 / L:8 / M:4 → 最外殻 4個")
    atom(430, 160, [2, 8, 18, 1], "銅 Cu（原子番号 29）", "K:2 / L:8 / M:18 / N:1 → 最外殻 1個")
    s.box(620, 70, 220, 92, ["殻に入れる電子の最大数", "K:2  L:8  M:18  N:32", "（＝ 2n²）"], fill=LGRAY, stroke=MUTED, size=13)
    s.box(620, 176, 220, 92, ["●（オレンジ）＝最外殻の電子", "原子核との結びつきが弱く", "自由電子になりやすい"], fill=LORANGE, stroke=ORANGE, size=13)
    save(s, "dt01_atom_structure.svg")


def lattice(s, ox, oy, dop=None, title="", color=INK):
    """3x3 lattice. dop: None, 'As' or 'B' at center"""
    g = 62
    pos = [(ox + i * g, oy + j * g) for j in range(3) for i in range(3)]
    for (x, y) in pos:
        for dx, dy in ((g / 2, 0), (0, g / 2), (-g / 2, 0), (0, -g / 2)):
            s.line(x, y, x + dx, y + dy, color="#cbd5e1", w=2)
            # bonding electrons: two dots per bond
        for dx, dy in ((g / 2, 0), (0, g / 2)):
            mx, my = x + dx / 1, y + dy / 1
    for (x, y) in pos:
        for dx, dy in ((g / 2, 0), (0, g / 2), (-g / 2, 0), (0, -g / 2)):
            if (x == ox + g and y == oy + g) and dop == "B" and (dx, dy) == (g / 2, 0):
                continue
            px, py = x + dx * 0.55, y + dy * 0.55
            s.circle(px, py, 3.5, fill=INK, stroke="none", sw=0)
    for k, (x, y) in enumerate(pos):
        center = (k == 4)
        lab = dop if (center and dop) else "Si"
        fill = LBLUE if lab == "Si" else (LORANGE if lab == "As" else LGREEN)
        s.circle(x, y, 16, fill=fill, stroke=INK, sw=1.8)
        s.text(x, y, lab, size=12, weight="bold")
    cx, cy = ox + g, oy + g
    if dop == "As":
        s.circle(cx + 26, cy - 22, 6, fill=BLUE, stroke=BLUE, sw=0)
        s.text(cx + 26, cy - 22, "−", size=10, color="#fff", weight="bold")
        s.text(cx + 52, cy - 40, "余った電子", size=12, color=BLUE, weight="bold", anchor="start")
    if dop == "B":
        s.circle(cx + g * 0.55 * 0.5 + 0.0, cy, 7, fill="#fff", stroke=RED, sw=2.5)
        s.text(cx + 52, cy - 30, "電子の抜けた穴", size=12, color=RED, weight="bold", anchor="start")
        s.text(cx + 52, cy - 14, "＝正孔（＋）", size=12, color=RED, weight="bold", anchor="start")
    s.text(ox + g, oy - 34, title, size=15, weight="bold", color=color)


def f02_lattice():
    s = SVG(880, 330, "共有結合と不純物半導体")
    s.text(440, 24, "共有結合と、不純物を入れた N形・P形半導体", size=18, weight="bold")
    lattice(s, 60, 110, None, "真性半導体（Si のみ）")
    lattice(s, 340, 110, "As", "N形（5価の As を入れる）", BLUE)
    lattice(s, 620, 110, "B", "P形（3価の B を入れる）", RED)
    s.text(122, 300, "最外殻4個どうしで手をつなぎ8個相当→安定", size=11, color=MUTED)
    s.text(402, 300, "キャリア＝電子（−）", size=13, color=BLUE, weight="bold")
    s.text(682, 300, "キャリア＝正孔（＋）", size=13, color=RED, weight="bold")
    save(s, "dt02_covalent_np.svg")


def pn_block(s, x, y, w=220, h=80, bias=None):
    half = w / 2
    s.rect(x, y, half, h, fill="#fff1f2", stroke=INK, sw=2)
    s.rect(x + half, y, half, h, fill="#eff6ff", stroke=INK, sw=2)
    dep = 0
    if bias == "rev":
        dep = 34
        s.add(f'<rect x="{x+half-dep}" y="{y}" width="{2*dep}" height="{h}" fill="#e5e7eb" stroke="{INK}" stroke-width="2"/>')
        s.text(x + half, y + h / 2, "空乏層", size=11, weight="bold", color=MUTED)
    for i in range(3):
        for j in range(3):
            px = x + 18 + i * 26 - (0 if bias != "rev" else 6)
            py = y + 18 + j * 22
            if bias == "fwd":
                px += 26
            s.circle(px, py, 6, fill="#fff", stroke=RED, sw=2)
            nx = x + half + 30 + i * 26 + (0 if bias != "rev" else 6)
            if bias == "fwd":
                nx -= 26
            s.circle(nx, py, 6, fill=BLUE, stroke=BLUE, sw=0)
    s.text(x + half / 2, y - 12, "P形（正孔 ○）", size=12, color=RED, weight="bold")
    s.text(x + half * 1.5, y - 12, "N形（電子 ●）", size=12, color=BLUE, weight="bold")
    s.line(x - 30, y + h / 2, x, y + h / 2, w=3); s.line(x + w, y + h / 2, x + w + 30, y + h / 2, w=3)
    s.text(x - 36, y + h / 2, "A", size=14, weight="bold", anchor="end")
    s.text(x + w + 36, y + h / 2, "K", size=14, weight="bold", anchor="start")


def f03_pn():
    s = SVG(880, 610, "PN接合とバイアス")
    s.text(440, 24, "PN 接合：順方向バイアスで流れ、逆方向バイアスで流れない", size=18, weight="bold")
    rows = [(80, None, "(a) 電圧なし", "キャリアは動かない", MUTED),
            (255, "fwd", "(b) 順方向バイアス（A に＋、K に−）", "正孔と電子が接合部を越えて流れる → 電流が流れる", GREEN),
            (430, "rev", "(c) 逆方向バイアス（A に−、K に＋）", "キャリアが電極側へ引き寄せられ、空乏層ができる → 流れない", RED)]
    for y, b, t, sub, c in rows:
        s.text(60, y - 30, t, size=14, weight="bold", anchor="start", color=c)
        pn_block(s, 110, y, bias=b)
        s.text(220, y + 108, sub, size=12, color=c)
        dx = 600
        s.line(dx - 70, y + 40, dx - 18, y + 40, w=2.5); s.line(dx + 12, y + 40, dx + 70, y + 40, w=2.5)
        diode(s, dx, y + 40)
        s.text(dx - 70, y + 20, "A", size=13, weight="bold"); s.text(dx + 70, y + 20, "K", size=13, weight="bold")
        if b == "fwd":
            s.line(dx - 60, y + 72, dx + 60, y + 72, color=GREEN, w=3, marker="ahG")
            s.text(dx, y + 90, "電流 A → K", size=13, color=GREEN, weight="bold")
            s.line(dx + 60, y + 5, dx - 60, y + 5, color=MUTED, w=2, marker="ahK")
            s.text(dx + 130, y + 5, "電子の流れは逆", size=11, color=MUTED)
            s.text(70, y + 18, "＋", size=20, color=RED, weight="bold"); s.text(360, y + 18, "−", size=22, color=BLUE, weight="bold")
        if b == "rev":
            s.line(dx - 60, y + 72, dx + 60, y + 72, color=RED, w=2, dash="6 5")
            s.text(dx, y + 90, "電流は流れない ✕", size=13, color=RED, weight="bold")
            s.text(70, y + 18, "−", size=22, color=BLUE, weight="bold"); s.text(360, y + 18, "＋", size=20, color=RED, weight="bold")
    s.box(700, 70, 160, 120, ["回路記号", "▶ の向き ＝", "電流が流れる向き", "（A → K）"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "dt03_pn_junction.svg")


def f04_iv():
    s = SVG(860, 460, "ダイオードのI-V特性")
    s.text(430, 24, "ダイオードの電圧－電流（I－V）特性", size=18, weight="bold")
    ox, oy = 470, 330
    s.line(80, oy, 800, oy, color=MUTED, w=1.5, marker="ahK"); s.line(ox, 440, ox, 50, color=MUTED, w=1.5, marker="ahK")
    s.text(800, oy + 20, "V [V]", size=12, anchor="end", color=MUTED); s.text(ox + 8, 56, "I [mA]", size=12, anchor="start", color=MUTED)
    # forward: knee at 0.6V -> x scale 1V = 200px
    X = lambda v: ox + v * 200 if v >= 0 else ox + v * 11
    pts = []
    for i in range(0, 101):
        v = 0.75 * i / 100
        I = 1e-3 * (math.exp(v / 0.045) - 1)
        I = min(I, 165)
        pts.append((X(v), oy - I))
    s.poly(pts, color=BLUE, w=3.5)
    # reverse
    s.poly([(X(0), oy), (X(-30) + 2, oy + 6), (X(-30), oy + 6), (X(-31), 430)], color=RED, w=3.5)
    s.line(X(0.6), oy + 5, X(0.6), oy - 5, w=1.5); s.text(X(0.6), oy + 18, "0.6", size=12, color=MUTED)
    s.line(X(-30), oy - 5, X(-30), oy + 5, w=1.5); s.text(X(-30), oy - 16, "−30", size=12, color=MUTED)
    s.box(560, 70, 270, 92, ["順方向（右側）", "約 0.6〜0.7 V（Si）を超えると", "電流が急に増える（数 mA〜）"], fill=LBLUE, stroke=BLUE, size=13)
    s.box(90, 70, 280, 92, ["逆方向（左側）", "ほとんど流れない（μA 程度の逆電流）", "降伏電圧を超えると急に流れる"], fill=LRED, stroke=RED, size=13)
    s.text(X(-30) - 10, 390, "降伏電圧", size=13, color=RED, weight="bold", anchor="end")
    s.text(X(-30) - 10, 408, "（ブレークダウン）", size=11, color=RED, anchor="end")
    s.text(X(-15), oy + 22, "逆電流（ごくわずか）", size=11, color=RED)
    s.text(640, 290, "LED なら約 2〜3.5 V で立ち上がる", size=12, color=ORANGE, weight="bold", anchor="start")
    save(s, "dt04_diode_iv.svg")


def wave_axes(s, x0, y0, w, a, label):
    s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.2, marker="ahK")
    s.line(x0, y0 + a + 6, x0, y0 - a - 12, color=MUTED, w=1.2)
    s.text(x0 - 8, y0 - a - 4, label, size=12, anchor="end", weight="bold")


def f05_rectify():
    s = SVG(880, 470, "整流の過程と波形")
    s.text(440, 24, "交流 → 整流 → 平滑 → 直流：波形の変化", size=18, weight="bold")
    stages = [("① 交流（変圧後）", "ac"), ("② 半波整流", "half"), ("③ 全波整流（ブリッジ）", "full"), ("④ 平滑後（コンデンサ）", "smooth")]
    for i, (lab, kind) in enumerate(stages):
        x0, y0, w, a = 150, 75 + i * 100, 420, 34
        wave_axes(s, x0, y0, w, a, "")
        s.text(40, y0, lab, size=13, weight="bold", anchor="start")
        pts = []
        for k in range(401):
            t = k / 400
            v = math.sin(2 * math.pi * 3 * t)
            if kind == "half":
                v = max(v, 0)
            elif kind == "full":
                v = abs(v)
            pts.append((x0 + w * t, y0 - a * v))
        if kind == "smooth":
            full = [abs(math.sin(2 * math.pi * 3 * k / 400)) for k in range(401)]
            sm = []
            cur = 0
            for k in range(401):
                cur = max(full[k], cur * 0.9965) if k else full[k]
                sm.append((x0 + w * k / 400, y0 - a * cur))
            s.poly([(x0 + w * k / 400, y0 - a * full[k]) for k in range(401)], color="#cbd5e1", w=1.5, dash="4 3")
            s.poly(sm, color=GREEN, w=3)
        else:
            s.poly(pts, color=BLUE if kind != "ac" else RED, w=3)
    notes = [("ac", "＋と−をくり返す"), ("half", "半周期だけ。すき間が多い"), ("full", "−側も折り返して使う"), ("smooth", "ほぼ一定。小さな波＝リップル")]
    for i, (_, n) in enumerate(notes):
        s.text(600, 75 + i * 100, n, size=13, anchor="start", color=INK)
    save(s, "dt05_rectify_waveforms.svg")


def transformer(s, x, y, h=90):
    for side, dx in ((0, 0), (1, 34)):
        xx = x + dx
        d = f"M{xx},{y}"
        n = 5
        r = h / (2 * n)
        for i in range(n):
            d += f" a{r},{r} 0 0 {1 if side==0 else 0} 0,{2*r}"
        s.path(d, w=2.2)
    s.line(x + 14, y - 4, x + 14, y + h + 4, w=2); s.line(x + 20, y - 4, x + 20, y + h + 4, w=2)


def f06_rect_circuits():
    s = SVG(880, 470, "半波整流とブリッジ整流")
    s.text(440, 24, "整流回路：半波整流（左）とブリッジ整流（右）", size=18, weight="bold")
    # half wave
    y1, y2 = 110, 250
    s.circle(40, y1, 5); s.circle(40, y2, 5)
    s.line(45, y1, 80, y1); s.line(45, y2, 80, y2)
    transformer(s, 80, y1 - 5, 150 - 10 + 10)
    s.text(36, (y1 + y2) / 2, "AC100V", size=11, anchor="middle")
    s.text(160, (y1 + y2) / 2 + 60, "AC10V", size=11, anchor="start")
    s.line(130, y1, 190, y1)
    diode(s, 205, y1); s.text(205, y1 - 22, "D", size=13, weight="bold")
    s.line(220, y1, 360, y1); s.line(130, y2, 360, y2)
    s.line(290, y1, 290, 168); s.capacitor(290, 180, gap=6, plate=16); s.line(290, 192, 290, y2)
    s.text(312, 168, "+", size=13, color=RED, weight="bold"); s.text(318, 182, "C", size=13, anchor="start", weight="bold")
    s.line(360, y1, 360, 150); s.resistor(360, 180, length=56); s.line(360, 208, 360, y2)
    s.text(380, 180, "RL", size=13, anchor="start", weight="bold")
    s.dot(290, y1); s.dot(290, y2)
    s.text(200, 314, "ダイオード1本：＋の半周期だけ通す", size=13, color=BLUE, weight="bold")
    # bridge
    bx, by = 620, 180
    d = 60
    top, right, bot, left = (bx, by - d), (bx + d, by), (bx, by + d), (bx - d, by)
    s.poly([left, top, right, bot], close=True, color="#94a3b8", w=1.5, dash="3 3")
    def dmid(p, q, lab, pos):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        s.line(*p, *q, w=2.5)
        s.add(f'<g transform="rotate({ang:.1f} {mx} {my})">')
        diode(s, mx, my, size=13)
        s.add('</g>')
        s.text(mx + pos[0], my + pos[1], lab, size=12, weight="bold")
    # current flows from bottom-ish to top (+ output at right? use top=+ out, bottom=- out)
    dmid(left, top, "D4", (-18, -12))
    dmid(right, top, "D1", (18, -12))
    dmid(bot, left, "D2", (-18, 12))
    dmid(bot, right, "D3", (18, 12))
    transformer(s, 470, by - 50, 100)
    s.text(462, by, "AC100V", size=11, anchor="end")
    s.text(470, by + 70, "トランス", size=11)
    s.poly([(504, by - 50), (520, by - 50), (520, by), left], w=2.2)
    s.poly([(504, by + 50), (520, by + 50), (520, by + 100), (bx + d + 20, by + 100), (bx + d + 20, by), right], w=2.2)
    s.poly([top, (bx, by - d - 20), (820, by - d - 20), (820, by - 20)], w=2.2)
    s.resistor(820, by + 10, length=50); s.text(840, by + 10, "RL", size=12, anchor="start", weight="bold")
    s.poly([(820, by + 35), (820, by + d + 20), (bx, by + d + 20), bot], w=2.2)
    s.text(780, by - d - 30, "+ 出力", size=12, color=RED, weight="bold")
    s.text(780, by + d + 34, "− 出力", size=12, color=BLUE, weight="bold")
    s.text(650, 314, "ダイオード4本：＋の半周期も−の半周期も同じ向きに", size=13, color=BLUE, weight="bold")
    s.box(470, 336, 390, 118, ["上側が＋の半周期：D4 → RL → D3 の順に通る", "下側が＋の半周期：D1 → RL → D2 の順に通る",
                               "→ どちらも RL を同じ向きに流れる", "（いつもダイオード2本を通るので 2VF 分の損失）"], fill=LYEL, stroke=ORANGE, size=12)
    s.box(40, 336, 380, 118, ["トランス（変圧器）：正体はコイル。", "巻数の比で電圧を変える（100 V → 10 V に降圧）",
                              "C：平滑コンデンサ（電解・極性あり）", "RL：負荷"], fill=LGRAY, stroke=MUTED, size=12)
    save(s, "dt06_rectifier_circuits.svg")


def f07_led():
    s = SVG(880, 360, "LED駆動回路")
    s.text(440, 24, "LED の点灯回路：抵抗 R で電流を決める", size=18, weight="bold")
    x1, x2, y1, y2 = 90, 420, 90, 290
    by = 190
    s.poly([(x1, by - 6), (x1, y1), (170, y1)])
    s.resistor(205, y1, vertical=False, length=64, label="R", value="300 Ω")
    s.line(237, y1, 300, y1)
    diode(s, 320, y1, fill="#fde68a"); led_rays(s, 322, y1 - 20)
    s.text(298, y1 + 22, "A", size=12, weight="bold"); s.text(342, y1 + 22, "K", size=12, weight="bold")
    s.poly([(332, y1), (x2, y1), (x2, y2), (x1, y2), (x1, by + 6)])
    s.battery(x1, by)
    s.text(x1 - 40, by, "5 V", size=15, weight="bold", anchor="end")
    s.line(140, y1 + 70, 260, y1 + 70, color=BLUE, w=2.5, marker="ahB"); s.text(200, y1 + 88, "I = 10 mA", size=13, color=BLUE, weight="bold")
    s.text(205, y1 + 30, "VR = 3 V", size=13, color=PURPLE, weight="bold")
    s.text(320, y1 + 48, "VF ≈ 2 V", size=13, color=ORANGE, weight="bold")
    s.box(470, 60, 390, 120, ["R ＝（電源電圧 − LED の順方向電圧）÷ 電流", "  ＝（5 − 2）÷ 10 mA", "  ＝ 3 ÷ (10 × 10⁻³) ＝ 300 Ω"], fill=LYEL, stroke=ORANGE, size=14)
    # LED physical
    lx, ly = 560, 210
    s.path(f"M{lx-18},{ly+60} L{lx-18},{ly+15} A18,18 0 0 1 {lx+18},{ly+15} L{lx+18},{ly+60} Z", fill="#fecaca", color=RED, w=2)
    s.line(lx - 24, ly + 60, lx + 24, ly + 60, color=RED, w=3)
    s.line(lx - 8, ly + 62, lx - 8, ly + 130, color=MUTED, w=3)
    s.line(lx + 8, ly + 62, lx + 8, ly + 112, color=MUTED, w=3)
    s.text(lx - 14, ly + 140, "A（長い足）", size=12, anchor="end", weight="bold")
    s.text(lx + 14, ly + 122, "K（短い足）", size=12, anchor="start", weight="bold")
    s.text(lx + 30, ly + 66, "←ふちの平らな側", size=11, anchor="start", color=MUTED); s.text(lx + 42, ly + 82, "が K", size=11, anchor="start", color=MUTED)
    s.box(700, 200, 160, 140, ["色ごとの VF（目安）", "赤・緑・黄 2.1 V", "青・白 3.5 V"], fill=LGRAY, stroke=MUTED, size=13)
    save(s, "dt07_led_circuit.svg")


def f08_multi_led():
    s = SVG(880, 330, "LEDを複数点灯させる")
    s.text(440, 24, "LED を複数点灯させる2つの方法（追加課題）", size=18, weight="bold")
    # series
    s.text(210, 56, "① 直列（抵抗1本）", size=15, weight="bold", color=BLUE)
    y1, y2 = 110, 240
    s.poly([(60, 164), (60, y1), (100, y1)]); s.resistor(125, y1, vertical=False, length=44, label="R", value="82 Ω")
    s.line(147, y1, 190, y1); diode(s, 205, y1, fill="#fecaca"); s.line(216, y1, 260, y1); diode(s, 275, y1, fill="#fecaca")
    s.poly([(286, y1), (340, y1), (340, y2), (60, y2), (60, 176)])
    s.battery(60, 170); s.text(22, 170, "5 V", size=13, weight="bold", anchor="end")
    s.text(200, 275, "R ＝（5 − 2.1 × 2）÷ 10 mA ＝ 80 Ω → 82 Ω", size=12, color=BLUE)
    s.text(200, 295, "電流は共通。VF の合計が電源電圧に近づくと使えない", size=11, color=MUTED)
    # parallel
    s.text(640, 60, "② 並列（LED ごとに抵抗）", size=15, weight="bold", color=GREEN)
    s.poly([(470, 164), (470, y1), (800, y1)])
    for k, x in enumerate((600, 700, 800)):
        s.line(x, y1, x, y1 + 12); s.resistor(x, y1 + 38, length=44); s.line(x, y1 + 60, x, y1 + 78)
        diode(s, x, y1 + 92, horizontal=False, fill="#fecaca"); s.line(x, y1 + 103, x, y2)
        s.text(x + 18, y1 + 38, "300 Ω", size=11, anchor="start")
    s.poly([(800, y2), (470, y2), (470, 176)])
    s.battery(470, 170); s.text(432, 170, "5 V", size=13, weight="bold", anchor="end")
    s.text(650, 275, "各枝 10 mA、電源からは 10 × 3 ＝ 30 mA", size=12, color=GREEN)
    s.text(650, 295, "抵抗1本を共有すると VF の差で明るさがばらつく", size=11, color=MUTED)
    save(s, "dt08_multiple_leds.svg")


def f09_tr_structure():
    s = SVG(880, 400, "バイポーラトランジスタの構造と記号")
    s.text(440, 24, "バイポーラトランジスタ：NPN 形と PNP 形", size=18, weight="bold")
    for k, (ox, kind, layers, col) in enumerate(((60, "NPN 形", ["N", "P", "N"], BLUE), (480, "PNP 形", ["P", "N", "P"], RED))):
        s.text(ox + 170, 60, kind, size=16, weight="bold", color=col)
        hs = [70, 26, 70]
        y = 90
        for lab, h in zip(layers, hs):
            fill = "#eff6ff" if lab == "N" else "#fff1f2"
            s.rect(ox + 40, y, 60, h, fill=fill, stroke=INK, sw=2)
            s.text(ox + 70, y + h / 2, lab, size=15, weight="bold", color=BLUE if lab == "N" else RED)
            y += h
        s.line(ox + 70, 70, ox + 70, 90, w=2.5); s.text(ox + 70, 62, "コレクタ C", size=12, weight="bold")
        s.line(ox + 70, 256, ox + 70, 280, w=2.5); s.text(ox + 70, 292, "エミッタ E", size=12, weight="bold")
        s.line(ox + 10, 173, ox + 40, 173, w=2.5); s.text(ox + 6, 173, "B", size=12, weight="bold", anchor="end")
        s.text(ox + 70, 312, "ベース B は非常に薄い", size=11, color=MUTED)
        npn(s, ox + 230, 175, pnp=(kind == "PNP 形"))
        if kind == "NPN 形":
            s.line(ox + 305, 110, ox + 305, 240, color=GREEN, w=3, marker="ahG"); s.text(ox + 315, 120, "IC", size=13, color=GREEN, weight="bold", anchor="start")
            s.line(ox + 140, 192, ox + 180, 192, color=ORANGE, w=3, marker="ahO"); s.text(ox + 150, 210, "IB", size=13, color=ORANGE, weight="bold")
            s.text(ox + 315, 250, "IE ＝ IB ＋ IC", size=12, color=MUTED, anchor="start")
        else:
            s.line(ox + 305, 240, ox + 305, 110, color=GREEN, w=3, marker="ahG"); s.text(ox + 315, 120, "IC（逆向き）", size=12, color=GREEN, weight="bold", anchor="start")
    s.box(60, 330, 760, 52, ["記号の矢印はエミッタに付き、電流の向き（NPN は外向き＝E から出る、PNP は内向き）を示す"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "dt09_transistor_structure.svg")


def f10_static():
    s = SVG(880, 500, "トランジスタの静特性")
    s.text(440, 24, "トランジスタの静特性（3つのグラフを1枚に並べたもの）", size=18, weight="bold")
    ox, oy = 440, 260
    s.line(150, oy, 820, oy, color=MUTED, w=1.5); s.line(ox, 470, ox, 50, color=MUTED, w=1.5)
    # IC-VCE (Q1)
    for ib, ic, c in ((0.1, 10, BLUE), (0.2, 18, GREEN), (0.3, 25, RED)):
        y = oy - ic * 6.5
        pts = [(ox, oy), (ox + 20, y + 6), (ox + 32, y)] + [(ox + 32 + k * 30, y - k * 1.0) for k in range(1, 11)]
        s.poly(pts, color=c, w=3)
        s.text(ox + 350, y - 12, f"IB = {ib} mA", size=12, anchor="start", color=c, weight="bold")
    s.text(820, oy + 18, "VCE [V]", size=12, anchor="end", color=MUTED)
    s.text(ox + 6, 54, "IC [mA]", size=12, anchor="start", color=MUTED)
    for ic in (10, 20, 30):
        s.text(ox - 6, oy - ic * 6.5, str(ic), size=11, anchor="end", color=MUTED)
    # IC-IB (Q2): line
    s.line(ox, oy, ox - 230, oy - 25 * 6.5 * 1.0, color=PURPLE, w=3)
    s.text(ox - 250, oy - 170, "IC ＝ hFE × IB", size=14, color=PURPLE, weight="bold")
    s.text(150, oy + 18, "IB [mA]", size=12, anchor="start", color=MUTED)
    for ib in (0.1, 0.2, 0.3):
        x = ox - ib / 0.3 * 230
        s.text(x, oy + 16, str(ib), size=11, color=MUTED)
    # IB-VBE (Q3): vertical down: VBE downward axis
    pts = []
    for k in range(0, 101):
        v = 0.75 * k / 100
        ib = 1e-9 * math.exp(v / 0.03)
        if ib > 0.3:
            break
        pts.append((ox - ib / 0.3 * 230, oy + v / 0.75 * 190))
    s.poly(pts, color=ORANGE, w=3)
    s.text(ox + 8, 466, "VBE [V]", size=12, anchor="start", color=MUTED)
    for v in (0.2, 0.4, 0.6):
        s.text(ox + 8, oy + v / 0.75 * 190, str(v), size=11, anchor="start", color=MUTED)
    s.box(560, 300, 300, 160, ["① IB−VBE（左下）：VBE ≈ 0.6 V まで", "   IB は流れない → 0 V で OFF、0.6 V 以上で ON",
                               "② IC−IB（左上）：直線。傾き＝hFE", "③ IC−VCE（右上）：VCE が 1 V くらいを",
                               "   超えると IC はほぼ一定（IB で決まる）"], fill=LGRAY, stroke=MUTED, size=12)
    save(s, "dt10_static_characteristics.svg")


def f11_jis():
    s = SVG(880, 250, "トランジスタの名称")
    s.text(440, 24, "JIS の型名の読み方：2SC1815Y", size=18, weight="bold")
    parts = [("2", "第1項", "有効電極数 − 1", "3本足 → 2"), ("S", "第2項", "半導体", "Semiconductor"),
             ("C", "第3項", "構造・特性", "NPN 高周波"), ("1815", "第4項", "登録番号", "11 からの連番"), ("Y", "第5項", "hFE ランク", "120〜240")]
    x = 70
    for big, p, a, b in parts:
        w = 130 if big != "1815" else 170
        s.rect(x, 60, w, 70, fill=LBLUE, stroke=BLUE, sw=2, rx=10)
        s.text(x + w / 2, 95, big, size=34, weight="bold", color=BLUE)
        s.text(x + w / 2, 150, p, size=12, color=MUTED)
        s.text(x + w / 2, 172, a, size=13, weight="bold")
        s.text(x + w / 2, 194, b, size=12, color=MUTED)
        x += w + 18
    save(s, "dt11_jis_name.svg")


def f12_switching():
    s = SVG(880, 400, "スイッチング回路")
    s.text(440, 24, "スイッチング回路：小さな IB で大きな IC を ON/OFF する", size=18, weight="bold")
    tx, ty = 330, 230
    b, c, e = npn(s, tx, ty)
    s.line(c[0], c[1], c[0], 170)
    s.rect(c[0] - 26, 105, 52, 65, fill=LYEL, stroke=ORANGE, sw=2, rx=4); s.text(c[0], 137, "負荷", size=13, weight="bold")
    s.line(c[0], 105, c[0], 70); s.line(c[0] - 30, 70, c[0] + 30, 70, w=2.5); s.text(c[0] + 36, 70, "+12 V", size=14, anchor="start", weight="bold", color=RED)
    s.line(e[0], e[1], e[0], 320); s.gnd(e[0], 320)
    s.resistor(205, ty, vertical=False, length=60, label="Rb", value="8.8 kΩ")
    s.line(b[0], b[1], 235, ty); s.line(175, ty, 120, ty); s.circle(115, ty, 5, fill="#fff", stroke=RED, sw=2.5)
    s.text(100, ty, "+5 V / 0 V", size=13, anchor="end", weight="bold", color=RED)
    s.line(150, ty + 22, 190, ty + 22, color=ORANGE, w=2.5, marker="ahO"); s.text(170, ty + 40, "IB = 0.5 mA", size=12, color=ORANGE, weight="bold")
    s.line(c[0] + 50, 90, c[0] + 50, 290, color=GREEN, w=3, marker="ahG"); s.text(c[0] + 60, 180, "IC = 50 mA", size=13, color=GREEN, weight="bold", anchor="start")
    s.box(520, 60, 340, 150, ["条件：IC = 50 mA、hFE = 100、入力 5 V", "IB = IC ÷ hFE = 50 mA ÷ 100 = 0.5 mA",
                              "Rb =（5 − 0.6）÷ 0.5 mA", "   = 4.4 ÷ (0.5 × 10⁻³) = 8.8 kΩ"], fill=LBLUE, stroke=BLUE, size=13)
    s.box(520, 225, 340, 130, ["実際は hFE がばらつくので", "IB を計算の 2〜5 倍にするか、", "hFE を半分（50）として計算する",
                               "→ Rb = 4.4 ÷ 1 mA = 4.4 kΩ（E24 なら 4.3 kΩ）"], fill=LYEL, stroke=ORANGE, size=13)
    save(s, "dt12_switching_circuit.svg")


def f13_astable():
    s = SVG(880, 430, "無安定マルチバイブレータ回路")
    s.text(440, 24, "無安定マルチバイブレータ回路（Tr1 と Tr2 が交互に ON/OFF）", size=18, weight="bold")
    top, bot = 70, 360
    # Tr1 mirrored (base to the right), Tr2 normal (base to the left)
    s.add('<g transform="translate(400,0) scale(-1,1)">')
    b1, c1, e1 = npn(s, 200, 260, labels=False)
    s.add('</g>')
    b1 = (400 - b1[0], b1[1]); c1 = (400 - c1[0], c1[1]); e1 = (400 - e1[0], e1[1])
    b2, c2, e2 = npn(s, 680, 260, labels=False)
    xs = {"RC1": c1[0], "RB2": 330, "RB1": 540, "RC2": c2[0]}
    s.line(100, top, 790, top, w=2.5); s.circle(795, top, 5, fill="#fff", stroke=RED, sw=2.5); s.text(805, top, "Vcc（5 V）", size=13, anchor="start", weight="bold", color=RED)
    s.line(100, bot, 790, bot, w=2.5); s.circle(795, bot, 5, fill="#fff", stroke=INK, sw=2.5); s.text(805, bot, "GND", size=13, anchor="start", weight="bold")
    for name, x in xs.items():
        s.line(x, top, x, top + 20); s.resistor(x, top + 50, length=56); s.line(x, top + 78, x, 170)
        s.text(x - 18, top + 50, name, size=12, anchor="end", weight="bold")
        s.dot(x, top)
    s.text(150, 260, "Tr1", size=14, weight="bold", anchor="end"); s.text(730, 260, "Tr2", size=14, weight="bold", anchor="start")
    s.line(c1[0], c1[1], c1[0], 170); s.dot(c1[0], 170)
    s.line(c2[0], c2[1], c2[0], 170); s.dot(c2[0], 170)
    s.text(c1[0] - 10, 186, "VC1", size=12, anchor="end", color=PURPLE, weight="bold"); s.text(c2[0] + 10, 186, "VC2", size=12, anchor="start", color=PURPLE, weight="bold")
    s.line(e1[0], e1[1], e1[0], bot); s.line(e2[0], e2[1], e2[0], bot); s.dot(e1[0], bot); s.dot(e2[0], bot)
    # capacitors on the 170 line
    s.line(c1[0], 170, 245, 170); s.capacitor(260, 170, vertical=False, gap=6, plate=14); s.line(275, 170, xs["RB2"], 170); s.dot(xs["RB2"], 170)
    s.text(260, 146, "C2", size=12, weight="bold")
    s.line(c2[0], 170, 625, 170); s.capacitor(610, 170, vertical=False, gap=6, plate=14); s.line(595, 170, xs["RB1"], 170); s.dot(xs["RB1"], 170)
    s.text(610, 146, "C1", size=12, weight="bold")
    # cross connections
    s.poly([(xs["RB2"], 170), (xs["RB2"], 200), (b2[0] - 20, 260), b2], w=2.5, color=BLUE)
    s.poly([(xs["RB1"], 170), (xs["RB1"], 200), (b1[0] + 20, 260), b1], w=2.5, color=GREEN)
    s.text(b1[0] + 4, 280, "VB1", size=12, anchor="start", color=PURPLE, weight="bold")
    s.text(b2[0] - 4, 280, "VB2", size=12, anchor="end", color=PURPLE, weight="bold")
    s.text(435, 300, "クロス配線", size=12, color=MUTED)
    s.text(440, 400, "Tr1 のコレクタ → C2 → Tr2 のベース（RB2）／ Tr2 のコレクタ → C1 → Tr1 のベース（RB1）", size=12, color=MUTED)
    save(s, "dt13_astable_circuit.svg")


def f14_astable_wave():
    s = SVG(880, 590, "無安定マルチバイブレータの各部波形")
    s.text(440, 24, "図 3-1 各部波形（Vcc = 5 V、T1 = T2 ≈ 2.07 ms の場合）", size=18, weight="bold")
    x0, w = 120, 700
    T = 2.07
    total = 4 * T
    X = lambda t: x0 + w * t / total
    rows = [("VC1", 120), ("VB1", 240), ("VC2", 360), ("VB2", 480)]
    for name, y0 in rows:
        s.line(x0, y0, x0 + w + 10, y0, color=MUTED, w=1.2, marker="ahK")
        s.line(x0, y0 + 50, x0, y0 - 60, color=MUTED, w=1.2)
        s.text(x0 - 14, y0 - 30, name, size=14, weight="bold", anchor="end", color=PURPLE)
        s.text(x0 - 4, y0, "0", size=10, anchor="end", color=MUTED)
    A = 9.0  # px per volt
    def vc_wave(on_first, y0):
        pts = []
        for k in range(801):
            t = total * k / 800
            seg = int(t // T)
            on = (seg % 2 == 0) == on_first
            tt = t - seg * T
            if on:
                v = 0.2
            else:
                v = 5 - 4.8 * math.exp(-tt / 0.1)
            pts.append((X(t), y0 - A * v))
        s.poly(pts, color=BLUE, w=2.5)
        s.line(x0, y0 - A * 5, x0 + w, y0 - A * 5, color="#e5e7eb", w=1, dash="3 3")
        s.text(x0 + w + 14, y0 - A * 5, "5 V", size=10, anchor="start", color=MUTED)
    def vb_wave(on_first, y0):
        pts = []
        tau = T / math.log(2)
        for k in range(801):
            t = total * k / 800
            seg = int(t // T)
            on = (seg % 2 == 0) == on_first
            tt = t - seg * T
            if on:
                v = 0.6
            else:
                v = 5 - (5 + 4.4) * math.exp(-tt / tau)
                v = min(v, 0.6)
            pts.append((X(t), y0 + 0 - A * v))
        s.poly(pts, color=RED, w=2.5)
        s.line(x0, y0 + A * 4.4, x0 + w, y0 + A * 4.4, color="#e5e7eb", w=1, dash="3 3")
        s.text(x0 + w + 14, y0 + A * 4.4, "約 −4.4 V", size=10, anchor="start", color=MUTED)
        s.text(x0 + w + 14, y0 - A * 0.6, "0.6 V", size=10, anchor="start", color=MUTED)
    vc_wave(True, 120); vb_wave(True, 240); vc_wave(False, 360); vb_wave(False, 480)
    for k in range(5):
        s.line(X(k * T), 58, X(k * T), 530, color="#cbd5e1", w=1, dash="4 4")
    s.text((X(0) + X(T)) / 2, 56, "T1：Tr1 ON / Tr2 OFF", size=11, color=MUTED)
    s.text((X(T) + X(2 * T)) / 2, 56, "T2：Tr1 OFF / Tr2 ON", size=11, color=MUTED)
    s.text(440, 560, "VC：ほぼ 0 V（ON）と 5 V（OFF）をくり返す方形波。OFF になる瞬間は RC·C で少し丸くなる", size=12)
    s.text(440, 578, "VB：相手が ON になった瞬間に約 −4.4 V まで下がり、RB·C で充電されて 0.6 V に戻ると ON", size=12)
    save(s, "dt14_astable_waveforms.svg")


if __name__ == "__main__":
    for f in (f01_atoms, f02_lattice, f03_pn, f04_iv, f05_rectify, f06_rect_circuits, f07_led, f08_multi_led,
              f09_tr_structure, f10_static, f11_jis, f12_switching, f13_astable, f14_astable_wave):
        f()
    print("ok")
