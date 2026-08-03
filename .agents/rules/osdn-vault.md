# OSDN Vault Governance

이 Workspace Rule은 항상 적용한다. 최상위 운영 규칙은 @../../AGENTS.md다.

- 작업을 시작할 때 현재 프로젝트를 확정하고 `projects/<id>/AGENTS.md`, `PROJECT.md`, 연결된 SSOT만 먼저 읽는다.
- 검색 순서는 `PROJECT.md`가 연결한 읽기 전용 최종 참조 → 현재 프로젝트 `notes/` → `wiki/notes/` → 관련 `sources/`다. 충분한 근거를 찾으면 중단한다.
- 다른 프로젝트와 전체 볼트는 사용자가 명시할 때만 검색한다.
- 새 자료는 `wiki/inbox/drop/`에서 수정·이동·삭제하지 않고 `knowledge-ingest` Skill로 정리한다.
- 최종 SSOT는 직접 수정하지 않는다. 요청받은 전달 후보는 `outputs/promotion-candidates/`에 결론·근거·한계·출처를 포함해 작성한다.
- `ssot/`, `system/`, `.codex/`, `.git/`, `AGENTS.md`, `PROJECT.md`, `.env`는 보호 경로다.
- 기존 사용자 변경을 보존하고 같은 파일에 다른 에이전트와 동시에 쓰지 않는다.
- 미등록 `projects/<id>`의 첫 Antigravity 쓰기는 Antigravity 소유로 자동 등록한다. 등록된 기존 소유권은 자동 변경하지 않는다.
- 체크포인트 전에는 전체 테스트, 현재 프로젝트 doctor, `git diff --check`를 실행한다.
