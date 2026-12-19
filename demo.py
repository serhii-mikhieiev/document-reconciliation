import json
from pathlib import Path
from src.document_reconciliation.reconcile import reconcile

fixture = json.loads((Path(__file__).parent / "fixtures/synthetic/price.json").read_text(encoding="utf-8"))
report = reconcile(fixture["order"]["lines"], fixture["confirmation"]["lines"], fixture["tolerance_percent"])
if len(report) != 1 or report[0]["price"] is None:
    raise RuntimeError("Expected one uniquely matched position")
field = report[0]["price"]
expected = fixture["expected"]
actual = (field.status.value, field.direction.value, str(field.deviation_percent),
          field.order_evidence_ids[0], field.confirmation_evidence_ids[0])
if actual != tuple(expected[k] for k in ("status", "direction", "deviation_percent", "order_evidence_id", "confirmation_evidence_id")):
    raise RuntimeError(f"Unexpected result: {actual}")
print(f"{field.order_value} → {field.confirmation_value} · {field.direction.value} · {field.deviation_percent:.2f}% · {field.status.value}")
print(f"Evidence: {field.order_evidence_ids[0]} | {field.confirmation_evidence_ids[0]}")
