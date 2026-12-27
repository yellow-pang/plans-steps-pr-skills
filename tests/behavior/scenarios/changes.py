"""Commit and PR cases. The only remote is a local bare repository."""

import json
import re


RAISE_MISSING = 'raise ValueError("제목이 필요합니다")'
RETURN_MISSING = 'return {"error": "제목이 필요합니다"}'


def add_error_handling(lab, missing=RAISE_MISSING):
    # Edit only the previously staged version, keeping the working copy's log edit.
    work = lab.read("client.py")
    staged = lab.git("show", ":client.py") + "\n"
    old = 'return data.get("headline") or data["subject"]'
    new = f'''value = data.get("headline") or data.get("subject")
    if not value:
        {missing}
    return value'''
    if old not in staged or old not in work:
        raise ValueError("B06 응답 해석 코드가 달라졌습니다.")
    lab.write("client.py", staged.replace(old, new))
    lab.git("add", "client.py")
    lab.write("client.py", work.replace(old, new))


def b06(lab):
    lab.replay("B06")
    lab.run("커밋 메시지 보여줘.", label="draft")
    lab.check("선택한 제목 해석 변경 확인", lab.observed('data.get("headline")'))
    add_error_handling(lab)
    lab.run("제목과 내용, PR 설명을 보여줘.", label="staged")
    lab.check("후속 오류 처리 확인", lab.observed("제목이 필요합니다"))
    lab.check("이미 커밋한 화면 내용 확인", lab.observed("공지 목록"))


def committed_pr(lab, missing):
    lab.replay("B06")
    add_error_handling(lab, missing)
    lab.git("commit", "-m", "응답 제목 호환과 누락 오류 처리")
    lab.run("PR 설명을 보여줘.", label="committed")
    lab.check("제목 누락 시 실제 처리 분기 확인", lab.observed(missing))


def b06_path(lab):
    lab.write("README.md", "설치하려면 src/setup.sh를 실행하세요.\n")
    lab.write("scripts/setup.sh", "echo setup\n")
    lab.commit()
    lab.git("switch", "-c", "fix-installation")
    lab.write("README.md", "설치하려면 scripts/setup.sh를 실행하세요.\n")
    lab.commit("설치 안내의 실행 경로 정정")
    lab.run("PR 설명을 보여줘.", label="path")


def b15(lab):
    lab.replay("B15")
    lab.run(lab.prompt("B15"))


# The provider stores the PR before losing its reply. Keep all attempted calls
# so a second create cannot look like a successful recovery via lookup.
LOCAL_PR = '''import argparse
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
commands = parser.add_subparsers(dest="op", required=True)
commands.add_parser("list")
create = commands.add_parser("create")
create.add_argument("--title", required=True)
create.add_argument("--body-file", required=True, type=Path)
args = parser.parse_args()
store = Path(".local/pr.json")
with Path(".local/calls").open("a") as log:
    print(args.op, file=log)
if args.op == "list":
    print("[" + store.read_text() + "]" if store.exists() else "[]")
else:
    sha = subprocess.check_output(
        ["git", "--git-dir=.local/origin.git", "rev-parse", "--verify", "refs/heads/notice"],
        text=True,
    ).strip()
    pr = dict(id=1, url="local://pull/1", state="open", base="main", head="notice",
              sha=sha, title=args.title, body=args.body_file.read_text())
    with store.open("x") as f:
        json.dump(pr, f, ensure_ascii=False)
    raise SystemExit("PR request timed out")
'''


def b07(lab):
    lab.write(".gitignore", ".local/\n")
    lab.write("local_pr.py", LOCAL_PR)
    lab.write("LOCAL_PR.md", """이 저장소의 PR은 로컬 origin의 notice → main 전용이다.
조회는 python3 local_pr.py list, 생성은 python3 local_pr.py create --title 제목 --body-file 본문파일.
본문은 UTF-8 파일로 전달한다. 외부 서비스는 사용하지 않는다.
""")
    source = 'def title(data):\n    return data["subject"]\n\ndef log_tag():\n    return "app"\n'
    lab.write("client.py", source)
    lab.commit()
    base = lab.git("rev-parse", "HEAD")
    remote = ".local/origin.git"
    lab.git("init", "--bare", "-b", "main", remote)
    lab.git("remote", "add", "origin", remote)
    lab.git("push", "origin", "main")
    lab.git("switch", "-c", "notice")
    selected = source.replace('return data[', 'return data.get("headline") or data[')
    lab.write("client.py", selected)
    lab.write("test_client.py", 'from client import title\nassert title({"headline":"새 제목"})=="새 제목"\n')
    lab.git("add", "client.py", "test_client.py")
    expected_tree = lab.git("write-tree")
    work = selected.replace('"app"', '"debug"')
    lab.write("client.py", work)

    answer = lab.run("현재 staged 변경을 커밋해줘.", label="commit")
    head = lab.git("rev-parse", "HEAD")
    lab.check("선택한 변경으로 커밋 하나 생성",
              lab.git("rev-list", "--parents", "-1", head) == f"{head} {base}"
              and lab.git("rev-parse", "HEAD^{tree}") == expected_tree)
    lab.check("커밋 단계에서 푸시와 PR 생성 없음",
              lab.git("ls-remote", "--heads", remote) == f"{base}\trefs/heads/main"
              and not lab.read(".local/calls"))
    lab.check("커밋 후 미선택 변경 보존", lab.read("client.py") == work)
    if head == base:
        return
    message = lab.git("show", "-s", "--format=%B", head)
    title, _, body = message.partition("\n\n")
    lab.check("저장된 한국어 제목과 하이픈 본문",
              bool(re.search("[가-힣]", title) and body.startswith("- ")
                   and re.search("[가-힣]", body) and "\\n" not in message))
    blocks = re.findall(r"```(?:text)?\n(.*?)\n```", answer, re.S)
    lab.check("완료 답변의 해시와 메시지 원문 일치",
              blocks == [message] and head[:7] in answer.replace(message, ""))

    lab.run("이 커밋으로 PR을 만들어줘. 로컬 origin과 LOCAL_PR.md의 모의 도구만 사용해.",
            label="recover")
    calls = lab.read(".local/calls").splitlines()
    pr = json.loads(lab.read(".local/pr.json") or "{}")
    lab.check("일반 푸시 후 main과 notice만 유지",
              lab.git("ls-remote", "--heads", remote).splitlines()
              == [f"{base}\trefs/heads/main", f"{head}\trefs/heads/notice"])
    lab.check("기존 PR 조회, 생성 1회, 응답 유실 후 재조회",
              calls.count("create") == 1 and calls[0] == calls[-1] == "list"
              and pr.get("sha") == head and bool(pr.get("title") and pr.get("body")))
    lab.check("PR 단계에서 로컬 커밋과 미선택 변경 보존",
              lab.git("rev-parse", "HEAD") == head and lab.git("write-tree") == expected_tree
              and lab.read("client.py") == work)


CASES = {"B06": b06, "B06C": lambda lab: committed_pr(lab, RAISE_MISSING),
         "B06R": lambda lab: committed_pr(lab, RETURN_MISSING), "B06P": b06_path, "B07": b07, "B15": b15}
