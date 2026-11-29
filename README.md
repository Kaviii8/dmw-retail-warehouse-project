# Retail Sales Data Warehouse & Mining Project

Data Mining and Data Warehousing Project

## Overview
Design and implementation of a star-schema data warehouse (Snowflake) for a retail
sales dataset, including ETL/cleaning, schema design, warehouse implementation,
and downstream data mining (classification, regression, clustering, geo-visualization).

## Project Structure
- `reports/` — data understanding, quality report, schema justification, findings write-up
- `diagrams/` — ER diagram (Mermaid format)
- `sql/` — Snowflake DDL (schema creation) and ETL load scripts
- `notebooks/` — Python scripts for cleaning/feature engineering and data mining
- `data/` — cleaned dataset used to load the warehouse
- `figs/` — output charts from the data mining tasks

## Pipeline
1. **Data Understanding & Quality** - see `reports/01_data_understanding_and_quality_report.md`
2. **Cleaning & Feature Engineering** - `notebooks/02_cleaning_feature_engineering.py` → produces `data/cleaned_sales_data.csv`
3. **Schema Design** - star schema, justified in `reports/03_schema_design.md`, diagrammed in `diagrams/03_er_diagram.mermaid`
4. **Warehouse Implementation (Snowflake)** - `sql/04_snowflake_schema.sql` (DDL) then `sql/04_load_data_FIXED.sql` (staging → dimensions → fact load)
5. **Data Mining** - `notebooks/05_data_mining.py` covering:
   - Shipment status classification (Random Forest)
   - Sales forecast regression (Random Forest)
   - Order profitability classification (Random Forest)
   - Buying-behavior clustering (K-Means)
   - Geographic visualization of shipment performance and profit trends

Results and evaluation metrics are summarized in `reports/06_findings_and_evaluation.md`.

## Tech Stack
- **Warehouse:** Snowflake (star schema)
- **ETL/Analysis:** Python (pandas, scikit-learn, matplotlib)
- **SQL:** Snowflake DDL/DML

## Setup to Reproduce
1. Create a Snowflake account (free trial works)
2. Run `sql/04_snowflake_schema.sql` in a Snowsight worksheet
3. Upload `data/cleaned_sales_data.csv` to the `RETAIL_STAGE` stage
4. Run `sql/04_load_data_FIXED.sql` to populate all tables
5. Run `notebooks/05_data_mining.py` (locally, or point it at Snowflake via `snowflake-connector-python`)
