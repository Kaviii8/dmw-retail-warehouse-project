# Step 5 — Data Mining Results & Findings

## Task 1: Predict Shipment Status (Random Forest classifier, 3 classes)
- **Accuracy: 67.8%**
- Model is strong at spotting "Shipped Early" (recall 91%) and reasonable on "Late" (64%), but weak on "On Time" (recall 25%) — the model tends to confuse "On Time" with "Early," which makes sense since both classes are close together (a shipment 1 day under schedule vs exactly on schedule can look similar in the features).
- See `figs/task1_confusion_matrix.png`.

## Task 2: Sales Forecast (Random Forest regressor)
- **RMSE: 464.02, R² = 0.275** using legitimate features (quantity, discount, category, region, seasonality, customer history).
- ⚠️ **Important finding:** the warehouse's pre-existing `SalesForecast` column correlates almost perfectly (r ≈ 1.0) with the actual `Sales` value — it's very likely **derived directly from Sales** in the source data, not an independent forecast. Comparing our model's RMSE against it is misleading (that "baseline" isn't a real forecast, it's leakage). We report it in the script for transparency but our R²=0.275 model, trained only on pre-order-fulfillment features, is the honest, non-leaky sales forecast.
- Sales are inherently noisy/heavy-tailed (a few very large orders), which caps achievable R² with these features — worth mentioning as a limitation.
- See `figs/task2_sales_forecast.png`.

## Task 3: Predict Order Profitability (Random Forest classifier, binary)
- **Accuracy: 93.3%**, balanced across both classes (f1 = 0.84 for unprofitable, 0.96 for profitable).
- Top predictive features: Discount, Sales, and Sub_Category dominate — high discount is the clearest driver of unprofitable orders.
- See `figs/task3_feature_importance.png`.

## Task 4: Cluster Orders by Buying Behavior (K-Means)
- Best k = 3 (silhouette = 0.203 — modest but interpretable separation).
- Cluster profiles (from script output):
  - **Cluster 0:** average sales, healthy profit, ships slightly early — "reliable/profitable" orders.
  - **Cluster 1:** average sales, **negative profit** on average — the "problem orders" segment (likely high-discount).
  - **Cluster 2:** average sales, healthy profit, ships slightly late — "profitable but slower" orders.
- See `figs/task4_clusters.png`.

## Task 5: Shipment Performance Across Geographies
- Shipment status proportions are remarkably consistent across all 4 regions (~48-50% early, ~25-27% late, ~24-26% on-time) — region alone isn't a strong driver of shipping performance, which suggests delays are more tied to `ShipMode`/carrier or product logistics than geography.
- See `figs/task5_shipstatus_by_region.png`.

## Task 6: Delivery Delay / Profit Trends by Lat/Long
- Geo-scatter of ship delay shows no strong regional clustering of delays (mixed red/blue across the map) — consistent with Task 5's finding.
- Profit geo-scatter shows profitable and unprofitable orders scattered throughout the country rather than concentrated in specific states — profitability is driven more by product/discount factors (per Task 3) than geography.
- See `figs/task6_geo_delay_profit.png`.

## Overall Takeaways
1. **Discount is the single most important lever** — it drives both profitability (Task 3) and, to a lesser extent, sales volume.
2. **Shipping performance is not geography-driven** — focus improvement efforts on `ShipMode`/carrier operations rather than regional logistics.
3. **Watch for leakage** — the source dataset's `SalesForecast` column should not be used as a feature or trusted baseline; it appears derived from the true `Sales` value.
4. Clustering reveals a distinct "unprofitable orders" segment worth targeted business action (e.g., discount caps for that segment).
