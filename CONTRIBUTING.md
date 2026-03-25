# Contributing to Career Coach

이 저장소는 `career-coach` 스킬과 관련 Python 스크립트를 함께 관리합니다.

## 기여 기본 원칙

- 구조보다 기능을 먼저 추가하지 않습니다. 문서, 스키마, 스크립트가 같은 기준을 보도록 유지합니다.
- 경로는 하드코딩하지 않고 `skills/career-coach/scripts/storage_paths.py`를 사용합니다.
- 인터뷰 질문, 상태 스키마, 템플릿 필드는 서로 일치해야 합니다.
- 초보 사용자도 이해할 수 있는 결과를 우선합니다.

## 개발 환경

```bash
git clone https://github.com/Jimmy-Jung/cursor-plugin-career-coach.git
cd cursor-plugin-career-coach
python3 -m pip install -r requirements.txt
```

## 작업 전 확인

- `skills/career-coach/` 아래 구조를 먼저 확인합니다.
- 새 문서나 스크립트를 추가할 때 영구 자산인지 런타임 산출물인지 먼저 구분합니다.
- 스킬 내부에는 스킬 문서와 로직만 둡니다.
- 런타임 파일은 `.career-coach/tmp/`, `.career-coach/scratch/`, `.career-coach/debug/` 아래에 둡니다.

## 테스트

변경 전후로 아래 명령을 기준으로 검증합니다.

```bash
python3 skills/career-coach/scripts/validate_skill_layout.py
python3 skills/career-coach/scripts/smoke_test.py
```

수동 확인이 필요할 때:

```bash
python3 skills/career-coach/scripts/init_session.py "Test User" "Test Company"
python3 skills/career-coach/scripts/save_session.py list
python3 skills/career-coach/scripts/interview_runner.py next <session-id>
```

## 코드 스타일

- Python은 PEP 8을 따릅니다.
- 가능한 곳에는 type hint를 사용합니다.
- 함수는 한 가지 책임에 집중하게 유지합니다.
- 한국어 사용자가 읽기 쉬운 변수명과 출력 메시지를 우선합니다.

## 문서 수정 원칙

- README는 실제 저장소 구조만 설명합니다.
- 존재하지 않는 명령, 파일, 배포 방식을 문서에 남기지 않습니다.
- 저장 경로 표기는 `.career-coach/` 기준으로 통일합니다.
- `skills/career-coach/` 아래에 임시 폴더를 다시 만들지 않습니다.

## 제안 가능한 개선 영역

- JD 분석 정확도 개선
- 아키타입 추론 규칙 보강
- 추가 이력서/자기소개서 템플릿
- PDF/DOCX 내보내기
- 다국어 인터뷰 시나리오

## 이슈와 PR

- 변경 이유를 먼저 설명합니다.
- 문서 변경이면 어떤 사용 흐름이 개선되는지 같이 적습니다.
- 스크립트 변경이면 검증 결과를 함께 남깁니다.
