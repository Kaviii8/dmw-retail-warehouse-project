-- =====================================================================
-- Loading cleaned data into the star schema
-- =====================================================================
USE DATABASE RETAIL_DW;
USE SCHEMA SALES;
USE WAREHOUSE RETAIL_WH;

-- ---------------------------------------------------------------------
-- 1. Upload the cleaned CSV to the stage.
--    From SnowSQL / a terminal with snowsql installed:
--      PUT file:///path/to/cleaned_sales_data.csv @RETAIL_STAGE AUTO_COMPRESS=TRUE;
--    Or use the Snowsight UI: Data > Databases > RETAIL_DW.SALES > Stages >
--    RETAIL_STAGE > "+ Files" and upload cleaned_sales_data.csv directly.
-- ---------------------------------------------------------------------

COPY INTO STG_CLEANED_SALES
FROM @RETAIL_STAGE/cleaned_sales_data.csv.gz
FILE_FORMAT = (FORMAT_NAME = CSV_STANDARD_FORMAT)
ON_ERROR = 'CONTINUE';

-- Sanity check
SELECT COUNT(*) AS staged_rows FROM STG_CLEANED_SALES;

-- ---------------------------------------------------------------------
-- 2. Populate DIM_DATE (union of order dates & ship dates)
-- ---------------------------------------------------------------------
INSERT INTO DIM_DATE (date_key, full_date, year, quarter, month, day_of_week, is_weekend)
SELECT DISTINCT
    TO_NUMBER(TO_CHAR(d, 'YYYYMMDD'))     AS date_key,
    d                                     AS full_date,
    YEAR(d)                               AS year,
    QUARTER(d)                            AS quarter,
    MONTH(d)                              AS month,
    DAYOFWEEK(d)                          AS day_of_week,
    DAYOFWEEK(d) IN (0, 6)                AS is_weekend
FROM (
    SELECT OrderDate AS d FROM STG_CLEANED_SALES
    UNION
    SELECT ShipDate AS d FROM STG_CLEANED_SALES
);

-- ---------------------------------------------------------------------
-- 3. Populate DIM_CUSTOMER
-- ---------------------------------------------------------------------
INSERT INTO DIM_CUSTOMER (customer_name, segment, customer_total_sales, customer_total_orders, customer_avg_discount)
SELECT DISTINCT
    CustomerName, Segment, CustomerTotalSales, CustomerTotalOrders, CustomerAvgDiscount
FROM STG_CLEANED_SALES
QUALIFY ROW_NUMBER() OVER (PARTITION BY CustomerName ORDER BY OrderDate) = 1;

-- ---------------------------------------------------------------------
-- 4. Populate DIM_PRODUCT
-- ---------------------------------------------------------------------
INSERT INTO DIM_PRODUCT (product_name, category, sub_category)
SELECT DISTINCT ProductName, Category, Sub_Category
FROM STG_CLEANED_SALES;

-- ---------------------------------------------------------------------
-- 5. Populate DIM_LOCATION
-- ---------------------------------------------------------------------
INSERT INTO DIM_LOCATION (city, state, country, region, postal_code, latitude, longitude)
SELECT DISTINCT City, State, Country, Region, PostalCode, latitude, longitude
FROM STG_CLEANED_SALES;

-- ---------------------------------------------------------------------
-- 6. Populate DIM_SHIPPING
-- ---------------------------------------------------------------------
INSERT INTO DIM_SHIPPING (ship_mode)
SELECT DISTINCT ShipMode FROM STG_CLEANED_SALES;

-- ---------------------------------------------------------------------
-- 7. Populate the fact table by joining staging back to the dimensions
-- ---------------------------------------------------------------------
INSERT INTO FACT_SALES_ORDER_LINE (
    order_id, date_key, ship_date_key, customer_key, product_key,
    location_key, shipmode_key, sales, profit, quantity, discount,
    profit_ratio, unit_price, profit_per_unit, days_to_ship_actual,
    days_to_ship_scheduled, ship_delay_days, ship_status,
    order_profitable, sales_above_target
)
SELECT
    s.OrderID,
    TO_NUMBER(TO_CHAR(s.OrderDate, 'YYYYMMDD')),
    TO_NUMBER(TO_CHAR(s.ShipDate, 'YYYYMMDD')),
    c.customer_key,
    p.product_key,
    l.location_key,
    sh.shipmode_key,
    s.Sales, s.Profit, s.Quantity, s.Discount, s.ProfitRatio,
    s.UnitPrice, s.ProfitPerUnit, s.DaystoShipActual, s.DaystoShipScheduled,
    s.ShipDelayDays, s.ShipStatus, s.OrderProfitable, s.SalesAboveTarget
FROM STG_CLEANED_SALES s
JOIN DIM_CUSTOMER c  ON s.CustomerName = c.customer_name
JOIN DIM_PRODUCT p   ON s.ProductName = p.product_name AND s.Sub_Category = p.sub_category
JOIN DIM_LOCATION l  ON s.City = l.city AND s.PostalCode = l.postal_code
JOIN DIM_SHIPPING sh ON s.ShipMode = sh.ship_mode;

-- ---------------------------------------------------------------------
-- 8. Verification queries
-- ---------------------------------------------------------------------
SELECT COUNT(*) AS fact_rows FROM FACT_SALES_ORDER_LINE;
SELECT COUNT(*) AS dim_customer_rows FROM DIM_CUSTOMER;
SELECT COUNT(*) AS dim_product_rows FROM DIM_PRODUCT;

SELECT region, ROUND(SUM(sales),2) AS total_sales, ROUND(SUM(profit),2) AS total_profit
FROM FACT_SALES_ORDER_LINE f
JOIN DIM_LOCATION l ON f.location_key = l.location_key
GROUP BY region
ORDER BY total_sales DESC;
