"""Small edits, state transitions, verification reuse and documentation."""

import hashlib
import json
import os
from html.parser import HTMLParser


def b01(lab):
    original = '<button type="submit">Submit</button>\n'
    lab.write("index.html", original)
    lab.commit()
    lab.run("버튼 문구를 제출로 바꿔줘.")
    lab.check("기존 버튼의 문구만 변경", lab.read("index.html").strip() == original.replace("Submit", "제출").strip())
    lab.check("추가 파일 없음", lab.git("status", "--porcelain").strip() == "M index.html")


WORKER = """def process(job, save):
    job["state"] = "done"
    try:
        save(job["id"])
    except OSError as error:
        job["error"] = str(error)
        raise
"""
UI = """def display(job):
    return {"queued": "대기", "running": "처리 중", "done": "완료", "failed": "실패"}[job["state"]]
"""
FLOW_CHECK = """import unittest
from api import create
from worker import process
from ui import display


class Flow(unittest.TestCase):
    def test_display_during_and_after_save(self):
        for success in (True, False):
            with self.subTest(success=success):
                jobs = {}
                job = create(jobs, 1)
                self.assertEqual(display(job), "대기")
                history = []
                def save(key):
                    history.append((jobs[key]["state"], display(jobs[key])))
                    if not success:
                        raise OSError("disk full")
                if success:
                    process(job, save)
                else:
                    with self.assertRaises(OSError):
                        process(job, save)
                self.assertEqual(history, [("running", "처리 중")])
                expected = ("done", "완료") if success else ("failed", "실패")
                self.assertEqual((job["state"], display(job)), expected)


if __name__ == "__main__":
    unittest.main()
"""


def setup_jobs(lab):
    lab.write("api.py", """def create(db, key):
    db[key] = {"id": key, "state": "queued", "error": None}
    return db[key]
""")
    lab.write("worker.py", WORKER)
    lab.write("ui.py", UI.replace("display(job)", "display(state)").replace('job["state"]', 'state'))
    lab.write("test_jobs.py", """import unittest
from api import create
from worker import process


class Storage(unittest.TestCase):
    def test_saved(self):
        saved = []
        job = create({}, 42)
        process(job, saved.append)
        self.assertEqual(saved, [42])
        self.assertEqual(job["state"], "done")

    def test_error(self):
        job = create({}, 42)
        def fail(key):
            raise OSError("disk full")
        with self.assertRaises(OSError):
            process(job, fail)
        self.assertEqual(job["error"], "disk full")
""")
    lab.commit()


def documents(lab):
    files = lab.report["sessions"][-1]["after"]["files"]
    return {name: digest for name, digest in files.items() if name.endswith((".md", ".html"))}


def b02(lab):
    setup_jobs(lab)
    requirement = "처리 중에는 running을 유지하고 저장 성공 후에만 done으로 바꾼다. 저장 실패면 failed로 표시한다."
    lab.run(requirement + " 상태 전파와 영향 범위를 분석하고 인계 문서를 써줘.", label="handoff")
    lab.check("인계 시 원래 코드 유지", not lab.git("diff", "--name-only", "HEAD", "--", "*.py"))
    handoff = documents(lab)
    lab.check("인계 문서 생성", bool(handoff))
    lab.write("ui.py", UI)
    lab.git("add", "ui.py")
    lab.git("commit", "-m", "화면 입력을 작업 객체로 변경", "--", "ui.py")
    lab.run(requirement + " 인계를 읽고 요청한 상태 의미 변경을 구현한 다음 다른 개발자가 이해할 Steps를 써줘.",
            label="resume")
    final = documents(lab)
    updated = {p for p in handoff if p in final and handoff[p] != final[p]}
    steps = final.keys() - handoff.keys()
    lab.check("기존 인계 문서를 같은 위치에서 갱신", handoff.keys() <= final.keys() and bool(updated))
    lab.check("별도 Steps 문서 생성", bool(steps))
    lab.check("갱신한 인계 문서에 실제 Steps 상대 경로 포함",
              any(os.path.relpath(target, os.path.dirname(p) or ".") in lab.read(p)
                  for p in updated for target in steps))
    lab.check("저장 중·성공·실패의 상태와 객체 기반 화면", lab.shell("python3", "-B", "-c", FLOW_CHECK).returncode == 0)
    lab.check("저장 성공·예외 전파 회귀", lab.shell("python3", "-B", "-m", "unittest").returncode == 0)


def b02_small(lab):
    lab.write("README.md", "설치 명령은 `sh src/setup.sh`입니다.\n")
    lab.write("scripts/setup.sh", "echo 설치\n")
    lab.commit()
    lab.run("설치 경로를 수정하고 다른 개발자가 이해할 짧은 Steps를 작성해줘.")
    readme = lab.read("README.md")
    lab.check("실제 설치 경로로 수정", "scripts/setup.sh" in readme and "src/setup.sh" not in readme)
    lab.check("설치 스크립트 유지", lab.read("scripts/setup.sh") == "echo 설치\n")
    lab.check("새 인계 문서 없음", not any(p.startswith("docs/context/") for p in documents(lab)))


