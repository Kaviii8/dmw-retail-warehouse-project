# Step 1 — Data Understanding & Data Quality Report
## Dataset: sales-data.csv (Retail Orders)

## 1. Overview
- **Rows:** 9,994 order line-items
- **Columns:** 28
- **Grain:** one row = one product line within an order (an `OrderID` can span multiple rows, one per product ordered together). 5,009 unique orders, 1,840 unique products, 793 unique customers.
- **Date range:** 2011-01-04 to 2014-12-31 (4 years of sales history)
- **Geography:** United States only (City, State, Country, PostalCode, Region, latitude/longitude all present)

## 2. Column Inventory & Business Meaning

| Column | Type | Meaning |
|---|---|---|
| OrderDate, ShipDate | date | when order was placed / shipped |
| Category, Sub_Category, ProductName | text | product hierarchy |
| CustomerName, Segment | text | customer identity & type (Consumer/Corporate/Home Office) |
| City, State, Country, PostalCode, Region, latitude, longitude | text/num | ship-to location |
| Discount, Sales, Profit, Quantity | numeric | transaction financials |
| ShipMode | text | shipping service level (Standard/First/Second/Same Day) |
| DaystoShipActual, DaystoShipScheduled | numeric | actual vs. promised delivery days |
| ShipStatus | text | derived label: Shipped Early / On Time / Late |
| SalesForecast | numeric | a forecast value already present in source (likely a naive baseline — worth comparing our model against it) |
| ProfitRatio | numeric | profit as % of sales (see quality issue below) |
| SalesperCustomer | numeric | pre-aggregated sales per customer |
| OrderProfitable | numeric | **100% NULL** — this is a target we must derive, not a given feature |
| SalesaboveTarget | numeric | **100% NULL** — also a target to derive |

## 3. Data Quality Findings

| Issue | Detail | Action needed |
|---|---|---|
| Fully-null columns | `OrderProfitable`, `SalesaboveTarget` are 100% NaN | Treat as **labels to engineer**, not features to clean |
| Duplicate row | 1 exact duplicate row found | Drop in cleaning step |
| Zero-sales row | 1 row with Sales ≤ 0 | Investigate — likely a data entry artifact; drop or correct |
| Negative profit | 1,865 rows (~19%) have negative Profit | **Legitimate business signal**, not an error — some orders genuinely lose money. Keep, don't clip. |
| ProfitRatio inconsistency | 2,893 rows (~29%) disagree with a recomputed `Profit/Sales*100` by more than 1 point; range is implausible (-275 to 50, should be roughly -∞ to 100 but skewed) | Recompute ProfitRatio from raw Profit/Sales rather than trusting the source column |
| No missing values | All other columns are fully populated | No imputation needed elsewhere |
| Discount range | 0–1 (already a proportion, not %) | No fix needed, just document |

## 4. Implications for later steps
- Because grain is order-line, the **fact table should be at order-line grain**, with an `OrderID` foreign-key style attribute allowing order-level rollups.
- `OrderProfitable` and `SalesaboveTarget` should be engineered in Step 2 (e.g., `OrderProfitable = Profit > 0`, `SalesaboveTarget = Sales > <threshold, e.g. category median or SalesForecast>`).
- `ShipStatus` is already a clean 3-class label — ideal target for the "Predict Shipment Status" classification task in Step 5.
