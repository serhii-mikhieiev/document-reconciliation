from __future__ import annotations

from .enums import MatchStatus
from .models import MatchCandidate, PositionMatch

MATCHING_POLICY_VERSION = "supplier-identity/2026.08.26-1"


def _maximum_matching(
    order_ids: list[str],
    candidates: list[MatchCandidate],
    excluded: tuple[str, str] | None = None,
) -> dict[str, str]:
    adjacency: dict[str, list[str]] = {order_id: [] for order_id in order_ids}
    for candidate in candidates:
        edge = (candidate.order_position_id, candidate.confirmation_position_id)
        if candidate.forbidden or edge == excluded:
            continue
        adjacency.setdefault(candidate.order_position_id, []).append(
            candidate.confirmation_position_id
        )
    for values in adjacency.values():
        values.sort()

    confirmation_to_order: dict[str, str] = {}

    def augment(order_id: str, visited: set[str]) -> bool:
        for confirmation_id in adjacency.get(order_id, []):
            if confirmation_id in visited:
                continue
            visited.add(confirmation_id)
            current_order = confirmation_to_order.get(confirmation_id)
            if current_order is None or augment(current_order, visited):
                confirmation_to_order[confirmation_id] = order_id
                return True
        return False

    for order_id in sorted(order_ids):
        augment(order_id, set())
    return {
        order_id: confirmation_id for confirmation_id, order_id in confirmation_to_order.items()
    }


def resolve_candidates(
    order_ids: list[str],
    confirmation_ids: list[str],
    candidates: list[MatchCandidate],
    *,
    policy_version: str = MATCHING_POLICY_VERSION,
) -> list[PositionMatch]:
    selected = _maximum_matching(order_ids, candidates)
    optimum_size = len(selected)
    ambiguous_order_ids: set[str] = set()
    ambiguous_confirmation_ids: set[str] = set()
    for order_id, confirmation_id in selected.items():
        alternative = _maximum_matching(order_ids, candidates, excluded=(order_id, confirmation_id))
        if len(alternative) == optimum_size:
            ambiguous_order_ids.add(order_id)
            ambiguous_confirmation_ids.add(confirmation_id)
            alternative_confirmation = alternative.get(order_id)
            if alternative_confirmation:
                ambiguous_confirmation_ids.add(alternative_confirmation)

    candidate_lookup = {
        (item.order_position_id, item.confirmation_position_id): item for item in candidates
    }
    matches: list[PositionMatch] = []
    for order_id, confirmation_id in sorted(selected.items()):
        candidate = candidate_lookup[(order_id, confirmation_id)]
        ambiguous = order_id in ambiguous_order_ids or confirmation_id in ambiguous_confirmation_ids
        alternatives = sorted(
            {
                item.confirmation_position_id
                for item in candidates
                if not item.forbidden
                and item.order_position_id == order_id
                and item.confirmation_position_id != confirmation_id
            }
        )
        matches.append(
            PositionMatch(
                status=MatchStatus.AMBIGUOUS if ambiguous else MatchStatus.MATCHED,
                order_position_id=order_id,
                confirmation_position_id=confirmation_id,
                policy_id=candidate.policy_id,
                signals=candidate.signals,
                alternatives=alternatives,
                evidence_ids=candidate.evidence_ids,
            )
        )

    matched_order = set(selected)
    matched_confirmation = set(selected.values())
    for order_id in sorted(set(order_ids) - matched_order):
        alternatives = sorted(
            {
                item.confirmation_position_id
                for item in candidates
                if item.order_position_id == order_id and not item.forbidden
            }
        )
        matches.append(
            PositionMatch(
                status=MatchStatus.UNMATCHED_ORDER,
                order_position_id=order_id,
                policy_id=policy_version,
                alternatives=alternatives,
            )
        )
    for confirmation_id in sorted(set(confirmation_ids) - matched_confirmation):
        matches.append(
            PositionMatch(
                status=MatchStatus.UNMATCHED_CONFIRMATION,
                confirmation_position_id=confirmation_id,
                policy_id=policy_version,
            )
        )
    return matches
