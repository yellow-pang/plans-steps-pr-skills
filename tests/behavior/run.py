"""Run isolated skill scenarios. Machine checks are independent of answer review."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from lab import HERE, Lab, files
from scenarios import changes, development, review, state

CASES = {**changes.CASES, **development.CASES, **review.CASES, **state.CASES}


def run_case(case, options, metadata):
    output = options.output / case
    output.mkdir()
    report = dict(case=case, **metadata, sessions=[], checks=[], probes=[])
    with tempfile.TemporaryDirectory(prefix="skill-case-") as temp:
        root = Path(temp).resolve()
        try:
            lab = Lab(root, case, options.codex, report)
            CASES[case](lab)
            for name in files(root, mock_remote=case == "B07"):
                if Path(name).suffix in (".html", ".md", ".py"):
                    target = output / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(lab.path(name), target)
            if case == "B07":
                report["provider"] = dict(calls=lab.read(".local/calls").splitlines(),
                                          pr=json.loads(lab.read(".local/pr.json") or "{}"))
            if not report["sessions"] or not report["checks"]:
                raise RuntimeError("실행 또는 검사 기록이 없습니다.")
            report["status"] = "passed" if all(c["ok"] for c in report["checks"]) else "failed"
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError, StopIteration, KeyError) as error:
            report["status"] = "error"
            report["error"] = str(error)
        content = json.dumps(report, ensure_ascii=False, indent=2)
        content = content.replace(str(root), "<workspace>").replace(str(Path.home()), "~")
        (output / "result.json").write_text(content + "\n", encoding="utf-8")
    issues = [c["check"] for c in report["checks"] if not c["ok"]]
    print(case, report["status"], *issues, flush=True)
    return report["status"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", help="ID 목록. 생략하면 실행 없이 목록만 표시")
    parser.add_argument("--all", action="store_true", help="모든 변형까지 모델로 실행")
    parser.add_argument("--output", type=Path, help="결과를 저장할 새 폴더")
    parser.add_argument("--codex", default="codex", help="Codex CLI 실행 파일")
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    args = parser.parse_args()
    selected = sorted(CASES) if args.all else args.cases
    if not selected:
        print(" ".join(sorted(CASES)))
        return 0
    if (args.all and args.cases) or len(set(selected)) != len(selected) or set(selected) - CASES.keys():
        parser.error("실행할 사례 ID를 중복 없이 지정하거나 --all을 사용하세요.")
    if not args.output or args.output.exists():
        parser.error("--output으로 새 폴더를 지정하세요.")
    args.codex = shutil.which(args.codex)
    if not args.codex:
        parser.error("Codex CLI를 찾을 수 없습니다.")
    args.codex = os.path.abspath(args.codex)
    version = subprocess.check_output([args.codex, "--version"], text=True).strip()
    source = HERE.parents[1] / "skills"
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser().resolve()
    os.environ["CODEX_HOME"] = str(home)
    manifest = files(source)
    for skill in source.iterdir():
        if skill.is_dir() and files(skill) != files(home / "skills" / skill.name):
            parser.error(f"{skill.name}의 평가용 설치본과 원본이 다릅니다. CODEX_HOME 경로를 확인하세요.")
    args.output.mkdir(mode=0o700, parents=True)
    metadata = dict(cli=version, model="gpt-6-sol", effort="medium", descriptions=True, skills_sha256=manifest)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        states = list(pool.map(lambda key: run_case(key, args, metadata), selected))
    print(f"자동 검사 통과 {states.count('passed')}/{len(states)} · 결과물 판단은 별도")
    return 2 if "error" in states else int("failed" in states)


if __name__ == "__main__":
    raise SystemExit(main())
