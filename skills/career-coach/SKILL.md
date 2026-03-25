---
name: career-coach
description: "Interview-based career story collection skill for resume and cover letter creation. Collects user experiences through guided interviews, extracts character archetypes, and generates tailored career documents matching target company tone. Use this skill whenever the user mentions resumes, cover letters, career documents, job applications, self-introduction letters (자기소개서), career stories, interview preparation, archetype analysis, or wants help with any job search documentation — even if they don't explicitly say 'career coach'. Also triggers for requests like '이력서 써줘', '자소서 도와줘', '지원서류 준비', or any career document refinement."
---

# Career Coach Skill

이 스킬의 목적은 단순히 문서를 채우는 것이 아니라, 인터뷰를 통해 사용자의 경험 조각을 모으고,
그 안에서 반복되는 캐릭터와 일하는 방식을 추출해 일관된 이력서/자기소개서로 정리하는 것입니다.

특히 이력서/자소서를 처음 쓰는 사용자에게는 질문만 던지지 말고 반드시 아래 3가지를 함께 제공합니다.

1. 왜 이 질문이 필요한지
2. 어떻게 답하면 되는지
3. 짧은 예시 답변

## 핵심 원칙

- 추상적 역량 나열보다 구체적 경험과 맥락을 우선합니다.
- 초보 사용자는 완성된 문장보다 메모 조각을 내놓는 경우가 많으므로, 단편 답변을 허용하고 에이전트가 구조화합니다.
- 질문은 한 번에 1~2개만 던집니다. 긴 체크리스트를 한 번에 요구하지 않습니다.
- 각 질문 뒤에는 `질문`, `작성 방법`, `예시`를 같이 제시합니다.
- 인터뷰가 끝나면 바로 문서를 쓰지 말고, 먼저 캐릭터/아키타입 가설을 요약해 사용자 확인을 받습니다.
- 질문, 상태 스키마, 템플릿, 렌더러가 같은 필드를 바라보도록 유지합니다.
- 각 단계가 끝날 때마다 세션을 저장합니다.
- 생성 후 AI 특유 표현을 검사합니다.
- 렌더링 전 경험 스키마와 지원 동기 품질을 검증합니다.

## 이 스킬이 반드시 해야 하는 일

1. 사용자 입력 난이도 진단
2. 인터뷰로 재료 수집
3. 경험에서 캐릭터/아키타입 추출
4. 아키타입을 문체와 문서 전략으로 번역
5. JD와 타겟 회사 톤에 맞춰 문서 생성
6. 결과를 사람이 쓴 것처럼 다듬고 검증

## 먼저 읽을 것

기본 진행은 이 `SKILL.md`만으로 충분합니다. 아래 파일은 필요한 순간에만 읽습니다.

- 인터뷰 질문 설계가 필요하면 `references/interview-playbook.md`
- 초보 사용자에게 보여줄 답변 예시가 필요하면 `references/novice-examples.md`
- 아키타입을 문체 규칙으로 바꾸려면 `references/archetype-style-map.md`
- 원형 설명과 변형 패턴이 필요하면 `references/archetype-patterns.md`
- 회사 유형별 톤 조정이 필요하면 `references/tone-matrix.md`
- AI 특유 표현을 피하려면 `references/anti-patterns.md`

## 파일 및 저장 규칙

영구 유지 파일:

- `SKILL.md`, `state-schema.md`
- `scripts/` 아래의 파이썬 소스
- `templates/` 아래의 문서 템플릿
- `references/` 아래의 참고 자료

프로젝트 루트 런타임 파일:

- `.career-coach/tmp/`: 일회성 변환 파일, 사용자별 입력 YAML
- `.career-coach/scratch/`: 캐릭터 가설, 문체 메모, 인터뷰 중간 요약
- `.career-coach/debug/`: 디버그 로그, 비교 스냅샷

운영 규칙:

- 세션 상태와 최종 문서는 스킬 폴더 안이 아니라 `.career-coach/state/`, `.career-coach/output/` 아래에만 둡니다.
- 새 스크립트는 경로를 하드코딩하지 말고 반드시 `scripts/storage_paths.py`를 사용합니다.
- 스킬 폴더 안에는 스킬 문서, 템플릿, 참고 자료, Python 로직만 둡니다.
- 영구 자산이 아닌 런타임 파일은 반드시 `.career-coach/` 아래에 둡니다.

## 인터뷰 운영 규칙

### 1. 사용자 난이도 먼저 판단

사용자가 아래 중 하나에 해당하면 `초보자 모드`로 진행합니다.

- 이력서/자소서를 처음 씀
- 말이 짧고 경험을 정리하지 못함
- "뭘 써야 할지 모르겠다"라고 말함
- 결과보다 상황 설명도 어려워함

초보자 모드에서는 다음을 지킵니다.

- 한 번에 한 질문만 묻습니다.
- 질문 뒤에 `작성 방법`을 붙입니다.
- 답을 못 하면 더 쉬운 보조 질문으로 쪼갭니다.
- 사용자가 한두 문장만 말해도 에이전트가 정리해서 되묻습니다.
- 헤드라인은 초반에 강요하지 않고 인터뷰 후반에 제안합니다.

