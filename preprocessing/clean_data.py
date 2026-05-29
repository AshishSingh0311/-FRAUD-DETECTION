"""
Data cleaning operations
"""
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)


class DataCleaner:
    """Handle data cleaning operations"""
    
    @staticmethod
    def handle_missing_values(df):
        """Handle missing values in the dataset"""
        logger.info("Handling missing values...")
        
        # Drop rows with all missing values
        df = df.dropna(how='all')
        
        # Fill numeric columns with median
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].median(), inplace=True)
        
        # Fill categorical columns with mode
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df[col].isnull().sum() > 0:
                df[col].fillna(df[col].mode()[0], inplace=True)
        
        logger.info("Missing values handled")
        return df
    
    @staticmethod
    def remove_duplicates(df):
        """Remove duplicate records"""
        logger.info(f"Removing duplicates... Found {df.duplicated().sum()} duplicates")
        df = df.drop_duplicates()
        logger.info("Duplicates removed")
        return df
    
    @staticmethod
    def remove_outliers(df, columns=None, method='zscore', threshold=3, iqr_factor=1.5, target_column='is_fraud'):
        """
        Remove outliers while preserving positive (fraud) cases
        
        Args:
            df: Input DataFrame
            columns: List of columns to check for outliers (defaults to numeric columns excluding target)
            method: 'zscore' or 'iqr'
            threshold: Z-score threshold (only for zscore method)
            iqr_factor: IQR multiplier (only for iqr method)
            target_column: Target column to preserve positive cases
        """
        logger.info(f"Removing outliers using {method} method...")

        if columns is None:
            columns = [col for col in df.select_dtypes(include=[np.number]).columns if col != target_column]

        initial_len = len(df)

        if target_column in df.columns:
            fraud_df = df[df[target_column] == 1]
            nonfraud_df = df[df[target_column] == 0]
        else:
            fraud_df = pd.DataFrame(columns=df.columns)
            nonfraud_df = df.copy()

        mask = pd.Series(True, index=nonfraud_df.index)
        
        for col in columns:
            if col not in nonfraud_df.columns:
                continue
                
            if method == 'zscore':
                std = nonfraud_df[col].std(ddof=0)
                if std == 0 or np.isnan(std):
                    continue
                z_scores = np.abs((nonfraud_df[col] - nonfraud_df[col].mean()) / std)
                mask &= (z_scores < threshold)
            elif method == 'iqr':
                Q1 = nonfraud_df[col].quantile(0.25)
                Q3 = nonfraud_df[col].quantile(0.75)
                IQR = Q3 - Q1
                if IQR == 0 or np.isnan(IQR):
                    continue
                lower_bound = Q1 - (iqr_factor * IQR)
                upper_bound = Q3 + (iqr_factor * IQR)
                mask &= (nonfraud_df[col] >= lower_bound) & (nonfraud_df[col] <= upper_bound)

        cleaned_nonfraud = nonfraud_df[mask]
        df = pd.concat([cleaned_nonfraud, fraud_df], axis=0)
        df = df.reset_index(drop=True)

        removed = initial_len - len(df)
        logger.info(f"Removed {removed} outlier records")
        return df
    
    @staticmethod
    def normalize_text(df, columns):
        """Normalize text columns (lowercase, strip whitespace)"""
        for col in columns:
            if col in df.columns:
                df[col] = df[col].str.lower().str.strip()
        return df
