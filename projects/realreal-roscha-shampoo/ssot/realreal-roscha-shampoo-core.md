---
type: ssot
status: approved
owner: project-owner
last_verified: 2026-07-31
sources:
  - ../notes/entity--realreal-roscha-shampoo.md
  - ../notes/procedure--realreal-roscha-shampoo-use-and-precautions.md
  - ../notes/concept--realreal-roscha-shampoo-formulation.md
  - ../notes/specification--realreal-roscha-shampoo-ingredient-composition.md
  - ../notes/specification--realreal-roscha-shampoo-quality-safety.md
  - ../notes/policy--realreal-roscha-shampoo-marketing-compliance.md
  - ../notes/pricing--realreal-roscha-shampoo-wadiz-rewards.md
---

# 레알레알 로스카 샴푸 코어 SSOT

## 목적과 범위

이 문서는 레알레알 로스카 샴푸의 제품 정체성, 사용법, 처방·품질·안전성, 마케팅 표현, 와디즈 가격안을 위한 현재 운영 기준이다. 아래 레지스트리의 Authority와 Usage를 우선하며, 원본 증빙이 없는 제품·효능·안전·인증 주장을 확정 사실로 취급하지 않는다.

## 현재 운영 기준

- 각 행의 `Usage`가 해당 판단의 대외·내부 취급을 결정한다. `source-reported` 사실은 행에 명시된 `conditional`, `blocked`, 또는 `internal-only` 범위를 벗어나 사용하지 않는다.
- `approved` 정책은 제품 사실의 독립 검증 여부와 관계없이 현재 표현 통제 기준으로 적용한다.
- 가격·리워드 수치는 기획 데이터이며, 현재 라벨·운영안·게시 조건과 대조되기 전에는 확정 제품 사실이나 대외 제안으로 사용하지 않는다.

## 클레임 레지스트리

| ID | Kind | Area | Canonical decision | Authority | Usage | Review trigger | Primary note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SHAMPOO-001 | fact | Product identity | Treat product name, 500 ml size, bubble-foam cleanser category, and KRW 69,000 MSRP as source-reported until the current label and operating price are confirmed. | source-reported | conditional | Current label and operating price confirmation | [entity--realreal-roscha-shampoo.md](../notes/entity--realreal-roscha-shampoo.md) |
| SHAMPOO-002 | fact | Product identity and packaging | Treat B2C/B2B naming, manufacturer, responsible seller, aluminum can, and metered pump as source-reported. | source-reported | conditional | Current label, official product specification, and package confirmation | [entity--realreal-roscha-shampoo.md](../notes/entity--realreal-roscha-shampoo.md) |
| SHAMPOO-003 | fact | Use procedure | Use the wet, apply foam, massage, and rinse procedure only after current label confirmation. | source-reported | conditional | Current label confirmation | [procedure--realreal-roscha-shampoo-use-and-precautions.md](../notes/procedure--realreal-roscha-shampoo-use-and-precautions.md) |
| SHAMPOO-004 | fact | Precautions | Use source-reported precautions only after comparison with the current legal label requirements. | source-reported | conditional | Current legal-label requirements comparison | [procedure--realreal-roscha-shampoo-use-and-precautions.md](../notes/procedure--realreal-roscha-shampoo-use-and-precautions.md) |
| SHAMPOO-005 | fact | Formulation concept | Treat plant-water base and instant bubble-foam formulation as source-reported product concepts. | source-reported | conditional | Current label and manufacturer formulation confirmation | [concept--realreal-roscha-shampoo-formulation.md](../notes/concept--realreal-roscha-shampoo-formulation.md) |
| SHAMPOO-006 | fact | Quantified and efficacy claims | Block quantified 1 g dosing, rinse-time reduction, water saving, irritation blocking, pore adsorption, and preservative-reduction claims until direct evidence exists. | source-reported | blocked | Direct evidence and current regulatory review | [concept--realreal-roscha-shampoo-formulation.md](../notes/concept--realreal-roscha-shampoo-formulation.md) |
| SHAMPOO-007 | fact | Ingredient composition | Treat the 34-ingredient, 100% formulation and individual percentages as source-reported until manufacturer formulation and ingredient specifications are obtained. | source-reported | blocked | Manufacturer formulation and ingredient specifications | [specification--realreal-roscha-shampoo-ingredient-composition.md](../notes/specification--realreal-roscha-shampoo-ingredient-composition.md) |
| SHAMPOO-008 | fact | Lot quality | Keep Lot BC451Q manufacture date, expiry, pH, density, and microbial results internal until the original COA is reviewed. | source-reported | internal-only | Original COA review | [specification--realreal-roscha-shampoo-quality-safety.md](../notes/specification--realreal-roscha-shampoo-quality-safety.md) |
| SHAMPOO-009 | fact | Safety and transport | Block non-irritating, flash-point, transport, sterile, and general safety claims until original MSDS and regulatory documents are reviewed. | source-reported | blocked | Original MSDS and regulatory-document review | [specification--realreal-roscha-shampoo-quality-safety.md](../notes/specification--realreal-roscha-shampoo-quality-safety.md) |
| SHAMPOO-010 | policy | Prohibited marketing claims | Block hair-loss treatment or prevention, hair growth, disease improvement, inflammation treatment, sterilization, face-lifting, wrinkle, and contour claims. | approved | blocked | Proposed policy revision with direct evidence and current regulatory review | [policy--realreal-roscha-shampoo-marketing-compliance.md](../notes/policy--realreal-roscha-shampoo-marketing-compliance.md) |
| SHAMPOO-011 | policy | Conditional marketing language | Allow scalp-cleansing, mild acidic cleansing, and fresh scalp-balance language only after current substantiation and regulatory review. | approved | conditional | Current substantiation and regulatory review | [policy--realreal-roscha-shampoo-marketing-compliance.md](../notes/policy--realreal-roscha-shampoo-marketing-compliance.md) |
| SHAMPOO-012 | policy | Raw-material characteristics | Require `원료적 특성에 한함` when permitted raw-material characteristics are mentioned. | approved | conditional | Proposed raw-material characteristic language and required limitation wording | [policy--realreal-roscha-shampoo-marketing-compliance.md](../notes/policy--realreal-roscha-shampoo-marketing-compliance.md) |
| SHAMPOO-013 | policy | SNU evidence | Block claims of confirmed SNU clinical work or joint development unless formal evidence exists. | approved | blocked | Formal evidence and current regulatory review | [policy--realreal-roscha-shampoo-marketing-compliance.md](../notes/policy--realreal-roscha-shampoo-marketing-compliance.md) |
| SHAMPOO-014 | fact | Wadiz pricing and rewards | Keep Wadiz reward prices, discounts, gifts, and shipping terms as provisional plan data requiring confirmation at publication. | source-reported | internal-only | Publication-time confirmation of the current operating plan | [pricing--realreal-roscha-shampoo-wadiz-rewards.md](../notes/pricing--realreal-roscha-shampoo-wadiz-rewards.md) |

