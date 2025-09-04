-- ===============================================================
-- SNOWFLAKE PRICING ESTIMATION FRAMEWORK - SETUP SCRIPT
-- ===============================================================
-- This script sets up all required objects for the pricing estimation notebooks
-- Run this script BEFORE using any of the pricing estimation notebooks
-- ===============================================================

-- Set context
USE ROLE ACCOUNTADMIN;

-- ===============================================================
-- 1. CREATE DATABASE AND SCHEMA FOR PRICING DATA
-- ===============================================================

CREATE DATABASE IF NOT EXISTS PRICING_ESTIMATION
COMMENT = 'Database for Snowflake pricing estimation framework';

USE DATABASE PRICING_ESTIMATION;

CREATE SCHEMA IF NOT EXISTS PRICING_DATA
COMMENT = 'Schema for storing pricing tables and reference data';

CREATE SCHEMA IF NOT EXISTS PRICING_FUNCTIONS
COMMENT = 'Schema for pricing calculation functions and procedures';

USE SCHEMA PRICING_DATA;

-- ===============================================================
-- 2. CREATE NETWORK RULE FOR PDF ACCESS
-- ===============================================================

CREATE OR REPLACE NETWORK RULE pricing_pdf_access_rule
MODE = EGRESS
TYPE = HOST_PORT
VALUE_LIST = ('snowflake.com:443')
COMMENT = 'Allow access to Snowflake pricing PDF';

-- ===============================================================
-- 3. CREATE EXTERNAL ACCESS INTEGRATION
-- ===============================================================

CREATE OR REPLACE EXTERNAL ACCESS INTEGRATION pricing_pdf_integration
ALLOWED_NETWORK_RULES = (pricing_pdf_access_rule)
ENABLED = TRUE
COMMENT = 'Integration for accessing Snowflake pricing PDF';

-- ===============================================================
-- 4. CREATE PRICING DATA TABLES
-- ===============================================================

-- Table to store credit consumption rates
CREATE OR REPLACE TABLE credit_consumption_rates (
    service_category VARCHAR(100),
    service_name VARCHAR(200),
    service_description VARCHAR(500),
    credit_consumption_per_hour DECIMAL(10,6),
    credit_consumption_per_second DECIMAL(10,8),
    additional_notes VARCHAR(1000),
    last_updated TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    source_document VARCHAR(200)
);

