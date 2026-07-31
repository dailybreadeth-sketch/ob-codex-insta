# osdn_codex Codex 지식 운영 시스템 설계

- 상태: 승인됨
- 작성일: 2026-07-31
- 대상 볼트: `/Users/hejjoon/Workspace/osdn_codex`
- 중심 실행 환경: Codex 데스크톱 앱 + Codex CLI
- 설계 철학: `easy + light + fast + visible`

## 1. 목적

`osdn_codex` Obsidian Vault를 지속 가능한 지식, 프로젝트 작업물, 운영 규칙의 유일한 진실 공급원(SSOT)으로 사용한다. Codex는 현재 프로젝트의 작은 지도와 승인된 사실부터 읽고, 필요한 경우에만 원자노트와 공통 Wiki로 검색 범위를 넓힌다.

시스템은 다음 네 가지 성질을 가져야 한다.

1. **Easy**: 정보의 저장 위치와 다음 행동을 쉽게 알 수 있다.
2. **Light**: 시작할 때는 작은 지도와 불변 규칙만 컨텍스트에 넣는다.
3. **Fast**: 제목, 태그, 링크, 경량 인덱스로 후보를 찾고 필요한 문서만 읽는다.
4. **Visible**: 중요한 변경의 이유, 근거, 승인, 결과를 감사 로그와 Git에서 확인할 수 있다.

SSOT는 모든 데이터가 반드시 한 파일에 있다는 뜻이 아니다. 각 정보 유형마다 권위 있는 원본을 하나만 둔다는 뜻이다.

- 프로젝트의 승인된 사실과 결정: 프로젝트 `ssot/`
- 여러 프로젝트가 공유하는 개념과 엔티티: `wiki/`
- 코드와 실제 작업물: 프로젝트 `work/`
- 전달 가능한 결과물: 프로젝트 `outputs/`
- 시스템 규칙: 루트 `AGENTS.md`, `.codex/config.toml`, `system/`
- 변경 이유와 승인 결과: 프로젝트 또는 시스템 `audit/`

비밀번호, API 키, 인증 토큰은 지식 SSOT의 예외다. 볼트에 저장하지 않고 운영체제 보안 저장소나 환경 변수로 관리한다.

## 2. 확정된 설계 결정

1. Codex 데스크톱 앱과 Codex CLI를 함께 사용한다.
2. 앱은 기획, 대화, 검토, 진행 관제를 담당한다.
3. CLI는 프로젝트 진입, 반복 실행, 검증, 자동화를 담당한다.
4. 볼트는 하나의 Git 저장소이며 프로젝트 작업물도 `projects/` 안에 둔다.
5. 의존성, 빌드 결과, 캐시, 대용량 임시 파일처럼 재생성 가능한 파일은 원본에서 제외한다.
6. 시스템은 얇은 공통 코어와 독립 프로젝트 캡슐로 구성한다.
7. Markdown이 지식의 원본이며 검색 인덱스는 다시 만들 수 있는 파생물이다.
8. 기본 검색 범위는 현재 프로젝트다.
9. 사용자가 명시적으로 요청할 때만 Wiki와 다른 프로젝트로 범위를 확장한다.
10. SSOT와 시스템 규칙은 사용자 승인 후에만 변경한다.
11. 의미 있는 상태 변경은 자동으로 기록하되 전체 대화와 긴 출력은 저장하지 않는다.
12. V1 RAG는 파일명, 제목, 태그, Obsidian 링크, `rg` 검색을 사용한다.
13. 벡터 데이터베이스와 임베딩은 검색 품질 부족이 측정된 뒤 별도 설계한다.
14. 프로젝트별 안전 설정은 공통 정책을 약화할 수 없다.
15. 프로젝트별 차이는 `AGENTS.md`, `PROJECT.md`, 프로젝트 `.codex/config.toml`, 전용 Skill로 표현한다.

## 3. 시스템 아키텍처

시스템은 세 영역으로 나눈다.

### 3.1 System

Codex의 공통 행동 규칙, 안전 설정, 정책, 템플릿, 검증 도구를 관리한다. 항상 로딩하는 규칙은 작게 유지하고 긴 절차는 필요할 때만 Skill로 읽는다.

