# Codex LLMwiki 공용 원자지식 수집·승격 시스템 구축서

## 사용법

기본 `osdn_codex` 설정이 끝난 저장소를 Codex에서 연다. 아래의 `단일 구축 명령` 전체를 새 작업에 붙여 넣는다.

이 명령은 Codex 전용이다. 다른 에이전트 런타임, 외부 LLM API, 서버, 벡터 DB는 요구하지 않는다.

## 사전 조건

대상 저장소에는 다음이 이미 있어야 한다.

- 루트 `AGENTS.md`
- `projects/<id>/PROJECT.md`, `notes/`, `ssot/`, `outputs/`
- `.agents/skills/vault-search/`
- `.agents/skills/note-promote/`
- `system/scripts/vault.py`
- `system/scripts/vault_ops/metadata.py`
- `system/templates/note.md`
- `system/tests/`

## 단일 구축 명령

```text
이 저장소에 Codex용 공용 원자노트·SSOT 수집 구조를 구축해.

이 작업의 설계 원본은 `docs/codex-llmwiki/CODEX_LLMWIKI_ATOMIC_KNOWLEDGE_DESIGN.md`다. 설계를 다시 논의하거나 장문 계획서를 만들지 말고, 현재 저장소 패턴에 맞춰 한 번에 구현해.

원칙:
- Easy · Light · Fast · Visible을 지켜.
- 상시 파일 감시기, 서버, 벡터 DB, 임베딩, 별도 LLM API, 패키지 관리자를 추가하지 마.
- 원본은 `inbox/raw/`에서 수정·이동·삭제하지 마.
- 원자노트까지만 자동 생성·보완하고 SSOT는 사용자 승인 전에는 절대 만들거나 수정하지 마.
- 다른 프로젝트는 사용자가 명시할 때만 검색해.
- 기존 legacy `type: note` 파일은 계속 읽을 수 있어야 해.
- 기존 사용자 변경은 건드리지 마.

먼저 보호 경로 변경 승인을 한 번만 요청해:
- `AGENTS.md`
- `system/scripts/vault_ops/`
- `system/templates/`
- `system/tests/`

승인 후 아래 작업을 수행해.

1. 폴더 생성
- `inbox/raw/.gitkeep`
- `inbox/quarantine/.gitkeep`
- `sources/.gitkeep`
- `wiki/notes/.gitkeep`
- `wiki/ssot/.gitkeep`
- `projects/osdn-system/outputs/ingestion/.gitkeep`

2. 원자노트 파일명 검증기 생성
- 파일: `system/scripts/vault_ops/naming.py`
- 허용 type: `concept`, `claim`, `decision`, `procedure`, `entity`
- 허용 status: `draft`, `verified`, `disputed`, `archived`
- 파일명: `<type>--<english-kebab-topic>.md`
- 선택적 동명 구분 suffix: `--<8자리 소문자 hex>`
- `scope`는 `global` 또는 `project:<existing-project-id>`만 허용
- global 대상: `wiki/notes/<filename>`
- project 대상: `projects/<id>/notes/<filename>`
- 존재하지 않는 프로젝트 ID는 거부

공개 인터페이스:
- `validate_atomic_filename(filename: str) -> None`
- `validate_scope(vault_root: Path, scope: str) -> None`
- `resolve_note_target(vault_root: Path, scope: str, filename: str) -> Path`

3. 메타데이터 파서 확장
- 파일: `system/scripts/vault_ops/metadata.py`
- 기존 `Document`에 아래 필드를 추가:
  - `id: str | None`
  - `scope: str | None`
  - `related: tuple[str, ...]`
  - `confidence: str | None`
  - `created: str | None`
- 다섯 atomic type에만 확장 검증을 적용
- atomic note는 `id`, `scope`, `title`, `sources`, `related`, `confidence`, `created`, `updated`를 요구
- atomic note의 `sources`는 비어 있을 수 없음
- atomic status는 정해진 네 값만 허용
- legacy `type: note`에는 새 필드를 강제하지 않음

4. 원자노트 템플릿 교체
- 파일: `system/templates/note.md`
- 다음 형태를 사용:

---
id: __ID__
type: claim
status: draft
scope: global
title: __KOREAN_TITLE__
tags: []
sources: []
related: []
confidence: low
created: __DATE__
updated: __DATE__
---
# __KOREAN_TITLE__

<!-- 제목과 본문은 한국어를 기본값으로 작성합니다. 파일명은 영문 소문자 kebab-case를 사용합니다. -->

5. Codex Skill 생성
- 파일: `.agents/skills/knowledge-ingest/SKILL.md`
- `inbox/raw/`을 읽되 원본은 그대로 유지
- `vault-search`로 기존 지식을 먼저 검색
- 공용 지식은 `wiki/notes/`
- 프로젝트 지식은 `projects/<id>/notes/`
- 한 파일에 원자 하나
- 동일 의미는 새 파일 대신 기존 노트 보완
- 충돌은 `disputed`
- SSOT는 diff를 보여주고 사용자가 `승인`한 뒤 `note-promote`
- 마지막에 생성·수정·충돌·격리·SSOT 후보 경로만 짧게 보고

6. 검색 Skill 수정
- 파일: `.agents/skills/vault-search/SKILL.md`
- 검색 순서:
  1) 현재 프로젝트 `ssot/`
  2) `wiki/ssot/`
  3) 현재 프로젝트 `notes/`
  4) `wiki/notes/`
- 충분한 근거가 있으면 중단
- 다른 프로젝트는 사용자 명시가 있을 때만 검색

7. 안내 문서 연결
- 루트 `AGENTS.md`에 검색 순서와 `inbox/raw/` → `knowledge-ingest` 규칙을 짧게 추가
- `wiki/INDEX.md`에 `wiki/ssot/`, `wiki/notes/`, 검색 순서를 기록
- `projects/osdn-system/PROJECT.md`의 `active_skills`에 `knowledge-ingest` 추가
- 현재 상태에 공용 투입함·공용 원자노트·공용 SSOT 운영을 한 줄로 기록

8. 테스트
- `system/tests/test_naming.py`를 만들어 정상 파일명, 잘못된 파일명, global/project 경로, 존재하지 않는 프로젝트 거부를 검사
- `system/tests/test_metadata.py`에 완전한 atomic note, source 없음, 잘못된 status/scope, related 키 없음, 한국어 기본 템플릿 검사를 추가
- legacy note 테스트는 유지

9. 검증
아래 명령을 실행해:

python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor --project osdn-system
git diff --check

실패하면 원인만 고쳐서 다시 실행해. 별도 검토 에이전트, 추가 설계 문서, PR은 만들지 마.

10. 결과
- 변경 파일과 생성 폴더를 짧게 보고
- 테스트 개수와 doctor 결과를 보고
- SSOT를 변경하지 않았음을 확인
- `feat(vault): add shared knowledge intake` 메시지로 한 번 커밋
```

## 구축 후 사용 명령

자료를 `inbox/raw/`에 넣은 뒤 Codex에 다음처럼 요청한다.

```text
knowledge-ingest를 사용해서 inbox/raw의 새 자료를 정리해.
원본은 유지하고, 기존 노트를 먼저 검색한 뒤 공용 또는 프로젝트 원자노트로 반영해.
SSOT 후보는 변경하지 말고 source, target, diff만 보여줘.
```

SSOT 후보를 확인한 뒤에만 다음처럼 승인한다.

```text
승인. note-promote로 제시한 SSOT 변경만 반영해.
```
