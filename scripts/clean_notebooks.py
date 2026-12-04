"""Remove outputs and Kaggle metadata from every notebook before committing.

Notebook outputs can contain rows of MIMIC-IV / eICU-CRD data (for example df.head()),
which must never be published. Run from the repository root:

    python scripts/clean_notebooks.py

Then check `git status` and commit. Needs only the standard library.
"""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "notebooks"
n = 0
for nb_path in sorted(root.rglob("*.ipynb")):
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        cell.get("metadata", {}).pop("execution", None)
        cell.get("metadata", {}).pop("trusted", None)
        cell.pop("attachments", None)
        cell.get("metadata", {}).pop("papermill", None)
    meta = nb.get("metadata", {})
    for key in ["kaggle", "widgets", "papermill"]:
        meta.pop(key, None)
    nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    n += 1
    print("cleaned", nb_path.relative_to(root.parent))
print(f"{n} notebooks cleaned")
