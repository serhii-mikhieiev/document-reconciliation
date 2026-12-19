from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from .enums import MatchStatus, PriceDirection, ResultStatus, Severity


class EvidenceRef(BaseModel):
    evidence_ids: list[str] = Field(default_factory=list)

    @field_validator("evidence_ids")
    @classmethod
    def unique_ids(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value):
            raise ValueError("evidence IDs must be unique")
        return value


class CanonicalValue(EvidenceRef):
    value: str | int | Decimal | date | None = None
    normalized: str | None = None
    explicit: bool = True


class MatchCandidate(EvidenceRef):
    order_position_id: str
    confirmation_position_id: str
    policy_id: str
    identity_tier: int = Field(ge=1)
    signals: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    forbidden: bool = False


class PositionMatch(EvidenceRef):
    status: MatchStatus
    order_position_id: str | None = None
    confirmation_position_id: str | None = None
    policy_id: str
    signals: list[str] = Field(default_factory=list)
    alternatives: list[str] = Field(default_factory=list)


class FieldComparison(BaseModel):
    field: str
    order_value: str | Decimal | int | date | None = None
    confirmation_value: str | Decimal | int | date | None = None
    status: ResultStatus
    severity: Severity
    direction: PriceDirection | None = None
    deviation_percent: Decimal | None = None
    message: str
    order_evidence_ids: list[str] = Field(default_factory=list)
    confirmation_evidence_ids: list[str] = Field(default_factory=list)
