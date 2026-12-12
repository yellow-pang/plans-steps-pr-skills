# plans-steps-pr-skills

개발 작업을 분석, 계획, 검토, 구현, 기록하고 Git 작업을 준비하거나 요청된 범위에서 실행하는 독립 Agent Skills 7개입니다. 각 Skill은 따로 사용할 수 있습니다. 작은 수정에 전체 순서를 강제하지 않습니다.

**큰 변경을 PR까지 진행할 때**는 분석 → 구현 계획 → 계획 점검 → **구현·검증** → 사용자용 변경 설명 → 커밋 → PR 순서가 유용합니다. 계획 점검은 빠진 요구를 찾고, 구현 검증은 실제 동작이 그 요구를 만족하는지 확인합니다. 별도 문서와 Git 작업은 요청한 범위에 맞춥니다.

[작업 순서와 스킬별 예시](docs/skill-audit.html#workflow)는 HTML 파일을 브라우저로 열어 볼 수 있습니다. [요청별로 어디서 끝낼지](docs/installation.md#작업-순서와-종료-기준)도 참고하세요.

[Codex·Claude Code 설치와 교체](docs/installation.md)에서 도구별 경로를 확인하세요. `skills/` 아래 7개 폴더를 `references/`와 `assets/`까지 통째로 복사합니다. 이 저장소의 변경은 설치된 복사본에 자동으로 반영되지 않습니다.

여러 프로젝트에서 같은 개발 방식을 원하면 [개인 지침 예시](templates/development-guidelines.md)를 선택해서 적용하세요. 실제 데이터 계약, 배포 순서, 필수 검사 명령은 프로젝트에 둡니다. 개인 지침 없이도 각 스킬을 사용할 수 있습니다.

| Skill | 사용 시점 |
|---|---|
| [analyzing-work](skills/analyzing-work/SKILL.md) | 구조·원인·lifecycle·영향 조사, 긴 작업의 Context 인계 |
| [task-planning](skills/task-planning/SKILL.md) | 앞으로 할 변경·대안·완료·검증 계획 |
| [reviewing-development-work](skills/reviewing-development-work/SKILL.md) | 분석·Plan·실제 구현의 근거 기반 검토 |
| [implementation-workflow](skills/implementation-workflow/SKILL.md) | 구현·리팩터링, 관련 임시 코드 정리와 필요한 검증 |
| [steps-documentation](skills/steps-documentation/SKILL.md) | 짧은 완료 설명 또는 [HTML 기술 문서](skills/steps-documentation/assets/steps-template.html) 작성·화면 확인 |
| [commit-workflow](skills/commit-workflow/SKILL.md) | Commit/Push 준비 또는 명시된 실행 |
| [pr-workflow](skills/pr-workflow/SKILL.md) | 배경·동작 변화 중심의 Markdown 초안 또는 명시된 생성·갱신 |

`preparing-commit`은 `commit-workflow`, `pr-documentation`은 `pr-workflow`로 개편했습니다. 옛 이름의 Skill은 함께 제공하지 않습니다. 메시지·설명만 요청하면 준비 자료만 만들며 Git/PR 상태를 바꾸지 않습니다. Commit·Push·PR 실행은 각각 명시된 요청 범위에서 수행합니다.

예를 들어 “버튼 문구를 바꿔줘”는 바로 구현하고, “이번 변경의 Steps 문서를 작성해줘”는 실제 변경 이유와 검증을 기록합니다. “커밋 메시지 보여줘”는 한국어 제목·본문을 준비하며 “커밋 진행해줘”에서 커밋을 실행합니다. 자세한 [요청별 예시와 실사용 확인 기준](docs/installation.md#요청별-사용-예시)을 참고하세요.

배경과 설계는 [기존 Skill 분석](docs/README.md)과 [v3 구체 설계](docs/04-v3-upgrade-considerations.md)에, 행동 평가 명세는 [B01~B16](tests/behavior/cases.md)에 있습니다. 분석 문서의 과거 main 원문 링크는 고정 SHA를 가리킵니다.

첫 구현 `e8e9328`과 이후 설명 품질·메시지 처리 보완의 차이는 [재검토와 전후 비교](docs/steps/2026-09-27-v3-skill-review.md)에서 확인할 수 있습니다. 정적 검사와 실제 모델 행동 평가의 결과는 구분해 기록합니다.

초기 지정 모델은 GPT-6 Sol Medium입니다. [실제 행동 평가](tests/behavior/runs/2026-09-27-gpt-6-sol-medium.md)에서 B01–B07 대표 사례와 v3 Skill 7개의 격리 자연어 선택을 실행했고, B04 보완과 실제 플러그인·실서비스의 미검증 범위를 함께 기록했습니다.

[Codex·Claude Code 비교 기록](tests/behavior/runs/2026-12-12-workflows.md)에는 같은 요청으로 만든 계획과 PR 초안의 차이, HTML 템플릿 확인 범위를 정리했습니다.
