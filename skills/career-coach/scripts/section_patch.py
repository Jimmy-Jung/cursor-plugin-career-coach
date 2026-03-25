#!/usr/bin/env python3
"""문서 섹션 패치 유틸리티.

Author: JunyoungJung
Date: 2026-03-24
"""

import sys
import shutil
from pathlib import Path
from typing import Optional, Tuple

from storage_paths import build_ephemeral_path


def find_section(lines: list[str], section_name: str) -> Optional[Tuple[int, int]]:
    """문서에서 섹션의 시작과 끝 인덱스를 찾습니다.
    
    Args:
        lines: 문서의 모든 라인 (줄바꿈 포함)
        section_name: 섹션 이름 (## 제외)
    
    Returns:
        (start_idx, end_idx) 또는 None (섹션이 없으면)
        end_idx는 다음 섹션 시작 또는 파일 끝
    """
    start_idx = None
    end_idx = None
    
    for i, line in enumerate(lines):
        # ## 섹션명 찾기 (정확히 2개의 #)
        if line.strip().startswith("## "):
            # 제목에 섹션명이 포함되는지 확인
            title = line.strip()[3:].strip()  # "## " 제거
            if section_name in title:
                start_idx = i
            # 시작을 찾은 후 다음 같은 레벨의 섹션 찾기
            elif start_idx is not None:
                end_idx = i
                break
    
    if start_idx is None:
        return None
    
    if end_idx is None:
        end_idx = len(lines)
    
    return (start_idx, end_idx)


def build_backup_path(doc_path: Path) -> Path:
    """문서 경로를 기준으로 debug 디렉터리 아래 백업 경로를 생성합니다."""
    backup_root = build_ephemeral_path("debug", "section-backups")
    backup_root.mkdir(parents=True, exist_ok=True)

    resolved = doc_path.resolve()
    relative_parts = list(resolved.parts[1:]) if resolved.is_absolute() else list(resolved.parts)
    if not relative_parts:
        relative_parts = [doc_path.name]

    backup_dir = backup_root.joinpath(*relative_parts[:-1])
    backup_dir.mkdir(parents=True, exist_ok=True)
    return backup_dir / f"{relative_parts[-1]}.backup"


