# osdn_codex

Obsidian Vault 하나를 진실의 원본으로 쓰는 Codex 지식·작업 시스템입니다.

상태: **V1 보관본**

기준: **Easy · Light · Fast · Visible**

## 무엇이 들어 있나요?

- 프로젝트마다 독립된 작업 공간
- 승인된 사실을 보관하는 `ssot/`
- 한 가지 주제만 담는 원자노트 `notes/`
- 근거를 보관하는 `sources/`
- 코드와 초안을 두는 `work/`
- 검토할 결과물을 두는 `outputs/`
- Codex 공통 규칙과 프로젝트별 설정
- 가벼운 검색, 승인 후 SSOT 반영, 자동 검사

Markdown 파일이 원본입니다. `.index/`는 없어져도 다시 만들 수 있는 임시 자료입니다.

## 나중에 다시 쓸 때

백업 폴더에는 두 가지 복구 파일을 둡니다.

- `osdn_codex-v1.0.0-source.tar.gz`: 가장 쉽게 압축을 풀어 쓰는 파일
- `osdn_codex-v1.0.0.bundle`: Git 기록까지 들어 있는 완전 백업

처음 복구한다면 `source.tar.gz`가 쉽습니다. Git 기록까지 이어서 쓰려면 `.bundle`을 선택하세요.

복구한 뒤 볼트 폴더에서 아래 명령을 실행합니다.

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor --project osdn-system
./bin/osdn osdn-system --help
```

세 명령이 오류 없이 끝나면 사용할 준비가 된 것입니다.

## 자주 쓰는 명령

새 프로젝트 만들기:

```sh
python3 system/scripts/vault.py new my-project --title "내 프로젝트"
```

프로젝트에서 Codex 시작:

```sh
./bin/osdn my-project
```

현재 프로젝트 검색:

```sh
python3 system/scripts/vault.py search \
  --project my-project \
  --query "검색어"
```

프로젝트 검사:

```sh
python3 system/scripts/vault.py doctor --project my-project
```

## 문서

- [전체 설계](docs/OSDN_CODEX_DESIGN.md)
- [설치·복구·사용 방법](docs/OSDN_CODEX_SETUP.md)

중요: 비밀번호, API 키, 인증 토큰은 이 볼트에 저장하지 않습니다.
