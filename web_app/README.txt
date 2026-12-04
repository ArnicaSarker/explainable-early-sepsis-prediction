Early Sepsis Risk Prediction: local web app with the REAL thesis model
=====================================================================

What it does
  * Loads the trained S2 XGBoost model (MIMIC-IV, 26 variables, 234 window features, 6 h horizon).
  * Tab "Enter values": you type values now and 6 h ago; the app builds the 24 h window
    features, runs the model and explains the prediction with exact TreeSHAP (XGBoost pred_contribs).
  * Tab "Test patient": held-out test patients saved by the demo-pack notebook. Shows the risk at a
    chosen ICU hour, the actual outcome, and the SHAP explanation for that hour.
  * Risk levels use the thesis thresholds stored in the pack (moderate and alarm).

1. Get the model files (once)
  Run notebooks/06_label_checks_and_final/m18g_demo_pack.ipynb on Kaggle and download its
  demo_pack.zip. Copy
      demo_pack/s2_xgb_h6.json
      demo_pack/demo_patients.joblib
  into the web_app/demo_pack folder of this project. Never commit or share these two files.

2. Open in PyCharm
  File > Open > select the web_app folder.
  If PyCharm asks for an interpreter, create a virtual environment (Python 3.10 or newer).

3. Install the libraries (once), in the PyCharm Terminal:
      pip install -r requirements.txt

3b. Check the files (once):
      python check_pack.py
  It should end with ALL CHECKS PASSED.

4. Run
  Right-click app.py > Run 'app'      (or in the Terminal:  python app.py)
  Then open  http://127.0.0.1:5000  in Chrome or Edge.
  Stop with the red square in PyCharm (or Ctrl+C in the Terminal).

Notes
  * Do not open index.html directly; the page needs the Python server for predictions.
  * The app only listens on this computer (127.0.0.1). The model and patients are MIMIC-derived:
    keep them private (PhysioNet data use agreement). .gitignore already excludes them.
  * Manual entry: variables you do not type keep the typical value of non-septic test windows
    (from the pack). The 24 h window is reconstructed from 'now' and '6 h ago', so it is an
    approximation of a real window; the real-patient tab uses the exact windows.
  * If the page says "Model not loaded", the two files are missing from demo_pack.
  * If loading demo_patients.joblib fails with a numpy error, run:  pip install --upgrade numpy joblib