## 사용 가능·조건부·차단 안내

- `allowed`: 현재 `allowed` 항목은 없다. 대외 문구는 `conditional` 항목의 해당 조건을 충족한 경우에만 검토한다.
- `conditional`: 제품명·용량·카테고리·권장소비자가·B2C/B2B 명칭·제조 및 패키지 정보, 사용법·주의사항, 식물수·버블폼 콘셉트는 현재 라벨, 출시 사양, 법정 표시사항 또는 제조 근거를 확인한 뒤에만 사용한다. 두피 세정·마일드 약산성 세정·산뜻한 두피 밸런스 표현은 최신 근거와 규제 검토 후에만 사용한다. 원료 특성을 언급할 때는 `원료적 특성에 한함`을 함께 표기한다.
- `blocked`: 1 g 정량, 헹굼 시간·물 사용 절감, 자극 차단, 모공 흡착, 보존제 의존도 저감, 배합 비율, 무자극·인화점·운송·무균·일반 안전, 치료·방지·발모·질환 개선·염증 치료·살균·멸균·안면 리프팅·주름·윤곽, 확정된 서울대 임상·공동 개발 주장은 대외 사용하지 않는다.
- `internal-only`: Lot BC451Q의 제조일·사용기한·pH·비중·미생물 결과와 와디즈 리워드 가격·할인·증정·배송 조건은 원본 검토 또는 게시 시점의 운영 확인 전까지 내부 참고로만 사용한다.

## 증빙 공백

- 현재 제품 라벨, 출시 사양, 법정 표시사항, 제조 처방서, 원료 규격서와 전성분표가 없어 제품 정체성·사용법·처방·성분 표시를 독립 검증할 수 없다.
- Lot BC451Q의 원본 COA가 없어 제조일, 사용기한, pH, 비중, 미생물 결과를 확정할 수 없다.
- 원본 MSDS와 규제 문서가 없어 피부 자극, 인화점, 운송, 무균 및 일반 안전 주장을 검증할 수 없다.
- 제품별 직접 근거와 최신 규제 검토가 없어 정량·시간·물 사용·자극·흡착·보존제 관련 효과와 조건부 마케팅 표현을 대외 사용으로 전환할 수 없다.

## 가격 검토 트리거

와디즈 리워드, 할인율, 증정, 무료배송 또는 기타 배송 조건을 게시·변경·공시하려는 시점에는 현재 운영안과 플랫폼 조건을 대조하고 SHAMPOO-001 및 SHAMPOO-014를 재검토한다.

## 재검토 조건

- 현재 라벨, 출시 사양, 사용법 또는 법정 표시사항이 확보되거나 변경될 때 SHAMPOO-001부터 SHAMPOO-005를 재검토한다.
- 제조 처방서, 원료 규격서, 전성분표, 원본 COA 또는 원본 MSDS·규제 문서가 확보되면 SHAMPOO-005부터 SHAMPOO-009를 재검토한다.
- 새 광고·상세페이지·SNS·판매 페이지에 조건부 또는 차단된 표현을 사용하려는 요청이 있으면 SHAMPOO-006 및 SHAMPOO-010부터 SHAMPOO-013을 재검토한다.
- 와디즈 게시 또는 가격·리워드·배송 조건 변경 전에 SHAMPOO-001 및 SHAMPOO-014를 재검토한다.

## 연결된 노트와 원본

### 노트

- [제품 정체성](../notes/entity--realreal-roscha-shampoo.md)
- [사용법 및 주의사항](../notes/procedure--realreal-roscha-shampoo-use-and-precautions.md)
- [처방 콘셉트와 USP](../notes/concept--realreal-roscha-shampoo-formulation.md)
- [전성분 및 배합 사양](../notes/specification--realreal-roscha-shampoo-ingredient-composition.md)
- [품질·안전성 출처 기재](../notes/specification--realreal-roscha-shampoo-quality-safety.md)
- [마케팅 표현 준수 원칙](../notes/policy--realreal-roscha-shampoo-marketing-compliance.md)
- [와디즈 리워드 가격안](../notes/pricing--realreal-roscha-shampoo-wadiz-rewards.md)

### 원본

- [제품 원본](../../../inbox/raw/2026-07-31--product-realreal-roscha-shampoo.md)
