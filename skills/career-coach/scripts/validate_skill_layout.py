#!/usr/bin/env python3
"""career-coach 스킬 폴더 구조 검증.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from storage_paths import SKILL_ROOT, classify_skill_path


FORBIDDEN_SOURCE_PATTERNS = [
    (
        "project 경로 하드코딩",
        re.compile(r'Path\(\s*["\']\.cursor/project'),
        {"storage_paths.py"},
    ),
    (
        "__file__ 직접 역추적",
        re.compile(r"Path\(__file__\)"),
        {"storage_paths.py"},
    ),
    (
        "sys.path 직접 주입",
        re.compile(r"sys\.path\.insert"),
        set(),
    ),
]


def collect_unknown_paths() -> list[Path]:
    """스킬 루트 하위의 잘못 배치된 파일/디렉터리를 수집합니다."""
    unknown: list[Path] = []

    for path in sorted(SKILL_ROOT.rglob("*")):
        relative = path.relative_to(SKILL_ROOT)
        if not relative.parts:
            continue
        if classify_skill_path(path) == "unknown":
            unknown.append(relative)

    return unknown


def collect_source_path_violations() -> list[str]:
    """스크립트 내부의 금지된 경로 처리 패턴을 수집합니다."""
    violations: list[str] = []

    for script_path in sorted((SKILL_ROOT / "scripts").glob("*.py")):
        content = script_path.read_text(encoding="utf-8")
        for label, pattern, allowlist in FORBIDDEN_SOURCE_PATTERNS:
            if script_path.name in allowlist:
                continue
            if pattern.search(content):
                violations.append(f"{script_path.relative_to(SKILL_ROOT)}: {label}")

    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate career-coach skill layout")
    parser.parse_args()

    unknown = collect_unknown_paths()
    source_violations = collect_source_path_violations()
    if unknown:
        print("❌ skill 폴더에 분류되지 않은 파일/디렉터리가 있습니다.")
        for path in unknown:
            print(f"- {path}")
        return 1

    if source_violations:
        print("❌ 금지된 경로 처리 패턴이 남아 있습니다.")
        for violation in source_violations:
            print(f"- {violation}")
        return 1

    print("✓ skill layout validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
