---
id: original-image-agent
status: active
type: software
updated: 2026-08-03
default_search_scope: project
active_skills: [vault-search, vault-doctor]
validation: []
---
# Original Image Agent

## 목적

여러 참고 이미지와 사용자가 권리를 보유한 제품·브랜드 자산을 바탕으로,
상업용 신규 이미지를 제작하고 사람의 최종 승인을 거쳐 내보내는 내부 도구다.

## 현재 상태

- 경량 오케스트레이터 설계 가설 작성 완료
- 목표 처리량: 최종 승인 이미지 하루 10장
- 구현 전 단일 작업 파일럿 검증 단계
- 설계 문서: `docs/superpowers/specs/2026-08-03-original-image-agent-design.md`
- 파일럿 핸드오프: `notes/2026-08-03-pilot-handoff.md`

## 읽기 전용 최종 참조

- 없음

## 다음 행동

- 새 Codex 작업에서 실제 참고자료와 제품 사진으로 후보 3장을 수동 생성한다.
- 파일럿 결과가 성공 기준을 충족한 뒤에만 구현 범위를 확정한다.
