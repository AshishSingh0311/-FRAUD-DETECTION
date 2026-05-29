"""
Configuration settings for the Financial Fraud Detection system
"""
import os
from pathlib import Path

# Project Root
PROJECT_ROOT = Path(__file__).parent.parent

# Data paths
DATA_RAW_PATH = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_PATH = PROJECT_ROOT / "data" / "processed"

# Database paths
DB_PATH = PROJECT_ROOT / "database" / "fraud_detection.db"

# Model paths
MODEL_DIR = PROJECT_ROOT / "models"
RANDOM_FOREST_MODEL = MODEL_DIR / "random_forest.pkl"
XGBOOST_MODEL = MODEL_DIR / "xgboost.pkl"
LOGISTIC_REGRESSION_MODEL = MODEL_DIR / "logistic_regression.pkl"
DECISION_TREE_MODEL = MODEL_DIR / "decision_tree.pkl"
ISOLATION_FOREST_MODEL = MODEL_DIR / "isolation_forest.pkl"
ONE_CLASS_SVM_MODEL = MODEL_DIR / "one_class_svm.pkl"
SCALER_PATH = MODEL_DIR / "scaler.pkl"
FEATURES_PATH = MODEL_DIR / "feature_columns.pkl"

# Assets
ASSETS_PATH = PROJECT_ROOT / "assets"
LOGO_PATH = ASSETS_PATH / "logo.png"
STYLES_PATH = ASSETS_PATH / "styles.css"

# Model parameters
RANDOM_STATE = 42
TEST_SIZE = 0.2
VAL_SIZE = 0.2

# Feature parameters
NUMERICAL_FEATURES = [
    'amount', 'age', 'transactions_count', 'avg_transaction_amount'
]

CATEGORICAL_FEATURES = [
    'transaction_type', 'merchant_category', 'country'
]

# Email alert configuration
EMAIL_SENDER = os.getenv('EMAIL_SENDER', 'alerts@frauddetection.com')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))

# Alert thresholds
FRAUD_PROBABILITY_THRESHOLD = 0.7
HIGH_RISK_THRESHOLD = 0.8

# Streamlit configuration
PAGE_TITLE = "Financial Fraud Detection System"
PAGE_ICON = "🔒"
LAYOUT = "wide"
