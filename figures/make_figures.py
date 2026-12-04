"""Redraw the thesis result figures as vector PDF with Times New Roman.

Run:  python make_figures.py
Output goes to ./pdf/. Text in every PDF stays selectable (TrueType embedding).
On a PC with Times New Roman installed (Windows, macOS) that font is used.
Elsewhere the metric-identical substitute Liberation Serif is used.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib import font_manager as fm

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "pdf")
os.makedirs(OUT, exist_ok=True)

names = {f.name for f in fm.fontManager.ttflist}
FONT = "Times New Roman" if "Times New Roman" in names else "Liberation Serif"
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": [FONT, "Times New Roman", "Liberation Serif", "TeX Gyre Termes"],
    "mathtext.fontset": "custom",
    "mathtext.rm": FONT, "mathtext.it": FONT + ":italic", "mathtext.bf": FONT + ":bold",
    "pdf.fonttype": 42, "ps.fonttype": 42,
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 8.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
})

MODELS = ["Time-only", "LR", "RF", "XGBoost", "GRU-D", "1D-CNN"]
COL = {"Time-only": "#7f7f7f", "LR": "#b5b5b5", "RF": "#7fb2e5", "XGBoost": "#1f6fd1",
       "GRU-D": "#e8673c", "1D-CNN": "#1aa87a", "NEWS": "#bbbbbb"}
KEY = {"LR": "LR", "RF": "RF", "XGB": "XGBoost", "GRUD": "GRU-D", "CNN": "1D-CNN"}
VAR = {"heart_rate": "Heart rate", "resp_rate": "Resp. rate", "temperature": "Temperature",
       "sbp": "Systolic BP", "dbp": "Diastolic BP", "map": "Mean BP", "spo2": "SpO$_2$"}


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".pdf"))
    plt.close(fig)
    print("saved", name)


# ---------------------------------------------------------------- cohort funnel
def fig_cohort(rows=None, name="fig_cohort", xmax=720000, ticks=(0, 200000, 400000, 600000)):
    rows = rows or [("MIMIC-IV v3.1 database", None, None, "h0"),
            ("Patients", 364627, "", "g"), ("Hospital admissions", 546028, "", "g"),
            ("ICU patients", 65366, "", "g"), ("ICU stays", 94458, "(100%)", "g"),
            ("Study cohort", None, None, "h1"),
            ("ICU stay ≥ 24 h", 74829, "(79.2%)", "b"),
            ("After quality check", 74208, "(78.6%)", "b"),
            ("of which Sepsis-3 positive", 23349, "(31.5%*)", "o"),
            ("Prediction set", None, None, "h2"),
            ("Stays with windows", 56513, "(59.8%)", "t"),
            ("of which septic", 5654, "(10.0%*)", "o"),
            ("Test set (15%)", 8454, "(853 septic)", "t")]
    c = {"g": "#8c8c8c", "b": "#1f6fd1", "o": "#e8673c", "t": "#1aa87a"}
    hc = {"h0": "#8c8c8c", "h1": "#1f6fd1", "h2": "#1aa87a"}
    fig, ax = plt.subplots(figsize=(6.4, 5.0))
    n = len(rows)
    for i, (lab, v, pct, k) in enumerate(rows):
        y = n - 1 - i
        if v is None:
            ax.text(-xmax / 90, y, lab, ha="right", va="center", fontsize=11.5,
                    fontweight="bold", color=hc[k])
            continue
        ax.barh(y, v, color=c[k], height=0.62)
        ax.text(-xmax / 90, y, lab, ha="right", va="center", fontsize=10.5)
        ax.text(v + xmax / 90, y, f"{v:,}  {pct}".strip(), va="center", fontsize=10)
    seps = [n - 1 - i + 0.5 for i, r in enumerate(rows) if r[1] is None and i > 0]
    for y in seps:
        ax.axhline(y, color="#999", lw=0.6, ls=":", xmin=0, xmax=1)
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks([])
    ax.spines["left"].set_visible(True)
    ax.grid(False)
    ax.set_xticks(list(ticks))
    ax.set_xticklabels(["0"] + [f"{t // 1000}k" for t in ticks[1:]])
    ax.set_xlabel("count  (%: of all ICU stays; *: of the bar above)")
    save(fig, name)


# ---------------------------------------------------------------- variable map
def fig_variables():
    C = {"cardio": "#1f6fd1", "cns": "#4f93e0", "coag": "#7fb2e5", "liver": "#e8673c",
         "renal": "#ef8f5e", "resp": "#f5b993", "lab": "#1aa87a", "vital": "#8c8c8c"}
    rows = [
        ("icu:\nchartevents (11)", [("HR", "vital"), ("RR", "vital"), ("Temp", "vital"), ("SBP", "vital"),
                                   ("DBP", "vital"), ("MAP", "cardio"), ("SpO$_2$", "vital")]),
        ("", [("GCS\neye", "cns"), ("GCS\nverbal", "cns"), ("GCS\nmotor", "cns"), ("FiO$_2$", "resp")]),
        ("icu:\noutputevents (1)", [("Urine", "renal")]),
        ("hosp:\nlabevents (14)", [("Lactate", "lab"), ("WBC", "lab"), ("Platelets", "coag"), ("Creat.", "renal"),
                                  ("Bilirubin", "liver"), ("PaO$_2$", "resp"), ("pH", "lab")]),
        ("", [("HCO$_3$", "lab"), ("Glucose", "lab"), ("Na", "lab"), ("K", "lab"), ("INR", "lab"),
              ("PT", "lab"), ("PTT", "lab")]),
    ]
    dark_text = {"coag", "resp", "renal"}
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    w, h, gx, gy = 1.0, 0.62, 0.12, 0.2
    for r, (src, chips) in enumerate(rows):
        y = -r * (h + gy)
        if r == 4:
            y -= 0.0
        if src:
            yc = y if r != 0 else y - (h + gy) / 2
            if r == 3:
                yc = y - (h + gy) / 2
            ax.text(-0.25, yc + h / 2, src, ha="right", va="center", fontsize=10)
        for j, (lab, g) in enumerate(chips):
            x = j * (w + gx)
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                        fc=C[g], ec="none"))
            ax.text(x + w / 2, y + h / 2, lab, ha="center", va="center", fontsize=9,
                    color="black" if g in dark_text else "white",
                    fontweight="bold" if g not in ("vital", "lab") else "normal", linespacing=0.9)
    leg = [Patch(color=C[k], label=l) for k, l in
           [("cardio", "SOFA cardio"), ("renal", "SOFA renal"), ("cns", "SOFA CNS"), ("resp", "SOFA resp"),
            ("coag", "SOFA coag"), ("lab", "other lab"), ("liver", "SOFA liver"), ("vital", "vital")]]
    ax.legend(handles=leg, ncol=4, loc="upper center", bbox_to_anchor=(0.55, 0.0), frameon=False,
              handlelength=1.0, handleheight=1.0, columnspacing=0.8, fontsize=9)
    ax.set_xlim(-2.3, 7 * (w + gx))
    ax.set_ylim(-4 * (h + gy) - 0.05, h + 0.05)
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, "fig_variables")


# ---------------------------------------------------------------- AUROC by setting
AUC = {"S1": [0.722, 0.684, 0.730, 0.735, 0.745, 0.747],
       "S2": [0.722, 0.767, 0.795, 0.825, 0.808, 0.793],
       "S3": [0.774, 0.739, 0.758, 0.773, 0.788, 0.789]}


def fig_auroc_settings():
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    bw = 0.13
    xs = np.arange(3)
    for i, m in enumerate(MODELS):
        vals = [AUC[s][i] for s in ("S1", "S2", "S3")]
        b = ax.bar(xs + (i - 2.5) * bw, vals, bw, color=COL[m], label=m)
        for x, v in zip(xs + (i - 2.5) * bw, vals):
            ax.text(x, v + 0.004, f"{v:.3f}", ha="center", va="bottom", fontsize=6.5, rotation=90)
    ax.set_xticks(xs)
    ax.set_xticklabels(["S1  MIMIC-IV\n7 vital signs", "S2  MIMIC-IV\n26 variables", "S3  eICU-CRD\n7 vital signs"])
    ax.set_ylim(0.60, 0.86)
    ax.set_ylabel("AUROC (6 h ahead)")
    ax.grid(axis="x", visible=False)
    ax.legend(ncol=6, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False, handlelength=1.2,
              columnspacing=1.0)
    save(fig, "fig_auroc_settings")


# ---------------------------------------------------------------- horizons
def fig_s2_horizon():
    H = [3, 6, 12, 24]
    S2 = {"Time-only": [0.741, 0.722, 0.699, 0.668], "LR": [0.779, 0.767, 0.752, 0.728],
          "RF": [0.808, 0.795, 0.779, 0.758], "XGBoost": [0.839, 0.825, 0.809, 0.780],
          "GRU-D": [0.817, 0.808, 0.789, 0.760], "1D-CNN": [0.804, 0.793, 0.777, 0.750]}
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    for m in MODELS:
        ax.plot(H, S2[m], "o-", color=COL[m], lw=2.2 if m == "XGBoost" else 1.5, ms=4.5, label=m)
    ax.set_xticks(H)
    ax.set_xlabel("prediction horizon (h)")
    ax.set_ylabel("AUROC")
    ax.set_title("S2 (MIMIC-IV, 26 variables): earlier warning is harder")
    ax.legend(ncol=2, frameon=False)
    save(fig, "fig_s2_horizon")


# ---------------------------------------------------------------- alarms
def fig_alarms():
    lab = ["S1\nMIMIC vitals", "S2\nMIMIC 26 var.", "S3\neICU vitals"]
    cols = ["#7fb2e5", "#1f6fd1", "#1aa87a"]
    ppv = [0.122, 0.141, 0.062]
    far = [65.4, 53.5, 68.0]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9))
    for ax, v, t, fmt in ((axs[0], ppv, "Stay-level PPV (XGBoost, 80% sensitivity)", "{:.3f}"),
                          (axs[1], far, "Non-septic stays alerted (%)", "{:.1f}%")):
        ax.bar(lab, v, color=cols, width=0.7)
        for i, x in enumerate(v):
            ax.text(i, x * 1.01, fmt.format(x), ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_title(t, fontsize=10)
        ax.grid(axis="x", visible=False)
        ax.set_ylim(0, max(v) * 1.15)
    save(fig, "fig_alarms")


# ---------------------------------------------------------------- transfer
def fig_transfer():
    ms = ["LR", "RF", "XGBoost", "GRU-D", "1D-CNN"]
    data = {"MIMIC-IV → eICU-CRD": ([0.733, 0.793, 0.794, 0.808, 0.798], [0.700, 0.701, 0.697, 0.769, 0.760]),
            "eICU-CRD → MIMIC-IV": ([0.739, 0.758, 0.773, 0.788, 0.789], [0.698, 0.739, 0.751, 0.765, 0.764])}
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
    x = np.arange(5)
    for ax, (t, (a, b)) in zip(axs, data.items()):
        ax.bar(x - 0.19, a, 0.38, color="#b5b5b5", label="home database")
        ax.bar(x + 0.19, b, 0.38, color="#1f6fd1", label="new database (zero-shot)")
        for i in range(5):
            ax.text(x[i] + 0.19, b[i] + 0.003, f"−{a[i] - b[i]:.3f}", ha="center", va="bottom",
                    fontsize=7.5, color="#c0392b")
        ax.set_xticks(x)
        ax.set_xticklabels(ms)
        ax.set_title(t)
        ax.set_ylim(0.60, 0.85)
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("AUROC (6 h)")
    axs[0].legend(frameon=False, loc="upper left")
    save(fig, "fig_transfer")


# ---------------------------------------------------------------- recalibration
def fig_recalibration():
    ms = ["LR", "RF", "XGBoost", "GRU-D", "1D-CNN"]
    m2e0, m2e1 = [3.67, 3.96, 3.65, 2.21, 2.13], [1.05, 1.02, 0.99, 1.01, 1.00]
    e2m0, e2m1 = [0.30, 0.39, 0.28, 0.43, 0.40], [0.95, 0.95, 0.94, 0.92, 0.95]
    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    x = np.arange(5)
    o, b = "#e8673c", "#3f3fa0"
    ax.scatter(x, m2e0, s=55, color=o, label="MIMIC-IV → eICU-CRD: zero-shot", zorder=3)
    ax.scatter(x, m2e1, s=55, facecolor="none", edgecolor=o, lw=1.6, label="MIMIC-IV → eICU-CRD: after 1% recalibration", zorder=3)
    ax.scatter(x, e2m0, s=55, color=b, label="eICU-CRD → MIMIC-IV: zero-shot", zorder=3)
    ax.scatter(x, e2m1, s=55, facecolor="none", edgecolor=b, lw=1.6, label="eICU-CRD → MIMIC-IV: after 1% recalibration", zorder=3)
    ax.axhline(1, color="#1aa87a", lw=1.5)
    ax.text(4.35, 1.06, "perfect = 1", color="#1aa87a", ha="right", fontsize=9)
    ax.set_yscale("log")
    ax.set_yticks([0.25, 0.5, 1, 2, 4])
    ax.set_yticklabels(["0.25", "0.5", "1", "2", "4"])
    ax.minorticks_off()
    ax.set_ylim(0.22, 5.5)
    ax.set_xticks(x)
    ax.set_xticklabels(ms)
    ax.set_ylabel("predicted / observed risk")
    ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    save(fig, "fig_recalibration")


# ---------------------------------------------------------------- ablation
def fig_s2_ablation():
    d = pd.read_csv(os.path.join(D, "ablation_table.csv"))
    st = {"time-only": ("time-only", "#7f7f7f"), "primary": ("full model", "#1f6fd1"),
          "values-only": ("values only", "#1aa87a"), "no SOFA": ("no SOFA", "#e8673c"),
          "no SOFA, values-only": ("no SOFA, values only", "#3f3fa0")}
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.2))
    for ax, m in zip(axs, ["auroc", "auprc"]):
        for k, (lab, c) in st.items():
            s = d[d.model == k].sort_values("horizon")
            ax.errorbar(s.horizon, s[m], yerr=[s[m] - s[m + "_lo"], s[m + "_hi"] - s[m]],
                        fmt="o-", color=c, ms=4, lw=1.5, capsize=2.5, label=lab)
        ax.set_xticks([3, 6, 12, 24])
        ax.set_xlabel("prediction horizon (h)")
        ax.set_ylabel(m.upper() + " [95% CI]")
    axs[0].legend(frameon=False, fontsize=8.5, ncol=5, loc="lower center", bbox_to_anchor=(1.1, 1.0), columnspacing=1.0)
    save(fig, "fig_s2_ablation")


# ---------------------------------------------------------------- organ-system shares
def fig_s2_groups():
    d = pd.read_csv(os.path.join(D, "shap_group_share.csv"))
    order = ["primary 3 h", "primary 6 h", "primary 12 h", "primary 24 h", "no SOFA 6 h", "no SOFA values-only 6 h"]
    ylab = ["full, 3 h", "full, 6 h", "full, 12 h", "full, 24 h", "no SOFA, 6 h", "no SOFA, values only, 6 h"]
    groups = [("SOFA cardiovascular", "#1f6fd1"), ("SOFA cns", "#4f93e0"), ("SOFA coagulation", "#7fb2e5"),
              ("SOFA liver", "#e8673c"), ("SOFA renal", "#ef8f5e"), ("SOFA respiration", "#f5b993"),
              ("other lab", "#1aa87a"), ("vital (not SOFA)", "#8c8c8c")]
    nice = {"SOFA cns": "SOFA CNS"}
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    for i, mdl in enumerate(order):
        left = 0
        y = len(order) - 1 - i
        for g, c in groups:
            v = d[(d.model == mdl) & (d.group == g)].share.sum() * 100
            if v > 0:
                ax.barh(y, v, left=left, color=c, height=0.7, label=nice.get(g, g) if i == 0 or (i == 4 and g in ("other lab",)) else None)
                if v >= 6:
                    ax.text(left + v / 2, y, f"{v:.1f}", ha="center", va="center", fontsize=8.5,
                            color="white" if c in ("#1f6fd1", "#1aa87a", "#8c8c8c", "#e8673c") else "black")
                left += v
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(ylab[::-1])
    ax.set_xlim(0, 100)
    ax.set_xlabel("share of mean |SHAP| (%)")
    ax.grid(axis="y", visible=False)
    h, l = ax.get_legend_handles_labels()
    seen = {}
    for a, b in zip(h, l):
        seen.setdefault(b, a)
    ax.legend(seen.values(), seen.keys(), frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=4, fontsize=9)
    save(fig, "fig_s2_groups")


# ---------------------------------------------------------------- transfer forest
def transfer_forest():
    d = pd.read_csv(os.path.join(D, "metrics_ci.csv"))
    d = d[d.horizon == 6]

    def get(src, exp, method, model, ev):
        r = d[(d.src == src) & (d.exp == exp) & (d.method == method) & (d.model == model) & (d.evalset == ev)]
        r = r.iloc[0]
        return r.auroc, r.auroc_lo, r.auroc_hi

    ms = ["LR", "RF", "XGB", "GRUD", "CNN"]
    kinds = [("internal", "#1f6fd1", "o"), ("zero-shot", "#e8673c", "s"),
             ("fine-tune 10%", "#1aa87a", "^"), ("target-trained", "#3f3fa0", "D")]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 4.0), sharex=True)
    for ax, (dirn, src_ev, tgt_ev, other) in zip(axs, [("M2E", "mimic_harm_test", "eicu_test", "E2M"),
                                                      ("E2M", "eicu_test", "mimic_harm_test", "M2E")]):
        for i, m in enumerate(ms):
            vals = [get("m06", dirn, "primary", m, src_ev), get("m06", dirn, "primary", m, tgt_ev),
                    get("m07", dirn, "finetune", m, tgt_ev), get("m06", other, "primary", m, tgt_ev)]
            for j, ((k, c, mk), (v, lo, hi)) in enumerate(zip(kinds, vals)):
                y = -i - (j - 1.5) * 0.17
                ax.errorbar(v, y, xerr=[[v - lo], [hi - v]], fmt=mk, color=c, ms=4.5, capsize=2,
                            lw=1.3, label=k if i == 0 else None)
        ax.set_yticks(-np.arange(5))
        ax.set_yticklabels([KEY[m] for m in ms])
        ax.set_xlabel("AUROC [95% CI]")
        ax.set_title("MIMIC-IV → eICU-CRD (6 h)" if dirn == "M2E" else "eICU-CRD → MIMIC-IV (6 h)")
        ax.grid(axis="y", visible=False)
    axs[0].legend(frameon=False, loc="lower left", fontsize=8)
    save(fig, "transfer_forest")


# ---------------------------------------------------------------- XAI across hospitals
def xai_cross_hospital():
    d = pd.read_csv(os.path.join(D, "importance.csv"))
    panels = [("XGB", "SHAP", "XGBoost SHAP"), ("GRUD", "IG", "GRU-D IG"),
              ("XGB", "permutation", "XGBoost permutation"), ("GRUD", "permutation", "GRU-D permutation")]
    vars_ = ["sbp", "map", "spo2", "dbp", "heart_rate", "resp_rate", "temperature"]
    fig, axs = plt.subplots(1, 4, figsize=(9.0, 2.9), sharey=True)
    y = np.arange(len(vars_))
    for ax, (m, meth, t) in zip(axs, panels):
        for k, (s, c, lab, off) in enumerate([("S1", "#1f6fd1", "MIMIC-IV (S1)", -0.2), ("S3", "#e8673c", "eICU-CRD (S3)", 0.2)]):
            r = d[(d.setting == s) & (d.model == m) & (d.method == meth)].set_index("variable")
            sh = r.importance.clip(lower=0)
            sh = sh / sh.sum() * 100
            ax.barh(y + off, [sh.get(v, 0) for v in vars_], 0.4, color=c, label=lab)
        ax.set_title(t, fontsize=10)
        ax.set_xlabel("share of importance (%)", fontsize=9)
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(y)
    axs[0].set_yticklabels([VAR[v] for v in vars_])
    axs[0].legend(frameon=False, fontsize=8.5, ncol=2, loc="upper center", bbox_to_anchor=(2.2, -0.22))
    save(fig, "xai_cross_hospital")


def transfer_shap_shift():
    d = pd.read_csv(os.path.join(D, "transfer_shift.csv"))
    vars_ = ["sbp", "map", "spo2", "dbp", "heart_rate", "resp_rate", "temperature"]
    cols = [("MIMIC model on MIMIC", "#1f6fd1", "MIMIC-IV model on MIMIC-IV"),
            ("MIMIC model on eICU", "#e8673c", "MIMIC-IV model on eICU-CRD"),
            ("eICU model on eICU", "#1aa87a", "eICU-CRD model on eICU-CRD")]
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.4), sharey=True)
    y = np.arange(len(vars_))
    for ax, (m, meth, t) in zip(axs, [("XGB", "SHAP", "XGBoost, SHAP"), ("GRUD", "IG", "GRU-D, IG")]):
        r = d[(d.model == m) & (d.method == meth)].set_index("variable")
        for k, (c, colr, lab) in enumerate(cols):
            ax.barh(y + (k - 1) * 0.27, r.loc[vars_, c] * 100, 0.27, color=colr, label=lab)
        ax.set_title("Transfer: " + t)
        ax.set_xlabel("share of importance (%)")
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(y)
    axs[0].set_yticklabels([VAR[v] for v in vars_])
    axs[0].legend(frameon=False, fontsize=8.5, ncol=3, loc="upper center", bbox_to_anchor=(1.05, -0.2))
    save(fig, "transfer_shap_shift")


def deletion_test():
    d = pd.read_csv(os.path.join(D, "deletion.csv"))
    d = d.groupby(["setting", "model", "set", "k"], as_index=False).auroc_drop.mean()
    fig, axs = plt.subplots(1, 3, figsize=(9.0, 2.8))
    st = [("XGB", "top-k", "#1f6fd1", "-", "XGBoost top-k"), ("XGB", "random", "#1f6fd1", "--", "XGBoost random"),
          ("GRUD", "top-k", "#e8673c", "-", "GRU-D top-k"), ("GRUD", "random", "#e8673c", "--", "GRU-D random")]
    for ax, s in zip(axs, ["S1", "S2", "S3"]):
        for m, setn, c, ls, lab in st:
            r = d[(d.setting == s) & (d.model == m) & (d.set == setn)].sort_values("k")
            ax.plot(r.k, r.auroc_drop, ls, marker="o" if setn == "top-k" else "s", color=c, ms=4, lw=1.5, label=lab)
        ax.set_title(f"{s}: deletion test")
        ax.set_xlabel("variables scrambled (k)")
        ax.set_xticks(sorted(d[d.setting == s].k.unique()))
    axs[0].set_ylabel("AUROC drop")
    axs[0].legend(frameon=False, fontsize=7.5)
    save(fig, "deletion_test")


def ig_over_window():
    d = pd.read_csv(os.path.join(D, "ig_time_profile.csv"))
    fig, axs = plt.subplots(1, 3, figsize=(9.0, 2.7))
    for ax, s in zip(axs, ["S1", "S2", "S3"]):
        for m, c, lab in [("GRUD", "#1f6fd1", "GRU-D"), ("CNN", "#e8673c", "1D-CNN")]:
            r = d[(d.setting == s) & (d.model == m)].sort_values("hour_in_window")
            ax.plot(r.hour_in_window, r.attribution / r.attribution.sum() * 100, "-", marker=".",
                    color=c, lw=1.4, ms=4, label=lab)
        ax.set_title(f"{s}: attribution over the window")
        ax.set_xlabel("hour relative to prediction (0 = now)")
    axs[0].set_ylabel("% of attribution")
    axs[0].legend(frameon=False)
    save(fig, "ig_over_window")


def fig_cohort_eicu():
    rows = [("eICU-CRD v2.0 database", None, None, "h0"),
            ("Patients", 139367, "", "g"), ("ICU unit stays", 200859, "(100%)", "g"),
            ("Study cohort", None, None, "h1"),
            ("Unit stay \u2265 24 h", 132611, "(66.0%)", "b"),
            ("After quality check", 127803, "(63.6%)", "b"),
            ("of which Sepsis-3 positive", 18426, "(14.4%*)", "o"),
            ("Prediction set", None, None, "h2"),
            ("Stays with windows", 115407, "(57.5%)", "t"),
            ("of which septic", 6030, "(5.2%*)", "o"),
            ("Test set (15%)", 17344, "(893 septic)", "t")]
    fig_cohort(rows, "fig_cohort_eicu", xmax=262000, ticks=(0, 50000, 100000, 150000, 200000))


def fig_variables_eicu():
    C = {"cardio": "#1f6fd1", "vital": "#8c8c8c", "lab": "#1aa87a", "coag": "#7fb2e5", "liver": "#e8673c",
         "renal": "#ef8f5e", "resp": "#f5b993", "drug": "#7a6bb5"}
    rows = [
        ("vitalPeriodic (7)", [("HR", "vital"), ("RR", "vital"), ("Temp", "vital"), ("SpO$_2$", "vital"),
                               ("SBP\ninvasive", "vital"), ("DBP\ninvasive", "vital"), ("MAP\ninvasive", "cardio")]),
        ("vitalAperiodic (3)", [None, None, None, None, ("SBP\ncuff", "vital"), ("DBP\ncuff", "vital"),
                                ("MAP\ncuff", "cardio")]),
        ("SEP", None),
        ("lab", [("Platelets", "coag"), ("Bilirubin", "liver"), ("Creat.", "renal"), ("PaO$_2$", "resp"),
                 ("FiO$_2$", "resp")]),
        ("medication,\ninfusionDrug", [("Anti-\nbiotics", "drug"), ("Vaso-\npressors", "cardio")]),
    ]
    dark = {"coag", "resp", "renal"}
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    w, h, gx, gy = 1.0, 0.62, 0.12, 0.2
    y = 0
    for src, chips in rows:
        if src == "SEP":
            ly = y + h + gy / 2 - 0.02
            ax.plot([-2.2, 7 * (w + gx)], [ly, ly], color="#999", lw=0.7, ls=":")
            ax.text(-2.2, ly - 0.07, "used only for the Sepsis-3 label (not model inputs)", fontsize=9,
                    style="italic", color="#555", va="top")
            y -= 0.42
            continue
        ax.text(-0.25, y + h / 2, src, ha="right", va="center", fontsize=10)
        for j, ch in enumerate(chips):
            if ch is None:
                continue
            lab, g = ch
            x = j * (w + gx)
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08", fc=C[g], ec="none"))
            ax.text(x + w / 2, y + h / 2, lab, ha="center", va="center", fontsize=8.5 if "\n" in lab else 9,
                    color="black" if g in dark else "white", linespacing=0.9,
                    fontweight="normal" if g in ("vital",) else "bold")
        y -= h + gy
    ax.annotate("", xy=(4 * (w + gx) + 0.5 * w + 0.2, -(h + gy) + h + 0.02), xytext=(4 * (w + gx) + 0.5 * w + 0.2, -(h + gy) + h - 0.02))
    ax.text(7 * (w + gx) - gx + 0.05, -(h + gy) + h / 2, "cuff value used\nwhen invasive\nis missing", fontsize=8,
            va="center", ha="left", style="italic", color="#444")
    leg = [Patch(color=C[k], label=l) for k, l in
           [("vital", "model input (vital)"), ("cardio", "input and SOFA cardio"), ("coag", "SOFA coag"),
            ("liver", "SOFA liver"), ("renal", "SOFA renal"), ("resp", "SOFA resp"), ("drug", "infection rule")]]
    ax.legend(handles=leg, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 0.0), frameon=False,
              handlelength=1.0, handleheight=1.0, columnspacing=0.8, fontsize=9)
    ax.set_xlim(-2.3, 7 * (w + gx) + 1.4)
    ax.set_ylim(y + gy - 0.05, h + 0.05)
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, "fig_variables_eicu")


if __name__ == "__main__":
    print("font:", FONT)
    for f in (fig_cohort, fig_cohort_eicu, fig_variables, fig_variables_eicu, fig_auroc_settings, fig_s2_horizon, fig_alarms, fig_transfer,
              fig_recalibration, fig_s2_ablation, fig_s2_groups, transfer_forest, xai_cross_hospital,
              transfer_shap_shift, deletion_test, ig_over_window):
        f()


# ---------------------------------------------------------------- Gantt chart
def fig_gantt():
    from matplotlib.patches import Rectangle
    from matplotlib.lines import Line2D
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
    rows = []
    for ph, col, acts in phases:
        rows.append(("phase", ph, col))
        for a in acts:
            rows.append(("act", a, col))
    n = len(rows)
    fig, ax = plt.subplots(figsize=(7.6, 6.0))
    LX = -6.6                                   # label column (in month units)
    for m in range(12):
        ax.add_patch(Rectangle((m, -1.5), 1, n + 1, fc="#f4f6f9" if m % 2 == 0 else "white", ec="none", zorder=0))
    for q in range(4):
        ax.add_patch(Rectangle((q * 3, n - 0.5), 3, 0.9, fc="#3b4a5e", ec="white", lw=1.5, clip_on=False))
        ax.text(q * 3 + 1.5, n - 0.05, f"Q{q + 1} 2026", ha="center", va="center", color="white", fontsize=9.5,
                fontweight="bold", clip_on=False)
    for m in range(12):
        ax.text(m + 0.5, n - 0.95, months[m], ha="center", va="center", fontsize=8.5, color="#333")
    for i, r in enumerate(rows):
        y = n - 2 - i
        if r[0] == "phase":
            _, ph, col = r
            ax.add_patch(Rectangle((LX, y - 0.42), 12 - LX, 0.84, fc=col, alpha=0.13, ec="none", clip_on=False, zorder=0.5))
            ax.add_patch(Rectangle((LX, y - 0.42), 0.12, 0.84, fc=col, ec="none", clip_on=False))
            ax.text(LX + 0.25, y, ph, va="center", ha="left", fontsize=10, fontweight="bold", color=col, clip_on=False)
            continue
        (name, P, A), col = r[1], r[2]
        ax.text(LX + 0.45, y, name, va="center", ha="left", fontsize=9, clip_on=False)
        if P:
            ax.add_patch(Rectangle((P[0] - 1 + 0.04, y + 0.06), P[1] - P[0] + 1 - 0.08, 0.3, fc=col, alpha=0.32, ec="none", zorder=2))
        if A:
            ax.add_patch(Rectangle((A[0] - 1 + 0.04, y - 0.34), A[1] - A[0] + 1 - 0.08, 0.36, fc=col, ec="none", zorder=3))
        if P and A and A[1] > P[1]:
            ax.text(A[1] + 0.06, y - 0.16, f"+{A[1] - P[1]} mo", fontsize=7.5, va="center", color="#b3261e", style="italic")
    # milestones
    ms = [(6.5, "Pre-defense", 0), (9.15, "Label audit", 0), (11.7, "Final defense", 0)]
    for x, lab, lv in ms:
        ax.plot([x, x], [-1.5, n - 1.45], color="#b3261e", lw=0.8, ls=(0, (3, 2)), zorder=1)
        ax.plot(x, -1.85, marker="D", color="#b3261e", ms=6, clip_on=False)
        ax.text(x, -2.2 - 0.42 * lv, lab, ha="center", va="top", fontsize=8, color="#b3261e", clip_on=False)
    ax.set_xlim(LX, 12)
    ax.set_ylim(-1.5, n + 0.4)
    ax.axis("off")
    leg = [Rectangle((0, 0), 1, 1, fc="#555", alpha=0.32, label="planned (pre-defense plan)"),
           Rectangle((0, 0), 1, 1, fc="#555", label="actual"),
           Line2D([0], [0], marker="D", color="#b3261e", ls="none", label="milestone")]
    ax.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, frameon=False, fontsize=9)
    save(fig, "fig_gantt")


if __name__ == "__main__":
    fig_gantt()
