import tempfile
import os
import json
from backend.rule_engine import evaluate_rules


def make_profile():
    return {"main_crop": "maize", "province": "Copperbelt", "district": "Ndola", "irrigation": False}


def test_maize_drought_rule_matches():
    profile = make_profile()
    weather = {"current": {"temperature_c": 33}, "forecast": [{"rain_mm": 0}, {"rain_mm": 1}, {"rain_mm": 2}]}
    outcomes = evaluate_rules(profile, weather)
    assert any(o.get("rule_id") == "maize_drought_mulch" for o in outcomes)


def test_maize_heavy_rain_rule_not_match():
    profile = make_profile()
    weather = {"current": {"temperature_c": 22}, "forecast": [{"rain_mm": 0}, {"rain_mm": 1}, {"rain_mm": 2}]}
    outcomes = evaluate_rules(profile, weather)
    assert all(o.get("rule_id") != "maize_heavy_rain_draining" for o in outcomes)

