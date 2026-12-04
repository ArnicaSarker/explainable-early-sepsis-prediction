"""Simple Gantt chart as a draw.io file (plus an SVG preview drawn from the same shapes)."""
from xml.sax.saxutils import escape

phases = [
    ("Planning", "#4f81bd", [
        ("Problem formulation and scope", (1, 2), (1, 2)),
        ("Literature review and gaps", (2, 4), (2, 4)),
        ("Dataset access and study", (4, 5), (4, 5)),
        ("Methodology design and pre-defense", (5, 6), (5, 7))]),
    ("Data engineering", "#2e9e8f", [
        ("Preprocessing (MIMIC-IV, eICU-CRD)", (6, 7), (6, 9)),
        ("Feature engineering and windows", (7, 8), (8, 9))]),
    ("Modelling and evaluation", "#e8833a", [
        ("Model development and training", (8, 9), (9, 10)),
        ("Label audit and full re-run (v2)", None, (10, 10)),
        ("Cross-dataset validation", (9, 10), (10, 11))]),
    ("Explainability and reporting", "#8e6bbf", [
        ("XAI analysis and audit", (10, 11), (10, 11)),
        ("Local hospital pilot (conditional)", (10, 12), None),
        ("Final metrics, prototype and report", (11, 12), (11, 12))]),
]
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
milestones = [(6.5, "Pre-defense"), (9.15, "Label audit"), (11.7, "Final defense")]

FONT = "Times New Roman"
LX, GX, MW, RH, TOP = 10, 360, 46, 36, 10      # label x, grid x, month width, row height, top
mx = lambda m: GX + (m - 1) * MW                 # left edge of month m (1..12)

shapes = []   # (kind, x, y, w, h, text, style-dict)
def rect(x, y, w, h, fill, stroke="none", text="", **kw):
    shapes.append(("rect", x, y, w, h, text, dict(fill=fill, stroke=stroke, **kw)))
def label(x, y, w, h, text, size=12, bold=False, align="left", color="#1a1a1a"):
    shapes.append(("text", x, y, w, h, text, dict(size=size, bold=bold, align=align, color=color)))
def line(x1, y1, x2, y2, color, dash=False, width=1):
    shapes.append(("line", x1, y1, x2, y2, "", dict(color=color, dash=dash, width=width)))
def diamond(cx, cy, s, color):
    shapes.append(("diamond", cx - s / 2, cy - s / 2, s, s, "", dict(fill=color)))

# month header
y = TOP
for i, m in enumerate(months):
    rect(mx(i + 1), y, MW, 30, "#3b4a5e", "#ffffff", m, fontcolor="#ffffff", size=17, bold=True)
y += 30 + 6
rows_top = y
nrows = sum(1 + len(a) for _, _, a in phases)
grid_h = nrows * RH
# light month grid
for i in range(13):
    line(mx(1) + i * MW, rows_top, mx(1) + i * MW, rows_top + grid_h, "#d9dde3")
line(mx(1), rows_top + grid_h, mx(13), rows_top + grid_h, "#d9dde3")

for ph, col, acts in phases:
    label(LX, y, 340, RH, ph, size=20, bold=True, color=col)
    y += RH
    for name, P, A in acts:
        label(LX + 14, y, 336, RH, name, size=18)
        if P:
            rect(mx(P[0]) + 2, y + 7, (P[1] - P[0] + 1) * MW - 4, 9, col, opacity=35)
        if A:
            rect(mx(A[0]) + 2, y + 17, (A[1] - A[0] + 1) * MW - 4, 13, col)
        y += RH

# milestones
for m, name in milestones:
    x = GX + m * MW
    line(x, rows_top, x, y + 8, "#b3261e", dash=True)
    diamond(x, y + 18, 15, "#b3261e")
    label(x - 70, y + 28, 140, 22, name, size=16, align="center", color="#b3261e")

