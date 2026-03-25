#!/usr/bin/env python3
"""PDF에서 추출한 경험들을 세션에 일괄 추가하는 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse
import sys

from save_session import load_session, save_session
from session_input_loader import load_yaml_input, resolve_session_input_path


def add_all_experiences(session_id: str, input_path: str | None = None) -> None:
    """임시 입력 파일의 경험 데이터를 세션에 일괄 추가합니다."""
    state = load_session(session_id)
    input_file = resolve_session_input_path(session_id, "experiences.yaml", input_path)
    loaded = load_yaml_input(input_file)
    experiences = loaded["experiences"] if isinstance(loaded, dict) else loaded
    if not isinstance(experiences, list):
        raise ValueError(f"경험 데이터는 배열이어야 합니다: {input_file}")

    state["experiences"] = experiences
    save_session(state)
    
    print(f"✓ All experiences added: {len(experiences)} experiences")
    print(f"  Source: {input_file}")
    for i, exp in enumerate(experiences, 1):
        print(f"  {i}. {exp['project']} ({exp['period']})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="세션 경험 데이터 일괄 반영")
    parser.add_argument("session_id", help="세션 ID")
    parser.add_argument("--input", help="경험 YAML 파일 경로")
    args = parser.parse_args()

    add_all_experiences(args.session_id, args.input)
