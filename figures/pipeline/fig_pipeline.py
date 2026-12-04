"""Overall pipeline figure: plain boxes and simple arrows, no icons."""
from icons import *

W, H = 1200, 800
B = []
add = B.append
AC, ASW, AH = "#555555", 1.5, 8          # arrow colour, width, head size
arr = lambda x1, y1, x2, y2: add(arrow(x1, y1, x2, y2, AC, ASW, AH))

add(rrect(10, 10, W - 20, H - 20, r=30, fill="#fffdf8", stroke="#e8b98a", sw=3))

# 1. data acquisition ---------------------------------------------------------
for y, name, a, b, fill, st in [(70, "MIMIC-IV v3.1", "1 hospital", "94,458 ICU stays", "#e6f0fa", "#5a8fd0"),
                                (166, "eICU-CRD v2.0", "208 hospitals", "200,859 stays", "#fdf0d8", "#e0a84a")]:
    add(rrect(34, y, 172, 82, 8, fill, st, 1.4))
    add(text(120, y + 26, name, 14, weight="bold"))
    add(text(120, y + 47, a, 13))
    add(text(120, y + 65, b, 13))
add(text(120, 300, "DATA ACQUISITION", 17, weight="bold"))
arr(210, 155, 242, 155)

# 2. preprocessing ------------------------------------------------------------
add(rrect(246, 42, 516, 226, 12, "#eef6ed", "#86bf8a", 1.6))
add(rrect(260, 58, 160, 194, 8, "#fdf0d8", "#e0a84a", 1.2))
add(text(340, 80, "COHORT & QUALITY", 13.5, weight="bold", italic=True))
add(text(272, 104, "Keep", 13, anchor="start", weight="bold"))
add(text(272, 120, "age ≥ 18 years\nICU stay ≥ 24 h", 12.5, anchor="start", ls=15))
add(text(272, 162, "Remove", 13, anchor="start", weight="bold"))
add(text(272, 178, "vital coverage < 50%\ndata gap > 12 h\nimplausible values", 12.5, anchor="start", ls=15))
add(text(340, 240, "split by patient", 12.5, italic=True))

add(rrect(428, 58, 168, 194, 8, "#e7f0fb", "#5a8fd0", 1.2))
add(text(512, 80, "SEPSIS-3 LABEL", 13.5, weight="bold", italic=True))
add(text(438, 104, "Suspected infection", 13, anchor="start", weight="bold"))
add(text(438, 120, "MIMIC: antibiotic + culture\n(Seymour rule)\neICU: ≥ 2 antibiotic orders", 12.5, anchor="start", ls=15))
add(text(438, 178, "Organ dysfunction", 13, anchor="start", weight="bold"))
add(text(438, 194, "SOFA rise ≥ 2 in the\nwindow −48 h to +24 h", 12.5, anchor="start", ls=15))
add(text(512, 240, "septic: 31.5% | 14.4%", 12.5, fill="#a33", weight="bold"))

add(rrect(604, 58, 144, 194, 8, "#e6f4f1", "#3aa597", 1.2))
add(text(676, 80, "FEATURES", 13.5, weight="bold", italic=True))
add(text(614, 104, "Hourly grid", 13, anchor="start", weight="bold"))
add(text(614, 120, "median per hour\n(urine: sum)", 12.5, anchor="start", ls=15))
add(text(614, 158, "Deep models:", 13, anchor="start", weight="bold"))
add(text(614, 174, "value, mask, Δt", 12.5, anchor="start"))
add(text(614, 198, "Classical models:", 13, anchor="start", weight="bold"))
add(text(614, 214, "9 summaries per var.\n63 or 234 features", 12.5, anchor="start", ls=15))
add(text(676, 248, "fitted on training data", 11.5, italic=True, fill="#255"))
add(text(504, 300, "PREPROCESSING", 17, weight="bold"))
arr(766, 155, 800, 155)

# 3. processed dataset --------------------------------------------------------
add(rrect(804, 92, 140, 126, 8, "#e9eef5", "#4a6a8f", 1.4))
add(text(874, 118, "Hourly windows", 14, weight="bold"))
add(text(874, 140, "from ICU hour 5,\n24 h look-back", 12.5, ls=15))
add(text(874, 184, "MIMIC: 4.15 M", 12.5))
add(text(874, 201, "eICU: 8.5 M", 12.5))
add(text(874, 300, "PROCESSED DATASET", 17, weight="bold"))
arr(948, 155, 982, 155)

# 4. settings -----------------------------------------------------------------
px, py, pw, ph = 986, 42, 180, 262
add(rrect(px, py, pw, ph, 10, "#dff2f0", "#3aa597", 1.6))
add(text(px + pw / 2, py + 24, "SETTINGS", 14, weight="bold", italic=True))
for i, (s, t) in enumerate([("S1", "MIMIC-IV, 7 vitals"), ("S2", "MIMIC-IV, 26 variables"),
                            ("S3", "eICU-CRD, 7 vitals"), ("S4", "transfer M→E, E→M")]):
    yy = py + 38 + i * 54
    add(rrect(px + 14, yy, pw - 28, 44, 4, "#ffffff", "#3aa597", 1.1))
    add(text(px + pw / 2, yy + 18, s, 13.5, weight="bold"))
    add(text(px + pw / 2, yy + 35, t, 12.5))

