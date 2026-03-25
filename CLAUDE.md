<!-- Author: JunyoungJung | Date: 2026-03-25 -->

# Career Coach 프로젝트 메모리

먼저 아래 파일을 읽습니다.

- @README.md
- @skills/career-coach/SKILL.md
- @skills/career-coach/state-schema.md
- @agents/career-consultant.md

## 이 저장소의 목적

- 인터뷰 기반으로 경력 스토리를 수집하고 이력서/자기소개서를 생성한다.
- 실제 실행은 `skills/career-coach/scripts/` 아래 Python CLI로 한다.
- 세션 상태를 저장하고, 인터뷰와 문서 생성을 단계적으로 진행한다.

## 작업 원칙

- 이력서, 자기소개서, 경력 스토리, JD 맞춤 문서, 아키타입 추론 요청이면 이 워크플로우를 우선 사용한다.
- 먼저 세션 존재 여부를 확인하고 없으면 초기화한다.
- 인터뷰는 `interview_runner.py`를 중심으로 `next`, `answer`, `status` 순환으로 진행한다.
- 문서 생성 전 캐릭터/아키타입과 동기 품질을 검토한다.
- 사용자 응답은 한국어로 간결하게 정리한다.

## 표준 명령

```bash
python3 skills/career-coach/scripts/save_session.py list
python3 skills/career-coach/scripts/init_session.py "이름" "지원회사"
python3 skills/career-coach/scripts/interview_runner.py next <session-id>
python3 skills/career-coach/scripts/interview_runner.py answer <session-id> "답변"
python3 skills/career-coach/scripts/interview_runner.py status <session-id>
python3 skills/career-coach/scripts/document_renderer.py --session-id <session-id>
python3 skills/career-coach/scripts/validate_skill_layout.py
python3 skills/career-coach/scripts/smoke_test.py
```
