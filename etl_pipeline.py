"""
ETL Pipeline for Financial Fraud Detection
Extract, Transform, Load data into the database
"""
import sys
import io
# Fix Windows encoding issues
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import pandas as pd
import sqlite3
import logging
from pathlib import Path
from datetime import datetime
from utils.config import DB_PATH, DATA_RAW_PATH

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ETLPipeline:
    """ETL Pipeline for fraud detection data"""
    
    def __init__(self):
        self.db_path = DB_PATH
    
    def extract_data(self, file_path):
        """Extract data from CSV file"""
        logger.info(f"Extracting data from {file_path}")
        try:
            df = pd.read_csv(file_path)
            logger.info(f"Extracted {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Error extracting data: {e}")
            return None
    
    def transform_data(self, df):
        """Transform and clean the data"""
        logger.info("Transforming data...")
        
        # Make a copy to avoid modifying original
        transformed_df = df.copy()
        
        # Handle missing values
        numeric_cols = transformed_df.select_dtypes(include=[float, int]).columns
        transformed_df[numeric_cols] = transformed_df[numeric_cols].fillna(
            transformed_df[numeric_cols].median()
        )
        
        categorical_cols = transformed_df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            transformed_df[col] = transformed_df[col].fillna(
                transformed_df[col].mode()[0] if not transformed_df[col].mode().empty else "Unknown"
            )
        
        # Standardize column names
        column_mapping = {
            'Transaction_ID': 'transaction_id',
            'Customer_ID': 'customer_id',
            'Transaction_Date': 'timestamp',
            'Transaction_Amount': 'amount',
            'Merchant_Category': 'merchant_category',
            'Payment_Method': 'payment_method',
            'Device_Type': 'device_type',
            'Location': 'location',
            'Is_International': 'international',
            'Average_Spend': 'avg_spend',
            'Account_Age_Days': 'account_age',
            'Fraudulent': 'is_fraud'
        }
        
        transformed_df = transformed_df.rename(
            columns={k: v for k, v in column_mapping.items() if k in transformed_df.columns}
        )
        
        # Ensure required columns exist
        required_columns = ['transaction_id', 'customer_id', 'amount', 'is_fraud']
        for col in required_columns:
            if col not in transformed_df.columns:
                if col == 'transaction_id':
                    transformed_df['transaction_id'] = [f'TXN{i:06d}' for i in range(1, len(transformed_df)+1)]
                elif col == 'customer_id':
                    transformed_df['customer_id'] = [f'CUST{i:04d}' for i in range(1, len(transformed_df)+1)]
                elif col == 'is_fraud':
                    transformed_df['is_fraud'] = 0
        
        logger.info(f"Transformed {len(transformed_df)} records")
        return transformed_df
    
    def load_data(self, df, table_name='transactions', if_exists='replace'):
        """Load data into SQLite database"""
        logger.info(f"Loading data into {table_name}...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            
            df.to_sql(
                table_name,
                conn,
                if_exists=if_exists,
                index=False
            )
            
            conn.commit()
            conn.close()
            
            logger.info(f"Loaded {len(df)} records into {table_name}")
            return True
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False
    
    def run_etl(self, input_file, table_name='transactions'):
        """Complete ETL pipeline"""
        print("\n" + "="*70)
        print("STARTING ETL PIPELINE")
        print("="*70 + "\n")
        
        # Step 1: Extract
        df = self.extract_data(input_file)
        if df is None:
            return False
        
        # Step 2: Transform
        transformed_df = self.transform_data(df)
        
        # Step 3: Load
        success = self.load_data(transformed_df, table_name)
        
        print("\n" + "="*70)
        if success:
            print("ETL PIPELINE COMPLETED SUCCESSFULLY!")
        else:
            print("ETL PIPELINE FAILED!")
        print("="*70 + "\n")
        
        return success


if __name__ == "__main__":
    # Run ETL with sample data
    raw_data = DATA_RAW_PATH / "financial_fraud_detection_dataset.csv"
    if raw_data.exists():
        etl = ETLPipeline()
        etl.run_etl(raw_data)
    else:
        logger.error(f"Raw data not found at {raw_data}")
