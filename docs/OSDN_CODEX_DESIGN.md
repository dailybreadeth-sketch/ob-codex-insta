# OSDN Codex 시스템 전체 설계

- 문서 상태: V1 확정본
- 작성일: 2026-07-31
- 대상: Codex 앱 + Codex CLI + Obsidian
- 철학: **Easy · Light · Fast · Visible**

## 1. 한 문장 설명

`osdn_codex`는 프로젝트 지식, 근거, 작업물, 결과물, Codex 규칙을 한 Obsidian Vault에 보관하는 시스템입니다.

Codex의 대화 내용이나 기억 기능이 진실의 원본이 아닙니다. Vault 안의 승인된 Markdown과 Git 기록이 원본입니다.

## 2. 네 가지 원칙

### Easy

- 파일을 어디에 넣을지 바로 알 수 있어야 합니다.
- 시작 명령과 검사 명령을 짧게 유지합니다.
- 어려운 별도 서버나 데이터베이스를 두지 않습니다.

### Light

- Codex가 시작할 때 모든 문서를 읽지 않습니다.
- 작은 `AGENTS.md`와 `PROJECT.md`부터 읽습니다.
- 긴 절차는 필요할 때만 Skill로 불러옵니다.

### Fast

- 현재 프로젝트를 먼저 검색합니다.
- 제목, 태그, 링크, Markdown 본문으로 후보를 좁힙니다.
- 필요한 문서만 열어 토큰과 시간을 아낍니다.

### Visible

- 중요한 변경은 Git에서 확인할 수 있습니다.
- 의미 있는 쓰기는 짧은 감사 기록으로 남깁니다.
- SSOT를 바꾸기 전에는 근거와 승인을 확인합니다.

## 3. 전체 구조

```mermaid
flowchart LR
    U["사용자"] --> A["Codex 앱"]
    U --> C["Codex CLI"]
    U --> O["Obsidian"]
    A --> V["osdn_codex Vault"]
    C --> V
    O --> V
    V --> S["얇은 공통 시스템"]
    V --> P["프로젝트 캡슐"]
    V --> W["공유 Wiki"]
    P --> K["SSOT · 원자노트 · 근거"]
    P --> F["작업물 · 결과물"]
```

- Codex 앱: 생각 정리, 검토, 승인, 긴 작업 확인
- Codex CLI: 프로젝트 진입, 반복 작업, 검사
- Obsidian: 파일과 연결 관계를 눈으로 확인
- Vault: 세 도구가 함께 보는 단 하나의 원본

## 4. 폴더 구조

```text
osdn_codex/
├── README.md
├── AGENTS.md
├── .codex/
│   └── config.toml
├── .agents/
│   └── skills/
├── bin/
│   └── osdn
├── docs/
├── system/
│   ├── policies/
│   ├── templates/
│   ├── scripts/
│   ├── tests/
│   └── audit/              # 필요할 때 자동 생성
├── wiki/
│   └── INDEX.md
└── projects/
    └── <project-id>/
        ├── AGENTS.md
        ├── PROJECT.md
        ├── .codex/config.toml
        ├── .agents/skills/
        ├── inbox/
        ├── ssot/
        ├── notes/
        ├── sources/
        ├── work/
        ├── outputs/
        ├── audit/
        └── .index/
```

### 루트의 역할

| 위치 | 역할 |
|---|---|
| `AGENTS.md` | 모든 프로젝트에 적용되는 짧은 공통 규칙 |
| `.codex/config.toml` | 승인, 작업 가능 범위, Hook 같은 공통 안전 설정 |
| `.agents/skills/` | 여러 프로젝트가 함께 쓰는 작업 방법 |
| `bin/osdn` | 프로젝트를 검사하고 Codex CLI를 시작하는 실행기 |
| `system/policies/` | 검색, SSOT, 보안, 감사, Git 원칙 |
| `system/templates/` | 새 프로젝트와 노트의 원형 |
| `system/scripts/` | 생성, 검색, 승격, 검사를 처리하는 작은 도구 |
| `system/tests/` | 시스템이 망가지지 않았는지 확인하는 테스트 |
| `wiki/` | 여러 프로젝트가 함께 쓰는 지식 |

### 프로젝트 캡슐의 역할

