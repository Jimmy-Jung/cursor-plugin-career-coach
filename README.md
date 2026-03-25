# Career Coach Plugin

인터뷰 기반 스토리 수집을 통한 AI 기반 이력서 및 자기소개서 생성 플러그인

## 개요

Career Coach는 가이드 인터뷰를 통해 설득력 있는 이력서와 자기소개서를 작성할 수 있도록 돕습니다. 빈 페이지 앞에서 고민하는 대신, 당신의 경험에 대해 대화하면 플러그인이 당신의 캐릭터 원형(archetype)을 추출하여 고유한 업무 스타일을 진정성 있게 표현하고 목표 회사의 문화에 맞는 문서를 생성합니다.

## 주요 기능

- **인터뷰 기반 경험 수집**: 경력 수준에 맞춰 적응하는 점진적 질문 방식
- **캐릭터 원형 추출**: 핵심 업무 패턴과 전문적 정체성 식별
- **목표 회사 톤 매칭**: 회사 문화와 채용 공고에 맞춰 문서 스타일 조정
- **초보자 친화적**: 질문 맥락, 작성 팁, 예시를 제공하여 처음 이력서를 쓰는 사람도 쉽게 작성
- **품질 검증**: AI 특유의 표현을 자동으로 체크하여 진정성 있는 목소리 보장

## 동작 원리

### 1. 인터뷰 기반 정보 수집
빈 페이지에 글을 쓰는 대신, AI가 대화형 질문을 통해 경험을 이끌어냅니다. 각 질문은 이전 답변을 기반으로 적응하며, 경력 수준에 따라 적절한 깊이로 조정됩니다.

### 2. 캐릭터 원형 분석
수집된 스토리를 분석하여 당신의 업무 스타일을 나타내는 캐릭터 원형을 식별합니다:
- **문제 해결 방식**: 분석적 vs. 직관적
- **협업 스타일**: 주도형 vs. 지원형
- **동기 부여 요인**: 기술적 도전 vs. 사회적 영향
- **스트레스 대응**: 체계적 vs. 유연한

### 3. 목표 회사 분석
채용 공고와 회사 정보를 분석하여 다음을 파악합니다:
- 회사 문화 (스타트업 vs. 대기업)
- 선호하는 커뮤니케이션 스타일 (격식 vs. 캐주얼)
- 중요시하는 가치 (혁신, 안정성, 협업 등)

### 4. 톤 매칭 및 문서 생성
당신의 캐릭터 원형과 목표 회사의 톤을 매칭하여:
- **문장 구조**: 간결한 불릿 vs. 서사적 흐름
- **감정 표현**: 절제된 기술적 vs. 따뜻한 협력적
- **임팩트 강조**: 숫자 중심 vs. 스토리 중심
- **전문성 수준**: 기술 용어 사용 정도 조절

### 5. 품질 검증 및 정제
생성된 문서를 검증하여 AI 특유의 부자연스러운 표현을 제거:
- "열정적으로..." 같은 과장된 감정 표현
- "최첨단 기술을 활용하여..." 같은 진부한 문구
- "시너지를 창출하며..." 같은 비즈니스 클리셰

## 설치 방법

### Cursor에서 설치

1. Cursor 설정 열기
2. Plugins 메뉴로 이동
3. "Add from URL" 클릭
4. URL 입력: `https://github.com/YOUR_USERNAME/cursor-plugin-career-story`

### Claude Desktop에서 설치

MCP 설정 파일에 추가 (macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "career-coach": {
      "command": "npx",
      "args": ["-y", "@cursor/career-coach-mcp"]
    }
  }
}
```

설정 파일 저장 후 Claude Desktop을 재시작하면 플러그인이 활성화됩니다.

### Claude Code에서 설치

Claude Code에서도 Cursor와 동일하게 플러그인/스킬 방식으로 설치합니다:

**방법 1: URL로 설치**

1. Claude Code 설정 열기
2. Plugins 또는 Skills 섹션으로 이동
3. "Add from URL" 클릭
4. URL 입력: `https://github.com/YOUR_USERNAME/cursor-plugin-career-story`
5. 설치 완료 후 `@career-coach` 또는 `/career-coach` 명령어로 사용

**방법 2: 로컬 플러그인으로 설치**

