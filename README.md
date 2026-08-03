# osdn_codex

Gemini가 넓게 모으고, Codex가 출처·중복·한계를 검수하고, 사용자가 선별한 결과를 Claude/Antigravity가 최종 편집하는 Research Lab입니다.

## 역할

- Gemini: 원문, 링크, 대량 초안을 `wiki/inbox/drop/`에 전달
- Codex: 잠정 지식과 근거를 `wiki/notes/` 및 Codex 소유 프로젝트에 정리
- 사용자: `outputs/promotion-candidates/`에서 전달할 결과를 직접 선별
- Claude/Antigravity: 선별된 결과로 최종 SSOT, 메인 프로젝트, 원고 작성

자동 동기화는 하지 않으며 같은 프로젝트를 두 런타임이 함께 수정하지 않습니다. `projects/OWNERS.json`이 각 프로젝트의 단일 쓰기 소유자를 정합니다.

## 공유 범위

두 런타임은 업무 파일, 루트 `.env`, Git 이력, 감사 기록, 캐시를 읽을 수 있습니다. 쓰기는 자기 프로젝트로 제한됩니다. 루트 `.env`는 Git에서 제외되며 비밀값은 출력·감사·문서·Git diff에 남기지 않습니다.

## 시작

새 Codex 프로젝트:

```sh
python3 system/scripts/vault.py new my-project --title "내 프로젝트"
./bin/osdn my-project
```

새 Antigravity 프로젝트는 별도 등록이 필요 없습니다. Antigravity가 `projects/my-project/`에 처음 쓰기를 시도하면 자동으로 Antigravity 소유가 되고, 이후 Codex 체크포인트에서도 자동 제외됩니다. 이미 Codex 소유로 등록된 프로젝트는 자동 전환되지 않습니다.

검색과 검수:

```sh
python3 system/scripts/vault.py search --project my-project --query "검색어"
python3 system/scripts/vault.py doctor --project my-project
```

Codex 체크포인트는 소유권 등록부를 읽어 현재와 앞으로 추가되는 모든 Antigravity 프로젝트를 자동 제외합니다.

```sh
python3 system/scripts/vault.py checkpoint-stage --runtime codex
python3 system/scripts/vault.py checkpoint-check --runtime codex
```

Antigravity는 자기 프로젝트 하나만 스테이징합니다: `checkpoint-stage --runtime antigravity --project <project-id>`.

## 수동 전달

Codex의 결과 중 Claude로 보낼 것만 `system/templates/promotion-candidate.md` 형식으로 `outputs/promotion-candidates/`에 작성합니다. 사용자가 직접 선별·복사하며 Codex는 Claude의 최종 SSOT를 수정하지 않습니다.

## 상태 확인

```sh
python3 -m unittest discover -s system/tests -v
python3 system/scripts/vault.py doctor
python3 system/scripts/vault.py links
git diff --check
```

모든 명령이 오류 없이 끝나면 사용할 준비가 된 상태입니다.