def patch_section(
    doc_path: str,
    section_name: str,
    new_content: str,
    create_backup: bool = True
) -> bool:
    """문서의 특정 섹션만 업데이트합니다.
    
    Args:
        doc_path: 문서 파일 경로
        section_name: 섹션 이름 (## 제외)
        new_content: 새 내용 (섹션 제목 제외, 마크다운 형식)
        create_backup: 백업 생성 여부
    
    Returns:
        성공 여부
    """
    doc_path = Path(doc_path)
    backup_path: Optional[Path] = None
    
    if not doc_path.exists():
        doc_path.parent.mkdir(parents=True, exist_ok=True)
        doc_path.write_text("", encoding="utf-8")
        print(f"✓ 새 파일 생성: {doc_path}")

    if create_backup and doc_path.exists():
        backup_path = build_backup_path(doc_path)
        shutil.copy2(doc_path, backup_path)
        print(f"✓ 백업 생성: {backup_path}")
    
    try:
        # 파일 읽기
        with open(doc_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # 섹션 찾기
        section_range = find_section(lines, section_name)
        
        # 새 내용 준비 (마지막에 빈 줄 추가)
        new_lines = [f"## {section_name}\n\n"]
        
        # 새 내용이 줄바꿈을 포함하는지 확인
        if new_content:
            if not new_content.endswith("\n"):
                new_content += "\n"
            new_lines.append(new_content)
            new_lines.append("\n")
        
        if section_range is None:
            # 섹션이 없으면 파일 끝에 추가
            if lines and not lines[-1].endswith("\n"):
                lines.append("\n")
            lines.extend(new_lines)
            print(f"✓ 새 섹션 추가: {section_name}")
        else:
            # 섹션 교체
            start_idx, end_idx = section_range
            lines = lines[:start_idx] + new_lines + lines[end_idx:]
            print(f"✓ 섹션 업데이트: {section_name}")
        
        # 파일 쓰기
        with open(doc_path, "w", encoding="utf-8") as f:
            f.writelines(lines)
        
        return True
    
    except Exception as e:
        print(f"❌ 섹션 패치 실패: {e}")
        
        # 백업에서 복구
        if create_backup and backup_path and backup_path.exists():
            print("백업에서 복구 중...")
            shutil.copy2(backup_path, doc_path)
        
        return False


def patch_multiple_sections(doc_path: str, sections: dict[str, str]) -> dict[str, bool]:
    """여러 섹션을 한 번에 패치합니다.
    
    Args:
        doc_path: 문서 파일 경로
        sections: {section_name: new_content} 딕셔너리
    
    Returns:
        {section_name: success} 결과 딕셔너리
    """
    results = {}
    
    # 첫 패치만 백업 생성
    first = True
    
    for section_name, content in sections.items():
        success = patch_section(
            doc_path,
            section_name,
            content,
            create_backup=first
        )
        results[section_name] = success
        first = False
    
    return results


def read_section(doc_path: str, section_name: str) -> Optional[str]:
    """문서에서 특정 섹션의 내용만 읽습니다.
    
    Args:
        doc_path: 문서 파일 경로
        section_name: 섹션 이름 (## 제외)
    
    Returns:
        섹션 내용 (제목 제외) 또는 None
    """
    doc_path = Path(doc_path)
    
    if not doc_path.exists():
        print(f"❌ 파일이 존재하지 않습니다: {doc_path}")
        return None
    
    with open(doc_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    section_range = find_section(lines, section_name)
    
    if section_range is None:
        print(f"❌ 섹션을 찾을 수 없습니다: {section_name}")
        return None
    
    start_idx, end_idx = section_range
    
    # 섹션 제목 다음 줄부터 끝까지
    content_lines = lines[start_idx + 1:end_idx]
    
    return "".join(content_lines).strip()


def validate_document_sections(doc_path: str, required_sections: list[str]) -> dict[str, bool]:
    """필수 섹션이 모두 존재하는지 확인합니다.
    
    Args:
        doc_path: 문서 파일 경로
        required_sections: 필수 섹션 이름 리스트
    
    Returns:
        {section_name: exists} 딕셔너리
    """
    doc_path = Path(doc_path)
    
    if not doc_path.exists():
        return {section: False for section in required_sections}
    
    with open(doc_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    results = {}
    for section in required_sections:
        results[section] = find_section(lines, section) is not None
    
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Patch document sections")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # patch 명령
    patch_parser = subparsers.add_parser("patch", help="Patch a section")
    patch_parser.add_argument("doc_path", help="Document file path")
    patch_parser.add_argument("section_name", help="Section name")
    patch_parser.add_argument("--content", help="New content (or use stdin)", default=None)
    patch_parser.add_argument("--no-backup", action="store_true", help="Skip backup")
    
    # read 명령
    read_parser = subparsers.add_parser("read", help="Read a section")
    read_parser.add_argument("doc_path", help="Document file path")
    read_parser.add_argument("section_name", help="Section name")
    
    # validate 명령
    validate_parser = subparsers.add_parser("validate", help="Validate required sections")
    validate_parser.add_argument("doc_path", help="Document file path")
    validate_parser.add_argument("sections", nargs="+", help="Required section names")
    
    args = parser.parse_args()
    
    if args.command == "patch":
        # 내용 읽기 (stdin 또는 --content)
        if args.content:
            content = args.content
        else:
            print("Enter content (Ctrl+D to finish):")
            content = sys.stdin.read()
        
        success = patch_section(
            args.doc_path,
            args.section_name,
            content,
            create_backup=not args.no_backup
        )
        
        sys.exit(0 if success else 1)
    
    elif args.command == "read":
        content = read_section(args.doc_path, args.section_name)
        
        if content is not None:
            print(content)
            sys.exit(0)
        else:
            sys.exit(1)
    
    elif args.command == "validate":
        results = validate_document_sections(args.doc_path, args.sections)
        
        print(f"\nValidation Results for {args.doc_path}:\n")
        all_valid = True
        for section, exists in results.items():
            status = "✓" if exists else "❌"
            print(f"{status} {section}")
            if not exists:
                all_valid = False
        
        sys.exit(0 if all_valid else 1)
    
    else:
        parser.print_help()