경험자 모드에서는 다음을 지킵니다.

- 1개 섹션당 2~3개 질문까지 묶을 수 있습니다.
- 이미 정리된 문장을 받으면 재구성보다 검증에 집중합니다.

### 2. 질문 형식

모든 핵심 질문은 아래 형식을 따릅니다.

```text
질문:
작성 방법:
예시:
```

필요하면 한 줄 더 붙입니다.

```text
왜 이 질문이 필요한지:
```

구체적 phrasing 은 `references/interview-playbook.md`를 봅니다.

## 인터뷰 흐름

### Step 0: 세션 시작

```bash
python3 skills/career-coach/scripts/save_session.py list
python3 skills/career-coach/scripts/init_session.py "이름" "지원회사"
python3 skills/career-coach/scripts/save_session.py load {session_id}
```

`init_session.py`는 상태 파일을 즉시 저장합니다.

대화형 인터뷰를 진행할 때는 아래 명령을 사용합니다.

```bash
python3 skills/career-coach/scripts/interview_runner.py next {session_id}
python3 skills/career-coach/scripts/interview_runner.py answer {session_id} "답변"
python3 skills/career-coach/scripts/interview_runner.py status {session_id}
```

`interview_runner.py`의 UX 원칙:

- 첫 시작 시 세션 로드맵을 먼저 보여줍니다.
- 한 번에 질문 하나만 보여줍니다.
- 대신 한 질문 안에서 관련 필드를 같이 받습니다.
- 매 질문마다 진행도, 현재 단계 번호, 인터뷰어 톤의 안내 문구를 같이 보여줍니다.
- 답변은 `라벨: 값` 형식의 여러 줄 입력을 기본값으로 사용합니다.

### Step 1: 기본 정보 수집

처음에는 아래만 받으면 됩니다.

1. 이름
2. 연락처 원문
3. 지원 회사
4. 지원 포지션
5. 필요한 문서 타입 (`resume`, `coverletter`, `both`)
6. 경력 레벨

`headline`은 이 단계의 필수값이 아닙니다. 인터뷰 후반에 캐릭터와 타겟을 보고 제안합니다.

### Step 2: 경험 인터뷰

이 스킬의 핵심 단계입니다. 경험 하나마다 아래를 모두 받되, 한 번에 전부 묻지 않습니다.

필수 축:

1. 어떤 상황/프로젝트였는가
2. 왜 그 일을 맡거나 건드렸는가
3. 가장 어려웠던 문제는 무엇이었는가
4. 그때 어떤 판단과 행동을 했는가
5. 누구와 어떤 식으로 협업했는가
6. 결과와 임팩트는 무엇이었는가
7. 무엇을 배웠고 이후 습관이 어떻게 바뀌었는가

상태 스키마 매핑:

- `project`
- `role`
- `period`
- `company`
- `motivation`
- `challenge`
- `emotion`
- `solution`
- `relationships`
- `growth`
- `quirks`
- `impact`
- `tech_stack`

경험 인터뷰가 막히면 `references/interview-playbook.md`, `references/novice-examples.md`를 먼저 읽습니다.

### Step 3: 가치관과 일하는 방식

반드시 아래 항목을 저장합니다.

- `values.top_three`
- `values.good_work_definition`
- `values.team_role_preference`
- `values.proudest_moment`
- `values.regret_and_learning`
- `working_style.problem_reaction`
- `working_style.routine_habits`
- `working_style.stress_coping`
- `working_style.decision_factors`
- `working_style.peer_description`

이 단계는 "좋아하는 말"을 받는 단계가 아니라, 반복되는 선택 기준과 습관을 언어화하는 단계입니다.

### Step 4: JD와 지원 동기

JD가 있으면 먼저 읽고 키워드를 뽑은 뒤 질문합니다. JD가 없으면 회사/포지션 기준으로 질문합니다.

문서 품질을 위해 아래 항목을 별도로 수집합니다.

1. 왜 이 회사인가
2. 왜 이 포지션인가
3. JD와 맞닿는 내 경험 2~3개
4. 입사 후 풀고 싶은 문제
5. 학력
6. 언어/프레임워크/도구
7. 블로그/오픈소스/자격증

지원 동기 질문은 반드시 일반론을 피하게 만듭니다.

- "유명해서", "배울 점이 많아서"로 끝내지 않습니다.
- 회사의 문제, 제품, 단계, 문화와 내 경험을 연결하게 만듭니다.

### Step 5: 캐릭터/아키타입 가설 생성

문서 생성 전에 반드시 캐릭터 가설을 먼저 만듭니다.

기본 규칙:

- `references/archetype-patterns.md` 로 반복 패턴을 읽습니다.
- `references/archetype-style-map.md` 로 아키타입별 문체 전략을 읽습니다.
- 단일 라벨보다 `주원형 + 부원형` 혼합형을 우선 고려합니다.
- 원형 이름만 만들지 말고, 왜 그렇게 판단했는지 근거 문장을 2개 이상 뽑습니다.

