# Brand Sheet Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 읽기 전용 브랜드 SSOT와 사용자가 지정한 자산으로 근거가 추적되는 벤토형 브랜드시트를 만들고, 승인된 HTML을 PNG와 PDF로 내보내는 경량 Codex 프로젝트를 구현한다.

**Architecture:** Codex 에이전트가 SSOT를 읽고 근거가 붙은 `brand-profile.json`을 작성하며, Python 모듈이 입력·스키마·자산·레이아웃 규칙을 결정적으로 검증하고 HTML을 조립한다. Codex 번들의 Node.js Playwright가 736px·320px 렌더링 검사와 PNG·PDF 출력을 담당하고, 모든 단계와 승인 상태는 `generation-report.json`에 기록한다.

**Tech Stack:** Python 3.12+, 표준 라이브러리, Pillow 12.2+, pytest 9.1+, HTML/CSS, Node.js, Playwright 1.62.0, Headless Chromium

## Global Constraints

- 브랜드 SSOT와 원본 자산은 읽기 전용으로 취급한다.
- 사용자가 명시한 파일만 읽고 입력 폴더 전체를 임의 탐색하지 않는다.
- 별도의 OpenAI API 호출 계층, 웹 서버, 데이터베이스, 멀티에이전트 오케스트레이션을 만들지 않는다.
- 템플릿은 `premium-bento-v1` 하나만 구현한다.
- 로고를 변형·재조합·필터링하지 않는다.
- 제품 이미지는 원본 비율을 유지하며 자동 크롭하지 않는다.
- 일반 본문은 14px, 라벨과 출처는 11px 미만으로 줄이지 않는다.
- 색상은 `White → Cream → Lime → Olive → Forest → Charcoal` 순으로 밝은 영역에서 어두운 영역으로 이동한다.
- 미확정 요소와 자료 충돌을 숨기지 않고 `generation-report.json`에 기록한다.
- 승인된 HTML과 PNG·PDF 출력은 같은 내용과 자산을 사용한다.
- 파일과 폴더 이름은 예약 파일을 제외하고 소문자 케밥 케이스를 사용한다.
- 실제 레알레알 SSOT와 원본 이미지는 fixture나 Git에 복사하지 않는다.

---

## File Map

```text
projects/brand-sheet-agent/
├── AGENTS.md                         # Codex 에이전트의 승인형 실행 절차
├── PROJECT.md                        # 상태, 검증 명령, 다음 행동
├── README.md                         # 사용법과 실행 예시
├── pyproject.toml                    # Python·pytest 설정
├── package.json                      # Playwright 1.62.0 휴대용 의존성 선언
├── bin/
│   └── brand-sheet                   # 한 개의 사용자 진입점
├── src/
│   ├── __init__.py
│   ├── schema.py                     # JSON 계약과 직렬화
│   ├── intake.py                     # 명시 입력만 검사·복사
│   ├── extract.py                    # Markdown 근거 위치와 프로필 초안 보조
│   ├── validate.py                   # 콘텐츠·자산·승인·색상 규칙
│   ├── compose.py                    # 승인 데이터를 RenderModel로 변환
│   ├── render.py                     # HTML/CSS·자산 패키지 생성
│   ├── browser.py                    # Node Playwright 실행 어댑터
│   ├── report.py                     # 검사·오류·승인 이력
│   └── cli.py                        # 상태 전이가 있는 서브커맨드
├── tools/
│   └── browser-runner.cjs            # Chromium 검사·PNG·PDF 출력
├── templates/
│   ├── premium-bento-v1.html
│   └── premium-bento-v1.css
├── fixtures/
│   └── sample-brand/
│       ├── guideline.md
│       ├── request.json
│       ├── brand-profile.json
│       ├── design-decisions.json
│       ├── build-fixtures.py
│       └── expected/
│           └── brand-sheet.png
├── tests/
│   ├── conftest.py
│   ├── schema-test.py
│   ├── intake-test.py
│   ├── extract-test.py
│   ├── validate-test.py
│   ├── compose-test.py
│   ├── render-test.py
│   ├── visual-test.py
│   ├── report-test.py
│   ├── cli-test.py
│   └── end-to-end-test.py
├── work/                              # 실행 중간물, Git 제외
└── outputs/                           # 승인 결과물, 기본 Git 제외
```

## Shared Runtime Contracts

모든 구현 작업은 아래 경로와 상태 전이를 그대로 사용한다.

```text
work/runs/<run-id>/
├── request.json
├── brand-profile.json
├── asset-manifest.json
├── design-decisions.json
├── generation-report.json
├── assets/
├── preview/
│   ├── index.html
│   ├── premium-bento-v1.css
│   └── assets/
└── exports/
    ├── brand-sheet.html
    ├── brand-sheet.png
    ├── brand-sheet.pdf
    └── assets/
```

상태 순서는 `intake-ready → content-valid → content-approved → rendered → verified → design-approved → exported`이다. 실패는 마지막 성공 상태를 보존하고 보고서에만 기록한다.

---

### Task 1: Project Runtime and Domain Schema

**Files:**
- Create: `projects/brand-sheet-agent/pyproject.toml`
- Create: `projects/brand-sheet-agent/package.json`
- Create: `projects/brand-sheet-agent/src/__init__.py`
- Create: `projects/brand-sheet-agent/src/schema.py`
- Create: `projects/brand-sheet-agent/tests/schema-test.py`
- Create: `projects/brand-sheet-agent/.gitignore`

**Interfaces:**
- Produces: `Fact`, `Color`, `Typography`, `BrandProfile`, `AssetEntry`, `AssetManifest`, `Approval`, `DesignDecisions`, `CheckResult`, `GenerationReport`
- Produces: `read_json(path: Path) -> dict[str, object]`
- Produces: `write_json(path: Path, value: object) -> None`
- Produces: every model's `from_dict(cls, data)` and `to_dict(self)`

- [ ] **Step 1: Write schema tests that define accepted and rejected JSON**

