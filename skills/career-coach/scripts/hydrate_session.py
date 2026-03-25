#!/usr/bin/env python3
"""세션 입력 데이터를 상태와 문서로 일괄 반영합니다.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse

from bulk_add_experiences import add_all_experiences
from document_renderer import render_documents
from migrate_sessions import migrate_session
from run_persona_generation import run_persona_generation
from save_session import load_session
from update_basic_info import update_basic_info
from update_motivation_profile import update_motivation_and_profile
from update_values_working_style import update_values_and_working_style


def hydrate_session(session_id: str, skip_migrate: bool = False) -> dict[str, str]:
    """세션 입력 파일을 기준으로 상태와 문서를 일괄 갱신합니다."""
    if not skip_migrate:
        migrate_session(session_id)

    update_basic_info(session_id)
    add_all_experiences(session_id)
    update_values_and_working_style(session_id)
    update_motivation_and_profile(session_id)
    run_persona_generation(session_id)

    state = load_session(session_id)
    if not state:
        raise ValueError(f"세션을 찾을 수 없습니다: {session_id}")

    generated = render_documents(state)
    return generated


def main() -> int:
    parser = argparse.ArgumentParser(description="Hydrate career-coach session from tmp input data")
    parser.add_argument("session_id", help="세션 ID")
    parser.add_argument("--skip-migrate", action="store_true", help="마이그레이션 단계 생략")
    args = parser.parse_args()

    generated = hydrate_session(args.session_id, skip_migrate=args.skip_migrate)
    print(f"✓ Session hydrated: {args.session_id}")
    for document_type, path in generated.items():
        print(f"- {document_type}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
