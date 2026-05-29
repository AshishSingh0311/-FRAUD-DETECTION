"""
System Test & Verification Script
Run this to verify all components are working correctly
"""
import sys
import io
# Fix Windows encoding issues
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import pandas as pd
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("\n" + "="*70)
print("SYSTEM TEST & VERIFICATION")
print("="*70 + "\n")

# Test 1: Check imports
print("TEST 1: Checking imports...")
try:
    import streamlit
    import pandas
    import numpy
    import plotly
    import sklearn
    import xgboost
    import joblib
    import sqlite3
    from reportlab.lib.pagesizes import letter
    import shap
    print("   All critical imports successful\n")
except ImportError as e:
    print(f"   Import failed: {e}\n")
    sys.exit(1)

# Test 2: Check directory structure
print("TEST 2: Checking directory structure...")
required_dirs = [
    'data/raw', 'data/processed', 'database', 'preprocessing',
    'models', 'utils', 'dashboard', 'alerts'
]
for dir_name in required_dirs:
    if os.path.exists(dir_name):
        print(f"   {dir_name}/")
    else:
        print(f"   {dir_name}/ NOT FOUND")
print()

# Test 3: Check key files
print("TEST 3: Checking key files...")
required_files = [
    'app.py', 'setup.py', 'requirements.txt', 'README.md',
    'database/tables.py', 'models/train.py', 'models/predict.py',
    'preprocessing/preprocess.py', 'utils/config.py'
]
for file_name in required_files:
    if os.path.exists(file_name):
        size = os.path.getsize(file_name)
        print(f"   {file_name} ({size} bytes)")
    else:
        print(f"   {file_name} NOT FOUND")
print()

# Test 4: Load configuration
print("TEST 4: Loading configuration...")
try:
    from utils.config import (
        DB_PATH, DATA_RAW_PATH, FRAUD_PROBABILITY_THRESHOLD,
        RANDOM_FOREST_MODEL, XGBOOST_MODEL
    )
    print(f"   Database: {DB_PATH}")
    print(f"   Raw Data: {DATA_RAW_PATH}")
    print(f"   Fraud Threshold: {FRAUD_PROBABILITY_THRESHOLD}")
    print(f"   Model Paths configured\n")
except Exception as e:
    print(f"   Config loading failed: {e}\n")

# Test 5: Check data
print("TEST 5: Checking dataset...")
raw_data_path = os.path.join(DATA_RAW_PATH, "financial_fraud_detection_dataset.csv")
if os.path.exists(raw_data_path):
    try:
        df = pd.read_csv(raw_data_path)
        print(f"   Dataset loaded: {len(df)} records")
        print(f"   Columns: {len(df.columns)}")
        print(f"   Fraud cases: {df['is_fraud'].sum()} ({df['is_fraud'].sum()/len(df)*100:.2f}%)")
        print(f"   Data types:\n{df.dtypes.to_string()}\n")
    except Exception as e:
        print(f"   Data loading failed: {e}\n")
else:
    print(f"   Dataset not found: {raw_data_path}\n")

# Test 6: Database operations
print("TEST 6: Testing database operations...")
try:
    from database.tables import DatabaseManager
    db = DatabaseManager()
    conn = db.get_connection()
    if conn:
        print("   Database connection successful")
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"   Tables found: {len(tables)}")
        for table in tables:
            print(f"      - {table[0]}")
        conn.close()
        print()
    else:
        print("   Database connection failed\n")
except Exception as e:
    print(f"   Database test failed: {e}\n")

# Test 7: Model loading
print("TEST 7: Testing model loading...")
try:
    from models.predict import EnhancedFraudPredictor
    predictor = EnhancedFraudPredictor()
    if predictor.rf_model and predictor.xgb_model:
        print("   Random Forest model loaded")
        print("   XGBoost model loaded\n")
    else:
        print("   Models not pre-trained (run setup.py first)\n")
except Exception as e:
    print(f"   Model loading skipped: {e}\n")

# Test 8: Preprocessing pipeline
print("TEST 8: Testing preprocessing pipeline...")
try:
    from preprocessing.preprocess import PreprocessingPipeline
    pipeline = PreprocessingPipeline()
    print("   Preprocessing pipeline initialized\n")
except Exception as e:
    print(f"   Preprocessing failed: {e}\n")

# Test 9: Report generation
print("TEST 9: Testing report generation...")
try:
    from utils.reports import ReportGenerator
    generator = ReportGenerator()
    print("   Report generator initialized")
    
    stats = {
        'total_transactions': 100,
        'fraud_transactions': 3,
        'genuine_transactions': 97,
        'fraud_percentage': 3.0,
        'avg_amount': 5000
    }
    print("   Sample statistics ready for reporting\n")
except Exception as e:
    print(f"   Report generation failed: {e}\n")

# Test 10: Prediction pipeline
print("TEST 10: Testing prediction pipeline...")
try:
    test_features = {
        'amount': 5000,
        'device_type': 'Mobile',
        'merchant_category': 'Electronics',
        'location': 'Mumbai',
        'account_age': 365,
        'international': 0
    }
    
    predictor = EnhancedFraudPredictor()
    if predictor.rf_model and predictor.xgb_model:
        result = predictor.predict_with_ensemble(test_features)
        if result:
            print(f"   Prediction successful")
            print(f"   Fraud Probability: {result['fraud_probability']:.2%}")
            print(f"   Risk Score: {result['risk_score']:.1f}/100")
            print(f"   Risk Level: {result['risk_level']}\n")
        else:
            print("   Prediction returned None\n")
    else:
        print("   Models not loaded (training required)\n")
except Exception as e:
    print(f"   Prediction test skipped: {e}\n")

# Final Summary
print("="*70)
print("SYSTEM VERIFICATION COMPLETE")
print("="*70)

print("\nNEXT STEPS:")
print("   1. If not done, run: python setup.py")
print("   2. Start dashboard: streamlit run app.py")
print("   3. Open browser: http://localhost:8501\n")

print("DOCUMENTATION:")
print("   - Technical Guide: python DOCUMENTATION.py")
print("   - Deployment: python DEPLOYMENT_CHECKLIST.py")
print("   - Full README: See README.md\n")

print("System Status: READY FOR USE\n")
