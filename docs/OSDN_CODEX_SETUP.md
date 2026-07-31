# OSDN Codex 설치·복구·사용 지시서

이 문서는 보관해 둔 `osdn_codex`를 나중에 새 컴퓨터에서 다시 쓰기 위한 설명서입니다.

대상:

- macOS
- Linux
- Windows의 WSL Ubuntu

Windows에서는 PowerShell과 Windows 폴더를 섞어 쓰지 않고, WSL 안에서 설치와 명령 실행을 통일합니다.

## 1. 필요한 것

| 항목 | 기준 | 용도 |
|---|---|---|
| Git | 최신 안정 버전 | 기록과 완전 백업 복구 |
| Python | 3.11 이상 | 검색, 생성, 승격, 검사 |
| Codex CLI | 설치 시점 최신 버전 | 프로젝트 작업 |
| Codex 앱 | 선택 | 대화, 검토, 승인 |
| Obsidian | 선택하지만 권장 | Vault를 눈으로 보기 |

Codex를 사용하려면 ChatGPT 또는 OpenAI 계정 로그인이 필요합니다.

## 2. 운영체제 준비

### macOS

터미널을 열고 Git을 확인합니다.

```sh
git --version
python3 --version
```

Git이 없다면 아래 명령으로 Apple 명령줄 도구를 설치합니다.

```sh
xcode-select --install
```

