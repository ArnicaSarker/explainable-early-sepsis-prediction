"""Preprocessing figures, one per database, laid out as two rows of four steps (portrait-friendly)."""
from icons import *

CW, GAP, X0 = 152, 22, 20
W = X0 * 2 + 4 * CW + 3 * GAP
cx = lambda j: X0 + j * (CW + GAP)
STEPS = ["1. Source data", "2. Cohort", "3. Suspected infection", "4. Sepsis-3 label",
         "5. Hourly grid & cleaning", "6. Quality & split", "7. Windows & features", "8. Modelling cohort"]


def icon(i, x, y, final_cols):
    c = x + CW / 2
    if i == 0:
        return database(c - 17, y, 34, 42)
    if i == 1:
        return funnel(c - 20, y + 4, 0.8)
    if i == 2:
        return pill(c - 34, y + 14, 0.7) + petri(c + 18, y + 22, 13)
    if i == 3:
        return (f'<path d="M{c},{y + 40} C{c - 30},{y + 20} {c - 18},{y - 2} {c},{y + 14} C{c + 18},{y - 2} {c + 30},{y + 20} {c},{y + 40} Z" fill="#e8673c"/>'
                f'<polyline points="{c - 17},{y + 20} {c - 7},{y + 20} {c - 3},{y + 11} {c + 3},{y + 29} {c + 7},{y + 20} {c + 17},{y + 20}" fill="none" stroke="#fff" stroke-width="2"/>')
    if i == 4:
        return clock(c, y + 21, 18)
    if i == 5:
        return pie(c, y + 21, 20, [0.7, 0.15, 0.15], ["#2a78d6", "#f2b134", "#e8673c"])
    if i == 6:
        return "".join(f'<rect x="{c - 30 + k * 9}" y="{y + 2 + k * 7}" width="32" height="8" rx="2" fill="#2a78d6" fill-opacity="{0.35 + k * 0.13:.2f}"/>' for k in range(5))
    return database(c - 17, y, 34, 42, top=final_cols[0], body=final_cols[1])


def card(x, y, h, head, lines, stroke):
    out = [shadow_rect(x, y, CW, h, 8, "#ffffff", stroke, 1.3),
           f'<path d="M{x},{y + 8} a8,8 0 0 1 8,-8 h{CW - 16} a8,8 0 0 1 8,8 v18 h-{CW} Z" fill="{stroke}"/>',
           text(x + CW / 2, y + 18, head, 13, weight="bold", fill="#fff")]
    yy = y + 44
    for ln in lines:
        st, s = "n", ln
        for p, k in (("**", "b"), ("__", "i"), ("!!", "r")):
            if ln.startswith(p):
                st, s = k, ln[2:]
        if s == "":
            yy += 6
            continue
        out.append(text(x + CW / 2, yy, s, 12.5, weight="bold" if st in "br" else "normal", italic=(st == "i"),
                        fill="#b3261e" if st == "r" else "#1a1a1a"))
        yy += 15
    return "\n".join(out)


def excl(x, y, lines, kind):
    col, fill, tc = {"x": ("#d9534f", "#fdeceb", "#7a1f1a"), "n": ("#3aa597", "#e6f4f1", "#1d4f49"),
                     "c": ("#7a6bb5", "#f1eefa", "#3b2f73")}[kind]
    out = [rrect(x + 4, y, CW - 8, 12 + 14.5 * len(lines), 6, fill, col, 1.2, dash=None if kind == "x" else "4 3"),
           f'<line x1="{x + CW / 2}" y1="{y - 12}" x2="{x + CW / 2}" y2="{y}" stroke="{col}" stroke-width="1.3" stroke-dasharray="3 2"/>']
    for k, ln in enumerate(lines):
        out.append(text(x + CW / 2, y + 15 + k * 14.5, ln, 12, fill=tc, weight="bold" if k == 0 else "normal"))
    return "\n".join(out)


def lane(_y, title, color, light, head, cards, exc):
    name = "fig_preproc_mimic" if title.startswith("A.") else "fig_preproc_eicu"
    title = title[4:]
    final_cols = ("#7fd1b0", "#1b7a57")
    B = []
    add = B.append
    CH, EX_OFF, ROWH = 140, 156, 322
    H = 54 + 2 * ROWH + 26
    add(rrect(6, 6, W - 12, H - 12, 16, light, color, 1.4, opacity=0.6))
    add(f'<path d="M6,22 a16,16 0 0 1 16,-16 h{W - 44} a16,16 0 0 1 16,16 v14 h-{W - 12} Z" fill="{color}"/>')
    add(text(W / 2, 27, title, 15.5, weight="bold", fill="#fff"))
    exd = {i: (ls, k) for i, ls, k in exc}
    for r in range(2):
        y0 = 54 + r * ROWH
        for j in range(4):
            i = r * 4 + j
            x = cx(j)
            add(icon(i, x, y0, final_cols))
            add(text(x + CW / 2, y0 + 60, STEPS[i], 13, weight="bold"))
            hd, ls = cards[i]
            add(card(x, y0 + 72, CH, hd, ls, color))
            if i in exd:
                add(excl(x, y0 + 72 + CH + 16, *exd[i]))
            if j < 3:
                add(arrow(x + CW + 3, y0 + 72 + CH / 2, x + CW + GAP - 3, y0 + 72 + CH / 2, "#555", 1.6, 7))
    # return connector from step 4 to step 5
    yc = 54 + ROWH - 13
    xr = cx(3) + CW + 10
    add(path_arrow(f"M{cx(3) + CW + 3},{54 + 72 + CH / 2} H{xr} V{yc} H{X0 - 8} V{54 + ROWH + 72 + CH / 2} H{X0 - 2}",
                   "#555", 1.6, end=((X0 - 1, 54 + ROWH + 72 + CH / 2), (X0 - 10, 54 + ROWH + 72 + CH / 2))))
    ly = H - 18
    add(rrect(40, ly - 11, 14, 12, 3, "#fdeceb", "#d9534f", 1.2)); add(text(60, ly, "excluded / removed", 12, anchor="start"))
    add(rrect(185, ly - 11, 14, 12, 3, "#f1eefa", "#7a6bb5", 1.2, dash="3 2")); add(text(205, ly, "check / note", 12, anchor="start"))
    if name.endswith("mimic"):
        add(rrect(295, ly - 11, 14, 12, 3, "#e6f4f1", "#3aa597", 1.2, dash="3 2")); add(text(315, ly, "harmonized branch", 12, anchor="start"))
    add(text(W - 40, ly, "red numbers: stays kept", 12, anchor="end", fill="#b3261e"))
    open(name + ".svg", "w").write(svg(W, H, "\n".join(B)))
    print("wrote", name, W, H)


exec(open("_mimic_data.txt").read())
exec(open("_eicu_data.txt").read())
