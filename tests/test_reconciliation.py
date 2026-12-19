from decimal import Decimal
import unittest

from src.document_reconciliation.comparison import compare_price
from src.document_reconciliation.enums import MatchStatus, PriceDirection, ResultStatus
from src.document_reconciliation.matching import resolve_candidates
from src.document_reconciliation.models import CanonicalValue, MatchCandidate
from src.document_reconciliation.reconcile import reconcile


def candidate(order_id, confirmation_id, forbidden=False):
    return MatchCandidate(order_position_id=order_id, confirmation_position_id=confirmation_id,
                          policy_id="test", identity_tier=1, forbidden=forbidden)


def price(value):
    return CanonicalValue(value=Decimal(value))


class MatchingTests(unittest.TestCase):
    def test_global_assignment_avoids_greedy_trap(self):
        edges = [candidate("o1", "c1"), candidate("o1", "c2"), candidate("o2", "c1")]
        matches = resolve_candidates(["o1", "o2"], ["c1", "c2"], edges)
        self.assertEqual({(m.order_position_id, m.confirmation_position_id) for m in matches},
                         {("o1", "c2"), ("o2", "c1")})
        self.assertTrue(all(m.status == MatchStatus.MATCHED for m in matches))

    def test_multiple_optimal_assignments_are_ambiguous(self):
        edges = [candidate(o, c) for o in ("o1", "o2") for c in ("c1", "c2")]
        result = resolve_candidates(["o1", "o2"], ["c1", "c2"], edges)
        self.assertTrue(all(m.status == MatchStatus.AMBIGUOUS for m in result))

    def test_forbidden_pair_is_never_forced(self):
        result = resolve_candidates(["o1"], ["c1"], [candidate("o1", "c1", True)])
        self.assertEqual({m.status for m in result},
                         {MatchStatus.UNMATCHED_ORDER, MatchStatus.UNMATCHED_CONFIRMATION})


class PriceTests(unittest.TestCase):
    def test_inside_tolerance(self):
        result = compare_price("price", price("100"), price("98"), Decimal("2.5"))
        self.assertEqual((result.status, result.direction, result.deviation_percent),
                         (ResultStatus.OK, PriceDirection.LOWER, Decimal("2.0000")))

    def test_tolerance_boundary(self):
        for confirmed in ("97.5", "102.5"):
            with self.subTest(confirmed=confirmed):
                self.assertEqual(compare_price("price", price("100"), price(confirmed), Decimal("2.5")).status, ResultStatus.OK)
        self.assertEqual(compare_price("price", price("102.5001"), price("100"), Decimal("2")).status, ResultStatus.DIFFERENCE)
        self.assertEqual(compare_price("price", price("100"), price("97.49"), Decimal("2.5")).status, ResultStatus.DIFFERENCE)

    def test_integer_tolerance_message_preserves_trailing_zeroes(self):
        result = compare_price("price", price("100"), price("250"), Decimal("100"))
        self.assertEqual(result.status, ResultStatus.DIFFERENCE)
        self.assertIn("100 %", result.message)

    def test_zero_reference(self):
        result = compare_price("price", price("0"), price("1"), Decimal("100"))
        self.assertEqual(result.status, ResultStatus.DIFFERENCE)
        self.assertIsNone(result.deviation_percent)

    def test_missing_value_requires_review(self):
        result = compare_price("price", price("100"), None, Decimal("2.5"))
        self.assertEqual(result.status, ResultStatus.MANUAL_REVIEW)


class AdapterTests(unittest.TestCase):
    def test_source_evidence_and_price_not_identity(self):
        result = reconcile([{"id":"order:1","sku":"X","price":"100"}],
                           [{"id":"confirmation:1","sku":"X","price":"98"}], "2.5")
        self.assertEqual(result[0]["price"].order_evidence_ids, ["order:1:price"])
        self.assertEqual(result[0]["price"].confirmation_evidence_ids, ["confirmation:1:price"])
        self.assertEqual(result[0]["price"].status, ResultStatus.OK)

    def test_ambiguous_matches_have_no_price_result(self):
        orders = [{"id":f"order:{i}","sku":"X","price":"100"} for i in range(2)]
        confirmations = [{"id":f"confirmation:{i}","sku":"X","price":"98"} for i in range(2)]
        results = reconcile(orders, confirmations, "2.5")
        self.assertTrue(all(r["match"].status == MatchStatus.AMBIGUOUS and r["price"] is None for r in results))

    def test_invalid_decimal_and_duplicate_identity_rejected(self):
        row = {"id":"order:1","sku":"X","price":"NaN"}
        with self.assertRaises(ValueError):
            reconcile([row], [], "2.5")
        row["price"] = "100"
        with self.assertRaises(ValueError):
            reconcile([row,row], [], "2.5")
        with self.assertRaises(ValueError):
            reconcile([row], [], "101")
