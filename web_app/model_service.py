"""Loads the trained S2 XGBoost model (6 h horizon) exported by the M18 notebook and explains its predictions.

Files expected in ./demo_pack (copied from m18_output.zip -> m18/demo_pack):
    s2_xgb_h6.json          trained XGBoost booster
    demo_patients.joblib    feature list, thresholds, typical values and real test-set patient windows

Explanations are exact TreeSHAP values computed by XGBoost itself (pred_contribs=True),
the same method used in the thesis (Section 5.3.10).
"""
from pathlib import Path

import joblib
import numpy as np
import xgboost as xgb

PACK = Path(__file__).parent / "demo_pack"

VAR_NAME = {"map": "MAP", "sbp": "Systolic BP", "dbp": "Diastolic BP", "heart_rate": "Heart rate",
            "resp_rate": "Respiratory rate", "spo2": "SpO2", "temperature": "Temperature", "gcs_eye": "GCS eye",
            "gcs_verbal": "GCS verbal", "gcs_motor": "GCS motor", "platelets": "Platelets",
            "bilirubin_total": "Bilirubin", "creatinine": "Creatinine", "urine_output": "Urine output",
            "fio2": "FiO2", "pao2": "PaO2", "bicarbonate": "HCO3", "glucose": "Glucose", "inr": "INR",
            "lactate": "Lactate", "ph_arterial": "pH", "potassium": "Potassium", "pt": "PT", "ptt": "PTT",
            "sodium": "Sodium", "wbc": "WBC"}
SOFA_VARS = {"bilirubin_total", "creatinine", "fio2", "gcs_eye", "gcs_motor", "gcs_verbal", "map", "pao2",
             "platelets", "urine_output"}
HOURLY = {"heart_rate", "resp_rate", "spo2", "sbp", "dbp", "map", "urine_output"}
LABS = {"platelets", "bilirubin_total", "creatinine", "pao2", "bicarbonate", "glucose", "inr", "lactate",
        "ph_arterial", "potassium", "pt", "ptt", "sodium", "wbc"}


def var_of(c):
    return c.split("__")[0]


def stat_of(c):
    return c.split("__")[-1]


def group_of(c):
    if stat_of(c) in ("obs_frac", "hrs_since"):
        return "timing"
    return "sofa" if var_of(c) in SOFA_VARS else ("lab" if var_of(c) in LABS else "vital")