### 3.2 Projects

현재 작업의 기본 컨텍스트다. 각 프로젝트는 지식, 근거, 작업물, 결과물, Codex 지침, 전용 Skill, 감사 로그를 포함하는 독립 캡슐이다.

### 3.3 Wiki

여러 프로젝트가 공유하는 개념, 사람·회사·제품 같은 엔티티, 공통 출처를 저장한다. 프로젝트에 답이 없거나 공통 지식이 필요할 때만 검색한다.

## 4. 폴더 구조

```text
osdn_codex/
├── AGENTS.md
├── .codex/
│   └── config.toml
├── .agents/
│   └── skills/
├── bin/
│   └── osdn
├── system/
│   ├── policies/
│   ├── templates/
│   ├── scripts/
│   ├── tests/
│   └── audit/
├── wiki/
│   ├── INDEX.md
│   ├── concepts/
│   ├── entities/
│   └── sources/
└── projects/
    ├── _template/
    └── project-a/
        ├── AGENTS.md
        ├── PROJECT.md
        ├── inbox/
        ├── ssot/
        ├── notes/
        ├── sources/
        ├── work/
        ├── outputs/
        ├── .codex/
        │   └── config.toml
        ├── .agents/
        │   └── skills/
        ├── audit/
        └── .index/
```

### 4.1 폴더 계약

| 위치 | 단일 책임 | 주요 로딩 시점 |
|---|---|---|
| `/AGENTS.md` | 볼트 헌법, Context Ladder, 승인 경계 | Codex 시작 시 |
| `/.codex/config.toml` | 공통 sandbox, 승인, Hook, MCP 기본값 | Codex 실행 시 |
| `/.agents/skills/` | 모든 프로젝트에서 재사용하는 절차 | 관련 작업에서만 |
| `/bin/osdn` | 프로젝트 선택, 검증, Codex CLI 실행 | CLI 프로젝트 진입 시 |
| `/system/policies/` | SSOT, 검색, 감사, 보안 상세 정책 | 관련 Skill 실행 시 |
| `/system/templates/` | 프로젝트, 원자노트, SSOT 원형 | 생성 작업 시 |
| `/system/scripts/` | 검색, 인덱스, 감사, 검증 도구 | Skill·Hook 실행 시 |
| `/system/tests/` | 시스템 정책과 도구의 자동 테스트 | 검증 시 |
| `/system/audit/` | 프로젝트에 속하지 않는 시스템 활동 | 시스템 변경 시 |
| `/wiki/INDEX.md` | 공유 지식의 작은 지도 | Wiki 검색 진입 시 |
| `/wiki/concepts/` | 여러 프로젝트가 공유하는 개념 원자노트 | 필요할 때 |
| `/wiki/entities/` | 사람, 회사, 제품 등 공유 엔티티 | 필요할 때 |
| `/wiki/sources/` | 여러 프로젝트가 공유하는 근거 | 필요할 때 |
| `/projects/<id>/AGENTS.md` | 해당 프로젝트의 행동 규칙 | 프로젝트 작업 시 |
| `/projects/<id>/PROJECT.md` | 목표, 상태, 핵심 링크, 검증 명령 | 프로젝트 진입 시 |
| `/projects/<id>/inbox/` | 아직 분류하지 않은 입력 | 수집·정리 시 |
| `/projects/<id>/ssot/` | 승인된 현재 사실, 결정, 기준 | 관련 질문·변경 시 |
| `/projects/<id>/notes/` | 프로젝트 범위의 원자노트 | SSOT만으로 부족할 때 |
| `/projects/<id>/sources/` | 인터뷰, 문서, URL 등 근거 자료 | 근거 확인 시 |
| `/projects/<id>/work/` | 코드, 초안, 실제 작업물 | 프로젝트 수행 시 |
| `/projects/<id>/outputs/` | 검토·전달 가능한 최종 산출물 | 검토·전달 시 |
| `/projects/<id>/.codex/config.toml` | 프로젝트별 모델·검색·도구 활성화 설정 | 해당 프로젝트에서 Codex 실행 시 |
| `/projects/<id>/.agents/skills/` | 프로젝트 전용 반복 절차 | 관련 작업에서만 |
| `/projects/<id>/audit/` | 프로젝트의 의미 있는 상태 변경 | 변경 발생 시 |
| `/projects/<id>/.index/` | 다시 만들 수 있는 검색 캐시 | 검색 시 |

