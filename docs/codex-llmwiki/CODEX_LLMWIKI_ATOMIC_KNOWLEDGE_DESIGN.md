# Codex LLMwiki 공용 원자지식 수집·승격 시스템 설계도면

## 목적

기본 `osdn_codex` 시스템에 다음 기능만 가볍게 추가한다.

- 모든 원본을 받는 공용 투입함
- 여러 프로젝트가 공유하는 공용 원자노트와 공용 SSOT
- 프로젝트별 원자노트와 최우선 SSOT
- Codex가 자료를 판별·원자화·중복 보완하는 `knowledge-ingest` 워크플로
- 사용자 승인 전에는 SSOT를 변경하지 않는 경계

철학은 `Easy · Light · Fast · Visible`이다. 파일 감시 서버, 벡터 DB, 별도 LLM API, 복잡한 수집 애플리케이션은 만들지 않는다.

## 전체 구조

```text
osdn_codex/
├── inbox/
│   ├── raw/                         # 사용자가 모든 원본을 넣는 곳
│   └── quarantine/                  # 읽지 못한 자료의 짧은 실패 기록
├── sources/                         # 공용 출처 기록
├── wiki/
│   ├── INDEX.md
│   ├── notes/                       # 공용 원자노트
│   └── ssot/                        # 승인된 공용 SSOT
├── projects/<project-id>/
│   ├── notes/                       # 프로젝트 고유 원자노트
│   ├── ssot/                        # 해당 프로젝트에서 최우선인 SSOT
│   └── outputs/ingestion/           # 수집 결과 보고
├── .agents/skills/
│   ├── knowledge-ingest/SKILL.md
│   ├── vault-search/SKILL.md
│   └── note-promote/SKILL.md
└── system/
    ├── templates/note.md
    └── scripts/vault_ops/
        ├── metadata.py
        └── naming.py
```

## 지식 흐름

```mermaid
flowchart LR
    A["inbox/raw<br/>불변 원본"] --> B["knowledge-ingest<br/>판별·검색·원자화"]
    B --> C["wiki/notes<br/>공용 원자노트"]
    B --> D["projects/id/notes<br/>프로젝트 원자노트"]
    B --> E["inbox/quarantine<br/>판독 실패 기록"]
    C --> F["공용 SSOT 후보"]
    D --> G["프로젝트 SSOT 후보"]
    F --> H{"사용자 승인"}
    G --> H
    H -->|승인| I["wiki/ssot 또는 projects/id/ssot"]
    H -->|미승인| J["원자노트 유지"]
```

## 검색 우선순위

프로젝트 질문은 아래 순서로 찾고, 충분한 근거를 찾으면 멈춘다.

1. 현재 프로젝트 `ssot/`
2. 공용 `wiki/ssot/`
3. 현재 프로젝트 `notes/`
4. 공용 `wiki/notes/`

다른 프로젝트와 전체 볼트 검색은 사용자가 명시할 때만 한다.

## 원자노트 계약

### 파일명

```text
<type>--<english-kebab-topic>.md
```

예:

```text
concept--atomic-note.md
claim--project-ssot-precedence.md
decision--search-order.md
procedure--ingest-source.md
entity--openai.md
```

허용 type:

- `concept`
- `claim`
- `decision`
- `procedure`
- `entity`

허용 status:

- `draft`
- `verified`
- `disputed`
- `archived`

### 메타데이터

```yaml
---
id: note-unique-id
type: claim
status: draft
scope: global
title: 프로젝트 SSOT는 공용 SSOT보다 우선한다
tags: [knowledge-system, ssot]
sources: ["[[inbox/raw/source-file.md]]"]
related: []
confidence: low
created: 2026-07-31
updated: 2026-07-31
---
# 프로젝트 SSOT는 공용 SSOT보다 우선한다
```

규칙:

- 제목과 본문은 한국어가 기본이다.
- 파일명은 영문 소문자 kebab-case다.
- `scope`는 `global` 또는 `project:<existing-project-id>`다.
- 원자노트는 반드시 하나 이상의 출처를 가진다.
- 같은 의미의 노트가 있으면 새 파일을 만들지 않고 출처·연결을 보완한다.
- 출처가 충돌하면 덮어쓰지 않고 `disputed`로 표시한다.

## 워크플로 계약

`knowledge-ingest`는 다음 일만 한다.

1. `inbox/raw/`의 새 자료를 확인한다.
2. 원본을 수정하거나 삭제하지 않는다.
3. `vault-search`로 기존 SSOT와 노트를 먼저 찾는다.
4. 재사용 지식은 `wiki/notes/`, 프로젝트 고유 지식은 `projects/<id>/notes/`로 보낸다.
5. 한 노트에 주장·개념·결정·절차·개체 하나만 둔다.
6. 동일 내용은 기존 노트에 보완한다.
7. 충돌·판독 실패·SSOT 후보를 짧게 보고한다.
8. SSOT는 직접 변경하지 않고 `note-promote` 승인 절차로 넘긴다.

## 완료 기준

- 필요한 폴더가 Git에 유지된다.
- 원자노트 파일명과 메타데이터 검증기가 존재한다.
- 기존 legacy `type: note` 문서를 계속 읽을 수 있다.
- `knowledge-ingest`와 수정된 `vault-search` Skill이 존재한다.
- 루트 `AGENTS.md`와 `wiki/INDEX.md`에 검색·수집 경계가 보인다.
- 전체 테스트와 `vault-doctor`가 통과한다.
