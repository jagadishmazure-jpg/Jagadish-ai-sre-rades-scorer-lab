import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from ai_sre_rades_scorer.core import score_rades
print("healthy:",score_rades())
print("soft-error storm:",score_rades(soft_errors=180,hard_errors=2))
print("undiagnosable:",score_rades(telemetry_coverage=0.3,doc_freshness=0.2,trace_completeness=0.4))
print("saturated:",score_rades(gpu_mem_pct=96,kv_cache_pct=93,token_budget_pct=90,vector_latency_ms=420))
