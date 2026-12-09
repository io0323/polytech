"""Tiny SVG helper for circuit diagrams and charts (Japanese labels)."""
import math

FONT = "'Hiragino Sans','Hiragino Kaku Gothic ProN','Noto Sans CJK JP','Noto Sans JP','Yu Gothic','Meiryo',sans-serif"

# palette
INK = "#1f2937"
MUTED = "#6b7280"
BLUE = "#2563eb"
RED = "#dc2626"
GREEN = "#16a34a"
ORANGE = "#ea580c"
PURPLE = "#7c3aed"
TEAL = "#0d9488"
LBLUE = "#dbeafe"
LRED = "#fee2e2"
LGREEN = "#dcfce7"
LYEL = "#fef9c3"
LGRAY = "#f3f4f6"
LORANGE = "#ffedd5"
LPURPLE = "#ede9fe"


class SVG:
    def __init__(self, w, h, title=""):
        self.w, self.h = w, h
        self.items = []
        self.title = title

    def add(self, s):
        self.items.append(s)
        return self

    def render(self):
        defs = f"""<defs>
<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker>
<marker id="ahB" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>
<marker id="ahR" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker>
<marker id="ahG" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{GREEN}"/></marker>
<marker id="ahK" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
<marker id="ahO" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ORANGE}"/></marker>
<marker id="ahP" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="13" markerHeight="13" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{PURPLE}"/></marker>
</defs>"""
        t = f"<title>{self.title}</title>" if self.title else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="{FONT}">{t}{defs}'
                f'<rect x="0" y="0" width="{self.w}" height="{self.h}" rx="14" fill="#ffffff" stroke="#e5e7eb"/>'
                + "".join(self.items) + "</svg>")

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.render())

    # ---------- primitives ----------
    def text(self, x, y, s, size=15, anchor="middle", color=INK, weight="normal", italic=False):
        st = ' font-style="italic"' if italic else ""
        return self.add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" dominant-baseline="middle"{st}>{s}</text>')

    def line(self, x1, y1, x2, y2, color=INK, w=2.5, dash=None, marker=None, start_marker=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        sm = f' marker-start="url(#{start_marker})"' if start_marker else ""
        return self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{d}{m}{sm}/>')

    def poly(self, pts, color=INK, w=2.5, fill="none", dash=None, marker=None, close=False):
        p = " ".join(f"{x},{y}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        return self.add(f'<{tag} points="{p}" stroke="{color}" stroke-width="{w}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"{d}{m}/>')

    def path(self, d, color=INK, w=2.5, fill="none", dash=None, marker=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        return self.add(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"{ds}{m}/>')

    def rect(self, x, y, w, h, fill="none", stroke=INK, sw=2, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill="none", stroke=INK, sw=2):
        return self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def box(self, x, y, w, h, lines, fill=LBLUE, stroke=BLUE, size=14, color=INK, weight="normal", rx=10):
        """rounded label box with centered multi-line text"""
        self.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.5, rx=rx)
        if isinstance(lines, str):
            lines = [lines]
        n = len(lines)
        lh = size * 1.35
        y0 = y + h / 2 - lh * (n - 1) / 2
        for i, s in enumerate(lines):
            self.text(x + w / 2, y0 + i * lh, s, size=size, color=color, weight=weight)
        return self

    # ---------- circuit elements ----------
    def resistor(self, x, y, vertical=True, length=70, width=24, label=None, value=None, lside="right", color=INK):
        """centered at (x,y). JIS box symbol."""
        if vertical:
            self.rect(x - width / 2, y - length / 2, width, length, fill="#fff", stroke=color, sw=2.5)
            if label:
                dx = width / 2 + 10
                anc = "start" if lside == "right" else "end"
                sx = x + dx if lside == "right" else x - dx
                self.text(sx, y - (9 if value else 0), label, size=17, anchor=anc, weight="bold", color=color)
                if value:
                    self.text(sx, y + 12, value, size=14, anchor=anc, color=color)
        else:
            self.rect(x - length / 2, y - width / 2, length, width, fill="#fff", stroke=color, sw=2.5)
            if label:
                self.text(x, y - width / 2 - (26 if value else 14), label, size=17, weight="bold", color=color)
                if value:
                    self.text(x, y - width / 2 - 10, value, size=14, color=color)
        return self

    def battery(self, x, y, vertical=True, plus_top=True, label=None, color=INK):
        """DC source centered (x,y). vertical: plates horizontal, + on top."""
        if vertical:
            yl = y - 6 if plus_top else y + 6
            ys = y + 6 if plus_top else y - 6
            self.line(x - 22, yl, x + 22, yl, w=3, color=color)
            self.line(x - 11, ys, x + 11, ys, w=6, color=color)
            # plus sign
            py = yl - 14 if plus_top else yl + 14
            self.text(x - 30, py, "+", size=16, color=RED, weight="bold")
            if label:
                self.text(x - 34, y + 2, label, size=15, anchor="end", weight="bold")
        else:
            self.line(x - 6, y - 22, x - 6, y + 22, w=3, color=color)
            self.line(x + 6, y - 11, x + 6, y + 11, w=6, color=color)
        return self

    def ac_source(self, x, y, r=22, color=INK):
        self.circle(x, y, r, fill="#fff", stroke=color, sw=2.5)
        self.path(f"M{x-13},{y} C{x-8},{y-14} {x-3},{y-14} {x},{y} S{x+8},{y+14} {x+13},{y}", color=color, w=2)
        return self

    def meter(self, x, y, ch, r=18, color=INK, fill="#fff"):
        self.circle(x, y, r, fill=fill, stroke=color, sw=2.5)
        self.text(x, y + 1, ch, size=18, weight="bold", color=color)
        return self

    def capacitor(self, x, y, vertical=True, gap=8, plate=24, color=INK):
        if vertical:  # plates horizontal
            self.line(x - plate, y - gap, x + plate, y - gap, w=3.5, color=color)
            self.line(x - plate, y + gap, x + plate, y + gap, w=3.5, color=color)
        else:
            self.line(x - gap, y - plate, x - gap, y + plate, w=3.5, color=color)
            self.line(x + gap, y - plate, x + gap, y + plate, w=3.5, color=color)
        return self

    def inductor(self, x, y, vertical=False, n=4, r=9, color=INK):
        """centered; horizontal bumps upward"""
        L = n * 2 * r
        if not vertical:
            x0 = x - L / 2
            d = f"M{x0},{y}"
            for i in range(n):
                d += f" a{r},{r} 0 0 1 {2*r},0"
            self.path(d, color=color, w=2.5)
        else:
            y0 = y - L / 2
            d = f"M{x},{y0}"
            for i in range(n):
                d += f" a{r},{r} 0 0 1 0,{2*r}"
            self.path(d, color=color, w=2.5)
        return self

    def gnd(self, x, y, color=INK):
        """JIS-like hatched ground: horizontal bar with slanted lines"""
        self.line(x - 18, y, x + 18, y, w=2.5, color=color)
        for dx in (-14, -2, 10):
            self.line(x + dx, y, x + dx - 8, y + 12, w=2, color=color)
        return self

    def dot(self, x, y, r=4, color=INK):
        return self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def varrow(self, x, y1, y2, label=None, color=INK, lside="right", size=15):
        """voltage arrow from y1 (low) to y2 (high) - JIS style arrow points to + side"""
        self.line(x, y1, x, y2, color=color, w=1.8, marker="ah")
        if label:
            anc = "start" if lside == "right" else "end"
            dx = 8 if lside == "right" else -8
            self.text(x + dx, (y1 + y2) / 2, label, size=size, anchor=anc, color=color, weight="bold")
        return self


def sine_path(x0, y0, width, amp, cycles=2.0, phase_deg=0.0, n=400):
    pts = []
    for i in range(n + 1):
        t = i / n
        ang = 2 * math.pi * cycles * t + math.radians(phase_deg)
        pts.append((x0 + width * t, y0 - amp * math.sin(ang)))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return d