리포지토리를 클론한 후:

```bash
git clone https://github.com/YOUR_USERNAME/cursor-plugin-career-story.git
cd cursor-plugin-career-story
```

Claude Code에서:
1. 설정 열기
2. Plugins 섹션 → "Add Local Plugin"
3. 클론한 디렉토리 경로 선택
4. 플러그인 활성화

설치 후 채팅에서 `@career-coach` 명령어로 career consultant agent를 호출할 수 있습니다.

> **참고**: Claude Code와 Cursor는 동일한 플러그인 아키텍처를 사용하므로, Cursor에서 작동하는 플러그인은 Claude Code에서도 동일하게 작동합니다.

### 수동 설치

리포지토리를 로컬에 클론:

```bash
git clone https://github.com/YOUR_USERNAME/cursor-plugin-career-story.git
cd cursor-plugin-career-story
```

Cursor에서 클론한 디렉토리를 로컬 플러그인으로 추가합니다.

## 필수 요구사항

- **Python 3.8+**: 인터뷰 스크립트 및 문서 생성 실행에 필요
- **PyYAML**: Python YAML 파서

의존성 설치:

```bash
pip install pyyaml
```

## 빠른 시작

### Career Consultant Agent 사용하기

가장 쉬운 시작 방법은 career consultant agent를 호출하는 것입니다:

1. Cursor에서 채팅 열기
2. 입력: `@career-consultant` 또는 명령어 `/career-coach`
3. 가이드 인터뷰 프로세스를 따라가기

### 수동 워크플로우

새 세션 초기화:

```bash
python3 skills/career-coach/scripts/init_session.py "이름" "목표 회사"
```

기존 세션 목록 보기:

```bash
python3 skills/career-coach/scripts/save_session.py list
```

인터랙티브 인터뷰 실행:

```bash
python3 skills/career-coach/scripts/interview_runner.py next <session-id>
```

문서 생성:

```bash
python3 skills/career-coach/scripts/document_renderer.py --session-id <session-id>
```

## 설정

### 기본 경로

세션과 문서는 프로젝트 루트에 저장됩니다:

- **상태 디렉토리**: `<project>/.career-coach/state/`
- **출력 디렉토리**: `<project>/.career-coach/output/`

`.gitignore`에 추가:

```
.career-coach/
```

### 사용자 정의 경로

환경 변수로 기본 경로를 재정의할 수 있습니다:

```bash
export CAREER_COACH_STATE_DIR="/path/to/custom/state"
export CAREER_COACH_OUTPUT_DIR="/path/to/custom/output"
```

## 사용 방법

### 인터뷰 프로세스

플러그인은 7단계를 통해 안내합니다:

#### 1단계: 기본 정보
- **수집 정보**: 이름, 연락처, 목표 회사, 지원 포지션
- **소요 시간**: 2-3분
- **팁**: 정확한 회사명과 포지션을 입력하면 더 정확한 톤 매칭이 가능합니다

#### 2단계: 경험 수집
- **수집 정보**: 프로젝트 상세, 직면한 문제, 해결책, 임팩트
- **질문 예시**:
  - "가장 자랑스러운 프로젝트는 무엇인가요?"
  - "어떤 문제를 해결하려고 했나요?"
  - "어떤 접근 방식을 사용했나요?"
  - "결과는 어떠했나요? (정량적 지표가 있다면 더 좋습니다)"
- **소요 시간**: 프로젝트당 5-10분
- **팁**: 구체적인 숫자와 결과를 포함하세요 (예: "사용자 50% 증가", "처리 시간 30% 단축")

#### 3단계: 가치관 & 업무 스타일
- **수집 정보**: 동기 부여 요인, 협업 방식, 스트레스 대응
- **질문 예시**:
  - "어떤 일을 할 때 가장 에너지가 생기나요?"
  - "팀 프로젝트에서 주로 어떤 역할을 하나요?"
  - "마감이 촉박할 때 어떻게 대응하나요?"
- **소요 시간**: 5-7분
- **중요성**: 이 단계에서 캐릭터 원형을 추출하는 핵심 데이터를 수집합니다

