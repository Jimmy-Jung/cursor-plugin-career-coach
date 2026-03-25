#!/usr/bin/env python3
"""AI 표현 검사 및 약식 정리 유틸리티.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import re


RED_FLAGS = [
    "역량을 보유",
    "능력을 갖추고",
    "수행했습니다",
    "달성했습니다",
    "다양한 경험",
    "폭넓은 이해",
    "깊이 있는 지식",
    "팀워크 능력",
    "커뮤니케이션 스킬",
    "적극적인 태도",
    "능동적인 자세",
    "망할 이유가 없다",
]

SOFT_REPLACEMENTS = {
    "역량을 보유하고 있습니다": "경험으로 증명해왔습니다",
    "수행했습니다": "진행했습니다",
    "달성했습니다": "만들어냈습니다",
    "다양한 경험": "구체적인 프로젝트 경험",
    "폭넓은 이해": "실제 시행착오를 통한 이해",
    "망할 이유가 없다": "안정적으로 서비스를 운영해 온 강점이 있습니다",
    "우리나라 1등 교육기업": "많은 학습자에게 도달한 교육 플랫폼",
}

STYLE_REPLACEMENTS = {
    "밀릴것": "밀릴 것",
    "이루어지지 않는게": "이루어지지 않는 게",
    "기여하고싶다": "기여하고 싶습니다",
    "안받는편인데": "안 받는 편인데",
    "있었던적이": "있었던 적이",
    "하고싶지만": "하고 싶지만",
    "동일하기 때문": "일치한다고 느꼈습니다",
}


def normalize_text(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def check_ai_patterns(text: str) -> list[dict]:
    """문서 내 금지 표현 빈도를 반환합니다."""
    findings = []
    for phrase in RED_FLAGS:
        count = text.count(phrase)
        if count:
            findings.append({"phrase": phrase, "count": count})
    return findings


def remove_ai_patterns(text: str) -> str:
    """간단한 치환으로 AI 특유 표현을 줄입니다."""
    cleaned = text
    for source, target in SOFT_REPLACEMENTS.items():
        cleaned = cleaned.replace(source, target)
    for source, target in STYLE_REPLACEMENTS.items():
        cleaned = cleaned.replace(source, target)
    return normalize_text(cleaned)