```python
# tests/schema-test.py
from pathlib import Path

import pytest

from src.schema import BrandProfile, Fact, SchemaError, read_json, write_json


def valid_fact(value: str) -> dict[str, object]:
    return {
        "value": value,
        "basis": "ssot",
        "source": "guideline.md#vision",
        "status": "confirmed",
    }


def test_brand_profile_round_trip(tmp_path: Path) -> None:
    payload = {
        "brand_name": "Sample Brand",
        "mission": valid_fact("Restore balance."),
        "vision": valid_fact("Care for the environment."),
        "values": [valid_fact("Less is natural.")],
        "positioning": valid_fact("Premium headcare"),
        "targets": [valid_fact("Intentional beauty customers")],
        "personality": [valid_fact("Calm")],
        "voice": valid_fact("Sensory without exaggeration"),
        "use_words": ["balance", "ritual"],
        "avoid_words": ["miracle", "cure"],
        "slogan": valid_fact("Make room for nature."),
        "colors": [{
            "hex": "#FFFFFF", "role": "white", "basis": "ssot",
            "source": "guideline.md#colors", "status": "confirmed",
        }],
        "typography": [{
            "script": "latin", "family": "Inter", "weights": [400, 500],
            "basis": "ssot", "source": "guideline.md#typography", "status": "confirmed",
        }],
    }
    profile = BrandProfile.from_dict(payload)
    target = tmp_path / "brand-profile.json"
    write_json(target, profile.to_dict())
    assert BrandProfile.from_dict(read_json(target)).to_dict() == payload


@pytest.mark.parametrize("status", ["likely", "draft", "unknown"])
def test_rejects_unapproved_fact_status(status: str) -> None:
    fact = valid_fact("value")
    fact["status"] = status
    with pytest.raises(SchemaError, match="status"):
        Fact.from_dict(fact)
```

