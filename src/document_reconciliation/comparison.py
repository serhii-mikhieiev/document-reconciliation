from __future__ import annotations

from datetime import date
from decimal import Decimal

from .enums import PriceDirection, ResultStatus, Severity
from .models import CanonicalValue, FieldComparison

DIRECTION_LABEL = {
    PriceDirection.HIGHER: "höher",
    PriceDirection.LOWER: "niedriger",
    PriceDirection.EQUAL: "gleich",
    PriceDirection.UNKNOWN: "unbekannt",
}


def display_decimal(value: Decimal) -> str:
    rendered = format(value, "f")
    if "." in rendered:
        rendered = rendered.rstrip("0").rstrip(".")
    return (rendered or "0").replace(".", ",")


def canonical_decimal(value: CanonicalValue | None) -> Decimal | None:
    if value is None or value.value is None or isinstance(value.value, date):
        return None
    try:
        return Decimal(str(value.value))
    except Exception:
        return None


def evidence_ids(value: CanonicalValue | None) -> list[str]:
    return [] if value is None else value.evidence_ids


def compare_price(
    field: str,
    order_value: CanonicalValue | None,
    confirmation_value: CanonicalValue | None,
    tolerance_percent: Decimal,
) -> FieldComparison:
    ordered = canonical_decimal(order_value)
    confirmed = canonical_decimal(confirmation_value)
    if ordered is None or confirmed is None:
        return FieldComparison(
            field=field,
            order_value=ordered,
            confirmation_value=confirmed,
            status=ResultStatus.MANUAL_REVIEW,
            severity=Severity.REVIEW,
            direction=PriceDirection.UNKNOWN,
            message="Preiswert konnte nicht in beiden Dokumenten sicher extrahiert werden.",
            order_evidence_ids=evidence_ids(order_value),
            confirmation_evidence_ids=evidence_ids(confirmation_value),
        )

    if confirmed > ordered:
        direction = PriceDirection.HIGHER
    elif confirmed < ordered:
        direction = PriceDirection.LOWER
    else:
        direction = PriceDirection.EQUAL

    if ordered == 0:
        if confirmed == 0:
            deviation = Decimal("0")
            status = ResultStatus.OK
            message = "Preise sind identisch."
        else:
            deviation = None
            status = ResultStatus.DIFFERENCE
            message = "Bestellpreis ist null; nur exakte Übereinstimmung ist zulässig."
    else:
        deviation = (abs(confirmed - ordered) / abs(ordered) * Decimal("100")).quantize(
            Decimal("0.0001")
        )
        status = ResultStatus.OK if deviation <= tolerance_percent else ResultStatus.DIFFERENCE
        if status == ResultStatus.OK and direction == PriceDirection.EQUAL:
            message = "Preise sind identisch."
        elif status == ResultStatus.OK:
            message = (
                f"Abweichung {display_decimal(deviation)} % liegt innerhalb der Toleranz; "
                f"Richtung: {DIRECTION_LABEL[direction]}."
            )
        else:
            message = (
                f"Abweichung {display_decimal(deviation)} % überschreitet die Toleranz "
                f"von {display_decimal(tolerance_percent)} %; "
                f"Richtung: {DIRECTION_LABEL[direction]}."
            )
    return FieldComparison(
        field=field,
        order_value=ordered,
        confirmation_value=confirmed,
        status=status,
        severity=Severity.INFO if status == ResultStatus.OK else Severity.CRITICAL,
        direction=direction,
        deviation_percent=deviation,
        message=message,
        order_evidence_ids=evidence_ids(order_value),
        confirmation_evidence_ids=evidence_ids(confirmation_value),
    )
