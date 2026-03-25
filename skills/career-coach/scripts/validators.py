#!/usr/bin/env python3
"""career-coach 렌더링 검증 유틸리티.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

from schema_utils import normalize_experience


FORBIDDEN_MOTIVATION_PHRASES = [
    "망할 이유가 없다",
    "유명해서",
    "1등 기업",
    "연봉이 높아서",
]


def validate_render_state(state: dict) -> tuple[list[str], list[str]]:
    """렌더링 전 필수 값과 품질 경고를 점검합니다."""
    errors: list[str] = []
    warnings: list[str] = []

    metadata = state.get("metadata", {})
    motivation = state.get("motivation_profile", {})
    experiences = [normalize_experience(exp) for exp in state.get("experiences", [])]
    target_analysis = state.get("target_analysis", {})
    persona = state.get("persona", {})

    if not metadata.get("name"):
        errors.append("지원자 이름이 비어 있습니다.")
    if not metadata.get("target_company"):
        errors.append("지원 회사가 비어 있습니다.")
    if not metadata.get("target_position"):
        errors.append("지원 포지션이 비어 있습니다.")
    if not metadata.get("document_types"):
        errors.append("생성할 문서 타입이 없습니다.")
    if not experiences:
        errors.append("경험 정보가 없습니다.")

    for index, experience in enumerate(experiences, start=1):
        missing_fields = [
            field
            for field in ("project", "company", "impact")
            if not experience.get(field)
        ]
        if missing_fields:
            errors.append(f"{index}번 경험에 필수 필드가 비어 있습니다: {', '.join(missing_fields)}")
        if not experience.get("tech_stack"):
            warnings.append(f"{index}번 경험의 tech_stack이 비어 있습니다.")

    why_company = motivation.get("why_company", "")
    why_position = motivation.get("why_position", "")
    matching_points = motivation.get("matching_points", [])

    if not why_company:
        errors.append("why_company가 비어 있습니다.")
    if not why_position:
        errors.append("why_position이 비어 있습니다.")
    if len(matching_points) < 2:
        warnings.append("matching_points는 2개 이상이 좋습니다.")
    if any(phrase in why_company for phrase in FORBIDDEN_MOTIVATION_PHRASES):
        warnings.append("why_company에 설득력이 약한 표현이 포함되어 있습니다.")

    if not metadata.get("headline"):
        warnings.append("headline이 비어 있어 페르소나 기반 자동 헤드라인이 사용됩니다.")
    if not persona.get("archetype_name"):
        warnings.append("페르소나가 없어 일반 규칙만으로 문서를 생성합니다.")
    if len(persona.get("evidence_snippets", [])) < 2:
        warnings.append("persona evidence_snippets는 2개 이상이 좋습니다.")
    if not persona.get("style_rules", {}).get("resume_focus"):
        warnings.append("persona style_rules가 충분하지 않아 문체 반영이 약할 수 있습니다.")

    if not target_analysis.get("jd_content"):
        warnings.append("JD 본문이 없어 기본 톤과 경험 정렬만 적용됩니다.")
    if not target_analysis.get("company_type"):
        warnings.append("company_type이 없어 기본 템플릿 분기만 적용됩니다.")

    return errors, warnings
