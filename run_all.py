"""Re-create every table, number and chart:  python run_all.py   (about 2-4 minutes)

1. src/step0_get_data.py          get / convert the raw data
2. notebooks/01_cleaning.ipynb    audit, clean, cleaning log, load SQLite
3. notebooks/02_eda.ipynb         univariate, time series, RFM, bivariate, segmentation
4. notebooks/03_analysis.ipynb    SQL results, KPI scorecard, statistical tests, scenario
5. src/export_reports.py          reports/stakeholder_summary.xlsx, dashboard.png, visual_report.pdf, dashboard/data/
"""
import subprocess, sys, time
from pathlib import Path
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ["01_cleaning.ipynb", "02_eda.ipynb", "03_analysis.ipynb"]

def run(label, fn):
    t = time.time(); print(f"\n>>> {label}"); fn(); print(f"    done in {time.time() - t:.0f}s")

def script(name):
    return lambda: subprocess.run([sys.executable, name], cwd=ROOT / "src", check=True)

def notebook(name):
    def go():
        path = ROOT / "notebooks" / name
        nb = nbformat.read(path, as_version=4)
        ExecutePreprocessor(timeout=900, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(path.parent)}})
        nbformat.write(nb, path)
    return go

if __name__ == "__main__":
    run("step0_get_data.py", script("step0_get_data.py"))
    for n in NOTEBOOKS:
        run(n, notebook(n))
    run("export_reports.py", script("export_reports.py"))
    print("\nAll steps complete. See reports/, outputs/ and dashboard/data/.")
