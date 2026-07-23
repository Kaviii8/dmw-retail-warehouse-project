"""
Step 5: Data Mining Tasks using data "from the warehouse"


    import snowflake.connector
    conn = snowflake.connector.connect(user=..., password=..., account=...,
                                        warehouse='RETAIL_WH', database='RETAIL_DW', schema='SALES')
    df = pd.read_sql('''
        SELECT f.*, c.segment, p.category, p.sub_category,
               l.region, l.state, l.latitude, l.longitude, sh.ship_mode
        FROM FACT_SALES_ORDER_LINE f
        JOIN DIM_CUSTOMER c ON f.customer_key = c.customer_key
        JOIN DIM_PRODUCT p ON f.product_key = p.product_key
        JOIN DIM_LOCATION l ON f.location_key = l.location_key
        JOIN DIM_SHIPPING sh ON f.shipmode_key = sh.shipmode_key
    ''', conn)

For this notebook we read the equivalent flat cleaned file directly
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    mean_squared_error, r2_score, silhouette_score
)

OUT_DIR = "figs"
import os
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv("cleaned_sales_data.csv", parse_dates=["OrderDate", "ShipDate"])
print(f"Loaded warehouse extract: {df.shape}")

# =====================================================================
# TASK 1: Predict Shipment Status (multi-class classification)
# =====================================================================
print("\n" + "="*70)
print("TASK 1: Predict Shipment Status")
print("="*70)

features_1 = ["DaystoShipScheduled", "Quantity", "Sales", "Discount",
              "OrderMonth", "OrderDayOfWeek", "Region", "ShipMode", "Category"]
target_1 = "ShipStatus"

X1 = pd.get_dummies(df[features_1], columns=["Region", "ShipMode", "Category"], drop_first=True)
le1 = LabelEncoder()
y1 = le1.fit_transform(df[target_1])

X1_train, X1_test, y1_train, y1_test = train_test_split(X1, y1, test_size=0.2, random_state=42, stratify=y1)

clf1 = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)
clf1.fit(X1_train, y1_train)
pred1 = clf1.predict(X1_test)

acc1 = accuracy_score(y1_test, pred1)
print(f"Accuracy: {acc1:.3f}")
print(classification_report(y1_test, pred1, target_names=le1.classes_))

cm1 = confusion_matrix(y1_test, pred1)
fig, ax = plt.subplots(figsize=(5,4))
im = ax.imshow(cm1, cmap="Blues")
ax.set_xticks(range(len(le1.classes_))); ax.set_xticklabels(le1.classes_, rotation=45, ha="right")
ax.set_yticks(range(len(le1.classes_))); ax.set_yticklabels(le1.classes_)
ax.set_xlabel("Predicted"); ax.set_ylabel("Actual"); ax.set_title("Shipment Status - Confusion Matrix")
for i in range(len(le1.classes_)):
    for j in range(len(le1.classes_)):
        ax.text(j, i, cm1[i,j], ha="center", va="center")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/task1_confusion_matrix.png", dpi=120)
plt.close()

# =====================================================================
# TASK 2: Sales Forecast (regression)
# =====================================================================
print("\n" + "="*70)
print("TASK 2: Sales Forecast")
print("="*70)

features_2 = ["Quantity", "Discount", "OrderMonth", "OrderQuarter",
              "CustomerTotalOrders", "Category", "Sub_Category", "Region", "Segment"]
target_2 = "Sales"

X2 = pd.get_dummies(df[features_2], columns=["Category", "Sub_Category", "Region", "Segment"], drop_first=True)
y2 = df[target_2]

X2_train, X2_test, y2_train, y2_test = train_test_split(X2, y2, test_size=0.2, random_state=42)

reg2 = RandomForestRegressor(n_estimators=300, max_depth=12, random_state=42)
reg2.fit(X2_train, y2_train)
pred2 = reg2.predict(X2_test)

rmse2 = np.sqrt(mean_squared_error(y2_test, pred2))
r2_2 = r2_score(y2_test, pred2)
print(f"RMSE: {rmse2:.2f}  |  R^2: {r2_2:.3f}")

# Compare against the warehouse's own naive SalesForecast column
naive_rmse = np.sqrt(mean_squared_error(df.loc[X2_test.index, "Sales"], df.loc[X2_test.index, "SalesForecast"]))
print(f"Baseline (existing SalesForecast column) RMSE: {naive_rmse:.2f}")

fig, ax = plt.subplots(figsize=(5,5))
ax.scatter(y2_test, pred2, alpha=0.3, s=10)
lims = [0, max(y2_test.max(), pred2.max())]
ax.plot(lims, lims, "r--", linewidth=1)
ax.set_xlabel("Actual Sales"); ax.set_ylabel("Predicted Sales"); ax.set_title("Sales Forecast: Actual vs Predicted")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/task2_sales_forecast.png", dpi=120)
plt.close()

# =====================================================================
# TASK 3: Predict Order Profitability (binary classification)
# =====================================================================
print("\n" + "="*70)
print("TASK 3: Predict Order Profitability")
print("="*70)

features_3 = ["Sales", "Quantity", "Discount", "ShipDelayDays",
              "Category", "Sub_Category", "Segment", "Region"]
target_3 = "OrderProfitable"

X3 = pd.get_dummies(df[features_3], columns=["Category", "Sub_Category", "Segment", "Region"], drop_first=True)
y3 = df[target_3]

X3_train, X3_test, y3_train, y3_test = train_test_split(X3, y3, test_size=0.2, random_state=42, stratify=y3)

clf3 = RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42, class_weight="balanced")
clf3.fit(X3_train, y3_train)
pred3 = clf3.predict(X3_test)

acc3 = accuracy_score(y3_test, pred3)
print(f"Accuracy: {acc3:.3f}")
print(classification_report(y3_test, pred3))

importances = pd.Series(clf3.feature_importances_, index=X3.columns).sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(6,4))
importances[::-1].plot(kind="barh", ax=ax)
ax.set_title("Top 10 Feature Importances - Order Profitability")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/task3_feature_importance.png", dpi=120)
plt.close()

# =====================================================================
# TASK 4: Cluster Orders by Buying Behavior
# =====================================================================
print("\n" + "="*70)
print("TASK 4: Cluster Orders by Buying Behavior")
print("="*70)

cluster_features = ["Sales", "Profit", "Quantity", "Discount",
                     "DaystoShipActual", "ShipDelayDays", "CustomerTotalOrders"]
X4 = df[cluster_features].copy()
scaler = StandardScaler()
X4_scaled = scaler.fit_transform(X4)

# choose k via silhouette score across a small range
best_k, best_score = 2, -1
for k in range(2, 7):
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X4_scaled)
    score = silhouette_score(X4_scaled, labels, sample_size=3000, random_state=42)
    print(f"k={k}: silhouette={score:.3f}")
    if score > best_score:
        best_k, best_score = k, score

print(f"Chosen k={best_k} (silhouette={best_score:.3f})")
kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
df["BuyingCluster"] = kmeans.fit_predict(X4_scaled)

cluster_profile = df.groupby("BuyingCluster")[cluster_features].mean().round(2)
print("\nCluster profiles (mean values):")
print(cluster_profile)

fig, ax = plt.subplots(figsize=(6,5))
scatter = ax.scatter(df["Sales"], df["Profit"], c=df["BuyingCluster"], cmap="viridis", alpha=0.4, s=10)
ax.set_xlabel("Sales"); ax.set_ylabel("Profit"); ax.set_title(f"Order Clusters by Buying Behavior (k={best_k})")
legend1 = ax.legend(*scatter.legend_elements(), title="Cluster")
ax.add_artist(legend1)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/task4_clusters.png", dpi=120)
plt.close()

# =====================================================================
# TASK 5: Visualize Shipment Performance Across Geographies
# =====================================================================
print("\n" + "="*70)
print("TASK 5: Shipment Performance Across Geographies")
print("="*70)

geo_ship = df.groupby("Region")["ShipStatus"].value_counts(normalize=True).unstack().round(3)
print(geo_ship)

fig, ax = plt.subplots(figsize=(7,5))
geo_ship.plot(kind="bar", stacked=True, ax=ax, colormap="Set2")
ax.set_ylabel("Proportion of orders"); ax.set_title("Shipment Status by Region")
ax.legend(title="Ship Status", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/task5_shipstatus_by_region.png", dpi=120)
plt.close()

# =====================================================================
# TASK 6: Delivery Delays / Profit Trends by Latitude/Longitude
# =====================================================================
print("\n" + "="*70)
print("TASK 6: Delivery Delays / Profit by Lat/Long")
print("="*70)

fig, axes = plt.subplots(1, 2, figsize=(12,5))
sc0 = axes[0].scatter(df["longitude"], df["latitude"], c=df["ShipDelayDays"], cmap="coolwarm", s=8, alpha=0.6)
axes[0].set_title("Ship Delay (days) by Location"); axes[0].set_xlabel("Longitude"); axes[0].set_ylabel("Latitude")
plt.colorbar(sc0, ax=axes[0])

sc1 = axes[1].scatter(df["longitude"], df["latitude"], c=df["Profit"], cmap="RdYlGn", s=8, alpha=0.6, vmin=-200, vmax=200)
axes[1].set_title("Profit by Location"); axes[1].set_xlabel("Longitude"); axes[1].set_ylabel("Latitude")
plt.colorbar(sc1, ax=axes[1])

plt.tight_layout()
plt.savefig(f"{OUT_DIR}/task6_geo_delay_profit.png", dpi=120)
plt.close()

print("\nAll tasks complete. Figures saved to ./figs/")

# =====================================================================
# Summary of metrics for the report
# =====================================================================
summary = f"""
DATA MINING RESULTS SUMMARY
============================
Task 1 - Shipment Status Classification: Accuracy = {acc1:.3f}
Task 2 - Sales Forecast Regression:       RMSE = {rmse2:.2f}, R^2 = {r2_2:.3f} (vs baseline RMSE {naive_rmse:.2f})
Task 3 - Order Profitability Classification: Accuracy = {acc3:.3f}
Task 4 - Buying Behavior Clustering:      k = {best_k}, silhouette = {best_score:.3f}
"""
print(summary)
with open("metrics_summary.txt", "w") as f:
    f.write(summary)