Python이 3.11보다 낮거나 없다면 [Python 공식 다운로드](https://www.python.org/downloads/)에서 설치합니다. Homebrew를 이미 쓰고 있다면 다음 명령도 가능합니다.

```sh
brew install python git
```

### Ubuntu Linux

```sh
sudo apt update
sudo apt install -y git python3
```

설치 후 확인합니다.

```sh
git --version
python3 --version
```

### Windows

관리자 PowerShell에서 WSL Ubuntu를 설치합니다.

```powershell
wsl --install -d Ubuntu
```

재부팅한 뒤 Ubuntu 앱을 열고 사용자 이름과 비밀번호를 만듭니다. 그다음 Ubuntu 안에서 실행합니다.

```sh
sudo apt update
sudo apt install -y git python3
mkdir -p "$HOME/Workspace"
cd "$HOME/Workspace"
```

앞으로 이 시스템의 명령은 모두 WSL Ubuntu 터미널에서 실행합니다.

## 3. Codex CLI 설치

설치 시점에 [Codex CLI 공식 문서](https://developers.openai.com/codex/cli/)를 먼저 확인하세요. 2026-07-31 기준 macOS와 Linux의 공식 설치 명령은 다음과 같습니다.

```sh
curl -fsSL https://chatgpt.com/codex/install.sh | sh
```

설치 후 실행합니다.

```sh
codex
```

처음 한 번은 화면 안내에 따라 로그인합니다. 버전도 확인합니다.

```sh
codex --version
```

Codex 앱과 Obsidian은 각 공식 설치 페이지에서 내려받습니다.

- [Codex 시작 안내](https://developers.openai.com/codex/)
- [Obsidian 다운로드](https://obsidian.md/download)

CLI만 있어도 핵심 기능은 사용할 수 있습니다.

## 4. 백업 파일 확인

백업 폴더에는 다음 파일이 있어야 합니다.

```text
osdn_codex-v1.0.0-source.tar.gz
osdn_codex-v1.0.0.bundle
SHA256SUMS
```

세 파일을 같은 폴더에 둔 뒤, 백업이 망가지지 않았는지 확인합니다.

macOS:

```sh
cd 백업폴더
shasum -a 256 -c SHA256SUMS
```

Linux와 WSL:

```sh
cd 백업폴더
sha256sum -c SHA256SUMS
```

두 파일 모두 `OK`가 나오면 정상입니다.

## 5. 복구 방법

둘 중 하나만 선택합니다.

### 방법 A: 가장 쉬운 압축 복구

macOS 또는 Linux:

```sh
mkdir -p "$HOME/Workspace/osdn_codex"
tar -xzf osdn_codex-v1.0.0-source.tar.gz \
  -C "$HOME/Workspace/osdn_codex"
cd "$HOME/Workspace/osdn_codex"
chmod +x bin/osdn
```

Windows WSL에서도 같은 명령을 사용합니다.

이 방법은 파일을 바로 쓰기 좋지만 과거 Git 기록은 들어 있지 않습니다. 새 기록을 시작하려면 다음을 실행합니다.

```sh
git init
git add .
git commit -m "restore: osdn_codex v1.0.0"
```

### 방법 B: Git 기록까지 완전 복구

```sh
mkdir -p "$HOME/Workspace"
cd "$HOME/Workspace"
git clone /백업파일의/전체경로/osdn_codex-v1.0.0.bundle osdn_codex
cd osdn_codex
git switch main
chmod +x bin/osdn
```

예를 들어 백업이 macOS 다운로드 폴더에 있다면 `/Users/내이름/Downloads/...bundle`처럼 전체 경로를 씁니다.

복구된 버전을 확인합니다.

```sh
git describe --tags --always
git status
```

## 6. 첫 검사

Vault 루트에서 차례로 실행합니다.

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor --project osdn-system
./bin/osdn osdn-system --help
```

확인할 결과:

- 테스트 마지막에 `OK`
- `vault-doctor`에 `FAIL` 없음
- 마지막 명령에 Codex 도움말 표시

Codex 도움말 전에 PATH 관련 경고가 한 줄 나오더라도 도움말이 정상 표시되면 실행기는 동작한 것입니다.

## 7. Obsidian으로 열기

1. Obsidian을 실행합니다.
2. **Open folder as vault**를 누릅니다.
3. 복구한 `osdn_codex` 폴더를 선택합니다.
4. `README.md`를 엽니다.

Windows에서 WSL 안의 폴더를 열 때는 파일 탐색기 주소창에 다음처럼 입력할 수 있습니다.

```text
\\wsl$\Ubuntu\home\내이름\Workspace\osdn_codex
```

Obsidian 플러그인은 필수가 아닙니다. 처음에는 기본 기능만 쓰는 것이 가장 가볍습니다.

## 8. Codex 앱으로 열기

1. Codex 앱에서 복구한 `osdn_codex` 폴더를 엽니다.
2. 실제 작업은 `projects/<project-id>`를 중심으로 시작합니다.
3. 새 작업에서 프로젝트 이름과 목표를 한 가지로 적습니다.
4. SSOT나 시스템 변경 승인 요청이 나오면 변경 대상과 근거를 확인합니다.

앱의 대화는 편리한 작업 화면입니다. 오래 보관할 사실은 반드시 Vault의 노트나 SSOT에 남깁니다.

## 9. 새 프로젝트 만들기

프로젝트 ID는 영문 소문자, 숫자, 하이픈만 사용합니다.

```sh
python3 system/scripts/vault.py new my-project --title "내 프로젝트"
```

생성 후 검사합니다.

```sh
python3 system/scripts/vault.py doctor --project my-project
```

Obsidian에서 다음 파일을 먼저 채웁니다.

```text
projects/my-project/PROJECT.md
projects/my-project/AGENTS.md
```

그다음 Codex를 시작합니다.

```sh
./bin/osdn my-project
```

## 10. 기본 사용법

### 현재 프로젝트에서 찾기

```sh
python3 system/scripts/vault.py search \
  --project my-project \
  --query "고객 문제"
```

### 사용자가 요청했을 때만 전체 Vault에서 찾기

```sh
python3 system/scripts/vault.py search \
  --project my-project \
  --scope global \
  --query "고객 문제"
```

### 노트를 SSOT로 반영하기

먼저 `notes/`의 초안에 `type: note`, `status: draft`, 하나 이상의 `sources`가 있어야 합니다. 사용자에게 변경 내용과 근거를 보여주고 명시적으로 승인받은 뒤 실행합니다.

```sh
python3 system/scripts/vault.py promote \
  --project my-project \
  --source notes/approved-decision.md \
  --target ssot/approved-decision.md \
  --approval user
```

### 프로젝트 상태 확인하기

```sh
python3 system/scripts/vault.py doctor --project my-project
```

Git 체크포인트 전에는 전체 테스트도 실행합니다.

```sh
python3 -m unittest discover -s system/tests -v
```

## 11. 평소 작업 순서

1. `./bin/osdn <project-id>`로 들어갑니다.
2. `PROJECT.md`의 목적과 다음 행동을 봅니다.
3. 프로젝트 SSOT부터 찾습니다.
4. 새 자료는 `inbox/`나 `sources/`에 넣습니다.
5. 한 가지 생각씩 `notes/`에 정리합니다.
6. 승인된 내용만 `ssot/`에 반영합니다.
7. 결과물은 `outputs/`에서 검토합니다.
8. 검사 후 Git 커밋을 만듭니다.

## 12. 다시 백업하기

먼저 검사하고 변경을 커밋합니다.

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor --project my-project
git status
git add .
git commit -m "checkpoint: 저장할 작업 설명"
```

새 버전 이름을 정합니다. 예시는 `osdn-codex-v1.1.0-archive`입니다.

```sh
git tag -a osdn-codex-v1.1.0-archive -m "OSDN Codex v1.1.0 archive"
mkdir -p backups
git bundle create backups/osdn_codex-v1.1.0.bundle --all
git archive --format=tar.gz \
  --output=backups/osdn_codex-v1.1.0-source.tar.gz \
  osdn-codex-v1.1.0-archive
```

체크섬을 만듭니다.

macOS:

```sh
cd backups
shasum -a 256 osdn_codex-v1.1.0.bundle \
  osdn_codex-v1.1.0-source.tar.gz > SHA256SUMS
```

Linux와 WSL:

```sh
cd backups
sha256sum osdn_codex-v1.1.0.bundle \
  osdn_codex-v1.1.0-source.tar.gz > SHA256SUMS
```

`backups/`의 세 파일을 외장 저장장치와 개인 클라우드에 각각 복사합니다.

## 13. 문제 해결

### `python3`가 없다고 나옵니다

Python 3.11 이상을 설치하고 터미널을 다시 엽니다.

### `codex`가 없다고 나옵니다

Codex CLI를 다시 설치한 뒤 터미널을 새로 엽니다. `codex --version`으로 확인합니다.

### `Permission denied: ./bin/osdn`

```sh
chmod +x bin/osdn
```

### `vault-doctor`에 `FAIL`이 나옵니다

오른쪽에 표시된 파일이나 폴더가 빠졌는지 확인합니다. 임의로 무시하지 말고 복구한 원본과 비교합니다.

### 검색 결과가 없습니다

- 검색어를 더 짧게 바꿉니다.
- 노트에 제목과 태그가 있는지 봅니다.
- 기본 검색은 현재 프로젝트만 본다는 점을 확인합니다.
- 정말 필요할 때만 `--scope global`을 사용합니다.

### `.index/`가 없습니다

정상입니다. `.index/`는 원본이 아닌 임시 자료이며 현재 기본 검색은 Markdown에서 직접 찾습니다.

### Hook 또는 프로젝트 설정을 신뢰할지 묻습니다

직접 보관한 이 백업이 맞는지 체크섬을 먼저 확인합니다. 맞다면 내용을 검토한 뒤 신뢰합니다. 출처를 모르는 복사본은 허용하지 않습니다.

### WSL 경로가 헷갈립니다

작업 명령은 WSL의 `/home/내이름/Workspace/osdn_codex`에서 실행합니다. Windows 경로와 WSL 경로를 한 명령에서 섞지 않습니다.

## 14. 최종 복구 확인표

- [ ] 백업 체크섬 두 개가 `OK`
- [ ] Git, Python 3.11 이상, Codex CLI 설치
- [ ] `python3 -m unittest ...` 결과가 `OK`
- [ ] `vault-doctor`에 `FAIL` 없음
- [ ] `./bin/osdn osdn-system --help`가 도움말 표시
- [ ] Obsidian에서 Vault 루트 열림
- [ ] Codex 앱 또는 CLI에서 프로젝트 열림
- [ ] 비밀값을 Vault에 저장하지 않음
- [ ] 백업을 서로 다른 두 장소에 복사
