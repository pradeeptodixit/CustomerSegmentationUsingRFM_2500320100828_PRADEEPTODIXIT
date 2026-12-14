# CUSTOMER360 — Data Transformation Specification

Version: 1.0
Date: 2026-12-12

## 1. Architecture

The project uses three data layers:

1. Source: original Olist CSV files, preserved unchanged.
2. Staging: nine SQLite tables containing source-preserving TEXT values.
3. Curated: separately created, typed and validated analytical tables.

Staging tables must never be overwritten by transformation operations.

## 2. Numeric transformation rules

### Orders and payments

| Field | Curated type | Rule |
|---|---|---|
| price | INTEGER cents | Validate decimal precision before conversion |
| freight_value | INTEGER cents | Preserve zero values |
| payment_value | INTEGER cents | Preserve zero values |
| payment_sequential | INTEGER | Positive integer |
| payment_installments | INTEGER | Preserve and flag two zero values |
| review_score | INTEGER | Validate range 1–5 |

Monetary values must be converted using decimal-safe arithmetic.
Do not use binary floating-point multiplication as the basis for financial rounding.

### Products

| Field | Curated type | Rule |
|---|---|---|
| product_name_lenght | INTEGER | Nullable |
| product_description_lenght | INTEGER | Nullable |
| product_photos_qty | INTEGER | Nullable |
| product_weight_g | INTEGER | Nullable; preserve zero |
| product_length_cm | INTEGER | Nullable |
| product_height_cm | INTEGER | Nullable |
| product_width_cm | INTEGER | Nullable |

The original source spelling `lenght` is retained in staging.
A corrected alias may be used in the curated layer.

### Geolocation

| Field | Curated type | Rule |
|---|---|---|
| latitude_median | REAL | Nullable |
| longitude_median | REAL | Nullable |
| record_count | INTEGER | Preserve |
| valid_coordinate_count | INTEGER | Preserve |
| anomaly_count | INTEGER | Preserve |
| distinct_city_count | INTEGER | Preserve |
| distinct_state_count | INTEGER | Preserve |

Do not fabricate missing coordinates or discard anomaly counts.

## 3. Date and timestamp transformation rules

All eight timestamp columns passed format validation.

Accepted source format:
YYYY-MM-DD HH:MM:SS

Curated representation:
ISO-8601-compatible timestamp text, retaining the source's
local clock value. No timezone conversion is assumed.

Missing timestamps remain SQL NULL.

### Chronological quality exceptions

| Rule | Exception count |
|---|---:|
| Approval before purchase | 0 |
| Carrier delivery before purchase | 166 |
| Customer delivery before purchase | 0 |
| Customer delivery before carrier dispatch | 23 |
| Estimated delivery before purchase | 0 |
| Shipping deadline before purchase | 0 |
| Review creation before purchase | 74 |
| Review response before review creation | 0 |

These records must be retained and flagged.
No automatic timestamp correction is permitted.

Four order-item records across three orders have shipping deadlines
later than the final order purchase timestamp in the dataset.
Their source values must be retained and investigated as anomalies.

## 4. Missing-value policy

- Missing order approval and delivery timestamps remain NULL.
- Missing product attributes remain NULL.
- Missing geolocation coordinates remain NULL.
- Missing product categories remain unresolved unless a verified
  category mapping is available.
- No mean, median or arbitrary default imputation is permitted
  without an explicit analytical justification.

## 5. Key and relationship rules

| Table | Candidate key |
|---|---|
| Customers | customer_id |
| Orders | order_id |
| Products | product_id |
| Sellers | seller_id |
| Order items | order_id + order_item_id |
| Payments | order_id + payment_sequential |
| Reviews | review_id + order_id |
| Product categories | product_category_name |
| Geolocation lookup | geolocation_zip_code_prefix |

Customer identity:
- customer_id identifies an order-level customer record.
- customer_unique_id represents the customer identity across records.
- Both fields must be retained.

Relationships must be validated before constraints are introduced
into curated tables.

## 6. Data-quality policy

The curated layer must preserve source records and expose
quality exceptions through documented flags or a separate
quality-issues table.

Known exceptions requiring attention:

- 166 carrier-before-purchase records.
- 23 customer-delivery-before-carrier records.
- 74 review-before-purchase records.
- Four unusual shipping-deadline records across three orders.
- Two zero-installment payment records.
- Nine zero-payment-value records.
- Four geolocation prefixes without valid coordinates.
- Product category gaps and unmatched category labels.

These counts are profiling findings, not automatic deletion rules.

## 7. Proposed analytical model

Dimensions:
- dim_customers
- dim_products
- dim_sellers
- dim_geolocation
- dim_date

Facts:
- fact_orders
- fact_order_items
- fact_payments
- fact_reviews

Analytical outputs:
- Customer 360 profile
- RFM customer segmentation
- Revenue intelligence
- Order and delivery performance
- Customer satisfaction
- Retention and repeat-purchase analysis

## 8. Financial metric definitions

- Item revenue: sum of order-item price.
- Freight revenue: sum of freight_value.
- Gross order value before payment reconciliation:
  item revenue plus freight value.
- Payment value: analyzed separately from order-item value.

Payment totals must not be added to item revenue because they
represent a separate transaction measure.

## 9. Implementation safeguards

1. Never modify original CSV files.
2. Never overwrite staging tables.
3. Create curated objects separately.
4. Use explicit transactions for database writes.
5. Validate row counts and key uniqueness.
6. Reconcile financial aggregates.
7. Record transformation rules and quality exceptions.
8. Run integrity checks after each database build.

## 10. Current status

- Source profiling: completed.
- Relationship investigation: completed.
- Numeric profiling: completed.
- Date-format profiling: completed.
- Chronological exception investigation: completed.
- Transformation specification: documented.
- Curated table implementation: pending.
