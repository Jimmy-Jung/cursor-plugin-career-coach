# Career Coach

인터뷰 기반으로 경력 스토리를 수집하고, 이력서와 자기소개서를 생성하는 `skill + agent + Python CLI` 저장소입니다.

GitHub: `https://github.com/Jimmy-Jung/cursor-plugin-career-coach`

## 저장소 성격

이 저장소는 일반적인 VS Code extension 코드베이스가 아닙니다.

- `skills/career-coach/`: 스킬 정의, 템플릿, 참고 자료, Python 스크립트
- `agents/`: 에이전트 정의
- `.career-coach/`: 실행 중 생성되는 세션 상태와 결과 문서 저장 위치

즉, 현재 레포지토리의 중심은 "플러그인 UI"가 아니라 "커리어 코치 워크플로우"입니다.

## 주요 기능

- 인터뷰 기반 경험 수집
- 아키타입/업무 스타일 추론
- JD와 회사 톤에 맞춘 문서 생성
- AI 티가 나는 표현 자동 정리
- 세션 저장 및 재개

## 디렉터리 구조

```text
cursor-plugin-career-coach/
├── agents/
│   └── career-consultant.md
├── skills/
│   └── career-coach/
│       ├── SKILL.md
│       ├── state-schema.md
│       ├── scripts/
│       ├── templates/
│       └── references/
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── requirements.txt
```

## 요구사항

- Python 3.8+
- `PyYAML`

설치:

```bash
python3 -m pip install -r requirements.txt
```

## 빠른 시작

### 1. 저장소 클론

```bash
git clone https://github.com/Jimmy-Jung/cursor-plugin-career-coach.git
cd cursor-plugin-career-coach
python3 -m pip install -r requirements.txt
```

### 2. 새 세션 생성

```bash
python3 skills/career-coach/scripts/init_session.py "이름" "지원회사"
```

### 3. 세션 목록 확인

```bash
python3 skills/career-coach/scripts/save_session.py list
```

### 4. 인터뷰 진행

```bash
python3 skills/career-coach/scripts/interview_runner.py next <session-id>
python3 skills/career-coach/scripts/interview_runner.py answer <session-id> "답변"
python3 skills/career-coach/scripts/interview_runner.py status <session-id>
```

### 5. 문서 생성

```bash
python3 skills/career-coach/scripts/document_renderer.py --session-id <session-id>
```

## 저장 위치

기본 저장 위치:

- 상태 파일: `.career-coach/state/`
- 결과 문서: `.career-coach/output/<session-id>/`
- 임시 입력 파일: `.career-coach/tmp/`
- 작업 메모와 디버그 산출물: `.career-coach/scratch/`, `.career-coach/debug/`

스킬 내부에는 스킬 문서, 템플릿, 참고 자료, Python 로직만 둡니다.

환경 변수로 변경할 수 있습니다.

```bash
export CAREER_COACH_STATE_DIR="/path/to/state"
export CAREER_COACH_OUTPUT_DIR="/path/to/output"
```

## 인터뷰 흐름

1. 기본 정보 수집
2. 경험 인터뷰
3. 가치관과 일하는 방식 수집
4. JD 및 지원 동기 정리
5. 아키타입 가설 생성 및 확인
6. 헤드라인 제안
7. 이력서/자기소개서 생성

## 주요 스크립트

- `init_session.py`: 새 세션 생성
- `save_session.py`: 저장, 로드, 목록 조회
- `interview_runner.py`: 다음 질문 생성, 답변 반영, 진행 상태 출력
- `persona_generator.py`: 아키타입/보이스 생성
- `jd_analyzer.py`: JD 키워드 분석
- `document_renderer.py`: 템플릿 선택 및 문서 생성
- `section_patch.py`: 생성 문서 섹션 단위 수정
- `smoke_test.py`: 샘플 세션 기반 검증
- `validate_skill_layout.py`: 스킬 폴더 구조 검증

## 템플릿

- `resume-modern.md`
- `resume-technical.md`
- `coverletter-narrative.md`
- `coverletter-concise.md`

## 참고 자료

- `references/interview-playbook.md`
- `references/novice-examples.md`
- `references/archetype-patterns.md`
- `references/archetype-style-map.md`
- `references/tone-matrix.md`
- `references/anti-patterns.md`

## 검증

```bash
python3 skills/career-coach/scripts/validate_skill_layout.py
python3 skills/career-coach/scripts/smoke_test.py
```

## 기여

기여 방법과 개발 규칙은 `CONTRIBUTING.md`를 참고하세요.

## 라이선스

MIT License. 자세한 내용은 `LICENSE`를 참고하세요.