class SepsisModel:
    def __init__(self, pack=PACK):
        model_file, pat_file = pack / "s2_xgb_h6.json", pack / "demo_patients.joblib"
        missing = [f.name for f in (model_file, pat_file) if not f.exists()]
        if missing:
            raise FileNotFoundError(
                f"Missing {missing} in {pack}. Copy the demo_pack folder from your M18 output "
                f"(m18_output.zip -> m18/demo_pack) next to app.py.")
        self.booster = xgb.Booster()
        self.booster.load_model(str(model_file))
        obj = joblib.load(pat_file)
        self.meta, self.patients = obj["meta"], obj["patients"]
        self.features = list(self.meta["features"])
        self.idx = {c: i for i, c in enumerate(self.features)}
        self.iter_end = int(self.meta.get("iteration_end") or 0)
        self.thr_alarm = float(self.meta["thr_alarm"])
        self.thr_moderate = float(self.meta["thr_moderate"])
        self.typical = np.array([np.nan if self.meta["neg_median"].get(c) is None else self.meta["neg_median"][c]
                                 for c in self.features], dtype=np.float32)
        self.variables = sorted({var_of(c) for c in self.features}, key=lambda v: list(VAR_NAME).index(v)
                                if v in VAR_NAME else 99)

    # ------------------------------------------------------------------ core
    def _dm(self, X):
        return xgb.DMatrix(np.asarray(X, dtype=np.float32).reshape(-1, len(self.features)),
                           feature_names=self.features, missing=np.nan)

    def _kw(self):
        return {"iteration_range": (0, self.iter_end)} if self.iter_end else {}

    def predict(self, X):
        return self.booster.predict(self._dm(X), **self._kw())

    def contributions(self, x):
        c = self.booster.predict(self._dm(x), pred_contribs=True, **self._kw())[0]
        return c[:-1], float(c[-1])                     # per-feature SHAP (log-odds), bias

    def level(self, p):
        return "high" if p >= self.thr_alarm else ("moderate" if p >= self.thr_moderate else "low")

    # ------------------------------------------------------------------ explanation
    def explain(self, x):
        x = np.asarray(x, dtype=np.float32).ravel()
        p = float(self.predict(x)[0])
        phi, bias = self.contributions(x)
        # value features are summed per variable; the timing features of all variables (fraction of hours measured,
        # hours since last measured) are summed into one "test timing" entry, as in the thesis group analysis
        by_var, timing = {}, 0.0
        for c, v in zip(self.features, phi):
            if group_of(c) == "timing":
                timing += float(v)
            else:
                by_var[var_of(c)] = by_var.get(var_of(c), 0.0) + float(v)
        last = {var_of(c): x[i] for c, i in self.idx.items() if stat_of(c) == "last"}
        variables = [{"var": k, "label": VAR_NAME.get(k, k), "phi": v,
                      "value": None if np.isnan(last.get(k, np.nan)) else round(float(last[k]), 1),
                      "sofa": k in SOFA_VARS} for k, v in by_var.items()]
        variables.append({"var": "timing", "label": "Test timing", "phi": timing, "value": None, "sofa": False})
        variables.sort(key=lambda d: -abs(d["phi"]))
        feats = sorted(({"feature": c, "label": f"{VAR_NAME.get(var_of(c), var_of(c))}: {self._stat_name(stat_of(c))}",
                         "value": None if np.isnan(x[i]) else round(float(x[i]), 3), "phi": float(phi[i]),
                         "group": group_of(c)} for c, i in self.idx.items()), key=lambda d: -abs(d["phi"]))
        share = {}
        tot = float(np.abs(phi).sum()) or 1.0
        for c, v in zip(self.features, phi):
            g = group_of(c)
            share[g] = share.get(g, 0.0) + abs(float(v)) / tot
        return {"risk": p, "level": self.level(p), "base_risk": float(1 / (1 + np.exp(-bias))),
                "variables": variables[:12], "features": feats[:10], "group_share": share,
                "counterfactual": self.counterfactual(x, by_var, p)}

    @staticmethod
    def _stat_name(s):
        return {"last": "last value", "mean": "24 h mean", "min": "24 h minimum", "max": "24 h maximum",
                "std": "24 h SD", "slope": "trend per hour", "obs_frac": "fraction of hours measured",
                "hrs_since": "hours since last measured", "diff6h": "6 h change"}.get(s, s)

    def counterfactual(self, x, by_var, p0, k=3):
        """Replace the value features of the strongest risk-raising variables by typical non-septic values."""
        steps, y, cur = [], x.copy(), p0
        for var, v in sorted(by_var.items(), key=lambda t: -t[1])[:k]:
            if v <= 0.02:
                break
            cols = [i for c, i in self.idx.items() if var_of(c) == var and group_of(c) != "timing"
                    and not np.isnan(y[i]) and not np.isnan(self.typical[i])]
            if not cols or np.allclose(y[cols], self.typical[cols]):
                continue
            old = y[self.idx.get(f"{var}__last", cols[0])]
            y[cols] = self.typical[cols]
            new_p = float(self.predict(y)[0])
            steps.append({"label": VAR_NAME.get(var, var), "from": None if np.isnan(old) else round(float(old), 2),
                          "to": round(float(self.typical[self.idx.get(f"{var}__last", cols[0])]), 2),
                          "before": cur, "after": new_p})
            cur = new_p
        return steps

    # ------------------------------------------------------------------ manual entry -> 24 h window features
    def build_window(self, inputs):
        """Turn 'value now' / 'value 6 h ago' inputs into the 234 window features used by the model.

        Variables that are not entered keep the typical value of non-septic test windows.
        For entered variables an hourly series is assumed: constant at the 6 h-ago value, then a straight line to
        the current value over the last 6 h. Measurement frequency follows the typical fraction of hours measured;
        labs are taken at the entered 'hours since last test'.
        """
        x = self.typical.copy()
        icu_hour = max(5, float(inputs.get("icu_hour", 24)))
        n = int(min(24, icu_hour))
        lab_gap = float(inputs.get("lab_hours", 6))
        for var, val in inputs.get("values", {}).items():
            if f"{var}__last" not in self.idx or val.get("now") is None:
                continue
            now = float(val["now"])
            before = float(val["before"]) if val.get("before") is not None else now
            frac = self.meta["neg_median"].get(f"{var}__obs_frac")
            frac = 1.0 if var in HOURLY else (0.25 if frac is None or np.isnan(frac) or frac <= 0 else frac)
            step = max(1, int(round(1 / frac)))
            since = float(val["since"]) if val.get("since") is not None else (lab_gap if var in LABS else 0.0)
            since = min(since, n - 1)
            t = np.arange(-since, -n, -step)[::-1]                     # measured hours, oldest first
            r = t + since                                                # hours relative to the latest measurement
            series = np.where(r <= -6, before, before + (now - before) * (r + 6) / 6.0)
            f = {"last": series[-1], "mean": series.mean(), "min": series.min(), "max": series.max(),
                 "std": series.std(ddof=1) if len(series) > 1 else np.nan,
                 "slope": np.polyfit(t, series, 1)[0] if len(series) > 1 else np.nan,
                 "obs_frac": len(series) / n, "hrs_since": min(since, 24.0)}
            prior = series[r <= -6]
            f["diff6h"] = series[-1] - prior[-1] if len(prior) else np.nan
            for s, v in f.items():
                c = f"{var}__{s}"
                if c in self.idx:
                    x[self.idx[c]] = np.float32(v)
        return x

    # ------------------------------------------------------------------ real test patients
    def patient_list(self):
        return [{"id": k, "label": k, "septic": bool(np.max(v["y"]) == 1 or v["onset_hour"] is not None),
                 "onset_hour": v["onset_hour"], "hours": [int(h) for h in v["hours"]],
                 "selected_hour": int(v["selected_hour"])} for k, v in self.patients.items()]

    def patient_curve(self, pid):
        v = self.patients[pid]
        p = self.predict(v["X"])
        return {"hours": [int(h) for h in v["hours"]], "risk": [float(a) for a in p],
                "label": [int(a) for a in v["y"]], "onset_hour": v["onset_hour"],
                "selected_hour": int(v["selected_hour"])}

    def patient_explain(self, pid, hour):
        v = self.patients[pid]
        hours = np.asarray(v["hours"])
        i = int(np.argmin(np.abs(hours - hour)))
        out = self.explain(v["X"][i])
        out["hour"] = int(hours[i])
        out["true_label"] = int(v["y"][i])
        return out
