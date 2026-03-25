#!/usr/bin/env python3
"""JD 분석 유틸리티.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import re

from schema_utils import normalize_experience


KEYWORD_GROUPS = {
    "frontend": ["react", "next", "typescript", "javascript", "web", "frontend", "ui", "ux"],
    "backend": ["python", "java", "spring", "node", "api", "backend", "server"],
    "mobile": ["ios", "android", "swift", "kotlin", "react native", "flutter"],
    "data": ["sql", "data", "pipeline", "warehouse", "analytics", "airflow"],
    "culture": ["협업", "ownership", "오너십", "문서화", "커뮤니케이션", "주도"],
}

TONE_PRESETS = {
    "대기업": {"formality": 0.8, "emotion_display": 0.3, "structure": "chronological", "sentence_length": "medium"},
    "외국계": {"formality": 0.6, "emotion_display": 0.4, "structure": "impact-driven", "sentence_length": "short"},
    "스타트업": {"formality": 0.5, "emotion_display": 0.7, "structure": "story-driven", "sentence_length": "varied"},
    "기타": {"formality": 0.5, "emotion_display": 0.5, "structure": "story-driven", "sentence_length": "varied"},
}


def tokenize(text: str) -> list[str]:
    return [token for token in re.split(r"[^0-9A-Za-z가-힣+#./-]+", text.lower()) if len(token) >= 2]


def extract_keywords(jd_content: str, limit: int = 12) -> list[str]:
    """JD에서 우선순위 키워드를 추출합니다."""
    tokens = tokenize(jd_content)
    unique: list[str] = []

    for token in tokens:
        if token in unique:
            continue
        if any(token in group for group in KEYWORD_GROUPS.values()) or token in {
            "성능", "최적화", "협업", "리팩토링", "테스트", "사용자", "문제해결", "architecture",
        }:
            unique.append(token)
        if len(unique) >= limit:
            break

    return unique


def analyze_company_signals(jd_content: str, company_type: str = "", desired_tone: str = "") -> dict:
    """회사 유형과 JD 문구를 바탕으로 기본 톤을 계산합니다."""
    preset = dict(TONE_PRESETS.get(company_type or "기타", TONE_PRESETS["기타"]))
    lowered = jd_content.lower()

    if any(word in lowered for word in ("global", "english", "remote", "worldwide")):
        preset.update(TONE_PRESETS["외국계"])
    if any(word in lowered for word in ("빠르게", "agile", "ownership", "0 to 1", "실험")):
        preset["emotion_display"] = max(preset["emotion_display"], 0.7)
        preset["structure"] = "story-driven"
    if any(word in lowered for word in ("scale", "대규모", "안정성", "mission critical", "금융")):
        preset["formality"] = max(preset["formality"], 0.7)
        preset["structure"] = "chronological"

    if desired_tone == "전문성":
        preset["formality"] = max(preset["formality"], 0.6)
    elif desired_tone == "친근함":
        preset["emotion_display"] = max(preset["emotion_display"], 0.6)
    elif desired_tone == "창의성":
        preset["sentence_length"] = "varied"

    return preset


def score_experience_for_target(experience: dict, jd_keywords: list[str]) -> int:
    """JD 적합성과 임팩트를 기준으로 경험 우선순위를 계산합니다."""
    experience = normalize_experience(experience)
    haystack = " ".join(
        [
            experience.get("project", ""),
            experience.get("role", ""),
            experience.get("company", ""),
            experience.get("motivation", ""),
            experience.get("challenge", ""),
            experience.get("solution", ""),
            experience.get("impact", ""),
            " ".join(experience.get("tech_stack", [])),
        ]
    ).lower()

    score = 0
    for keyword in jd_keywords:
        if keyword.lower() in haystack:
            score += 3
    if experience.get("impact"):
        score += 2
    if experience.get("tech_stack"):
        score += 1
    return score
