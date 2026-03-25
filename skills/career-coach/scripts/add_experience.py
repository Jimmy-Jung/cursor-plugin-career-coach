#!/usr/bin/env python3
"""경험 추가 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import sys

from save_session import load_session, save_session


def add_experience(
    session_id: str,
    project: str,
    role: str,
    period: str,
    company: str,
    motivation: str,
    challenge: str,
    emotion: str,
    solution: str,
    relationships: str,
    growth: str,
    quirks: str,
    impact: str,
    tech_stack: str,
) -> None:
    """경험을 세션에 추가합니다."""
    state = load_session(session_id)
    
    experience = {
        "project": project,
        "role": role,
        "period": period,
        "company": company,
        "motivation": motivation,
        "challenge": challenge,
        "emotion": emotion,
        "solution": solution,
        "relationships": relationships,
        "growth": growth,
        "quirks": quirks,
        "impact": impact,
        "tech_stack": [item.strip() for item in tech_stack.split(",") if item.strip()] if tech_stack else [],
    }
    
    state["experiences"].append(experience)
    save_session(state)
    
    print(f"✓ Experience added: {project}")
    print(f"  Company: {company}")
    print(f"  Period: {period}")
    print(f"  Total experiences: {len(state['experiences'])}")


if __name__ == "__main__":
    if len(sys.argv) < 15:
        print("Usage: python add_experience.py <session_id> <project> <role> <period> <company> <motivation> <challenge> <emotion> <solution> <relationships> <growth> <quirks> <impact> <tech_stack>")
        sys.exit(1)
    
    add_experience(
        session_id=sys.argv[1],
        project=sys.argv[2],
        role=sys.argv[3],
        period=sys.argv[4],
        company=sys.argv[5],
        motivation=sys.argv[6],
        challenge=sys.argv[7],
        emotion=sys.argv[8],
        solution=sys.argv[9],
        relationships=sys.argv[10],
        growth=sys.argv[11],
        quirks=sys.argv[12],
        impact=sys.argv[13],
        tech_stack=sys.argv[14],
    )