#### 4단계: 채용 공고 분석
- **수집 정보**: 채용 공고 텍스트, 회사 정보
- **분석 항목**:
  - 필수/우대 스킬 매칭
  - 회사 문화 키워드 추출
  - 선호하는 커뮤니케이션 스타일 파악
- **팁**: 채용 공고 전체 텍스트를 복사해서 붙여넣으세요

#### 5단계: 캐릭터 원형 추출
- **자동 처리**: AI가 당신의 답변을 분석하여 캐릭터 원형 식별
- **원형 예시**:
  - "분석적 문제 해결사" (Analytical Problem Solver)
  - "창의적 빌더" (Creative Builder)
  - "전략적 시스템 설계자" (Strategic System Architect)
  - "실용적 실행자" (Pragmatic Executor)
- **검증**: 추출된 원형이 당신을 잘 표현하는지 확인하고 피드백 제공

#### 6단계: 헤드라인 작성
- **생성 항목**: 간결하고 임팩트 있는 전문적 헤드라인
- **예시**: "10년 경력의 풀스택 개발자, 확장 가능한 시스템 설계 전문"
- **사용처**: 이력서 최상단, LinkedIn 헤드라인

#### 7단계: 문서 생성
- **생성 문서**: 이력서 및/또는 자기소개서
- **형식**: Markdown (추후 PDF, DOCX로 변환 가능)
- **커스터마이징**: 생성 후 직접 편집 가능

### 초보자를 위한 가이드

처음 이력서를 작성하는 경우에도 걱정하지 마세요. 플러그인이 다음을 제공합니다:

- **질문 맥락**: 각 질문이 왜 중요한지 설명
- **작성 팁**: 답변을 구조화하는 방법
- **예시**: 짧은 샘플 답변
- **점진적 진행**: 한 번에 한두 개의 질문씩

**초보자 예시**:

```
Q: 가장 자랑스러운 프로젝트는 무엇인가요?

[질문 맥락]
이 질문을 통해 당신이 어떤 업무에 가치를 두고, 
어떤 방식으로 문제를 해결하는지 파악할 수 있습니다.

[작성 팁]
- 프로젝트 이름과 기간을 먼저 언급하세요
- 당신의 구체적인 역할을 설명하세요
- 어떤 결과를 만들어냈는지 포함하세요

[예시]
"작년에 회사 내부 대시보드를 만들었습니다. 
기존에는 데이터를 확인하려면 여러 시스템을 
확인해야 했는데, 한 곳에서 볼 수 있게 만들었습니다. 
결과적으로 팀원들이 데이터 확인하는 시간이 
절반으로 줄었습니다."
```

### 숙련자를 위한 가이드

이미 구조화된 경험을 가지고 있다면:

- **다중 질문 답변**: 섹션당 여러 질문에 한 번에 답변
- **특정 단계로 건너뛰기**: 필요한 단계만 선택
- **직접 편집**: 생성된 문서를 바로 수정
- **섹션 패치 적용**: 특정 부분만 타겟팅하여 업데이트

## 문서 템플릿

제공되는 템플릿:

### 이력서 템플릿
- **resume-modern.md**: 깔끔하고 현대적인 포맷
  - 적합한 대상: 일반적인 비즈니스 환경, 중소기업
  - 특징: 간결한 섹션, 명확한 계층 구조
  
- **resume-technical.md**: 기술 역할에 최적화된 프로젝트 하이라이트 중심
  - 적합한 대상: 개발자, 엔지니어, 데이터 사이언티스트
  - 특징: 기술 스택 강조, 프로젝트 상세 설명

### 자기소개서 템플릿
- **coverletter-narrative.md**: 스토리 중심의 자기소개서
  - 적합한 대상: 창의적 역할, 스타트업, 문화 중시 기업
  - 특징: 서사적 흐름, 동기와 가치관 강조
  
- **coverletter-concise.md**: 직접적이고 임팩트 중심의 자기소개서
  - 적합한 대상: 대기업, 컨설팅, 금융권
  - 특징: 간결한 문장, 성과 위주

## 프로젝트 구조

