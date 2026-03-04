import os
import json
from typing import Dict, Any, List

RULES_DIR = os.path.join(os.path.dirname(__file__), "rules")


def _load_rules_for_crop(crop: str) -> List[Dict[str, Any]]:
    path = os.path.join(RULES_DIR, f"{crop}.json")
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("rules", [])


def _evaluate_condition(param_val, op: str, test_val) -> bool:
    try:
        if op == "<":
            return param_val < test_val
        if op == "<=":
            return param_val <= test_val
        if op == ">":
            return param_val > test_val
        if op == ">=":
            return param_val >= test_val
        if op == "==":
            return param_val == test_val
        if op == "!=":
            return param_val != test_val
    except Exception:
        return False
    return False


def evaluate_rules(profile: Dict[str, Any], weather: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Evaluate rules for the farmer's crop given the normalized weather dict.
    weather expected shape: {"current": {...}, "forecast": [{...}, ...]}
    Returns list of matched rule outcomes with advice strings.
    """
    crop = profile.get("main_crop")
    rules = _load_rules_for_crop(crop)
    # compute some aggregate params
    forecast = weather.get("forecast", [])
    forecast_rain = sum([d.get("rain_mm", 0.0) for d in forecast])
    current_temp = weather.get("current", {}).get("temperature_c")
    outcomes = []
    for rule in rules:
        all_ok = True
        for cond in rule.get("conditions", []):
            param = cond.get("param")
            op = cond.get("op") or cond.get("op")
            value = cond.get("value")
            # map param names to actual values
            if param == "forecast_rain_mm_next_3_days":
                param_val = forecast_rain
            elif param == "current_temperature_c":
                param_val = current_temp
            else:
                # unknown param - skip rule
                param_val = None
            if param_val is None:
                all_ok = False
                break
            if not _evaluate_condition(param_val, op, value):
                all_ok = False
                break
        if all_ok:
            outcomes.append({
                "rule_id": rule.get("rule_id"),
                "crop": crop,
                "actions": rule.get("actions"),
                "severity": rule.get("severity"),
                "description": rule.get("description"),
            })
    return outcomes

