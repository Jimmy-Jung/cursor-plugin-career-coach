#!/usr/bin/env python3
"""career-coach 대화형 인터뷰 러너.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse
import json
import re
from typing import Any

from persona_generator import generate_persona
from save_session import load_session, save_session, update_progress


STEP_SEQUENCE = ["meta", "experiences", "values", "motivation", "persona", "review"]
ROADMAP_SEQUENCE = ["meta", "experiences", "values", "motivation", "persona"]
STAGE_LABELS = {
    "meta": "기본 정보",
    "experiences": "핵심 경험",
    "values": "가치관과 일하는 방식",
    "motivation": "지원 동기와 프로필",
    "persona": "캐릭터 확인",
    "review": "검토",
}
ENCOURAGEMENTS = {
    "meta": "워밍업 구간입니다. 여기만 넘기면 본격적으로 스토리를 꺼낼 수 있습니다.",
    "experiences": "지금은 가장 중요한 재료를 모으는 단계입니다. 완벽한 문장보다 기억나는 장면이 더 중요합니다.",
    "values": "좋습니다. 이제 당신의 선택 기준과 일하는 결을 잡아보겠습니다.",
    "motivation": "여기부터는 '왜 당신이 이 회사에 맞는지'를 선명하게 만드는 단계입니다.",
    "persona": "거의 다 왔습니다. 마지막으로 문서 톤이 당신답게 느껴지는지만 확인하면 됩니다.",
    "review": "인터뷰 재료가 모였습니다. 이제 문서 품질을 다듬는 단계로 넘어갈 수 있습니다.",
}
LIST_VALUE_PATHS = {
    "metadata.document_types",
    "values.top_three",
    "motivation_profile.matching_points",
    "profile.skills.languages",
    "profile.skills.frameworks",
    "profile.skills.tools",
    "profile.open_source",
    "profile.certifications",
}
EXPERIENCE_REQUIRED_FIELDS = [
    "project",
    "role",
    "period",
    "company",
    "motivation",
    "challenge",
    "emotion",
    "solution",
    "relationships",
    "growth",
    "quirks",
    "impact",
    "tech_stack",
]


def stage_position(step: str) -> tuple[int, int]:
    if step not in ROADMAP_SEQUENCE:
        return len(ROADMAP_SEQUENCE), len(ROADMAP_SEQUENCE)
    return ROADMAP_SEQUENCE.index(step) + 1, len(ROADMAP_SEQUENCE)


def roadmap_text(state: dict) -> str:
    company = state.get("metadata", {}).get("target_company", "지원 회사")
    position = state.get("metadata", {}).get("target_position", "").strip()
    document_target = f"{company} {position} 문서".strip() if position else f"{company} 지원 문서"
    lines = [
        "[세션 로드맵]",
        f"이번 인터뷰는 {document_target}를 만들기 위한 준비 과정입니다.",
        "1단계. 기본 정보 정리",
        "2단계. 핵심 경험 2개 수집",
        "3단계. 가치관과 일하는 방식 정리",
        "4단계. 지원 동기와 프로필 연결",
        "5단계. 캐릭터 확인 후 문서 톤 결정",
        "각 단계마다 제가 현재 위치를 알려드리겠습니다.",
    ]
    return "\n".join(lines)


def _split_path(path: str) -> list[tuple[str, int | None]]:
    tokens: list[tuple[str, int | None]] = []
    for segment in path.split("."):
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)(?:\[(\d+)\])?", segment)
        if not match:
            raise ValueError(f"지원하지 않는 path 형식입니다: {path}")
        name = match.group(1)
        index = int(match.group(2)) if match.group(2) is not None else None
        tokens.append((name, index))
    return tokens


def get_value(state: dict, path: str, default: Any = "") -> Any:
    current: Any = state
    for key, index in _split_path(path):
        if not isinstance(current, dict):
            return default
        current = current.get(key)
        if index is not None:
            if not isinstance(current, list) or index >= len(current):
                return default
            current = current[index]
    return default if current is None else current


def set_value(state: dict, path: str, value: Any) -> None:
    current: Any = state
    tokens = _split_path(path)

    for i, (key, index) in enumerate(tokens):
        is_last = i == len(tokens) - 1

        if not isinstance(current, dict):
            raise ValueError(f"path 중간 노드가 dict가 아닙니다: {path}")

        if index is None:
            if is_last:
                current[key] = value
                return
            if key not in current or current[key] is None:
                next_index = tokens[i + 1][1]
                current[key] = [] if next_index is not None else {}
            current = current[key]
            continue

        bucket = current.setdefault(key, [])
        if not isinstance(bucket, list):
            raise ValueError(f"path가 list를 기대하지만 아닙니다: {path}")
        while len(bucket) <= index:
            bucket.append({})
        if is_last:
            bucket[index] = value
            return
        if not isinstance(bucket[index], dict):
            bucket[index] = {}
        current = bucket[index]


def is_truthy_answer(value: str) -> bool:
    normalized = value.strip().lower()
    return normalized in {"y", "yes", "true", "1", "네", "예", "맞아요", "맞습니다", "좋아요", "승인"}


def is_blank(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, list):
        return len(value) == 0
    return False


def coerce_value(path: str, value: str) -> Any:
    if path == "persona.approved":
        return is_truthy_answer(value)
    if path in LIST_VALUE_PATHS or path.endswith(".tech_stack"):
        return [item.strip() for item in re.split(r"[,\n]+", value) if item.strip()]
    return value.strip()


def stage_progress(state: dict) -> tuple[int, int, int]:
    question_sets = build_question_sets(state)
    total = len(question_sets)
    completed = sum(1 for question in question_sets if question_answered(state, question))
    percentage = int((completed / total) * 100) if total else 100
    return completed, total, percentage


def experience_block(index: int, section: str) -> dict[str, Any]:
    number = index + 1
    if section == "identity":
        return {
            "id": f"experience-{number}-identity",
            "step": "experiences",
            "kind": "group",
            "stage_label": f"핵심 경험 {number}/2",
            "prompt": f"먼저 대표 경험 {number}의 기본 윤곽을 잡아보겠습니다.",
            "interviewer_message": "경험 제목이 완벽하지 않아도 괜찮습니다. 기억나는 장면부터 꺼내면 됩니다.",
            "how_to_answer": "아래 형식으로 짧게 적어 주세요.\n프로젝트: ...\n역할: ...\n기간: ...\n회사/조직: ...",
            "example": "프로젝트: 실시간 대시보드 성능 개선\n역할: Frontend Engineer\n기간: 2024.01 - 2024.10\n회사/조직: ABC SaaS",
            "fields": [
                {"label": "프로젝트", "path": f"experiences[{index}].project"},
                {"label": "역할", "path": f"experiences[{index}].role"},
                {"label": "기간", "path": f"experiences[{index}].period"},
                {"label": "회사/조직", "path": f"experiences[{index}].company"},
            ],
        }
    if section == "story":
        return {
            "id": f"experience-{number}-story",
            "step": "experiences",
            "kind": "group",
            "stage_label": f"핵심 경험 {number}/2",
            "prompt": f"좋습니다. 이제 대표 경험 {number}의 이야기 핵심을 들려주세요.",
            "interviewer_message": "상황, 어려움, 감정, 행동만 있으면 스토리 뼈대는 충분히 잡힙니다.",
            "how_to_answer": "아래 형식으로 적어 주세요.\n시작 계기: ...\n가장 어려웠던 문제: ...\n당시 감정: ...\n내가 한 행동: ...",
            "example": "시작 계기: 사용자가 검색할 때마다 화면이 멈추는 문제가 반복됐습니다.\n가장 어려웠던 문제: 병목이 렌더링인지 네트워크인지 빠르게 분리해야 했습니다.\n당시 감정: 조급함과 책임감을 동시에 느꼈습니다.\n내가 한 행동: 프로파일링과 API 분리를 병행해 원인을 좁혔습니다.",
            "fields": [
                {"label": "시작 계기", "path": f"experiences[{index}].motivation"},
                {"label": "가장 어려웠던 문제", "path": f"experiences[{index}].challenge"},
                {"label": "당시 감정", "path": f"experiences[{index}].emotion"},
                {"label": "내가 한 행동", "path": f"experiences[{index}].solution"},
            ],
        }
    return {
        "id": f"experience-{number}-outcome",
        "step": "experiences",
        "kind": "group",
        "stage_label": f"핵심 경험 {number}/2",
        "prompt": f"마지막으로 대표 경험 {number}의 협업, 결과, 이후 변화까지 정리해보겠습니다.",
        "interviewer_message": "이 질문까지 답하면 경험 한 덩어리가 거의 완성됩니다.",
        "how_to_answer": "아래 형식으로 적어 주세요.\n협업 맥락: ...\n배운 점: ...\n생긴 습관: ...\n성과: ...\n기술 스택: ...",
        "example": "협업 맥락: 디자이너, PM과 함께 우선순위를 재조정했습니다.\n배운 점: 성능 이슈를 사용자 신뢰 문제로 보게 됐습니다.\n생긴 습관: 재현 스크립트를 먼저 만들고 작은 가설부터 검증합니다.\n성과: 검색 지연 시간을 1.8초에서 250ms로 줄였고 CS 문의를 40% 줄였습니다.\n기술 스택: React, TypeScript, TanStack Query",
        "fields": [
            {"label": "협업 맥락", "path": f"experiences[{index}].relationships"},
            {"label": "배운 점", "path": f"experiences[{index}].growth"},
            {"label": "생긴 습관", "path": f"experiences[{index}].quirks"},
            {"label": "성과", "path": f"experiences[{index}].impact"},
            {"label": "기술 스택", "path": f"experiences[{index}].tech_stack"},
        ],
    }


def meta_question() -> dict[str, Any]:
    return {
        "id": "meta-overview",
        "step": "meta",
        "kind": "group",
        "stage_label": "기본 정보",
        "prompt": "먼저 지원 맥락만 간단히 맞춰보겠습니다.",
        "interviewer_message": "여기는 워밍업입니다. 짧게만 적어도 충분합니다.",
        "how_to_answer": "아래 형식으로 적어 주세요.\n이메일: ...\n지원 포지션: ...\n문서 종류: ...\n경력 레벨: ...",
        "example": "이메일: dev@example.com\n지원 포지션: 시니어 프론트엔드 개발자\n문서 종류: both\n경력 레벨: 시니어",
        "fields": [
            {"label": "이메일", "path": "metadata.contact.email"},
            {"label": "지원 포지션", "path": "metadata.target_position"},
            {"label": "문서 종류", "path": "metadata.document_types"},
            {"label": "경력 레벨", "path": "metadata.career_level"},
        ],
    }


def values_question_sets() -> list[dict[str, Any]]:
    return [
        {
            "id": "values-core",
            "step": "values",
            "kind": "group",
            "stage_label": "가치관과 일하는 방식",
            "prompt": "이제 당신이 중요하게 여기는 기준을 잡아보겠습니다.",
            "interviewer_message": "멋진 단어보다 실제로 반복되는 선택 기준이 더 중요합니다.",
            "how_to_answer": "아래 형식으로 적어 주세요.\n핵심 가치 3개: ...\n좋은 일의 기준: ...\n팀에서 잘 맞는 역할: ...",
            "example": "핵심 가치 3개: 사용자 경험, 팀 투명성, 기술 부채 관리\n좋은 일의 기준: 사용자 불편이 실제로 줄었다는 피드백을 받을 때입니다.\n팀에서 잘 맞는 역할: 문제를 끝까지 파고들고 기준을 정리하는 역할",
            "fields": [
                {"label": "핵심 가치 3개", "path": "values.top_three"},
                {"label": "좋은 일의 기준", "path": "values.good_work_definition"},
                {"label": "팀에서 잘 맞는 역할", "path": "values.team_role_preference"},
            ],
        },
        {
            "id": "values-reflection",
            "step": "values",
            "kind": "group",
            "stage_label": "가치관과 일하는 방식",
            "prompt": "이번에는 감정과 회고 쪽을 짧게 들어볼게요.",
            "interviewer_message": "이 답변이 있어야 문서가 사람답게 보입니다.",
            "how_to_answer": "아래 형식으로 적어 주세요.\n가장 자랑스러운 순간: ...\n후회했지만 배운 순간: ...\n동료들이 보는 나: ...",
            "example": "가장 자랑스러운 순간: 사용자가 더 이상 버벅거리지 않는다는 피드백을 봤을 때\n후회했지만 배운 순간: 테스트 없이 빠르게 바꿨다가 회귀 버그를 겪은 경험\n동료들이 보는 나: 문제를 오래 붙잡지만 끝까지 정리하는 사람",
            "fields": [
                {"label": "가장 자랑스러운 순간", "path": "values.proudest_moment"},
                {"label": "후회했지만 배운 순간", "path": "values.regret_and_learning"},
                {"label": "동료들이 보는 나", "path": "working_style.peer_description"},
            ],
        },
        {
            "id": "values-working-style",
            "step": "values",
            "kind": "group",
            "stage_label": "가치관과 일하는 방식",
            "prompt": "마지막으로 일하는 습관과 판단 기준을 정리해보겠습니다.",
            "interviewer_message": "여기까지 오면 캐릭터의 결이 꽤 선명해집니다.",
            "how_to_answer": "아래 형식으로 적어 주세요.\n문제를 만나면: ...\n자주 반복하는 루틴: ...\n스트레스 대응: ...\n결정 기준: ...",
            "example": "문제를 만나면: 재현부터 확인하고 작은 가설부터 검증합니다.\n자주 반복하는 루틴: 오전에는 깊은 작업, 오후에는 협업과 리뷰에 집중합니다.\n스트레스 대응: 문제를 글로 정리하고 팀과 빠르게 공유합니다.\n결정 기준: 사용자 영향도와 장기 유지보수 비용을 먼저 봅니다.",
            "fields": [
                {"label": "문제를 만나면", "path": "working_style.problem_reaction"},
                {"label": "자주 반복하는 루틴", "path": "working_style.routine_habits"},
                {"label": "스트레스 대응", "path": "working_style.stress_coping"},
                {"label": "결정 기준", "path": "working_style.decision_factors"},
            ],
        },
    ]


def motivation_question_sets() -> list[dict[str, Any]]:
    return [
        {
            "id": "motivation-target-fit",
            "step": "motivation",
            "kind": "group",
            "stage_label": "지원 동기와 프로필",
            "prompt": "이번에는 회사와 포지션 적합도를 잡아보겠습니다.",
            "interviewer_message": "유명해서가 아니라, 왜 이 회사와 이 역할이어야 하는지만 선명하면 됩니다.",
            "how_to_answer": "아래 형식으로 적어 주세요.\nJD/핵심 키워드: ...\n왜 이 회사인가: ...\n왜 이 포지션인가: ...",
            "example": "JD/핵심 키워드: React TypeScript 성능 최적화 협업 ownership 사용자 중심\n왜 이 회사인가: 사용자가 자주 겪는 불편을 제품적으로 빠르게 푸는 팀이라 관심이 갔습니다.\n왜 이 포지션인가: 프론트엔드 품질과 제품 속도를 동시에 끌어올리는 역할에 강점이 있습니다.",
            "fields": [
                {"label": "JD/핵심 키워드", "path": "target_analysis.jd_content"},
                {"label": "왜 이 회사인가", "path": "motivation_profile.why_company"},
                {"label": "왜 이 포지션인가", "path": "motivation_profile.why_position"},
            ],
        },
        {
            "id": "motivation-evidence",
            "step": "motivation",
            "kind": "group",
            "stage_label": "지원 동기와 프로필",
            "prompt": "좋습니다. 이제 내 경험이 어떻게 연결되는지만 짚어볼게요.",
            "interviewer_message": "여기서 회사와 당신의 접점이 만들어집니다.",
            "how_to_answer": "아래 형식으로 적어 주세요.\nJD와 맞닿는 내 경험: ...\n입사 후 풀고 싶은 문제: ...",
            "example": "JD와 맞닿는 내 경험: 체감 성능 개선 경험, 디자인 시스템 정비 경험\n입사 후 풀고 싶은 문제: 빠르게 성장하는 제품에서 품질 저하 없이 확장 가능한 UI 기반 만들기",
            "fields": [
                {"label": "JD와 맞닿는 내 경험", "path": "motivation_profile.matching_points"},
                {"label": "입사 후 풀고 싶은 문제", "path": "motivation_profile.desired_problems"},
            ],
        },
        {
            "id": "motivation-profile",
            "step": "motivation",
            "kind": "group",
            "stage_label": "지원 동기와 프로필",
            "prompt": "마지막으로 프로필 정보를 한 번에 정리하겠습니다.",
            "interviewer_message": "없거나 애매한 항목은 비워도 됩니다. 있는 것만 적어도 충분합니다.",
            "how_to_answer": "아래 형식으로 적어 주세요.\n학교: ...\n전공: ...\n학력 기간: ...\n언어: ...\n프레임워크: ...\n도구: ...\n공개 산출물/오픈소스: ...",
            "example": "학교: OO대학교\n전공: 컴퓨터공학\n학력 기간: 2014 - 2018\n언어: TypeScript, JavaScript\n프레임워크: React, Next.js\n도구: Storybook, Playwright, Sentry\n공개 산출물/오픈소스: 사내 디자인 토큰 추출 도구 오픈소스화",
            "fields": [
                {"label": "학교", "path": "profile.education[0].school"},
                {"label": "전공", "path": "profile.education[0].major"},
                {"label": "학력 기간", "path": "profile.education[0].period"},
                {"label": "언어", "path": "profile.skills.languages"},
                {"label": "프레임워크", "path": "profile.skills.frameworks"},
                {"label": "도구", "path": "profile.skills.tools"},
                {"label": "공개 산출물/오픈소스", "path": "profile.open_source"},
            ],
        },
    ]


def persona_question(state: dict) -> dict[str, Any]:
    persona = state.get("persona", {})
    evidence = persona.get("evidence_snippets", [])
    evidence_line = "; ".join(evidence[:2]) if evidence else "근거 경험이 아직 충분하지 않습니다."
    return {
        "id": "persona-approval",
        "step": "persona",
        "kind": "single",
        "stage_label": "캐릭터 확인",
        "path": "persona.approved",
        "prompt": f"지금까지 보면 당신은 '{persona.get('archetype_name', '미정')}' 쪽에 가깝습니다. 이 방향으로 문서 톤을 잡아도 될까요?",
        "interviewer_message": "틀리면 고치면 됩니다. 지금은 '맞다/아니다' 정도만 편하게 말해 주세요.",
        "how_to_answer": "맞으면 '네', 수정이 필요하면 '아니오: 더 맞는 방향'처럼 답하면 됩니다.",
        "example": "네, 이 방향이 맞아요.",
        "why": f"현재 근거: {evidence_line}",
    }


def build_question_sets(state: dict) -> list[dict[str, Any]]:
    questions: list[dict[str, Any]] = [meta_question()]
    for index in range(2):
        questions.append(experience_block(index, "identity"))
        questions.append(experience_block(index, "story"))
        questions.append(experience_block(index, "outcome"))
    questions.extend(values_question_sets())
    questions.extend(motivation_question_sets())
    if not state.get("persona", {}).get("archetype_name") and complete_experience_count(state) >= 2:
        state["persona"] = generate_persona(state.get("experiences", []), state.get("values", {}), state.get("working_style", {}))
    questions.append(persona_question(state))
    return questions


def question_answered(state: dict, question: dict[str, Any]) -> bool:
    if question["kind"] == "single":
        if question.get("path") == "persona.approved":
            return bool(get_value(state, question["path"], False))
        return not is_blank(get_value(state, question["path"]))
    return all(not is_blank(get_value(state, field["path"])) for field in question.get("fields", []))


def complete_experience_count(state: dict) -> int:
    count = 0
    for exp in state.get("experiences", []):
        if all(not is_blank(exp.get(field)) for field in EXPERIENCE_REQUIRED_FIELDS):
            count += 1
    return count


def step_complete(state: dict, step: str) -> bool:
    relevant = [question for question in build_question_sets(state) if question["step"] == step]
    if step == "persona":
        return bool(state.get("persona", {}).get("archetype_name")) and bool(state.get("persona", {}).get("approved"))
    return all(question_answered(state, question) for question in relevant)


def sync_progress(state: dict) -> dict:
    while True:
        current = state["progress"]["current_step"]
        if current == "review" or not step_complete(state, current):
            return state
        next_index = STEP_SEQUENCE.index(current) + 1
        state = update_progress(state, STEP_SEQUENCE[next_index])


def enrich_question(state: dict, question: dict[str, Any]) -> dict[str, Any]:
    completed, total, percentage = stage_progress(state)
    enriched = dict(question)
    enriched["progress"] = {
        "completed": completed,
        "total": total,
        "percentage": percentage,
    }
    enriched["encouragement"] = ENCOURAGEMENTS.get(question["step"], "")
    return enriched


def build_next_questions(state: dict, limit: int = 1) -> list[dict[str, Any]]:
    state = sync_progress(state)
    current_step = state["progress"]["current_step"]
    if current_step == "review":
        state["progress"]["pending_questions"] = []
        return []

    step_questions = [question for question in build_question_sets(state) if question["step"] == current_step]
    pending = [enrich_question(state, question) for question in step_questions if not question_answered(state, question)]
    state["progress"]["pending_questions"] = pending[:limit]
    return state["progress"]["pending_questions"]


LABEL_SYNONYMS: dict[str, set[str]] = {
    "협업맥락": {"협업방식", "협업", "협업경험", "같이한사람", "팀워크"},
    "배운점": {"배움", "교훈", "깨달은점", "얻은것"},
    "생긴습관": {"습관", "변화", "달라진점", "이후변화"},
    "성과": {"결과", "임팩트", "impact", "효과"},
    "기술스택": {"기술", "사용기술", "스택", "techstack", "도구"},
    "시작계기": {"동기", "계기", "배경", "왜시작했나"},
    "가장어려웠던문제": {"어려움", "도전", "챌린지", "문제"},
    "당시감정": {"감정", "느낌", "기분"},
    "내가한행동": {"행동", "해결", "실행", "대응"},
    "핵심가치3개": {"가치", "핵심가치", "중요한가치"},
    "좋은일의기준": {"잘한일기준", "일잘하는기준"},
    "팀에서잘맞는역할": {"팀역할", "팀에서의역할"},
    "가장자랑스러운순간": {"자랑스러운순간", "뿌듯했던때", "가장뿌듯했던순간"},
    "후회했지만배운순간": {"아쉬운경험", "후회", "아쉬웠던결정과배운점"},
    "동료들이보는나": {"동료평가", "동료가보는나"},
    "문제를만나면": {"문제만났을때", "문제를만났을때", "문제대응"},
    "자주반복하는루틴": {"루틴", "업무습관", "업무루틴"},
    "스트레스대응": {"스트레스", "스트레스대처"},
    "결정기준": {"의사결정기준", "판단기준", "의사결정"},
}


def _fuzzy_match_label(input_label: str, candidates: dict[str, str]) -> tuple[str | None, float]:
    """입력 라벨과 가장 유사한 후보를 찾는다. (동의어 → 부분 포함 → 공통 문자 비율)"""
    import unicodedata

    def normalize(s: str) -> str:
        s = unicodedata.normalize("NFC", s.strip().lower())
        for particle in ("은", "는", "이", "가", "을", "를", "의", "에서", "에", "으로", "로"):
            if s.endswith(particle) and len(s) > len(particle):
                s = s[: -len(particle)]
        return re.sub(r"\s+", "", s)

    norm_input = normalize(input_label)
    if not norm_input:
        return None, 0.0

    best_path: str | None = None
    best_score = 0.0
    for candidate_label, path in candidates.items():
        norm_candidate = normalize(candidate_label)
        if not norm_candidate:
            continue
        # 정확 매칭
        if norm_input == norm_candidate:
            return path, 1.0
        # 동의어 매칭
        synonyms = LABEL_SYNONYMS.get(norm_candidate, set())
        if norm_input in synonyms:
            return path, 0.95
        # 부분 포함
        if norm_input in norm_candidate or norm_candidate in norm_input:
            score = min(len(norm_input), len(norm_candidate)) / max(len(norm_input), len(norm_candidate))
            score = max(score, 0.6)
        else:
            # 공통 문자 비율
            common = sum(1 for c in norm_input if c in norm_candidate)
            score = (2 * common) / (len(norm_input) + len(norm_candidate)) if (len(norm_input) + len(norm_candidate)) > 0 else 0.0
        if score > best_score:
            best_score = score
            best_path = path
    return best_path, best_score


FUZZY_MATCH_THRESHOLD = 0.55


def parse_group_answer(question: dict[str, Any], raw_value: str) -> dict[str, str]:
    parsed: dict[str, str] = {}
    aliases = {field["label"].strip().lower(): field["path"] for field in question.get("fields", [])}
    unmatched: list[str] = []
    for line in raw_value.splitlines():
        stripped = line.strip()
        if not stripped or ":" not in stripped:
            continue
        label, value = stripped.split(":", 1)
        normalized_label = label.strip().lower()
        if normalized_label in aliases:
            parsed[aliases[normalized_label]] = value.strip()
        else:
            path, score = _fuzzy_match_label(normalized_label, aliases)
            if path and score >= FUZZY_MATCH_THRESHOLD and path not in parsed:
                parsed[path] = value.strip()
            else:
                unmatched.append(label.strip())
    if unmatched:
        expected = ", ".join(f"'{field['label']}'" for field in question.get("fields", []))
        print(f"⚠ 인식되지 않은 라벨: {', '.join(unmatched)}. 기대 라벨: {expected}")
    return parsed


def apply_answer_to_question(state: dict, question: dict[str, Any], raw_value: str) -> dict:
    if question["kind"] == "single":
        set_value(state, question["path"], coerce_value(question["path"], raw_value))
    else:
        parsed = parse_group_answer(question, raw_value)
        for field in question.get("fields", []):
            path = field["path"]
            if path in parsed:
                set_value(state, path, coerce_value(path, parsed[path]))
    if state["progress"]["current_step"] == "motivation" and step_complete(state, "motivation"):
        state["persona"] = generate_persona(state.get("experiences", []), state.get("values", {}), state.get("working_style", {}))
    if question.get("path") == "persona.approved" and get_value(state, "persona.approved") is False:
        state["progress"]["pending_questions"] = [enrich_question(state, persona_question(state))]
    state = sync_progress(state)
    return state


def status_snapshot(state: dict) -> dict[str, Any]:
    completed, total, percentage = stage_progress(state)
    return {
        "session_id": state["session_id"],
        "current_step": state["progress"]["current_step"],
        "current_stage_label": STAGE_LABELS.get(state["progress"]["current_step"], state["progress"]["current_step"]),
        "stage_position": {
            "current": stage_position(state["progress"]["current_step"])[0],
            "total": stage_position(state["progress"]["current_step"])[1],
        },
        "completed_steps": state["progress"]["completed_steps"],
        "progress": {
            "completed": completed,
            "total": total,
            "percentage": percentage,
        },
        "roadmap_shown": state.get("progress", {}).get("roadmap_shown", False),
        "pending_questions": state["progress"]["pending_questions"],
    }


def format_question(question: dict[str, Any], current_step: str) -> str:
    progress = question.get("progress", {})
    current_stage, total_stages = stage_position(current_step)
    lines = [
        f"[진행도] {progress.get('completed', 0)}/{progress.get('total', 0)} 질문 묶음 완료 ({progress.get('percentage', 0)}%)",
        f"[현재 단계] {current_stage}/{total_stages}단계 · {STAGE_LABELS.get(current_step, current_step)}",
        f"[인터뷰어] {question.get('interviewer_message', '')}",
        "",
        f"질문: {question['prompt']}",
    ]
    if question.get("why"):
        lines.append(f"왜 묻는지: {question['why']}")
    lines.append(f"답변 방법: {question['how_to_answer']}")
    lines.append(f"예시: {question['example']}")
    if question.get("encouragement"):
        lines.append(f"한 마디: {question['encouragement']}")
    return "\n".join(lines)


def print_questions(questions: list[dict[str, Any]], current_step: str) -> None:
    if not questions:
        print("인터뷰 질문이 모두 끝났습니다. 이제 문서 생성이나 수정 단계로 넘어가면 됩니다.")
        return
    for question in questions:
        print(format_question(question, current_step))


def command_next(session_id: str, limit: int) -> int:
    state = load_session(session_id)
    if not state:
        return 1
    questions = build_next_questions(state, limit=limit)
    if not state.get("progress", {}).get("roadmap_shown", False):
        print(roadmap_text(state))
        print()
        state["progress"]["roadmap_shown"] = True
    save_session(state)
    print_questions(questions, state["progress"]["current_step"])
    return 0


def command_answer(session_id: str, answer: str) -> int:
    state = load_session(session_id)
    if not state:
        return 1
    pending = state.get("progress", {}).get("pending_questions", [])
    if not pending:
        pending = build_next_questions(state, limit=1)
    if not pending:
        save_session(state)
        print("답변할 pending question이 없습니다.")
        return 0

    target = pending[0]
    state = apply_answer_to_question(state, target, answer)
    next_questions = build_next_questions(state, limit=1)
    save_session(state)

    completed, total, percentage = stage_progress(state)
    print(f"[인터뷰어] 잘 들었습니다. 지금까지 {completed}/{total} 묶음이 정리됐고 진행도는 {percentage}%입니다.")
    if next_questions:
        print(f"[다음 단계] {STAGE_LABELS.get(state['progress']['current_step'], state['progress']['current_step'])}")
        print(f"[다음 질문 예고] {next_questions[0]['prompt']}")
    else:
        print("[인터뷰어] 인터뷰 질문은 모두 끝났습니다. 이제 문서를 만들 수 있습니다.")
    return 0


def command_set(session_id: str, path: str, value: str) -> int:
    state = load_session(session_id)
    if not state:
        return 1
    set_value(state, path, coerce_value(path, value))
    state = sync_progress(state)
    build_next_questions(state, limit=1)
    save_session(state)
    print(f"✓ Field updated: {path}")
    return 0


def command_status(session_id: str) -> int:
    state = load_session(session_id)
    if not state:
        return 1
    build_next_questions(state, limit=1)
    save_session(state)
    print(json.dumps(status_snapshot(state), ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="career-coach interview runner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    next_parser = subparsers.add_parser("next", help="다음 질문 생성")
    next_parser.add_argument("session_id", help="세션 ID")
    next_parser.add_argument("--limit", type=int, default=1, help="한 번에 생성할 질문 수")

    answer_parser = subparsers.add_parser("answer", help="현재 pending question에 답변")
    answer_parser.add_argument("session_id", help="세션 ID")
    answer_parser.add_argument("answer", help="답변 문자열")

    set_parser = subparsers.add_parser("set", help="특정 path에 직접 답변 저장")
    set_parser.add_argument("session_id", help="세션 ID")
    set_parser.add_argument("path", help="업데이트할 path")
    set_parser.add_argument("value", help="저장할 값")

    status_parser = subparsers.add_parser("status", help="세션 인터뷰 상태 출력")
    status_parser.add_argument("session_id", help="세션 ID")

    args = parser.parse_args()

    if args.command == "next":
        return command_next(args.session_id, args.limit)
    if args.command == "answer":
        return command_answer(args.session_id, args.answer)
    if args.command == "set":
        return command_set(args.session_id, args.path, args.value)
    if args.command == "status":
        return command_status(args.session_id)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
