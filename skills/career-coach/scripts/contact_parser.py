#!/usr/bin/env python3
"""연락처 파싱 유틸리티.

Author: JunyoungJung
Date: 2026-03-24
"""

from __future__ import annotations

import re


EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(01[016789]-?\d{3,4}-?\d{4}|\+?\d{1,3}[-\s]?\d{2,4}[-\s]?\d{3,4}[-\s]?\d{4})")
URL_RE = re.compile(r"https?://[^\s,]+")


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 11 and digits.startswith("010"):
        return f"{digits[:3]}-{digits[3:7]}-{digits[7:]}"
    return phone.strip()


def parse_contact(raw: str) -> dict:
    """자유 형식 입력에서 연락처를 추출합니다."""
    contact = {
        "email": "",
        "phone": "",
        "github": "",
        "linkedin": "",
        "portfolio": "",
        "blog": "",
    }

    email_match = EMAIL_RE.search(raw)
    phone_match = PHONE_RE.search(raw)

    if email_match:
        contact["email"] = email_match.group(0)
    if phone_match:
        contact["phone"] = normalize_phone(phone_match.group(0))

    for url in URL_RE.findall(raw):
        lowered = url.lower()
        if "github.com" in lowered and not contact["github"]:
            contact["github"] = url
        elif "linkedin.com" in lowered and not contact["linkedin"]:
            contact["linkedin"] = url
        elif any(keyword in lowered for keyword in ("velog.io", "tistory.com", "medium.com", "blog")) and not contact["blog"]:
            contact["blog"] = url
        elif not contact["portfolio"]:
            contact["portfolio"] = url

    return contact
