# Provenance

Extracted from the September 2026 Belegabgleich release:

- `matching.py`: original maximum bipartite matching and candidate-resolution functions.
- `comparison.py`: original price comparison and its required formatting, decimal and evidence helpers.
- `models.py`, `enums.py`: selected domain types and statuses required by those functions.

Imports were narrowed for standalone execution. The only internal algorithm-adjacent change is a formatting correction: an integer tolerance such as 100 must remain 100 in a diagnostic message. The original implementation removed trailing zeroes even without a decimal point. A regression test preserves the status and the corrected diagnostic. The original supplier-specific candidate-builder, real document parsing, business profile names and document contents were excluded. The new adapter constructs candidates by exact synthetic SKU, validates input and invokes the extracted logic. The original price and matching regression cases were adapted to standard-library unittest; new tests cover evidence IDs, ambiguous review and the input boundary.

AI assistance was used to extract the module, draft the synthetic adapter and tests, and perform local checks. The owner approves the publication decision. Version 0.1.0 represents the standalone excerpt.
