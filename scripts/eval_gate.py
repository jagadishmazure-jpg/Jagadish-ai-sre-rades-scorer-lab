import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from ai_sre_rades_scorer.core import score_rades
r=score_rades(); print(r)
ok=r["overall"]>=85 and min(r["signals"].values())>=70
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
