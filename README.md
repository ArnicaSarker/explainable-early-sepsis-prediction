# Early Sepsis Prediction Using ICU Time-Series Data with Explainable and Resource-Adaptive AI

Code for our BSc thesis in the Department of Computer Science and Engineering, University of Asia Pacific (2026).

The project predicts the onset of sepsis (Sepsis-3) 3, 6, 12 and 24 hours ahead from hourly ICU data. It
compares bedside scores, classical models and deep sequence models in two public databases, tests transfer
from one database to the other, and checks what the model explanations actually rely on.

![Pipeline](docs/figures/pipeline.png)

> **This repository contains code only.** It includes no patient data, prediction files or trained models,
> and every notebook has had its outputs removed. MIMIC-IV and eICU-CRD are credentialed PhysioNet
> databases, so you need your own access to run the code (see [Data access](#data-access)).

---

## Main results

Test split, 6 hour horizon, 95% stay-level bootstrap intervals in the thesis.

| Setting | Data | Best model | AUROC |
|---|---|---|---|
| S1 | MIMIC-IV, 7 vital signs | 1D-CNN | 0.747 |
| S2 | MIMIC-IV, 26 variables | **XGBoost** | **0.825** |
| S3 | eICU-CRD, 7 vital signs | 1D-CNN | 0.789 |
| S4 | Transfer MIMIC-IV to eICU-CRD (zero-shot) | GRU-D | 0.769 |

* Bedside scores (SIRS, qSOFA, NEWS) reached 0.52 to 0.55. A baseline that only knows the time since ICU
  admission reached 0.722, so every model is also compared against elapsed time.
* S2 XGBoost was well calibrated (ECE 0.0002, slope 0.97). Its risk categories use thresholds chosen on the
  validation split: moderate from 1.18% and high from 2.41%.
* Moving a model to the other database cost up to 0.10 AUROC. Recalibration with 1% of local data brought
  predicted risk back to realistic levels.
* About 48% of the SHAP attribution came from the ten variables that also define the Sepsis-3 label, and 22%
  from when tests were taken rather than their values. Removing the SOFA variables still cost only 0.051 AUROC.

![AUROC by setting](docs/figures/auroc_settings.png)

---

## Method in brief

* **Cohort:** adults with an ICU stay of at least 24 hours; stays with poor vital-sign coverage or long gaps removed.
* **Label:** Sepsis-3 onset, defined as suspected infection plus a SOFA rise of at least 2 points. MIMIC-IV uses
  antibiotics with a culture (Seymour rule); eICU-CRD uses at least two antibiotic orders. For transfer
  (S4), MIMIC-IV is relabelled with the eICU rule.
* **Windows:** rolling 24 hour look-back windows from ICU hour 5, stopping 2 hours before onset.
* **Features:** 26 variables summarised nine ways (last, mean, min, max, std, slope, fraction measured, hours
  since last value, 6 hour change), giving 234 features. The deep models receive the hourly values, masks and time gaps.
* **Split:** 70 / 15 / 15 by patient, so no patient appears in more than one split.
* **Models:** SIRS, qSOFA, NEWS, a time-only baseline, logistic regression, random forest, XGBoost, GRU-D and a dilated 1D-CNN.
* **Explanation and audit:** TreeSHAP, Integrated Gradients, permutation importance, PDP/ICE, LIME and
  counterfactuals, plus deletion tests, ablations without SOFA or timing features, and label sensitivity checks.

---

## Repository structure

```
explainable-early-sepsis-prediction/
├── notebooks/                          44 Kaggle notebooks, outputs removed
│   ├── 01_mimic_preprocessing/         8  cohort, Sepsis-3 label, hourly grid, windows (MIMIC-IV)
│   ├── 02_eicu_preprocessing/          6  the same steps for eICU-CRD
│   ├── 03_harmonized_transfer_label/   3  antibiotic-based MIMIC-IV label for the transfer setting
│   ├── 04_modelling/                   11 loader, features, LR, RF, XGBoost, GRU-D, 1D-CNN, transfer
│   ├── 05_evaluation_xai/              9  statistics, thresholds, calibration, SHAP, IG, ablation
│   └── 06_label_checks_and_final/      7  label audit, sensitivity checks, final metrics, demo pack
├── web_app/        local web prototype (Flask + HTML/CSS/JS) for the trained S2 XGBoost model
├── figures/        scripts for the thesis figures (results, pipeline, preprocessing, Gantt chart)
├── scripts/        clean_notebooks.py, which removes outputs before committing
├── docs/figures/   images used in this README
├── requirements.txt
└── LICENSE
```

The run order of every notebook, with its inputs and main outputs, is in [notebooks/README.md](notebooks/README.md).

---

## Data access

1. Create a PhysioNet account and complete the required human-subjects training (CITI "Data or Specimens Only Research").
2. Request credentialed access and sign the data use agreements for
   [MIMIC-IV v3.1](https://physionet.org/content/mimiciv/3.1/) and
   [eICU-CRD v2.0](https://physionet.org/content/eicu-crd/2.0/).
3. Add the databases to Kaggle as **private** datasets, or link them from PhysioNet on Google Cloud.

Do not upload raw data, intermediate parquet or CSV files, prediction files, trained models or notebook
outputs anywhere public. PhysioNet treats models trained on these data as sensitive.

---

## How to reproduce

All notebooks were run on [Kaggle](https://www.kaggle.com/): CPU sessions with up to 30 GB RAM for
preprocessing and the classical models, and a GPU session for GRU-D and the 1D-CNN.

1. Import a notebook on Kaggle (**Create > New Notebook > File > Import Notebook**).
2. Attach the raw database and the outputs of the earlier notebooks it needs (**+ Add Input > Your Work**).
   Each notebook finds its input files by name, so the folder layout does not matter.
3. Run all cells, then save the output as a private Kaggle dataset so later notebooks can attach it.
4. Follow the order in [notebooks/README.md](notebooks/README.md): MIMIC-IV preprocessing, eICU-CRD
   preprocessing, the harmonised label, then M00 to M18.

For the web app and the figure scripts on your own computer:

```bash
pip install -r requirements.txt
```

Before committing a notebook you have run, remove its outputs:

```bash
python scripts/clean_notebooks.py
```

---

## Web prototype

`web_app/` runs the trained S2 XGBoost model locally. You can type in measurements or pick a held-out
test patient, and the page shows the risk, its category and the TreeSHAP explanation.

```bash
cd web_app
pip install -r requirements.txt
python check_pack.py     # should end with ALL CHECKS PASSED
python app.py            # then open http://127.0.0.1:5000
```

The model files are **not** in this repository. Create them with
`notebooks/06_label_checks_and_final/m18g_demo_pack.ipynb` and copy them into `web_app/demo_pack/`.
They are derived from MIMIC-IV and must stay private. The app only listens on your own computer.
Full steps are in [web_app/README.txt](web_app/README.txt).

![Web prototype](docs/figures/web_app.png)

---

## Team

* Arnica Sarker (22201015)
* Julias Uddin Khan (22201034)
* Sanjida Rahman Toma (22201187)

Supervisor: Molla Rashied Hussein, Assistant Professor, Dept. of CSE, University of Asia Pacific<br>
Co-supervisor: Nayeema Sultana, Lecturer, Dept. of CSE, University of Asia Pacific

## Citation

```bibtex
@thesis{sarker2026sepsis,
  title  = {Early Sepsis Prediction Using ICU Time-Series Data with Explainable and Resource-Adaptive AI},
  author = {Sarker, Arnica and Khan, Julias Uddin and Toma, Sanjida Rahman},
  school = {University of Asia Pacific},
  type   = {BSc thesis},
  year   = {2026},
  url    = {https://github.com/ArnicaSarker/explainable-early-sepsis-prediction}
}
```

## License

The code is released under the MIT License (see [LICENSE](LICENSE)). The licence covers the code only, not
the MIMIC-IV or eICU-CRD data, which stay under their PhysioNet data use agreements.

This is a research prototype. It is not a medical device and must not be used for patient care.
