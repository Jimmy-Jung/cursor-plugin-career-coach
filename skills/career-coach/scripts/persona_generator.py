#!/usr/bin/env python3
"""캐릭터 페르소나 생성기.

Author: JunyoungJung
Date: 2026-03-24
"""

from collections import Counter
from typing import Dict, List, Any

from schema_utils import normalize_experience


STYLE_RULE_PRESETS = {
    "problem_solver": {
        "resume_focus": "원인 추적, 판단 근거, 결과",
        "coverletter_focus": "막막함 -> 추적 -> 해결 -> 습관 변화",
        "sentence_rhythm": "중간 길이, 단계적 전개",
        "allowed_emotion": "절제된 답답함, 몰입, 만족",
        "narrative_order": ["문제", "가설", "검증", "성과"],
        "avoid": ["추상 역량 나열", "근거 없는 자신감"],
    },
    "explorer": {
        "resume_focus": "빠른 실험, 학습 속도, 비교 검증",
        "coverletter_focus": "호기심 -> 시도 -> 시행착오 -> 발견",
        "sentence_rhythm": "짧고 빠른 리듬, 실험 중심",
        "allowed_emotion": "호기심, 흥분, 발견의 만족",
        "narrative_order": ["호기심", "실험", "실패/수정", "발견"],
        "avoid": ["무계획한 도전 미화", "성찰 없는 시도 나열"],
    },
    "craftsperson": {
        "resume_focus": "구조 개선, 품질 기준, 완성도",
        "coverletter_focus": "불만족 -> 개선 -> 정리 -> 기준 확립",
        "sentence_rhythm": "정돈된 중문, 구조 강조",
        "allowed_emotion": "절제된 집요함, 완성의 만족",
        "narrative_order": ["문제 인식", "개선 기준", "정리", "지속 가능성"],
        "avoid": ["완벽주의 미화", "결과 없는 디테일 자랑"],
    },
    "connector": {
        "resume_focus": "협업 구조, 문서화, 팀 생산성",
        "coverletter_focus": "간극 인식 -> 조율 -> 공유 -> 시너지",
        "sentence_rhythm": "맥락이 살아 있는 관계 중심 서술",
        "allowed_emotion": "책임감, 답답함, 안도감",
        "narrative_order": ["간극", "조율", "공유", "변화"],
        "avoid": ["모호한 팀워크 상투어", "본인 기여 없는 협업 미화"],
    },
    "pioneer": {
        "resume_focus": "제안, 도입, 기준 수립, 변화 리드",
        "coverletter_focus": "한계 인식 -> 제안 -> 저항 -> 증명",
        "sentence_rhythm": "선명한 문제 제기와 증명 중심",
        "allowed_emotion": "답답함, 확신, 설득의 긴장감",
        "narrative_order": ["한계", "제안", "설득", "증명"],
        "avoid": ["근거 없는 혁신 서사", "팀 맥락 없는 리더십 과장"],
    },
}


def analyze_repeated_patterns(experiences: List[Dict]) -> Dict[str, Any]:
    """경험에서 반복되는 패턴을 분석합니다.
    
    Args:
        experiences: 경험 데이터 리스트
    
    Returns:
        반복 패턴 분석 결과
    """
    # 동사 추출 및 카운트
    verbs = []
    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        text = " ".join([
            exp.get("motivation", ""),
            exp.get("solution", ""),
            exp.get("quirks", "")
        ])
        
        # 주요 동사 패턴 감지
        action_verbs = [
            "파고들", "추적", "분석", "테스트",  # 문제 해결사
            "시도", "실험", "해봤", "도전",  # 탐험가
            "리팩토링", "정리", "다듬", "개선",  # 장인
            "공유", "협업", "소통", "전달",  # 연결자
            "제안", "도입", "변경", "개척"  # 선구자
        ]
        
        for verb in action_verbs:
            if verb in text:
                verbs.append(verb)
    
    verb_counts = Counter(verbs)
    
    # 에너지를 얻는 순간 분석
    energy_sources = []
    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        growth = exp.get("growth", "")
        impact = exp.get("impact", "")
        
        if "배웠" in growth or "이해" in growth:
            energy_sources.append("learning")
        if "해결" in impact or "개선" in impact:
            energy_sources.append("solving")
        if "팀" in growth or "협업" in growth:
            energy_sources.append("collaboration")
        if "새로" in exp.get("motivation", "") or "처음" in exp.get("motivation", ""):
            energy_sources.append("exploration")
        if "구조" in impact or "시스템" in impact:
            energy_sources.append("crafting")
    
    energy_counts = Counter(energy_sources)
    
    return {
        "verb_patterns": verb_counts.most_common(5),
        "energy_sources": energy_counts.most_common(3)
    }