-- Table to store storage pricing by region
CREATE OR REPLACE TABLE storage_pricing (
    cloud_provider VARCHAR(50),
    region_name VARCHAR(100),
    region_code VARCHAR(50),
    storage_cost_per_tb_month DECIMAL(10,4),
    currency VARCHAR(10) DEFAULT 'USD',
    effective_date DATE,
    last_updated TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Table to store regional multipliers
CREATE OR REPLACE TABLE regional_multipliers (
    cloud_provider VARCHAR(50),
    region_name VARCHAR(100),
    region_code VARCHAR(50),
    compute_multiplier DECIMAL(5,3) DEFAULT 1.000,
    storage_multiplier DECIMAL(5,3) DEFAULT 1.000,
    effective_date DATE,
    last_updated TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Table to store edition-specific features and multipliers
CREATE OR REPLACE TABLE edition_features (
    edition_name VARCHAR(50),
    feature_name VARCHAR(200),
    feature_description VARCHAR(500),
    additional_cost_factor DECIMAL(5,3) DEFAULT 1.000,
    is_included BOOLEAN DEFAULT TRUE,
    last_updated TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Table to store data transfer pricing
CREATE OR REPLACE TABLE data_transfer_pricing (
    source_cloud VARCHAR(50),
    source_region VARCHAR(100),
    destination_cloud VARCHAR(50),
    destination_region VARCHAR(100),
    transfer_type VARCHAR(100), -- 'replication', 'sharing', 'egress'
    cost_per_gb DECIMAL(10,6),
    currency VARCHAR(10) DEFAULT 'USD',
    effective_date DATE,
    last_updated TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Table to track PDF refresh history
CREATE OR REPLACE TABLE pdf_refresh_log (
    refresh_id NUMBER AUTOINCREMENT,
    refresh_timestamp TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    pdf_url VARCHAR(500),
    refresh_status VARCHAR(50), -- 'SUCCESS', 'FAILED', 'PARTIAL'
    records_updated NUMBER,
    error_message VARCHAR(1000),
    refresh_initiated_by VARCHAR(100)
);

-- ===============================================================
-- 5. CREATE VIEWS FOR EASY ACCESS
-- ===============================================================

-- View for current pricing (most recent effective date)
CREATE OR REPLACE VIEW current_storage_pricing AS
SELECT 
    cloud_provider,
    region_name,
    region_code,
    storage_cost_per_tb_month,
    currency,
    effective_date
FROM storage_pricing
WHERE effective_date = (
    SELECT MAX(effective_date) 
    FROM storage_pricing sp2 
    WHERE sp2.cloud_provider = storage_pricing.cloud_provider 
    AND sp2.region_code = storage_pricing.region_code
);

-- View for current regional multipliers
CREATE OR REPLACE VIEW current_regional_multipliers AS
SELECT 
    cloud_provider,
    region_name,
    region_code,
    compute_multiplier,
    storage_multiplier,
    effective_date
FROM regional_multipliers
WHERE effective_date = (
    SELECT MAX(effective_date) 
    FROM regional_multipliers rm2 
    WHERE rm2.cloud_provider = regional_multipliers.cloud_provider 
    AND rm2.region_code = regional_multipliers.region_code
);

-- ===============================================================
-- 6. INSERT INITIAL REFERENCE DATA
-- ===============================================================

-- Insert Snowflake editions
INSERT INTO edition_features (edition_name, feature_name, feature_description, additional_cost_factor, is_included) VALUES
('Standard', 'Basic Features', 'Standard Snowflake features', 1.000, TRUE),
('Enterprise', 'Multi-cluster Warehouses', 'Advanced warehouse management', 1.000, TRUE),
('Enterprise', 'Time Travel (up to 90 days)', 'Extended time travel capability', 1.000, TRUE),
('Business Critical', 'Enhanced Security', 'Advanced security features', 1.000, TRUE),
('Business Critical', 'HIPAA/PCI Compliance', 'Compliance features', 1.000, TRUE),
('VPS', 'Virtual Private Snowflake', 'Dedicated virtual deployment', 1.000, TRUE);

-- Insert initial Virtual Warehouse credit consumption rates
INSERT INTO credit_consumption_rates (service_category, service_name, service_description, credit_consumption_per_hour, credit_consumption_per_second) VALUES
('Compute', 'Virtual Warehouse - X-Small', 'X-Small Virtual Warehouse', 1.000, 1.000/3600),
('Compute', 'Virtual Warehouse - Small', 'Small Virtual Warehouse', 2.000, 2.000/3600),
('Compute', 'Virtual Warehouse - Medium', 'Medium Virtual Warehouse', 4.000, 4.000/3600),
('Compute', 'Virtual Warehouse - Large', 'Large Virtual Warehouse', 8.000, 8.000/3600),
('Compute', 'Virtual Warehouse - X-Large', 'X-Large Virtual Warehouse', 16.000, 16.000/3600),
('Compute', 'Virtual Warehouse - 2X-Large', '2X-Large Virtual Warehouse', 32.000, 32.000/3600),
('Compute', 'Virtual Warehouse - 3X-Large', '3X-Large Virtual Warehouse', 64.000, 64.000/3600),
('Compute', 'Virtual Warehouse - 4X-Large', '4X-Large Virtual Warehouse', 128.000, 128.000/3600),
('Compute', 'Virtual Warehouse - 5X-Large', '5X-Large Virtual Warehouse', 256.000, 256.000/3600),
('Compute', 'Virtual Warehouse - 6X-Large', '6X-Large Virtual Warehouse', 512.000, 512.000/3600);

-- ===============================================================
-- 7. CREATE STORED PROCEDURES FOR DATA REFRESH
-- ===============================================================

USE SCHEMA PRICING_FUNCTIONS;

-- Procedure to refresh pricing data from PDF (placeholder for now)
CREATE OR REPLACE PROCEDURE refresh_pricing_data_from_pdf(pdf_url VARCHAR)
RETURNS STRING
LANGUAGE SQL
AS
$$
DECLARE
    result_message STRING;
BEGIN
    -- Log the refresh attempt
    INSERT INTO PRICING_DATA.pdf_refresh_log (pdf_url, refresh_status, refresh_initiated_by)
    VALUES (:pdf_url, 'INITIATED', CURRENT_USER());
    
    -- Note: This is a placeholder. In practice, you would:
    -- 1. Download the PDF using external functions
    -- 2. Parse the PDF content
    -- 3. Extract pricing data
    -- 4. Update the pricing tables
    
    result_message := 'PDF refresh initiated. Manual parsing required for now.';
    
    -- Update log with status
    UPDATE PRICING_DATA.pdf_refresh_log 
    SET refresh_status = 'MANUAL_REQUIRED',
        error_message = 'Automated PDF parsing not yet implemented'
    WHERE refresh_id = (SELECT MAX(refresh_id) FROM PRICING_DATA.pdf_refresh_log);
    
    RETURN result_message;
END;
$$;

-- ===============================================================
-- 8. GRANT NECESSARY PRIVILEGES
-- ===============================================================

-- Grant usage on database and schemas
GRANT USAGE ON DATABASE PRICING_ESTIMATION TO ROLE PUBLIC;
GRANT USAGE ON SCHEMA PRICING_DATA TO ROLE PUBLIC;
GRANT USAGE ON SCHEMA PRICING_FUNCTIONS TO ROLE PUBLIC;

-- Grant read access to tables and views
GRANT SELECT ON ALL TABLES IN SCHEMA PRICING_DATA TO ROLE PUBLIC;
GRANT SELECT ON ALL VIEWS IN SCHEMA PRICING_DATA TO ROLE PUBLIC;

-- Grant execute on procedures
GRANT USAGE ON ALL PROCEDURES IN SCHEMA PRICING_FUNCTIONS TO ROLE PUBLIC;

-- ===============================================================
-- 9. SETUP COMPLETION MESSAGE
-- ===============================================================

SELECT 'Snowflake Pricing Estimation Framework setup completed successfully!' AS setup_status,
       CURRENT_TIMESTAMP() AS setup_timestamp,
       CURRENT_USER() AS setup_user,
       CURRENT_ROLE() AS setup_role;

-- ===============================================================
-- SETUP VERIFICATION QUERIES
-- ===============================================================

-- Verify tables are created
SELECT 
    table_schema,
    table_name,
    table_type,
    row_count,
    created
FROM PRICING_ESTIMATION.INFORMATION_SCHEMA.TABLES 
WHERE table_schema IN ('PRICING_DATA', 'PRICING_FUNCTIONS')
ORDER BY table_schema, table_name;

-- Verify initial data
SELECT 'Credit Rates Count' AS data_type, COUNT(*) AS record_count FROM PRICING_DATA.credit_consumption_rates
UNION ALL
SELECT 'Edition Features Count', COUNT(*) FROM PRICING_DATA.edition_features
UNION ALL
SELECT 'Storage Pricing Count', COUNT(*) FROM PRICING_DATA.storage_pricing
UNION ALL
SELECT 'Regional Multipliers Count', COUNT(*) FROM PRICING_DATA.regional_multipliers;
