#!/usr/bin/env python3
"""기존 career-coach 세션을 최신 스키마로 마이그레이션합니다.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse

from anti_pattern_checker import remove_ai_patterns
from save_session import load_session, save_session
from schema_utils import normalize_state
from storage_paths import get_state_dir


TEXT_PATHS = [
    ("metadata", "headline"),
    ("motivation_profile", "why_company"),
    ("motivation_profile", "why_position"),
    ("motivation_profile", "desired_problems"),
    ("values", "good_work_definition"),
    ("values", "team_role_preference"),
    ("values", "proudest_moment"),
    ("values", "regret_and_learning"),
    ("working_style", "problem_reaction"),
    ("working_style", "routine_habits"),
    ("working_style", "stress_coping"),
    ("working_style", "decision_factors"),
    ("working_style", "peer_description"),
]


def clean_nested_text(state: dict) -> None:
    """지정한 텍스트 필드에 문체 정리를 적용합니다."""
    for first, second in TEXT_PATHS:
        value = state.get(first, {}).get(second, "")
        if value:
            state[first][second] = remove_ai_patterns(value)

    for key in ("top_three",):
        values = state.get("values", {}).get(key, [])
        if values:
            state["values"][key] = [remove_ai_patterns(str(item)) for item in values]

    matching_points = state.get("motivation_profile", {}).get("matching_points", [])
    if matching_points:
        state["motivation_profile"]["matching_points"] = [remove_ai_patterns(str(item)) for item in matching_points]


def migrate_session(session_id: str) -> None:
    state = load_session(session_id)
    if not state:
        raise ValueError(f"세션을 찾을 수 없습니다: {session_id}")

    migrated = normalize_state(state)
    clean_nested_text(migrated)
    save_session(migrated)
    print(f"✓ migrated: {session_id}")


def main() -> int:
    parser = argparse.ArgumentParser(description="career-coach session migration")
    parser.add_argument("--session-id", help="특정 세션 ID")
    parser.add_argument("--all", action="store_true", help="모든 세션 마이그레이션")
    args = parser.parse_args()

    if not args.session_id and not args.all:
        parser.error("--session-id 또는 --all 중 하나는 필요합니다.")

    if args.session_id:
        migrate_session(args.session_id)

    if args.all:
        session_dir = get_state_dir()
        for path in sorted(session_dir.glob("*.yaml")):
            migrate_session(path.stem)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
