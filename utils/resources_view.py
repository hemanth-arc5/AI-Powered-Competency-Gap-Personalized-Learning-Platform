"""Resources page: browse the curated learning links by role and module.

All data handling lives in ``modules.recommendations`` (pure functions with unit
tests). This file only draws the page with native Streamlit components, so cards
follow the active light/dark theme automatically and links open in a new tab.
"""
from urllib.parse import urlparse

import streamlit as st

from modules.recommendations import (
    LEVEL_ORDER,
    attach_competencies,
    filter_resources,
    group_by_module,
    is_valid_url,
)

ALL_ROLES = "All roles"
LEVEL_COLORS = {"Beginner": "green", "Intermediate": "orange", "Advanced": "red"}
CARDS_PER_ROW = 2
_MD_SPECIAL = "\\`*_[]$<"


def _md(text) -> str:
    """Escape characters that Streamlit's markdown would treat as formatting."""
    return "".join("\\" + ch if ch in _MD_SPECIAL else ch for ch in str(text))


def _badge_text(text) -> str:
    return str(text).replace("[", "(").replace("]", ")").strip()


def _badges(row) -> str:
    parts = []
    level = _badge_text(row["level"])
    if level:
        parts.append(f":{LEVEL_COLORS.get(level, 'gray')}-badge[{level}]")
    for key in ("type", "duration"):
        value = _badge_text(row[key])
        if value:
            parts.append(f":gray-badge[{value}]")
    return " ".join(parts)


def _open_button(row) -> None:
    url = str(row["url"]).strip()
    if not is_valid_url(url):
        st.caption("This link is unavailable.")
        return
    host = urlparse(url).netloc.removeprefix("www.")
    options = {"help": f"{row['title']} - opens {host} in a new tab", "icon": ":material/open_in_new:"}
    try:
        st.link_button("Open resource", url, width="stretch", **options)
    except TypeError:  # older Streamlit without the width argument
        st.link_button("Open resource", url, use_container_width=True, **options)


def _card(row) -> None:
    with st.container(border=True):
        st.markdown(f"**{_md(row['title'])}**")
        st.caption(_md(row["topic"]) if row["topic"] else urlparse(str(row["url"])).netloc.removeprefix("www."))
        st.markdown(_badges(row))
        _open_button(row)


def _clear_filters() -> None:
    st.session_state["res_query"] = ""
    st.session_state["res_levels"] = []
    st.session_state["res_types"] = []


def render_resources(resources, competencies, default_role=None) -> None:
    """Draw the Resources page. ``resources`` is the DataFrame from ``load_resources``."""
    catalogue = attach_competencies(resources, competencies)
    roles = list(dict.fromkeys(c["role"] for c in competencies))
    role_options = [ALL_ROLES] + roles
    names = {c["skill_id"]: c["skill_name"] for c in competencies}

    # Filter choices come from the whole catalogue so they stay valid when the role changes.
    level_options = sorted({v for v in catalogue["level"] if v}, key=lambda v: (LEVEL_ORDER.get(v, 99), v))
    type_options = sorted({v for v in catalogue["type"] if v})

    if st.session_state.get("res_role") not in role_options:
        st.session_state["res_role"] = default_role if default_role in roles else ALL_ROLES

    left, right = st.columns([1, 2])
    role = left.selectbox("Role", role_options, key="res_role")
    query = right.text_input("Search resources", key="res_query",
                             placeholder="Try docker, power bi or accessibility")
    level_col, type_col = st.columns(2)
    levels = level_col.multiselect("Level", level_options, key="res_levels")
    types = type_col.multiselect("Type", type_options, key="res_types")

    filtered = filter_resources(catalogue, role, query, levels, types)
    filters_active = bool(str(query).strip() or levels or types)
    count = len(filtered)
    st.caption(f"{count} resource{'' if count == 1 else 's'} found. Links open in a new tab.")

    if filtered.empty:
        st.info("No resources match your search. Try a different keyword or clear the filters.")
        st.button("Clear search and filters", on_click=_clear_filters)
        return

    by_skill = {skill_id: part for _, skill_id, _, part in group_by_module(filtered)}
    shown_role = None
    for comp in competencies:
        if role != ALL_ROLES and comp["role"] != role:
            continue
        part = by_skill.get(comp["skill_id"])
        if part is None and filters_active:
            continue  # while searching, hide modules with no matches
        if role == ALL_ROLES and comp["role"] != shown_role:
            shown_role = comp["role"]
            st.header(shown_role)
        st.subheader(comp["skill_name"])
        details = [f"Target score {comp['target_score']:g}"]
        if comp["prerequisites"]:
            details.append("Learn first: " + ", ".join(names.get(p, p) for p in comp["prerequisites"]))
        st.caption(" | ".join(details))
        if part is None:
            st.caption("No curated resources for this module yet.")
            continue
        rows = part.to_dict(orient="records")
        for start in range(0, len(rows), CARDS_PER_ROW):
            columns = st.columns(CARDS_PER_ROW, gap="medium")
            for column, row in zip(columns, rows[start:start + CARDS_PER_ROW]):
                with column:
                    _card(row)