`PROJECT.yaml`과 `INDEX.md`를 별도로 만들지 않는다. 프로젝트 제어 정보는 `PROJECT.md`의 YAML frontmatter와 본문에 함께 둔다. 기계용 메타데이터와 사람·LLM용 지도를 한 파일에 유지하여 중복과 드리프트를 줄인다.

## 5. 프로젝트 캡슐 계약

### 5.1 `PROJECT.md`

`PROJECT.md`는 프로젝트의 현재 상태를 빠르게 파악하는 작은 제어판이다.

```yaml
---
id: project-a
status: active
type: software
updated: 2026-07-31
default_search_scope: project
active_skills:
  - vault-search
validation:
  - "./scripts/test"
---
```

본문에는 다음만 둔다.

- 목적과 완료 기준
- 현재 상태와 다음 행동
- 핵심 SSOT 링크
- 주요 원자노트와 출처 링크
- 활성 프로젝트 Skill 이름과 한 줄 설명
- 검증 명령과 산출물 위치

장문의 배경, 전체 작업 기록, 긴 절차는 넣지 않는다.

V1에서 기계가 해석하는 프로젝트 메타데이터는 `id`, `status`, `type`, `updated`, `default_search_scope`, `active_skills`, `validation`으로 제한한다. `default_search_scope`에 허용되는 값은 `project`뿐이며 전역 검색은 사용자의 실행 중 명시적 요청으로만 활성화한다. Codex 런타임 설정은 `PROJECT.md`에 중복하지 않고 프로젝트 `.codex/config.toml`에 둔다. 정의되지 않은 메타데이터 키는 실행하거나 추측하지 않고 `vault-doctor` 오류로 보고한다.

### 5.2 프로젝트 `AGENTS.md`

프로젝트에만 적용되는 다음 정보를 둔다.

- 목적과 금지 범위
- 프로젝트 내부 경로 계약
- 코드·문서 작성 규칙
- 검증 명령
- 프로젝트 고유 승인 조건
- 관련 Skill을 사용해야 하는 조건

루트 규칙을 복사하지 않고 프로젝트 차이만 기술한다. 루트와 프로젝트 `AGENTS.md`의 실제 목표는 필요한 내용만 남기는 것이며, 각각 200줄을 상한으로 삼는다.

### 5.3 작업물과 산출물

- `work/`는 수정 중인 코드, 초안, 실제 프로젝트 파일의 원본이다.
- `outputs/`는 검토 또는 전달할 준비가 된 결과물이다.
- 동일 파일을 두 폴더에 복사하지 않는다.
- 결과물을 `outputs/`로 승격할 때 원본 경로와 검증 결과를 기록한다.
- `node_modules/`, 가상환경, 빌드 캐시, 렌더 캐시 같은 파생물은 Git과 Obsidian 검색에서 제외한다.

## 6. Codex 제어 계층

### 6.1 루트 `AGENTS.md`

항상 알아야 하는 짧고 안정적인 규칙만 둔다.

- 볼트의 세 영역과 현재 프로젝트 우선 원칙
- Context Ladder
- SSOT와 시스템 변경 승인 원칙
- 감사 기록 원칙
- 비밀정보 금지
- Skill 사용 지침
- 검증과 Git 체크포인트 원칙

긴 체크리스트, 작업별 세부 절차, 많은 예시는 넣지 않는다.

### 6.2 Codex Skills

반복되는 여러 단계의 절차는 `.agents/skills/<name>/SKILL.md`로 분리한다. Skill은 관련 작업에서만 로딩되므로 시작 컨텍스트를 가볍게 유지할 수 있다.

V1 공통 Skill:

