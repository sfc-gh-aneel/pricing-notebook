"""
Snowflake Pricing Data Refresh Module
=====================================

This module provides functionality to refresh pricing data from the 
Snowflake Credit Consumption Table PDF and other pricing sources.

Features:
- Download and parse the official Snowflake pricing PDF
- Extract credit consumption rates
- Update pricing tables in Snowflake
- Validate data integrity
- Log refresh operations

Author: Snowflake Pricing Estimation Framework
Version: 1.0
"""

import requests
import pandas as pd
import fitz  # PyMuPDF for PDF parsing
import re
import json
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SnowflakePricingRefresh:
    """
    Main class for refreshing Snowflake pricing data from official sources
    """
    
    def __init__(self, connection_params: Dict):
        """
        Initialize the pricing refresh utility
        
        Args:
            connection_params: Snowflake connection parameters
        """
        self.connection_params = connection_params
        self.pdf_url = "https://www.snowflake.com/legal-files/CreditConsumptionTable.pdf"
        self.refresh_id = None
        
    def connect_to_snowflake(self) -> snowflake.connector.connection.SnowflakeConnection:
        """
        Establish connection to Snowflake
        
        Returns:
            Snowflake connection object
        """
        try:
            conn = snowflake.connector.connect(**self.connection_params)
            logger.info("✅ Connected to Snowflake successfully")
            return conn
        except Exception as e:
            logger.error(f"❌ Failed to connect to Snowflake: {str(e)}")
            raise
    
    def download_pdf(self) -> bytes:
        """
        Download the latest Snowflake pricing PDF
        
        Returns:
            PDF content as bytes
        """
        try:
            logger.info(f"📥 Downloading PDF from {self.pdf_url}")
            response = requests.get(self.pdf_url, timeout=30)
            response.raise_for_status()
            
            logger.info(f"✅ Downloaded PDF successfully ({len(response.content)} bytes)")
            return response.content
            
        except Exception as e:
            logger.error(f"❌ Failed to download PDF: {str(e)}")
            raise
    
    def parse_pdf_content(self, pdf_content: bytes) -> Dict[str, List[Dict]]:
        """
        Parse the PDF content to extract pricing data
        
        Args:
            pdf_content: Raw PDF content
            
        Returns:
            Dictionary containing extracted pricing data
        """
        try:
            logger.info("🔍 Parsing PDF content...")
            
            # Open PDF with PyMuPDF
            doc = fitz.open(stream=pdf_content, filetype="pdf")
            
            extracted_data = {
                'credit_consumption_rates': [],
                'storage_pricing': [],
                'regional_multipliers': [],
                'data_transfer_pricing': []
            }
            
            # Parse each page
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                
                # Extract Virtual Warehouse pricing
                warehouse_data = self._extract_warehouse_pricing(text)
                if warehouse_data:
                    extracted_data['credit_consumption_rates'].extend(warehouse_data)
                
                # Extract other service pricing
                service_data = self._extract_service_pricing(text)
                if service_data:
                    extracted_data['credit_consumption_rates'].extend(service_data)
                
                # Extract storage pricing
                storage_data = self._extract_storage_pricing(text)
                if storage_data:
                    extracted_data['storage_pricing'].extend(storage_data)
                
                # Extract regional data
                regional_data = self._extract_regional_pricing(text)
                if regional_data:
                    extracted_data['regional_multipliers'].extend(regional_data)
            
            doc.close()
            
            logger.info(f"✅ Parsed PDF successfully:")
            logger.info(f"   - Credit rates: {len(extracted_data['credit_consumption_rates'])}")
            logger.info(f"   - Storage rates: {len(extracted_data['storage_pricing'])}")
            logger.info(f"   - Regional data: {len(extracted_data['regional_multipliers'])}")
            
            return extracted_data
            
        except Exception as e:
            logger.error(f"❌ Failed to parse PDF: {str(e)}")
            raise
    
    def _extract_warehouse_pricing(self, text: str) -> List[Dict]:
        """
        Extract Virtual Warehouse pricing from page text
        
        Args:
            text: Page text content
            
        Returns:
            List of warehouse pricing records
        """
        warehouse_data = []
        
        # Pattern to match warehouse sizes and their credit consumption
        warehouse_pattern = r'(X-Small|Small|Medium|Large|X-Large|2X-Large|3X-Large|4X-Large|5X-Large|6X-Large).*?(\d+(?:\.\d+)?)\s*credit'
        
        matches = re.finditer(warehouse_pattern, text, re.IGNORECASE)
        
        for match in matches:
            size = match.group(1)
            credits = float(match.group(2))
            
            warehouse_data.append({
                'service_category': 'Compute',
                'service_name': f'Virtual Warehouse - {size}',
                'service_description': f'{size} Virtual Warehouse',
                'credit_consumption_per_hour': credits,
                'credit_consumption_per_second': credits / 3600,
                'additional_notes': 'Standard Virtual Warehouse pricing',
                'source_document': 'Snowflake Credit Consumption Table'
            })
        
        return warehouse_data
    
    def _extract_service_pricing(self, text: str) -> List[Dict]:
        """
        Extract other service pricing from page text
        
        Args:
            text: Page text content
            
        Returns:
            List of service pricing records
        """
        service_data = []
        
        # Common services and their patterns
        service_patterns = {
            'Snowpipe': r'Snowpipe.*?(\d+(?:\.\d+)?)\s*credit',
            'Task': r'Task.*?(\d+(?:\.\d+)?)\s*credit',
            'Stream': r'Stream.*?(\d+(?:\.\d+)?)\s*credit',
            'Materialized View': r'Materialized.*?View.*?(\d+(?:\.\d+)?)\s*credit',
            'Search Optimization': r'Search.*?Optimization.*?(\d+(?:\.\d+)?)\s*credit',
            'Automatic Clustering': r'Automatic.*?Clustering.*?(\d+(?:\.\d+)?)\s*credit',
            'Cortex': r'Cortex.*?(\d+(?:\.\d+)?)\s*credit'
        }
        
        for service_name, pattern in service_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            
            for match in matches:
                credits = float(match.group(1))
                
                service_data.append({
                    'service_category': 'Advanced Features',
                    'service_name': service_name,
                    'service_description': f'{service_name} service',
                    'credit_consumption_per_hour': credits,
                    'credit_consumption_per_second': credits / 3600,
                    'additional_notes': f'Extracted from PDF',
                    'source_document': 'Snowflake Credit Consumption Table'
                })
        
        return service_data
    
    def _extract_storage_pricing(self, text: str) -> List[Dict]:
        """
        Extract storage pricing from page text
        
        Args:
            text: Page text content
            
        Returns:
            List of storage pricing records
        """
        storage_data = []
        
        # Pattern for storage pricing (simplified)
        storage_pattern = r'(\$\d+(?:\.\d+)?)\s*per\s*TB.*?month'
        
        matches = re.finditer(storage_pattern, text, re.IGNORECASE)
        
        for match in matches:
            price_str = match.group(1).replace('$', '')
            price = float(price_str)
            
            storage_data.append({
                'cloud_provider': 'AWS',  # Default, should be enhanced
                'region_name': 'us-east-1',  # Default
                'region_code': 'us-east-1',
                'storage_cost_per_tb_month': price,
                'currency': 'USD',
                'effective_date': datetime.now().date()
            })
        
        return storage_data
    
    def _extract_regional_pricing(self, text: str) -> List[Dict]:
        """
        Extract regional pricing multipliers from page text
        
        Args:
            text: Page text content
            
        Returns:
            List of regional pricing records
        """
        regional_data = []
        
        # This would need to be enhanced based on actual PDF structure
        # For now, return default multipliers
        default_regions = [
            ('AWS', 'us-east-1', 'US East (N. Virginia)', 1.0),
            ('AWS', 'us-west-2', 'US West (Oregon)', 1.0),
            ('AWS', 'eu-west-1', 'Europe (Ireland)', 1.0),
            ('Azure', 'eastus', 'East US', 1.0),
            ('Azure', 'westus2', 'West US 2', 1.0),
            ('GCP', 'us-central1', 'US Central', 1.0)
        ]
        
        for cloud, region_code, region_name, multiplier in default_regions:
            regional_data.append({
                'cloud_provider': cloud,
                'region_code': region_code,
                'region_name': region_name,
                'compute_multiplier': multiplier,
                'storage_multiplier': multiplier,
                'effective_date': datetime.now().date()
            })
        
        return regional_data
    
    def update_snowflake_tables(self, extracted_data: Dict[str, List[Dict]]) -> bool:
        """
        Update Snowflake tables with extracted data
        
        Args:
            extracted_data: Dictionary containing pricing data
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = self.connect_to_snowflake()
            cursor = conn.cursor()
            
            # Set context
            cursor.execute("USE DATABASE PRICING_ESTIMATION")
            cursor.execute("USE SCHEMA PRICING_DATA")
            
            records_updated = 0
            
            # Update credit consumption rates
            if extracted_data['credit_consumption_rates']:
                df_credits = pd.DataFrame(extracted_data['credit_consumption_rates'])
                
                # Clear existing data (in production, you might want to version this)
                cursor.execute("DELETE FROM credit_consumption_rates WHERE source_document = %s", 
                             ('Snowflake Credit Consumption Table',))
                
                # Insert new data
                success, nchunks, nrows, _ = write_pandas(
                    conn, df_credits, 'CREDIT_CONSUMPTION_RATES'
                )
                
                if success:
                    records_updated += nrows
                    logger.info(f"✅ Updated {nrows} credit consumption records")
                else:
                    logger.error("❌ Failed to update credit consumption rates")
            
            # Update storage pricing
            if extracted_data['storage_pricing']:
                df_storage = pd.DataFrame(extracted_data['storage_pricing'])
                
                cursor.execute("DELETE FROM storage_pricing WHERE effective_date = %s", 
                             (datetime.now().date(),))
                
                success, nchunks, nrows, _ = write_pandas(
                    conn, df_storage, 'STORAGE_PRICING'
                )
                
                if success:
                    records_updated += nrows
                    logger.info(f"✅ Updated {nrows} storage pricing records")
            
            # Update regional multipliers
            if extracted_data['regional_multipliers']:
                df_regional = pd.DataFrame(extracted_data['regional_multipliers'])
                
                cursor.execute("DELETE FROM regional_multipliers WHERE effective_date = %s", 
                             (datetime.now().date(),))
                
                success, nchunks, nrows, _ = write_pandas(
                    conn, df_regional, 'REGIONAL_MULTIPLIERS'
                )
                
                if success:
                    records_updated += nrows
                    logger.info(f"✅ Updated {nrows} regional multiplier records")
            
            # Log the refresh
            self._log_refresh_success(cursor, records_updated)
            
            conn.commit()
            cursor.close()
            conn.close()
            
            logger.info(f"✅ Successfully updated {records_updated} total records")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to update Snowflake tables: {str(e)}")
            return False
    
    def _log_refresh_success(self, cursor, records_updated: int):
        """
        Log successful refresh operation
        
        Args:
            cursor: Snowflake cursor
            records_updated: Number of records updated
        """
        try:
            cursor.execute("""
                INSERT INTO pdf_refresh_log 
                (pdf_url, refresh_status, records_updated, refresh_initiated_by)
                VALUES (%s, %s, %s, %s)
            """, (self.pdf_url, 'SUCCESS', records_updated, 'automated_refresh'))
            
        except Exception as e:
            logger.warning(f"⚠️ Failed to log refresh: {str(e)}")
    
    def validate_data_integrity(self) -> bool:
        """
        Validate the integrity of pricing data
        
        Returns:
            True if data is valid, False otherwise
        """
        try:
            conn = self.connect_to_snowflake()
            cursor = conn.cursor()
            
            cursor.execute("USE DATABASE PRICING_ESTIMATION")
            cursor.execute("USE SCHEMA PRICING_DATA")
            
            # Check for basic data integrity
            checks = [
                ("Credit rates count", "SELECT COUNT(*) FROM credit_consumption_rates"),
                ("Positive credit rates", "SELECT COUNT(*) FROM credit_consumption_rates WHERE credit_consumption_per_hour > 0"),
                ("Storage rates count", "SELECT COUNT(*) FROM storage_pricing"),
                ("Regional multipliers", "SELECT COUNT(*) FROM regional_multipliers")
            ]
            
            all_valid = True
            
            for check_name, query in checks:
                cursor.execute(query)
                result = cursor.fetchone()[0]
                
                if result == 0:
                    logger.warning(f"⚠️ {check_name}: No records found")
                    all_valid = False
                else:
                    logger.info(f"✅ {check_name}: {result} records")
            
            cursor.close()
            conn.close()
            
            return all_valid
            
        except Exception as e:
            logger.error(f"❌ Data validation failed: {str(e)}")
            return False
    
    def refresh_all_data(self) -> bool:
        """
        Complete data refresh process
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("🔄 Starting complete data refresh...")
            
            # Download PDF
            pdf_content = self.download_pdf()
            
            # Parse content
            extracted_data = self.parse_pdf_content(pdf_content)
            
            # Update tables
            success = self.update_snowflake_tables(extracted_data)
            
            if success:
                # Validate data
                valid = self.validate_data_integrity()
                
                if valid:
                    logger.info("🎉 Data refresh completed successfully!")
                    return True
                else:
                    logger.warning("⚠️ Data refresh completed but validation failed")
                    return False
            else:
                logger.error("❌ Data refresh failed during table updates")
                return False
                
        except Exception as e:
            logger.error(f"❌ Data refresh failed: {str(e)}")
            return False


def main():
    """
    Main function for running the data refresh
    """
    # Example connection parameters (should be loaded from environment/config)
    connection_params = {
        'user': 'YOUR_USERNAME',
        'password': 'YOUR_PASSWORD',
        'account': 'YOUR_ACCOUNT',
        'warehouse': 'COMPUTE_WH',
        'database': 'PRICING_ESTIMATION',
        'schema': 'PRICING_DATA'
    }
    
    # Initialize and run refresh
    refresher = SnowflakePricingRefresh(connection_params)
    success = refresher.refresh_all_data()
    
    if success:
        print("✅ Pricing data refresh completed successfully!")
    else:
        print("❌ Pricing data refresh failed!")
        exit(1)


if __name__ == "__main__":
    main()
