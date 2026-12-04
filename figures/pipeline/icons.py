"""Small SVG drawing helpers and flat icons for the journal-style pipeline figures."""
FONT = "Times New Roman, Liberation Serif, serif"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=12, anchor="middle", weight="normal", fill="#1a1a1a", italic=False, ls=None):
    """Multi-line text; lines separated by \n."""
    lines = s.split("\n")
    ls = ls or size * 1.18
    st = ' font-style="italic"' if italic else ""
    out = []
    for i, ln in enumerate(lines):
        out.append(f'<text x="{x}" y="{y + i * ls:.1f}" font-family="{FONT}" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}"{st}>{esc(ln)}</text>')
    return "\n".join(out)


def rrect(x, y, w, h, r=10, fill="#fff", stroke="#333", sw=1.2, dash=None, opacity=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" fill-opacity="{opacity}"{d}/>')


def shadow_rect(x, y, w, h, r=10, fill="#fff", stroke="#333", sw=1.2):
    return (f'<rect x="{x + 3}" y="{y + 3}" width="{w}" height="{h}" rx="{r}" fill="#000" fill-opacity="0.10"/>'
            + rrect(x, y, w, h, r, fill, stroke, sw))


def chevrons(x, y, s=1.0, color="#4a7fc1", direction="right"):
    """Double chevron '>>' centred at x, y."""
    def one(cx):
        pts = [(-9, -11), (-1, -11), (9, 0), (-1, 11), (-9, 11), (1, 0)]
        if direction == "left":
            pts = [(-a, b) for a, b in pts]
        if direction == "down":
            pts = [(b, a) for a, b in pts]
        if direction == "up":
            pts = [(b, -a) for a, b in pts]
        return " ".join(f"{cx[0] + a * s:.1f},{cx[1] + b * s:.1f}" for a, b in pts)
    if direction in ("right", "left"):
        c1, c2 = (x - 7 * s, y), (x + 7 * s, y)
    else:
        c1, c2 = (x, y - 7 * s), (x, y + 7 * s)
    return (f'<polygon points="{one(c1)}" fill="{color}" fill-opacity="0.55"/>'
            f'<polygon points="{one(c2)}" fill="{color}"/>')


def arrow(x1, y1, x2, y2, color="#333", sw=1.6, head=8):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - head * math.cos(a - 0.4), y2 - head * math.sin(a - 0.4)
    hx2, hy2 = x2 - head * math.cos(a + 0.4), y2 - head * math.sin(a + 0.4)
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2 - 0.6 * head * math.cos(a):.1f}" y2="{y2 - 0.6 * head * math.sin(a):.1f}" '
            f'stroke="{color}" stroke-width="{sw}"/>'
            f'<polygon points="{x2},{y2} {hx1:.1f},{hy1:.1f} {hx2:.1f},{hy2:.1f}" fill="{color}"/>')


def path_arrow(d, color="#333", sw=1.6, end=None):
    s = f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"/>'
    if end:
        (x2, y2), (x1, y1) = end
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        h = 8
        s += (f'<polygon points="{x2},{y2} {x2 - h * math.cos(a - 0.4):.1f},{y2 - h * math.sin(a - 0.4):.1f} '
              f'{x2 - h * math.cos(a + 0.4):.1f},{y2 - h * math.sin(a + 0.4):.1f}" fill="{color}"/>')
    return s