| Skill | 책임 |
|---|---|
| `project-new` | 템플릿에서 새 프로젝트 캡슐을 생성하고 필수 값을 채운다. |
| `project-enter` | 현재 프로젝트의 `PROJECT.md`와 최소 필수 컨텍스트를 로딩한다. |
| `vault-search` | Context Ladder를 따라 검색하고 근거 경로를 반환한다. |
| `note-promote` | 초안과 SSOT의 차이를 보여주고 승인 후 반영한다. |
| `vault-doctor` | 구조, 메타데이터, 링크, 정책, Skill, 감사 로그를 검사한다. |

프로젝트 전용 Skill은 해당 프로젝트 폴더에만 둔다. 두 개 이상의 프로젝트에서 실제로 반복되고 인터페이스가 안정된 뒤에만 루트 공통 Skill로 승격한다.

### 6.3 루트와 프로젝트 `.codex/config.toml`

Codex는 저장소 루트부터 현재 작업 폴더까지 모든 `.codex/config.toml`을 순서대로 읽으며, 현재 작업 폴더에 가까운 설정을 우선한다. 이 네이티브 계층을 사용하고 별도 설정 변환기를 만들지 않는다.

볼트 루트 설정은 공통 불변 안전 규칙을 담당한다.

- `workspace-write` 기본 sandbox
- 위험 작업 승인 정책
- 공통 Hooks
- 허용된 MCP 서버
- 안정화된 공통 기능 플래그
- Codex Memories 비활성화

프로젝트 설정은 프로젝트별 모델·추론 수준, 웹 검색, Skill 활성화, 루트에 등록된 MCP의 도구 범위를 맞춤화한다.

- `model`
- `model_reasoning_effort`
- `tools.web_search`
- `skills.config`
- 루트에 등록된 `mcp_servers.<id>`의 활성화와 도구 allow/deny 목록

프로젝트 설정은 다음을 정의하거나 변경할 수 없다.

- `sandbox_mode`, `approval_policy`, `sandbox_workspace_write.*`
- Hook 정의
- 새 MCP 서버의 URL, command, 인증, 환경 변수
- 모델 공급자와 인증
- telemetry와 사용자 홈 경로

`vault-doctor`는 프로젝트 설정이 이 경계를 넘거나 공통 안전 규칙을 약화하면 실패한다. 프로젝트 로컬 설정과 Hook은 저장소가 Codex에서 신뢰된 경우에만 로딩되므로, 초기 설치 검증에서 trust 상태를 확인한다.

프로젝트별 지식과 작업 규칙은 사용자 홈의 별도 Codex 프로필에 복사하지 않는다. 볼트 안의 `AGENTS.md`, `PROJECT.md`, 프로젝트 `.codex/config.toml`, Skill이 원본이다.

### 6.4 Hooks

Hooks는 다음을 담당한다.

- 보호 경로 쓰기 전 승인 상태 확인
- 파일 생성·수정·이동·삭제 결과 기록
- 검증 결과와 실패 기록
- 비밀정보가 감사 로그에 들어가지 않도록 축약·제거

Hook만으로 안전을 보장하지 않는다. sandbox, Codex 승인 정책, 경로 기반 Hook, Skill 절차를 함께 사용한다.

감사 로거 자신의 append는 다시 감사 이벤트로 기록하지 않는다. 이 예외는 재귀 방지에만 적용한다.

### 6.5 MCP와 Plugins

- MCP는 실시간 외부 데이터 또는 외부 작업이 필요한 경우에만 연결한다.
- 인증 정보와 비밀 키는 볼트에 저장하지 않는다.
- 단순 반복 절차는 Skill로 구현한다.
- 여러 저장소에 배포할 Skill, MCP, Hook, 자산 묶음이 생길 때만 Plugin으로 발전시킨다.
- V1에는 사용자 정의 Plugin 제작을 포함하지 않는다.

## 7. 앱과 CLI 운영 모델

### 7.1 Codex 데스크톱 앱

앱은 다음에 사용한다.

- 목표 구체화와 설계
- 여러 파일과 결과물 검토
- 진행 상황과 승인 요청 확인
- 긴 작업의 관제
- 프로젝트별 작업 대화 관리

프로젝트 폴더를 작업 루트로 선택한다. 하나의 작업은 가능한 한 하나의 프로젝트와 하나의 목표에 연결한다.

