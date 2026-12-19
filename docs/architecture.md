# Architecture

The demonstration accepts canonical synthetic rows, including source IDs, invented SKU identities and decimal prices. The adapter verifies presence and uniqueness of IDs and finite decimal strings.

```mermaid
flowchart TD
    A[Order rows] --> C[Exact synthetic identity]
    B[Confirmation rows] --> C
    C --> D[Original maximum matching]
    D --> E{Unique assignment?}
    E -->|Yes| F[Original Decimal price comparison]
    E -->|No| G[Review or unmatched]
    F --> H[Status, deviation, direction and both evidence IDs]
    G --> H
```

Only uniquely matched positions are compared by the demo. Price is not an identity signal. Equal-size alternative assignments remain ambiguous and the adapter suppresses price comparison for them. The original resolver exposes a tentative selected edge for ambiguous cases; its status, along with alternatives, governs the output. The demonstration uses synthetic source-row references rather than PDF coordinates. OCR, business-specific matching profiles, persistence, network calls and payments are outside the excerpt.
