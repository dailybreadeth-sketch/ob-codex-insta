# osdn_codex

Easy · Light · Fast · Visible.

- 파일과 폴더를 새로 만들거나 이름을 바꿀 때는 확장자를 제외한 이름을 소문자 케밥 케이스(`kebab-case`)로 짓는다. 공백, 언더스코어, 대문자 혼용을 사용하지 않는다. 단, 도구·플랫폼이 이름을 고정한 예약 파일은 예외다.
- `projects/OWNERS.json`이 프로젝트의 단일 쓰기 소유자를 정한다. Antigravity가 미등록 `projects/<id>`에 처음 쓰기를 시도하면 Antigravity 소유로 자동 등록한다. 기존 소유권은 자동 변경하지 않는다.
- Codex는 Codex 소유 프로젝트만 수정한다. Antigravity는 전체 볼트의 업무 파일을 읽을 수 있지만 Antigravity 소유 프로젝트만 수정한다.
- 기본 범위는 현재 프로젝트다. 루트와 프로젝트 `AGENTS.md`, `PROJECT.md`, 연결된 읽기 전용 최종 참조, 현재 프로젝트 노트, `wiki/notes/` 순으로 읽는다.
- 폴더 전체를 읽지 말고 `vault-search`로 후보를 좁힌다. 다른 프로젝트·전체 볼트 검색은 사용자가 명시할 때만 한다.
- 새 자료는 `wiki/inbox/drop/`에 두고 `knowledge-ingest`로 잠정 지식에 정리한다. 원본은 수정하거나 삭제하지 않는다.
- Codex는 최종 SSOT를 수정하지 않는다. Claude로 보낼 결과는 `outputs/promotion-candidates/`에 결론·근거·한계·출처를 담아 작성한다.
- `AGENTS.md`, `system/`, `.codex/`, 기존 프로젝트 소유권 변경 전에는 사용자 승인을 받는다. 새 Antigravity 프로젝트의 최초 자동 등록은 사용자가 승인한 운영 정책이다.
- 루트 `.env`는 두 런타임이 공유하되 비밀값을 출력·감사·문서·Git diff에 남기지 않는다.
- 감사 로그에는 비밀값, 대화 전문, 문서 본문, 긴 명령 출력을 넣지 않는다.
- Git 체크포인트 전에는 전체 테스트, `vault-doctor`, 링크 검사, `git diff --check`를 실행한다.