def detect_archetype(experiences: List[Dict], values: Dict, working_style: Dict) -> Dict[str, Any]:
    """원형(Archetype)을 감지합니다.
    
    Args:
        experiences: 경험 데이터
        values: 가치관 데이터
        working_style: 일하는 방식 데이터
    
    Returns:
        원형 정보 (이름, 강도, 혼합형)
    """
    patterns = analyze_repeated_patterns(experiences)
    
    # 원형별 점수 계산
    scores = {
        "problem_solver": 0,
        "explorer": 0,
        "craftsperson": 0,
        "connector": 0,
        "pioneer": 0
    }
    
    # 동사 패턴 기반 점수
    verb_keywords = {
        "problem_solver": ["파고들", "추적", "분석", "테스트", "디버깅"],
        "explorer": ["시도", "실험", "해봤", "도전", "시행착오"],
        "craftsperson": ["리팩토링", "정리", "다듬", "개선", "구조"],
        "connector": ["공유", "협업", "소통", "전달", "문서화"],
        "pioneer": ["제안", "도입", "변경", "개척", "혁신"]
    }
    
    for archetype, keywords in verb_keywords.items():
        for verb, count in patterns["verb_patterns"]:
            if any(kw in verb for kw in keywords):
                scores[archetype] += count * 2
    
    # 에너지 소스 기반 점수
    energy_mapping = {
        "solving": "problem_solver",
        "exploration": "explorer",
        "crafting": "craftsperson",
        "collaboration": "connector",
        "learning": "explorer"
    }
    
    for source, count in patterns["energy_sources"]:
        if source in energy_mapping:
            scores[energy_mapping[source]] += count * 3
    
    # 가치관 기반 점수
    values_text = " ".join(values.get("top_three", []))
    
    if "사용자" in values_text or "경험" in values_text:
        scores["problem_solver"] += 2
        scores["craftsperson"] += 1
    if "협업" in values_text or "소통" in values_text:
        scores["connector"] += 3
    if "품질" in values_text or "구조" in values_text:
        scores["craftsperson"] += 3
    if "도전" in values_text or "성장" in values_text:
        scores["explorer"] += 2
    if "변화" in values_text or "개선" in values_text:
        scores["pioneer"] += 2
    
    # 일하는 방식 기반 점수
    problem_reaction = working_style.get("problem_reaction", "")
    
    if "분석" in problem_reaction or "원인" in problem_reaction:
        scores["problem_solver"] += 2
    if "시도" in problem_reaction or "실험" in problem_reaction:
        scores["explorer"] += 2
    if "정리" in problem_reaction or "구조" in problem_reaction:
        scores["craftsperson"] += 2
    if "논의" in problem_reaction or "공유" in problem_reaction:
        scores["connector"] += 2
    if "제안" in problem_reaction or "개선" in problem_reaction:
        scores["pioneer"] += 2
    
    # 상위 2개 원형 선택 (혼합형)
    total_score = sum(scores.values())
    if total_score == 0:
        total_score = 1  # Division by zero 방지
    
    sorted_archetypes = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    primary = sorted_archetypes[0]
    secondary = sorted_archetypes[1] if len(sorted_archetypes) > 1 else ("none", 0)
    
    primary_pct = (primary[1] / total_score) * 100
    secondary_pct = (secondary[1] / total_score) * 100
    
    # 원형 이름 매핑
    archetype_names = {
        "problem_solver": "문제 해결사",
        "explorer": "탐험가",
        "craftsperson": "장인",
        "connector": "연결자",
        "pioneer": "선구자"
    }
    
    # 동적 이름 생성
    primary_name = archetype_names[primary[0]]
    
    # 특성 기반 수식어 추가
    if primary[0] == "problem_solver":
        if any(keyword in problem_reaction for keyword in ("끈질", "끝까지", "재현", "추적")):
            primary_name = f"끈질긴 {primary_name}"
        elif "분석" in problem_reaction:
            primary_name = f"분석적 {primary_name}"
    elif primary[0] == "explorer":
        if "호기심" in values_text:
            primary_name = f"호기심 많은 {primary_name}"
        elif "빠르" in working_style.get("routine_habits", ""):
            primary_name = f"빠른 프로토타이퍼"
    elif primary[0] == "craftsperson":
        if "완벽" in values_text or "품질" in values_text:
            primary_name = "완벽주의 빌더"
        elif "구조" in values_text:
            primary_name = "구조의 건축가"
    elif primary[0] == "connector":
        if "번역" in values.get("team_role_preference", ""):
            primary_name = "컨텍스트 번역가"
        else:
            primary_name = "팀의 연결고리"
    elif primary[0] == "pioneer":
        if "프로세스" in values_text:
            primary_name = "프로세스 혁신가"
        elif "문화" in values_text:
            primary_name = "문화 변화 리더"
    
    return {
        "archetype_name": primary_name,
        "primary": {
            "type": primary[0],
            "name": archetype_names[primary[0]],
            "percentage": round(primary_pct, 1)
        },
        "secondary": {
            "type": secondary[0],
            "name": archetype_names.get(secondary[0], ""),
            "percentage": round(secondary_pct, 1)
        } if secondary[0] != "none" else None,
        "is_hybrid": secondary_pct > 25
    }


