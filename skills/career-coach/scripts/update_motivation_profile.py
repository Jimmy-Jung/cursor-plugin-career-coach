#!/usr/bin/env python3
"""지원 동기와 프로필 업데이트 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse

from save_session import load_session, save_session, update_progress
from session_input_loader import load_yaml_input, resolve_session_input_path


def update_motivation_and_profile(session_id: str, input_path: str | None = None) -> None:
    """임시 입력 파일의 지원 동기/프로필 데이터를 세션에 반영합니다."""
    state = load_session(session_id)
    input_file = resolve_session_input_path(session_id, "motivation_profile.yaml", input_path)
    loaded = load_yaml_input(input_file)

    motivation_profile = loaded.get("motivation_profile")
    profile = loaded.get("profile")
    if not isinstance(motivation_profile, dict) or not isinstance(profile, dict):
        raise ValueError(f"motivation_profile/profile 구조가 필요합니다: {input_file}")

    state["motivation_profile"].update(motivation_profile)
    state["profile"].update(profile)
    
    state = update_progress(state, "persona")
    save_session(state)
    
    print(f"✓ Motivation and profile updated for session: {session_id}")
    print(f"  Source: {input_file}")
    print(f"  Company motivation: {state['motivation_profile']['why_company'][:50]}...")
    print(f"  Open source projects: {len(state['profile']['open_source'])} projects")
    print(f"  Current step: {state['progress']['current_step']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="세션 지원 동기/프로필 반영")
    parser.add_argument("session_id", help="세션 ID")
    parser.add_argument("--input", help="지원 동기/프로필 YAML 파일 경로")
    args = parser.parse_args()

    update_motivation_and_profile(args.session_id, args.input)
