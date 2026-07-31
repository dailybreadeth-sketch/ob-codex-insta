# Antigravity LLMwiki 공용 원자지식 시스템 어댑터 패치

## 역할

이 파일은 아래 Codex 문서를 복제하거나 수정하지 않고 Google Antigravity에서 재사용하기 위한 단일 어댑터다.

- 설계 원본: `docs/codex-llmwiki/CODEX_LLMWIKI_ATOMIC_KNOWLEDGE_DESIGN.md`
- 구축 원본: `docs/codex-llmwiki/CODEX_LLMWIKI_ATOMIC_KNOWLEDGE_BUILD.md`

원자노트 스키마, 파일명 규칙, 폴더 구조, Python 검증기와 기존 `.agents/skills/`는 공통 자산으로 그대로 사용한다. 이 패치는 Antigravity의 Rule과 Workflow 연결만 추가한다.

## 공식 호환 기준

- Workspace Skill: `<workspace-root>/.agents/skills/<skill-name>/SKILL.md`
- Workspace Rule: `<workspace-root>/.agents/rules/*.md`
- Workspace Workflow: `<workspace-root>/.agents/workflows/*.md`
- Workflow 호출: `/workflow-name`

참조:

- [Antigravity Skills](https://antigravity.google/docs/skills?app=antigravity-ide)
- [Antigravity Rules & Workflows](https://antigravity.google/docs/rules-workflows)
- [Antigravity Artifact Review](https://www.antigravity.google/docs/artifact-review)

## 단일 구축 명령

Antigravity에서 대상 저장소 루트를 연 뒤 아래 블록 전체를 한 번만 실행한다.

```text
이 저장소에 LLMwiki 공용 원자지식 수집·승격 시스템을 구축해.

공통 원본:
- 설계: docs/codex-llmwiki/CODEX_LLMWIKI_ATOMIC_KNOWLEDGE_DESIGN.md
- 구축: docs/codex-llmwiki/CODEX_LLMWIKI_ATOMIC_KNOWLEDGE_BUILD.md

두 문서를 먼저 읽고 공통 설계와 구축 요구사항을 그대로 적용해. 문서 안의 “Codex”는 실행 주체만 Antigravity로 바꿔 해석하고, 스키마·파일명·폴더·검증·승인 경계는 변경하지 마.

실행 원칙:
- Easy · Light · Fast · Visible.
- 별도 설계서, 장문 계획서, 검토 에이전트, PR을 만들지 마.
- 상시 서버, 파일 감시기, 벡터 DB, 임베딩, 외부 LLM API와 새 패키지를 추가하지 마.
- 기존 사용자 변경을 건드리지 마.
- inbox/raw의 원본을 수정·이동·삭제하지 마.
- 원자노트는 자동 생성·보완할 수 있지만 SSOT는 사용자 승인 전에는 만들거나 수정하지 마.
- 다른 프로젝트나 전체 볼트는 사용자가 명시할 때만 검색해.
- 가능한 경우 Fast Mode로 바로 실행하되 저장소의 보호 경로 승인 규칙은 지켜.

먼저 공통 구축서가 지정한 보호 경로 변경 승인을 한 번만 요청해. 승인 후 공통 구축서의 1~10단계를 순서대로 수행해.

`.agents/skills/knowledge-ingest/SKILL.md`, `.agents/skills/vault-search/SKILL.md`, `.agents/skills/note-promote/SKILL.md`는 Antigravity의 Workspace Skill로 그대로 사용해. Antigravity 전용 복사본을 만들지 마.

공통 구축이 끝나면 Antigravity 연결 파일 두 개만 추가해.

1. `.agents/rules/llmwiki-knowledge-system.md`

정확히 다음 책임만 갖게 해:
- 작업 시작 시 저장소 루트 AGENTS.md를 최우선 운영 규칙으로 읽는다.
- 현재 프로젝트 PROJECT.md와 관련 SSOT를 먼저 읽는다.
- 지식 검색 순서는 현재 프로젝트 ssot → wiki/ssot → 현재 프로젝트 notes → wiki/notes다.
- inbox/raw 자료 정리는 knowledge-ingest Skill을 사용한다.
- SSOT 변경은 사용자 승인 후 note-promote Skill로만 수행한다.
- 원본과 기존 사용자 변경을 보존한다.

2. `.agents/workflows/knowledge-ingest.md`

다음 실행 계약을 명시해:
- 이름: Knowledge Ingest
- 목적: inbox/raw의 새 자료를 출처가 있는 공용 또는 프로젝트 원자노트로 정리한다.
- `.agents/skills/knowledge-ingest/SKILL.md`를 사용한다.
- vault-search로 기존 지식을 먼저 검색한다.
- 동일 의미는 기존 노트를 보완하고 충돌은 disputed로 표시한다.
- 원본은 그대로 유지한다.
- SSOT 후보는 수정하지 않고 source, target, diff만 보고한다.
- 마지막에 vault doctor를 실행하고 생성·수정·충돌·격리·SSOT 후보 경로만 짧게 보고한다.

연결 파일에는 공통 설계나 Skill 본문을 복사하지 말고 위 책임과 참조만 기록해.

마지막 검증:
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor --project osdn-system
git diff --check

실패하면 해당 원인만 고치고 다시 실행해. 최종 보고에는 생성·변경 경로, 테스트 개수, doctor 결과, SSOT 미변경 여부를 짧게 적어.
```

## 구축 후 사용

자료를 `inbox/raw/`에 넣고 Antigravity에서 실행한다.

```text
/knowledge-ingest
```

SSOT 후보를 확인한 뒤에만 승인한다.

```text
승인. note-promote로 제시한 SSOT 변경만 반영해.
```

## 패치 완료 기준

- 공통 Codex 설계·구축 문서는 수정되지 않는다.
- 기존 `.agents/skills/`를 Antigravity가 그대로 사용한다.
- Antigravity 전용 파일은 Rule과 Workflow 연결부뿐이다.
- `/knowledge-ingest`가 공통 `knowledge-ingest` Skill을 실행한다.
- 사용자 승인 전에는 SSOT가 변경되지 않는다.
