# Figure scripts

All figures are written as vector PDF with selectable text (Times New Roman when installed, Liberation
Serif otherwise). They use only aggregate results, never patient-level data.

| Folder / file | Figures | How to run |
|---|---|---|
| `make_figures.py` | result figures (AUROC by setting, horizons, alarms, transfer, recalibration, SHAP groups, deletion test, IG profile, ablation, cohort and variable charts) | `python make_figures.py` (writes `pdf/*.pdf` from the tables in `data/`) |
| `pipeline/fig_pipeline.py` | overall framework (Fig. 3.1) | `python fig_pipeline.py`, then `rsvg-convert -f pdf -o fig_pipeline.pdf fig_pipeline_journal.svg` |
| `pipeline/fig_preproc2.py` | MIMIC-IV and eICU-CRD preprocessing steps (Figs. 4.5 and 4.6) | `python fig_preproc2.py`, then convert each SVG to PDF the same way |
| `gantt/project_gantt.drawio` | project schedule (Fig. 6.1) | open in [draw.io](https://app.diagrams.net), edit, then **File > Export as > PDF** with "Crop" ticked |
| `gantt/make_gantt_drawio.py` | regenerates the draw.io file and an SVG preview | `python make_gantt_drawio.py` |

`pipeline/icons.py` holds the small SVG drawing helpers (text, boxes, arrows) used by the pipeline scripts.
