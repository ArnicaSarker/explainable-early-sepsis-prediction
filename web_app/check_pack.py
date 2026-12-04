"""Run this once on your laptop after copying the M18 files into demo_pack:

    python check_pack.py

It checks that the real model loads, that the features match, and that predictions and SHAP work.
It prints only summary numbers (no patient values), so the output is safe to share.
"""
import numpy as np
import xgboost

from model_service import SepsisModel

m = SepsisModel()
print("xgboost version      :", xgboost.__version__)
print("features in model    :", len(m.features), "(expected 234)")
print("booster features     :", m.booster.num_features())
print("trees used           :", m.iter_end or "all")
print("thresholds           : moderate %.4f, alarm %.4f" % (m.thr_moderate, m.thr_alarm))
print("typical temperature  :", round(float(m.meta["neg_median"].get("temperature__last", float("nan"))), 2))
print("typical FiO2         :", round(float(m.meta["neg_median"].get("fio2__last", float("nan"))), 3))
print("saved test patients  :", len(m.patients))

ok = len(m.features) == m.booster.num_features() == 234
for pid in m.patients:
    c = m.patient_curve(pid)
    e = m.patient_explain(pid, c["selected_hour"])
    phi, bias = m.contributions(m.patients[pid]["X"][list(c["hours"]).index(e["hour"])])
    p_from_shap = 1 / (1 + np.exp(-(phi.sum() + bias)))
    same = abs(p_from_shap - e["risk"]) < 1e-4
    ok &= same
    print(f"  {pid[:30]:30s} hours {len(c['hours']):3d}  max risk {max(c['risk']):.3f}  SHAP adds up: {same}")

x = m.build_window({"values": {"resp_rate": {"now": 26, "before": 18}, "temperature": {"now": 38.6, "before": 37.4}},
                    "icu_hour": 10, "lab_hours": 2})
print("manual-entry test risk:", round(float(m.predict(x)[0]), 4))
print("\nALL CHECKS PASSED" if ok else "\nSOMETHING IS WRONG: send this output")