def build_evidence_snippets(experiences: List[Dict], archetype: Dict[str, Any]) -> List[str]:
    """대표 원형을 뒷받침하는 근거 문장을 만듭니다."""
    primary_type = archetype.get("primary", {}).get("type", "")
    secondary = archetype.get("secondary") or {}
    secondary_type = secondary.get("type", "")
    snippets: list[str] = []

    field_priority = {
        "problem_solver": ["solution", "challenge", "impact"],
        "explorer": ["motivation", "growth", "solution"],
        "craftsperson": ["quirks", "solution", "growth"],
        "connector": ["relationships", "solution", "impact"],
        "pioneer": ["motivation", "solution", "impact"],
    }

    priorities = field_priority.get(primary_type, ["solution", "impact", "growth"])
    if secondary_type in field_priority:
        priorities = priorities + [field for field in field_priority[secondary_type] if field not in priorities]

    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        project = exp.get("project", "대표 경험")
        for field in priorities:
            value = exp.get(field, "")
            if not value:
                continue
            snippet = f"{project}: {value[:90].strip()}"
            if snippet not in snippets:
                snippets.append(snippet)
                break
        if len(snippets) >= 3:
            break

    return snippets


def build_style_rules(archetype: Dict[str, Any]) -> Dict[str, Any]:
    """원형에 맞는 문서 스타일 규칙을 생성합니다."""
    primary_type = archetype.get("primary", {}).get("type", "")
    secondary = archetype.get("secondary") or {}
    secondary_type = secondary.get("type", "")
    base = dict(
        STYLE_RULE_PRESETS.get(
            primary_type,
            {
                "resume_focus": "성과와 문제 해결의 연결",
                "coverletter_focus": "상황 -> 실행 -> 결과 -> 배움",
                "sentence_rhythm": "중간 길이",
                "allowed_emotion": "절제된 감정",
                "narrative_order": ["상황", "문제", "실행", "성과"],
                "avoid": ["추상 요약"],
            },
        )
    )

    if secondary_type in STYLE_RULE_PRESETS:
        secondary = STYLE_RULE_PRESETS[secondary_type]
        base["resume_focus"] = f"{base['resume_focus']} + {secondary['resume_focus']}"
        base["coverletter_focus"] = f"{base['coverletter_focus']} + {secondary['coverletter_focus']}"
        base["avoid"] = list(dict.fromkeys(base["avoid"] + secondary["avoid"]))

    return base


