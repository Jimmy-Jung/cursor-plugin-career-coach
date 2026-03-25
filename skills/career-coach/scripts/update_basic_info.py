#!/usr/bin/env python3
"""기본 정보 업데이트 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse

from contact_parser import parse_contact
from save_session import load_session, save_session, update_progress
from session_input_loader import load_yaml_input, resolve_session_input_path


def update_basic_info(
    session_id: str,
    input_path: str | None = None,
) -> None:
    """임시 입력 파일의 기본 정보를 세션에 반영합니다."""
    state = load_session(session_id)
    input_file = resolve_session_input_path(session_id, "basic_info.yaml", input_path)
    loaded = load_yaml_input(input_file)

    contact_raw = loaded["contact_raw"]
    target_position = loaded["target_position"]
    document_types = loaded["document_types"]
    career_level = loaded["career_level"]
    headline = loaded["headline"]

    state["metadata"]["contact"] = parse_contact(contact_raw)
    state["metadata"]["target_position"] = target_position
    state["metadata"]["document_types"] = document_types
    state["metadata"]["career_level"] = career_level
    state["metadata"]["headline"] = headline
    
    state = update_progress(state, "experiences")
    save_session(state)
    
    print(f"✓ Basic info updated for session: {session_id}")
    print(f"  Source: {input_file}")
    print(f"  Position: {target_position}")
    print(f"  Career Level: {career_level}")
    print(f"  Document Types: {', '.join(document_types)}")
    print(f"  Contact: {state['metadata']['contact']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="세션 기본 정보 반영")
    parser.add_argument("session_id", help="세션 ID")
    parser.add_argument("--input", help="기본 정보 YAML 파일 경로")
    args = parser.parse_args()

    update_basic_info(args.session_id, args.input)
