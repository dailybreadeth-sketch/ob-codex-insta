---
name: generate-brandsheet
description: Use when the user invokes /브랜드시트 or asks to create a new Brand Sheet HTML from guidelines.
---

# 브랜드시트 생성 스킬 (Brand Sheet Generator)

사용자가 `/브랜드시트` 명령어를 입력하거나 브랜드시트 생성을 요청할 때 발동합니다.

## 🛠 실행 절차

1. **정보 수집**: 사용자가 채팅창에 제공한 정보나 지목한 가이드라인 파일(예: `wiki/inbox/drop/` 내부 문서)을 읽어 브랜드 핵심 정보(Vision, Mission, Core Values, Tone & Manner, Color Palette 등)를 추출합니다.
2. **템플릿 로드**: 본 스킬 디렉토리 하위의 `resources/brandsheet-template.html` 파일을 `view_file` 도구로 읽어옵니다.
   - 해당 템플릿에는 브라우저 네이티브 테마 스위처(SaaS, Notion, Cursor 3종 테마)가 내장되어 있습니다.
3. **내용 치환**: 템플릿 HTML 파일 내의 임시 텍스트를 추출한 새 브랜드 정보로 교체합니다. (CSS 구조나 테마 스크립트는 훼손하지 않습니다.)
   - 로고나 제품 이미지 경로가 주어졌다면 `<img>` 태그의 `src` 속성도 업데이트합니다.
4. **저장 및 보고**: 완성된 HTML 문서를 프로젝트 내 적절한 경로(예: `outputs/<brand>_brandsheet.html`)에 저장하고 사용자에게 완료를 보고합니다.

## ⚠️ 제약 사항
- 반드시 단일 HTML 문서 형태로 출력해야 합니다. (파이썬 렌더링 스크립트 작성 금지)
- 디자인 일관성을 위해 템플릿의 CSS 변수(`--bg-color` 등)나 HTML 클래스명은 변경하지 마십시오.
