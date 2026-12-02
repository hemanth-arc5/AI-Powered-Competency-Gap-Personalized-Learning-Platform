"""Member 4: curated learning resources and priority-based recommendations."""
from __future__ import annotations
from urllib.parse import urlparse
import pandas as pd

RESOURCE_COLUMNS = ["resource_id", "skill_id", "title", "url", "level", "type", "duration"]
OPTIONAL_RESOURCE_COLUMNS = ["topic"]          # finer label shown on the Resources page
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2, "Strong": 3}
LEVEL_ORDER = {"Beginner": 0, "Intermediate": 1, "Advanced": 2}


def load_resources(path: str = "data/resources.csv") -> pd.DataFrame:
    """Load and validate the curated resource catalogue.

    The seven original columns are required. ``topic`` is optional: older
    catalogues without it still load (the column is filled with blanks).
    """
    df = pd.read_csv(path)
    missing = [column for column in RESOURCE_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Resource catalogue is missing columns: {missing}")
    for column in OPTIONAL_RESOURCE_COLUMNS:
        if column not in df.columns:
            df[column] = ""
    return df[RESOURCE_COLUMNS + OPTIONAL_RESOURCE_COLUMNS].fillna("")


def recommend_resources(gaps, resources: pd.DataFrame, prerequisites=None) -> pd.DataFrame:
    """Return resources for gaps, with High before Medium before Low.

    gaps may be a DataFrame or a list of dictionaries containing skill_id,
    skill_name, gap and priority. prerequisites maps a skill_id to prerequisite
    skill IDs, for example {"javascript": ["html", "css"]}.
    """
    if isinstance(gaps, pd.DataFrame):
        gap_rows = gaps.to_dict(orient="records")
    else:
        gap_rows = list(gaps)
    prerequisites = prerequisites or {}
    priority_rank = {"High": 0, "Medium": 1, "Low": 2, "Strong": 3}

    # Prerequisites are used as an ordering hint: a prerequisite is placed
    # before the skill that depends on it when both appear in the gap list.
    skills = {str(row.get("skill_id", row.get("skill_name", ""))).lower(): row for row in gap_rows}
    prereq_depth = {}
    def depth(skill, seen=None):
        seen = set() if seen is None else seen
        if skill in seen:
            return 0
        seen.add(skill)
        parents = prerequisites.get(skill, [])
        return 0 if not parents else 1 + max(depth(p, seen.copy()) for p in parents)
    for skill in skills:
        prereq_depth[skill] = depth(skill)

    gap_rows.sort(key=lambda r: (
        priority_rank.get(str(r.get("priority", "Low")), 2),
        -float(r.get("gap", 0) or 0),
        prereq_depth.get(str(r.get("skill_id", r.get("skill_name", ""))).lower(), 0),
    ))

    results = []
    for gap in gap_rows:
        skill_id = str(gap.get("skill_id", gap.get("skill_name", "")))
        priority = str(gap.get("priority", "Low"))
        if priority in ("Strong", "None") or float(gap.get("gap", 0) or 0) <= 0:
            continue
        matches = resources[resources["skill_id"].astype(str).str.lower() == skill_id.lower()].copy()
        if matches.empty:
            results.append({
                "skill_id": skill_id,
                "skill_name": gap.get("skill_name", skill_id),
                "priority": priority,
                "gap": gap.get("gap", 0),
                "title": "No curated resource available",
                "url": "",
                "level": "",
                "type": "",
                "duration": "",
            })
        else:
            for item in matches.to_dict(orient="records"):
                results.append({
                    "skill_id": skill_id,
                    "skill_name": gap.get("skill_name", skill_id),
                    "priority": priority,
                    "gap": gap.get("gap", 0),
                    **{k: item.get(k, "") for k in ["title", "url", "level", "type", "duration"]},
                })
    return pd.DataFrame(results)


# --------------------------------------------------------------------------- #
# Resources page helpers (pure functions - no Streamlit, so they are unit-tested)
# --------------------------------------------------------------------------- #
def is_valid_url(url) -> bool:
    """True for an absolute http(s) URL with a host and no whitespace."""
    text = str(url).strip()
    if not text or any(ch.isspace() for ch in text):
        return False
    parsed = urlparse(text)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def validate_resources(resources: pd.DataFrame, competencies) -> list:
    """Return a list of human-readable problems with the catalogue (empty = OK)."""
    problems = []
    skill_ids = {c["skill_id"] for c in competencies}
    duplicated = resources[resources["resource_id"].duplicated(keep=False)]["resource_id"].unique()
    for rid in duplicated:
        problems.append(f"{rid}: duplicate resource_id")
    seen = set()
    for row in resources.to_dict(orient="records"):
        rid = row["resource_id"]
        if not str(row["title"]).strip():
            problems.append(f"{rid}: empty title")
        if not is_valid_url(row["url"]):
            problems.append(f"{rid}: invalid URL {row['url']!r}")
        if row["skill_id"] not in skill_ids:
            problems.append(f"{rid}: unknown skill_id {row['skill_id']!r}")
        key = (row["skill_id"], str(row["url"]).strip().rstrip("/").lower())
        if key in seen:
            problems.append(f"{rid}: same link already listed for {row['skill_id']}")
        seen.add(key)
    return problems


def attach_competencies(resources: pd.DataFrame, competencies) -> pd.DataFrame:
    """Add role, skill_name and module_order (competency position) to each resource.

    Resources whose skill_id is not in the framework are dropped from the browse view.
    """
    info = {c["skill_id"]: (c["role"], c["skill_name"], i) for i, c in enumerate(competencies)}
    df = resources[resources["skill_id"].isin(info)].copy()
    df["role"] = df["skill_id"].map(lambda s: info[s][0])
    df["skill_name"] = df["skill_id"].map(lambda s: info[s][1])
    df["module_order"] = df["skill_id"].map(lambda s: info[s][2])
    df["level_order"] = df["level"].map(lambda v: LEVEL_ORDER.get(str(v), 99))
    df = df.sort_values(["module_order", "level_order", "resource_id"], kind="stable")
    return df.drop(columns="level_order").reset_index(drop=True)


def filter_resources(df: pd.DataFrame, role=None, query="", levels=None, types=None) -> pd.DataFrame:
    """Filter an ``attach_competencies`` frame by role, free-text query, level and type.

    Every word of the query must appear (case-insensitive) in the title, topic,
    module, role, type, level or website host - so "power bi" and "bi power" both
    match, and "coursera" finds the Coursera-hosted course.
    """
    out = df
    if role and role != "All roles":
        out = out[out["role"] == role]
    if levels:
        out = out[out["level"].isin(levels)]
    if types:
        out = out[out["type"].isin(types)]
    words = str(query or "").lower().split()
    if words and not out.empty:
        host = out["url"].map(lambda u: urlparse(str(u)).netloc)
        haystack = (out["title"] + " " + out["topic"] + " " + out["skill_name"] + " " + out["role"]
                    + " " + out["type"] + " " + out["level"] + " " + host).str.lower()
        mask = pd.Series(True, index=out.index)
        for word in words:
            mask &= haystack.str.contains(word, regex=False)
        out = out[mask]
    return out.reset_index(drop=True)


def group_by_module(df: pd.DataFrame) -> list:
    """Group a filtered frame into [(role, skill_id, skill_name, rows_df), ...] in framework order."""
    groups = []
    if df.empty:
        return groups
    for skill_id, part in df.groupby("skill_id", sort=False):
        first = part.iloc[0]
        groups.append((first["role"], skill_id, first["skill_name"], part.reset_index(drop=True)))
    groups.sort(key=lambda g: g[3].iloc[0]["module_order"])
    return groups


def duration_to_minutes(text, default: int = 120) -> int:
    """'3.5 hours' -> 210, '45 minutes' -> 45. Non-numeric text such as 'Self-paced' -> default."""
    value = str(text).strip()
    try:
        amount = float(value.split()[0])
    except (ValueError, IndexError):
        return default
    return int(amount * 60) if "hour" in value.lower() else int(amount)


def resources_for_ai(resources: pd.DataFrame) -> list:
    """Resources as dictionaries with duration in minutes, the shape the AI planner expects."""
    items = resources.to_dict(orient="records")
    for item in items:
        item["duration"] = duration_to_minutes(item.get("duration"))
    return items
