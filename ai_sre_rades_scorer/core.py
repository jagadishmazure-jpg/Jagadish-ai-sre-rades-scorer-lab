"""RADES scorer: Rate, Accuracy (diagnosability), Duration, Errors, Saturation.

Fictional, offline, standard library only. Each signal scores 0-100
(100 = healthy). Weights are teaching heuristics.
"""
from __future__ import annotations

def _clamp(v): return max(0.0,min(100.0,float(v)))
def _ratio_score(value, budget):
    if budget<=0: raise ValueError("budget must be > 0")
    if value<0: raise ValueError("value must be >= 0")
    return _clamp(100.0 - max(0.0,(value/budget-1.0))*100.0) if value>budget else 100.0

def score_rate(actual_rps, expected_rps):
    if expected_rps<=0: raise ValueError("expected_rps must be > 0")
    if actual_rps<0: raise ValueError("actual_rps must be >= 0")
    deviation=abs(actual_rps-expected_rps)/expected_rps
    return _clamp(100-100*deviation)

def score_accuracy(*, telemetry_coverage=1.0, doc_freshness=1.0, trace_completeness=1.0):
    """Diagnosability ceiling: can this system be diagnosed at all? Inputs 0-1."""
    for v in (telemetry_coverage,doc_freshness,trace_completeness):
        if not 0<=v<=1: raise ValueError("accuracy inputs must be 0..1")
    return _clamp(100*(0.4*telemetry_coverage+0.3*doc_freshness+0.3*trace_completeness))

def score_duration(*, ttft_ms=300, retrieval_ms=200, tool_ms=200, total_ms=1200,
                   ttft_budget_ms=800, retrieval_budget_ms=600,
                   tool_budget_ms=1000, total_budget_ms=3000):
    parts=[_ratio_score(ttft_ms,ttft_budget_ms),_ratio_score(retrieval_ms,retrieval_budget_ms),
           _ratio_score(tool_ms,tool_budget_ms),_ratio_score(total_ms,total_budget_ms)]
    return _clamp(sum(parts)/len(parts))

def score_errors(*, total_requests=1000, hard_errors=0, soft_errors=0):
    """Hard: 5xx/timeouts. Soft: fallbacks, empty retrieval, refusals, safety triggers."""
    if total_requests<=0: raise ValueError("total_requests must be > 0")
    if hard_errors<0 or soft_errors<0: raise ValueError("errors must be >= 0")
    hard_rate=hard_errors/total_requests; soft_rate=soft_errors/total_requests
    return _clamp(100-400*hard_rate-150*soft_rate)

def score_saturation(*, gpu_mem_pct=50, kv_cache_pct=50, token_budget_pct=50, vector_latency_ms=50,
                     vector_budget_ms=200):
    for v in (gpu_mem_pct,kv_cache_pct,token_budget_pct):
        if not 0<=v<=100: raise ValueError("saturation pct must be 0..100")
    def pct_score(p): return 100.0 if p<=70 else _clamp(100-(p-70)*3)
    parts=[pct_score(gpu_mem_pct),pct_score(kv_cache_pct),pct_score(token_budget_pct),
           _ratio_score(vector_latency_ms,vector_budget_ms)]
    return _clamp(sum(parts)/len(parts))

def score_rades(**kw):
    signals={
      "rate":score_rate(kw.get("actual_rps",100),kw.get("expected_rps",100)),
      "accuracy":score_accuracy(telemetry_coverage=kw.get("telemetry_coverage",1.0),
                                doc_freshness=kw.get("doc_freshness",1.0),
                                trace_completeness=kw.get("trace_completeness",1.0)),
      "duration":score_duration(ttft_ms=kw.get("ttft_ms",300),retrieval_ms=kw.get("retrieval_ms",200),
                                tool_ms=kw.get("tool_ms",200),total_ms=kw.get("total_ms",1200)),
      "errors":score_errors(total_requests=kw.get("total_requests",1000),
                            hard_errors=kw.get("hard_errors",0),soft_errors=kw.get("soft_errors",0)),
      "saturation":score_saturation(gpu_mem_pct=kw.get("gpu_mem_pct",50),kv_cache_pct=kw.get("kv_cache_pct",50),
                                    token_budget_pct=kw.get("token_budget_pct",50),
                                    vector_latency_ms=kw.get("vector_latency_ms",50)),
    }
    signals={k:round(v,1) for k,v in signals.items()}
    overall=round(sum(signals.values())/len(signals),1)
    verdict="healthy" if overall>=85 else "degraded" if overall>=65 else "critical"
    return {"signals":signals,"overall":overall,"verdict":verdict,"weakest":weakest_signal(signals)}

def weakest_signal(signals):
    return min(signals, key=lambda k: signals[k])
