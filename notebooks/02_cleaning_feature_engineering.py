"""
Data Cleaning, Preprocessing, and Feature Engineering

Input : sales-data-samples.csv (raw)
Output: cleaned_sales_data.csv (ready for warehouse load / data mining)
"""

import pandas as pd
import numpy as np

RAW_PATH = "sales-data-samples.csv"
OUT_PATH = "cleaned_sales_data.csv"

# ---------------------------------------------------------------------------
# 1. Load
# ---------------------------------------------------------------------------
df = pd.read_csv(RAW_PATH)
print(f"Loaded raw data: {df.shape}")

# ---------------------------------------------------------------------------
# 2. Basic cleaning
# ---------------------------------------------------------------------------
# 2a. Drop exact duplicate rows
before = len(df)
df = df.drop_duplicates()
print(f"Dropped {before - len(df)} duplicate row(s)")

# 2b. Drop rows with non-positive Sales
before = len(df)
df = df[df["Sales"] > 0]
print(f"Dropped {before - len(df)} row(s) with Sales <= 0")

# 2c. Parse dates
df["OrderDate"] = pd.to_datetime(df["OrderDate"])
df["ShipDate"] = pd.to_datetime(df["ShipDate"])

# 2d. Drop the fully-null placeholder columns 
df = df.drop(columns=["OrderProfitable", "SalesaboveTarget"])

# ---------------------------------------------------------------------------
# 3. Fix / recompute existing derived columns
# ---------------------------------------------------------------------------
# Recompute ProfitRatio cleanly from raw Profit & Sales (source column was inconsistent)
df["ProfitRatio"] = (df["Profit"] / df["Sales"] * 100).round(2)

# Recompute DaystoShipActual defensively (ShipDate - OrderDate), keep original name
df["DaystoShipActual"] = (df["ShipDate"] - df["OrderDate"]).dt.days

# ---------------------------------------------------------------------------
# 4. Feature Engineering
# ---------------------------------------------------------------------------
# 4a. Order-level date parts (useful dimension attributes + time-series features)
df["OrderYear"] = df["OrderDate"].dt.year
df["OrderMonth"] = df["OrderDate"].dt.month
df["OrderQuarter"] = df["OrderDate"].dt.quarter
df["OrderDayOfWeek"] = df["OrderDate"].dt.dayofweek  # 0=Mon

# 4b. Shipping performance features
df["ShipDelayDays"] = df["DaystoShipActual"] - df["DaystoShipScheduled"]  # + = later than promised

# 4c. Financial features
df["UnitPrice"] = (df["Sales"] / df["Quantity"]).round(2)
df["ProfitPerUnit"] = (df["Profit"] / df["Quantity"]).round(2)

# 4d. Target labels for Step 5 data mining tasks
# OrderProfitable: binary classification target
df["OrderProfitable"] = np.where(df["Profit"] > 0, 1, 0)

# SalesAboveTarget: compare each line's Sales to the median Sales for its Sub_Category
category_median = df.groupby("Sub_Category")["Sales"].transform("median")
df["SalesAboveTarget"] = np.where(df["Sales"] > category_median, 1, 0)

# 4e. Encode a numeric customer value tier (useful for clustering features)
customer_agg = df.groupby("CustomerName").agg(
    CustomerTotalSales=("Sales", "sum"),
    CustomerTotalOrders=("OrderID", "nunique"),
    CustomerAvgDiscount=("Discount", "mean"),
).reset_index()
df = df.merge(customer_agg, on="CustomerName", how="left")

# ---------------------------------------------------------------------------
# 5. Final checks
# ---------------------------------------------------------------------------
print(f"\nFinal cleaned shape: {df.shape}")
print(f"Nulls remaining:\n{df.isnull().sum()[df.isnull().sum()>0]}")
print(f"\nOrderProfitable distribution:\n{df['OrderProfitable'].value_counts(normalize=True)}")
print(f"\nShipStatus distribution:\n{df['ShipStatus'].value_counts(normalize=True)}")

df.to_csv(OUT_PATH, index=False)
print(f"\nSaved cleaned dataset -> {OUT_PATH}")
