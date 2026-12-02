"""Every role must work end to end: bank -> scoring -> gap report -> resources -> learning plan."""
from pathlib import Path

import pandas as pd

from modules.ai_service import generate_learning_plan
from modules.gap_analysis import generate_gap_report
from modules.recommendations import (
    duration_to_minutes, is_valid_url, load_resources, recommend_resources, resources_for_ai,
)
from modules.scoring import get_role_competencies, load_competencies, load_role_question_bank
from modules.simulation import zero_submission

ROOT = Path(__file__).resolve().parents[1]
COMPETENCIES = load_competencies(ROOT / "data" / "competencies.csv")
RESOURCES = load_resources(ROOT / "data" / "resources.csv")
ROLES = list(dict.fromkeys(c["role"] for c in COMPETENCIES))


def test_duration_to_minutes():
    assert duration_to_minutes("3 hours") == 180
    assert duration_to_minutes("3.5 hours") == 210
    assert duration_to_minutes("45 minutes") == 45
    assert duration_to_minutes("Self-paced") == 120
    assert duration_to_minutes("") == 120
    assert duration_to_minutes(None, default=60) == 60


def test_ai_resource_durations_are_all_positive_minutes():
    items = resources_for_ai(RESOURCES)
    assert len(items) == len(RESOURCES)
    assert all(isinstance(i["duration"], int) and i["duration"] > 0 for i in items)


def test_every_role_runs_end_to_end_with_working_links():
    for role in ROLES:
        questions = load_role_question_bank(ROOT / "data" / "questions", role)
        report = generate_gap_report(role, zero_submission(questions), questions, COMPETENCIES)
        assert report["valid"], (role, report["errors"])
        prerequisites = {c["skill_id"]: c["prerequisites"] for c in get_role_competencies(COMPETENCIES, role)}
        recs = recommend_resources(pd.DataFrame(report["rows"]), RESOURCES, prerequisites)
        assert not recs.empty, role
        for row in recs.to_dict("records"):
            if row["title"] != "No curated resource available":
                assert is_valid_url(row["url"]), (role, row["title"])
        scores = [{"skill_id": r["skill_id"], "skill_name": r["skill_name"], "current": r["current"],
                  "target": r["target"], "gap": r["gap"] or 0, "priority": r["priority"]} for r in report["rows"]]
        plan = generate_learning_plan(role, 5, scores, resources_for_ai(RESOURCES), prerequisites)
        assert plan["ok"] and plan["data"]["weeks"], role
