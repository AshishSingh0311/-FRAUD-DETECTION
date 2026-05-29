"""
Feature engineering operations
"""
import pandas as pd
import numpy as np
import logging
from sklearn.preprocessing import StandardScaler, LabelEncoder

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Handle feature engineering operations"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
    
    def create_features(self, df):
        """Create new features from existing data"""
        logger.info("Creating engineered features...")
        
        df = df.copy()
        
        # Preserve target variable
        target = df.pop('is_fraud') if 'is_fraud' in df.columns else None
        
        # Drop non-feature columns
        cols_to_drop = [col for col in ['transaction_id', 'customer_id', 'timestamp'] if col in df.columns]
        
        # Time-based features first (before dropping timestamp)
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            df['hour'] = df['timestamp'].dt.hour.fillna(0).astype(int)
            df['day_of_week'] = df['timestamp'].dt.dayofweek.fillna(0).astype(int)
            df['month'] = df['timestamp'].dt.month.fillna(0).astype(int)
        
        # Amount-based features
        if 'amount' in df.columns:
            df['log_amount'] = np.log1p(df['amount'].fillna(0))

        # Company-specific features
        if 'previous_transactions' in df.columns:
            df['previous_transactions'] = pd.to_numeric(df['previous_transactions'], errors='coerce').fillna(0)
        
        if 'suspicious_keyword' in df.columns:
            df['suspicious_keyword_flag'] = df['suspicious_keyword'].astype(str).str.contains('Yes|yes', regex=True).astype(int)
            df = df.drop('suspicious_keyword', axis=1)
        
        # Drop non-numeric and non-feature columns
        for col in cols_to_drop:
            if col in df.columns:
                df = df.drop(col, axis=1)
        
        # Encode categorical variables using label encoding
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
                logger.info(f"Encoded categorical column: {col}")
        
        # Ensure all columns are numeric
        df = df.select_dtypes(include=[np.number])
        
        # Fill any remaining NaN values with 0
        df = df.fillna(0)
        
        # Restore target variable
        if target is not None:
            df['is_fraud'] = target.values
        
        logger.info(f"Features created successfully - {len(df.columns)} total columns")
        return df
    
    @staticmethod
    def scale_features(df, columns):
        """Scale numeric features"""
        scaler = StandardScaler()
        df[columns] = scaler.fit_transform(df[columns])
        return df, scaler
    
    @staticmethod
    def encode_categorical(df, columns):
        """One-hot encode categorical features"""
        df = pd.get_dummies(df, columns=columns, drop_first=True)
        return df