# 5. split ----------------------------------------------------------------------
arr(874, 312, 874, 352)
add(rrect(794, 356, 160, 100, 8, "#ffffff", "#4a6a8f", 1.4))
add(text(874, 380, "Train / val / test", 13.5, weight="bold"))
add(text(874, 399, "70 / 15 / 15", 13))
add(text(874, 418, "split by patient", 12.5))
add(text(874, 436, "(no leakage)", 12.5, italic=True))
add(text(874, 484, "DATA SPLIT", 15, weight="bold"))
arr(874, 494, 874, 524)
arr(1076, 308, 1076, 524)

# 6. models ---------------------------------------------------------------------
mx, my, mw, mh = 742, 528, 430, 222
add(rrect(mx, my, mw, mh, 14, "#fdebd8", "#8a6a4a", 1.4))
add(rrect(mx + 12, my + 12, 196, 72, 2, "#fbe9df", "#555", 1))
add(text(mx + 110, my + 32, "BEDSIDE BASELINES", 13.5, weight="bold", italic=True))
add(text(mx + 110, my + 52, "SIRS, qSOFA, NEWS", 13, italic=True))
add(text(mx + 110, my + 70, "time-only LR", 13, italic=True))
add(rrect(mx + 12, my + 84, 196, 70, 2, "#dce9f8", "#555", 1))
add(text(mx + 110, my + 104, "CLASSICAL ML", 13.5, weight="bold", italic=True))
add(text(mx + 110, my + 124, "Logistic regression", 13, italic=True))
add(text(mx + 110, my + 142, "(C = 0.01)", 12.5, italic=True))
add(rrect(mx + 12, my + 154, 196, 56, 2, "#fdfbd7", "#555", 1))
add(text(mx + 110, my + 174, "DEEP LEARNING", 13.5, weight="bold", italic=True))
add(text(mx + 110, my + 194, "GRU-D, dilated 1D-CNN", 13, italic=True))
add(rrect(mx + 208, my + 12, 210, 198, 2, "#fdf0d8", "#555", 1))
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
arr(mx - 4, 640, 698, 640)

# 7. evaluation -----------------------------------------------------------------
ex, ey, ew, eh = 470, 386, 224, 334
add(rrect(ex, ey, ew, eh, 12, "#f4f1fb", "#6c5fa8", 1.4))
ev = [("Discrimination", "AUROC, AUPRC with 500\nstay-bootstrap 95% CIs"),
      ("Statistics", "paired tests, Holm correction"),
      ("Time control", "day 1 to 3 and\ntime-matched AUROC"),
      ("Calibration", "ECE, slope, ratio, Brier"),
      ("Alarms", "80% stay sensitivity, PPV,\nfalse-alarm rate, lead time")]
yy = ey + 40
for h, t in ev:
    add(text(ex + 16, yy, h, 13.5, anchor="start", weight="bold"))
    add(text(ex + 16, yy + 16, t, 12.5, anchor="start", ls=15))
    yy += 16 + 15 * (t.count("\n") + 1) + 16
add(text(ex + ew / 2, ey + eh + 26, "EVALUATION", 16, weight="bold"))
arr(ex - 4, 553, 430, 553)

# 8. explainability and audit ---------------------------------------------------
fx, fy, fw, fh = 32, 386, 394, 334
add(rrect(fx, fy, fw, fh, 12, "#ffffff", "#2f4fb0", 2))
add(rrect(fx + 14, fy + 14, 178, fh - 28, 10, "#dff2f4", "#7fc7cf", 1.1))
add(rrect(fx + 202, fy + 14, 178, fh - 28, 10, "#f2eef8", "#b7a7d6", 1.1))
add(text(fx + 103, fy + 50, "EXPLAINABLE AI", 13.5, weight="bold", italic=True))
xa = ["TreeSHAP (trees)", "SHAP (LR)", "Integrated Gradients", "(GRU-D, 1D-CNN)", "Permutation (all)",
      "PDP / ICE curves", "LIME, counterfactuals", "risk case cards"]
for i, t in enumerate(xa):
    add(text(fx + 103, fy + 84 + i * 26, t, 13, italic=(i == 3)))
add(text(fx + 291, fy + 50, "AUDIT", 13.5, weight="bold", italic=True))
au = ["SOFA and timing share", "deletion faithfulness", "cross-model and", "cross-hospital agreement",
      "ablation: no SOFA,", "no timing, both", "label sensitivity", "transfer SHAP shift"]
for i, t in enumerate(au):
    add(text(fx + 291, fy + 84 + i * 26, t, 13))
add(text(fx + fw / 2, fy + fh + 26, "MODEL REASONING AND AUDIT", 16, weight="bold"))

open("fig_pipeline_journal.svg", "w").write(svg(W, H, "\n".join(B)))
print("ok")
