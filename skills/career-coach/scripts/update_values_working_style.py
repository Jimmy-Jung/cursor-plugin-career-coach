#!/usr/bin/env python3
"""가치관과 일하는 방식 업데이트 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse

from save_session import load_session, save_session, update_progress
from session_input_loader import load_yaml_input, resolve_session_input_path


def update_values_and_working_style(session_id: str, input_path: str | None = None) -> None:
    """임시 입력 파일의 가치관/일하는 방식 데이터를 세션에 반영합니다."""
    state = load_session(session_id)
    input_file = resolve_session_input_path(session_id, "values_working_style.yaml", input_path)
    loaded = load_yaml_input(input_file)

    values = loaded.get("values")
    working_style = loaded.get("working_style")
    if not isinstance(values, dict) or not isinstance(working_style, dict):
        raise ValueError(f"values/working_style 구조가 필요합니다: {input_file}")

    state["values"].update(values)
    state["working_style"].update(working_style)
    
    state = update_progress(state, "motivation")
    save_session(state)
    
    print(f"✓ Values and working style updated for session: {session_id}")
    print(f"  Source: {input_file}")
    print(f"  Top values: {len(state['values']['top_three'])} values")
    print(f"  Current step: {state['progress']['current_step']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="세션 가치관/일하는 방식 반영")
    parser.add_argument("session_id", help="세션 ID")
    parser.add_argument("--input", help="가치관/일하는 방식 YAML 파일 경로")
    args = parser.parse_args()

    update_values_and_working_style(args.session_id, args.input)
