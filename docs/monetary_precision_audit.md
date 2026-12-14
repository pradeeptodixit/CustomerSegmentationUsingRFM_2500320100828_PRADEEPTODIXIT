# CUSTOMER360 — Monetary Precision Audit

Audit date: 2026-12-12
Database: data/processed/customer360.db
Audit type: Read-only

## Results

| Source table | Column | Rows checked | Invalid | Excess precision | Result |
|---|---|---:|---:|---:|---|
| stg_order_items | price | 112650 | 0 | 0 | PASS |
| stg_order_items | freight_value | 112650 | 0 | 0 | PASS |
| stg_order_payments | payment_value | 103886 | 0 | 0 | PASS |

## Conclusion

All examined monetary values are valid decimal numbers
with no more than two decimal places.

The curated layer may represent these values as integer
minor currency units (cents), using Python Decimal
arithmetic for conversion.

No source values or database records were modified.

## Conversion rule

For each monetary value:

1. Parse the original text using Decimal.
2. Validate that the value has no more than two decimal places.
3. Multiply by 100 using Decimal arithmetic.
4. Convert to an integer only after validation.

Binary floating-point arithmetic must not be used
for monetary conversion.
