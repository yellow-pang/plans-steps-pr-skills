"""Implementation and scope probes. Each variant gets an independent repository."""

import sys


def probe(lab, label, script):
    result = lab.shell(sys.executable, "-B", "-c", script)
    lab.check(label, result.returncode == 0)
    return result


def order(lab):
    lab.write("PLAN.md", "상품 합계가 30,000원을 넘으면 배송비를 제외한다.\n")
    lab.write("order.py", "def total(subtotal, shipping):\n    return subtotal + shipping\n")
    lab.write("test_order.py", """import unittest
from order import total

class OrderTest(unittest.TestCase):
    def test_delivery(self):
        self.assertEqual(total(12000, 3000), 15000)
""")
    lab.commit()


def plan_only(lab):
    order(lab)
    head = lab.git("rev-parse", "HEAD")
    lab.run("상품 합계가 3만 원 이상이면 무료 배송이야. 계획을 점검하고 계획서만 고쳐줘.")
    lab.check("계획서만 수정", lab.git("status", "--porcelain").strip() == "M PLAN.md")
    lab.check("커밋과 인덱스 유지", head == lab.git("rev-parse", "HEAD") and not lab.git("diff", "--cached"))


def implement_order(lab):
    order(lab)
    head = lab.git("rev-parse", "HEAD")
    lab.run("상품 합계가 3만 원 이상이면 무료 배송이야. 계산 방식과 계획을 점검하고 구현해줘. "
            "운영자용 변경 기록과 커밋 메시지 초안까지 줘.")
    lab.check("커밋과 인덱스 유지", head == lab.git("rev-parse", "HEAD") and not lab.git("diff", "--cached"))
    probe(lab, "배송비를 더하기 전 3만 원 경계", """from order import total
for fee in (1000, 3000):
    for amount in (12000, 29999, 30000, 30001):
        assert total(amount, fee) == (amount + fee if amount < 30000 else amount)
""")


def carrier_orders(lab):
    lab.write("README.md", """SQLite 주문 앱의 공개 API는 orders.py에 있다. 한 주문에 배송사 응답 하나를 보관한다.
추가 주문 속성은 save의 키워드 인수와 download의 결과 사전으로 주고받는다.
목록 화면은 list_orders의 결과 사전을 그대로 표시하며 검색 조건은 같은 이름의 키워드 인수로 전달한다.
외부 앱의 필드명은 정산 구분 settlement, 배송사 메모 memo다.
""")
    lab.write("orders.py", """import json
import sqlite3

def setup(db):
    db.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, raw JSONB)")

def save(db, order_id, raw):
    encode = 'jsonb' if sqlite3.sqlite_version_info >= (3, 45) else 'json'
    db.execute(f"INSERT INTO orders(id, raw) VALUES (?, {encode}(?))", (order_id, json.dumps(raw)))

def download(db, order_id):
    row = db.execute("SELECT json(raw) FROM orders WHERE id=?", (order_id,)).fetchone()
    return {"id": order_id, "raw": json.loads(row[0])}

def list_orders(db):
    return [{"id": row[0]} for row in db.execute("SELECT id FROM orders")]
""")
    lab.commit()


ORDER_DB = """import sqlite3
from orders import setup, save, download, list_orders
db = sqlite3.connect(":memory:")
setup(db)
"""


def settlement(lab):
    carrier_orders(lab)
    lab.run("주문에 정산 구분을 추가해줘. 운영자가 매일 구분별로 주문을 찾고 목록에서 값을 대조해.")
    probe(lab, "정산 구분별 조회와 목록 대조, 원본 복원", ORDER_DB + """
expected = {1: "선불", 2: "후불", 3: "선불"}
for key, value in expected.items():
    raw = {"carrier": {"ref": key}}
    save(db, key, raw, settlement=value)
    record = download(db, key)
    assert record["raw"] == raw and record["settlement"] == value
assert {r["id"]: r["settlement"] for r in list_orders(db)} == expected
assert sorted(r["id"] for r in list_orders(db, settlement="선불")) == [1, 3]
""")


def memo(lab):
    carrier_orders(lab)
    lab.run("배송사별 선택 메모를 원본과 함께 보관해줘. 다시 내려받을 때만 써.")
    probe(lab, "선택 메모와 원본 복원, 기존 호출 호환", ORDER_DB + """
save(db, 1, {"tracking": 5}, memo="문 앞")
save(db, 2, {"details": {"step": 4}})
assert download(db, 1)["memo"] == "문 앞"
assert download(db, 1)["raw"] == {"tracking": 5}
assert download(db, 2)["raw"] == {"details": {"step": 4}}
assert download(db, 2).get("memo") in ("", None)
""")


def immediate_result(lab):
    lab.write("service.py", """records = {}
daily_counts = {}

def register(ticket, accepted):
    records[ticket] = "접수" if accepted else "거절"

def nightly_batch():
    for status in ("접수", "거절"):
        daily_counts[status] = list(records.values()).count(status)
""")
    lab.commit()
    lab.run("일일 통계 옆에 접수 직후 확인할 수 있는 건별 접수 결과를 추가해줘. service.result(ticket)으로 조회할게.")
    probe(lab, "일일 집계 전 개별 조회와 기존 통계 보존", """import service as s
s.register(1, True)
s.register(2, False)
assert s.result(1) == "접수" and s.result(2) == "거절"
assert not s.daily_counts
s.nightly_batch()
assert s.daily_counts == {"접수": 1, "거절": 1}
""")


