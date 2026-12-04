# Explainable Early Sepsis Prediction on MIMIC-IV and eICU-CRD

Code for the BSc thesis *Early Sepsis Prediction Using ICU Time-Series Data with Explainable and Resource-Adaptive AI*
(Department of Computer Science and Engineering, University of Asia Pacific, 2026).

The project predicts the onset of sepsis (Sepsis-3) 3, 6, 12 and 24 hours ahead from hourly ICU data,
compares classical and deep learning models in two public databases, tests transfer between them, and
audits what the explanations of the models actually rely on.

![Pipeline](docs/figures/pipeline.png)

> **No patient data, prediction files or trained models are included in this repository.**
> MIMIC-IV and eICU-CRD are credentialed PhysioNet databases. To run the code you need your own
> PhysioNet access (see [Data access](#data-access)).

---

## Main results (6 h horizon, test split)

| Setting | Data | Best model | AUROC |
|---|---|---|---|
| S1 | MIMIC-IV, 7 vital signs | 1D-CNN | 0.747 |
| S2 | MIMIC-IV, 26 variables | **XGBoost** | **0.825** |
| S3 | eICU-CRD, 7 vital signs | 1D-CNN | 0.789 |
| S4 | Transfer MIMIC-IV to eICU-CRD (zero-shot) | GRU-D | 0.769 |

* Bedside scores (SIRS, qSOFA, NEWS) reached 0.52 to 0.55; a baseline that knows only the time since ICU admission reached 0.722.
* S2 XGBoost was well calibrated (ECE 0.0002, calibration slope 0.97).
* Transfer to a new database cost up to 0.10 AUROC; recalibration with 1% of local data restored realistic risk levels.
* About 48% of the SHAP attribution came from the ten variables that also define the Sepsis-3 label and 22% from the timing of measurements, yet removing the SOFA variables cost only 0.051 AUROC.

![AUROC by setting](docs/figures/auroc_settings.png)

---

## Repository structure

```
explainable-early-sepsis-prediction/
├── notebooks/
│   ├── 01_mimic_preprocessing/         cohort, Sepsis-3 label, hourly grid, windows (MIMIC-IV)
│   ├── 02_eicu_preprocessing/          the same steps for eICU-CRD
│   ├── 03_harmonized_transfer_label/   antibiotic-based MIMIC-IV label for the transfer setting
│   ├── 04_modelling/                   loader, features, LR, RF, XGBoost, GRU-D, 1D-CNN, transfer
│   ├── 05_evaluation_xai/              statistics, alarms, calibration, SHAP, IG, ablation
│   └── 06_label_checks_and_final/      label audit, sensitivity checks, final metrics, demo pack
├── web_app/        local web prototype (Flask + HTML/CSS/JS) for the trained S2 XGBoost model
├── figures/        scripts that redraw the thesis figures as vector PDF
├── scripts/        clean_notebooks.py (removes outputs before committing)
├── docs/figures/   images used in this README
├── requirements.txt
└── LICENSE
```

The run order of every notebook, with its inputs and outputs, is listed in
[notebooks/README.md](notebooks/README.md).

---

## Data access

1. Create a PhysioNet account and complete the required human-subjects research training (CITI "Data or Specimens Only Research").
2. Request credentialed access and sign the data use agreements for
   [MIMIC-IV v3.1](https://physionet.org/content/mimiciv/3.1/) and
   [eICU-CRD v2.0](https://physionet.org/content/eicu-crd/2.0/).
3. Add the databases to Kaggle as **private** datasets (or link them from PhysioNet on Google Cloud).

Never upload the raw data, intermediate parquet/CSV files, prediction files, trained models or notebook
outputs to a public place. PhysioNet treats models trained on these data as sensitive.

---

## How to reproduce

All notebooks were run on [Kaggle](https://www.kaggle.com/) (CPU sessions with up to 30 GB RAM for
preprocessing and classical models, a GPU session for GRU-D and the 1D-CNN).

1. Upload a notebook to Kaggle (**Create > New Notebook > File > Import Notebook**).
2. Attach the raw database and the outputs of the earlier notebooks it needs (**+ Add Input > Your Work**).
   Each notebook finds its input files by name, so the folder layout does not matter.
3. Run all cells. Save the output as a private Kaggle dataset so later notebooks can attach it.
4. Follow the order in [notebooks/README.md](notebooks/README.md).

Local Python (optional, for the web app and figure scripts):

```bash
pip install -r requirements.txt
```

---

## Web prototype

`web_app/` runs the trained S2 XGBoost model on a local computer and shows the risk, the risk category
and the TreeSHAP explanation. The model files are **not** included; they are created by
`notebooks/06_label_checks_and_final/m18g_demo_pack.ipynb` and must stay private.
See [web_app/README.txt](web_app/README.txt).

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
  year   = {2026}
}
```

## License

The code is released under the MIT License (see [LICENSE](LICENSE)). This licence covers the code only,
not the MIMIC-IV or eICU-CRD data, which remain under their PhysioNet data use agreements.

This is a research prototype. It is not a medical device and must not be used for patient care.
