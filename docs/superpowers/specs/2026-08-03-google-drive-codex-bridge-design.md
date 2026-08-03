# Google Drive–Codex 브리지 설계

- 날짜: 2026-08-03
- 상태: 사용자 승인 설계
- 기준: Easy · Light · Fast · Visible
- 1차 구현 범위: Google Drive 원자료 반입과 로컬 보존

## 1. 목적

Google Drive를 새 지식 시스템이나 동기화 저장소로 만들지 않고 Codex Research Lab의 수동 입출력 경계로 사용한다. 사용자는 `codex-inbox`에 원자료를 넣고 Codex에 한 번 명령한다. Codex는 자료를 검수해 불변 원본과 원자형 잠정 노트를 남긴다. 외부에 실제 발행된 Codex 결과물만 `codex-final`에 보관한다.

## 2. 확정된 Drive 경계

| 역할 | Drive 경로 | 폴더 ID |
|---|---|---|
| Codex 루트 | `osdn-codex/` | `1Z_CrOW0aZmozxiKn86T6ekWc-MayZnZl` |
| 원자료 입력 | `osdn-codex/codex-inbox/` | `1Fi52o1tVdCJM9MFXmmn1Y9R10oRc0VHm` |
| 발행 완료본 | `osdn-codex/codex-final/` | `1LSbZZ2vTSlGO8njvqujtIMal-AuwbX5r` |

Codex는 Drive 작업에서 위 세 폴더만 대상으로 삼는다. 플러그인의 계정 권한이 더 넓더라도 `osdn-claudecode/`, `RLRL-support/`, 개인 파일과 다른 Drive 경로는 검색·열람·수정하지 않는다.

## 3. 사용자 인터페이스

별도 동기화 서비스, 대시보드, 스케줄러, 새 슬래시 명령을 만들지 않는다.

- 원자료 처리: 사용자가 `인박스 처리해`라고 명령한다.
- 최종본 보관: 사용자가 외부 발행을 승인한 작업에서 발행 성공 후 Codex가 자동으로 `codex-final`에 보관한다.

모든 실행은 사용자 명령으로 시작한다. 자동 폴링과 자동 동기화는 두지 않는다.

## 4. 원자료 반입 흐름

```text
Drive codex-inbox
→ wiki/inbox/drop 임시 반입
→ 출처·중복·충돌·한계 검수
→ sources/<origin>/YYYY-MM 영구 보존
→ wiki/notes 또는 Codex 소유 프로젝트 notes에 원자형 잠정 지식 생성
→ 결과 보고
→ wiki/inbox/drop 비움 확인
```

### 4.1 임시 처리함

`wiki/inbox/drop/`은 대기열이자 작업 공간이며 보관소가 아니다. 처리 실행이 끝나면 성공·중복·실패 여부와 관계없이 `.gitkeep` 외 파일이 없어야 한다. 비정상 종료로 찌꺼기가 남았으면 다음 실행이 새 Drive 파일을 받기 전에 기존 파일부터 복구·보존·격리한다.

### 4.2 영구 원본

- Drive에서 반입한 완료 원본은 `sources/drive/YYYY-MM/`에 보존한다.
- 사용자가 로컬 `wiki/inbox/drop/`에 직접 넣은 완료 원본은 `sources/manual/YYYY-MM/`에 보존한다.
- 저장 파일명은 `YYYY-MM-DD--english-kebab-topic.<ext>` 형식을 사용한다.
- 같은 이름의 다른 Drive 파일이면 확장자 앞에 `--<Drive 파일 ID 앞 8자리>`를 붙인다. 같은 Drive 파일의 수정본이면 `--<Drive 수정 시각 UTC>`를 붙여 기존 버전을 덮어쓰지 않는다.
- Drive 비네이티브 파일은 원본 바이트를 보존한다.
- Google Docs, Sheets, Slides는 각각 DOCX, XLSX, PPTX로 내보내 보존한다.
- 각 보존 원본에는 `<보존 파일명 stem>--source.md` 출처 기록을 함께 둔다. 기록에는 Drive 파일 ID·원본 URL·원래 이름·MIME 유형·Drive 수정 시각·반입 시각·보존 파일 경로를 적는다.
- 원자 노트의 `sources`는 `wiki/inbox/drop/`이 아니라 영구 출처 기록을 가리킨다.