# legend
ly = y + 66
lx = GX - 20
rect(lx, ly + 7, 30, 9, "#666666", opacity=35); label(lx + 38, ly, 150, 22, "planned", size=16)
rect(lx + 140, ly + 5, 30, 13, "#666666");     label(lx + 178, ly, 150, 22, "actual", size=16)
diamond(lx + 270, ly + 11, 14, "#b3261e");       label(lx + 284, ly, 150, 22, "milestone", size=16)
W, H = mx(13) + 50, ly + 30

# ---------------- draw.io XML
cells, k = [], 2
def nid():
    global k; k += 1; return f"c{k}"
for kind, x, y_, w, h, t, s in shapes:
    if kind == "rect":
        st = (f"rounded=0;whiteSpace=wrap;html=1;fillColor={s['fill']};strokeColor={s['stroke']};"
              f"fontFamily={FONT};fontSize={s.get('size', 12)};fontColor={s.get('fontcolor', '#1a1a1a')};"
              f"fontStyle={1 if s.get('bold') else 0};opacity={s.get('opacity', 100)};")
        cells.append(f'<mxCell id="{nid()}" value="{escape(t)}" style="{st}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y_}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    elif kind == "text":
        st = (f"text;html=1;align={s['align']};verticalAlign=middle;fontFamily={FONT};fontSize={s['size']};"
              f"fontColor={s['color']};fontStyle={1 if s['bold'] else 0};strokeColor=none;fillColor=none;")
        cells.append(f'<mxCell id="{nid()}" value="{escape(t)}" style="{st}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y_}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    elif kind == "diamond":
        st = f"rhombus;whiteSpace=wrap;html=1;fillColor={s['fill']};strokeColor=none;"
        cells.append(f'<mxCell id="{nid()}" value="" style="{st}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y_}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    else:
        x1, y1, x2, y2 = x, y_, w, h
        st = (f"endArrow=none;html=1;strokeColor={s['color']};strokeWidth={s['width']};"
              f"{'dashed=1;dashPattern=4 3;' if s['dash'] else ''}")
        cells.append(f'<mxCell id="{nid()}" value="" style="{st}" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
                     f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')
xml = ('<mxfile host="app.diagrams.net"><diagram name="Gantt" id="gantt">'
       f'<mxGraphModel dx="{W}" dy="{H}" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
       f'fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0"><root>'
       '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
open("project_gantt.drawio", "w").write(xml)

# ---------------- SVG preview
out = []
for kind, x, y_, w, h, t, s in shapes:
    if kind == "rect":
        out.append(f'<rect x="{x}" y="{y_}" width="{w}" height="{h}" fill="{s["fill"]}" fill-opacity="{s.get("opacity", 100) / 100}" stroke="{s["stroke"]}"/>')
        if t:
            out.append(f'<text x="{x + w / 2}" y="{y_ + h / 2 + s.get("size",12)*0.35}" text-anchor="middle" font-family="{FONT}, Liberation Serif" font-size="{s.get("size", 12)}" font-weight="{"bold" if s.get("bold") else "normal"}" fill="{s.get("fontcolor", "#1a1a1a")}">{escape(t)}</text>')
    elif kind == "text":
        anc = {"left": ("start", x + 2), "center": ("middle", x + w / 2)}[s["align"]]
        out.append(f'<text x="{anc[1]}" y="{y_ + h / 2 + s["size"]*0.35}" text-anchor="{anc[0]}" font-family="{FONT}, Liberation Serif" font-size="{s["size"]}" font-weight="{"bold" if s["bold"] else "normal"}" fill="{s["color"]}">{escape(t)}</text>')
    elif kind == "diamond":
        cx, cy = x + w / 2, y_ + h / 2
        out.append(f'<polygon points="{cx},{y_} {x + w},{cy} {cx},{y_ + h} {x},{cy}" fill="{s["fill"]}"/>')
    else:
        out.append(f'<line x1="{x}" y1="{y_}" x2="{w}" y2="{h}" stroke="{s["color"]}" stroke-width="{s["width"]}"{" stroke-dasharray=\"4 3\"" if s["dash"] else ""}/>')
open("project_gantt_preview.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="white"/>' + "".join(out) + "</svg>")
print(W, H, len(cells))
