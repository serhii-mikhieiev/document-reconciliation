"""Synthetic input adapter. The graph and decimal comparison come from the source application."""
from decimal import Decimal, InvalidOperation
from typing import Any

from .comparison import compare_price
from .enums import MatchStatus
from .matching import resolve_candidates
from .models import CanonicalValue, MatchCandidate


def decimal_value(value: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError("Decimal input must be a string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid decimal") from exc
    if not result.is_finite() or result < 0:
        raise ValueError("Decimal must be finite and nonnegative")
    return result


def validated_rows(rows: list[dict[str, str]], prefix: str) -> dict[str, dict[str, str]]:
    result = {}
    for row in rows:
        key = row["id"]
        if not isinstance(key, str) or not key.startswith(prefix + ":") or not key[len(prefix)+1:]:
            raise ValueError("Invalid source row ID")
        if key in result:
            raise ValueError("Duplicate source row ID")
        if not isinstance(row["sku"], str) or not row["sku"].strip():
            raise ValueError("Missing identity")
        decimal_value(row["price"])
        result[key] = row
    return result


def reconcile(order_rows: list[dict[str, str]], confirmation_rows: list[dict[str, str]],
              tolerance_percent: str) -> list[dict[str, Any]]:
    tolerance = decimal_value(tolerance_percent)
    if tolerance > 100:
        raise ValueError("Tolerance must be at most 100 percent")
    order = validated_rows(order_rows, "order")
    confirmation = validated_rows(confirmation_rows, "confirmation")
    # Equivalent to the original exact-identity branch, using only invented SKU values.
    candidates = [
        MatchCandidate(order_position_id=left_id, confirmation_position_id=right_id,
                       policy_id="synthetic-exact-identity/v1", identity_tier=1,
                       signals=["sku:" + left["sku"]], evidence_ids=[left_id, right_id])
        for left_id, left in order.items()
        for right_id, right in confirmation.items()
        if left["sku"] == right["sku"]
    ]
    report = []
    for match in resolve_candidates(list(order), list(confirmation), candidates):
        field = None
        if match.status == MatchStatus.MATCHED:
            left_id, right_id = match.order_position_id, match.confirmation_position_id
            field = compare_price(
                "list_unit_price",
                CanonicalValue(value=decimal_value(order[left_id]["price"]), evidence_ids=[left_id + ":price"]),
                CanonicalValue(value=decimal_value(confirmation[right_id]["price"]), evidence_ids=[right_id + ":price"]),
                tolerance,
            )
        report.append({"match": match, "price": field})
    return report
