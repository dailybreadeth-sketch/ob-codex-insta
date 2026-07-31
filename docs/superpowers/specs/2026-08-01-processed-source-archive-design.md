# 완료 원본 보관함 설계

- 상태: 승인됨
- 작성일: 2026-08-01
- 대상 볼트: `/Users/hejjoon/Workspace/osdn_codex`
- 목표: `inbox/raw/`를 미처리 대기열로 유지하고, 검증된 원본을 케밥 파일명으로 월별 완료 보관함에 안전하게 축적한다.

## 1. 확정된 결정

1. `inbox/raw/`에는 아직 완료되지 않은 원본만 둔다.
2. 완료 원본은 `inbox/processed/YYYY-MM/`에 보관한다.
3. 원본 바이트는 변경하지 않는다. 완료 처리 중 경로와 파일명만 바꿀 수 있다.
4. 완료 파일명은 `YYYY-MM-DD--english-kebab-topic.<ext>` 형식을 사용한다.
5. 같은 경로에 다른 내용이 충돌하면 확장자 앞에 `--<sha256 앞 8자리>`를 붙인다.
6. 실패하거나 판독할 수 없는 원본은 `inbox/raw/`에 남기고 `inbox/quarantine/`에는 짧은 실패 사유만 기록한다.
7. 원자노트와 일반 문서의 출처 경로는 완료 보관함의 실제 경로를 가리켜야 한다.
8. SSOT의 출처 경로 변경은 내용 변경이 아닌 기계적 경로 변경이어도 사전에 diff 승인을 받는다.

## 2. 폴더 계약

```text
inbox/
├── raw/                       # 미처리·처리 실패 원본 대기열
├── processed/
│   └── YYYY-MM/               # 검증 완료 원본의 불변 보관함
└── quarantine/                # 판독 실패 원본의 짧은 진단 문서
```

`processed/`에 들어간 파일은 다시 편집하지 않는다. 새로운 수정본이 투입되면 `raw/`에서 별도 원본으로 처리하고, 해시가 다르면 새 완료 원본으로 보관한다.

## 3. 완료 판정

원본은 다음 조건을 모두 만족할 때만 `processed/`로 이동한다.

1. 파일을 읽고 SHA-256을 계산할 수 있다.
2. 기존 지식 검색과 중복·충돌 판정이 끝났다.
3. 필요한 원자노트 생성 또는 보강이 완료됐다. 동일 자료라 새 노트가 필요 없는 경우에는 기존 노트와의 연결이 확인됐다.
4. 생성·수정된 원자노트가 메타데이터와 파일명 검증을 통과한다.
5. 관련 프로젝트 doctor와 볼트 quick doctor가 통과한다.
6. 원본을 참조하는 비보호 문서의 경로를 새 완료 경로로 바꿀 수 있다.
7. SSOT가 원본의 기존 경로를 참조하면 승인된 경로 변경 diff가 있다.

조건 하나라도 충족하지 못하면 원본은 `raw/`에 남는다. 부분 완료를 이유로 원본을 먼저 이동하지 않는다.

## 4. 파일명과 충돌 처리

기본 형식:

```text
YYYY-MM-DD--english-kebab-topic.ext
```

규칙:

- 날짜는 최초 투입일을 사용한다.
- topic은 영문 소문자, 숫자, 하이픈만 사용한다.
- 확장자는 원본 형식을 유지하고 소문자로 정규화한다.
- 이미 올바른 이름이면 변경하지 않는다.
- 같은 목적지 이름과 같은 SHA-256이면 중복 이동하지 않고 기존 완료 원본을 재사용한다.
- 같은 목적지 이름이지만 SHA-256이 다르면 `YYYY-MM-DD--english-kebab-topic--<sha8>.ext`를 사용한다.
- 파일명 변경 전후의 SHA-256이 같아야 한다.

## 5. 처리 순서와 실패 복구

```text
inventory → fingerprint → ingest/merge → validate → plan references
→ approve SSOT diff when needed → move → rewrite references → verify
```

- 이동 전 목적지, 해시, 참조 문서, SSOT 후보를 포함한 계획을 만든다.
- 이동과 비보호 참조 갱신 후 검증이 실패하면 참조를 되돌리고 원본을 기존 `raw/` 경로로 복원한다.
- 감사 기록에는 이전 경로, 새 경로, 해시, 결과만 남기고 문서 본문이나 긴 명령 출력은 남기지 않는다.
- quarantine은 원본 저장소가 아니다. 원본은 항상 `raw/`에 남는다.

## 6. 기존 원본 마이그레이션

현재 `inbox/raw/`의 파일은 일괄 완료로 간주하지 않는다. 각 파일에 대해 다음 상태를 판정한다.

- `ready`: 출처 연결과 검증이 완료되어 이동 가능
- `needs-enrichment`: 기존 노트 보강 후 재검증 필요
- `needs-migration`: 구형 노트 스키마 또는 파일명 정리 필요
- `disputed`: 충돌 보고와 상태 정리가 필요
- `unreadable`: `raw/` 유지 및 quarantine 사유 기록

모든 `ready` 파일은 월별 보관함으로 이동한다. 나머지는 필요한 작업을 마친 뒤 같은 완료 게이트를 다시 통과한다. 기존 노트·본문·SSOT의 `inbox/raw/...` 링크는 실제 이동이 승인되고 성공한 파일에 대해서만 `inbox/processed/YYYY-MM/...`로 갱신한다.

## 7. 운영 규칙 변경 범위

다음 계약을 같은 의미로 맞춘다.

- 루트 `AGENTS.md`
- `.agents/skills/knowledge-ingest/SKILL.md`
- `.agents/workflows/knowledge-ingest.md`
- `.agents/rules/osdn-vault.md`
- 관련 시스템 정책·진단·테스트
- Codex 및 Antigravity용 운영 문서

`knowledge-ingest`의 완료 보고에는 생성·수정·충돌·격리·SSOT 후보와 함께 `processed` 경로를 포함한다.

## 8. 검증 기준

- `raw/`에는 미완료 원본만 남는다.
- `processed/YYYY-MM/`의 모든 파일명은 확정된 케밥 규칙을 통과한다.
- 이동 전후 SHA-256이 같다.
- 모든 원자노트 `sources` 경로가 존재한다.
- 본문의 로컬 원본 링크가 존재한다.
- 관련 프로젝트 doctor와 quick doctor가 통과한다.
- 재실행해도 완료 원본이 중복 생성되거나 다시 이동하지 않는다.
- 승인되지 않은 SSOT 변경은 발생하지 않는다.
