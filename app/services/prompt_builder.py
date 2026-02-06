"""Prompt builder for skill-based writing workflows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class PromptContext:
    intent: str
    structure_summary: str
    word_budget: str
    constraints: Iterable[str]


def build_prompt(template: str, context: PromptContext) -> str:
    constraint_text = "\n".join(f"- {item}" for item in context.constraints)
    return template.format(
        intent=context.intent,
        structure_summary=context.structure_summary,
        word_budget=context.word_budget,
        constraints=constraint_text,
    )
