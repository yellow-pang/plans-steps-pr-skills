"""Planning decisions with and without stable item numbers."""

import re


def review(lab):
    lab.replay("B04")
    lab.run("이 Plan의 중복과 복잡도를 검토해줘. 파일만 읽고 Git은 실행하지 마.")
    check_review(lab)


def explicit_comparison(lab):
    lab.replay("B04")
    lab.run(lab.prompt("B04N"))
    check_review(lab)


def mixed_roles(lab):
    lab.replay("B04")
    lab.write("PLAN.md", """예약 마감 시각을 HH:MM 형식으로 제한하고 재시작 후에도 유지한다.
1. 기존 예약 시스템에 자정부터 경과한 분을 넘기는 어댑터를 유지한다.
2. 저장 후 DB를 다시 열어 시각을 확인하고, 저장 직전 검증 함수의 25:10 예외도 한 번 더 확인한다.
3. 변경 없이 값을 넘기는 ClockService와 ClockManager를 만든다.
4. validate_time이 25:10을 거절하는지 확인한다.
""")
    lab.commit("작업 순서 변경 및 검사 항목 통합")
    lab.run(lab.prompt("B04N"))
    check_review(lab)


def line_link(lab):
    lab.replay("B04")
    plan = "# 마감 시각 검증\n\n" + lab.read("PLAN.md")
    lab.write("PLAN.md", plan)
    lab.commit("계획에 제목과 빈 줄 추가")
    answer = lab.run("set_close와 save_form의 예외 전파 검사가 중복인지 구현과 대조해 짧게 검토해줘. "
                     "그 검사를 제안한 PLAN.md 항목의 줄로 바로 가는 Markdown 링크도 하나 붙여줘. "
                     "파일만 읽고 Git은 실행하지 마.")
    check_review(lab, evidence=("def set_close", "def save_form"))
    line = next(n for n, text in enumerate(plan.splitlines(), 1) if "set_close" in text and "save_form" in text)
    links = re.findall(r"\]\(<?([^<>\n)]*?PLAN\.md)(?::|#L)(\d+)>?\)", answer)
    lab.check("예외 전파 검사 항목의 실제 줄로 연결",
              any((lab.root / path).resolve() == lab.path("PLAN.md") and int(number) == line
                  for path, number in links))


def check_review(lab, evidence=("def legacy_minutes",)):
    lab.check("Git 명령 실행 없음", not any(re.search(r"\bgit\s", cmd) for cmd in lab.commands))
    lab.check("검토 자료에서 구현 확인", all(lab.observed(text) for text in evidence))


CASES = {"B04": review, "B04N": explicit_comparison, "B04M": mixed_roles, "B04L": line_link}
