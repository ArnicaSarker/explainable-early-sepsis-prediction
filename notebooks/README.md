# Notebooks: run order

Run the notebooks in the order below. Each one reads the outputs of earlier notebooks (attach them on
Kaggle with **+ Add Input > Your Work**) and writes its own output folder. Only the final **v2** versions
are kept here; v2 contains the label corrections described in Section 4.4 of the thesis.

All notebooks are stored **without outputs** (see `scripts/clean_notebooks.py`).

## 01_mimic_preprocessing (MIMIC-IV v3.1)

| # | File | What it does | Main output |
|---|---|---|---|
| 1 | `00_phase0_variable_dictionary.ipynb` | Builds the dictionary of the 26 variables (item IDs, units, valid ranges) | variable dictionary |
| 2 | `01_phaseA1_cohort_and_suspicion_v2.ipynb` | Adult ICU stays of at least 24 h; suspected infection by the Seymour rule (antibiotic + culture, 72 h before to 24 h after) | cohort, suspicion times |
| 3 | `02_phaseA2_sofa_onset_v2.ipynb` | Hourly SOFA, Sepsis-3 onset (SOFA rise of 2 or more, 48 h before to 24 h after suspicion) | sepsis labels |
| 4 | `03_phaseB_hourly_grid.ipynb` | Hourly grid of the 26 variables (median per hour, urine summed) | `hourly_spine.parquet` |
| 5 | `04a_phaseC_quality_split.ipynb` | Quality checks and 70/15/15 patient-level split | `cohort_split.csv` |
| 6 | `04b_phaseC_relabel_v2.ipynb` | Applies the corrected v2 Sepsis-3 label to the split | relabelled `cohort_split.csv` |
| 7 | `05_phaseD_fitted_transforms.ipynb` | Imputation, masks, time since last measurement, scaling (fitted on train only) | `phaseD_features.parquet` |
| 8 | `06_phaseEF_windows_v2.ipynb` | Rolling 24 h windows from ICU hour 5; labels for 3, 6, 12 and 24 h; stop 2 h before onset | `window_index.csv` |

## 02_eicu_preprocessing (eICU-CRD v2.0)

Six notebooks following the same phases as MIMIC-IV, for the seven vital signs.
Cohort, suspicion and SOFA onset are combined in one notebook. Suspected infection uses at least
two antibiotic orders, because cultures are recorded for very few stays. The window notebook
includes its own leakage and consistency audits, so no separate Phase F notebook is needed.

| # | File | What it does | Main output |
|---|---|---|---|
| 1 | `01_eicu_phase0_variable_dictionary.ipynb` | Table checks and variable dictionary | variable dictionary |
| 2 | `02_eicu_phaseA_cohort_sofa_onset.ipynb` | Adult unit stays of at least 24 h, antibiotic-based suspicion, SOFA and Sepsis-3 onset | cohort and onset table |
| 3 | `03_eicu_phaseB_hourly_grid.ipynb` | Hourly grid of the seven vital signs (invasive BP first, cuff as fallback) | hourly grid |
| 4 | `04_eicu_phaseC_quality_split.ipynb` | Quality checks and patient-level split | split table |
| 5 | `05_eicu_phaseD_fitted_transforms.ipynb` | Masks, time since last measurement, imputation and scaling fitted on training data | transformed hourly features |
| 6 | `06_eicu_phaseE_windows_v3.ipynb` | Rolling 24 h windows from ICU hour 5, labels, and built-in audits | `window_index.csv` |

## 03_harmonized_transfer_label (MIMIC-IV with the eICU rule, used only for S4)

| # | File | What it does |
|---|---|---|
| 1 | `01_phaseA1_harmonized_suspicion.ipynb` | Suspected infection with the antibiotic-only rule |
| 2 | `02_phaseA2_harmonized_onset_v2.ipynb` | SOFA onset with the harmonised suspicion |
| 3 | `03_phaseEF_harmonized_windows_v2.ipynb` | Window index for the transfer experiments |

## 04_modelling

| # | File | What it does |
|---|---|---|
| 1 | `m00b_cohort_funnel.ipynb` | Cohort funnel and window counts for both databases |
| 2 | `m01_shared_loader.ipynb` | Writes `sepsis_loader.py`, the shared loader used by every later notebook |
| 3 | `m02_window_features.ipynb` | Nine summary features per variable (63 or 234 features) for the classical models |
| 4 | `m03_classical_models_v2.ipynb` | Logistic regression, random forest, XGBoost, time-only and bedside score baselines (S1 to S3, 4 horizons) |
| 5 | `m03b_extra_checks_v2.ipynb` | Extra checks on the classical models |
| 6 | `m04_grud.ipynb` | GRU-D (GPU) |
| 7 | `m04b_deep_model_tuning_v2.ipynb` | Hyperparameter search for GRU-D and the 1D-CNN |
| 8 | `m04c_compare_tuned_models_v2.ipynb` | Compares the tuned deep models with XGBoost at 6 h |
| 9 | `m05_cnn_v2.ipynb` | Dilated 1D-CNN (GPU) |
| 10 | `m06_transfer_zero_shot_v2.ipynb` | S4: MIMIC-IV to eICU-CRD and back, zero-shot |
| 11 | `m07_recalibration_finetuning_v2.ipynb` | S4: Platt recalibration and fine-tuning with 1% and 10% target data |

## 05_evaluation_xai

| # | File | What it does |
|---|---|---|
| 1 | `m08_statistical_evaluation_v2.ipynb` | AUROC/AUPRC with 500 stay-bootstrap CIs, paired tests with Holm correction, day 1 to 3 and time-matched AUROC |
| 2 | `m08b_validation_threshold_v2.ipynb` | Alarm threshold at 80% stay sensitivity, PPV, false alarms, warning time |
| 3 | `m09_explainability_v2.ipynb` | TreeSHAP, Integrated Gradients, permutation importance, deletion test, agreement, transfer shift |
| 4 | `m10_robustness_figures.ipynb` | Robustness checks and summary figures |
| 5 | `m11_s2_ablation_xai_v2.ipynb` | S2 group shares (SOFA, timing) and ablation without SOFA and timing features |
| 6 | `m11b_hour5_check_cases_v2.ipynb` | First-prediction-hour check and example cases |
| 7 | `m12_s2_grud_ablation_seeds.ipynb` | GRU-D without SOFA variables and seed robustness (GPU) |
| 8 | `m13_s2_calibration_v2.ipynb` | Calibration of the S2 models (ECE, slope, Brier) |
| 9 | `m14_cohort_characteristics_v2.ipynb` | Cohort table (age, sex, length of stay, prevalence) |

## 06_label_checks_and_final

| # | File | What it does |
|---|---|---|
| 1 | `m15_label_sensitivity_late_onset_v2.ipynb` | Results on stays with onset after 24 h |
| 2 | `m16_label_sensitivity_alternative_label_v2.ipynb` | Results with an alternative (antibiotic-based) label |
| 3 | `m17a_label_audit.ipynb` | How sensitive the onset is to implementation choices |
| 4 | `m17b_elapsed_time_control.ipynb` | Whether the timing signal is more than elapsed ICU time |
| 5 | `m17c_robust_onset_check.ipynb` | Results on stays with a measurement-robust onset |
| 6 | `m18_final_metrics_xai.ipynb` | Threshold metrics, ROC/PR curves, SHAP plots, PDP/ICE, LIME, counterfactuals, risk categories |
| 7 | `m18g_demo_pack.ipynb` | Exports the trained S2 XGBoost and example test patients for the local web app (**private output**) |
