"""
Helper functions for the Financial Fraud Detection system
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_csv(file_path):
    """Load CSV file with error handling"""
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded {file_path}")
        return df
    except Exception as e:
        logger.error(f"Error loading {file_path}: {str(e)}")
        return None


def save_csv(df, file_path):
    """Save DataFrame to CSV"""
    try:
        df.to_csv(file_path, index=False)
        logger.info(f"Successfully saved to {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving to {file_path}: {str(e)}")
        return False


def validate_dataframe(df, required_columns):
    """Validate if DataFrame has required columns"""
    missing_cols = set(required_columns) - set(df.columns)
    if missing_cols:
        logger.warning(f"Missing columns: {missing_cols}")
        return False
    return True


def generate_report_filename():
    """Generate timestamped report filename"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"fraud_report_{timestamp}.csv"


def calculate_statistics(df):
    """Calculate basic statistics for a dataset"""
    stats = {
        'total_records': len(df),
        'total_columns': len(df.columns),
        'missing_values': df.isnull().sum().to_dict(),
        'dtypes': df.dtypes.to_dict()
    }
    return stats


def format_currency(value):
    """Format value as currency"""
    return f"${value:,.2f}"


def format_percentage(value):
    """Format value as percentage"""
    return f"{value:.2%}"
