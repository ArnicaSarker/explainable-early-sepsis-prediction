# Figure scripts

* `make_figures.py` redraws the result figures of the thesis as vector PDF (Times New Roman when
  installed). It uses only aggregate result tables in `data/` (AUROC with confidence intervals,
  importance shares, deletion test, IG time profile, ablation); no patient-level data.
* `pipeline/` draws the framework and preprocessing figures as SVG
  (`python fig_pipeline.py`, `python fig_preproc2.py`; convert to PDF with Inkscape or `rsvg-convert`).

```bash
cd figures
python make_figures.py      # writes pdf/*.pdf
```