- [ ] **Step 2: Run the schema test and verify it fails because the module is absent**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest -q tests/schema-test.py`

Expected: FAIL with `ModuleNotFoundError: No module named 'src.schema'`.

- [ ] **Step 3: Add runtime manifests and pytest collection for kebab-case tests**

```toml
# pyproject.toml
[project]
name = "brand-sheet-agent"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["Pillow>=12.2,<13"]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["*-test.py"]
pythonpath = ["."]
addopts = "-q"
```

```json
{
  "name": "brand-sheet-agent-browser",
  "private": true,
  "version": "0.1.0",
  "devDependencies": {
    "playwright": "1.62.0"
  }
}
```

Append these entries to the project `.gitignore`:

```gitignore
work/runs/
outputs/*/
fixtures/sample-brand/generated/
node_modules/
.pytest_cache/
__pycache__/
```

- [ ] **Step 4: Implement strict dataclasses and atomic JSON I/O**

Use these exact string domains in `src/schema.py`:

```python
FACT_STATUSES = {"confirmed", "missing", "conflict"}
FACT_BASES = {"ssot", "user-approved"}
ASSET_ROLES = {
    "logo-primary", "logo-symbol", "product-primary",
    "product-secondary", "mood", "palette-reference",
}
PURPOSES = {"internal-share", "vendor-handoff", "presentation"}
RUN_STATES = {
    "intake-ready", "content-valid", "content-approved", "rendered",
    "verified", "design-approved", "exported",
}
```

Implement the models with these fields:

```python
@dataclass(frozen=True)
class Fact:
    value: str
    basis: str
    source: str
    status: str

@dataclass(frozen=True)
class Color:
    hex: str
    role: str
    basis: str
    source: str
    status: str

@dataclass(frozen=True)
class Typography:
    script: str
    family: str
    weights: tuple[int, ...]
    basis: str
    source: str
    status: str

@dataclass(frozen=True)
class BrandProfile:
    brand_name: str
    mission: Fact
    vision: Fact
    values: tuple[Fact, ...]
    positioning: Fact
    targets: tuple[Fact, ...]
    personality: tuple[Fact, ...]
    voice: Fact
    use_words: tuple[str, ...]
    avoid_words: tuple[str, ...]
    slogan: Fact
    colors: tuple[Color, ...]
    typography: tuple[Typography, ...]

@dataclass(frozen=True)
class AssetEntry:
    original_file: str
    render_file: str
    role: str
    fit: str
    crop: str
    source: str
    width: int
    height: int
    mime: str
    sha256: str

@dataclass(frozen=True)
class AssetManifest:
    assets: tuple[AssetEntry, ...]

@dataclass(frozen=True)
class Approval:
    stage: str
    approved_by: str
    approved_at: str

@dataclass(frozen=True)
class DesignDecisions:
    template: str
    section_columns: tuple[dict[str, str], ...]
    color_order: tuple[str, ...]
    color_areas: tuple[dict[str, str], ...]
    gallery_columns: tuple[float, ...]
    copy_edits: tuple[dict[str, str], ...]
    revision_requests: tuple[dict[str, str], ...]
    approvals: tuple[Approval, ...]

@dataclass(frozen=True)
class CheckResult:
    code: str
    level: str
    passed: bool
    message: str

@dataclass(frozen=True)
class GenerationReport:
    run_id: str
    state: str
    checks: tuple[CheckResult, ...]
    events: tuple[dict[str, str], ...]
```

`write_json` must create the parent directory, write UTF-8 JSON to a sibling temporary file, then replace the target with `Path.replace`. It must use `ensure_ascii=False`, `indent=2`, and a trailing newline.

Apply the same `FACT_BASES` and source-string rules to `Color` and `Typography`. Validate uppercase six-digit hex values, positive integer font weights, unique color roles, and unique typography scripts. Each `section_columns` item has only `section` and `columns`; each `color_areas` item has only `hex` and `areas`; each `copy_edits` item has only `field`, `before`, `after`, and `source`; each `revision_requests` item has only `category`, `detail`, and `at`. `revision_requests[*].category` accepts only `content`, `hierarchy`, `color-flow`, `image-composition`, or `typography`.

- [ ] **Step 5: Run the schema tests and the full project test command**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest`

Expected: PASS with all schema tests collected from `schema-test.py`.

- [ ] **Step 6: Commit Task 1**

```bash
git add projects/brand-sheet-agent/.gitignore projects/brand-sheet-agent/pyproject.toml projects/brand-sheet-agent/package.json projects/brand-sheet-agent/src/__init__.py projects/brand-sheet-agent/src/schema.py projects/brand-sheet-agent/tests/schema-test.py
git commit -m "feat(brand-sheet-agent): define runtime contracts"
```

---

### Task 2: Explicit Intake and Asset Manifest

**Files:**
- Create: `projects/brand-sheet-agent/src/intake.py`
- Create: `projects/brand-sheet-agent/tests/intake-test.py`

**Interfaces:**
- Consumes: `AssetEntry`, `AssetManifest`, `PURPOSES`, `read_json`, `write_json`
- Produces: `RequestSpec.from_dict(data: dict[str, object], base_dir: Path) -> RequestSpec`
- Produces: `create_run(request_file: Path, project_root: Path) -> Path`
- Produces: `inspect_asset(path: Path, role: str, render_file: Path) -> AssetEntry`
- Produces: `palette_candidates(manifest: AssetManifest, limit: int = 6) -> tuple[str, ...]`

- [ ] **Step 1: Write failing tests for explicit-file-only intake**

```python
# tests/intake-test.py
from pathlib import Path

import pytest
from PIL import Image

from src.intake import IntakeError, create_run
from src.schema import read_json


def make_png(path: Path, size: tuple[int, int]) -> None:
    Image.new("RGB", size, "#1B4A30").save(path)


def test_intake_copies_only_declared_assets_and_records_hash(tmp_path: Path) -> None:
    ssot = tmp_path / "guideline.md"
    ssot.write_text("# Sample\n", encoding="utf-8")
    logo = tmp_path / "logo.png"
    ignored = tmp_path / "ignored.png"
    make_png(logo, (400, 200))
    make_png(ignored, (10, 10))
    request = tmp_path / "request.json"
    request.write_text(
        '{"run_id":"sample-run","purpose":"internal-share",'
        '"ssot":"guideline.md","assets":[{"file":"logo.png","role":"logo-primary"}]}',
        encoding="utf-8",
    )
    run_dir = create_run(request, tmp_path / "project")
    manifest = read_json(run_dir / "asset-manifest.json")
    assert [item["original_file"] for item in manifest["assets"]] == [str(logo.resolve())]
    assert not (run_dir / "assets" / ignored.name).exists()
    assert len(manifest["assets"][0]["sha256"]) == 64


def test_intake_rejects_directory_as_asset(tmp_path: Path) -> None:
    request = tmp_path / "request.json"
    request.write_text(
        '{"run_id":"bad-run","purpose":"internal-share","ssot":"request.json",'
        '"assets":[{"file":".","role":"logo-primary"}]}',
        encoding="utf-8",
    )
    with pytest.raises(IntakeError, match="regular file"):
        create_run(request, tmp_path / "project")


def test_intake_excludes_broken_image_and_records_failure(tmp_path: Path) -> None:
    (tmp_path / "guideline.md").write_text("# Sample\n", encoding="utf-8")
    (tmp_path / "broken.png").write_text("not an image", encoding="utf-8")
    request = tmp_path / "request.json"
    request.write_text(
        '{"run_id":"broken-asset","purpose":"internal-share","ssot":"guideline.md",'
        '"assets":[{"file":"broken.png","role":"mood"}]}',
        encoding="utf-8",
    )
    run_dir = create_run(request, tmp_path / "project")
    assert read_json(run_dir / "asset-manifest.json")["assets"] == []
    checks = read_json(run_dir / "generation-report.json")["checks"]
    assert any(item["code"] == "asset.unreadable" and not item["passed"] for item in checks)
```

- [ ] **Step 2: Run intake tests and confirm the missing implementation failure**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/intake-test.py`

Expected: FAIL importing `src.intake`.

- [ ] **Step 3: Implement request validation and non-destructive run creation**

`RequestSpec` must require:

```python
@dataclass(frozen=True)
class RequestSpec:
    run_id: str
    purpose: str
    ssot: Path
    assets: tuple[tuple[Path, str], ...]
```

Implementation rules:

```python
RUN_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

def resolve_declared_file(base_dir: Path, raw: str) -> Path:
    candidate = Path(raw)
    resolved = (base_dir / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()
    if not resolved.is_file():
        raise IntakeError(f"not a readable regular file: {raw}")
    return resolved
```

`create_run` must fail if `work/runs/<run-id>` already exists. It must copy only the declared SSOT to `work/runs/<run-id>/request-source/guideline.md` and declared images to deterministic names such as `assets/001-logo-primary.png`. It must never iterate through a parent directory.

- [ ] **Step 4: Implement raster inspection and SHA-256 preservation**

```python
def inspect_asset(path: Path, role: str, render_file: Path) -> AssetEntry:
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        width, height = image.size
        mime = Image.MIME.get(image.format or "", "application/octet-stream")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return AssetEntry(
        original_file=str(path),
        render_file=str(render_file),
        role=role,
        fit="contain",
        crop="forbidden",
        source="user-supplied",
        width=width,
        height=height,
        mime=mime,
        sha256=digest,
    )
```

Reject unknown roles, duplicate roles for `logo-primary` and `logo-symbol`, and request purposes outside `PURPOSES`. If a declared image is unreadable or smaller than 64×64, exclude only that asset, keep the remaining manifest, and add a bounded failing `asset.unreadable` or `asset.too-small` check to the report. A missing or unreadable SSOT still stops intake. Write `request.json`, `asset-manifest.json`, `generation-report.json` with state `intake-ready`, and this valid initial `design-decisions.json`:

```json
{
  "template": "premium-bento-v1",
  "section_columns": [],
  "color_order": [],
  "color_areas": [],
  "gallery_columns": [],
  "copy_edits": [],
  "revision_requests": [],
  "approvals": []
}
```

`palette_candidates` uses Pillow adaptive quantization on `palette-reference` when present, otherwise on the first valid product asset. It returns uppercase hex candidates sorted by pixel frequency, never marks them confirmed, and is used only in the visible warning when the profile has no confirmed color. If typography is missing, report Inter and Pretendard as unconfirmed default suggestions; never inject either into `brand-profile.json`.

- [ ] **Step 5: Run intake and schema tests**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/schema-test.py tests/intake-test.py`

Expected: PASS.

- [ ] **Step 6: Commit Task 2**

```bash
git add projects/brand-sheet-agent/src/intake.py projects/brand-sheet-agent/tests/intake-test.py
git commit -m "feat(brand-sheet-agent): add explicit asset intake"
```

---

### Task 3: Evidence Extraction Helper and Content Validation

**Files:**
- Create: `projects/brand-sheet-agent/src/extract.py`
- Create: `projects/brand-sheet-agent/src/validate.py`
- Create: `projects/brand-sheet-agent/tests/conftest.py`
- Create: `projects/brand-sheet-agent/tests/extract-test.py`
- Create: `projects/brand-sheet-agent/tests/validate-test.py`

**Interfaces:**
- Consumes: `BrandProfile`, `AssetManifest`, `DesignDecisions`, `Fact`
- Produces: `markdown_sections(path: Path) -> dict[str, tuple[int, int, str]]`
- Produces: `source_exists(source: str, sections: dict[str, tuple[int, int, str]]) -> bool`
- Produces: `validate_content(profile: BrandProfile, manifest: AssetManifest, sections: dict[str, tuple[int, int, str]]) -> tuple[CheckResult, ...]`
- Produces: `validate_design(profile: BrandProfile, manifest: AssetManifest, decisions: DesignDecisions) -> tuple[CheckResult, ...]`
- Produces: `require_approval(decisions: DesignDecisions, stage: str) -> None`

- [ ] **Step 1: Write failing tests for heading evidence and required content**

```python
# tests/extract-test.py
from pathlib import Path

from src.extract import markdown_sections, source_exists


def test_maps_markdown_headings_to_line_ranges(tmp_path: Path) -> None:
    path = tmp_path / "guideline.md"
    path.write_text("# Brand\nintro\n## Vision\nrestore balance\n## Voice\ncalm\n", encoding="utf-8")
    sections = markdown_sections(path)
    assert sections["vision"][:2] == (3, 4)
    assert source_exists("guideline.md#vision", sections)
    assert not source_exists("guideline.md#missing", sections)
```

```python
# tests/validate-test.py
def test_content_validation_rejects_confirmed_fact_without_source(valid_profile, valid_manifest, sections):
    profile = replace(valid_profile, vision=replace(valid_profile.vision, source=""))
    checks = validate_content(profile, valid_manifest, sections)
    assert any(check.code == "content.source-required" and not check.passed for check in checks)


def test_design_validation_requires_every_confirmed_color(valid_profile, valid_manifest, valid_decisions):
    decisions = replace(valid_decisions, color_order=("#FFFFFF",))
    checks = validate_design(valid_profile, valid_manifest, decisions)
    assert any(check.code == "design.color-coverage" and not check.passed for check in checks)
```

Import `replace` from `dataclasses` and the validation functions under test at the top of `validate-test.py`. Shared fixtures live in `tests/conftest.py`, not in a test module.

- [ ] **Step 2: Run the tests and verify missing-module failures**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/extract-test.py tests/validate-test.py`

Expected: FAIL importing `src.extract` and `src.validate`.

- [ ] **Step 3: Implement deterministic Markdown heading indexing**

`markdown_sections` must parse ATX headings only, slug ASCII text with lowercase kebab case, preserve Korean heading text as normalized lowercase text, and return line ranges without storing the complete SSOT in the report.

```python
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")

def heading_key(text: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-z가-힣]+", "-", text.casefold()).strip("-")
    return cleaned
```

If duplicate headings occur, append `-2`, `-3`, and so on. `source_exists` must compare the fragment after `#` with these keys.

- [ ] **Step 4: Implement content and design checks as pure functions**

Create shared fixtures in `tests/conftest.py`. `project_root` returns `Path(__file__).resolve().parents[1]`. `valid_profile` populates every `BrandProfile` field, color, and typography item with confirmed status and valid source anchors. `valid_manifest` creates one 800×300 primary logo PNG, two 800×800 product PNGs, and one 900×1600 mood PNG under `tmp_path`, then calls Task 2's `inspect_asset`. `valid_decisions` contains the exact seven section-column mappings, full color order and area assignments, expected gallery columns, no copy edits or revision requests, and no approvals; `approved_decisions` adds this exact content approval:

```python
Approval(stage="content", approved_by="user", approved_at="2026-08-03T09:00:00Z")
```

`validate_content` must emit these codes:

```text
content.required-field
content.source-required
content.source-missing
content.conflict-visible
content.logo-missing
content.typography-missing
content.colors-missing
asset.file-missing
asset.hash-mismatch
asset.crop-forbidden
asset.fit-contain
```

`validate_design` must emit:

```text
design.template
design.section-layout
design.color-coverage
design.color-flow
design.color-area
design.gallery-ratio
design.revision-category
design.content-approval
```

Source checks cover confirmed `Fact`, `Color`, and `Typography` items. `content.logo-missing`, `content.colors-missing`, and `content.typography-missing` are visible warnings that still require the later explicit content approval; malformed SSOT or unsupported structural input remains a hard failure.

Use WCAG relative luminance to confirm that `color_order` is non-increasing in brightness. Allow adjacent values within `0.03` luminance because lime and cream can be close. Require `template == "premium-bento-v1"` and the exact seven section-column entries from Task 4. Require every confirmed color once in `color_order` and at least one named layout area in `color_areas`. Compute expected gallery columns as `width / height`, rounded to four decimals, in manifest order for product and mood assets. Validate every revision category against the five-value schema domain.

- [ ] **Step 5: Implement approval gates without inferred consent**

```python
def require_approval(decisions: DesignDecisions, stage: str) -> None:
    if not any(item.stage == stage and item.approved_by == "user" for item in decisions.approvals):
        raise ValidationError(f"missing user approval: {stage}")
```

Valid stages are `content` and `design`. Timestamps must be RFC 3339 UTC strings written by the CLI; validation rejects blank or malformed timestamps.

- [ ] **Step 6: Run all tests**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest`

Expected: PASS.

- [ ] **Step 7: Commit Task 3**

```bash
git add projects/brand-sheet-agent/src/extract.py projects/brand-sheet-agent/src/validate.py projects/brand-sheet-agent/tests/conftest.py projects/brand-sheet-agent/tests/extract-test.py projects/brand-sheet-agent/tests/validate-test.py
git commit -m "feat(brand-sheet-agent): validate evidence and approvals"
```

---

### Task 4: Deterministic Bento Composition

**Files:**
- Create: `projects/brand-sheet-agent/src/compose.py`
- Create: `projects/brand-sheet-agent/tests/compose-test.py`

**Interfaces:**
- Consumes: approved `BrandProfile`, `AssetManifest`, `DesignDecisions`
- Produces: `RenderModel` dataclass
- Produces: `build_render_model(profile: BrandProfile, manifest: AssetManifest, decisions: DesignDecisions) -> RenderModel`
- Produces: `gallery_columns(manifest: AssetManifest) -> tuple[float, ...]`

- [ ] **Step 1: Write failing tests for layout slots, density, and gallery ratios**

```python
# tests/compose-test.py
from dataclasses import replace

import pytest

from src.compose import ComposeError, build_render_model, gallery_columns


def test_gallery_columns_preserve_full_image_ratios(valid_manifest):
    assert gallery_columns(valid_manifest) == (1.0, 1.0, 0.5625)


def test_builds_fixed_premium_bento_slots(valid_profile, valid_manifest, approved_decisions):
    model = build_render_model(valid_profile, valid_manifest, approved_decisions)
    assert model.template == "premium-bento-v1"
    assert [section.key for section in model.sections] == [
        "identity", "colors", "values", "personality-language",
        "typography", "gallery", "closing",
    ]
    assert model.body_min_px == 14
    assert model.label_min_px == 11


def test_rejects_overlong_copy_instead_of_shrinking_type(valid_profile, valid_manifest, approved_decisions):
    profile = replace(valid_profile, vision=replace(valid_profile.vision, value="가" * 241))
    with pytest.raises(ComposeError, match="content-density"):
        build_render_model(profile, valid_manifest, approved_decisions)
```

- [ ] **Step 2: Run the composition test and verify it fails**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/compose-test.py`

Expected: FAIL importing `src.compose`.

- [ ] **Step 3: Implement immutable render types and fixed section order**

```python
@dataclass(frozen=True)
class RenderSection:
    key: str
    columns: str
    payload: dict[str, object]

@dataclass(frozen=True)
class RenderModel:
    template: str
    brand_name: str
    colors: tuple[Color, ...]
    sections: tuple[RenderSection, ...]
    body_min_px: int = 14
    label_min_px: int = 11
```

Use these columns: identity `7:5`, colors `12`, values `4:4:4`, personality-language `5:7`, typography `6:6`, gallery from aspect ratios, closing `9:3`.

The corresponding decision records are exactly:

```python
(
    {"section": "identity", "columns": "7:5"},
    {"section": "colors", "columns": "12"},
    {"section": "values", "columns": "4:4:4"},
    {"section": "personality-language", "columns": "5:7"},
    {"section": "typography", "columns": "6:6"},
    {"section": "gallery", "columns": "aspect-ratio"},
    {"section": "closing", "columns": "9:3"},
)
```

- [ ] **Step 4: Implement density limits and no-copy-invention behavior**

Apply exact maximums before rendering:

```python
COPY_LIMITS = {
    "vision": 240,
    "mission": 240,
    "value": 100,
    "personality": 60,
    "voice": 180,
    "slogan": 100,
}
```

Do not truncate. Raise `ComposeError("content-density:<field>")`; the Codex agent must propose a source-preserving compression and obtain content approval again. Populate the render model only with `confirmed` facts. Add visible `missing` and `conflict` badges to a review payload, not to the polished sheet.

- [ ] **Step 5: Run all tests**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest`

Expected: PASS.

- [ ] **Step 6: Commit Task 4**

```bash
git add projects/brand-sheet-agent/src/compose.py projects/brand-sheet-agent/tests/compose-test.py
git commit -m "feat(brand-sheet-agent): compose premium bento model"
```

---

### Task 5: HTML/CSS Renderer and Asset Package

**Files:**
- Create: `projects/brand-sheet-agent/templates/premium-bento-v1.html`
- Create: `projects/brand-sheet-agent/templates/premium-bento-v1.css`
- Create: `projects/brand-sheet-agent/src/render.py`
- Create: `projects/brand-sheet-agent/tests/render-test.py`
- Modify: `projects/brand-sheet-agent/tests/conftest.py`

**Interfaces:**
- Consumes: `RenderModel`, `AssetManifest`, run directory
- Produces: `render_preview(run_dir: Path, project_root: Path) -> Path`
- Produces: `package_export_html(run_dir: Path) -> Path`

- [ ] **Step 1: Write failing renderer tests**

```python
# tests/render-test.py
from pathlib import Path

from src.render import render_preview


def test_render_escapes_copy_and_references_copied_assets(render_run: Path, project_root: Path) -> None:
    html_path = render_preview(render_run, project_root)
    html = html_path.read_text(encoding="utf-8")
    css = (html_path.parent / "premium-bento-v1.css").read_text(encoding="utf-8")
    assert "&lt;script&gt;" in html
    assert "<script>" not in html
    assert "assets/001-logo-primary.png" in html
    assert "object-fit: contain" in css
    assert "font-size: 14px" in css
    assert "font-size: 11px" in css
    assert "clamp(40px" in css
    assert "clamp(28px" in css
    assert "clamp(22px" in css
    assert "object-fit: cover" not in css
    assert "filter:" not in css


def test_render_keeps_gallery_after_typography(render_run: Path, project_root: Path) -> None:
    html = render_preview(render_run, project_root).read_text(encoding="utf-8")
    assert html.index('data-section="typography"') < html.index('data-section="gallery"')
```

- [ ] **Step 2: Run renderer tests and confirm failure**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/render-test.py`

Expected: FAIL importing `src.render`.

- [ ] **Step 3: Create the semantic template with fixed section markers**

`premium-bento-v1.html` must contain these top-level markers in this order:

```html
<main id="brand-sheet" data-template="premium-bento-v1">
  <section data-section="identity">${identity_html}</section>
  <section data-section="colors">${colors_html}</section>
  <section data-section="values">${values_html}</section>
  <section data-section="personality-language">${personality_language_html}</section>
  <section data-section="typography">${typography_html}</section>
  <section data-section="gallery">${gallery_html}</section>
  <footer data-section="closing">${closing_html}</footer>
</main>
```

The full document must include UTF-8 metadata, viewport metadata, a relative link to `premium-bento-v1.css`, and no remote script.

- [ ] **Step 4: Implement brand color bands and typography floors in CSS**

The stylesheet must define:

```css
:root {
  --body-min: 14px;
  --label-min: 11px;
  --grid-gap: 12px;
  --tile-radius: 20px;
}

.brand-body { font-size: var(--body-min); }
.brand-label { font-size: var(--label-min); }
.brand-essence { font-size: clamp(40px, 6vw, 56px); }
.section-title { font-size: clamp(28px, 4vw, 40px); }
.value-title { font-size: clamp(22px, 3vw, 30px); }
.brand-copy { font-size: clamp(15px, 2vw, 18px); }
.brand-image { display: block; width: 100%; height: auto; object-fit: contain; }
.brand-logo { display: block; width: 100%; height: auto; object-fit: contain; }

[data-section="identity"] { background: var(--white); }
[data-section="colors"] { background: var(--cream); }
[data-section="values"] { background: var(--lime); }
[data-section="personality-language"] { background: var(--olive); }
[data-section="typography"] { background: var(--forest); }
[data-section="gallery"], [data-section="closing"] { background: var(--charcoal); }
```

Do not define `transform`, `filter`, `clip-path`, fixed image heights, or `object-fit: cover` for logo and gallery assets. Use responsive 12-column CSS Grid at 736px and a single column at 320px.

- [ ] **Step 5: Implement atomic rendering with `string.Template` and `html.escape`**

`render_preview` must:

1. require content approval;
2. load the three JSON models;
3. call `build_render_model`;
4. escape every user or SSOT string with `html.escape`;
5. copy manifest assets from the run asset directory into `preview/assets` preserving their deterministic names;
6. render to `preview/index.html.tmp` and replace `preview/index.html`;
7. copy the CSS unchanged;
8. update state to `rendered` only after all files exist.

Use `<img>` width and height attributes from the manifest to prevent layout shift. Set gallery columns with `grid-template-columns: <ratio>fr ...` from the render model.

Extend `tests/conftest.py` with `render_run`, which serializes `valid_profile`, `valid_manifest`, and `approved_decisions` into one temporary run directory, and `rendered_preview`, which calls `render_preview` once and returns `preview/index.html`. Put the literal `<script>` string in the fixture's vision value so the escaping test exercises real input.

- [ ] **Step 6: Run all tests**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest`

Expected: PASS.

- [ ] **Step 7: Commit Task 5**

```bash
git add projects/brand-sheet-agent/templates/premium-bento-v1.html projects/brand-sheet-agent/templates/premium-bento-v1.css projects/brand-sheet-agent/src/render.py projects/brand-sheet-agent/tests/conftest.py projects/brand-sheet-agent/tests/render-test.py
git commit -m "feat(brand-sheet-agent): render premium bento preview"
```

---

### Task 6: Browser Audit, PNG, and PDF Export

**Files:**
- Create: `projects/brand-sheet-agent/tools/browser-runner.cjs`
- Create: `projects/brand-sheet-agent/src/browser.py`
- Create: `projects/brand-sheet-agent/tests/visual-test.py`

**Interfaces:**
- Consumes: rendered `preview/index.html`
- Produces: `resolve_browser_runtime(project_root: Path) -> BrowserRuntime`
- Produces: `audit_preview(html_path: Path, project_root: Path) -> tuple[CheckResult, ...]`
- Produces: `export_preview(html_path: Path, export_dir: Path, project_root: Path) -> tuple[Path, Path]`
- Node CLI: `browser-runner.cjs audit <html-path>` and `browser-runner.cjs export <html-path> <png-path> <pdf-path>`

- [ ] **Step 1: Write failing runtime and browser audit tests**

```python
# tests/visual-test.py
from pathlib import Path

from src.browser import audit_preview, resolve_browser_runtime


def test_resolves_codex_bundled_playwright(project_root: Path) -> None:
    runtime = resolve_browser_runtime(project_root)
    assert runtime.node.is_file()
    assert (runtime.node_modules / "playwright").is_dir()


def test_audit_reports_no_crop_or_overflow(rendered_preview: Path, project_root: Path) -> None:
    checks = audit_preview(rendered_preview, project_root)
    by_code = {item.code: item for item in checks}
    assert by_code["visual.images-loaded"].passed
    assert by_code["visual.no-crop"].passed
    assert by_code["visual.font-floor"].passed
    assert by_code["visual.type-hierarchy"].passed
    assert by_code["visual.color-flow"].passed
    assert by_code["visual.gallery-lower"].passed
    assert by_code["visual.no-overflow-736"].passed
    assert by_code["visual.no-overflow-320"].passed
```

- [ ] **Step 2: Run visual tests and confirm failure**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/visual-test.py`

Expected: FAIL importing `src.browser`.

- [ ] **Step 3: Implement deterministic Node and Playwright resolution**

Search in this exact order:

1. `BRAND_SHEET_NODE` and `BRAND_SHEET_NODE_MODULES` environment variables;
2. project-local `node_modules/playwright` plus `node` from PATH;
3. `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node` and its sibling `node_modules/playwright`.

Return a clear `BrowserUnavailable` error listing only attempted path names, not environment values. Never install dependencies automatically.

- [ ] **Step 4: Implement the Node browser runner**

For `audit`, load the file URL at viewport widths 736 and 320, wait for `document.fonts.ready`, and wait until every image has `complete && naturalWidth > 0`. Return JSON to stdout with these booleans:

```javascript
const audit = await page.evaluate(() => {
  const images = [...document.images];
  const textNodes = [...document.querySelectorAll('.brand-body, .brand-label')];
  const boxes = [...document.querySelectorAll('[data-section], .tile')];
  const px = (selector) => Number.parseFloat(getComputedStyle(document.querySelector(selector)).fontSize);
  const luminance = (rgb) => {
    const channels = rgb.match(/\d+(?:\.\d+)?/g).slice(0, 3).map((value) => {
      const c = Number(value) / 255;
      return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
  };
  const sections = [...document.querySelectorAll('#brand-sheet > [data-section]')];
  const levels = sections.map((node) => luminance(getComputedStyle(node).backgroundColor));
  const typography = document.querySelector('[data-section="typography"]');
  const gallery = document.querySelector('[data-section="gallery"]');
  return {
    imagesLoaded: images.every((img) => img.complete && img.naturalWidth > 0),
    noCrop: images.every((img) => {
      const style = getComputedStyle(img);
      return style.objectFit === 'contain' && style.clipPath === 'none';
    }),
    logoUntouched: [...document.querySelectorAll('.brand-logo')].every((img) => {
      const style = getComputedStyle(img);
      return style.filter === 'none' && style.transform === 'none';
    }),
    fontFloor: textNodes.every((node) => {
      const px = Number.parseFloat(getComputedStyle(node).fontSize);
      return px >= (node.classList.contains('brand-label') ? 11 : 14);
    }),
    typeHierarchy: px('.brand-essence') >= px('.section-title') &&
      px('.section-title') >= px('.value-title') && px('.value-title') >= px('.brand-copy'),
    colorFlow: levels.every((value, index) => index === 0 || value <= levels[index - 1] + 0.03),
    galleryLower: gallery.getBoundingClientRect().top >= typography.getBoundingClientRect().bottom,
    noOverflow: document.documentElement.scrollWidth <= document.documentElement.clientWidth &&
      boxes.every((box) => box.scrollWidth <= box.clientWidth + 1),
  };
});
```

For `export`, use viewport width 736, `page.screenshot({fullPage: true})`, and `page.pdf({printBackground: true, preferCSSPageSize: true})`. Fail if audit fails before writing either export.

- [ ] **Step 5: Implement the Python adapter and export packaging**

Run Node with a copied environment plus `NODE_PATH=<resolved node_modules>`. Parse stdout as JSON and map each value to stable codes:

```text
visual.images-loaded
visual.no-crop
visual.logo-untouched
visual.font-floor
visual.type-hierarchy
visual.color-flow
visual.gallery-lower
visual.no-overflow-736
visual.no-overflow-320
```

`export_preview` must copy `preview/index.html`, CSS, and assets to `exports/`, rename the HTML to `brand-sheet.html`, then call the runner to create `brand-sheet.png` and `brand-sheet.pdf` from that copied HTML. This guarantees all three outputs use the same package.

- [ ] **Step 6: Run visual and full tests**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/visual-test.py`

Expected: PASS with Playwright 1.62.0 and the installed Chromium.

Run: `python3 -m pytest`

Expected: PASS.

- [ ] **Step 7: Commit Task 6**

```bash
git add projects/brand-sheet-agent/tools/browser-runner.cjs projects/brand-sheet-agent/src/browser.py projects/brand-sheet-agent/tests/visual-test.py
git commit -m "feat(brand-sheet-agent): audit and export brand sheets"
```

---

### Task 7: Generation Report and Approval-Aware CLI

**Files:**
- Create: `projects/brand-sheet-agent/src/report.py`
- Create: `projects/brand-sheet-agent/src/cli.py`
- Create: `projects/brand-sheet-agent/bin/brand-sheet`
- Create: `projects/brand-sheet-agent/tests/report-test.py`
- Create: `projects/brand-sheet-agent/tests/cli-test.py`
- Modify: `projects/brand-sheet-agent/tests/conftest.py`
- Modify: `projects/brand-sheet-agent/AGENTS.md`

**Interfaces:**
- Consumes: all Tasks 1–6 interfaces
- Produces: `append_event(run_dir: Path, event: str, detail: str) -> None`
- Produces: `replace_checks(run_dir: Path, checks: tuple[CheckResult, ...]) -> None`
- Produces CLI commands: `intake`, `validate`, `approve-content`, `render`, `verify`, `approve-design`, `export`, `status`

- [ ] **Step 1: Write failing report redaction and state-gate tests**

```python
# tests/report-test.py
from pathlib import Path

from src.report import append_event
from src.schema import read_json


def test_report_truncates_and_flattens_details(run_dir: Path) -> None:
    append_event(run_dir, "input-failed", "secret=value\n" + "x" * 500)
    report = read_json(run_dir / "generation-report.json")
    detail = report["events"][-1]["detail"]
    assert "\n" not in detail
    assert len(detail) <= 240
    assert "secret=value" not in detail
```

```python
# tests/cli-test.py
def test_render_refuses_to_run_before_content_approval(cli, run_dir: Path) -> None:
    result = cli("render", "--run-dir", str(run_dir))
    assert result.returncode == 2
    assert "missing user approval: content" in result.stderr


def test_export_refuses_to_run_before_design_approval(cli, verified_run: Path) -> None:
    result = cli("export", "--run-dir", str(verified_run))
    assert result.returncode == 2
    assert "missing user approval: design" in result.stderr
```

- [ ] **Step 2: Run report and CLI tests and confirm failure**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/report-test.py tests/cli-test.py`

Expected: FAIL importing `src.report` and `src.cli`.

- [ ] **Step 3: Implement bounded, secret-safe reporting**

```python
SECRET_PATTERN = re.compile(r"(?i)(token|secret|password|api[_-]?key)\s*[=:]\s*\S+")

def safe_detail(value: str) -> str:
    flattened = " ".join(value.splitlines())
    redacted = SECRET_PATTERN.sub(r"\1=[redacted]", flattened)
    return redacted[:240]
```

Events contain only `event`, `detail`, and RFC 3339 UTC `at`. Never store SSOT body text, conversation transcripts, complete stack traces, or command output. `replace_checks` stores stable codes and bounded messages.

- [ ] **Step 4: Implement CLI state transitions and exact exit codes**

Use exit codes:

```text
0 success
2 approval or validation required
3 missing or invalid input
4 rendering or browser failure
```

Commands:

```text
brand-sheet intake --request <request.json>
brand-sheet validate --run-dir <run-dir>
brand-sheet approve-content --run-dir <run-dir>
brand-sheet render --run-dir <run-dir>
brand-sheet verify --run-dir <run-dir>
brand-sheet approve-design --run-dir <run-dir>
brand-sheet export --run-dir <run-dir>
brand-sheet status --run-dir <run-dir>
```

`approve-content` is allowed only after all `content.*` and `asset.*` errors pass. `approve-design` is allowed only after every `visual.*` error passes. Both write `approved_by="user"`; the Codex agent may run them only after an explicit user approval message.

Implement these exact state prerequisites and effects:

| Command | Required state/input | Successful state |
|---|---|---|
| `intake` | new run id and valid SSOT | `intake-ready` |
| `validate` | `intake-ready` plus agent-authored profile and decisions | `content-valid` |
| `approve-content` | `content-valid`, no hard content/asset failures | `content-approved` |
| `render` | `content-approved`, passing design checks | `rendered` |
| `verify` | `rendered`, passing browser audit | `verified` |
| `approve-design` | `verified`, no visual failures | `design-approved` |
| `export` | `design-approved` | `exported` |
| `status` | any existing run | unchanged |

A failed command leaves the prior state unchanged, appends one bounded failure event, and returns the mapped nonzero exit code. Re-running `render`, `verify`, or `export` from its immediately preceding or already successful state replaces only that stage's derived files, so a conversion failure can be retried without repeating intake.

- [ ] **Step 5: Add the single executable entry point**

```sh
#!/bin/sh
set -eu
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$project_dir"
exec python3 -m src.cli "$@"
```

The entry point changes to its own project directory, so it works from any current directory. Document this behavior in `README.md` in Task 8. Mark `bin/brand-sheet` executable.

- [ ] **Step 6: Encode the agent approval workflow in project rules**

Extend `tests/conftest.py` with:

```python
@pytest.fixture
def run_dir(render_run: Path) -> Path:
    return render_run

@pytest.fixture
def verified_run(render_run: Path) -> Path:
    report = GenerationReport.from_dict(read_json(render_run / "generation-report.json"))
    write_json(render_run / "generation-report.json", replace(report, state="verified").to_dict())
    return render_run

@pytest.fixture
def cli(project_root: Path):
    def invoke(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "src.cli", *args],
            cwd=project_root,
            text=True,
            capture_output=True,
            check=False,
        )
    return invoke
```

Import `replace`, `subprocess`, `sys`, `GenerationReport`, `read_json`, and `write_json` in `conftest.py`.

Append to `AGENTS.md`:

```markdown
## Execution workflow

1. Create a request containing only user-specified files and run `intake`.
2. Read the copied SSOT, write `brand-profile.json` with source anchors, and run `validate`.
3. Show the content sheet and validation report; run `approve-content` only after explicit user approval.
4. Run `render` and `verify`, then show the HTML preview and checks.
5. Run `approve-design` only after explicit user approval.
6. Run `export` and report the HTML, PNG, PDF, and generation report paths.
```

- [ ] **Step 7: Run all tests**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest`

Expected: PASS.

- [ ] **Step 8: Commit Task 7**

```bash
git add projects/brand-sheet-agent/src/report.py projects/brand-sheet-agent/src/cli.py projects/brand-sheet-agent/bin/brand-sheet projects/brand-sheet-agent/tests/conftest.py projects/brand-sheet-agent/tests/report-test.py projects/brand-sheet-agent/tests/cli-test.py projects/brand-sheet-agent/AGENTS.md
git commit -m "feat(brand-sheet-agent): add approval-aware workflow"
```

---

### Task 8: Synthetic Fixture, End-to-End Acceptance, and Documentation

**Files:**
- Create: `projects/brand-sheet-agent/fixtures/sample-brand/guideline.md`
- Create: `projects/brand-sheet-agent/fixtures/sample-brand/request.json`
- Create: `projects/brand-sheet-agent/fixtures/sample-brand/brand-profile.json`
- Create: `projects/brand-sheet-agent/fixtures/sample-brand/design-decisions.json`
- Create: `projects/brand-sheet-agent/fixtures/sample-brand/build-fixtures.py`
- Create: `projects/brand-sheet-agent/fixtures/sample-brand/expected/brand-sheet.png`
- Create: `projects/brand-sheet-agent/tests/end-to-end-test.py`
- Create: `projects/brand-sheet-agent/README.md`
- Modify: `projects/brand-sheet-agent/PROJECT.md`

**Interfaces:**
- Consumes: public CLI from Task 7
- Produces: repeatable synthetic acceptance run
- Produces: operator documentation and checkpoint commands

- [ ] **Step 1: Create a synthetic SSOT and profile with no real brand data**

Use this fixture content:

```markdown
# Moss Ritual

## Mission
Make daily scalp care calm and understandable.

## Vision
Restore balance before adding more.

## Positioning
Quiet, evidence-led scalp care for deliberate daily routines.

## Target
Adults who want clear, low-friction scalp care without exaggerated claims.

## Values
- Less, but considered.
- Skin-level precision.
- Reusable materials.

## Personality
Calm, honest, welcoming.

## Voice
Sensory without exaggeration.

## Language
- Use: balance, ritual, room
- Avoid: miracle, cure, instant

## Slogan
Make room for balance.

## Typography
- English: Inter 400, 500
- Korean: Pretendard 400, 500

## Colors
- White: #FFFFFF
- Cream: #E4E8DA
- Lime: #98C331
- Olive: #657055
- Forest: #1B4A30
- Charcoal: #2D2F30
```

`brand-profile.json` must map every value to one of these exact heading anchors and use only `confirmed`, `ssot`, Inter 400/500, Pretendard 400/500, and these six synthetic colors in order: `#FFFFFF`, `#E4E8DA`, `#98C331`, `#657055`, `#1B4A30`, `#2D2F30`.

Create `design-decisions.json` with `template: "premium-bento-v1"`, the exact seven section-column mappings, the same six-color order, one or more area assignments for every color, `gallery_columns: [1.0, 1.0, 0.5625]`, no copy edits or revision requests, and no approvals. This fixture represents the deterministic design-decision output that Codex would write after inspecting a real brand profile and asset manifest.

- [ ] **Step 2: Generate deterministic PNG fixtures without committing binaries from external brands**

`build-fixtures.py` must create `logo.png` at 800×300, `product-a.png` and `product-b.png` at 800×800, and `mood.png` at 900×1600 using Pillow primitives and the synthetic palette. It must be idempotent and write only inside `fixtures/sample-brand/generated/`.

`request.json` uses paths relative to itself:

```json
{
  "run_id": "sample-brand-acceptance",
  "purpose": "internal-share",
  "ssot": "guideline.md",
  "assets": [
    {"file": "generated/logo.png", "role": "logo-primary"},
    {"file": "generated/product-a.png", "role": "product-primary"},
    {"file": "generated/product-b.png", "role": "product-secondary"},
    {"file": "generated/mood.png", "role": "mood"}
  ]
}
```

- [ ] **Step 3: Write the end-to-end test before running the fixture**

```python
# tests/end-to-end-test.py
from pathlib import Path
import shutil
import subprocess
import sys

from src.intake import create_run
from src.schema import read_json


def test_sample_brand_reaches_exported_state(tmp_path: Path, project_root: Path, cli) -> None:
    fixture = project_root / "fixtures" / "sample-brand"
    subprocess.run([sys.executable, str(fixture / "build-fixtures.py")], check=True)
    run_dir = create_run(fixture / "request.json", tmp_path)
    shutil.copy(fixture / "brand-profile.json", run_dir / "brand-profile.json")
    shutil.copy(fixture / "design-decisions.json", run_dir / "design-decisions.json")
    assert cli("validate", "--run-dir", str(run_dir)).returncode == 0
    assert cli("approve-content", "--run-dir", str(run_dir)).returncode == 0
    assert cli("render", "--run-dir", str(run_dir)).returncode == 0
    assert cli("verify", "--run-dir", str(run_dir)).returncode == 0
    assert cli("approve-design", "--run-dir", str(run_dir)).returncode == 0
    assert cli("export", "--run-dir", str(run_dir)).returncode == 0
    report = read_json(run_dir / "generation-report.json")
    assert report["state"] == "exported"
    assert (run_dir / "exports" / "brand-sheet.html").is_file()
    assert (run_dir / "exports" / "brand-sheet.png").is_file()
    assert (run_dir / "exports" / "brand-sheet.pdf").is_file()
```

- [ ] **Step 4: Run the end-to-end test and fix only contract mismatches**

Working directory: `projects/brand-sheet-agent`

Run: `python3 -m pytest tests/end-to-end-test.py -v`

Expected: PASS and a report state of `exported`.

- [ ] **Step 5: Add a visual regression assertion for the synthetic fixture**

Create `fixtures/sample-brand/expected/brand-sheet.png` from the first reviewed synthetic export. Use Pillow to compare later screenshots at identical dimensions. Fail when mean absolute RGB difference exceeds `1.5` or more than `1%` of pixels differ by over `12` in any channel. The test error must print both metrics and the candidate path.

Visually inspect the baseline with the local image viewer before adding it. Do not create a baseline from a failed browser audit.

- [ ] **Step 6: Write operator documentation**

`README.md` must document:

```text
1. cd projects/brand-sheet-agent
2. create request.json with explicit SSOT and asset files
3. ./bin/brand-sheet intake --request <request.json>
4. Codex writes brand-profile.json with source anchors
5. validate → content approval → render → verify → design approval → export
6. inspect generation-report.json for every warning and decision
```

Include the exact state diagram, exit codes, output tree, Codex bundled Playwright fallback, optional `pnpm install` portability path, and a warning that approval commands require explicit user approval.

- [ ] **Step 7: Update project status and validation commands**

Set `PROJECT.md` metadata and body to:

```yaml
validation:
  - "python3 -m pytest"
  - "python3 ../../system/scripts/vault.py doctor --project brand-sheet-agent"
```

Update current state to `implemented, awaiting real-brand acceptance`. Set next action to a read-only 레알레알 acceptance run using the external SSOT and user-specified assets; do not copy those files into fixtures or Git.

- [ ] **Step 8: Run the complete project and vault verification**

Working directory: `projects/brand-sheet-agent`

```bash
python3 -m pytest
```

Then run each command from the repository root:

```bash
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor
python3 system/scripts/vault.py links
git diff --check
```

Expected: project tests PASS, 82 or more system tests PASS, doctor exits 0, links exits 0, and diff check exits 0.

- [ ] **Step 9: Inspect the final diff and commit Task 8**

Confirm the staged set contains only `projects/brand-sheet-agent/` and the intended `projects/OWNERS.json` state remains unchanged from the design commit. Do not stage root `AGENTS.md` or `projects/naver_screen_agent/`.

```bash
git add projects/brand-sheet-agent
git diff --cached --name-status
git commit -m "feat(brand-sheet-agent): complete verified brand sheet pipeline"
```

---

## Implementation Completion Gate

Before claiming implementation complete:

- Verify every task commit exists in order.
- Run the complete project and vault verification from Task 8 with fresh output.
- Run one real-brand acceptance pass against the external 레알레알 SSOT without modifying or copying it into Git.
- Show the generated HTML preview and `generation-report.json` to the user.
- Obtain explicit user design approval before running `approve-design` and `export`.
- Report any remaining `missing` or `conflict` facts even if the visual output is approved.
- Do not promote to a shared skill until three different brands have run and two results were accepted without template code changes.
