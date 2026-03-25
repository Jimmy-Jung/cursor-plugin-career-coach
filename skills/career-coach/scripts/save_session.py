#!/usr/bin/env python3
"""세션 저장/로드 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

import sys
from datetime import datetime, timezone
from typing import Optional

try:
    import yaml
except ImportError:
    print("Error: pyyaml is required. Install with: pip install pyyaml")
    sys.exit(1)


from storage_paths import get_state_dir, ensure_career_session_dir


SESSION_DIR = get_state_dir()


def utc_now_iso() -> str:
    """UTC 기준 ISO 8601 문자열을 반환합니다."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def build_initial_state(session_id: str, name: str, target_company: str) -> dict:
    """스킬 전체가 공유하는 초기 상태를 생성합니다."""
    now = utc_now_iso()

    return {
        "session_id": session_id,
        "status": "draft",
        "created_at": now,
        "last_updated": now,
        "metadata": {
            "name": name,
            "headline": "",
            "contact": {
                "email": "",
                "phone": "",
                "github": "",
                "linkedin": "",
                "portfolio": "",
                "blog": "",
            },
            "target_company": target_company,
            "target_position": "",
            "document_types": [],
            "career_level": "",
        },
        "progress": {
            "completed_steps": [],
            "current_step": "meta",
            "pending_questions": [],
            "roadmap_shown": False,
        },
        "persona": {
            "archetype_name": "",
            "primary": {
                "type": "",
                "name": "",
                "percentage": 0.0,
            },
            "secondary": {
                "type": "",
                "name": "",
                "percentage": 0.0,
            },
            "is_hybrid": False,
            "core_traits": [],
            "evidence_snippets": [],
            "working_style": {
                "approach": "",
                "routine": "",
                "stress_response": "",
            },
            "voice": {
                "sentence_patterns": [],
                "metaphors": [],
                "avoids": [],
            },
            "values": {
                "primary": "",
                "secondary": [],
            },
            "emotional_arc": "",
            "style_rules": {
                "resume_focus": "",
                "coverletter_focus": "",
                "sentence_rhythm": "",
                "allowed_emotion": "",
                "narrative_order": [],
                "avoid": [],
            },
            "approved": False,
        },
        "experiences": [],
        "values": {
            "top_three": [],
            "good_work_definition": "",
            "team_role_preference": "",
            "proudest_moment": "",
            "regret_and_learning": "",
        },
        "working_style": {
            "problem_reaction": "",
            "routine_habits": "",
            "stress_coping": "",
            "decision_factors": "",
            "peer_description": "",
        },
        "motivation_profile": {
            "why_company": "",
            "why_position": "",
            "matching_points": [],
            "desired_problems": "",
        },
        "profile": {
            "education": [],
            "skills": {
                "languages": [],
                "frameworks": [],
                "tools": [],
            },
            "certifications": [],
            "open_source": [],
        },
        "target_analysis": {
            "company_type": "",
            "company_culture": "",
            "jd_content": "",
            "jd_keywords": [],
            "desired_tone": "",
            "tone_adjustments": {
                "formality": 0.5,
                "emotion_display": 0.5,
                "structure": "story-driven",
                "sentence_length": "varied",
            },
        },
        "documents": {
            "resume_path": "",
            "coverletter_path": "",
            "sections": {
                "summary": "not_started",
                "experiences": "not_started",
                "motivation": "not_started",
                "closing": "not_started",
            },
        },
    }


def save_session(state: dict) -> None:
    """세션 상태를 YAML 파일로 저장합니다.
    
    Args:
        state: 저장할 세션 상태 딕셔너리
    """
    # 마지막 업데이트 시간 갱신
    state["last_updated"] = utc_now_iso()
    
    # 세션 디렉터리 생성
    ensure_career_session_dir()
    
    # 파일 경로
    session_file = SESSION_DIR / f"{state['session_id']}.yaml"
    
    # YAML 저장
    with open(session_file, "w", encoding="utf-8") as f:
        yaml.dump(
            state,
            f,
            allow_unicode=True,
            sort_keys=False,
            default_flow_style=False,
            indent=2
        )
    
    print(f"✓ Session saved: {session_file}")


