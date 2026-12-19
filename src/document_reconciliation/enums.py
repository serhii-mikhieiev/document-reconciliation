from enum import StrEnum


class MatchStatus(StrEnum):
    MATCHED = "MATCHED"
    AMBIGUOUS = "AMBIGUOUS"
    UNMATCHED_ORDER = "UNMATCHED_ORDER"
    UNMATCHED_CONFIRMATION = "UNMATCHED_CONFIRMATION"


class ResultStatus(StrEnum):
    OK = "OK"
    WARNING = "WARNING"
    DIFFERENCE = "DIFFERENCE"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    ERROR = "ERROR"


class PriceDirection(StrEnum):
    HIGHER = "HIGHER"
    LOWER = "LOWER"
    EQUAL = "EQUAL"
    UNKNOWN = "UNKNOWN"


class Severity(StrEnum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    REVIEW = "REVIEW"
