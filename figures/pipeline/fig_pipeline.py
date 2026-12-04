from icons import *

W, H = 1200, 800
B = []
add = B.append

# outer frame
add(rrect(10, 10, W - 20, H - 20, r=38, fill="#fffdf8", stroke="#f0b27a", sw=6))

# ------------------------------------------------------------ 1. data acquisition
add(hospital(40, 58, 0.9))
add(monitor(140, 52, 0.85))
add(tube(118, 112, 0.75, "#e8673c"))
add(tube(132, 112, 0.75, "#1aa87a"))
add(pill(92, 78, 0.75))
add(database(38, 150, 46, 58))
add(database(148, 150, 46, 58, top="#f2b134", body="#7a4a1d"))
add(f'<path d="M66,110 C66,130 61,130 61,150" fill="none" stroke="#5aa06a" stroke-width="1.6" stroke-dasharray="4 3"/>')
add(f'<path d="M165,100 C165,125 171,128 171,150" fill="none" stroke="#5a8fd0" stroke-width="1.6" stroke-dasharray="4 3"/>')
add(text(61, 228, "MIMIC-IV v3.1", 12.5, weight="bold"))
add(text(61, 243, "1 hospital", 12))
add(text(61, 257, "94,458 ICU stays", 12))
add(text(171, 228, "eICU-CRD v2.0", 12.5, weight="bold"))
add(text(171, 243, "208 hospitals", 12))
add(text(171, 257, "200,859 stays", 12))
add(text(118, 312, "DATA ACQUISITION", 17, weight="bold"))
add(chevrons(222, 160, 1.1))

# ------------------------------------------------------------ 2. preprocessing (chevron panel)
x0, y0, x1, y1 = 246, 42, 762, 268
add(f'<polygon points="{x0},{y0} {x1 - 28},{y0} {x1},{(y0 + y1) / 2} {x1 - 28},{y1} {x0},{y1} {x0 + 22},{(y0 + y1) / 2}" '
    f'fill="#e3f1e2" stroke="#86bf8a" stroke-width="2"/>')
# a: cohort and quality
add(rrect(272, 62, 148, 188, 10, "#fdf0d8", "#e0a84a", 1.4))
add(text(346, 84, "COHORT & QUALITY", 13.5, weight="bold", italic=True))
rows = [(True, "age ≥ 18 years"), (True, "ICU stay ≥ 24 h"), (False, "vital coverage < 50%"),
        (False, "data gap > 12 h"), (False, "implausible values"), (True, "split by patient")]
for i, (ok, t) in enumerate(rows):
    yy = 110 + i * 23
    add(check(282, yy, ok))
    add(text(298, yy, t, 13, anchor="start"))
# b: label
add(rrect(430, 62, 160, 188, 10, "#e7f0fb", "#5a8fd0", 1.4))
add(gear(572, 66, 15, "#2a8fd6"))
add(text(505, 84, "SEPSIS-3 LABEL", 13.5, weight="bold", italic=True))
add(text(440, 106, "Suspected infection", 13, anchor="start", weight="bold"))
add(text(440, 123, "MIMIC: antibiotic + culture\n(Seymour rule)\neICU: ≥ 2 antibiotic orders", 12.5, anchor="start", ls=15))
add(text(440, 182, "Organ dysfunction", 13, anchor="start", weight="bold"))
add(text(440, 199, "SOFA rise ≥ 2 in the\nwindow −48 h to +24 h", 12.5, anchor="start", ls=15))
add(text(510, 241, "septic: 31.5% | 14.4%", 12.5, fill="#a33", weight="bold"))
# c: features
add(rrect(600, 62, 132, 188, 10, "#e6f4f1", "#3aa597", 1.4))
add(text(666, 84, "FEATURES", 13.5, weight="bold", italic=True))
add(clock(622, 112, 11))
add(text(640, 109, "hourly grid,", 12.5, anchor="start"))
add(text(640, 123, "median/hour", 12.5, anchor="start"))
add(text(640, 137, "(urine: sum)", 11.5, anchor="start", italic=True))
add(text(610, 157, "Deep models:", 13, anchor="start", weight="bold"))
add(text(610, 172, "value, mask, Δt", 12.5, anchor="start"))
add(text(610, 194, "Classical models:", 13, anchor="start", weight="bold"))
add(text(610, 209, "9 summaries/var.", 12.5, anchor="start"))
add(text(610, 224, "63 or 234 features", 12.5, anchor="start"))
add(text(666, 244, "train-only fit", 12.5, italic=True, fill="#255"))
add(text(500, 300, "PREPROCESSING", 17, weight="bold"))
add(chevrons(788, 160, 1.1))

