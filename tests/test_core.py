import pytest
from ai_sre_rades_scorer.core import score_rades, score_rate, score_accuracy, score_duration, score_errors, score_saturation, weakest_signal

def test_healthy_overall(): assert score_rades()["verdict"]=="healthy"
def test_signals_present(): assert set(score_rades()["signals"])=={"rate","accuracy","duration","errors","saturation"}
def test_rate_exact(): assert score_rate(100,100)==100
def test_rate_half(): assert score_rate(50,100)==50
def test_rate_double_zero(): assert score_rate(200,100)==0
def test_accuracy_full(): assert score_accuracy()==100
def test_accuracy_zero(): assert score_accuracy(telemetry_coverage=0,doc_freshness=0,trace_completeness=0)==0
def test_accuracy_partial(): assert 0<score_accuracy(telemetry_coverage=0.5)<100
def test_duration_within_budget(): assert score_duration()==100
def test_duration_slow_total(): assert score_duration(total_ms=9000)<100
def test_errors_none(): assert score_errors()==100
def test_hard_worse_than_soft(): assert score_errors(hard_errors=10)<score_errors(soft_errors=10)
def test_soft_errors_penalised(): assert score_errors(soft_errors=100)<100
def test_saturation_low_ok(): assert score_saturation()==100
def test_saturation_gpu_hot(): assert score_saturation(gpu_mem_pct=99)<100
def test_saturation_kv_hot(): assert score_saturation(kv_cache_pct=95)<score_saturation(kv_cache_pct=50)
def test_saturation_vector_slow(): assert score_saturation(vector_latency_ms=1000)<100
def test_weakest_named():
    r=score_rades(telemetry_coverage=0,doc_freshness=0,trace_completeness=0); assert r["weakest"]=="accuracy"
def test_critical_verdict():
    r=score_rades(actual_rps=10,hard_errors=200,soft_errors=200,gpu_mem_pct=100); assert r["verdict"]=="critical"
def test_weakest_helper(): assert weakest_signal({"a":10,"b":90})=="a"
def test_invalid_accuracy():
    with pytest.raises(ValueError): score_accuracy(telemetry_coverage=2)
def test_invalid_requests():
    with pytest.raises(ValueError): score_errors(total_requests=0)
