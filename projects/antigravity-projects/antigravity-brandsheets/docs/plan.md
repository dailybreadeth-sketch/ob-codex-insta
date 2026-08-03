# 브랜드시트 디자인 템플릿 시스템 개편 계획

데이터(브랜드 정보)와 프레젠테이션(디자인 CSS/HTML)을 완전히 분리하여, 하나의 데이터로 여러 디자인을 갈아끼울 수 있는 템플릿 엔진 구조로 변경합니다.

## User Review Required
> [!IMPORTANT]
> - **파이썬 Jinja2 도입**: 정적 HTML 관리가 아닌, 파이썬 기반 `Jinja2` 엔진을 사용하여 JSON 데이터와 HTML 템플릿을 동적으로 결합하는 방식을 제안합니다.
> - 이 방식을 적용하려면 파이썬 환경에 `jinja2` 패키지가 필요합니다. (필요 시 자동 설치 진행)

## Proposed Changes

### 1. 데이터 파일 분리
- `inputs/brand_data.json` 신규 생성
- 텍스트 정보(비전, 미션, 핵심가치, 색상 코드 등)를 JSON 구조화

### 2. 템플릿 변수화
- `templates/template1.html` (SaaS 디자인)
- `templates/template2.html` (노션 디자인)
- 기존 HTML 내 고정 텍스트를 `{{ brand.vision }}`과 같은 Jinja2 변수로 치환

### 3. [MODIFY] `src/main.py`
데이터와 템플릿을 결합하여 최종 HTML을 생성하는 렌더러 역할을 하도록 파이썬 코드 수정
- 실행 예: `python3 src/main.py --template 1` -> 템플릿 1 적용된 `outputs/brandsheet.html` 생성

## Verification Plan
- JSON 데이터를 기반으로 템플릿 1과 2를 각각 렌더링하고, 생성된 `outputs/brandsheet.html`이 브라우저에서 디자인 깨짐 없이 정상 출력되는지 검증합니다.