# ------------------------------------------------------------ 3. processed dataset
for k, (dx, dy, c) in enumerate([(-12, -10, "#e8673c"), (2, -18, "#2a78d6"), (16, -8, "#9b59b6"), (28, -20, "#1aa87a"),
                                 (-2, -30, "#f2b134"), (40, -6, "#e8673c"), (12, -34, "#2a78d6")]):
    add(f'<rect x="{850 + dx}" y="{80 + dy}" width="9" height="9" fill="{c}" fill-opacity="0.85"/>')
add(database(830, 92, 72, 92, top="#3fb6c6", body="#24476f"))
add(text(866, 205, "Hourly windows", 14, weight="bold"))
add(text(866, 222, "from ICU hour 5,", 12.5))
add(text(866, 237, "24 h look-back", 12.5))
add(text(866, 260, "MIMIC: 4.15 M | eICU: 8.5 M", 12.5))
add(text(866, 300, "PROCESSED DATASET", 17, weight="bold"))

# ------------------------------------------------------------ 4. experimental settings (parallelogram)
px, py, pw, ph = 988, 48, 182, 262
add(f'<polygon points="{px + 16},{py} {px + pw},{py} {px + pw - 16},{py + ph} {px},{py + ph}" '
    f'fill="#bfe6e3" stroke="#3aa597" stroke-width="2"/>')
add(magnifier(1118, 26, 0.9))
add(text(px + pw / 2, py + 24, "SETTINGS", 14, weight="bold", italic=True))
items = [("S1", "MIMIC-IV, 7 vitals"), ("S2", "MIMIC-IV, 26 variables"), ("S3", "eICU-CRD, 7 vitals"),
         ("S4", "transfer M→E, E→M")]
for i, (s, t) in enumerate(items):
    yy = py + 40 + i * 52
    add(rrect(px + 14 - i * 2.5, yy, 152, 40, 4, "#ffffff", "#3aa597", 1.2))
    add(text(px + 90 - i * 2.5, yy + 17, s, 13.5, weight="bold"))
    add(text(px + 90 - i * 2.5, yy + 33, t, 12.5))
add(path_arrow("M905,140 C950,140 950,140 985,140", "#555", 1.6, end=((985, 140), (960, 140))))

# ------------------------------------------------------------ 5. split
add(chevrons(866, 335, 1.0, direction="down"))
add(pie(880, 418, 46, [0.70, 0.15, 0.15], ["#2a78d6", "#f2b134", "#e8673c"]))
import math
for f, a in [("70%", 36), ("15%", 189), ("15%", 243)]:
    r = 46 * (0.45 if f == "70%" else 0.66)
    add(text(880 + r * math.cos(math.radians(a)), 418 + r * math.sin(math.radians(a)) + 5, f, 14 if f == "70%" else 11.5, weight="bold", fill="#fff"))
add(text(982, 392, "train / val / test", 13, anchor="start"))
add(text(982, 408, "split by patient", 13, anchor="start"))
add(text(982, 424, "(no leakage)", 13, anchor="start", italic=True))
add(text(880, 486, "DATA SPLIT", 15, weight="bold"))

# ------------------------------------------------------------ 6. models
mx, my, mw, mh = 742, 528, 430, 222
add(shadow_rect(mx, my, mw, mh, 16, "#fde3c8", "#333", 1.5))
add(rrect(mx + 12, my + 12, 196, 72, 2, "#fbe9df", "#333", 1))
add(text(mx + 110, my + 32, "BEDSIDE BASELINES", 13.5, weight="bold", italic=True))
add(text(mx + 110, my + 52, "SIRS, qSOFA, NEWS", 13, italic=True))
add(text(mx + 110, my + 70, "time-only LR", 13, italic=True))
add(rrect(mx + 12, my + 84, 196, 70, 2, "#dce9f8", "#333", 1))
add(text(mx + 110, my + 104, "CLASSICAL ML", 13.5, weight="bold", italic=True))
add(text(mx + 110, my + 124, "Logistic regression", 13, italic=True))
add(text(mx + 110, my + 142, "(C = 0.01)", 12.5, italic=True))
add(rrect(mx + 12, my + 154, 196, 56, 2, "#fdfbd7", "#333", 1))
add(text(mx + 110, my + 174, "DEEP LEARNING", 13.5, weight="bold", italic=True))
add(text(mx + 110, my + 194, "GRU-D, dilated 1D-CNN", 13, italic=True))
add(rrect(mx + 208, my + 12, 210, 198, 2, "#fdf0d8", "#333", 1))
add(text(mx + 313, my + 32, "TREE ENSEMBLES", 13.5, weight="bold", italic=True))
add(text(mx + 313, my + 54, "Random forest", 13, italic=True))
add(text(mx + 313, my + 70, "(300 trees)", 12.5, italic=True))
add(text(mx + 313, my + 94, "XGBoost", 13, italic=True))
add(text(mx + 313, my + 110, "(early stopping)", 12.5, italic=True))
add(text(mx + 313, my + 140, "Horizons", 13, weight="bold"))
add(text(mx + 313, my + 157, "3, 6, 12, 24 h", 13))
add(text(mx + 313, my + 182, "tuned on validation", 12.5, italic=True))
add(text(mx + 313, my + 197, "AUPRC (6 h)", 12.5, italic=True))
add(text(mx + mw / 2, my + mh + 24, "PREDICTION MODELS", 16, weight="bold"))
add(network(1050, 438, 0.85))
add(gear(1103, 500, 13, "#e8673c"))
add(path_arrow("M934,430 C980,470 1010,470 1010,522", "#333", 1.5, end=((1010, 524), (1010, 500))))
add(path_arrow("M1079,312 L1110,430", "#3aa597", 1.4, end=((1110, 430), (1102, 400))))