def load_session(session_id: str) -> Optional[dict]:
    """세션 상태를 로드합니다.
    
    Args:
        session_id: 로드할 세션 ID
    
    Returns:
        세션 상태 딕셔너리 또는 None (파일이 없는 경우)
    """
    session_file = SESSION_DIR / f"{session_id}.yaml"
    
    if not session_file.exists():
        print(f"❌ Session not found: {session_id}")
        return None
    
    with open(session_file, "r", encoding="utf-8") as f:
        state = yaml.safe_load(f)
    
    print(f"✓ Session loaded: {session_id}")
    return state


def create_session(session_id: str, name: str, target_company: str) -> dict:
    """초기 상태를 생성하고 즉시 저장합니다."""
    state = build_initial_state(session_id, name, target_company)
    save_session(state)
    return state


def list_sessions() -> list[dict]:
    """모든 세션 목록을 조회합니다.
    
    Returns:
        세션 요약 정보 리스트 (최근 순)
    """
    if not SESSION_DIR.exists():
        return []
    
    sessions = []
    
    for session_file in SESSION_DIR.glob("*.yaml"):
        try:
            with open(session_file, "r", encoding="utf-8") as f:
                state = yaml.safe_load(f)
                sessions.append({
                    "session_id": state["session_id"],
                    "name": state["metadata"]["name"],
                    "target_company": state["metadata"]["target_company"],
                    "status": state["status"],
                    "last_updated": state["last_updated"],
                    "current_step": state["progress"]["current_step"]
                })
        except Exception as e:
            print(f"Warning: Failed to load {session_file.name}: {e}")
            continue
    
    # 마지막 업데이트 시간 기준 역순 정렬
    sessions.sort(key=lambda x: x["last_updated"], reverse=True)
    
    return sessions


def update_progress(state: dict, step: str) -> dict:
    """진행 상태를 업데이트합니다.
    
    Args:
        state: 세션 상태 딕셔너리
        step: 다음 단계명
    
    Returns:
        업데이트된 세션 상태
    """
    current = state["progress"]["current_step"]
    
    # 현재 단계를 완료 목록에 추가
    if current and current not in state["progress"]["completed_steps"]:
        state["progress"]["completed_steps"].append(current)
    
    # 다음 단계로 이동
    state["progress"]["current_step"] = step
    
    return state


def delete_session(session_id: str) -> bool:
    """세션을 삭제합니다.
    
    Args:
        session_id: 삭제할 세션 ID
    
    Returns:
        성공 여부
    """
    session_file = SESSION_DIR / f"{session_id}.yaml"
    
    if not session_file.exists():
        print(f"❌ Session not found: {session_id}")
        return False
    
    session_file.unlink()
    print(f"✓ Session deleted: {session_id}")
    return True


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Manage career coach sessions")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # list 명령
    subparsers.add_parser("list", help="List all sessions")
    
    # load 명령
    load_parser = subparsers.add_parser("load", help="Load a session")
    load_parser.add_argument("session_id", help="Session ID to load")
    
    # delete 명령
    delete_parser = subparsers.add_parser("delete", help="Delete a session")
    delete_parser.add_argument("session_id", help="Session ID to delete")
    
    args = parser.parse_args()
    
    if args.command == "list":
        sessions = list_sessions()
        if not sessions:
            print("No sessions found.")
        else:
            print(f"\nFound {len(sessions)} session(s):\n")
            for i, sess in enumerate(sessions, 1):
                print(f"{i}. [{sess['status']}] {sess['name']} → {sess['target_company']}")
                print(f"   ID: {sess['session_id']}")
                print(f"   Step: {sess['current_step']}")
                print(f"   Updated: {sess['last_updated']}")
                print()
    
    elif args.command == "load":
        state = load_session(args.session_id)
        if state:
            print(f"\nSession: {state['session_id']}")
            print(f"Name: {state['metadata']['name']}")
            print(f"Company: {state['metadata']['target_company']}")
            print(f"Status: {state['status']}")
            print(f"Current Step: {state['progress']['current_step']}")
            print(f"Completed Steps: {', '.join(state['progress']['completed_steps'])}")
    
    elif args.command == "delete":
        delete_session(args.session_id)
    
    else:
        parser.print_help()
