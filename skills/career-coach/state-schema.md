# 세션 상태 스키마

career-story 스킬이 실제로 사용하는 YAML 상태 구조입니다.

## 파일 위치

`.cursor/project/state/career-sessions/{session-id}.yaml`

최종 문서 출력 위치:

`.cursor/project/output/career-story/{session-id}/`

운영 규칙:

- 세션 YAML과 최종 이력서/자소서는 스킬 폴더 안이 아니라 `.cursor/project/state/`, `.cursor/project/output/` 아래에만 둡니다.
- 스킬 폴더 내부 임시 파일은 `tmp/`, `scratch/`, `debug/`만 사용합니다.
- 스크립트에서 경로를 직접 하드코딩하지 말고 `scripts/storage_paths.py`를 사용합니다.

## 스키마

```yaml
session_id: string
status: string  # draft | in_progress | review | completed
created_at: string
last_updated: string

metadata:
  name: string
  headline: string
  contact:
    email: string
    phone: string
    github: string
    linkedin: string
    portfolio: string
    blog: string
  target_company: string
  target_position: string
  document_types: array[string]  # ["resume"], ["coverletter"], ["both"]
  career_level: string

progress:
  completed_steps: array[string]
  current_step: string
  roadmap_shown: boolean
  pending_questions:
    - id: string
      kind: string  # single | group
      step: string
      stage_label: string
      prompt: string
      interviewer_message: string
      how_to_answer: string
      example: string
      why: string
      fields:
        - label: string
          path: string
      progress:
        completed: integer
        total: integer
        percentage: integer
      encouragement: string

persona:
  archetype_name: string
  primary:
    type: string
    name: string
    percentage: float
  secondary:
    type: string
    name: string
    percentage: float
  is_hybrid: boolean
  core_traits: array[object]
  evidence_snippets: array[string]
  working_style:
    approach: string
    routine: string
    stress_response: string
  voice:
    sentence_patterns: array[string]
    metaphors: array[string]
    avoids: array[string]
  values:
    primary: string
    secondary: array[string]
  emotional_arc: string
  style_rules:
    resume_focus: string
    coverletter_focus: string
    sentence_rhythm: string
    allowed_emotion: string
    narrative_order: array[string]
    avoid: array[string]
  approved: boolean

experiences:
  - project: string
    role: string
    period: string
    company: string
    motivation: string
    challenge: string
    emotion: string
    solution: string
    relationships: string
    growth: string
    quirks: string
    impact: string
    tech_stack: array[string]

values:
  top_three: array[string]
  good_work_definition: string
  team_role_preference: string
  proudest_moment: string
  regret_and_learning: string

working_style:
  problem_reaction: string
  routine_habits: string
  stress_coping: string
  decision_factors: string
  peer_description: string

motivation_profile:
  why_company: string
  why_position: string
  matching_points: array[string]
  desired_problems: string

profile:
  education:
    - school: string
      major: string
      period: string
  skills:
    languages: array[string]
    frameworks: array[string]
    tools: array[string]
  certifications: array[string]
  open_source: array[string]

target_analysis:
  company_type: string
  company_culture: string
  jd_content: string
  jd_keywords: array[string]
  desired_tone: string
  tone_adjustments:
    formality: float
    emotion_display: float
    structure: string
    sentence_length: string

documents:
  resume_path: string
  coverletter_path: string
  sections:
    summary: string
    experiences: string
    motivation: string
    closing: string
```

## 필수 정합성 규칙

1. 템플릿이 요구하는 값은 반드시 이 스키마 어딘가에 존재해야 합니다.
2. 경험 객체는 `project`, `company`, `impact`, `tech_stack`를 가능한 한 채웁니다.
3. 자소서 품질을 위해 `motivation_profile`은 비워 두지 않습니다.
4. 생성 결과 경로는 `documents.resume_path`, `documents.coverletter_path`에 저장합니다.
5. 과거 세션의 `title/background/collaboration/habit` 키는 렌더링 전에 `project/motivation/relationships/quirks`로 정규화합니다.
6. 페르소나는 `archetype_name`만 저장하지 말고 `primary`, `secondary`, `evidence_snippets`, `style_rules`까지 함께 저장합니다.

## 현재 구현 기준 스크립트

- 초기 상태 생성: [save_session.py](/Users/jimmy/Desktop/PlanStudio/.cursor/skills/career-story/scripts/save_session.py)
- 세션 초기화: [init_session.py](/Users/jimmy/Desktop/PlanStudio/.cursor/skills/career-story/scripts/init_session.py)
- 문서 렌더링: [document_renderer.py](/Users/jimmy/Desktop/PlanStudio/.cursor/skills/career-story/scripts/document_renderer.py)
