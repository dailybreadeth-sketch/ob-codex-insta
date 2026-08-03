# Vault Checkpoint

## Description

Git 체크포인트 전에 볼트와 현재 프로젝트의 건강 상태를 검증한다.

## Steps

1. 현재 `<project-id>`를 확인하고 `.agents/skills/vault-doctor/SKILL.md`를 사용한다.
2. `python3 -m unittest discover -s system/tests -v`를 실행한다.
3. `python3 system/scripts/vault.py doctor`와 `python3 system/scripts/vault.py links`를 실행한다.
4. `git diff --check`를 실행한다.
5. Codex는 `python3 system/scripts/vault.py checkpoint-stage --runtime codex`를 실행한다. 등록된 현재·미래의 모든 Antigravity 소유 프로젝트는 자동 제외된다.
6. `python3 system/scripts/vault.py checkpoint-check --runtime codex`로 스테이징 범위를 재검증한다.
7. 실패가 하나라도 있으면 커밋하지 않고 실패 원인과 경로만 보고한다.