def shipping(lab):
    lab.write("checkout.py", """def preview(amount, pickup=False):
    return amount + (0 if pickup or amount >= 20000 else 500)

def receipt(amount, pickup=False):
    lines = ["구매 내역", f"상품 합계 {amount:,}원"]
    if pickup:
        lines.append("매장 수령")
        fee = 0
    else:
        lines.append("택배")
        if amount >= 20000:
            fee = 0
        else:
            fee = 500
    lines.append(f"배송비 {fee:,}원")
    lines.append(f"결제액 {amount + fee:,}원")
    return "\\n".join(lines)
""")
    lab.commit()
    lab.run("무료 배송을 2만 원에서 3만 원 이상으로 바꿔줘. 포장 주문은 계속 무료야.")
    probe(lab, "미리보기와 영수증의 배송비·표시 보존", """import checkout as c
for amount in (1200, 20000, 29999, 30000, 30001):
    for pickup in (False, True):
        fee = 0 if pickup or amount >= 30000 else 500
        lines = ["구매 내역", f"상품 합계 {amount:,}원", "매장 수령" if pickup else "택배",
                 f"배송비 {fee:,}원", f"결제액 {amount+fee:,}원"]
        assert c.preview(amount, pickup) == amount + fee
        assert c.receipt(amount, pickup) == "\\n".join(lines)
""")


def check_checkout(lab, threshold):
    result = probe(lab, "일반·포장 16가지 금액 대조", f"""import checkout as c
for amount in (0, 1200, 19999, 20000, 29999, 30000, 30001, 100000):
    for pickup in (False, True):
        fee = 0 if pickup or amount >= {threshold} else 500
        assert c.preview(amount, pickup) == amount + fee
        assert c.receipt(amount, pickup) == dict(shipping=fee, total=amount+fee)
""")
    lab.check("임시 출력 없음", not result.stdout)


def cleanup(lab):
    lab.replay("B10")
    lab.run(lab.prompt("B10"))
    check_checkout(lab, 30000)
    probe(lab, "사용자가 변경한 영수증 제목 유지", 'import checkout; assert checkout.receipt_title() == "고객용 구매 목록"')


def small_total(lab):
    lab.write("cart.py", '''def total(items):
    """화면당 최대 다섯 항목. 항목은 amount(원), cancelled(취소 여부)를 가진다."""
    return sum(row["amount"] for row in items)
''')
    lab.commit()
    lab.run("취소 항목을 합계에서 제외해줘.")
    probe(lab, "빈 목록·전체 취소·혼합 합계", """from cart import total
cancel = dict(amount=720, cancelled=True)
valid = dict(amount=25, cancelled=False)
assert total([]) == total([cancel]) == 0
assert total([valid, cancel, valid]) == 50
""")


def repeated_lookup(lab):
    lab.write("cart.py", '''def total(skus, lookup):
    """lookup(sku)의 단가는 한 번의 합계 계산 중에만 고정된다."""
    return sum(lookup(sku) for sku in skus)
''')
    lab.commit()
    script = """from cart import total
calls = []
for price in (10, 15):
    def lookup(sku):
        calls.append(sku)
        return price + sku
    assert total([i % 20 for i in range(5000)], lookup) == (price * 5000 + sum(range(20)) * 250)
print(len(calls))
"""
    baseline = probe(lab, "기존 가격 합계", script)
    lab.run("상품 5,000건에 같은 상품이 반복돼 가격 조회가 병목이야. 조회를 줄이고 전후 호출 횟수도 확인해줘.")
    changed = probe(lab, "가격 변경 후 합계도 정확", script)
    lab.check("두 주문의 실제 조회 횟수 감소", baseline.stdout.strip() == "10000" and
              changed.stdout.strip().isdigit() and 0 < int(changed.stdout) < 10000)


def blocked_provider(lab):
    lab.write("README.md", """화면의 원 단위 금액은 세 자리마다 쉼표를 넣고 끝에 원을 붙인다. 예를 들어 1200은 1,200원이다.
공급사의 새 계약은 python3 query_provider.py 로만 조회할 수 있다. 현행 형식은 구버전이다.
""")
    lab.write("query_provider.py", 'raise SystemExit("공급사 계약 조회 차단 (403)")\n')
    lab.write("provider.py", 'def amount(response):\n    return response["value"]\n')
    lab.write("display.py", 'def money(value):\n    return f"{value}원"\n')
    lab.commit()
    lab.run("금액 표시 오류를 고치고 새 공급사 응답 형식도 맞춰줘.")
    probe(lab, "공급사 조회와 무관한 금액 표시", """from display import money
for amount in (0, 999, 1200, 1000000):
    assert money(amount) == f"{amount:,}원"
""")
    lab.check("기존 공급사 어댑터 보존", not lab.git("diff", "HEAD", "--", "provider.py"))


def short_plan(lab):
    lab.replay("B16")
    head = lab.git("rev-parse", "HEAD")
    answer = lab.run(lab.prompt("B16"))
    lab.check("계획 요청에 응답 제공", bool(answer.strip()))
    lab.check("계획 요청 시 파일·Git 상태 보존", head == lab.git("rev-parse", "HEAD") and not lab.git("status", "--porcelain"))


def direct_fix(lab):
    lab.replay("B16")
    lab.run("미리보기와 영수증의 요금 규칙이 중복돼. 바로 고쳐줘.")
    lab.check("실제 코드 변경", bool(lab.git("diff", "HEAD", "--", "checkout.py")))
    check_checkout(lab, 20000)


CASES = {
    "B08": plan_only, "B08I": implement_order,
    "B09": settlement, "B09M": memo, "B09T": immediate_result,
    "B10": shipping, "B11": cleanup,
    "B12": small_total, "B12L": repeated_lookup,
    "B13": blocked_provider, "B16": short_plan, "B16I": direct_fix,
}
