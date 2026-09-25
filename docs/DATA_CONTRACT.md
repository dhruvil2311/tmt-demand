# Data Contract

The source table represents one daily observation for one `(date, sku, region)` business key.

| Column | Type | Rule | Meaning |
|---|---|---|---|
| date | date | valid date | Observation day |
| sku | string | non-empty | TMT product/diameter |
| region | string | non-empty | Selling region |
| price_per_ton | float | >= 0 | Current sell price |
| competitor_price_per_ton | float | >= 0 | Market reference price |
| inventory_tons | float | >= 0 | Available stock |
| promotion | int | 0/1 | Active promotion flag |
| holiday | int | 0/1 | Holiday flag |
| rainfall_mm | float | >= 0 | Rainfall proxy |
| temperature_c | float | numeric | Temperature |
| orders_count | int | >= 0 | Order count |
| demand_tons | float | >= 0 | Target demand |

## Validation behavior

The pipeline fails when:

- a required column is missing;
- missingness exceeds the configured threshold;
- a `(date, sku, region)` duplicate exists;
- a numeric minimum/maximum is violated;
- configured distribution bounds (mean / p99) are violated;
- dates are too far in the future.

The data contract is code in `src/tmt_mlops/pipeline/validate.py`, so it can later be replaced with Great Expectations, Pandera, Deequ or another validation system without changing orchestration.
