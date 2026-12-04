"""Tiny SVG technical-drawing helper (units: mm, A3 landscape 420x297)."""
import math

FONT = "NanumGothic, 'Nanum Gothic', sans-serif"


class Sheet:
    def __init__(self, w=420, h=297):
        self.w, self.h = w, h
        self.el = []
        self.defs = []
        self.nclip = 0

    # ---------- primitives ----------
    def add(self, s):
        self.el.append(s)

    def line(self, x1, y1, x2, y2, cls="thin"):
        self.add(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" class="{cls}"/>')

    def poly(self, pts, cls="thick", close=True, fill="none"):
        d = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        self.add(f'<{tag} points="{d}" class="{cls}" fill="{fill}"/>')

    def rect(self, x, y, w, h, cls="thin", fill="none"):
        self.add(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" class="{cls}" fill="{fill}"/>')

    def circle(self, cx, cy, r, cls="thick", fill="none"):
        self.add(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r:.3f}" class="{cls}" fill="{fill}"/>')

    def arc(self, cx, cy, r, a1, a2, cls="thin"):
        """Arc from angle a1 to a2 (deg, CCW, math convention, y up)."""
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy - r * math.sin(math.radians(a1))
        x2, y2 = cx + r * math.cos(math.radians(a2)), cy - r * math.sin(math.radians(a2))
        large = 1 if (a2 - a1) % 360 > 180 else 0
        self.add(f'<path d="M{x1:.3f},{y1:.3f} A{r:.3f},{r:.3f} 0 {large} 0 {x2:.3f},{y2:.3f}" class="{cls}" fill="none"/>')

    def text(self, x, y, s, size=3.5, anchor="start", rot=0, weight="normal", cls=""):
        tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ""
        self.add(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" text-anchor="{anchor}" '
                 f'font-weight="{weight}" class="{cls}"{tr}>{s}</text>')

    def hatch(self, polys):
        """Hatch (45 deg) the union of polygons given in page coords."""
        self.nclip += 1
        cid = f"clip{self.nclip}"
        d = " ".join("M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in p) + " Z" for p in polys)
        self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
        self.add(f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="url(#hatch)" clip-path="url(#{cid})"/>')
        for p in polys:
            self.poly(p, "thick")

    # ---------- annotation ----------
    def arrow(self, x, y, ang, L=2.8, W=0.9):
        """Filled arrowhead, tip at (x,y), pointing in direction ang (deg, page coords: 0=right, 90=down)."""
        a = math.radians(ang)
        bx, by = x - L * math.cos(a), y - L * math.sin(a)
        px, py = -math.sin(a) * W / 2, math.cos(a) * W / 2
        self.add(f'<polygon points="{x:.3f},{y:.3f} {bx+px:.3f},{by+py:.3f} {bx-px:.3f},{by-py:.3f}" class="arrowhead"/>')

    def dimtext(self, x, y, main, tol=None, rot=0, size=3.5, anchor="middle"):
        """Dimension text; tol = ('+0.025','0') stacked or a plain suffix string."""
        tw = 0.62 * size * len(main)
        if isinstance(tol, tuple):
            ts = size * 0.62
            tolw = 0.62 * ts * max(len(tol[0]), len(tol[1])) + 0.6
        else:
            tolw = 0
        total = tw + tolw
        x0 = {"middle": -total / 2, "start": 0, "end": -total}[anchor]
        g = [f'<g transform="translate({x:.3f} {y:.3f}) rotate({rot})">']
        g.append(f'<text x="{x0:.3f}" y="0" font-size="{size}">{main}</text>')
        if isinstance(tol, tuple):
            g.append(f'<text x="{x0+tw+0.5:.3f}" y="{-size*0.45:.3f}" font-size="{ts:.2f}">{tol[0]}</text>')
            g.append(f'<text x="{x0+tw+0.5:.3f}" y="{size*0.2:.3f}" font-size="{ts:.2f}">{tol[1]}</text>')
        g.append("</g>")
        self.add("".join(g))
        return total

    def dim_h(self, x1, y1, x2, y2, yd, main, tol=None, text_dx=0, outside=None):
        gap, over = 1.0, 2.0
        for x, y in ((x1, y1), (x2, y2)):
            s = 1 if yd > y else -1
            self.line(x, y + s * gap, x, yd + s * over)
        if x1 > x2:
            x1, x2 = x2, x1
        out = outside if outside is not None else (x2 - x1) < 9
        if out:
            self.line(x1 - 7, yd, x2 + 7, yd)
            self.arrow(x1, yd, 0)
            self.arrow(x2, yd, 180)
        else:
            self.line(x1, yd, x2, yd)
            self.arrow(x1, yd, 180)
            self.arrow(x2, yd, 0)
        self.dimtext((x1 + x2) / 2 + text_dx, yd - 1.0, main, tol)

    def dim_v(self, x1, y1, x2, y2, xd, main, tol=None, text_dy=0, outside=None):
        gap, over = 1.0, 2.0
        for x, y in ((x1, y1), (x2, y2)):
            s = 1 if xd > x else -1
            self.line(x + s * gap, y, xd + s * over, y)
        if y1 > y2:
            y1, y2 = y2, y1
        out = outside if outside is not None else (y2 - y1) < 9
        if out:
            self.line(xd, y1 - 7, xd, y2 + 7)
            self.arrow(xd, y1, 90)
            self.arrow(xd, y2, 270)
        else:
            self.line(xd, y1, xd, y2)
            self.arrow(xd, y1, 270)
            self.arrow(xd, y2, 90)
        self.dimtext(xd - 1.0, (y1 + y2) / 2 + text_dy, main, tol, rot=-90)

    def leader(self, pts, label, size=3.5, arrow=True, below=None):
        """pts[0] = arrow tip; last segment horizontal shelf; label(s) above shelf."""
        if arrow:
            (x0, y0), (x1, y1) = pts[0], pts[1]
            self.arrow(x0, y0, math.degrees(math.atan2(y0 - y1, x0 - x1)))
        else:
            self.circle(pts[0][0], pts[0][1], 0.5, "thin", fill="#000")
        lines = label if isinstance(label, list) else [label]
        width = max(0.62 * size * len(s) for s in lines) + 1
        xa, ya = pts[-1]
        xb = pts[-2][0]
        right = xa >= xb
        xe = xa + width if right else xa - width
        self.poly(list(pts) + [(xe, ya)], "thin", close=False)
        tx = xa + 0.5 if right else xe + 0.5
        for i, s in enumerate(reversed(lines)):
            self.text(tx, ya - 1.0 - i * (size + 1.2), s, size)
        if below:
            return (tx, ya + 1.2, xe)
        return (tx, ya, xe)

    # GD&T ------------------------------------------------------------
    def _gsym(self, kind, cx, cy, h):
        r = h * 0.28
        if kind == "position":
            self.circle(cx, cy, r, "gsym")
            self.line(cx - r * 1.5, cy, cx + r * 1.5, cy, "gsym")
            self.line(cx, cy - r * 1.5, cx, cy + r * 1.5, "gsym")
        elif kind == "perp":
            self.line(cx - r * 1.3, cy + r * 1.2, cx + r * 1.3, cy + r * 1.2, "gsym")
            self.line(cx, cy + r * 1.2, cx, cy - r * 1.4, "gsym")
        elif kind == "parallel":
            for dx in (-r * 0.6, r * 0.6):
                self.line(cx + dx - r * 0.5, cy + r * 1.3, cx + dx + r * 0.5, cy - r * 1.3, "gsym")
        elif kind == "coax":
            self.circle(cx, cy, r * 1.25, "gsym")
            self.circle(cx, cy, r * 0.65, "gsym")
        elif kind == "flat":
            s = r * 1.3
            self.poly([(cx - s, cy + s * 0.55), (cx + s * 0.55, cy + s * 0.55),
                       (cx + s, cy - s * 0.55), (cx - s * 0.55, cy - s * 0.55)], "gsym")
        elif kind == "runout":
            self.line(cx - r, cy + r * 1.2, cx + r * 0.6, cy - r * 1.0, "gsym")
            self.arrow(cx + r * 0.9, cy - r * 1.35, -50, L=1.6, W=1.0)

    def fcf(self, x, y, kind, tol, datums=(), h=6.0, size=3.3):
        """Feature control frame, top-left at (x,y). Returns (x_right, y_mid)."""
        cells = [("sym", h)]
        cells.append(("tol", 0.62 * size * len(tol) + 3))
        for d in datums:
            cells.append(("d" + d, h))
        cx = x
        for kind_, w in cells:
            self.rect(cx, y, w, h, "frame")
            if kind_ == "sym":
                self._gsym(kind, cx + w / 2, y + h / 2, h)
            elif kind_ == "tol":
                self.text(cx + w / 2, y + h / 2 + size * 0.36, tol, size, anchor="middle")
            else:
                self.text(cx + w / 2, y + h / 2 + size * 0.36, kind_[1:], size, anchor="middle")
            cx += w
        return cx, y + h / 2

    def datum(self, x, y, letter, ang, L=7, h=5.5):
        """Datum feature symbol: filled triangle base on the surface at (x,y), box at distance L in direction ang."""
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        t = 1.8
        self.add(f'<polygon points="{x+px*t:.3f},{y+py*t:.3f} {x-px*t:.3f},{y-py*t:.3f} '
                 f'{x+ux*t*1.4:.3f},{y+uy*t*1.4:.3f}" fill="#000"/>')
        bx, by = x + ux * L, y + uy * L
        self.line(x + ux * t, y + uy * t, bx, by, "thin")
        cx, cy = bx + ux * h / 2, by + uy * h / 2
        self.rect(cx - h / 2, cy - h / 2, h, h, "frame")
        self.text(cx, cy + 1.25, letter, 3.5, anchor="middle")

    def surf(self, x, y, ra, rot=0):
        """Machined surface-texture symbol, tip at (x,y) touching surface below it (rot rotates around tip)."""
        h = 3.6
        pts = f"{x-h*0.58:.3f},{y-h:.3f} {x:.3f},{y:.3f} {x+h*1.15:.3f},{y-h*2:.3f}"
        tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ""
        self.add(f'<g{tr}><polyline points="{pts}" class="gsym" fill="none"/>'
                 f'<line x1="{x-h*0.58:.3f}" y1="{y-h:.3f}" x2="{x+h*0.58:.3f}" y2="{y-h:.3f}" class="gsym"/>'
                 f'<line x1="{x+h*1.15:.3f}" y1="{y-h*2:.3f}" x2="{x+h*1.15+7:.3f}" y2="{y-h*2:.3f}" class="gsym"/>'
                 f'<text x="{x+h*1.15+0.3:.3f}" y="{y-h*2-0.8:.3f}" font-size="2.6">{ra}</text></g>')

    # ---------- frame ----------
    def border(self, title_rows, notes, notes_xy, sheet_label):
        W, H = self.w, self.h
        self.rect(10, 10, W - 20, H - 20, "border")
        # centering marks
        for x, y, x2, y2 in ((W / 2, 5, W / 2, 10), (W / 2, H - 10, W / 2, H - 5),
                             (5, H / 2, 10, H / 2), (W - 10, H / 2, W - 5, H / 2)):
            self.line(x, y, x2, y2, "border")
        # title block 180 x 40
        tx, ty, tw, th = W - 10 - 180, H - 10 - 40, 180, 40
        self.rect(tx, ty, tw, th, "border")
        rows = 5
        rh = th / rows
        for i in range(1, rows):
            self.line(tx, ty + i * rh, tx + tw, ty + i * rh, "thin")
        cols = [0, 22, 90, 112, 180]
        for c in cols[1:-1]:
            self.line(tx + c, ty, tx + c, ty + th, "thin")
        for i, (k1, v1, k2, v2) in enumerate(title_rows):
            yy = ty + i * rh + rh / 2 + 1.2
            self.text(tx + 11, yy, k1, 3.0, "middle")
            self.text(tx + 24, yy, v1, 3.4, "start", weight="bold" if i == 0 else "normal")
            self.text(tx + 101, yy, k2, 3.0, "middle")
            self.text(tx + 114, yy, v2, 3.2)
        # notes
        nx, ny = notes_xy
        self.text(nx, ny, "주 기 (NOTES)", 4.0, weight="bold")
        for i, n in enumerate(notes):
            self.text(nx, ny + 7 + i * 5.6, n, 3.3)
        self.text(15, 17, sheet_label, 3.0)

    def svg(self):
        style = f"""
        text {{ font-family: {FONT}; fill:#000; }}
        .thick {{ stroke:#000; stroke-width:0.5; stroke-linejoin:round; }}
        .thin {{ stroke:#000; stroke-width:0.18; }}
        .hidden {{ stroke:#000; stroke-width:0.3; stroke-dasharray:2.5 1.2; fill:none; }}
        .center {{ stroke:#000; stroke-width:0.18; stroke-dasharray:9 1.5 1.5 1.5; fill:none; }}
        .cut {{ stroke:#000; stroke-width:0.6; fill:none; }}
        .frame {{ stroke:#000; stroke-width:0.25; fill:#fff; }}
        .gsym {{ stroke:#000; stroke-width:0.25; fill:none; }}
        .border {{ stroke:#000; stroke-width:0.7; fill:none; }}
        .arrowhead {{ fill:#000; stroke:none; }}
        .bg {{ stroke:#fff; stroke-width:1.4; paint-order:stroke; }}
        """
        defs = ('<pattern id="hatch" width="2.2" height="2.2" patternUnits="userSpaceOnUse" '
                'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="2.2" stroke="#000" stroke-width="0.15"/></pattern>'
                + "".join(self.defs))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
                f'viewBox="0 0 {self.w} {self.h}"><style>{style}</style><defs>{defs}</defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>' + "\n".join(self.el) + "</svg>")
