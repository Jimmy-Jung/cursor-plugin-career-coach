#!/usr/bin/env python3
"""커리어 문서 렌더러.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from anti_pattern_checker import check_ai_patterns, remove_ai_patterns
from jd_analyzer import analyze_company_signals, extract_keywords, score_experience_for_target
from save_session import load_session, save_session
from schema_utils import normalize_state
from storage_paths import TEMPLATES_DIR, build_career_output_dir
from validators import validate_render_state


class SafeDict(dict):
    def __missing__(self, key: str) -> str:
        return ""


def slugify(value: str) -> str:
    slug = re.sub(r"[^0-9A-Za-z가-힣]+", "-", value.strip())
    return slug.strip("-") or "career-document"


def summarize_sentence(text: str, fallback: str) -> str:
    stripped = remove_ai_patterns(text or "").strip()
    if not stripped:
        return fallback
    sentence = re.split(r"(?<=[.!?])\s+|\n+", stripped)[0].strip()
    return sentence or fallback


def summarize_last_sentence(text: str, fallback: str) -> str:
    stripped = remove_ai_patterns(text or "").strip()
    if not stripped:
        return fallback
    parts = [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", stripped) if part.strip()]
    return parts[-1] if parts else fallback


def first_metric_phrase(impact: str) -> str:
    cleaned = remove_ai_patterns(impact or "")
    if not cleaned:
        return "정량적 성과를 만든 경험이 있습니다"
    metric_match = re.search(r"(.+?\d+% [^,(]+(?:\([^)]*\))?)", cleaned)
    if metric_match:
        return metric_match.group(1).strip().rstrip(".")
    chunk = re.split(r"\.\s+| 및 | 그리고 ", cleaned)[0].strip()
    return (chunk or cleaned).rstrip(".")


def format_contact(contact: dict) -> str:
    parts = [contact.get("email", ""), contact.get("phone", "")]
    parts.extend([contact.get("github", ""), contact.get("linkedin", ""), contact.get("portfolio", "")])
    return " | ".join(part for part in parts if part)


def persona_primary_type(state: dict) -> str:
    return state.get("persona", {}).get("primary", {}).get("type", "")


def persona_style_rules(state: dict) -> dict:
    return state.get("persona", {}).get("style_rules", {})


def tone_profile(state: dict) -> dict:
    return state.get("target_analysis", {}).get("tone_adjustments", {})


def resolved_headline(state: dict) -> str:
    metadata = state.get("metadata", {})
    headline = metadata.get("headline", "").strip()
    if headline:
        return headline

    title = metadata.get("target_position", "").strip() or "지원 포지션"
    phrase_map = {
        "problem_solver": "문제를 집요하게 추적하는",
        "explorer": "빠르게 실험하고 검증하는",
        "craftsperson": "구조와 완성도를 다듬는",
        "connector": "협업 맥락을 정리하고 연결하는",
        "pioneer": "변화를 제안하고 기준을 만드는",
    }
    phrase = phrase_map.get(persona_primary_type(state), "")
    if not phrase:
        return title

    lower_title = title.lower()
    role_noun = "개발자" if any(token in lower_title for token in ("개발", "엔지니어", "engineer", "frontend", "backend", "ios", "android")) else "실무자"
    return f"{title} | {phrase} {role_noun}"


def update_target_analysis(state: dict) -> None:
    target = state.setdefault("target_analysis", {})
    jd_content = target.get("jd_content", "")
    company_type = target.get("company_type", "") or "기타"
    desired_tone = target.get("desired_tone", "")

    target["jd_keywords"] = extract_keywords(jd_content)
    target["tone_adjustments"] = analyze_company_signals(jd_content, company_type, desired_tone)


def top_experiences(state: dict, limit: int = 3) -> list[dict]:
    keywords = state.get("target_analysis", {}).get("jd_keywords", [])
    experiences = state.get("experiences", [])
    ranked = sorted(experiences, key=lambda exp: score_experience_for_target(exp, keywords), reverse=True)
    return ranked[:limit]


def render_resume_experience(exp: dict, primary_type: str = "") -> str:
    lines = [
        f"### {exp.get('project', '프로젝트')}",
        f"**{exp.get('role', '')}** | {exp.get('period', '')} | {exp.get('company', '')}".strip(" |"),
        "",
    ]
    if primary_type == "connector":
        ordered_sections = [
            ("문제", exp.get("challenge", "") or exp.get("motivation", "")),
            ("협업", exp.get("relationships", "")),
            ("행동", exp.get("solution", "")),
            ("성과", exp.get("impact", "")),
        ]
    elif primary_type == "craftsperson":
        ordered_sections = [
            ("문제", exp.get("challenge", "") or exp.get("motivation", "")),
            ("행동", exp.get("solution", "")),
            ("개선", exp.get("growth", "")),
            ("성과", exp.get("impact", "")),
        ]
    else:
        ordered_sections = [
            ("문제", exp.get("challenge", "") or exp.get("motivation", "")),
            ("행동", exp.get("solution", "")),
            ("협업", exp.get("relationships", "")),
            ("성과", exp.get("impact", "")),
        ]

    for label, value in ordered_sections:
        if value:
            lines.append(f"{label}: {value}")
    if exp.get("tech_stack"):
        lines.append(f"기술: {', '.join(exp['tech_stack'])}")
    return "\n".join(line for line in lines if line).strip()


def map_narrative_token(exp: dict, token: str, include_emotion: bool) -> tuple[str, str]:
    normalized = token.strip()
    mappings = [
        ({"상황", "호기심"}, ("상황", exp.get("motivation", ""))),
        ({"문제", "한계", "간극"}, ("문제", exp.get("challenge", ""))),
        ({"감정"}, ("감정", exp.get("emotion", "") if include_emotion else "")),
        ({"가설", "실험", "실행", "개선 기준", "제안"}, ("실행", exp.get("solution", ""))),
        ({"조율", "공유", "협업"}, ("협업", exp.get("relationships", ""))),
        ({"성과", "발견", "변화", "증명"}, ("성과", exp.get("impact", ""))),
        ({"배움", "습관 변화", "정리", "지속 가능성"}, ("배움", exp.get("growth", "") or exp.get("quirks", ""))),
    ]
    for keys, mapped in mappings:
        if normalized in keys:
            return mapped
    return ("", "")


def coverletter_sections_by_narrative(exp: dict, state: dict) -> list[tuple[str, str]]:
    narrative_order = persona_style_rules(state).get("narrative_order", [])
    include_emotion = tone_profile(state).get("emotion_display", 0.5) >= 0.6 and bool(exp.get("emotion"))
    if not narrative_order:
        return []

    sections: list[tuple[str, str]] = []
    seen_labels: set[str] = set()
    for token in narrative_order:
        label, value = map_narrative_token(exp, token, include_emotion)
        if not label or not value or label in seen_labels:
            continue
        sections.append((label, value))
        seen_labels.add(label)

    for fallback in [
        ("상황", exp.get("motivation", "")),
        ("문제", exp.get("challenge", "")),
        ("감정", exp.get("emotion", "") if include_emotion else ""),
        ("실행", exp.get("solution", "")),
        ("협업", exp.get("relationships", "")),
        ("성과", exp.get("impact", "")),
        ("배움", exp.get("growth", "") or exp.get("quirks", "")),
    ]:
        label, value = fallback
        if value and label not in seen_labels:
            sections.append((label, value))
            seen_labels.add(label)

    return sections


def render_coverletter_experience(exp: dict, state: dict) -> str:
    primary_type = persona_primary_type(state)
    include_emotion = tone_profile(state).get("emotion_display", 0.5) >= 0.6 and bool(exp.get("emotion"))
    blocks = [f"### {exp.get('project', '핵심 경험')}", ""]
    narrative_sections = coverletter_sections_by_narrative(exp, state)

    if narrative_sections:
        for label, value in narrative_sections:
            blocks.append(f"{label}: {value}")
        return "\n".join(blocks).strip()

    if primary_type == "connector":
        ordered_sections = [
            ("상황", exp.get("motivation", "")),
            ("협업 맥락", exp.get("relationships", "")),
            ("실행", exp.get("solution", "")),
            ("성과", exp.get("impact", "")),
            ("배움", exp.get("growth", "")),
        ]
    elif primary_type == "pioneer":
        ordered_sections = [
            ("상황", exp.get("motivation", "")),
            ("한계", exp.get("challenge", "")),
            ("제안과 실행", exp.get("solution", "")),
            ("협업", exp.get("relationships", "")),
            ("성과", exp.get("impact", "")),
            ("배움", exp.get("growth", "")),
        ]
    else:
        ordered_sections = [
            ("상황", exp.get("motivation", "")),
            ("문제", exp.get("challenge", "")),
            ("감정", exp.get("emotion", "") if include_emotion else ""),
            ("실행", exp.get("solution", "")),
            ("협업", exp.get("relationships", "")),
            ("성과", exp.get("impact", "")),
            ("배움", exp.get("growth", "")),
        ]

    for label, value in ordered_sections:
        if value:
            blocks.append(f"{label}: {value}")
    return "\n".join(blocks).strip()


def render_skills(profile: dict, experiences: list[dict]) -> str:
    skills = profile.get("skills", {})
    derived_tools: list[str] = []
    preferred_tools = {
        "Xcode",
        "Git",
        "Tuist",
        "Xcode Cloud",
        "GitHub Actions",
        "CocoaPods",
        "TestFlight",
        "Fastlane",
        "Jira",
        "Sentry",
        "Playwright",
        "Storybook",
    }

    for exp in experiences:
        for item in exp.get("tech_stack", []):
            if item in preferred_tools and item not in derived_tools:
                derived_tools.append(item)

    explicit_tools = [item for item in skills.get("tools", []) if item not in {"Cursor", "Codex", "Claude", "ChatGPT"}]
    merged_tools = []
    for item in explicit_tools + derived_tools:
        if item not in merged_tools:
            merged_tools.append(item)

    lines = []
    if skills.get("languages"):
        lines.append(f"**언어:** {', '.join(skills['languages'])}")
    if skills.get("frameworks"):
        lines.append(f"**프레임워크:** {', '.join(skills['frameworks'])}")
    if merged_tools:
        lines.append(f"**개발/배포 도구:** {', '.join(merged_tools[:6])}")
    return "\n\n".join(lines) if lines else "입력된 기술 스택 정보가 없습니다."


def render_education(profile: dict) -> str:
    education = profile.get("education", [])
    if not education:
        return "입력된 학력 정보가 없습니다."
    blocks = []
    for item in education:
        detail = " | ".join(
            filter(
                None,
                [item.get("school", ""), item.get("major", ""), item.get("degree", ""), item.get("period", "")],
            )
        )
        blocks.append(f"- {detail}")
    return "\n".join(blocks)


def render_links(contact: dict) -> str:
    links = []
    for label, key in (("GitHub", "github"), ("LinkedIn", "linkedin"), ("포트폴리오", "portfolio"), ("블로그", "blog")):
        if contact.get(key):
            links.append(f"- **{label}:** {contact[key]}")
    return "\n".join(links) if links else "추가 링크 정보가 없습니다."


def render_open_source(profile: dict) -> str:
    projects = profile.get("open_source", [])
    if not projects:
        return "- 오픈소스 정보가 없습니다."

    lines = []
    for item in projects[:3]:
        if isinstance(item, dict):
            name = item.get("name", "프로젝트")
            url = item.get("url", "")
            description = item.get("description", "")
            if url:
                line = f"- **{name}** ({url})"
            else:
                line = f"- **{name}**"
            if description:
                line += f": {description}"
            lines.append(line)
        else:
            lines.append(f"- {item}")
    return "\n".join(lines)


def render_certifications(profile: dict) -> str:
    certifications = profile.get("certifications", [])
    if not certifications:
        return "- 자격증 및 수료 정보가 없습니다."

    lines = []
    for item in certifications[:4]:
        if isinstance(item, dict):
            name = str(item.get("name", "") or "")
            date = str(item.get("date", "") or "")
            item_type = str(item.get("type", "") or "")
            detail = " | ".join(filter(None, [name, item_type, date]))
            lines.append(f"- {detail}")
        else:
            lines.append(f"- {item}")
    return "\n".join(lines)


def render_summary(state: dict, experiences: list[dict]) -> str:
    persona = state.get("persona", {})
    lead = experiences[0] if experiences else {}
    second = experiences[1] if len(experiences) > 1 else {}
    headline = resolved_headline(state)
    archetype_name = persona.get("archetype_name", "")
    secondary_name = persona.get("secondary", {}).get("name", "")
    normalized_headline = headline.replace(" ", "")
    normalized_archetype = archetype_name.replace(" ", "")
    has_same_problem_solving_family = "문제해결" in normalized_headline and "문제해결" in normalized_archetype

    segments = [
        headline,
        f"{archetype_name} 성향으로 문제를 구조적으로 해결해 왔습니다."
        if archetype_name and normalized_archetype not in normalized_headline and not has_same_problem_solving_family
        else "",
        f"{secondary_name} 성향도 함께 보여 왔습니다." if secondary_name and persona.get("is_hybrid") else "",
        f"{lead.get('project', '')}에서 {first_metric_phrase(lead.get('impact', ''))}." if lead else "",
        f"{second.get('project', '')}에서는 {first_metric_phrase(second.get('impact', ''))}." if second else "",
    ]
    return " ".join(segment for segment in segments if segment).strip()


def build_motivation_intro(state: dict) -> str:
    motivation = state.get("motivation_profile", {})
    company = state.get("metadata", {}).get("target_company", "해당 회사")
    position = state.get("metadata", {}).get("target_position", "해당 포지션")

    why_company = summarize_sentence(
        motivation.get("why_company", ""),
        f"{company}가 다루는 사용자 문제와 서비스 규모가 지금까지의 경험을 확장하기에 적합하다고 판단했습니다.",
    )
    why_position = summarize_sentence(
        motivation.get("why_position", ""),
        f"{position} 포지션에서 구조 개선과 사용자 경험 개선 역량을 함께 보여드릴 수 있다고 생각합니다.",
    )
    if tone_profile(state).get("emotion_display", 0.5) >= 0.65:
        return f"{why_company}\n\n{why_position}".strip()
    return f"{why_company} {why_position}".strip()


def build_contribution_section(state: dict, selected: list[dict]) -> str:
    company = state.get("metadata", {}).get("target_company", "해당 팀")
    matching_points = state.get("motivation_profile", {}).get("matching_points", [])
    desired = summarize_last_sentence(
        state.get("motivation_profile", {}).get("desired_problems", ""),
        "사용자 경험과 개발 생산성이 함께 좋아지는 구조를 만들고 싶습니다.",
    )
    lines = []
    primary = persona_primary_type(state)
    style = persona_style_rules(state)
    default_contribution_line = {
        "problem_solver": "복잡한 문제에서 원인을 좁히고 판단 근거를 세우는 방식으로 기여하겠습니다.",
        "explorer": "불확실한 문제도 빠르게 실험하고 검증하는 방식으로 기여하겠습니다.",
        "craftsperson": "지속 가능한 구조와 품질 기준을 만드는 방식으로 기여하겠습니다.",
        "connector": "팀 간 맥락을 정리하고 협업 비용을 줄이는 방식으로 기여하겠습니다.",
        "pioneer": "더 나은 기준을 제안하고 작게 증명해 확산시키는 방식으로 기여하겠습니다.",
    }

    if style.get("resume_focus"):
        lines.append(f"- 제가 강하게 보여드릴 수 있는 방식은 {style['resume_focus']}입니다.")

    for point in matching_points[:2]:
        clean_point = point.rstrip(".")
        particle = "를" if clean_point and clean_point[-1] in "아야어여오요우유으이" else "을"
        lines.append(f"- {clean_point} 경험{particle} {company} 서비스에 바로 연결할 수 있습니다.")

    if selected:
        lead = selected[0]
        lines.append(f"- {lead.get('project', '대표 경험')}에서 만든 성과를 유사한 제품 환경에 빠르게 적용할 수 있습니다.")

    if primary in default_contribution_line:
        lines.append(f"- {default_contribution_line[primary]}")
    desired_sentence = desired.rstrip(".")
    lines.append(f"- 입사 후에는 {desired_sentence}에 기여하고 싶습니다.")
    return "\n".join(lines)


def build_closing_section(state: dict, selected: list[dict]) -> str:
    company = state.get("metadata", {}).get("target_company", "해당 조직")
    desired = summarize_last_sentence(
        state.get("motivation_profile", {}).get("desired_problems", ""),
        "문제를 빠르게 구조화하고 협업이 쉬운 개발 문화를 만드는 데 기여하겠습니다.",
    )
    evidence = state.get("persona", {}).get("evidence_snippets", [])
    if selected:
        desired_sentence = desired.rstrip(".")
        closing = f"{company}에서는 {selected[0].get('project', '대표 경험')}에서 보여드린 실행력으로 {desired_sentence}에 기여하겠습니다."
        if tone_profile(state).get("emotion_display", 0.5) >= 0.65 and evidence:
            return f"{closing} 특히 {evidence[0]}"
        return closing
    return desired


def choose_template_path(state: dict, document_type: str) -> Path:
    company_type = state.get("target_analysis", {}).get("company_type", "")
    tone = state.get("target_analysis", {}).get("tone_adjustments", {})

    if document_type == "resume":
        if company_type in {"대기업", "외국계"} or tone.get("structure") == "impact-driven":
            return TEMPLATES_DIR / "resume-modern.md"
        return TEMPLATES_DIR / "resume-technical.md"

    if tone.get("emotion_display", 0.5) >= 0.65 or tone.get("structure") == "story-driven":
        return TEMPLATES_DIR / "coverletter-narrative.md"
    return TEMPLATES_DIR / "coverletter-concise.md"


def render_template(template_path: Path, context: dict) -> str:
    template = template_path.read_text(encoding="utf-8")
    rendered = template.format_map(SafeDict(context))
    return remove_ai_patterns(rendered)


def build_context(state: dict, document_type: str) -> dict:
    metadata = state.get("metadata", {})
    contact = metadata.get("contact", {})
    profile = state.get("profile", {})
    selected = top_experiences(state, limit=4)
    summary = render_summary(state, selected)

    context = {
        "name": metadata.get("name", ""),
        "title": metadata.get("target_position", ""),
        "target_company": metadata.get("target_company", ""),
        "target_position": metadata.get("target_position", ""),
        "contact_info": format_contact(contact),
        "profile_line": summary,
        "summary_section": summary,
        "motivation_section": build_motivation_intro(state),
        "contribution_section": build_contribution_section(state, selected),
        "closing_section": build_closing_section(state, selected),
        "selected_experience_blocks": "\n\n---\n\n".join(render_resume_experience(exp, persona_primary_type(state)) for exp in selected[:3]) or "경험 정보가 아직 충분하지 않습니다.",
        "experience_blocks": "\n\n---\n\n".join(render_coverletter_experience(exp, state) for exp in selected[:2]) or "경험 정보가 아직 충분하지 않습니다.",
        "career_history_blocks": "\n".join(
            f"- **{exp.get('company', '프로젝트')}** | {exp.get('role', '')} | {exp.get('period', '')} | {first_metric_phrase(exp.get('impact', ''))}".strip(" |")
            for exp in selected
        ) or "경력 요약 정보가 없습니다.",
        "skills_section": render_skills(profile, state.get("experiences", [])),
        "education_section": render_education(profile),
        "link_section": render_links(contact),
        "open_source_section": render_open_source(profile),
        "certification_section": render_certifications(profile),
        "working_style_section": "\n".join(
            [
                f"- 문제를 만나면: {state.get('working_style', {}).get('problem_reaction', '')}",
                f"- 자주 쓰는 루틴: {state.get('working_style', {}).get('routine_habits', '')}",
                f"- 스트레스 대응: {state.get('working_style', {}).get('stress_coping', '')}",
            ]
        ).strip(),
        "value_section": "\n".join(f"- {item}" for item in state.get("values", {}).get("top_three", []) if item) or "- 아직 입력된 핵심 가치가 없습니다.",
    }

    if document_type == "coverletter" and selected:
        intro_sections = coverletter_sections_by_narrative(selected[0], state)[:3]
        if intro_sections:
            context["intro_section"] = "\n\n".join(value for _, value in intro_sections if value)
        else:
            context["intro_section"] = "\n\n".join(
                filter(
                    None,
                    [
                        selected[0].get("motivation", ""),
                        selected[0].get("emotion", "") if tone_profile(state).get("emotion_display", 0.5) >= 0.6 else "",
                        selected[0].get("solution", ""),
                    ],
                )
            )

    return context


def write_document(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


def render_documents(state: dict) -> dict:
    normalized_state = normalize_state(state)
    update_target_analysis(normalized_state)

    errors, warnings = validate_render_state(normalized_state)
    if errors:
        raise ValueError(" / ".join(errors))
    for warning in warnings:
        print(f"⚠ {warning}")

    document_types = normalized_state.get("metadata", {}).get("document_types", [])
    if "both" in document_types:
        document_types = ["resume", "coverletter"]

    output_dir = build_career_output_dir(normalized_state["session_id"])

    generated: dict[str, str] = {}
    for document_type in document_types:
        template_path = choose_template_path(normalized_state, document_type)
        context = build_context(normalized_state, document_type)
        content = render_template(template_path, context)
        findings = check_ai_patterns(content)
        if findings:
            print(f"⚠ {document_type} 문서에서 수정 권장 표현이 감지되었습니다: {findings}")

        filename = (
            f"{slugify(normalized_state['metadata']['name'])}-"
            f"{slugify(normalized_state['metadata']['target_position'])}-"
            f"{document_type}.md"
        )
        path = output_dir / filename
        write_document(path, content)
        generated[document_type] = str(path)

    if generated.get("resume"):
        normalized_state["documents"]["resume_path"] = generated["resume"]
    if generated.get("coverletter"):
        normalized_state["documents"]["coverletter_path"] = generated["coverletter"]

    normalized_state["documents"]["sections"].update(
        {
            "summary": "completed",
            "experiences": "completed",
            "motivation": "completed",
            "closing": "completed",
        }
    )
    normalized_state["status"] = "review"
    normalized_state["progress"]["current_step"] = "review"
    save_session(normalized_state)
    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Render career documents from session state")
    parser.add_argument("--session-id", required=True, help="세션 ID")
    args = parser.parse_args()

    state = load_session(args.session_id)
    if not state:
        print(f"❌ 세션을 찾을 수 없습니다: {args.session_id}")
        return 1

    generated = render_documents(state)
    if not generated:
        print("❌ 생성할 문서 타입이 없습니다.")
        return 1

    print("✓ 문서 생성 완료")
    for doc_type, path in generated.items():
        print(f"- {doc_type}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