# ------------------------------------------------------------ 7. evaluation
add(chevrons(716, 640, 1.0, direction="left"))
ex, ey, ew, eh = 470, 386, 222, 334
add(shadow_rect(ex, ey, ew, eh, 14, "#f4f1fb", "#6c5fa8", 1.5))
# small ROC icon
add(f'<rect x="{ex + 22}" y="{ey + 16}" width="62" height="56" fill="#fff" stroke="#555" stroke-width="1.2"/>')
add(f'<line x1="{ex + 22}" y1="{ey + 72}" x2="{ex + 84}" y2="{ey + 16}" stroke="#aaa" stroke-dasharray="3 3"/>')
add(f'<path d="M{ex + 22},{ey + 72} C{ex + 28},{ey + 34} {ex + 46},{ey + 22} {ex + 84},{ey + 17}" fill="none" stroke="#2a78d6" stroke-width="2.4"/>')
add(f'<path d="M{ex + 22},{ey + 72} C{ex + 34},{ey + 46} {ex + 54},{ey + 32} {ex + 84},{ey + 20}" fill="none" stroke="#e8673c" stroke-width="2"/>')
add(bars(ex + 110, ey + 24, 1.25))
ev = [("Discrimination", "AUROC, AUPRC with 500\nstay-bootstrap 95% CIs"),
      ("Statistics", "paired tests, Holm correction"),
      ("Time control", "day 1 to 3 and\ntime-matched AUROC"),
      ("Calibration", "ECE, slope, ratio, Brier"),
      ("Alarms", "80% stay sensitivity, PPV,\nfalse-alarm rate, lead time"),
      ]
yy = ey + 100
for h, t in ev:
    add(text(ex + 14, yy, h, 13, anchor="start", weight="bold"))
    add(text(ex + 14, yy + 15, t, 12.5, anchor="start", ls=14.5))
    yy += 15 + 14.5 * (t.count("\n") + 1) + 9
add(text(ex + ew / 2, ey + eh + 26, "EVALUATION", 16, weight="bold"))

# ------------------------------------------------------------ 8. explainability and audit
add(chevrons(446, 560, 1.0, direction="left"))
fx, fy, fw, fh = 32, 384, 392, 334
add(rrect(fx, fy, fw, fh, 4, "#ffffff", "#1f3fd1", 5))
add(rrect(fx + 14, fy + 14, 176, fh - 28, 14, "#cdeef1", "#7fc7cf", 1.2))
add(rrect(fx + 200, fy + 14, 178, fh - 28, 14, "#efe9f7", "#b7a7d6", 1.2))
add(magnifier(fx + 100, fy + 28, 1.05))
add(bars(fx + 38, fy + 34, 1.0))
add(text(fx + 102, fy + 104, "EXPLAINABLE AI", 13.5, weight="bold", italic=True))
xa = ["TreeSHAP (trees)", "SHAP (LR)", "Integrated Gradients", "(GRU-D, 1D-CNN)", "Permutation (all)",
      "PDP / ICE curves", "LIME, counterfactuals", "risk case cards"]
for i, t in enumerate(xa):
    add(text(fx + 102, fy + 128 + i * 20, t, 13, italic=(i == 3)))
add(network(fx + 248, fy + 30, 0.85))
add(text(fx + 289, fy + 104, "AUDIT", 13.5, weight="bold", italic=True))
au = ["SOFA and timing share", "deletion faithfulness", "cross-model and", "cross-hospital agreement",
      "ablation: no SOFA,", "no timing, both", "label sensitivity", "transfer SHAP shift"]
for i, t in enumerate(au):
    add(text(fx + 289, fy + 128 + i * 20, t, 13))
add(text(fx + fw / 2, fy + fh + 28, "MODEL REASONING AND AUDIT", 16, weight="bold"))

open("fig_pipeline_journal.svg", "w").write(svg(W, H, "\n".join(B)))
print("ok")
