"""Resource catalogue and Resources-page logic (search, filters, grouping, link hygiene)."""
import tempfile
from pathlib import Path

import pandas as pd

from modules.recommendations import (
    attach_competencies, filter_resources, group_by_module, is_valid_url, load_resources,
    recommend_resources, validate_resources,
)
from modules.scoring import load_competencies

ROOT = Path(__file__).resolve().parents[1]
COMPETENCIES = load_competencies(ROOT / "data" / "competencies.csv")
RESOURCES = load_resources(ROOT / "data" / "resources.csv")
CATALOGUE = attach_competencies(RESOURCES, COMPETENCIES)

# The 40 links supplied for the eight roles: (role, link title as stored in data/resources.csv)
PROVIDED = [
    ("Data Analyst", "Microsoft Learn - Data Analytics"), ("Data Analyst", "Microsoft Learn - Prepare Data"),
    ("Data Analyst", "PostgreSQL Tutorial"), ("Data Analyst", "Python Documentation"),
    ("Data Analyst", "Pandas Documentation"),
    ("Backend Developer", "Node.js Official Learning"), ("Backend Developer", "Express.js Documentation"),
    ("Backend Developer", "PostgreSQL Tutorial"), ("Backend Developer", "MongoDB University"),
    ("Backend Developer", "MDN HTTP Documentation"),
    ("Full-Stack Developer", "MDN Web Development"), ("Full-Stack Developer", "React Official Tutorial"),
    ("Full-Stack Developer", "Node.js Learning"), ("Full-Stack Developer", "Express.js Guide"),
    ("Full-Stack Developer", "GitHub Skills"),
    ("DevOps Engineer", "Docker Learning"), ("DevOps Engineer", "Kubernetes Basics"),
    ("DevOps Engineer", "GitHub Actions Documentation"), ("DevOps Engineer", "HashiCorp Terraform Tutorials"),
    ("DevOps Engineer", "Linux Foundation Training"),
    ("UI/UX Designer", "Figma Design Principles"), ("UI/UX Designer", "Figma UX Design Guide"),
    ("UI/UX Designer", "Google UX Design Course"), ("UI/UX Designer", "W3C WCAG Guidelines"),
    ("UI/UX Designer", "Google Material Design"),
    ("Machine Learning Engineer", "Google Machine Learning Crash Course"),
    ("Machine Learning Engineer", "Scikit-learn Documentation"),
    ("Machine Learning Engineer", "TensorFlow Tutorials"), ("Machine Learning Engineer", "PyTorch Tutorials"),
    ("Machine Learning Engineer", "Kaggle Learn"),
    ("Cloud Architect", "AWS Well-Architected Framework"), ("Cloud Architect", "Azure Fundamentals"),
    ("Cloud Architect", "Google Cloud Training"), ("Cloud Architect", "Cloud Architect Learning Path"),
    ("Cloud Architect", "Terraform Tutorials"),
    ("Cybersecurity Analyst", "Cyber Security 101"), ("Cybersecurity Analyst", "OWASP Top 10 (2025)"),
    ("Cybersecurity Analyst", "Security Operations Analyst Learning Path"),
    ("Cybersecurity Analyst", "Cisco Networking Academy"), ("Cybersecurity Analyst", "NIST Cybersecurity Framework"),
]


def test_catalogue_passes_validation():
    assert validate_resources(RESOURCES, COMPETENCIES) == []


def test_every_provided_link_is_listed_under_its_role():
    present = {(r["role"], r["title"]) for r in CATALOGUE.to_dict("records")}
    missing = [item for item in PROVIDED if item not in present]
    assert len(PROVIDED) == 40
    assert not missing, missing


def test_every_link_is_https_and_has_a_topic():
    for row in RESOURCES.to_dict("records"):
        assert row["url"].startswith("https://"), row["resource_id"]
        assert row["topic"].strip(), row["resource_id"]


def test_every_role_has_resources_and_every_resource_is_shown():
    roles = {c["role"] for c in COMPETENCIES}
    assert set(CATALOGUE["role"]) == roles
    assert len(CATALOGUE) == len(RESOURCES)        # nothing silently dropped