| 위치 | 무엇을 넣나요? |
|---|---|
| `PROJECT.md` | 목적, 현재 상태, 핵심 SSOT, 다음 행동 |
| `AGENTS.md` | 그 프로젝트에서만 필요한 Codex 규칙 |
| `inbox/` | 아직 정리하지 않은 입력 |
| `ssot/` | 승인된 현재 사실과 결정 |
| `notes/` | 한 파일에 한 가지 생각을 담은 원자노트 |
| `sources/` | 문서, 인터뷰, URL 기록 같은 근거 |
| `work/` | 코드, 초안, 실제 작업물 |
| `outputs/` | 검토하거나 전달할 결과물 |
| `.agents/skills/` | 그 프로젝트에서만 쓰는 반복 작업 방법 |
| `audit/` | 중요한 변경의 짧은 기록 |
| `.index/` | 다시 만들 수 있는 검색용 임시 자료 |

`work/`와 `outputs/`에 같은 파일을 복사해 두지 않습니다. 작업 중 원본은 `work/`, 전달할 결과는 `outputs/`에 둡니다.

## 5. 진실의 우선순위

내용이 서로 다르면 아래 순서로 판단합니다.

1. 프로젝트 `ssot/`의 승인된 문서
2. 공용 `wiki/`의 승인된 문서
3. 근거가 연결된 `notes/`
4. `sources/`의 원문과 출처
5. `inbox/`의 미정리 정보
6. Codex 대화와 임시 메모

시스템의 행동 규칙은 다음 순서입니다.

1. 루트 `AGENTS.md`
2. 현재 프로젝트 `AGENTS.md`
3. 현재 프로젝트 `PROJECT.md`
4. 관련 Skill과 정책

프로젝트 규칙은 공통 안전 규칙을 약하게 만들 수 없습니다.

## 6. 가볍게 찾는 순서

Codex는 아래에서 필요한 답을 찾으면 멈춥니다.

1. 루트와 프로젝트 `AGENTS.md`
2. 프로젝트 `PROJECT.md`
3. 관련 프로젝트 SSOT
4. 관련 원자노트와 근거
5. 공유 Wiki
6. 다른 프로젝트

기본 검색은 현재 프로젝트만 봅니다. 사용자가 “전체 볼트에서 찾아줘”라고 명시했을 때만 Wiki와 다른 프로젝트까지 넓힙니다.

검색 점수는 현재 프로젝트, 승인된 SSOT, 확인된 노트, 제목 일치를 우선합니다. 결과는 최대 5개 경로로 좁힙니다.

## 7. 지식이 SSOT가 되는 과정

1. 새 자료를 `inbox/` 또는 `sources/`에 넣습니다.
2. 한 가지 주장만 담은 원자노트를 `notes/`에 만듭니다.
3. 노트의 `sources`에 근거를 적습니다.
4. 기존 SSOT와 무엇이 달라지는지 확인합니다.
5. 사용자가 승인합니다.
6. 승인된 노트를 `ssot/`로 반영합니다.
7. 날짜와 근거를 넣고 감사 기록을 남깁니다.

원자노트의 최소 형식:

```yaml
---
type: note
status: draft
tags: []
sources:
  - "[[근거-문서]]"
updated: 2026-07-31
---
# 한 가지 주장
```

SSOT의 최소 형식:

```yaml
---
type: ssot
status: approved
last_verified: 2026-07-31
sources:
  - "[[근거-문서]]"
---
# 승인된 사실 또는 결정
```

근거가 없는 초안은 SSOT로 만들 수 없습니다.

## 8. Codex 설정

루트 `.codex/config.toml`의 기준:

- 사용자가 요청할 때 승인을 받음
- 현재 작업 공간 안에서만 쓰기 허용
- Codex Memories 끔
- 기본 웹 검색 끔
- 쓰기 전후 Hook 사용

프로젝트 `.codex/config.toml`에서 바꿀 수 있는 범위:

- 모델
- 생각 깊이
- 웹 검색 사용 여부
- 허용된 Skill 설정
- 루트에 이미 등록된 MCP의 제한된 사용 범위

프로젝트에서 바꿀 수 없는 범위:

- 승인 방식
- 작업 가능 폴더
- Hook
- 새 MCP 서버와 인증 정보
- 모델 제공자
- 사용자 홈 경로와 관측 정보