최소 산출물:

1. 대표 아키타입
2. 보조 아키타입
3. 그렇게 본 근거 경험 2~3개
4. 이력서용 강조 포인트
5. 자소서용 말투/구조 규칙
6. 피해야 할 과장 표현

아키타입 가설을 만든 뒤에는 사용자에게 짧게 확인받습니다.

예:

```text
지금까지 답변을 보면 당신은 '분석적 문제 해결사 + 장인' 쪽에 가깝습니다.
문제를 끝까지 파고드는 성향과, 해결 후 구조까지 다듬는 습관이 반복됩니다.
이 방향으로 문서 톤을 잡아도 되는지 확인해 주세요.
```

사용자가 수정하면 자동 추정보다 사용자 수정값을 우선합니다.

### Step 6: 헤드라인 제안

헤드라인은 여기서 만듭니다.

헤드라인 규칙:

- 직무명 + 강한 문제 해결 방식 + 대표 강점 1개 조합을 우선합니다.
- 추상적 형용사만 있는 문장은 피합니다.
- 아키타입과 충돌하지 않아야 합니다.

예:

- iOS 엔지니어 | 성능 병목을 집요하게 추적하는 문제 해결형 개발자
- Frontend Engineer | 사용자 불편을 구조 개선으로 바꾸는 제품 지향 개발자

### Step 7: 문서 생성

```bash
python3 skills/career-coach/scripts/document_renderer.py --session-id {session_id}
```

렌더링 전에:

1. JD 키워드 재분석
2. 타겟 적합도 기준 경험 우선순위 정렬
3. 아키타입과 회사 톤을 함께 반영할 템플릿/서술 전략 선택

중요:

- 자소서는 동일 경험이라도 회사 유형과 아키타입에 따라 서술 순서를 바꿉니다.
- 이력서는 경험 압축도가 높아야 하지만, 자소서는 판단과 감정선이 더 보여야 합니다.
- `references/tone-matrix.md` 와 `references/archetype-style-map.md` 를 함께 사용합니다.

### Step 8: 수정 반영

섹션 단위 수정이 필요하면 `section_patch.py`를 사용합니다.

```bash
python3 skills/career-coach/scripts/section_patch.py patch {doc_path} "지원 동기" --content "새 내용"
```

## 스크립트 사용 메모

주요 스크립트:

- `scripts/init_session.py`: 새 세션 생성
- `scripts/interview_runner.py`: `pending_questions`, `current_step` 기반 대화형 질문 생성/답변 반영
- `scripts/save_session.py`: 저장/로드/목록 조회
- `scripts/hydrate_session.py`: 입력 YAML을 세션 상태와 문서로 일괄 반영
- `scripts/persona_generator.py`: 아키타입/보이스 추출
- `scripts/jd_analyzer.py`: JD 키워드/톤 분석
- `scripts/document_renderer.py`: 템플릿 선택 및 문서 렌더링
- `scripts/anti_pattern_checker.py`: 금지 표현 검사
- `scripts/validate_skill_layout.py`: 경로/레이아웃 검사
- `scripts/smoke_test.py`: 샘플 세션 기반 스모크 테스트

현재 구현은 YAML hydration 중심이므로, 대화형 인터뷰로 받은 답변은 필요시 `.career-coach/tmp/session-inputs/{session_id}/`에 정리한 뒤 반영합니다.

## 품질 체크리스트

- [ ] 사용자가 초보자인데 질문만 던지고 끝내지 않았는가?
- [ ] 각 핵심 질문에 `작성 방법`과 `예시`를 붙였는가?
- [ ] 경험마다 `impact`, `tech_stack`, `company`를 가능한 한 채웠는가?
- [ ] 지원 동기가 회사/포지션과 직접 연결되는가?
- [ ] 캐릭터/아키타입 가설을 먼저 만들고 사용자 확인을 받았는가?
- [ ] 헤드라인이 인터뷰 후반에 만들어졌는가?
- [ ] `anti-patterns.md`의 red flag 표현이 과도하지 않은가?
- [ ] 최종 문서가 아키타입과 회사 톤 모두에 맞는가?

## 하지 말아야 할 것

- 초보 사용자에게 처음부터 모든 항목을 한 번에 요구하지 않습니다.
- `headline`을 초반 필수값으로 강요하지 않습니다.
- 아키타입 이름만 붙이고 근거를 생략하지 않습니다.
- "문제 해결 능력이 뛰어납니다" 같은 추상 요약으로 문서를 채우지 않습니다.
- 사용자가 수정한 자기 인식을 자동 분석보다 낮게 취급하지 않습니다.
- 경로를 직접 하드코딩하지 않습니다.

## 검증 명령

```bash
python3 skills/career-coach/scripts/validate_skill_layout.py
python3 skills/career-coach/scripts/smoke_test.py
```