```
cursor-plugin-career-story/
├── .cursor-plugin/
│   └── plugin.json              # 플러그인 매니페스트
├── skills/
│   └── career-coach/
│       ├── SKILL.md             # 메인 스킬 문서
│       ├── scripts/             # Python 인터뷰 & 생성 스크립트
│       │   ├── init_session.py      # 세션 초기화
│       │   ├── interview_runner.py  # 인터뷰 실행
│       │   ├── save_session.py      # 세션 관리
│       │   └── document_renderer.py # 문서 렌더링
│       ├── templates/           # 문서 템플릿
│       │   ├── resume-modern.md
│       │   ├── resume-technical.md
│       │   ├── coverletter-narrative.md
│       │   └── coverletter-concise.md
│       └── references/          # 캐릭터 원형 패턴, 톤 매트릭스
│           ├── archetypes.yaml      # 캐릭터 원형 정의
│           └── tone_matrix.yaml     # 회사별 톤 매칭 규칙
├── agents/
│   └── career-consultant.md     # Career consultant agent 정의
├── README.md
└── LICENSE
```

## 세션 관리

### 모든 세션 보기

```bash
python3 skills/career-coach/scripts/save_session.py list
```

출력 예시:
```
세션 목록:
1. session_20260325_123456
   이름: 홍길동
   회사: 네이버
   생성일: 2026-03-25 12:34:56
   
2. session_20260320_091234
   이름: 김철수
   회사: 카카오
   생성일: 2026-03-20 09:12:34
```

### 특정 세션 로드

```bash
python3 skills/career-coach/scripts/save_session.py load <session-id>
```

### 세션 삭제

```bash
python3 skills/career-coach/scripts/save_session.py delete <session-id>
```

## 고급 기능

### 캐릭터 원형 기반 작성

플러그인은 당신의 전문적 원형(예: "분석적 문제 해결사", "창의적 빌더")을 식별하고 그에 맞춰 문서 톤을 조정합니다. 이를 통해 문서가 일반적이지 않고 진정성 있게 느껴집니다.

**원형별 작성 스타일**:

| 원형 | 문장 구조 | 강조점 | 어조 |
|------|----------|--------|------|
| 분석적 문제 해결사 | 논리적, 단계별 | 분석 과정, 데이터 기반 의사결정 | 객관적, 정확한 |
| 창의적 빌더 | 유연한, 스토리텔링 | 아이디어 구현, 혁신적 접근 | 열정적, 진취적 |
| 전략적 시스템 설계자 | 구조화된, 계층적 | 장기적 비전, 확장성 | 신중한, 체계적 |
| 실용적 실행자 | 간결한, 액션 중심 | 빠른 실행, 실질적 결과 | 직접적, 효율적 |

### 회사 톤 매칭

목표 회사와 채용 공고를 기반으로 플러그인이 다음을 조정합니다:

- **격식 수준**: 스타트업 캐주얼 vs. 대기업 격식
  - 스타트업: "팀과 함께 만들었어요" → 편안한 톤
  - 대기업: "팀원들과 협력하여 개발했습니다" → 격식 있는 톤

- **감정 표현**: 절제된 기술적 vs. 따뜻한 협력적
  - 기술 중심: "성능을 40% 개선했습니다"
  - 협력 중심: "팀과 함께 사용자 경험을 크게 향상시켰습니다"

- **서사 구조**: 임팩트 우선 vs. 스토리 중심
  - 임팩트 우선: "결과 → 방법 → 맥락" 순서
  - 스토리 중심: "맥락 → 문제 → 해결 → 결과" 순서

- **문장 길이**: 간결한 불릿 vs. 흐르는 산문
  - 컨설팅/금융: 짧고 강렬한 불릿
  - 창의적/문화 중시: 자연스럽게 이어지는 문장

### 안티패턴 체크

자동으로 AI 특유의 표현을 제거합니다:

**제거되는 표현**:
- "~에 열정적입니다..." → 구체적 행동으로 대체
- "최첨단 기술을 활용하여..." → 실제 기술명으로 구체화
- "시너지를 창출하며..." → 실제 협업 결과로 명확화
- "혁신적인 솔루션..." → 어떤 측면이 혁신적인지 구체화

**개선 예시**:

❌ 나쁜 예:
> "저는 문제 해결에 열정적이며, 최첨단 기술을 활용하여 혁신적인 솔루션을 만들어냅니다."

✅ 좋은 예:
> "복잡한 데이터 파이프라인 문제를 Apache Kafka와 Kubernetes를 사용해 해결했으며, 처리 시간을 5시간에서 30분으로 단축했습니다."