def extract_voice_profile(experiences: List[Dict]) -> Dict[str, List[str]]:
    """목소리 프로필을 추출합니다.
    
    Args:
        experiences: 경험 데이터
    
    Returns:
        문장 패턴, 은유, 피할 표현
    """
    sentence_patterns = []
    metaphors = []
    
    # 인터뷰 답변에서 실제 사용한 표현 추출
    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        text_fields = [
            exp.get("motivation", ""),
            exp.get("challenge", ""),
            exp.get("emotion", ""),
            exp.get("solution", ""),
            exp.get("growth", "")
        ]
        
        full_text = " ".join(text_fields)
        
        # 문장 패턴 감지
        if "것 같" in full_text:
            sentence_patterns.append("~인 것 같아요")
        if "사실" in full_text:
            sentence_patterns.append("사실 ~였어요")
        if "라고 생각" in full_text:
            sentence_patterns.append("~라고 생각했습니다")
        if "하면서" in full_text:
            sentence_patterns.append("~하면서 ~했습니다")
        
        # 은유 표현 감지
        metaphor_keywords = {
            "퍼즐": "퍼즐 맞추기",
            "레고": "레고 쌓기",
            "탐험": "미지의 땅 탐험",
            "실험": "실험실",
            "조각": "조각 깎기",
            "건축": "건축 설계",
            "다리": "다리 놓기",
            "길": "길 닦기"
        }
        
        for keyword, metaphor in metaphor_keywords.items():
            if keyword in full_text and metaphor not in metaphors:
                metaphors.append(metaphor)
    
    # 피할 표현 (AI 특유 표현)
    avoids = [
        "~역량을 보유",
        "~을 수행했습니다",
        "~을 달성했습니다",
        "다양한 경험",
        "폭넓은 이해"
    ]
    
    return {
        "sentence_patterns": list(set(sentence_patterns))[:5],
        "metaphors": metaphors[:5],
        "avoids": avoids
    }


def extract_core_traits(experiences: List[Dict], values: Dict) -> List[Dict[str, str]]:
    """핵심 특성을 추출합니다.
    
    Args:
        experiences: 경험 데이터
        values: 가치관 데이터
    
    Returns:
        특성, 증거, 표현 방식
    """
    traits = []
    
    # 완벽주의 감지
    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        quirks = exp.get("quirks", "")
        solution = exp.get("solution", "")
        
        if "계속" in quirks or "반복" in quirks or "여러 번" in solution:
            traits.append({
                "trait": "완벽주의",
                "evidence": f"{exp['project']}에서 반복적으로 개선",
                "expression": quirks[:50] if quirks else solution[:50]
            })
            break
    
    # 사용자 중심 감지
    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        motivation = exp.get("motivation", "")
        
        if "사용자" in motivation or "불편" in motivation:
            traits.append({
                "trait": "사용자 중심",
                "evidence": f"{exp['project']}에서 사용자 불편 개선",
                "expression": motivation[:50]
            })
            break
    
    # 협업 중시 감지
    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        relationships = exp.get("relationships", "")
        
        if relationships and len(relationships) > 20:
            traits.append({
                "trait": "협업 중시",
                "evidence": f"{exp['project']}에서 적극적 협업",
                "expression": relationships[:50]
            })
            break
    
    return traits[:3]  # 최대 3개


def determine_emotional_arc(experiences: List[Dict]) -> str:
    """전형적 감정 여정을 결정합니다.
    
    Args:
        experiences: 경험 데이터
    
    Returns:
        감정 여정 문자열
    """
    # 감정 키워드 추출
    emotions_start = []
    emotions_middle = []
    emotions_end = []
    
    for raw_exp in experiences:
        exp = normalize_experience(raw_exp)
        challenge = exp.get("challenge", "")
        emotion = exp.get("emotion", "")
        growth = exp.get("growth", "")
        
        # 시작 감정
        if "막막" in challenge or "어려" in challenge:
            emotions_start.append("혼란")
        if "호기심" in emotion or "궁금" in emotion:
            emotions_start.append("호기심")
        
        # 중간 감정
        if "몰입" in emotion or "집중" in emotion:
            emotions_middle.append("몰입")
        if "답답" in emotion or "좌절" in emotion:
            emotions_middle.append("좌절")
        
        # 끝 감정
        if "배웠" in growth or "이해" in growth:
            emotions_end.append("반성")
        if "뿌듯" in emotion or "만족" in emotion:
            emotions_end.append("만족")
        if "돌파" in growth or "해결" in growth:
            emotions_end.append("돌파")
    
    # 가장 빈번한 감정 선택
    start = Counter(emotions_start).most_common(1)[0][0] if emotions_start else "혼란"
    middle = Counter(emotions_middle).most_common(1)[0][0] if emotions_middle else "몰입"
    end = Counter(emotions_end).most_common(1)[0][0] if emotions_end else "돌파"
    
    return f"{start} → {middle} → {end}"


