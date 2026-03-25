#!/usr/bin/env python3
"""career-coach 스키마 정규화 유틸리티.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any


def ensure_list(value: Any) -> list:
    """리스트 형태를 보장합니다."""
    if isinstance(value, list):
        return value
    if value in (None, ""):
        return []
    return [value]


def pick_first(data: dict, keys: list[str], default: str = "") -> str:
    """주어진 키 후보 중 첫 번째 유효 값을 반환합니다."""
    for key in keys:
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return default


def normalize_experience(experience: dict) -> dict:
    """경험 객체를 canonical schema로 변환합니다."""
    return {
        "project": pick_first(experience, ["project", "title"]),
        "role": pick_first(experience, ["role"]),
        "period": pick_first(experience, ["period"]),
        "company": pick_first(experience, ["company"]),
        "motivation": pick_first(experience, ["motivation", "background"]),
        "challenge": pick_first(experience, ["challenge"]),
        "emotion": pick_first(experience, ["emotion"]),
        "solution": pick_first(experience, ["solution"]),
        "relationships": pick_first(experience, ["relationships", "collaboration"]),
        "growth": pick_first(experience, ["growth", "learning"]),
        "quirks": pick_first(experience, ["quirks", "habit"]),
        "impact": pick_first(experience, ["impact"]),
        "tech_stack": [str(item).strip() for item in ensure_list(experience.get("tech_stack")) if str(item).strip()],
    }


def normalize_state(state: dict) -> dict:
    """세션 상태를 렌더링/분석용 정규 구조로 복사합니다."""
    normalized = deepcopy(state)
    normalized["experiences"] = [normalize_experience(exp) for exp in normalized.get("experiences", [])]
    persona = normalized.setdefault("persona", {})
    progress = normalized.setdefault("progress", {})
    progress.setdefault("completed_steps", [])
    progress.setdefault("current_step", "meta")
    progress.setdefault("pending_questions", [])
    progress.setdefault("roadmap_shown", False)
    persona.setdefault("archetype_name", "")
    persona.setdefault("primary", {"type": "", "name": "", "percentage": 0.0})
    persona.setdefault("secondary", {"type": "", "name": "", "percentage": 0.0})
    persona.setdefault("is_hybrid", False)
    persona.setdefault("core_traits", [])
    persona.setdefault("evidence_snippets", [])
    persona.setdefault(
        "style_rules",
        {
            "resume_focus": "",
            "coverletter_focus": "",
            "sentence_rhythm": "",
            "allowed_emotion": "",
            "narrative_order": [],
            "avoid": [],
        },
    )
    persona.setdefault("approved", False)
    return normalized
