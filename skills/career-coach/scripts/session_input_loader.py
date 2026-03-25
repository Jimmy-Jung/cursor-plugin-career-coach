#!/usr/bin/env python3
"""세션별 임시 입력 데이터 로더.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from storage_paths import build_ephemeral_path


def build_session_input_dir(session_id: str) -> Path:
    """세션별 임시 입력 디렉터리 경로를 반환합니다."""
    return build_ephemeral_path("tmp", "session-inputs", session_id)


def resolve_session_input_path(session_id: str, filename: str, input_path: str | None = None) -> Path:
    """명시 경로나 기본 세션 입력 경로를 반환합니다."""
    if input_path:
        return Path(input_path)
    return build_session_input_dir(session_id) / filename


def load_yaml_input(path: Path) -> Any:
    """YAML 입력 파일을 로드합니다."""
    if not path.exists():
        raise FileNotFoundError(f"입력 파일이 없습니다: {path}")

    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    if data is None:
        raise ValueError(f"입력 파일이 비어 있습니다: {path}")

    return data
