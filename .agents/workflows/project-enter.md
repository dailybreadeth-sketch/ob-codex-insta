# Project Enter

## Description

프로젝트 하나에 최소 컨텍스트로 안전하게 진입한다.

## Steps

1. 입력에서 `<project-id>`를 확인한다. 없으면 쓰기 없이 프로젝트 ID를 요청한다.
2. 루트 `AGENTS.md`를 읽고 `.agents/skills/project-enter/SKILL.md`를 사용한다.
3. `python3 system/scripts/vault.py project-check <project-id>`를 실행한다.
4. `python3 system/scripts/vault.py doctor --project <project-id> --quick`을 실행한다.
5. `projects/<project-id>/AGENTS.md`, `PROJECT.md`, `PROJECT.md`가 직접 연결한 SSOT만 읽는다.
6. 목적, 현재 상태, 핵심 SSOT, 다음 행동, doctor 결과를 짧게 보고한다.
