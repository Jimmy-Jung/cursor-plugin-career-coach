---
description: Run the career-coach interview and document generation workflow.
---

<!-- Author: JunyoungJung | Date: 2026-03-25 -->

# Career Coach 워크플로우 실행

이 플러그인의 career-coach 워크플로우를 사용한다.

수행 순서:

1. `README.md`, `skills/career-coach/SKILL.md`, `skills/career-coach/state-schema.md`, `agents/career-consultant.md`를 확인한다.
2. 현재 세션이 있으면 `save_session.py list` 또는 `interview_runner.py status`로 확인한다.
3. 세션이 없으면 `init_session.py`로 생성한다.
4. 인터뷰는 `interview_runner.py next`, `answer`, `status`를 반복한다.
5. 문서 생성은 `document_renderer.py --session-id <session-id>`를 사용한다.
6. 결과와 다음 명령을 한국어로 짧고 명확하게 정리한다.
