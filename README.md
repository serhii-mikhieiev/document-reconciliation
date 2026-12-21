# Belegabgleich

[![CI](https://github.com/serhii-mikhieiev/document-reconciliation/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/serhii-mikhieiev/document-reconciliation/actions/workflows/ci.yml)

`document-reconciliation` · Python · [Deutsch](./README.de.md)

**When is a different price still acceptable?** Belegabgleich checks the size of a price difference and records whether the confirmed price went up or down.

## Full application and public extract

The full application combines PDF upload/batch processing, REST/webhook intake, locally tested IMAP/SMTP processing, OCR for scanned PDFs, and human review with source evidence and correction versions. The public Python extract contains the bounded comparison core; the full web application and enterprise integration are outside this module.

## A price within tolerance

Synthetic test case for two line items that have already been matched.

![For a €100 purchase order, the confirmed price of €98 falls between €97.50 and €102.50.](./assets/en.png)

| Field | Value |
| --- | --- |
| Purchase order | €100.00 |
| Order confirmation | €98.00 |
| Allowed deviation | 2.5% |
| Actual deviation | 2.0% |

**Expected status · `OK`**  
**Price direction · `LOWER`**

The price is within tolerance. The €2.00 difference remains visible to the reviewer.

## Quick start

Python 3.12.16. The hash-locked wheels target Windows x64 and Linux x86-64. Internet access is needed for a fresh dependency installation.

```sh
python -m venv .venv
.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements.lock
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m demo
```

On Windows use `.venv\Scripts\python.exe`. Expected output: `100 → 98 · LOWER · 2.00% · OK`, followed by both evidence IDs. See the [regression tests](./tests/test_reconciliation.py).

## From documents to a decision

1. **Match line items.** Price alone does not identify a line item. Ambiguous matches require review.
2. **Compare decimal values.** The order price is the reference value. The comparison keeps magnitude and direction separate.
3. **Preserve evidence.** Reviewers can trace the result back to both source lines.

## Edge cases

[Public Python module · 11/11 tests · commit 190466a](https://github.com/serhii-mikhieiev/document-reconciliation/actions/runs/50499839263)

- An order price of zero and a confirmed price of one must produce a difference without dividing by zero.
- If several assignments are equally good, row order must not turn an ambiguous match into a unique one.

## Scope

This example covers matching and price comparison using synthetic data. An accepted difference does not trigger a payment.

## Technical details

[Architecture](./docs/architecture.md) · [Provenance](./docs/provenance.md) · [Security](./SECURITY.md). License and permission to redistribute are subject to owner approval.

## Portfolio

[Project overview](https://serhii-mikhieiev.github.io/?lang=en&project=belegabgleich) · [GitHub profile](https://github.com/serhii-mikhieiev) · [CV](https://serhii-mikhieiev.github.io/lebenslauf.html?lang=en) · [Portfolio PDF (DE)](https://serhii-mikhieiev.github.io/docs/portfolio-de.pdf)
