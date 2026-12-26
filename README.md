# AI SRE RADES Scorer Lab

By Aventure Cloud

Fictional, offline lab scoring RADES: Rate, Accuracy (diagnosability ceiling
from telemetry coverage, documentation freshness, trace completeness),
Duration (time-to-first-token, retrieval, tool, total), Errors (hard plus
soft: fallbacks, empty retrieval, refusals), Saturation (GPU memory, KV
cache, token budget, vector-index latency). Standard library only.

## How to run
    python scripts/demo.py
    python scripts/eval_gate.py
    python -m pytest -q

## Honest limits
Weights and budgets are teaching heuristics, not production thresholds.
Accuracy here is a proxy for diagnosability, not answer correctness.
Real systems calibrate each signal against their own SLOs and traffic.
