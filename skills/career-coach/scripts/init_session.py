#!/usr/bin/env python3
"""세션 초기화 스크립트.

Author: JunyoungJung
Date: 2026-03-24
"""

import sys
from datetime import datetime

from save_session import build_initial_state, create_session


def init_session(session_id: str, name: str, target_company: str) -> dict:
    """새 세션 상태를 초기화합니다.
    
    Args:
        session_id: 세션 고유 ID (예: "career-2026-03-23-1430")
        name: 지원자 이름
        target_company: 지원 회사명
    
    Returns:
        초기화된 세션 상태 딕셔너리
    """
    return build_initial_state(session_id, name, target_company)


def generate_session_id() -> str:
    """세션 ID를 생성합니다.
    
    Returns:
        "career-{YYYY-MM-DD-HHMM}" 형식의 세션 ID
    """
    now = datetime.now()
    return now.strftime("career-%Y-%m-%d-%H%M")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python init_session.py <name> <target_company>")
        print("Example: python init_session.py '김개발' '토스'")
        sys.exit(1)
    
    name = sys.argv[1]
    target_company = sys.argv[2]
    session_id = generate_session_id()
    
    state = create_session(session_id, name, target_company)

    print(f"Session initialized and saved: {session_id}")
    print(f"Name: {name}")
    print(f"Target Company: {target_company}")
    print(f"Status: {state['status']}")
    print(f"Created at: {state['created_at']}")