이 경계를 넘는 프로젝트 설정은 검사에서 실패합니다.

## 9. 공통 Skill

| Skill | 하는 일 |
|---|---|
| `project-new` | 새 프로젝트 캡슐 생성 |
| `project-enter` | 최소 정보만 읽고 프로젝트 진입 |
| `vault-search` | 현재 프로젝트부터 검색 |
| `note-promote` | 근거와 승인을 확인한 뒤 SSOT 반영 |
| `vault-doctor` | 구조와 설정의 이상 여부 검사 |

Skill 설명은 짧게 유지합니다. 자세한 내용은 실행할 때만 읽어 시작 토큰을 줄입니다.

## 10. 안전과 투명성

보호 대상:

- `ssot/`
- `system/`
- `.codex/`
- `AGENTS.md`
- `PROJECT.md`

보호 대상 변경은 사용자 승인 흐름을 거쳐야 합니다. Hook은 보호 경로를 확인하고 쓰기 작업 뒤에 짧은 감사 기록을 남깁니다.

감사 기록에는 다음만 남깁니다.

- 시각
- 프로젝트
- 작업 종류
- 짧은 설명
- 결과
- 대상 경로
- 근거와 승인 여부

전체 대화, 문서 본문, 긴 명령 출력, 비밀번호, 토큰, API 키는 남기지 않습니다. 발견된 비밀값 모양은 `[REDACTED]`로 가립니다.

Hook만으로 모든 위험을 막는다고 가정하지 않습니다. Codex 승인, 작업 공간 제한, 사용자 확인, Git 기록을 함께 사용합니다.

## 11. 검사 도구

`vault-doctor`가 현재 확인하는 항목:

- 루트 Codex 설정 존재 여부
- 프로젝트 필수 파일과 폴더
- `PROJECT.md`의 필수 정보
- 프로젝트 Codex 설정이 공통 안전선을 넘는지

테스트는 생성, 메타데이터, 검색, 승격, 감사 기록, Hook, 실행기, 설정 정책을 확인합니다.

`.index/`는 검사 필수 항목이 아닙니다. 백업에서 빠져도 시스템 원본은 손상되지 않습니다.

## 12. Git과 백업

- 의미 있는 변경 단위마다 검사 후 Git 커밋을 만듭니다.
- `main`은 현재 승인된 상태를 나타냅니다.
- 보관 시점에는 사람이 읽을 수 있는 버전 태그를 붙입니다.
- `.bundle`은 Git 기록 전체를 보관합니다.
- `source.tar.gz`는 압축을 풀어 바로 볼 수 있는 파일입니다.
- `SHA256SUMS`는 백업 파일이 망가지지 않았는지 확인합니다.

백업은 최소 두 곳에 복사합니다.

1. 외장 저장장치
2. 개인 클라우드나 다른 컴퓨터

같은 컴퓨터의 같은 디스크에만 두면 진짜 백업이 아닙니다.

## 13. V1에 일부러 넣지 않은 것

- 벡터 데이터베이스
- 임베딩
- 별도 서버
- 웹 관리 화면
- 자동 Git push
- 사용자 정의 Plugin
- 자동 외부 전송
- 복잡한 패키지 관리자

현재 시스템은 Python 3.11 이상과 기본 라이브러리만 사용합니다. 실제 검색이 부족하다는 증거가 생긴 뒤에만 다음 기능을 추가합니다.

## 14. 성공 기준

- 처음 보는 사람도 문서를 따라 복구할 수 있음
- 새 프로젝트를 한 명령으로 만들 수 있음
- Codex가 현재 프로젝트부터 찾음
- 근거와 승인 없이 SSOT를 바꾸지 않음
- 중요한 변경을 Git과 감사 기록에서 확인할 수 있음
- 임시 인덱스가 없어도 검사와 복구가 가능함
- 전체 테스트와 `vault-doctor`가 통과함

## 15. 공식 참고 문서

- [Codex CLI](https://developers.openai.com/codex/cli/)
- [Codex 설정 항목](https://developers.openai.com/codex/config-reference/)
- [Codex Hooks](https://developers.openai.com/codex/config-advanced/#hooks)
- [AGENTS.md 안내](https://developers.openai.com/codex/concepts/customization/#agents-guidance)
- [Codex Skills 안내](https://developers.openai.com/codex/concepts/customization/#skills)