출처 기록이 반입 상태 원장을 겸하므로 별도 manifest 데이터베이스는 만들지 않는다. 같은 Drive 파일 ID와 수정 시각의 기록이 있으면 다시 처리하지 않는다. 같은 파일이 수정됐으면 새 버전을 보존하고 관련 노트를 재검토한다.

### 4.3 원자형 잠정 지식

원자료 하나는 0개 이상의 노트를 만들 수 있다. 노트 하나에는 주장, 개념, 결정, 절차, 개체 중 하나만 담는다. `draft`, `verified`, `disputed` 같은 지식 상태와 원자성은 별개다. Codex 노트는 최종 SSOT가 아니며 Claude/Antigravity로의 공식 승격은 사용자가 선별한 `outputs/promotion-candidates/`만 사용한다.

## 5. 실패와 격리

- Drive 원자료를 읽거나 처리하지 못하면 `wiki/inbox/quarantine/`에 파일 ID·URL·짧은 실패 사유만 기록하고 임시 사본은 제거한다. Drive 원본은 그대로 남는다.
- 사용자가 로컬로만 넣은 원자료를 처리하지 못하면 원본 바이트를 `wiki/inbox/quarantine/files/`로 이동하고 짧은 실패 사유를 남긴다.
- 영구 보존이나 노트 작성이 부분적으로 실패하면 완료로 보고하지 않는다.
- 모든 실패 경로에서도 `wiki/inbox/drop/`은 비운다.
- Codex는 Drive 원본을 이동·이름 변경·삭제하지 않는다.

## 6. 발행 완료본 흐름

`codex-final`은 게시 전 작업 공간이 아니라 외부 발행 완료본 보관소다.

```text
Codex 소유 프로젝트에서 결과물 제작
→ 사용자 발행 승인
→ Instagram 등 외부 채널 발행
→ 발행 성공 확인
→ 실제 발행에 사용한 최종 파일을 codex-final/<project-id>/에 업로드
```

- 초안, 렌더링 중간본, 테스트 파일은 올리지 않는다.
- 외부 발행이 실패하면 `codex-final`에 올리지 않는다.
- Drive에 올라간 파일은 발행 사본이며 작업 원본과 변경 이력은 프로젝트와 Git에 남긴다.
- Codex는 Codex 소유 프로젝트 결과물만 발행·보관한다.
- Antigravity 소유 프로젝트와 `osdn-claudecode/`의 발행은 Antigravity가 담당한다.

Instagram 발행 자동화 자체는 별도 프로젝트다. 이번 1차 구현은 `codex-final`의 의미와 후속 업로드 계약만 고정한다.

## 7. 변경 범위

1차 구현은 기존 구조에 필요한 최소 변경만 한다.

- 루트 `AGENTS.md`: Drive 범위와 `drop` 비움 계약
- `.agents/skills/knowledge-ingest/SKILL.md`: Drive 반입, 영구 보존, 격리, 완료 보고 절차
- 필요한 로컬 디렉터리 골격: `sources/drive/`, `sources/manual/`, `wiki/inbox/quarantine/files/`
- 관련 시스템 정책·검증·테스트: 계약이 실제로 유지되는 데 필요한 부분만 수정

새 동기화 데몬, 별도 Drive API 클라이언트, 해시 데이터베이스, 대시보드, 자동 Drive 정리는 만들지 않는다. 설치된 Google Drive 플러그인의 파일 검색·가져오기·업로드 기능을 사용한다.

## 8. 검증 기준

1. `인박스 처리해` 실행은 지정된 `codex-inbox`의 직접 자식만 읽는다.
2. 처리된 Drive 원본과 출처 기록이 `sources/drive/YYYY-MM/`에 존재한다.
3. 생성·수정된 노트의 `sources`가 영구 출처 기록을 가리킨다.
4. 동일 Drive 파일을 다시 처리해도 보존본과 노트가 중복 생성되지 않는다.
5. 수정된 Drive 파일은 새 버전으로 보존되고 관련 노트가 재검토된다.
6. 성공·중복·실패 후 `wiki/inbox/drop/`에는 `.gitkeep` 외 파일이 없다.
7. 실패 원본 또는 진단이 격리 규칙에 따라 보존된다.
8. Drive 원본과 범위 밖 폴더는 변경되지 않는다.
9. 완료 보고는 생성·수정·중복·충돌·격리·보존 경로를 짧게 표시한다.
10. 전체 테스트, vault doctor, 링크 검사, `git diff --check`가 통과한다.
