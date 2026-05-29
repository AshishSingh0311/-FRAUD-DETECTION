"""
Main Initialization and Setup Script
Run this first to set up the entire system
"""
import sys
import io
# Fix Windows encoding issues
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
import pandas as pd
import os
import logging
from datetime import datetime
from database.tables import DatabaseManager
from preprocessing.preprocess import PreprocessingPipeline
from models.train import AdvancedModelTrainer
from utils.config import DB_PATH, DATA_RAW_PATH, DATA_PROCESSED_PATH

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_system():
    """Complete system initialization"""
    
    print("\n" + "="*70)
    print("FINANCIAL FRAUD DETECTION SYSTEM - INITIALIZATION")
    print("="*70 + "\n")
    
    # Step 1: Initialize Database
    print("STEP 1: Initializing Database...")
    print("-" * 70)
    db_manager = DatabaseManager()
    if db_manager.create_all_tables():
        print("Database tables created successfully\n")
    else:
        print("Failed to create database tables\n")
        return False
    
    # Step 2: Load and Process Data
    print("STEP 2: Loading and Processing Data...")
    print("-" * 70)
    
    raw_data_path = os.path.join(DATA_RAW_PATH, "financial_fraud_detection_dataset.csv")
    processed_data_path = os.path.join(DATA_PROCESSED_PATH, "processed_data.csv")
    
    if not os.path.exists(raw_data_path):
        print(f"Raw data file not found: {raw_data_path}\n")
        return False
    
    try:
        pipeline = PreprocessingPipeline()
        processed_df = pipeline.run(raw_data_path, processed_data_path)
        print(f"Data processed: {len(processed_df)} records\n")
    except Exception as e:
        print(f"Data processing failed: {e}\n")
        return False
    
    # Step 3: Train Models
    print("STEP 3: Training Machine Learning Models...")
    print("-" * 70)
    
    try:
        trainer = AdvancedModelTrainer()
        metrics = trainer.train_all_models(processed_df)
        print("\nModel training completed\n")
    except Exception as e:
        print(f"Model training failed: {e}\n")
        return False
    
    # Step 4: Summary
    print("\n" + "="*70)
    print("SYSTEM INITIALIZATION COMPLETE!")
    print("="*70)
    print("\nSummary:")
    print(f"   Database: {DB_PATH}")
    print(f"   Raw Data: {raw_data_path}")
    print(f"   Processed Data: {processed_data_path}")
    print(f"   Total Records: {len(processed_df)}")
    print(f"   Fraud Cases: {processed_df['is_fraud'].sum()}")
    print(f"   Fraud Rate: {processed_df['is_fraud'].sum()/len(processed_df)*100:.2f}%")
    print("\nReady to launch dashboard!")
    print("   Run: streamlit run app.py\n")
    print("="*70 + "\n")
    
    return True


if __name__ == "__main__":
    setup_system()
