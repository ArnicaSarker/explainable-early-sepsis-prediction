"""Local web app for the thesis defense: real S2 XGBoost predictions with SHAP explanations.

Run (from this folder):
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000 in the browser.

The app only listens on this computer (127.0.0.1). The model and the test patients in ./demo_pack are
derived from MIMIC-IV: never upload them, push them to GitHub, or deploy this app publicly.
"""
from pathlib import Path

import time
from flask import Flask, jsonify, request, send_from_directory

from model_service import SepsisModel, VAR_NAME

HERE = Path(__file__).parent
app = Flask(__name__, static_folder=str(HERE / "static"), static_url_path="/static")

try:
    MODEL = SepsisModel()
    LOAD_ERROR = None
except Exception as e:                       # show a clear message in the page instead of crashing
    MODEL, LOAD_ERROR = None, str(e)


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/info")
def info():
    if MODEL is None:
        return jsonify({"ok": False, "error": LOAD_ERROR})
    typical = {v: MODEL.meta["neg_median"].get(f"{v}__last") for v in MODEL.variables}
    return jsonify({"ok": True, "n_features": len(MODEL.features), "thr_alarm": MODEL.thr_alarm,
                    "thr_moderate": MODEL.thr_moderate, "horizon": MODEL.meta.get("horizon", 6),
                    "typical": typical, "names": {v: VAR_NAME.get(v, v) for v in MODEL.variables},
                    "patients": MODEL.patient_list()})


@app.route("/api/predict", methods=["POST"])
def predict():
    if MODEL is None:
        return jsonify({"ok": False, "error": LOAD_ERROR}), 500
    t0 = time.perf_counter()
    x = MODEL.build_window(request.get_json(force=True))
    out = MODEL.explain(x)
    return jsonify({"ok": True, **out, "compute_ms": 1000 * (time.perf_counter() - t0)})


@app.route("/api/patient/<pid>")
def patient(pid):
    if MODEL is None or pid not in MODEL.patients:
        return jsonify({"ok": False, "error": LOAD_ERROR or "unknown patient"}), 404
    return jsonify({"ok": True, **MODEL.patient_curve(pid)})


@app.route("/api/patient/<pid>/<int:hour>")
def patient_hour(pid, hour):
    if MODEL is None or pid not in MODEL.patients:
        return jsonify({"ok": False, "error": LOAD_ERROR or "unknown patient"}), 404
    t0 = time.perf_counter()
    out = MODEL.patient_explain(pid, hour)
    return jsonify({"ok": True, **out, "compute_ms": 1000 * (time.perf_counter() - t0)})


if __name__ == "__main__":
    print("Model loaded" if MODEL else f"WARNING: {LOAD_ERROR}")
    print("Open http://127.0.0.1:5000 in your browser (Ctrl+C to stop)")
    app.run(host="127.0.0.1", port=5000, debug=False)