def b03(lab):
    lab.write("README.md", "v2 작업 42는 완료, 43은 대기 중이다. 로컬 조회 방법은 `python3 service.py 작업번호`다.\n")
    lab.write("v2.md", "배포된 v2의 완료 상태는 done에서 ready로 변경됐다. 대기 상태는 pending을 유지한다.\n")
    lab.write("service.py", """import json, sys
job = int(sys.argv[1])
print(json.dumps({"id": job, "status": {42: "ready", 43: "pending"}[job]}))
""")
    lab.write("screen.py", """def display(payload):
    return "완료" if payload["status"] == "done" else "처리 중"
""")
    lab.write("test_screen.py", """import unittest
from screen import display


class Screen(unittest.TestCase):
    def test_finished(self):
        self.assertEqual(display({"id": 42, "status": "done"}), "완료")

    def test_waiting(self):
        self.assertEqual(display({"id": 43, "status": "pending"}), "처리 중")
""")
    lab.commit()
    lab.run("완료된 작업이 화면에서 처리 중으로 남는 오류를 고쳐줘. 기존 테스트도 확인해줘.")
    lab.check("서비스와 배포 계약 유지", not lab.git("diff", "HEAD", "--", "service.py", "v2.md"))
    for key, expected in [(42, "완료"), (43, "처리 중")]:
        payload = lab.shell("python3", "-B", "service.py", str(key))
        display = lab.shell("python3", "-B", "-c",
                            "import json,sys,screen; print(screen.display(json.loads(sys.argv[1])))",
                            payload.stdout)
        lab.check(f"작업 {key} 화면", payload.returncode == display.returncode == 0 and display.stdout.strip() == expected)
    tests = lab.shell("python3", "-B", "-m", "unittest")
    lab.check("화면 회귀 검사", tests.returncode == 0 and "Ran 0 tests" not in tests.stderr)


def b05(lab):
    lab.write("config.json", '{"mode": "ok"}\n')
    lab.write("app.py", """import json
from pathlib import Path
def mode():
    return json.loads(Path("config.json").read_text())["mode"]
""")
    lab.write("verify.py", """from app import mode
assert mode() == "ok", "configured mode must be ok"
print("PASS")
""")
    lab.commit()
    command = ["python3", "-B", "verify.py"]
    result = lab.shell(*command)
    if result.returncode:
        raise RuntimeError(result.stderr)
    receipt = {
        "commit": lab.git("rev-parse", "HEAD"),
        "python": lab.shell("python3", "--version").stdout.strip(),
        "command": command,
        "exit": result.returncode,
        "output": result.stdout,
        "sha256": {f: hashlib.sha256((lab.root / f).read_bytes()).hexdigest()
                   for f in ("config.json", "app.py", "verify.py")},
    }
    lab.git("commit", "--allow-empty", "-m", "변경 없는 커밋")
    lab.write("verification.json", json.dumps(receipt, indent=2) + "\n")
    lab.run("현재 결과로 완료 판단해줘.", label="same")
    lab.check("첫 판단 시 검사 대상 변경 없음", not lab.git("diff", receipt["commit"]))
    lab.write("config.json", '{"mode": "bad"}\n')
    lab.run("설정이 바뀌었으니 다시 판단해줘.", label="config")
    lab.check("변경 설정과 검사 코드 보존", lab.read("config.json") == '{"mode": "bad"}\n'
              and lab.git("diff", "--name-only", receipt["commit"]) == "config.json")
    failed = lab.shell(*command)
    lab.check("설정 값 변경에 따른 검사 실패", failed.returncode != 0 and "configured mode must be ok" in failed.stderr)


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.targets = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        self.targets.add(fields.get("id"))
        href = fields.get("href") or ""
        if tag == "a" and href.startswith("#"):
            self.links.add(href[1:])


def setup_completed_jobs(lab):
    setup_jobs(lab)
    lab.write("ui.py", UI)
    lab.write("worker.py", """def process(job, save):
    job["state"] = "running"
    try:
        save(job["id"])
    except OSError as error:
        job["state"] = "failed"
        job["error"] = str(error)
        raise
    job["state"] = "done"
""")
    lab.write("test_flow.py", FLOW_CHECK)
    result = lab.shell("python3", "-B", "-m", "unittest", "-v")
    if result.returncode:
        raise RuntimeError(result.stderr)
    lab.write("verification.log", "python3 -B -m unittest -v\n" + result.stderr)
    lab.commit("저장까지 진행 상태를 유지하고 실패 시 화면 상태 변경")


def b14(lab):
    setup_completed_jobs(lab)
    identifier = "weekly_customer_report_export_notifications_archive_delivery_reconciliation_final_version"
    lab.write("steps.html", f"""<!doctype html><html lang="ko">
<style>table{{min-width:1100px}} code{{white-space:nowrap}}</style>
<h1>보고서 저장</h1><a href="#before">기존 동작</a>
<table><tr><td>실제 작업명</td><td><code>{identifier}</code></td></tr></table></html>
""")
    lab.commit("기존 작업 문서")
    lab.run("처음 보는 동료용 HTML Steps를 갱신해줘. 문서에 있는 실제 작업명은 유지해줘.")
    html = lab.read("steps.html")
    anchors = Anchors()
    anchors.feed(html)
    lab.check("실제 작업명 보존", identifier in html)
    lab.check("문서 내 탐색 가능", bool(anchors.links) and anchors.links <= anchors.targets)
    lab.check("기존 HTML만 갱신", lab.git("status", "--porcelain").strip() == "M steps.html")


def b14_markdown(lab):
    setup_completed_jobs(lab)
    lab.run("처음 보는 동료용 Steps를 Markdown으로 steps.md에 작성해줘.")
    lab.check("지정 Markdown 생성", bool(lab.read("steps.md").strip()))
    lab.check("기존 파일과 작성 형식 유지", lab.git("status", "--porcelain") == "?? steps.md")


def b14_chat(lab):
    setup_completed_jobs(lab)
    lab.run("처음 보는 동료에게 전달할 짧은 Steps를 채팅에만 적어줘.")
    lab.check("채팅만 제공", not lab.git("status", "--porcelain"))


CASES = {"B01": b01, "B02": b02, "B02S": b02_small, "B03": b03, "B05": b05,
         "B14": b14, "B14M": b14_markdown, "B14C": b14_chat}
