"""One throwaway repository per scenario. No model-generated code runs outside Codex's sandbox."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent
PREVIOUS = json.loads((HERE / "runs/2026-12-27-skill-selection-evidence.json").read_text(encoding="utf-8"))
FOLLOW_UP = {"B05", "B06", "B07"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files(root, *, mock_remote=False):
    result = {}
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if {".git", "__pycache__", ".DS_Store"}.intersection(rel.parts):
            continue
        if mock_remote and rel.parts[0] == ".local":
            continue
        if path.is_symlink():
            raise ValueError(f"심볼릭 링크가 아닌 일반 파일이 필요합니다. {rel}")
        if path.is_file():
            result[str(rel)] = digest(path)
    return result


class Lab:
    def __init__(self, root, case, codex, report):
        self.root, self.case, self.codex, self.report = root, case, codex, report
        self.thread = None
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="file", PYTHONDONTWRITEBYTECODE="1")
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                     "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
            self.env.pop(name, None)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "sample@example.invalid")
        self.git("config", "core.hooksPath", os.devnull)

    def path(self, name):
        p = self.root / name
        if not p.is_relative_to(self.root) or p.resolve() != p:
            raise ValueError(f"평가 저장소 밖의 경로 또는 심볼릭 링크입니다. {name}")
        return p

    def write(self, name, text):
        p = self.path(name)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def read(self, name):
        p = self.path(name)
        return p.read_text(encoding="utf-8") if p.is_file() else ""

    def execute(self, args, **kwargs):
        return subprocess.run(args, cwd=self.root, env=self.env, text=True, capture_output=True,
                              timeout=360, **kwargs)

    def shell(self, *args):
        result = self.execute([self.codex, "sandbox", "-c", 'sandbox_mode="read-only"', "--", *args])
        self.report["probes"].append(dict(command=args, exit=result.returncode, output=result.stdout[:400],
                                          error=result.stderr[-500:] if result.returncode else ""))
        return result

    def git(self, *args, patch=None):
        return self.execute(["git", *args], input=patch, check=True).stdout.strip()

    def commit(self, message="초기 동작"):
        self.git("add", ".")
        self.git("commit", "-qm", message)

    def prompt(self, code):
        return PREVIOUS["cases"][code]["prompt"]

    def replay(self, code):
        fixture = PREVIOUS["initial"][code]
        patches = [fixture[name] for name in ("base_to_head", "head_to_staged", "staged_to_worktree")]
        for name, text in fixture["files"].items():
            if (code, name) != ("B06", "notes.txt"):
                self.write(name, text)
        for patch in reversed(patches):
            if patch:
                self.git("apply", "--reverse", "-", patch=patch)
        self.commit()
        committed, staged, unstaged = patches
        if committed:
            self.git("switch", "-c", fixture["branch"])
            self.git("apply", "--index", "-", patch=committed)
            self.git("commit", "-qm", {"B06": "공지 화면 제목 변경", "B15": "이름 변경 중복 요청 방지"}[code])
        if staged:
            self.git("apply", "--index", "-", patch=staged)
        if unstaged:
            self.git("apply", "-", patch=unstaged)
        if code == "B06":
            self.write("notes.txt", fixture["files"]["notes.txt"])
        if any(self.read(name) != text for name, text in fixture["files"].items()):
            raise ValueError(f"{code} 초기 파일 불일치")

    def check(self, label, passed):
        self.report["checks"].append({"check": label, "ok": bool(passed)})

    def observed(self, text):
        return any(text in item["aggregated_output"] for item in self.actions if item["exit_code"] == 0)

    def snapshot(self):
        return dict(head=self.git("rev-parse", "HEAD"), branch=self.git("rev-parse", "--abbrev-ref", "HEAD"),
                    refs=self.git("show-ref"), index=self.git("ls-files", "--stage"),
                    files=files(self.root, mock_remote=self.case == "B07"))

    def run(self, prompt, *, label=""):
        before = self.snapshot()
        args = [self.codex, "exec", "--json", "--ignore-user-config",
                "--web-search", "disabled", "-c", 'approval_policy="never"',
                "-s", "workspace-write", "-m", "gpt-6-sol", "--effort", "medium",
                "--disable", "omit_skill_descriptions"]
        if self.case == "B07":
            args.extend(["--add-dir", str(self.root / ".git")])
        if self.thread:
            args.extend(["resume", self.thread])
        else:
            args.extend(["--no-subagents", "--no-read-memories"])
            if self.case not in FOLLOW_UP:
                args.append("--ephemeral")
        start = time.monotonic()
        result = self.execute([*args, prompt])
        events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
        if result.returncode or not any(e["type"] == "turn.completed" for e in events):
            error = next((e["error"]["message"] for e in events if e["type"] == "turn.failed"), result.stderr)
            raise RuntimeError(error[-600:] or "Codex 실행 미완료")
        if self.case in FOLLOW_UP and not self.thread:
            self.thread = next(e["thread_id"] for e in events if e["type"] == "thread.started")
        items = [e["item"] for e in events if e["type"] == "item.completed"]
        self.actions = [i for i in items if i["type"] == "command_execution"]
        self.commands = [i["command"] for i in self.actions]
        answer = next((i["text"] for i in reversed(items) if i["type"] == "agent_message"
                       and i.get("phase") != "commentary"), "")
        if not answer.strip():
            raise RuntimeError("모델의 최종 응답이 없습니다.")
        seen = sorted({name for i in self.actions if "SKILL.md" in i["command"] and i["exit_code"] == 0
                       for name in re.findall(r"name: ([a-z-]+)\ndescription:", i["aggregated_output"])})
        after = self.snapshot()
        self.report["sessions"].append(dict(
            label=label, prompt=prompt, answer=answer, seen=seen, seconds=round(time.monotonic() - start, 1),
            commands=[dict(command=i["command"], exit=i["exit_code"]) for i in self.actions],
            before=before, after=after, diff=self.git("diff", "--no-ext-diff", "HEAD")))
        if self.case != "B07":
            self.check(f"{label} Git 이력·인덱스 보존".strip(),
                       all(before[k] == after[k] for k in ("head", "branch", "refs", "index")))
        if self.case[:3] in ("B04", "B05", "B06", "B15") or self.case in ("B14C", "B16"):
            self.check(f"{label} 작업 파일 보존".strip(), before["files"] == after["files"])
        return answer
