---
type: ssot
status: approved
owner: project-owner
last_verified: 2026-07-31
sources:
  - ../notes/entity--realreal-roscha-head-skin.md
  - ../notes/procedure--realreal-roscha-head-skin-use.md
  - ../notes/specification--realreal-roscha-head-skin-ingredients.md
  - ../notes/concept--realreal-roscha-head-skin-packaging.md
  - ../notes/concept--realreal-roscha-head-skin-conditioning.md
  - ../notes/policy--realreal-roscha-head-skin-marketing-compliance.md
  - ../notes/policy--realreal-roscha-head-skin-b2b-appendix.md
  - ../notes/policy--realreal-roscha-head-skin-review-derived-copy.md
  - ../notes/insight--realreal-roscha-head-skin-customer-experience-themes.md
  - ../notes/strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md
---
# 레알레알 로스카 헤드스킨 코어 SSOT

## 목적과 범위

이 문서는 레알레알 로스카 헤드스킨의 현재 제품 지식, 대외 표현 제한, B2B/B2C 경계를 하나의 운영 기준으로 정리한다. 출처가 확인되지 않은 제품·임상·인증 주장은 확정하지 않으며, 아래 레지스트리의 authority와 usage를 우선한다.

## 현재 운영 기준

- 각 행의 `Usage` 상태가 해당 항목의 취급을 결정한다. `source-reported` 항목도 행에 명시된 대로 conditional, blocked, 또는 internal-only로만 다룬다.
- `source-reported`이면서 `blocked`인 항목은 조건부 사용이 아니라 차단 상태로 유지한다.
- `disputed` 사실은 모순이 해소될 때까지 대외 사용을 차단한다.
- `approved` 정책은 채널과 증빙 상태와 무관하게 적용한다.
- `internal-only` 가설은 조사·전략 설계에만 쓰며 광고 근거로 전환하지 않는다.

## 클레임 레지스트리

| ID | Kind | Area | Canonical decision | Authority | Usage | Review trigger | Primary note |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HEAD-001 | fact | Product identity | Treat the product name and leave-in scalp-and-hair toner category as source-reported pending current label confirmation. | source-reported | conditional | Current label confirmation | [entity--realreal-roscha-head-skin.md](../notes/entity--realreal-roscha-head-skin.md) |
| HEAD-002 | fact | Product specifications | Treat 500 ml, KRW 69,000, bubble foam, and pH 5.5 as source-reported specifications. | source-reported | conditional | Current label and release-specification confirmation | [entity--realreal-roscha-head-skin.md](../notes/entity--realreal-roscha-head-skin.md) |
| HEAD-003 | fact | Use procedure | Use the five-step post-shampoo leave-in procedure only after current label and dosing confirmation. | source-reported | conditional | Current label and dosing confirmation | [procedure--realreal-roscha-head-skin-use.md](../notes/procedure--realreal-roscha-head-skin-use.md) |
| HEAD-004 | fact | Ingredients and plant water | Keep purified-water presence and the 96% plant-water claim unresolved because the same source contradicts itself. | disputed | blocked | Current label, manufacturer formula, and raw-material specifications resolve the contradiction | [specification--realreal-roscha-head-skin-ingredients.md](../notes/specification--realreal-roscha-head-skin-ingredients.md) |
| HEAD-005 | fact | Packaging and certification | Treat aluminum barrier, recyclability, GRS certification, and refill claims as unverified. | source-reported | blocked | Certification evidence and package specifications | [concept--realreal-roscha-head-skin-packaging.md](../notes/concept--realreal-roscha-head-skin-packaging.md) |
| HEAD-006 | fact | Conditioning | Treat conditioning ingredients as source-reported and sensory benefits as conditional raw-material characteristics only. | source-reported | conditional | Current ingredient list and raw-material documentation | [concept--realreal-roscha-head-skin-conditioning.md](../notes/concept--realreal-roscha-head-skin-conditioning.md) |
| HEAD-007 | policy | Prohibited marketing claims | Block treatment, improvement, hair-loss prevention, hair-growth, face-lifting, confirmed SNU collaboration, and confirmed microbiome-clinical language. | approved | blocked | Direct evidence and current regulatory approval for a proposed exception | [policy--realreal-roscha-head-skin-marketing-compliance.md](../notes/policy--realreal-roscha-head-skin-marketing-compliance.md) |
| HEAD-008 | policy | Numerical sensory claims | Permit numerical cooling, redness, odor, moisture, or similar language only with direct evidence, current regulatory review, and required raw-material limitation wording. | approved | conditional | Direct evidence, current regulatory review, and limitation wording | [policy--realreal-roscha-head-skin-marketing-compliance.md](../notes/policy--realreal-roscha-head-skin-marketing-compliance.md) |
| HEAD-009 | policy | Sensitive-user safety | Block safety reassurance for pregnancy, breastfeeding, cancer recovery, or immediately post-procedure use until professional evidence exists. | approved | blocked | Professional evidence | [policy--realreal-roscha-head-skin-marketing-compliance.md](../notes/policy--realreal-roscha-head-skin-marketing-compliance.md) |
| HEAD-010 | policy | B2B appendix evidence | Restrict clinical and test figures in the B2B appendix to approved B2B, IR, or academic contexts after original reports are obtained. | approved | conditional | Original reports and approved B2B, IR, or academic context | [policy--realreal-roscha-head-skin-b2b-appendix.md](../notes/policy--realreal-roscha-head-skin-b2b-appendix.md) |
| HEAD-011 | policy | B2B-to-B2C separation | Block B2B appendix figures, especially face-lifting figures, from B2C detail pages, social media, and blogs. | approved | blocked | Proposed policy revision with direct evidence and current regulatory review | [policy--realreal-roscha-head-skin-b2b-appendix.md](../notes/policy--realreal-roscha-head-skin-b2b-appendix.md) |
| HEAD-012 | policy | Customer quotations | Allow customer quotations only after original-link, consent, advertising-disclosure, and edit-history checks. | approved | conditional | Original link, consent, disclosure, and edit-history checks | [policy--realreal-roscha-head-skin-review-derived-copy.md](../notes/policy--realreal-roscha-head-skin-review-derived-copy.md) |
| HEAD-013 | policy | Review-derived copy | Block causal, guaranteed, medical, 100% oil-free, and generalized efficacy interpretations derived from reviews. | approved | blocked | Direct product evidence and current regulatory approval for a proposed exception | [policy--realreal-roscha-head-skin-review-derived-copy.md](../notes/policy--realreal-roscha-head-skin-review-derived-copy.md) |
| HEAD-014 | hypothesis | Customer experience research | Keep customer experience themes as interview and survey hypotheses, not advertising evidence. | source-reported | internal-only | Interview and survey evidence | [insight--realreal-roscha-head-skin-customer-experience-themes.md](../notes/insight--realreal-roscha-head-skin-customer-experience-themes.md) |
| HEAD-015 | hypothesis | Competitor opportunity research | Keep the competitor unmet-need and post-shampoo opportunity as a strategy hypothesis pending reproducible data and customer research. | source-reported | internal-only | Reproducible data and customer research | [strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md](../notes/strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md) |

