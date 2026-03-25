#!/usr/bin/env python3
"""career-coach 스모크 테스트.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

from init_session import generate_session_id, init_session
from document_renderer import render_documents
from interview_runner import apply_answer_to_question, build_next_questions
from persona_generator import generate_persona
from save_session import save_session
from validate_skill_layout import collect_source_path_violations, collect_unknown_paths


def build_sample_state() -> dict:
    session_id = generate_session_id() + "-smoke"
    state = init_session(session_id, "김개발", "토스")
    state["metadata"].update(
        {
            "headline": "사용자 경험과 성능 개선을 함께 챙기는 프론트엔드 개발자",
            "target_position": "시니어 프론트엔드 개발자",
            "document_types": ["resume", "coverletter"],
            "career_level": "시니어",
        }
    )
    state["metadata"]["contact"].update(
        {
            "email": "dev@example.com",
            "phone": "010-1234-5678",
            "github": "https://github.com/devkim",
            "portfolio": "https://devkim.dev",
        }
    )
    state["experiences"] = [
        {
            "title": "실시간 대시보드 성능 개선",
            "role": "Frontend Engineer",
            "period": "2024.01 - 2024.10",
            "company": "ABC SaaS",
            "background": "사용자가 검색할 때마다 화면이 멈추는 문제가 반복됐습니다.",
            "challenge": "병목 지점이 렌더링인지 네트워크인지 빠르게 분리해야 했습니다.",
            "emotion": "배포 이후 불편 제보가 쌓이자 조급함과 책임감을 동시에 느꼈습니다.",
            "solution": "프로파일링과 API 분리를 병행해 원인을 좁히고, 가상화와 메모이제이션을 적용했습니다.",
            "collaboration": "디자이너, PM과 함께 우선순위를 재조정했습니다.",
            "learning": "성능 이슈를 코드 문제가 아니라 사용자 신뢰 문제로 보게 됐습니다.",
            "habit": "재현 스크립트를 먼저 만들고 작은 가설부터 검증합니다.",
            "impact": "검색 지연 시간을 1.8초에서 250ms로 줄였고 CS 문의를 40% 줄였습니다.",
            "tech_stack": ["React", "TypeScript", "TanStack Query"],
        },
        {
            "project": "디자인 시스템 리빌드",
            "role": "Lead Frontend Engineer",
            "period": "2023.03 - 2023.12",
            "company": "ABC SaaS",
            "motivation": "컴포넌트가 팀마다 달라 신규 기능 개발 속도가 느렸습니다.",
            "challenge": "각 팀의 요구가 달라 공통 규칙을 만드는 데 저항이 있었습니다.",
            "emotion": "처음엔 반대가 많아 답답했지만, 기준을 만들수록 팀 대화가 쉬워졌습니다.",
            "solution": "토큰, 컴포넌트 API, 문서화를 함께 정비하고 시범 팀부터 적용했습니다.",
            "relationships": "디자인, QA, 앱팀과 주간 리뷰를 만들었습니다.",
            "growth": "좋은 구조는 설득 가능한 기준까지 포함해야 한다는 점을 배웠습니다.",
            "quirks": "변경 전에 항상 비교 화면을 만들어 팀이 직접 보게 합니다.",
            "impact": "신규 화면 개발 시간을 평균 30% 단축했고 UI 결함을 25% 줄였습니다.",
            "tech_stack": ["React", "Storybook", "Figma", "CSS Variables"],
        },
    ]
    state["values"]["top_three"] = ["사용자 경험", "팀 투명성", "기술 부채 관리"]
    state["working_style"].update(
        {
            "problem_reaction": "문제를 분해하고 재현부터 확인합니다.",
            "routine_habits": "오전에는 깊은 작업, 오후에는 협업과 리뷰에 집중합니다.",
            "stress_coping": "문제를 글로 정리하고 팀과 빠르게 공유합니다.",
        }
    )
    state["motivation_profile"] = {
        "why_company": "토스가 사용자 문제를 집요하게 다루는 방식이 제가 일하는 태도와 닮아 있습니다.",
        "why_position": "프론트엔드 품질과 제품 속도를 동시에 끌어올리는 역할에 강점이 있습니다.",
        "matching_points": [
            "복잡한 화면에서도 체감 성능을 개선한 경험",
            "디자인 시스템과 협업 구조를 함께 다듬은 경험",
        ],
        "desired_problems": "빠르게 성장하는 제품에서 품질 저하 없이 확장 가능한 UI 기반을 만들고 싶습니다.",
    }
    state["profile"] = {
        "education": [{"school": "OO대학교", "major": "컴퓨터공학", "period": "2014 - 2018"}],
        "skills": {
            "languages": ["TypeScript", "JavaScript"],
            "frameworks": ["React", "Next.js"],
            "tools": ["Storybook", "Playwright", "Sentry"],
        },
        "certifications": [],
        "open_source": ["사내 디자인 토큰 추출 도구 오픈소스화"],
    }
    state["target_analysis"] = {
        "company_type": "스타트업",
        "company_culture": "빠른 실행, 높은 제품 완성도",
        "jd_content": "React TypeScript 성능 최적화 협업 ownership 사용자 중심",
        "jd_keywords": [],
        "desired_tone": "전문성",
        "tone_adjustments": {},
    }
    state["persona"] = generate_persona(
        state["experiences"],
        state["values"],
        state["working_style"],
    )
    return state


def main() -> int:
    unknown_paths = collect_unknown_paths()
    if unknown_paths:
        raise AssertionError(f"스킬 폴더에 잘못 배치된 파일이 있습니다: {unknown_paths}")
    source_violations = collect_source_path_violations()
    if source_violations:
        raise AssertionError(f"금지된 경로 처리 패턴이 남아 있습니다: {source_violations}")

    interview_state = init_session(generate_session_id() + "-interview", "김인터뷰", "토스")
    next_questions = build_next_questions(interview_state, limit=1)
    if not next_questions or next_questions[0]["id"] != "meta-overview":
        raise AssertionError("interview runner가 meta 단계 질문을 만들지 못했습니다.")
    interview_state = apply_answer_to_question(
        interview_state,
        next_questions[0],
        "이메일: runner@example.com\n지원 포지션: 프론트엔드 개발자\n문서 종류: both\n경력 레벨: 미드",
    )
    if interview_state["metadata"]["contact"]["email"] != "runner@example.com":
        raise AssertionError("interview runner가 답변을 저장하지 못했습니다.")

    state = build_sample_state()
    save_session(state)
    generated = render_documents(state)

    for path in generated.values():
        content = open(path, "r", encoding="utf-8").read()
        if "{" in content or "}" in content:
            raise AssertionError(f"플레이스홀더가 남아 있습니다: {path}")
        if "망할 이유가 없다" in content:
            raise AssertionError(f"위험한 지원 동기 표현이 남아 있습니다: {path}")
        if "기여하고싶다" in content:
            raise AssertionError(f"띄어쓰기 보정이 실패했습니다: {path}")

    resume_content = open(generated["resume"], "r", encoding="utf-8").read()
    coverletter_content = open(generated["coverletter"], "r", encoding="utf-8").read()
    if "Selected Open Source" not in resume_content:
        raise AssertionError("이력서 오픈소스 섹션이 생성되지 않았습니다.")
    if "실시간 대시보드 성능 개선" not in coverletter_content:
        raise AssertionError("legacy experience schema 정규화가 실패했습니다.")
    if state["persona"]["archetype_name"] not in resume_content:
        raise AssertionError("페르소나 요약 반영이 실패했습니다.")

    print("✓ smoke test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
