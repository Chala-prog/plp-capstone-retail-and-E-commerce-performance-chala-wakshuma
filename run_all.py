"""Re-create every table, number and chart:  python run_all.py"""
import subprocess, sys, time
from pathlib import Path
SRC = Path(__file__).parent / "src"
STEPS = ["step0_get_data.py", "step1_audit_clean_load.py", "step2_rfm.py", "step3_sql_analysis.py",
         "step4_eda_kpi_stats.py", "step5_exports.py"]
for s in STEPS:
    t = time.time(); print(f"\n>>> {s}")
    subprocess.run([sys.executable, s], cwd=SRC, check=True)
    print(f"    done in {time.time()-t:.0f}s")
print("\nAll steps complete. Outputs in outputs/ and dashboard/data/.")