# ------------------------------------------------------------------ icons
def database(x, y, w=60, h=70, top="#3fb6c6", body="#2a4f7a", bands=3):
    """Stacked cylinder; (x, y) is the top-left of the bounding box."""
    ry = w * 0.18
    seg = (h - 2 * ry) / bands
    out = []
    for i in reversed(range(bands)):
        yy = y + ry + i * seg
        col = body
        out.append(f'<path d="M{x},{yy} v{seg - 3:.1f} a{w / 2},{ry} 0 0 0 {w},0 v{-(seg - 3):.1f}" fill="{col}"/>')
        out.append(f'<ellipse cx="{x + w / 2}" cy="{yy}" rx="{w / 2}" ry="{ry}" fill="{top if i == 0 else "#5b7fa8"}"/>')
        if i:
            out.append(f'<path d="M{x},{yy} a{w / 2},{ry} 0 0 0 {w},0" fill="none" stroke="#fff" stroke-width="1.4"/>')
    out.append(f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="{top}"/>')
    out.append(f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2 - 6}" ry="{ry - 3}" fill="#ffffff" fill-opacity="0.25"/>')
    return "\n".join(out)


def hospital(x, y, s=1.0, col="#d9534f"):
    def p(a, b):
        return f"{x + a * s:.1f},{y + b * s:.1f}"
    return (f'<rect x="{x}" y="{y + 18 * s}" width="{56 * s}" height="{34 * s}" fill="{col}"/>'
            f'<polygon points="{p(-4, 18)} {p(28, 2)} {p(60, 18)}" fill="#a83c38"/>'
            f'<rect x="{x + 20 * s}" y="{y + 34 * s}" width="{16 * s}" height="{18 * s}" fill="#fff"/>'
            + "".join(f'<rect x="{x + (6 + 36 * k) * s}" y="{y + 24 * s}" width="{9 * s}" height="{8 * s}" fill="#fff"/>' for k in (0, 1))
            + f'<rect x="{x + 25 * s}" y="{y + 7 * s}" width="{6 * s}" height="{14 * s}" fill="#fff"/>'
            f'<rect x="{x + 21 * s}" y="{y + 11 * s}" width="{14 * s}" height="{6 * s}" fill="#fff"/>')


def monitor(x, y, s=1.0, col="#2a78d6"):
    return (f'<rect x="{x}" y="{y}" width="{54 * s}" height="{38 * s}" rx="{4 * s}" fill="#fff" stroke="{col}" stroke-width="{2.5 * s}"/>'
            f'<polyline points="{x + 5 * s},{y + 21 * s} {x + 16 * s},{y + 21 * s} {x + 21 * s},{y + 9 * s} {x + 27 * s},{y + 31 * s} '
            f'{x + 32 * s},{y + 17 * s} {x + 36 * s},{y + 21 * s} {x + 49 * s},{y + 21 * s}" fill="none" stroke="#e8673c" stroke-width="{2 * s}"/>'
            f'<rect x="{x + 22 * s}" y="{y + 38 * s}" width="{10 * s}" height="{6 * s}" fill="{col}"/>'
            f'<rect x="{x + 14 * s}" y="{y + 44 * s}" width="{26 * s}" height="{3 * s}" rx="1" fill="{col}"/>')


def tube(x, y, s=1.0, liquid="#1aa87a"):
    return (f'<rect x="{x}" y="{y}" width="{12 * s}" height="{40 * s}" rx="{6 * s}" fill="#fff" stroke="#555" stroke-width="{1.5 * s}"/>'
            f'<rect x="{x + 1.5 * s}" y="{y + 18 * s}" width="{9 * s}" height="{20 * s}" rx="{4.5 * s}" fill="{liquid}"/>'
            f'<rect x="{x - 2 * s}" y="{y - 3 * s}" width="{16 * s}" height="{5 * s}" rx="1.5" fill="#555"/>')


def clipboard(x, y, s=1.0, col="#2e9e5b"):
    out = [f'<rect x="{x}" y="{y}" width="{40 * s}" height="{50 * s}" rx="{4 * s}" fill="#fff" stroke="{col}" stroke-width="{3 * s}"/>',
           f'<rect x="{x + 12 * s}" y="{y - 4 * s}" width="{16 * s}" height="{8 * s}" rx="2" fill="{col}"/>']
    for k in range(4):
        yy = y + (13 + 9 * k) * s
        out.append(f'<polyline points="{x + 6 * s},{yy} {x + 8.5 * s},{yy + 2.5 * s} {x + 12 * s},{yy - 2 * s}" fill="none" stroke="#e8673c" stroke-width="{1.6 * s}"/>')
        out.append(f'<line x1="{x + 16 * s}" y1="{yy}" x2="{x + 34 * s}" y2="{yy}" stroke="#888" stroke-width="{1.6 * s}"/>')
    return "".join(out)


def gear(cx, cy, r=18, col="#2a8fd6"):
    import math
    pts = []
    n = 8
    for i in range(n * 2):
        a = math.pi * i / n
        rr = r if i % 2 == 0 else r * 0.78
        for d in (-0.16, 0.16):
            pts.append(f"{cx + rr * math.cos(a + d):.1f},{cy + rr * math.sin(a + d):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{col}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.36}" fill="#fff"/>')


def funnel(x, y, s=1.0, col="#7a8fa6"):
    return (f'<polygon points="{x},{y} {x + 50 * s},{y} {x + 31 * s},{y + 24 * s} {x + 31 * s},{y + 42 * s} '
            f'{x + 19 * s},{y + 48 * s} {x + 19 * s},{y + 24 * s}" fill="{col}"/>'
            f'<ellipse cx="{x + 25 * s}" cy="{y}" rx="{25 * s}" ry="{5 * s}" fill="#b9c6d3"/>')


def pie(cx, cy, r, parts, cols):
    import math
    out, a0 = [], -math.pi / 2
    for f, c in zip(parts, cols):
        a1 = a0 + 2 * math.pi * f
        large = 1 if f > 0.5 else 0
        out.append(f'<path d="M{cx},{cy} L{cx + r * math.cos(a0):.1f},{cy + r * math.sin(a0):.1f} '
                   f'A{r},{r} 0 {large} 1 {cx + r * math.cos(a1):.1f},{cy + r * math.sin(a1):.1f} Z" fill="{c}" stroke="#fff" stroke-width="2"/>')
        a0 = a1
    return "".join(out)


def network(x, y, s=1.0):
    layers = [[0.2, 0.5, 0.8], [0.1, 0.37, 0.63, 0.9], [0.3, 0.7], [0.5]]
    cols = ["#e8673c", "#2a78d6", "#1aa87a", "#f2b134"]
    pos = [[(x + (8 + 26 * i) * s, y + v * 60 * s) for v in L] for i, L in enumerate(layers)]
    out = []
    for a, b in zip(pos[:-1], pos[1:]):
        for p in a:
            for q in b:
                out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#9aa5b1" stroke-width="{0.8 * s}"/>')
    for i, L in enumerate(pos):
        for p in L:
            out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{5 * s}" fill="{cols[i]}"/>')
    return "".join(out)


def bars(x, y, s=1.0, vals=(0.4, 0.7, 0.55, 0.9), cols=("#2a78d6", "#1aa87a", "#f2b134", "#e8673c")):
    out = [f'<line x1="{x}" y1="{y + 40 * s}" x2="{x + 52 * s}" y2="{y + 40 * s}" stroke="#555" stroke-width="1.4"/>']
    for i, (v, c) in enumerate(zip(vals, cols)):
        h = 38 * v * s
        out.append(f'<rect x="{x + (4 + 12 * i) * s}" y="{y + 40 * s - h:.1f}" width="{9 * s}" height="{h:.1f}" fill="{c}"/>')
    return "".join(out)


def magnifier(x, y, s=1.0, col="#555"):
    return (f'<circle cx="{x + 16 * s}" cy="{y + 16 * s}" r="{13 * s}" fill="#e8f2fc" fill-opacity="0.7" stroke="{col}" stroke-width="{3.5 * s}"/>'
            f'<line x1="{x + 26 * s}" y1="{y + 26 * s}" x2="{x + 40 * s}" y2="{y + 40 * s}" stroke="{col}" stroke-width="{6 * s}" stroke-linecap="round"/>')


def clock(cx, cy, r=16, col="#3f3fa0"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{col}" stroke-width="2.5"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r * 0.62}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx + r * 0.48}" y2="{cy + r * 0.2}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>')


def pill(x, y, s=1.0):
    return (f'<g transform="rotate(-35 {x + 18 * s} {y + 8 * s})">'
            f'<rect x="{x}" y="{y}" width="{36 * s}" height="{15 * s}" rx="{7.5 * s}" fill="#e8673c"/>'
            f'<rect x="{x + 18 * s}" y="{y}" width="{18 * s}" height="{15 * s}" rx="0" fill="#f5b993"/>'
            f'<rect x="{x + 22 * s}" y="{y}" width="{14 * s}" height="{15 * s}" rx="{7 * s}" fill="#f5b993"/></g>')


def petri(cx, cy, r=14):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * 0.45}" fill="#eaf6f0" stroke="#1aa87a" stroke-width="2"/>'
            f'<circle cx="{cx - 4}" cy="{cy}" r="2.2" fill="#e8673c"/><circle cx="{cx + 4}" cy="{cy - 1.5}" r="1.8" fill="#e8673c"/>'
            f'<circle cx="{cx + 1}" cy="{cy + 2}" r="1.5" fill="#e8673c"/>')


def check(x, y, ok=True, size=13):
    if ok:
        return f'<polyline points="{x},{y - 4} {x + 4},{y} {x + 11},{y - 9}" fill="none" stroke="#2e9e5b" stroke-width="2.6"/>'
    return (f'<line x1="{x + 1}" y1="{y - 9}" x2="{x + 10}" y2="{y}" stroke="#d9534f" stroke-width="2.6"/>'
            f'<line x1="{x + 10}" y1="{y - 9}" x2="{x + 1}" y2="{y}" stroke="#d9534f" stroke-width="2.6"/>')


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>\n{body}\n</svg>')