앱의 대화와 작업 기록은 편리한 인터페이스이지 지식 SSOT가 아니다. 세션을 넘어 유지해야 하는 결정과 발견은 승인 후 프로젝트 SSOT, 원자노트, `PROJECT.md`, 감사 로그 중 적절한 위치에 기록한다.

### 7.2 Codex CLI

사용자는 볼트 루트에서 다음처럼 프로젝트 실행기를 사용한다.

```sh
./bin/osdn project-a
```

실행기는 다음 순서로 동작한다.

1. 프로젝트 ID 형식을 검증한다.
2. 프로젝트 폴더와 필수 파일의 존재를 확인한다.
3. `vault-doctor`의 빠른 프로젝트 진입 검사를 실행한다.
4. `codex -C projects/project-a ...` 형태로 Codex를 시작한다.

2026-07-31 로컬 검증 환경의 Codex CLI `0.146.0`은 `-C/--cd`, `-c/--config`, `--profile`, `--sandbox`, `--ask-for-approval`을 제공한다. 구현 시 설치된 Codex 버전에서 필요한 옵션과 설정 키를 다시 검증하고, 지원하지 않는 값은 조용히 무시하지 않고 실패시킨다.

### 7.3 앱·CLI 일관성

- 지식과 절차의 원본은 항상 볼트 안에 있다.
- 앱과 CLI는 같은 루트·프로젝트 `AGENTS.md`와 Skill을 사용한다.
- 공통 안전 설정은 루트 `.codex/config.toml`에서 관리한다.
- 프로젝트별 런타임 차이는 프로젝트 `.codex/config.toml`에서 관리한다.
- 앱과 CLI는 Codex의 동일한 프로젝트 설정 계층을 사용한다.
- 앱과 CLI가 서로 다른 결론을 내면 승인된 SSOT와 Git 이력을 기준으로 해결한다.

## 8. Context Ladder와 경량 RAG

Codex는 낮은 단계에서 충분한 근거를 찾으면 검색을 멈춘다.

1. 루트와 프로젝트 `AGENTS.md`: 행동 규칙만 읽는다.
2. 프로젝트 `PROJECT.md`: 목표, 현재 상태, 핵심 링크를 읽는다.
3. 관련 프로젝트 SSOT 1~3개: 승인된 현재 사실을 확인한다.
4. 관련 프로젝트 원자노트와 출처 3~5개: 근거와 맥락이 부족할 때 읽는다.
5. 공유 Wiki: 프로젝트 안에 답이 없거나 공통 개념이 필요할 때 검색한다.
6. 다른 프로젝트: 사용자가 명시적으로 요청했을 때만 검색한다.

검색 규칙:

- 폴더 전체를 컨텍스트에 넣지 않는다.
- 먼저 파일명, 제목, 태그, `PROJECT.md`, `wiki/INDEX.md`, 경량 메타데이터 인덱스로 후보를 찾는다.
- 후보 문서만 열고 충분한 근거가 모이면 중단한다.
- 답변과 결과에는 사용한 주요 SSOT, 노트, 출처 경로를 표시한다.
- 검색 캐시가 없거나 손상되면 `rg`로 폴백하고 Markdown 원본에서 캐시를 재생성한다.

기본값은 현재 프로젝트 모드다. 사용자가 “전체 볼트에서”, “공유 Wiki에서”, “다른 프로젝트도 포함해서”라고 명시할 때만 전역 모드로 확장한다.

전역 모드에서도 현재 프로젝트, Wiki, 다른 프로젝트 순으로 검색한다.

## 9. 지식 생명주기

새 정보가 지식으로 정착하는 과정:

1. **수집**: 원문, 생각, 링크를 `inbox/`에 저장한다.
2. **분류**: 사실, 아이디어, 할 일, 근거 자료를 구분한다.
3. **원자화**: 노트 하나에 핵심 주장이나 개념 하나만 남긴다.
4. **근거 연결**: 프로젝트 또는 Wiki `sources/`의 원본을 연결한다.
5. **비교**: 기존 SSOT와 비교하고 변경 전후를 보여준다.
6. **승인**: 사용자는 승인, 수정, 보류 중 하나를 선택한다.
7. **반영**: 명시적 승인 후에만 SSOT를 생성하거나 수정한다.
8. **기록**: 변경 결과와 승인 정보를 감사 로그에 남긴다.
9. **공통화**: 여러 프로젝트에서 재사용할 가치가 확인되면 Wiki로 승격하고 기존 위치에서는 링크한다.

