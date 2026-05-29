"""
Real-Time Streaming Simulation for Fraud Detection
Simulates Kafka/PySpark streaming with transaction alerts
"""
import sys
import io
# Fix Windows encoding issues
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
import pandas as pd
import numpy as np
import logging
import time
import random
from datetime import datetime
from pathlib import Path
from models.predict import EnhancedFraudPredictor
from database.tables import DatabaseManager
from utils.config import DATA_RAW_PATH

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StreamingSimulation:
    """Simulates real-time transaction streaming and fraud detection"""
    
    def __init__(self):
        self.predictor = EnhancedFraudPredictor()
        self.db = DatabaseManager()
        
        # Load sample data for simulation
        self.sample_data = None
        raw_data = DATA_RAW_PATH / "financial_fraud_detection_dataset.csv"
        if raw_data.exists():
            self.sample_data = pd.read_csv(raw_data)
            logger.info(f"✅ Loaded {len(self.sample_data)} records for simulation")
        
        # Transaction generators
        self.merchant_categories = [
            'Electronics', 'Retail', 'Travel', 'Gaming', 'Food', 
            'Entertainment', 'Healthcare', 'Education'
        ]
        self.payment_methods = ['Credit Card', 'Debit Card', 'UPI', 'Net Banking', 'Cash']
        self.device_types = ['Mobile', 'Desktop', 'Tablet', 'Other']
        self.locations = ['Mumbai', 'Delhi', 'Bangalore', 'Pune', 'Hyderabad', 'Chennai']
    
    def generate_transaction(self):
        """Generate a simulated transaction"""
        transaction_id = f"TXN{random.randint(100000, 999999)}"
        customer_id = f"CUST{random.randint(1000, 9999)}"
        amount = round(random.uniform(10.0, 10000.0), 2)
        merchant = random.choice(self.merchant_categories)
        payment = random.choice(self.payment_methods)
        device = random.choice(self.device_types)
        location = random.choice(self.locations)
        international = random.choice([0, 0, 0, 0, 1])  # 20% international
        account_age = random.randint(1, 3650)
        avg_spend = round(random.uniform(50.0, 5000.0), 2)
        timestamp = datetime.now()
        
        # Occasionally generate suspicious transactions
        if random.random() < 0.15:  # 15% chance of fraud-like transaction
            amount *= 3
            merchant = random.choice(['Gaming', 'Electronics'])
        
        return {
            'transaction_id': transaction_id,
            'customer_id': customer_id,
            'amount': amount,
            'merchant_category': merchant,
            'payment_method': payment,
            'device_type': device,
            'location': location,
            'international': international,
            'account_age': account_age,
            'avg_spend': avg_spend,
            'timestamp': timestamp
        }
    
    def process_transaction(self, transaction):
        """Process a single transaction through the fraud detection system"""
        logger.info(f"\n🔄 Processing transaction: {transaction['transaction_id']}")
        
        # Save to database first
        try:
            self.db.insert_transaction((
                transaction['transaction_id'],
                transaction['customer_id'],
                transaction['amount'],
                transaction['location'],
                transaction['device_type'],
                transaction['merchant_category'],
                transaction['payment_method'],
                transaction['international'],
                transaction['account_age'],
                transaction['avg_spend']
            ))
            logger.info(f"✅ Transaction saved to database")
        except Exception as e:
            logger.error(f"❌ Error saving transaction: {e}")
        
        # Make prediction
        prediction = self.predictor.predict_with_ensemble(transaction)
        
        if prediction:
            logger.info(f"📊 Prediction results:")
            logger.info(f"   Fraud Probability: {prediction['fraud_probability']:.2%}")
            logger.info(f"   Risk Score: {prediction['risk_score']:.1f}")
            logger.info(f"   Risk Level: {prediction['risk_level']}")
            logger.info(f"   Recommendation: {prediction['recommendation']}")
            
            # Save prediction
            try:
                self.db.save_prediction((
                    transaction['transaction_id'],
                    prediction['fraud_probability'],
                    prediction['risk_score'],
                    prediction['is_fraud'],
                    'Ensemble',
                    prediction['all_predictions'].get('random_forest', 0),
                    prediction['all_predictions'].get('xgboost', 0)
                ))
            except Exception as e:
                logger.error(f"❌ Error saving prediction: {e}")
            
            # Generate alert if high risk
            if prediction['risk_score'] >= 80:
                alert_msg = f"High-risk transaction detected! Amount: ${transaction['amount']:.2f}, Merchant: {transaction['merchant_category']}"
                logger.warning(f"🚨 ALERT: {alert_msg}")
                
                try:
                    self.db.save_alert((
                        transaction['transaction_id'],
                        'HIGH_RISK',
                        alert_msg,
                        'HIGH'
                    ))
                except Exception as e:
                    logger.error(f"❌ Error saving alert: {e}")
        
        return prediction
    
    def run_simulation(self, num_transactions=10, delay=1.0):
        """Run the streaming simulation"""
        print("\n" + "="*70)
        print("🚀 Starting Real-Time Fraud Detection Streaming Simulation")
        print("="*70 + "\n")
        
        logger.info(f"📊 Simulating {num_transactions} transactions...")
        
        for i in range(num_transactions):
            print(f"\n--- Transaction {i+1}/{num_transactions} ---")
            
            # Generate transaction
            transaction = self.generate_transaction()
            print(f"💰 Amount: ${transaction['amount']:.2f}")
            print(f"🏪 Merchant: {transaction['merchant_category']}")
            print(f"📍 Location: {transaction['location']}")
            
            # Process transaction
            self.process_transaction(transaction)
            
            # Add delay to simulate real-time
            if i < num_transactions - 1:
                time.sleep(delay)
        
        print("\n" + "="*70)
        print("✅ Streaming Simulation Complete!")
        print("="*70 + "\n")


if __name__ == "__main__":
    import sys
    
    num_tx = 10
    if len(sys.argv) > 1:
        num_tx = int(sys.argv[1])
    
    sim = StreamingSimulation()
    sim.run_simulation(num_transactions=num_tx)
