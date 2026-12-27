# v3 설치·교체와 사용 안내

v3는 개발 작업을 맡는 독립 Skill 7개다. 이 저장소의 `main`에서 받아 사용하며 플러그인 설치는 필요하지 않다. 처음에는 실제로 작업할 프로젝트 하나에 적용해 문서 품질과 요청 처리를 확인한 뒤 사용 범위를 넓힐 수 있다.

## 설치할 파일과 위치

설치할 스킬의 **폴더 전체**를 복사한다. `SKILL.md`와 함께 `references/`, Steps의 `assets/steps-template.html`도 유지한다. 이 저장소의 README, docs, tests는 실행에 필요하지 않다.

| 도구 | 프로젝트 하나 | 개인 설치 | 개인 공통 지침 |
|---|---|---|---|
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` | `~/.agents/skills/` | [`~/.codex/AGENTS.md`](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` | [`~/.claude/CLAUDE.md`](https://code.claude.com/docs/en/memory) |

각 경로 아래에 `<스킬 이름>/SKILL.md`가 오도록 배치한다. 기존 Codex 세션이 `~/.codex/skills/`를 읽는다면 그 위치도 대조한다. 같은 도구에서 새 경로에 추가하는 방식으로 중복 설치하지 않는다.

### 개인 취향과 프로젝트 규칙

[개인 지침 예시](../templates/development-guidelines.md)는 여러 프로젝트에서 반복하는 개발 원칙이다. 필요한 문장만 개인 공통 지침에 반영한다. 기존 파일은 먼저 백업하고 충돌하는 내용을 정리한다. 스킬마다 같은 원문을 복사할 필요는 없다.

구체적인 데이터 제약, 호환 기간, 필수 검사와 문서 위치는 프로젝트 `AGENTS.md`에 둔다. Claude Code 설정이나 버전상 이를 직접 읽지 않는 경우 프로젝트 `CLAUDE.md`에서 [`@AGENTS.md`로 가져올 수 있다](https://code.claude.com/docs/en/memory#share-one-file-with-other-coding-tools). 프로젝트의 기존 규칙과 실제 로드된 파일을 확인한다.

## 이전 main의 Skill 교체

1. 현재 세션의 Skill 목록에서 실제로 읽는 `SKILL.md` 경로를 확인한다. 해당 도구의 프로젝트·사용자 설치 경로와 이전에 직접 설치한 위치를 확인한다. 과거에 `.codex/skills/`를 사용했다면 그 경로도 확인한다. 경로가 존재한다는 이유만으로 현재 로딩된다고 단정하지 않는다.
2. **이 저장소에서 가져온 아래 5개**의 기존 복사본과 사용자 수정 내용을 백업한다. 백업은 프로젝트 밖 별도 폴더 등 Skill 검색 경로 밖에 둔다. 같은 `skills/` 안에서 이름만 `-old`로 바꾸면 옛 Skill이 계속 발견될 수 있다.
3. 기존 5개를 실제 설치 위치에서 제거하거나 백업 위치로 옮긴 뒤 새 7개를 설치한다. 다른 저장소의 Skill, 사용자 전용 Skill, 시스템 Skill은 유지한다. 여러 범위에 중복 설치했다면 이전 복사본이 함께 노출되지 않도록 정리한다.
4. v2 플러그인도 설치한 환경이면 플러그인 관리 화면에서 별도로 비활성화하거나 제거한다. 캐시 파일을 직접 고치는 방법으로 교체하지 않는다. v2 Git 브랜치를 지울 필요는 없다.

| 이전 main에 설치했던 이름 | v3에서의 처리 |
|---|---|
| `task-planning` | 같은 이름의 새 폴더로 교체 |
| `implementation-workflow` | 같은 이름의 새 폴더로 교체 |
| `steps-documentation` | 같은 이름의 새 폴더로 교체 |
| `preparing-commit` | 기존 폴더 제거 후 `commit-workflow` 설치 |
| `pr-documentation` | 기존 폴더 제거 후 `pr-workflow` 설치 |
| 없음 | `analyzing-work`, `reviewing-development-work` 추가 |

기존 프로젝트의 `AGENTS.md`나 별도 설정에 옛 Skill 이름·경로가 적혀 있다면 해당 참조도 갱신한다. 예전 Plan·Steps·Context는 개발 근거이므로 Skill 교체를 이유로 삭제하지 않는다. 프로젝트 지침이 과거 절차를 강제하는 경우에는 새 Skill 설치만으로 그 규칙까지 바뀌지 않으므로 의도에 맞는지 따로 확인한다.

## main에서 받아 설치하기

아래 Codex용 PowerShell 예시는 **새로 내려받는 원본 폴더**와 **이미 존재하는 적용할 프로젝트**를 사용한다. 경로 두 개를 자신의 환경에 맞게 바꾼다. 기존 Skill의 백업·정리는 위 절차로 먼저 진행한다. 같은 이름의 대상 폴더가 있으면 덮어쓰지 않고 중단한다.

```powershell
$skillSource = 'C:\Dev\plans-steps-pr-skills-source'
$targetProject = 'C:\Dev\my-project'

if (Test-Path -LiteralPath $skillSource) {
    throw '원본 경로가 이미 있습니다. 새 경로를 지정하거나 기존 저장소의 main을 확인하세요.'
}
if (-not (Test-Path -LiteralPath $targetProject -PathType Container)) {
    throw '적용할 프로젝트 경로를 확인하세요.'
}
git clone --branch main --single-branch https://github.com/yellow-pang/plans-steps-pr-skills.git $skillSource
if ($LASTEXITCODE -ne 0) { throw '저장소를 내려받지 못했습니다.' }

$skillNames = @(
    'analyzing-work', 'task-planning', 'reviewing-development-work',
    'implementation-workflow', 'steps-documentation',
    'commit-workflow', 'pr-workflow'
)
$installRoot = Join-Path $targetProject '.agents\skills'
foreach ($skillName in $skillNames) {
    $sourceFolder = Join-Path (Join-Path $skillSource 'skills') $skillName
    $targetFolder = Join-Path $installRoot $skillName
    if (-not (Test-Path -LiteralPath (Join-Path $sourceFolder 'SKILL.md') -PathType Leaf)) {
        throw "원본 Skill이 없습니다: $skillName"
    }
    if (Test-Path -LiteralPath $targetFolder) {
        throw "기존 설치를 먼저 확인하세요: $targetFolder"
    }
}
New-Item -ItemType Directory -Path $installRoot -Force | Out-Null
foreach ($skillName in $skillNames) {
    $sourceFolder = Join-Path (Join-Path $skillSource 'skills') $skillName
    Copy-Item -LiteralPath $sourceFolder -Destination $installRoot -Recurse -ErrorAction Stop
}
git -C $skillSource rev-parse HEAD
```

마지막에 출력한 커밋 식별자(SHA)를 설치 출처로 기록한다. 복사 도중 오류가 났다면 생성된 대상 폴더를 확인하고 해당 설치분만 정리한 뒤 재시도한다. Claude Code 프로젝트용이라면 예시의 `.agents\skills`를 `.claude\skills`로 바꾼다. 개인 설치에는 위 표의 개인 경로를 사용한다. 양쪽에 같은 Skill을 중복 설치할 필요는 없다.

이미 이 저장소를 내려받았다면 새 clone 대신 작업 트리와 브랜치를 확인한 뒤 병합된 `main`을 원본으로 사용해도 된다. 사용자 수정이 있는 저장소에 강제 초기화나 덮어쓰기를 하지 않는다. 프로젝트에 설치한 Skill을 팀과 공유할지는 그 프로젝트의 저장소 관리 방침에 따라 결정한다.

## 설치 후 확인

적용할 프로젝트에서 새 Codex 세션을 열고 목록과 경로를 확인한다. CLI·IDE에서는 `/skills` 또는 `$`로 Skill을 명시할 수 있고, 앱에서는 제공되는 Skill 선택 메뉴를 사용한다. 표시되지 않으면 세션을 다시 시작한다. 구체적인 UI는 [공식 안내](https://learn.chatgpt.com/docs/build-skills)를 따른다.

Claude Code는 새 세션에서 `/steps-documentation`처럼 호출해 확인한다. Codex의 명시 호출 예시는 `$steps-documentation`이다.

- 새 7개 이름이 의도한 설치 경로에서 발견되는가?
- 이전 `preparing-commit`, `pr-documentation`이나 중복된 옛 복사본이 함께 노출되지 않는가?
- `references/`와 `assets/`를 포함한 설치 파일이 내려받은 원본과 같은가?
- 자연어 요청에서 적절한 Skill을 읽는가? 선택이 안 되면 먼저 이름을 명시해 발견 문제와 행동 문제를 구분한다.

main 병합, 로컬 원본 갱신, 프로젝트에 복사한 Skill 교체는 서로 다른 단계다. main을 갱신한 뒤에도 설치된 복사본은 별도로 교체해야 한다. 새 설치 경로를 읽는 것이 확인되기 전에는 새 버전의 동작을 평가했다고 기록하지 않는다.

### Codex CLI에서 자동 선택 확인

“커밋 메시지 보여줘”에 마지막 커밋만 나온다면, 우선 같은 변경을 둔 채 `$commit-workflow 커밋 메시지 보여줘`로 범위를 확인한다. 스테이징한 변경이 있으면 그 변경의 초안이 나와야 한다. 저장된 메시지가 필요하면 “마지막 커밋 원문을 보여줘”처럼 대상을 지정한다.

이번 평가의 Codex CLI 0.180.0에서는 `codex features list`의 `omit_skill_descriptions`가 기본으로 켜져 있었다. 스킬 이름과 경로는 보였지만 자동 선택에 쓸 설명은 빠졌다. 같은 옵션이 있는 환경에서는 다음처럼 한 세션에서만 설명을 표시해 비교할 수 있다.

```sh
codex --disable omit_skill_descriptions
```

새 세션에서 원래 요청을 다시 해 보고 해당 스킬을 읽었는지와 결과가 맞는지를 따로 확인한다. [버전과 실행 조건별 비교](../tests/behavior/runs/2026-12-27-skill-selection.md)에 사용한 방법이다. 다른 버전이나 앱에서도 기본값이 같은지는 확인하지 않았다.

모든 프로젝트의 새 CLI 세션에서 설명을 표시하려면 개인 설정 파일(`$CODEX_HOME/config.toml`, 기본 `~/.codex/config.toml`)을 백업한 뒤 다음 값을 적용한다. 기존 `[features]` 섹션이 있으면 그 안의 키만 추가하거나 수정한다. 이 설정은 이 저장소의 7개 외에 다른 스킬의 설명도 표시하므로 세션에 들어가는 정보량이 늘 수 있다.

```toml
[features]
omit_skill_descriptions = false
```

새로 실행한 `codex features list`에서 해당 값이 `false`인지 확인한다. 되돌리려면 해당 키만 원래 값으로 복원하고, 원래 없었으면 추가한 키를 지운다. [실제 설치 확인과 회귀 검사](../tests/behavior/runs/2026-12-27-skill-regression.md)는 개인 설정을 그대로 사용한 실험과 모델·옵션을 고정한 실험을 구분한다.

## 작업 순서와 종료 기준

복잡한 변경을 분석부터 PR까지 한 번에 요청했을 때의 예시다. 이미 끝낸 작업은 달라진 부분만 확인한다.

| 순서 | 확인할 질문 | 예시 · 상품 합계 3만 원 이상 무료 배송 |
|---|---|---|
| 1. 분석 | 현재 동작과 요구가 어떻게 다른가? | 지금은 금액과 관계없이 배송비를 더한다. |
| 2. 구현 계획 | 어디를 바꾸고 무엇으로 확인할까? | 합계를 계산할 때 배송비를 적용할 조건을 바꾼다. |
| 3. 계획 점검 | 빠진 조건이나 불필요한 일이 있나? | ‘초과’로 구현하면 정확히 3만 원인 주문이 빠진다. ‘이상’으로 정정한다. |
| 4. 구현·검증 | 실제 동작도 맞나? | 29,999원에는 배송비가 붙고 30,000원과 30,001원에는 붙지 않는지 확인한다. 실패하면 원인을 고치고 관련 동작을 다시 확인한다. |
| 5. 사용자 설명 | 무엇이 달라졌고 어디까지 확인했나? | 금액별 예시로 바뀐 규칙을 설명하고 계산만 확인했다면 실제 결제는 미확인이라고 적는다. |
| 6. 커밋 | 어떤 변경을 이력에 남길까? | 요청받은 코드·검사·문서만 골라 커밋하고 실제 포함 내역을 확인한다. |
| 7. PR | 기준 브랜치와 비교해 실제로 무엇이 바뀌었나? | 커밋된 전체 차이로 설명을 작성한다. 생성을 요청받았다면 필요한 일반 푸시와 중복 확인을 거쳐 생성 결과를 확인한다. |

계획을 세웠다면 짧게 자체 점검한다. 별도 검토를 요청받은 경우에는 그 결과를 반영한다. 구현 결과까지 리뷰해 달라고 했다면 구현 후 검토하고, 추가 수정이 생기면 관련 검증과 설명을 갱신한다. 사용자가 계획 승인 후 진행하라고 한 경우에는 계획에서 기다린다.

작은 수정은 바로 고치고 필요한 동작을 확인한 뒤 채팅으로 설명하면 된다. 별도 완료 문서(Steps)는 요청 범위에 있을 때 쓴다. “커밋하고 PR 초안만 보여줘”라면 커밋 결과를 기준으로 글만 작성하고 푸시하거나 PR을 만들지 않는다.

## 요청별 사용 예시

| 원하는 일 | 요청 예시 | 기대하는 완료 지점 |
|---|---|---|
| 원인·영향 분석 | “저장 실패인데 완료로 표시되는 원인과 영향 범위를 분석해줘.” | 현재 코드·관측 근거와 미확인 사항 설명 |
| 긴 작업 인계 | “다음 세션에서 이어갈 수 있도록 현재 판단과 남은 작업을 Context로 남겨줘.” | 인계 문서 작성; 재개 시 현재 코드 재확인 |
| 구현 계획 | “중복 상태 처리를 줄이는 구현 계획만 작성해줘.” | 변경 위치·선택 이유·완료 조건·검증 계획 |
| 계획·구현 검토 | “이 계획에서 불필요한 구조와 꼭 유지할 검사·경계를 검토해줘.” | 제거·유지 의견과 근거; 자동 코드 수정 없음 |
| 작은 수정 | “이 버튼 문구를 제출로 바꿔줘.” | 필요한 수정과 그에 맞는 확인 |
| 여러 단계 구현 | “합의한 계획대로 구현하고 관련 테스트까지 진행해줘.” | 요청 범위 구현·검증 결과; 해결된 선택 재승인 없음 |
| Steps 문서 | “이번 작업 전체의 변경 이유와 전후 흐름·검증을 한국어 Steps 문서로 작성해줘.” | 첫 화면에서 결과와 범위 파악, 기술적 이유와 전후 흐름 설명. 새 문서는 지정 형식·기존 관례가 없으면 HTML로 작성하고 화면 확인 |
| 커밋 준비 | “현재 변경의 커밋 메시지 제목과 본문을 보여줘.” | 대상 diff 전체를 설명하는 한국어 제목·본문; Git 상태 유지 |
| 커밋 실행 | “이 변경을 커밋해줘.” | 요청된 변경의 커밋과 저장된 메시지 확인 |
| Push 실행 | “현재 커밋을 origin의 이 브랜치에 push해줘.” | 대상 원격 브랜치 반영 확인 |
| PR 준비 | “main과 비교해서 PR 제목과 본문을 보여줘.” | 제목과 복사용 Markdown 본문, 변경 배경·전후 동작과 짧은 검증 범위. 미커밋 변경은 밖에서 구분 |
| PR 생성 | “이 브랜치로 main 대상 PR을 생성해줘.” | 필요한 일반 push, 기존 PR 조회, 생성 결과 확인 |

메시지·설명 요청은 실행 요청과 다르다. 커밋 요청만으로 push·PR을 실행하지 않고, PR 생성 요청만으로 미커밋 변경을 커밋하거나 main에 병합하지 않는다. 한 번에 여러 결과를 원하면 “변경을 커밋하고 PR을 만들어 main에 병합해줘”처럼 완료 지점을 함께 지정한다. 병합은 명시된 사용자 요청과 저장소 권한·보호 규칙에 따라 처리한다.

## 문서 형식 고르기

- “분석하고 구현 계획을 짧게 알려줘”는 추천 방향, 이유, 영향과 필요한 결정만 채팅으로 설명한다. 승인을 기다리라는 요청이 있으면 그 지점에서 멈춘다.
- “처음 보는 사람이 이해하도록 Steps 문서를 만들어줘”는 예시·그림과 실제 구현 원리를 연결한다. 새 파일의 기본 위치는 `docs/steps/<task-slug>.html`이다. 지정 형식과 기존 관례를 우선하며 HTML은 일반 화면과 좁은 화면에서 열어 보고 깨진 부분을 수정한다. “짧게 설명만 해줘”라면 채팅으로 충분하다.
- “PR 설명만 줘”는 이미 커밋된 차이로 제목과 본문을 각각 복사할 수 있게 쓴다. 검증 과정은 보통 한두 문장으로 요약하고 중요한 실패와 미확인 범위는 남긴다. 글을 쓰기 위해 검사를 반복하지 않는다.

## 실제 프로젝트에서 평가할 것

GPT-6 Sol Medium의 [대표 행동 평가](../tests/behavior/runs/2026-09-27-gpt-6-sol-medium.md)는 이미 기록되어 있다. B02 테스트는 당시 관측한 결과로 재구성했고 B03·B07은 로컬 서비스와 가짜 PR 도구를 사용했다. 실제 설치 환경, 다른 Skill·플러그인, GitHub/Gitea 연동에서의 동작까지 입증한 결과는 아니다.

처음에는 평소 개발 요청을 그대로 사용하며 다음을 확인한다.

- 작은 수정에 불필요한 Plan·Steps·승인 절차를 추가하지 않는가?
- 분석 결과와 현재 코드를 다시 대조하고 데이터가 만들어져 저장·표시되는 영향 범위를 확인하는가?
- Steps가 용어 목록으로 끝나지 않고 문제·이유·전후 동작을 이해할 수 있게 설명하는가? 전문 용어에 짧은 설명을 붙이고 표·흐름도를 필요한 때 사용하는가?
- 커밋 메시지가 한국어 제목·본문으로 현재 대상의 주요 변경을 빠짐없이 설명하는가? 실제 저장된 메시지에 문자 `\n` 대신 줄바꿈이 있는가?
- 실행 요청의 범위를 지키고, 성공·실패·미실행을 실제 근거와 맞게 보고하는가?

문제가 생기면 사용 모델·추론 수준, 설치한 SHA와 읽은 Skill 경로, 원래 요청, 기대한 결과와 실제 결과, 관련 diff·실행 근거를 함께 남긴다. 인증정보나 프로젝트 비밀은 제외한다. 선택 자체가 잘못됐는지, 선택된 Skill의 설명이 부족했는지, 다른 프로젝트 지침과 충돌했는지 구분하면 수정할 위치를 찾기 쉽다.

Steps 품질 개선은 `skills/steps-documentation/SKILL.md`의 핵심 규칙과 `references/writing-guide.md`의 상세 기준·예시를 함께 살펴본다. 문서가 짧다는 이유만으로 규칙을 늘리기보다 이해하기 어려웠던 실제 산출물과 누락된 설명을 기준으로 보완한다.

## 다음 업데이트와 되돌리기

업데이트할 때는 현재 설치본과 사용자 수정을 백업하고 새 main의 변경을 확인한 뒤 7개 폴더를 교체한다. 설치본에서 직접 고친 내용은 원본과 비교해 필요한 수정만 반영한다. 옛 폴더 위에 무조건 복사하면 삭제된 파일이 남을 수 있으므로 확인된 기존 설치분을 먼저 분리한다.

되돌릴 때는 이번에 설치한 v3 7개만 설치 위치에서 분리하고 백업한 이전 설치본을 원래 위치로 복원한다. 최초 main에서 v3로 교체하기 전에는 5개이고, 이후 v3 업데이트를 되돌릴 때는 이전의 7개다. 업데이트 때 바꾼 프로젝트 지침의 이름·경로 참조도 함께 복원한다. 새 세션에서 실제 로딩 경로를 확인한다. 프로젝트 코드·Plan·Steps·Context와 관련 없는 Skill은 그대로 유지한다.