### 9.1 원자노트 최소 메타데이터

```yaml
---
type: note
status: draft
tags: [customer, onboarding]
sources:
  - "[[interview-001]]"
updated: 2026-07-31
---
```

- `type`: `note`
- `status`: `draft` 또는 `verified`
- `tags`: 검색 후보를 좁히는 최소 태그
- `sources`: 근거 노트 또는 URL
- `updated`: 마지막 내용 변경일

프로젝트와 Wiki의 범위는 폴더 위치로 표현하므로 별도의 `scope` 필드를 두지 않는다.

### 9.2 SSOT 최소 메타데이터

```yaml
---
type: ssot
status: approved
last_verified: 2026-07-31
sources:
  - "[[interview-001]]"
---
```

- `type`: `ssot`
- `status`: `approved`
- `last_verified`: 사용자가 마지막으로 사실을 확인한 날짜
- `sources`: 승인 판단에 사용한 근거

근거가 없으면 원자노트는 `draft`로 저장할 수 있지만 SSOT로 승격할 수 없다.

### 9.3 권위 우선순위

일반적인 프로젝트 질문의 권위 순서:

```text
승인된 프로젝트 SSOT
  > 검증된 프로젝트 원자노트
  > 초안 프로젝트 원자노트
  > 공통 Wiki
  > 다른 프로젝트의 지식
```

공통 개념과 엔티티는 Wiki가 원본이며 프로젝트에서는 링크만 한다.

새 정보와 기존 SSOT가 다르면 자동으로 덮어쓰지 않는다. 기존 값, 새 값, 근거, 제안 변경안을 나란히 보여주고 사용자의 선택을 기다린다.

## 10. 승인과 권한

V1 권한 경계:

| 대상 | 기본 동작 |
|---|---|
| `inbox/`, `notes/`, `sources/` | 변경 요약 후 자동 작성 가능 |
| `work/`, `outputs/` | 프로젝트 작업 범위 안에서 자동 작성 가능 |
| `ssot/` | 변경 전후와 근거를 제시하고 사용자 승인 후 수정 |
| 루트·프로젝트 `AGENTS.md` | 영향 범위를 제시하고 사용자 승인 후 수정 |
| `system/`, `.codex/`, 공통 Skill | 시스템 영향을 제시하고 사용자 승인 후 수정 |
| 삭제, 대량 이동 | 정확한 대상 목록을 확인하고 별도 승인 |
| 외부 전송, MCP 쓰기, Git push | 항상 별도 승인 |
| `.index/` 재생성, 테스트 | 자동 허용 |

추가 원칙:

1. 읽기와 검색은 기본적으로 허용하되 비밀 파일은 제외한다.
2. 사용자가 거절하거나 응답하지 않으면 보호 경로 변경을 실행하지 않는다.
3. 권한 우회 모드는 사용하지 않는다.
4. 프로젝트별 설정은 공통 안전 규칙을 약화할 수 없다.
5. 자연어 지침만으로 보호하지 않고 Codex 설정과 Hook으로 중요한 경로에 추가 확인을 요구한다.

## 11. 감사 로그

### 11.1 저장 위치

- 프로젝트 활동: `projects/<id>/audit/YYYY-MM.jsonl`
- 프로젝트에 속하지 않는 시스템 활동: `system/audit/YYYY-MM.jsonl`

JSONL은 이벤트 하나를 한 줄에 저장한다. 기존 줄은 수정하지 않는 append-only 형식으로 운용한다.

### 11.2 이벤트 예시

```json
{"time":"2026-07-31T16:20:00+09:00","project":"project-a","action":"ssot.update","target":"ssot/customer.md","summary":"승인된 고객 문제 반영","sources":["notes/interview-001.md"],"approval":"user","result":"success"}
```

필수 필드:

- `time`
- `project`
- `action`
- `summary`
- `result`

선택 필드:

- `target`
- `sources`
- `approval`
- `validation`
- `commit`

### 11.3 기록 대상

