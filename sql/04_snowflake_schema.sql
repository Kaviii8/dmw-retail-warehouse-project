-- =====================================================================
-- Snowflake Data Warehouse Implementation
-- Star schema for retail sales dataset
-- =====================================================================

CREATE DATABASE IF NOT EXISTS RETAIL_DW;
USE DATABASE RETAIL_DW;

CREATE SCHEMA IF NOT EXISTS SALES;
USE SCHEMA SALES;

-- A small warehouse is plenty for this dataset size
CREATE WAREHOUSE IF NOT EXISTS RETAIL_WH
  WITH WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE;

USE WAREHOUSE RETAIL_WH;

-- ---------------------------------------------------------------------
-- Dimension tables
-- ---------------------------------------------------------------------
CREATE OR REPLACE TABLE DIM_DATE (
    date_key        INT PRIMARY KEY,
    full_date       DATE,
    year            INT,
    quarter         INT,
    month           INT,
    day_of_week     INT,
    is_weekend      BOOLEAN
);

CREATE OR REPLACE TABLE DIM_CUSTOMER (
    customer_key            INT AUTOINCREMENT PRIMARY KEY,
    customer_name            STRING,
    segment                   STRING,
    customer_total_sales      NUMBER(12,2),
    customer_total_orders     INT,
    customer_avg_discount     FLOAT
);

CREATE OR REPLACE TABLE DIM_PRODUCT (
    product_key      INT AUTOINCREMENT PRIMARY KEY,
    product_name     STRING,
    category         STRING,
    sub_category     STRING
);

CREATE OR REPLACE TABLE DIM_LOCATION (
    location_key   INT AUTOINCREMENT PRIMARY KEY,
    city           STRING,
    state          STRING,
    country        STRING,
    region         STRING,
    postal_code    STRING,
    latitude       FLOAT,
    longitude      FLOAT
);

CREATE OR REPLACE TABLE DIM_SHIPPING (
    shipmode_key   INT AUTOINCREMENT PRIMARY KEY,
    ship_mode      STRING
);

-- ---------------------------------------------------------------------
-- Fact table
-- ---------------------------------------------------------------------
CREATE OR REPLACE TABLE FACT_SALES_ORDER_LINE (
    order_line_sk           INT AUTOINCREMENT PRIMARY KEY,
    order_id                STRING,
    date_key                INT REFERENCES DIM_DATE(date_key),
    ship_date_key           INT REFERENCES DIM_DATE(date_key),
    customer_key            INT REFERENCES DIM_CUSTOMER(customer_key),
    product_key             INT REFERENCES DIM_PRODUCT(product_key),
    location_key            INT REFERENCES DIM_LOCATION(location_key),
    shipmode_key             INT REFERENCES DIM_SHIPPING(shipmode_key),
    sales                    NUMBER(12,2),
    profit                   NUMBER(12,2),
    quantity                 INT,
    discount                 FLOAT,
    profit_ratio             FLOAT,
    unit_price               NUMBER(12,2),
    profit_per_unit          NUMBER(12,2),
    days_to_ship_actual      INT,
    days_to_ship_scheduled   INT,
    ship_delay_days          INT,
    ship_status              STRING,
    order_profitable         BOOLEAN,
    sales_above_target       BOOLEAN
);

-- ---------------------------------------------------------------------
-- Staging table: load the flat cleaned CSV here first, then transform
-- into the star schema below with INSERT ... SELECT statements.
-- ---------------------------------------------------------------------
CREATE OR REPLACE TABLE STG_CLEANED_SALES (
    OrderDate               DATE,
    Category                STRING,
    City                    STRING,
    Country                 STRING,
    CustomerName            STRING,
    Discount                FLOAT,
    OrderID                 STRING,
    PostalCode              STRING,
    ProductName             STRING,
    Profit                  NUMBER(12,2),
    Quantity                INT,
    Region                  STRING,
    Sales                   NUMBER(12,2),
    Segment                 STRING,
    ShipDate                DATE,
    ShipMode                STRING,
    State                   STRING,
    Sub_Category            STRING,
    DaystoShipActual        INT,
    SalesForecast           NUMBER(12,2),
    ShipStatus              STRING,
    DaystoShipScheduled     INT,
    SalesperCustomer        NUMBER(12,2),
    ProfitRatio             FLOAT,
    latitude                FLOAT,
    longitude               FLOAT,
    OrderYear               INT,
    OrderMonth              INT,
    OrderQuarter            INT,
    OrderDayOfWeek          INT,
    ShipDelayDays           INT,
    UnitPrice               NUMBER(12,2),
    ProfitPerUnit           NUMBER(12,2),
    OrderProfitable         BOOLEAN,
    SalesAboveTarget        BOOLEAN,
    CustomerTotalSales      NUMBER(12,2),
    CustomerTotalOrders     INT,
    CustomerAvgDiscount     FLOAT
);

-- ---------------------------------------------------------------------
-- File format + stage for loading the cleaned CSV
-- ---------------------------------------------------------------------
CREATE OR REPLACE FILE FORMAT CSV_STANDARD_FORMAT
    TYPE = 'CSV'
    FIELD_OPTIONALLY_ENCLOSED_BY = '"'
    SKIP_HEADER = 1
    NULL_IF = ('null', 'NULL', '');

CREATE OR REPLACE STAGE RETAIL_STAGE
    FILE_FORMAT = CSV_STANDARD_FORMAT;
