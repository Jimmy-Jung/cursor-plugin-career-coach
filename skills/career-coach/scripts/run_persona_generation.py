#!/usr/bin/env python3
"""페르소나 생성 실행 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import sys

from save_session import load_session, save_session
from persona_generator import generate_persona


def run_persona_generation(session_id: str) -> None:
    """페르소나 생성을 실행합니다."""
    state = load_session(session_id)
    
    # 페르소나 생성
    persona = generate_persona(
        state["experiences"],
        state["values"],
        state["working_style"]
    )
    
    state["persona"] = persona
    save_session(state)
    
    print(f"✓ Persona generated for session: {session_id}")
    print(f"  Archetype: {persona['archetype_name']}")
    print(f"  Core Traits: {[t['trait'] for t in persona['core_traits']]}")
    print(f"  Emotional Arc: {persona['emotional_arc']}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_persona_generation.py <session_id>")
        sys.exit(1)
    
    run_persona_generation(sys.argv[1])