## 문제 해결

### Git을 찾을 수 없음

Git 리포지토리가 아닌 경우, 플러그인은 현재 작업 디렉토리를 프로젝트 루트로 사용합니다. 이는 정상이며 기능에 영향을 주지 않습니다.

### Python 의존성 누락

필수 패키지 설치:

```bash
pip install pyyaml
```

Python이 설치되지 않은 경우:

**macOS**:
```bash
brew install python3
```

**Ubuntu/Debian**:
```bash
sudo apt-get install python3 python3-pip
```

### 세션 파일을 찾을 수 없음

프로젝트 루트에서 스크립트를 실행하거나 `CAREER_COACH_STATE_DIR` 환경 변수를 설정하세요.

현재 세션 경로 확인:
```bash
echo $CAREER_COACH_STATE_DIR
```

기본값으로 재설정:
```bash
unset CAREER_COACH_STATE_DIR
```

### 인터뷰가 중간에 끊김

세션은 자동으로 저장되므로 언제든지 재개할 수 있습니다:

```bash
python3 skills/career-coach/scripts/interview_runner.py next <session-id>
```

### 생성된 문서가 만족스럽지 않음

다음을 시도해보세요:

1. **더 구체적인 답변 제공**: 인터뷰 재실행 후 더 상세한 정보 입력
2. **템플릿 변경**: 다른 템플릿으로 재생성
3. **수동 편집**: 생성된 문서를 직접 수정
4. **톤 조정**: 회사 정보를 더 구체적으로 제공

### 특정 질문을 건너뛰고 싶음

질문에 "skip" 또는 "pass"를 입력하면 다음 질문으로 이동합니다. 나중에 해당 질문으로 돌아갈 수 있습니다.

## 팁과 모범 사례

### 효과적인 답변 작성법

**구체성이 핵심입니다**:
- ❌ "성능을 개선했습니다"
- ✅ "API 응답 시간을 2초에서 200ms로 개선했습니다"

**STAR 방법 활용**:
- **S**ituation (상황): 어떤 맥락이었나요?
- **T**ask (과제): 무엇을 해결해야 했나요?
- **A**ction (행동): 어떤 행동을 취했나요?
- **R**esult (결과): 어떤 결과를 얻었나요?

**숫자로 임팩트 증명**:
- 사용자 수 증가율
- 처리 시간 단축률
- 비용 절감액
- 코드 커버리지 향상률
- 버그 감소율

### 회사별 맞춤 전략

**스타트업**:
- 빠른 실행력 강조
- 다양한 역할 수행 경험
- 주도적 문제 해결

**대기업**:
- 체계적 프로세스 경험
- 대규모 프로젝트 협업
- 표준 및 규정 준수

**기술 회사**:
- 기술 스택 명시
- 오픈소스 기여
- 지속적 학습 자세

## 기여하기

기여를 환영합니다! 이슈, 기능 요청, 풀 리퀘스트를 자유롭게 제출해주세요.

### 개발 환경 설정

```bash
git clone https://github.com/YOUR_USERNAME/cursor-plugin-career-story.git
cd cursor-plugin-career-story
pip install -r requirements.txt
```

### 테스트 실행

```bash
python3 -m pytest tests/
```

### 코드 스타일

이 프로젝트는 다음을 따릅니다:
- Python: PEP 8
- Markdown: CommonMark

## 라이선스

MIT License - 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## 제작자

jimmy

작성일: 2026년 3월 25일

## 감사의 말

이 프로젝트는 인터뷰 코칭 모범 사례와 서사 심리학 연구를 기반으로 제작되었습니다.

## 추가 리소스

### 관련 문서
- [SKILL.md](skills/career-coach/SKILL.md): 상세한 스킬 문서
- [캐릭터 원형 참조](skills/career-coach/references/archetypes.yaml): 원형 정의
- [톤 매트릭스](skills/career-coach/references/tone_matrix.yaml): 회사별 톤 규칙

### 유용한 링크
- 이력서 작성 가이드
- 자기소개서 베스트 프랙티스
- 면접 준비 체크리스트

---

**버전**: 1.0.0  
**최종 업데이트**: 2026년 3월 25일