def generate_persona(experiences: List[Dict], values: Dict, working_style: Dict) -> Dict[str, Any]:
    """캐릭터 페르소나를 생성합니다.
    
    Args:
        experiences: 경험 데이터
        values: 가치관 데이터
        working_style: 일하는 방식 데이터
    
    Returns:
        완전한 페르소나 객체
    """
    archetype = detect_archetype(experiences, values, working_style)
    voice = extract_voice_profile(experiences)
    traits = extract_core_traits(experiences, values)
    emotional_arc = determine_emotional_arc(experiences)
    evidence_snippets = build_evidence_snippets(experiences, archetype)
    style_rules = build_style_rules(archetype)
    
    return {
        "archetype_name": archetype["archetype_name"],
        "primary": archetype.get("primary", {}),
        "secondary": archetype.get("secondary") or {
            "type": "",
            "name": "",
            "percentage": 0.0,
        },
        "is_hybrid": archetype.get("is_hybrid", False),
        "core_traits": traits,
        "evidence_snippets": evidence_snippets,
        "working_style": {
            "approach": working_style.get("problem_reaction", "")[:100],
            "routine": working_style.get("routine_habits", "")[:100],
            "stress_response": working_style.get("stress_coping", "")[:100]
        },
        "voice": voice,
        "values": {
            "primary": values.get("top_three", [""])[0] if values.get("top_three") else "",
            "secondary": values.get("top_three", [])[1:3] if len(values.get("top_three", [])) > 1 else []
        },
        "emotional_arc": emotional_arc,
        "style_rules": style_rules,
        "approved": False,
    }


if __name__ == "__main__":
    # 테스트 데이터
    test_experiences = [
        {
            "project": "실시간 협업 편집기",
            "motivation": "사용자가 타이핑하다 멈칫하는 걸 보고 고쳐야겠다고 생각했다",
            "challenge": "React DevTools로 3일을 보냈지만 원인을 찾기 어려웠다",
            "emotion": "처음엔 답답했지만, 작은 단서를 찾을 때마다 희망이 생겼다",
            "solution": "useMemo와 React.memo를 조합해서 해결했다. 코드 리뷰를 세 번 받았다",
            "relationships": "시니어 개발자가 멘토가 되어주었다",
            "growth": "성능 문제를 사용자 경험 개선 기회로 보게 되었다",
            "quirks": "프로파일러를 계속 확인하는 버릇이 생겼다"
        }
    ]
    
    test_values = {
        "top_three": ["사용자 경험", "팀 투명성", "기술 부채 관리"],
        "good_work_definition": "사용자가 불편함을 느끼지 않는 코드",
        "team_role_preference": "문제를 파고드는 역할",
        "proudest_moment": "사용자 피드백에서 '안 버벅거려요'를 봤을 때",
        "regret_and_learning": "테스트 코드를 충분히 작성하지 않아 리팩토링이 무서웠다"
    }
    
    test_working_style = {
        "problem_reaction": "일단 재현부터. 문제를 눈으로 확인하지 않으면 불안하다",
        "routine_habits": "새벽 5시에 일어나서 2시간 코딩",
        "stress_coping": "DevTools 열고 프로파일링하면서 마음을 진정시킨다",
        "decision_factors": "사용자 영향도를 가장 먼저 생각한다",
        "peer_description": "디테일에 집착하는 사람"
    }
    
    persona = generate_persona(test_experiences, test_values, test_working_style)
    
    print("Generated Persona:")
    print(f"Archetype: {persona['archetype_name']}")
    print(f"Core Traits: {[t['trait'] for t in persona['core_traits']]}")
    print(f"Voice Patterns: {persona['voice']['sentence_patterns']}")
    print(f"Emotional Arc: {persona['emotional_arc']}")