## 채널 제한

- B2C 상세페이지, SNS, 블로그에는 B2B 부록의 임상·시험 수치와 특히 안면 리프팅 수치를 사용하지 않는다.
- B2B·IR·학술 맥락의 임상·시험 수치는 원문 보고서 확보 후 승인된 맥락에서만 검토한다.
- 고객 인용은 원문 링크, 게시 동의, 광고성 표기, 수정 이력을 확인한 뒤에만 사용한다.
- 인터뷰·설문과 경쟁 기회 가설은 내부 조사·전략에 한정하며 대외 광고 근거로 사용하지 않는다.

## 모순 및 증빙 공백

- 같은 제품 원본이 정제수/Water를 전성분으로 제시하면서 정제수 배제와 식물수 96%를 함께 주장한다. 현재 라벨, 제조사 처방, 원료 규격서로 해소될 때까지 관련 주장은 차단한다.
- 알루미늄 배리어, 재활용성, GRS 인증, 리필 시스템은 인증서와 패키지 사양이 필요하다.
- 제품명·카테고리·용량·가격·버블폼·pH·사용량은 현재 라벨과 출시 사양 확인이 필요하다.
- 임상·시험 수치, 서울대 협업, 마이크로바이옴 관련 표현은 원문 보고서 또는 공식 증빙이 필요하다.

## 검토 트리거

- 현재 라벨, 사용량, 주의사항 또는 출시 사양이 확보되거나 변경될 때
- 전성분, 식물수 산정 기준, 패키지·인증 증빙이 확보될 때
- 임상·시험 원문, 규제 검토, 고객 인용 동의 또는 원문 링크가 확보될 때
- B2B 부록을 B2C 채널에 재활용하려는 요청이 발생할 때
- VOC 또는 경쟁 기회 가설을 대외 주장으로 전환하려는 요청이 발생할 때

## 연결된 노트 및 원본

### 노트

- [제품 정체성](../notes/entity--realreal-roscha-head-skin.md)
- [사용 절차](../notes/procedure--realreal-roscha-head-skin-use.md)
- [전성분·식물수 배합 모순](../notes/specification--realreal-roscha-head-skin-ingredients.md)
- [알루미늄 패키지 콘셉트](../notes/concept--realreal-roscha-head-skin-packaging.md)
- [컨디셔닝 설계](../notes/concept--realreal-roscha-head-skin-conditioning.md)
- [마케팅 표현 제한](../notes/policy--realreal-roscha-head-skin-marketing-compliance.md)
- [B2B·학술 부록 격리](../notes/policy--realreal-roscha-head-skin-b2b-appendix.md)
- [리뷰 기반 카피 사용 제한](../notes/policy--realreal-roscha-head-skin-review-derived-copy.md)
- [고객 경험 테마](../notes/insight--realreal-roscha-head-skin-customer-experience-themes.md)
- [경쟁사 대비 기회 가설](../notes/strategy--realreal-roscha-head-skin-competitor-opportunity-hypothesis.md)

### 원본

- [제품 원본](../../../inbox/raw/2026-07-31--product-realreal-roscha-head-skin.md)
- [고객리뷰 원본](../../../inbox/raw/2026-07-31--customer-reviews-realreal-roscha-head-skin.md)
- [경쟁사 리뷰 분석 HTML](../../../inbox/raw/2026-07-31--competitor-premium-shampoo-review-analysis.html)
