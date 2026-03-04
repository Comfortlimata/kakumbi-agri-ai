import random
from typing import Dict, Any, List
from .crop_facts import load_crop_facts
from .i18n import t

# Simple local templating enhancer. For production you can wire an LLM here behind a feature flag.


def _pick_fact(crop: str) -> str:
    facts = load_crop_facts(crop)
    if not facts:
        return ""
    return random.choice(facts)


def enhance_advice(profile: Dict[str, Any], weather: Dict[str, Any], rule_outcomes: List[Dict[str, Any]], lang: str = "en") -> Dict[str, Any]:
    crop = profile.get("main_crop")
    irrigation = profile.get("irrigation")
    province = profile.get("province")
    district = profile.get("district")

    # summary from rule outcomes
    if not rule_outcomes:
        summary = t("no_issues_detected", lang) if t("no_issues_detected", lang) else "No immediate issues detected. Continue normal activities."
    else:
        msgs = []
        for ro in rule_outcomes:
            msgs.extend(ro.get("actions", []))
        summary = " ".join(msgs)

    # three day plan: simple mapping based on rule actions
    three_day = []
    if rule_outcomes:
        # day 1: immediate actions
        day1 = []
        for ro in rule_outcomes:
            day1.extend(ro.get("actions", [])[:2])
        three_day.append("; ".join(day1) or t("no_action", lang))
        # day 2: monitoring / follow-ups
        three_day.append(t("monitor_moisture_and_wait", lang) or "Monitor soil moisture; avoid unnecessary inputs.")
        # day 3: contingency
        three_day.append(t("reassess_and_plan", lang) or "Reassess conditions and follow up as needed.")
    else:
        three_day = [t("normal_care_day1", lang) or "Maintain regular crop care.", t("normal_care_day2", lang) or "Monitor crop and weather.", t("normal_care_day3", lang) or "Prepare for next activities.")]

    fact = _pick_fact(crop)
    if fact and lang != "en":
        # If translations exist for facts they should be added by admin; fallback to English fact.
        fact = fact

    return {
        "summary": summary,
        "three_day_plan": three_day,
        "fun_fact": fact,
    }

# helper loader for crop facts file



