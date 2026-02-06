"""GitHub skill discovery utilities."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Iterable
from urllib.error import URLError

GITHUB_API_SEARCH = "https://api.github.com/search/repositories"
DEFAULT_TIMEOUT_S = 10


@dataclass(frozen=True)
class SkillCandidate:
    name: str
    full_name: str
    html_url: str
    description: str
    stars: int


def _build_search_url(query: str, per_page: int = 10) -> str:
    encoded = urllib.parse.urlencode({"q": query, "per_page": per_page})
    return f"{GITHUB_API_SEARCH}?{encoded}"


def discover_skills(query: str, per_page: int = 10) -> list[SkillCandidate]:
    """Search GitHub repositories for skills/templates by keyword."""
    url = _build_search_url(query, per_page=per_page)
    try:
        with urllib.request.urlopen(url, timeout=DEFAULT_TIMEOUT_S) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, json.JSONDecodeError):
        return []

    items = payload.get("items", [])
    results: list[SkillCandidate] = []
    for item in items:
        results.append(
            SkillCandidate(
                name=item.get("name", ""),
                full_name=item.get("full_name", ""),
                html_url=item.get("html_url", ""),
                description=item.get("description") or "",
                stars=item.get("stargazers_count", 0),
            )
        )
    return results


def render_candidates(candidates: Iterable[SkillCandidate]) -> str:
    lines = []
    for candidate in candidates:
        lines.append(
            f"- {candidate.full_name} ({candidate.stars}★): {candidate.html_url}\n"
            f"  {candidate.description}".rstrip()
        )
    return "\n".join(lines)


def load_local_skills(path: str) -> list[SkillCandidate]:
    """Load locally installed skills as candidates when GitHub search is unavailable."""
    expanded = os.path.expanduser(path)
    if not os.path.isdir(expanded):
        return []

    results: list[SkillCandidate] = []
    for entry in sorted(os.listdir(expanded)):
        full_path = os.path.join(expanded, entry)
        if os.path.isdir(full_path):
            results.append(
                SkillCandidate(
                    name=entry,
                    full_name=f"local/{entry}",
                    html_url=full_path,
                    description="local skill",
                    stars=0,
                )
            )
    return results