- 파일 생성, 수정, 이동, 삭제
- SSOT와 시스템 규칙 변경 제안 및 승인 결과
- 작업에서 사용한 핵심 근거 문서 경로
- 테스트와 검증 결과
- 명령 실패와 권한 거부
- Git 체크포인트

### 11.4 기록하지 않는 대상

- 전체 대화 원문
- 파일 전체 본문
- 긴 명령 출력
- 단순 읽기와 반복 검색
- 비밀번호, 토큰, API 키

프로젝트별 감사 로그가 원본이다. 전체 활동을 한 파일에 다시 복사하지 않는다. 전체 현황이 필요하면 프로젝트 로그를 읽어 계산한다.

## 12. Git 이력

Git은 파일 내용이 실제로 어떻게 바뀌었는지 비교하고 복구하는 수단이다.

- 작은 편집마다 자동 커밋하지 않는다.
- 사용자가 승인한 의미 있는 작업 단위로 체크포인트 커밋을 만든다.
- 커밋 전에 `vault-doctor`를 실행한다.
- 검사 실패 시 커밋하지 않고 문제 파일과 해결 방법을 보여준다.
- 원격 저장소 연결과 자동 push는 V1 범위에서 제외한다.

감사 로그는 “무슨 일이 왜 있었는가”를 설명하고, Git은 “파일이 어떻게 바뀌었는가”를 보여준다.

## 13. 오류 처리

| 상황 | 처리 |
|---|---|
| SSOT 충돌 | 변경 중단, 기존 값·새 값·근거를 비교하여 사용자 선택 요청 |
| 출처 부족 | 원자노트는 `draft`로 저장 가능, SSOT 승격 차단 |
| 감사 로그 실패 | 읽기는 경고와 함께 가능, 모든 쓰기는 복구 전까지 차단 |
| 검색 인덱스 손상 | Markdown 원본을 유지하고 인덱스를 재생성 |
| 깨진 Obsidian 링크 | 검증 실패, 문제 경로와 후보 대상 표시 |
| 권한 거부 | 해당 작업 중단 후 거부 이벤트 기록 |
| 검증 도구 오류 | 원본을 변경하지 않고 오류와 수동 점검법 표시 |
| 비밀값 발견 | 본문과 로그에 복사하지 않고 경로와 검출 유형만 경고 |
| 지원하지 않는 Codex 설정 | 조용히 무시하지 않고 실행 또는 검증 실패 |

읽기 실패를 쓰기로 만회하거나 불확실한 값을 추측하여 SSOT에 넣지 않는다.

## 14. 검증

공통 `vault-doctor` Skill은 결정론적 스크립트를 실행하여 다음을 검사한다.

1. **structure**: 필수 폴더, `AGENTS.md`, `PROJECT.md`, 설정 파일 존재
2. **metadata**: 노트, SSOT, 프로젝트 frontmatter 형식
3. **links**: 해석할 수 없는 Obsidian Wiki 링크
4. **policy**: 승인 경계, sandbox, 위험 권한 비활성화
5. **skills**: `SKILL.md` 형식, 이름 충돌, 공통 규칙 복제
6. **audit**: JSONL 파싱, 필수 필드, append 대상 쓰기 가능 여부
7. **index**: 삭제 후 Markdown에서 동일한 인덱스 재생성
8. **secrets**: Git 추적 파일의 의심스러운 비밀값
9. **git**: 제외 규칙과 현재 변경 상태

테스트 유형:

- 정상 프로젝트 템플릿이 모든 검사를 통과하는 테스트
- 앱과 CLI 작업 루트에서 루트·프로젝트 지침이 모두 적용되는 스모크 테스트
- 앱과 CLI 작업 루트에서 루트·프로젝트 `.codex/config.toml`이 계층적으로 적용되는 스모크 테스트
- 필수 메타데이터 누락을 검출하는 테스트
- 깨진 링크를 검출하는 테스트
- 잘못된 JSONL을 검출하는 테스트
- SSOT와 시스템 변경이 승인 경로를 거치는지 확인하는 정책 테스트
- 현재 프로젝트 검색이 Wiki와 다른 프로젝트보다 먼저 수행되는 테스트
- 손상되거나 삭제된 인덱스를 동일하게 재생성하는 테스트
- 감사 로그 장애 시 쓰기가 차단되는 테스트
- 비밀값이 로그에서 제거되는 테스트
- 프로젝트 설정이 sandbox·승인·Hook·새 MCP 정의를 변경하면 실패하는 테스트

