#!/usr/bin/env python3
"""career-coach 스킬 경로 규칙 유틸리티.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_DIR = SKILL_ROOT / "templates"
REFERENCES_DIR = SKILL_ROOT / "references"


def get_project_root() -> Path:
    """Git 루트 또는 현재 작업 디렉터리 반환."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5
        )
        return Path(result.stdout.strip())
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return Path.cwd()


def get_state_dir() -> Path:
    """세션 상태 저장 디렉터리 반환."""
    if env_dir := os.getenv("CAREER_COACH_STATE_DIR"):
        return Path(env_dir)
    
    project_root = get_project_root()
    return project_root / ".career-coach" / "state"


def get_output_dir() -> Path:
    """문서 출력 디렉터리 반환."""
    if env_dir := os.getenv("CAREER_COACH_OUTPUT_DIR"):
        return Path(env_dir)
    
    project_root = get_project_root()
    return project_root / ".career-coach" / "output"


CAREER_SESSION_DIR = get_state_dir()
CAREER_OUTPUT_DIR = get_output_dir()
PERMANENT_TOP_LEVEL = {
    "SKILL.md",
    "state-schema.md",
    ".gitignore",
    "scripts",
    "templates",
    "references",
}
EPHEMERAL_TOP_LEVEL = {"tmp", "scratch", "debug"}
EPHEMERAL_SCRIPT_DIRS = {Path("scripts/__pycache__")}


def ensure_ephemeral_dir(kind: str) -> Path:
    """임시 파일 전용 디렉터리를 보장합니다."""
    if kind not in EPHEMERAL_TOP_LEVEL:
        raise ValueError(f"지원하지 않는 임시 디렉터리입니다: {kind}")

    path = SKILL_ROOT / kind
    path.mkdir(parents=True, exist_ok=True)
    return path


def ensure_career_session_dir() -> Path:
    """career-coach 세션 디렉터리를 보장합니다."""
    session_dir = get_state_dir()
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir


def build_career_output_dir(session_id: str) -> Path:
    """세션별 최종 문서 출력 디렉터리를 보장합니다."""
    output_dir = get_output_dir()
    path = output_dir / session_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def build_ephemeral_path(kind: str, *parts: str) -> Path:
    """임시 파일 경로를 안전하게 생성합니다."""
    base = ensure_ephemeral_dir(kind)
    return base.joinpath(*parts)


def is_ephemeral_path(path: Path) -> bool:
    """경로가 스킬 내 임시 영역인지 확인합니다."""
    resolved = path.resolve()

    for name in EPHEMERAL_TOP_LEVEL:
        try:
            resolved.relative_to((SKILL_ROOT / name).resolve())
            return True
        except ValueError:
            continue

    for script_dir in EPHEMERAL_SCRIPT_DIRS:
        try:
            resolved.relative_to((SKILL_ROOT / script_dir).resolve())
            return True
        except ValueError:
            continue

    return False


def classify_skill_path(path: Path) -> str:
    """스킬 루트 하위 경로를 permanent, ephemeral, unknown으로 분류합니다."""
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(SKILL_ROOT.resolve())
    except ValueError:
        raise ValueError(f"스킬 루트 바깥 경로입니다: {path}")

    if is_ephemeral_path(resolved):
        return "ephemeral"

    first_part = relative.parts[0] if relative.parts else ""
    if first_part in PERMANENT_TOP_LEVEL:
        return "permanent"

    return "unknown"
