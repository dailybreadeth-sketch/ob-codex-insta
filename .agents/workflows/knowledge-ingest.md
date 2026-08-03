# Knowledge Ingest

## Description

`wiki/inbox/drop/`의 새 자료를 출처가 있는 공용 또는 프로젝트 원자노트로 정리한다.

## Steps

1. `.agents/skills/knowledge-ingest/SKILL.md`를 사용한다.
2. `vault-search`로 기존 최종 참조와 잠정 노트를 먼저 찾는다.
3. 재사용 지식은 `wiki/notes/`, 프로젝트 고유 지식은 `projects/<id>/notes/`로 보낸다.
4. 같은 의미는 기존 노트를 보완하고 충돌은 `disputed`로 표시한다.
5. `wiki/inbox/drop/` 원본은 수정·이동·삭제하지 않는다.
6. 최종 SSOT를 변경하지 않는다. 요청받은 경우에만 `outputs/promotion-candidates/`에 전달 후보를 작성한다.
7. 현재 프로젝트 doctor를 실행한다.
8. 생성, 수정, 충돌, 격리, 전달 후보 경로만 짧게 보고한다.
