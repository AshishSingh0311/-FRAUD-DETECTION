"""
Main preprocessing pipeline
"""
import pandas as pd
import numpy as np
import logging
from .clean_data import DataCleaner
from .feature_engineering import FeatureEngineer

logger = logging.getLogger(__name__)


class PreprocessingPipeline:
    """Execute the complete preprocessing pipeline"""
    
    def __init__(self):
        self.cleaner = DataCleaner()
        self.engineer = FeatureEngineer()
    
    def standardize_columns(self, df):
        """Standardize column names to match system format"""
        # Mapping from company column names to system column names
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
            'Fraudulent': 'is_fraud',
            # Also handle lowercase versions
            'transaction_id': 'transaction_id',
            'customer_id': 'customer_id',
            'timestamp': 'timestamp',
            'amount': 'amount',
            'merchant_category': 'merchant_category',
            'payment_method': 'payment_method',
            'device_type': 'device_type',
            'location': 'location',
            'international': 'international',
            'avg_spend': 'avg_spend',
            'account_age': 'account_age',
            'is_fraud': 'is_fraud',
        }
        
        # Rename columns that exist in the mapping
        df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
        
        # Keep only required columns plus company-specific fields
        required_columns = [
            'transaction_id', 'customer_id', 'timestamp', 'amount',
            'merchant_category', 'payment_method', 'device_type',
            'location', 'international', 'avg_spend', 'account_age',
            'previous_transactions', 'suspicious_keyword', 'is_fraud'
        ]
        
        available_columns = [col for col in required_columns if col in df.columns]
        df = df[available_columns]
        
        logger.info(f"Standardized columns: {len(available_columns)} features")
        return df
    
    def run(self, input_file, output_file):
        """Run the complete preprocessing pipeline"""
        try:
            # Load data
            logger.info("Loading raw data...")
            df = pd.read_csv(input_file)
            logger.info(f"Loaded {len(df)} records")
            
            # Standardize column names
            df = self.standardize_columns(df)
            logger.info(f"Columns standardized: {list(df.columns)}")
            
            # Clean data
            logger.info("Cleaning data...")
            df = self.cleaner.handle_missing_values(df)
            df = self.cleaner.remove_duplicates(df)
            df = self.cleaner.remove_outliers(df)
            logger.info("Data cleaning completed")
            
            # Feature engineering
            logger.info("Engineering features...")
            df = self.engineer.create_features(df)
            logger.info("Feature engineering completed")
            
            # Save processed data
            logger.info("Saving processed data...")
            df.to_csv(output_file, index=False)
            logger.info(f"Processed data saved to {output_file}")
            
            return df
        except Exception as e:
            logger.error(f"Preprocessing pipeline error: {str(e)}")
            return None
