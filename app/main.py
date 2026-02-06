"""Entry point for step 0 (skills/prompt configuration)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from services.prompt_builder import PromptContext, build_prompt
from services.skill_discovery import discover_skills, load_local_skills, render_candidates


@dataclass(frozen=True)
class StepZeroConfig:
    intent: str
    structure_summary: str
    word_budget: str
    constraints: Iterable[str]
    search_query: str
    per_page: int
    local_skills_dir: str


def load_template(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_config(path: Path) -> StepZeroConfig:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return StepZeroConfig(
        intent=payload["intent"],
        structure_summary=payload["structure_summary"],
        word_budget=payload["word_budget"],
        constraints=payload["constraints"],
        search_query=payload["search_query"],
        per_page=payload.get("per_page", 5),
        local_skills_dir=payload.get("local_skills_dir", "~/.codex/skills"),
    )


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    config_path = base_dir / "data" / "step0_config.json"
    config = load_config(config_path)

    candidates = discover_skills(config.search_query, per_page=config.per_page)
    if not candidates:
        candidates = load_local_skills(config.local_skills_dir)
    module_list = render_candidates(candidates)

    template_path = base_dir / "prompts" / "base.md"
    template = load_template(template_path)

    context = PromptContext(
        intent=config.intent,
        structure_summary=config.structure_summary,
        word_budget=config.word_budget,
        constraints=config.constraints,
    )
    prompt = build_prompt(template, context)

    print("GitHub 可复用模块清单:\n")
    print(module_list)
    print("\n统一提示词:\n")
    print(prompt)


if __name__ == "__main__":
    main()