## 15. V1 구축 순서

### 단계 1: 기초 골격

- 루트 `AGENTS.md`
- 공통 `.codex/config.toml`과 프로젝트 설정 템플릿
- System, Wiki, Projects 폴더
- 프로젝트 템플릿
- 프로젝트 실행기 `bin/osdn`
- Git 제외 규칙

### 단계 2: 지식 흐름

- `PROJECT.md`, 원자노트, SSOT 템플릿
- `project-new`, `project-enter`, `vault-search`
- 경량 메타데이터 인덱스와 `rg` 폴백
- `note-promote`

### 단계 3: 안전과 투명성

- 보호 경로 승인 정책
- 감사 로그 Hook과 JSONL 검증
- 비밀값 제거
- `vault-doctor`
- Git 체크포인트 흐름

### 단계 4: 실전 검증

- 실제 프로젝트 하나 생성
- 샘플 원자노트와 SSOT 작성
- 앱·CLI 진입 시험
- 프로젝트 검색, 전역 검색, SSOT 승격, 충돌 시험
- 감사 로그 장애와 인덱스 복구 시험
- 사용 후 불필요한 규칙과 폴더 제거

## 16. V1 완료 기준

V1은 다음 조건을 모두 만족하면 완료다.

1. Codex 앱과 CLI 모두 프로젝트 캡슐에서 작업을 시작할 수 있다.
2. 루트 공통 규칙·설정과 현재 프로젝트 규칙·설정이 함께 적용된다.
3. 다른 프로젝트 지식은 명시적 전역 요청 전에는 검색하지 않는다.
4. 볼트 전체를 읽지 않고 `PROJECT.md`와 후보 검색으로 필요한 문서를 찾는다.
5. 답변과 결과에 사용한 주요 SSOT, 노트, 출처 경로가 표시된다.
6. 사용자 승인 없이는 SSOT와 시스템 규칙이 변경되지 않는다.
7. 의미 있는 상태 변경은 유효한 감사 이벤트를 남긴다.
8. 검색 캐시를 삭제해도 Markdown 원본에서 재생성할 수 있다.
9. `vault-doctor`가 구조, 메타데이터, 링크, 정책, Skill, 로그 검사를 통과한다.
10. 실제 프로젝트 하나로 검색, 승격, 충돌, 복구 흐름을 검증한다.
11. 사용 후 불필요한 규칙과 폴더를 제거하는 V1 회고를 수행한다.

## 17. V1 제외 범위

다음은 실제 필요가 확인될 때 별도 설계한다.

- 벡터 데이터베이스와 임베딩
- 웹 대시보드와 통계 UI
- 클라우드 동기화와 자동 원격 백업
- 사용자 정의 Codex Plugin 제작
- 프로젝트별 안전 정책 완화
- 전체 대화 원문 저장
- 자동 원격 Git push
- 사용자 승인 없는 SSOT와 시스템 규칙 변경
- 대규모 다중 에이전트 운영

## 18. 공식 Codex 문서 기준

설계와 구현에서 다음 공식 문서를 기준으로 삼는다.

- Codex 커스터마이징과 `AGENTS.md`: <https://developers.openai.com/codex/concepts/customization#agents-guidance>
- Codex Skills: <https://developers.openai.com/codex/concepts/customization#skills>
- Codex 프로젝트 설정: <https://developers.openai.com/codex/config-reference#configtoml>
- Codex Hooks: <https://developers.openai.com/codex/config-advanced#hooks>
- Codex MCP: <https://developers.openai.com/codex/concepts/customization#mcp>
- Codex Plugin 구조: <https://developers.openai.com/codex/plugins/build#plugin-structure>

구현 시 설치된 Codex CLI와 앱의 실제 기능을 함께 검증한다. 공식 문서와 현재 설치 환경의 동작이 다르면 차이를 기록하고, 현재 환경에서 검증된 동작을 우선한다.