def test_recommendations_now_cover_the_new_roles():
    gaps = [{"skill_id": "DEVOP_02", "skill_name": "Containers", "gap": 40, "priority": "High"}]
    result = recommend_resources(gaps, RESOURCES)
    assert set(result["title"]) == {"Docker Learning", "Kubernetes Basics"}
    assert all(result["url"].str.startswith("https://"))


def test_filter_by_role():
    part = filter_resources(CATALOGUE, role="DevOps Engineer")
    assert set(part["role"]) == {"DevOps Engineer"} and len(part) == 5
    assert len(filter_resources(CATALOGUE, role="All roles")) == len(CATALOGUE)


def test_search_matches_words_in_any_order_and_ignores_case():
    a = filter_resources(CATALOGUE, query="power bi")
    b = filter_resources(CATALOGUE, query="BI POWER")
    assert set(a["resource_id"]) == set(b["resource_id"]) and len(a) >= 2


def test_search_matches_topic_module_and_website():
    assert "Google UX Design Course" in set(filter_resources(CATALOGUE, query="coursera")["title"])
    assert "Kubernetes Basics" in set(filter_resources(CATALOGUE, query="kubernetes")["title"])
    assert "W3C WCAG Guidelines" in set(filter_resources(CATALOGUE, query="accessibility")["title"])
    assert not filter_resources(CATALOGUE, query="data cleaning").empty        # module name


def test_search_with_no_match_is_empty_and_blank_query_returns_all():
    assert filter_resources(CATALOGUE, query="zzzz-no-such-thing").empty
    assert len(filter_resources(CATALOGUE, query="   ")) == len(CATALOGUE)


def test_level_and_type_filters_combine_with_search():
    part = filter_resources(CATALOGUE, role="Machine Learning Engineer", levels=["Beginner"], types=["Course"])
    assert set(part["title"]) == {"Google Machine Learning Crash Course", "Kaggle Learn"}
    assert filter_resources(CATALOGUE, query="docker", levels=["Advanced"]).empty


def test_groups_follow_framework_order():
    groups = group_by_module(filter_resources(CATALOGUE, role="Cybersecurity Analyst"))
    assert [g[1] for g in groups] == ["CYBER_01", "CYBER_02", "CYBER_03"]
    assert [len(g[3]) for g in groups] == [3, 1, 1]
    assert group_by_module(filter_resources(CATALOGUE, query="zzzz")) == []


def test_is_valid_url():
    assert is_valid_url("https://example.com/path?x=1")
    assert is_valid_url("http://example.com")
    for bad in ("", "example.com", "ftp://example.com", "javascript:alert(1)", "https://", "https://a b.com", None):
        assert not is_valid_url(bad), bad


def test_validate_resources_reports_every_kind_of_problem():
    bad = pd.DataFrame([
        {"resource_id": "X1", "skill_id": "FE_HTML", "title": "A", "url": "https://a.com/", "level": "", "type": "", "duration": "", "topic": ""},
        {"resource_id": "X1", "skill_id": "FE_HTML", "title": "", "url": "not-a-url", "level": "", "type": "", "duration": "", "topic": ""},
        {"resource_id": "X2", "skill_id": "NOPE", "title": "B", "url": "https://a.com", "level": "", "type": "", "duration": "", "topic": ""},
        {"resource_id": "X3", "skill_id": "FE_HTML", "title": "C", "url": "https://A.com", "level": "", "type": "", "duration": "", "topic": ""},
    ])
    text = " | ".join(validate_resources(bad, COMPETENCIES))
    for expected in ("duplicate resource_id", "empty title", "invalid URL", "unknown skill_id", "same link already listed"):
        assert expected in text, expected


def test_catalogue_without_topic_column_still_loads():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "resources.csv"
        path.write_text("resource_id,skill_id,title,url,level,type,duration\nR1,FE_HTML,HTML,https://a.com,Beginner,Guide,1 hour\n")
        df = load_resources(path)
        assert list(df["topic"]) == [""]
