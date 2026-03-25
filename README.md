# Career Coach

인터뷰 기반으로 경력 스토리를 수집하고, 이력서와 자기소개서를 생성하는 `skill + agent + plugin metadata + Python CLI` 저장소입니다.

GitHub: `https://github.com/Jimmy-Jung/plugin-career-coach`

## 무엇을 하는 저장소인가

이 저장소는 Cursor 플러그인과 Claude Code 플러그인 마켓플레이스 양쪽을 겨냥한 커리어 문서화 워크플로우 저장소입니다.

핵심 구성:

- `skills/career-coach/SKILL.md`: 스킬 정의와 인터뷰 워크플로우
- `skills/career-coach/agents/openai.yaml`: UI 메타데이터
- `agents/career-consultant.md`: 에이전트 역할 정의
- `skills/career-coach/scripts/`: 세션, 인터뷰, 렌더링, 검증 스크립트
- `.cursor-plugin/plugin.json`: Cursor 플러그인 메타데이터
- `.claude-plugin/marketplace.json`: Claude Code 마켓플레이스 메타데이터
- `.claude-plugin/plugin.json`: Claude Code 플러그인 메타데이터
- `commands/career-coach.md`: Claude Code 플러그인 커맨드

주요 기능:

- 인터뷰 기반 경험 수집
- 아키타입/업무 스타일 추론
- JD와 회사 톤에 맞춘 문서 생성
- AI 티가 나는 표현 자동 정리
- 세션 저장 및 재개

## 저장소 구조

```text
plugin-career-coach/
├── .claude/
│   └── commands/
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── .cursor/
│   └── rules/
├── .cursor-plugin/
│   └── plugin.json
├── agents/
│   └── career-consultant.md
├── CLAUDE.md
├── commands/
│   └── career-coach.md
├── skills/
│   └── career-coach/
│       ├── SKILL.md
│       ├── agents/
│       │   └── openai.yaml
│       ├── scripts/
│       ├── templates/
│       ├── references/
│       └── state-schema.md
├── .career-coach/
├── README.md
└── requirements.txt
```

핵심 디렉터리 역할:

- `.cursor-plugin/plugin.json`: Cursor 플러그인 메타데이터
- `.cursor/rules/career-coach.mdc`: Cursor 프로젝트 규칙
- `.claude-plugin/marketplace.json`: Claude Code 마켓플레이스 정의
- `.claude-plugin/plugin.json`: Claude Code 플러그인 정의
- `CLAUDE.md`: 로컬 Claude Code 프로젝트 메모리
- `.claude/commands/career-coach.md`: 로컬 Claude Code 개발용 커맨드
- `commands/career-coach.md`: Claude Code 플러그인 커맨드
- `skills/career-coach/SKILL.md`: 스킬 설명과 인터뷰 규칙
- `skills/career-coach/agents/openai.yaml`: 스킬 UI 메타데이터
- `agents/career-consultant.md`: 보조 에이전트 정의
- `skills/career-coach/scripts/`: 인터뷰, 상태 저장, 렌더링, 검증 로직
- `.career-coach/`: 런타임 상태, 출력, 임시 파일 저장 위치

## 설치 방법

### Cursor에서 로컬 플러그인으로 사용

이 저장소는 로컬 플러그인 패키지로 사용하는 것을 기준으로 합니다.

1. 저장소를 로컬에 클론합니다.
2. Cursor에서 로컬 플러그인 또는 개발용 플러그인 추가 흐름을 엽니다.
3. 플러그인 경로로 아래 디렉터리를 지정합니다.

```text
<plugin-root>
```

4. Cursor가 `.cursor-plugin/plugin.json`을 읽으면 플러그인으로 인식할 수 있습니다.

예시:

```text
<plugin-root> = /path/to/plugin-career-coach
```

즉, 원격 GitHub URL 설치보다 로컬 저장소 경로를 직접 지정하는 방식으로 사용하는 문서 기준입니다.

### Claude Code에서 플러그인 마켓플레이스로 설치

1. Claude Code에서 마켓플레이스를 추가합니다.

```text
/plugin marketplace add <plugin-root>
```

2. 플러그인을 설치합니다.

```text
/plugin install career-coach@jimmy-jung-career-plugins
```

3. 설치 후 `career-coach` 스킬과 커맨드를 사용할 수 있습니다.

즉, Claude Code에서도 `MCP`가 아니라 `플러그인 마켓플레이스` 방식으로 설치할 수 있습니다.

예시:

```text
/plugin marketplace add /path/to/plugin-career-coach
```

### 수동 설치 (로컬 개발용)

요구사항:

- Python 3.8+
- `PyYAML`

설치:

```bash
git clone https://github.com/Jimmy-Jung/plugin-career-coach.git
cd plugin-career-coach
python3 -m pip install -r requirements.txt
```

설치 확인:

```bash
python3 skills/career-coach/scripts/validate_skill_layout.py
python3 skills/career-coach/scripts/smoke_test.py
```

## 빠른 시작

### 1. 새 세션 생성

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
