# Project Lessons

## 사용 규칙

- 관련 작업 전에 ACTIVE 교훈만 읽는다.
- 검증된 근본 원인만 기록한다.
- 같은 교훈은 중복하지 않고 Repeat count만 올린다.
- 프로젝트 지침과 충돌하면 프로젝트 지침을 우선한다.
- 비밀번호, 토큰, 개인정보, 대화 전문, 긴 로그를 기록하지 않는다.

---

## 교훈 기록 형식

새 교훈은 다음 필드만 사용한다:

- ID: 중복되지 않는 교훈 번호
- Status: ACTIVE 또는 RETIRED
- Scope: 교훈이 적용되는 작업 범위
- Failure fingerprint: 같은 실패를 찾는 짧은 특징
- Verified root cause: 증거로 확인한 근본 원인
- Next-time rule: 다음에 지킬 한 문장 규칙
- Verification evidence: 수정 성공을 확인한 근거
- Repeat count: 같은 실패가 발생한 횟수

---

## Active Lessons

### L-001

- ID: L-001
- Status: ACTIVE
- Scope: 읽기 전용 검사와 검증 작업
- Failure fingerprint: 사용자가 파일 수정 금지를 명시했는데 Edit 도구를 실행함
- Verified root cause: 새 읽기 전용 지시보다 이전 수정 작업 흐름을 계속 따라 작업 범위를 잘못 적용함
- Next-time rule: 도구 실행 전에 현재 지시가 READ_ONLY인지 확인하고, READ_ONLY이면 생성·수정·삭제 도구를 사용하지 않는다.
- Verification evidence: 이후 `nl -ba .agents/workflows/dev.md`만 실행한 읽기 전용 감사에서 파일을 수정하지 않고 결과를 보고함
- Repeat count: 1

### L-002

- ID: L-002
- Status: ACTIVE
- Scope: ACTIVE 교훈 검색과 관련성 판정
- Failure fingerprint: 현재 작업과 맞는 ACTIVE 교훈이 있는데 관련 교훈 없음으로 보고함
- Verified root cause: 현재 작업 범위와 교훈 Scope를 비교하는 기준이 명확하지 않았음
- Next-time rule: 도구 실행 전에 현재 작업 범위를 먼저 분류하고, 모든 ACTIVE 교훈의 Scope와 비교한 뒤 관련 교훈을 선택한다.
- Verification evidence: start.md에 범위 비교 규칙을 추가한 뒤 새 대화의 /start에서 L-001이 관련 교훈으로 출력됨
- Repeat count: 1

### L-003

- ID: L-003
- Status: ACTIVE
- Scope: 브라우저 자동화 탭 이동 및 캡처
- Failure fingerprint: 클릭 이벤트 후 화면 전환이 캡처되지 않고 기존 화면이 동일하게 캡처됨
- Verified root cause: innerText 매칭 방식의 한계와 페이지 이동(navigation) 대기 로직 부재
- Next-time rule: 외부 링크 이동을 수반하는 탭 클릭 시에는 반드시 `href` 등 명확한 속성 기반 선택자를 사용하고, 클릭과 동시에 `expect_navigation()` 등으로 페이지 이동 완료를 대기한 뒤 캡처한다.
- Verification evidence: `main.py` 수정 후 AI 탭 클릭이 정상적으로 새 페이지를 로드하고 캡처됨을 확인
- Repeat count: 1

### L-004

- ID: L-004
- Status: ACTIVE
- Scope: 생성형 AI 웹 인터페이스 캡처 및 자동화
- Failure fingerprint: AI 응답이 완료되기 전에 캡처가 실행되어 '로딩 중'이나 불완전한 화면이 캡처됨
- Verified root cause: 일반적인 페이지 이동 대기(예: 3초)로는 스트리밍 방식으로 출력되는 AI 생성 시간을 감당하지 못했음
- Next-time rule: 생성형 AI의 답변 화면을 캡처할 때에는 스트리밍 출력 시간을 고려하여 충분히 넉넉한 고정 대기 시간(예: 15초 이상)을 주거나 답변 완료 텍스트/버튼이 렌더링되는 것을 명확히 대기한다.
- Verification evidence: `main.py`의 대기 시간을 15초로 늘린 뒤 AI 답변이 완성된 상태로 스크린샷이 캡처됨
- Repeat count: 1

### L-005

- ID: L-005
- Status: ACTIVE
- Scope: 브라우저 전체 화면 캡처(Full page screenshot) 자동화
- Failure fingerprint: `full_page=True` 옵션을 주었음에도 화면 아래쪽 내용이 잘리거나 찍히지 않음
- Verified root cause: 최근 웹페이지들은 사용자가 스크롤을 내리기 전까지 콘텐츠를 DOM에 렌더링하지 않는 지연 로딩(Lazy loading)을 사용하기 때문임
- Next-time rule: 긴 페이지의 전체 화면을 캡처할 때에는 캡처 실행 전에 스크립트를 통해 화면 맨 아래까지 충분히 강제 스크롤을 발생시켜 모든 렌더링을 유도한 뒤 캡처한다.
- Verification evidence: 마우스 휠 스크롤 로직 추가 후 잘리던 AI 탭 하단 내용이 모두 캡처됨
- Repeat count: 1
