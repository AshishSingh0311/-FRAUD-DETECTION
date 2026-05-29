"""
Enhanced Database Tables with All Required Schemas
"""
import sqlite3
import logging
from datetime import datetime
from utils.config import DB_PATH

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manage all database operations"""
    
    def __init__(self):
        self.db_path = DB_PATH
    
    def get_connection(self):
        """Get database connection"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return None
    
    def create_all_tables(self):
        """Create all required tables"""
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        
        try:
            # Transactions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    transaction_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    amount REAL NOT NULL,
                    location TEXT,
                    device_type TEXT,
                    merchant_category TEXT,
                    payment_method TEXT,
                    international BOOLEAN DEFAULT 0,
                    account_age INTEGER,
                    avg_spend REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    is_fraud INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Predictions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_id TEXT NOT NULL,
                    fraud_probability REAL,
                    risk_score REAL,
                    prediction INTEGER,
                    model_used TEXT,
                    rf_score REAL,
                    xgb_score REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(transaction_id) REFERENCES transactions(transaction_id)
                )
            ''')
            
            # Alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_id TEXT NOT NULL,
                    alert_type TEXT,
                    alert_message TEXT,
                    severity_level TEXT,
                    status TEXT DEFAULT 'ACTIVE',
                    email_sent INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(transaction_id) REFERENCES transactions(transaction_id)
                )
            ''')
            
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    email TEXT UNIQUE,
                    country TEXT,
                    total_transactions INTEGER DEFAULT 0,
                    fraud_cases INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Analytics table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analytics (
                    analytics_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE,
                    total_transactions INTEGER,
                    fraud_transactions INTEGER,
                    genuine_transactions INTEGER,
                    fraud_percentage REAL,
                    avg_fraud_score REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            logger.info("All tables created successfully")
            return True
        except Exception as e:
            logger.error(f"Error creating tables: {e}")
            return False
        finally:
            conn.close()
    
    def insert_transaction(self, transaction_data):
        """Insert transaction"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO transactions 
                (transaction_id, customer_id, amount, location, device_type, 
                 merchant_category, payment_method, international, account_age, avg_spend)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', transaction_data)
            conn.commit()
            logger.info("Transaction inserted")
            return True
        except Exception as e:
            logger.error(f"Insert error: {e}")
            return False
        finally:
            conn.close()
    
    def get_transactions(self, limit=100):
        """Get transactions"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM transactions 
                ORDER BY timestamp DESC LIMIT ?
            ''', (limit,))
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Query error: {e}")
            return None
        finally:
            conn.close()
    
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT COUNT(*) FROM transactions')
            total_transactions = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM transactions WHERE is_fraud = 1')
            fraud_transactions = cursor.fetchone()[0]
            
            genuine = total_transactions - fraud_transactions
            fraud_percentage = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
            
            cursor.execute('SELECT AVG(amount) FROM transactions')
            avg_amount = cursor.fetchone()[0] or 0
            
            cursor.execute('''
                SELECT COUNT(*) FROM predictions 
                WHERE fraud_probability > 0.8
            ''')
            high_risk = cursor.fetchone()[0]
            
            return {
                'total_transactions': total_transactions,
                'fraud_transactions': fraud_transactions,
                'genuine_transactions': genuine,
                'fraud_percentage': fraud_percentage,
                'avg_amount': avg_amount,
                'high_risk_transactions': high_risk
            }
        except Exception as e:
            logger.error(f"Stats error: {e}")
            return None
        finally:
            conn.close()
    
    def get_fraud_by_merchant(self):
        """Get fraud statistics by merchant"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT merchant_category, COUNT(*) as count, 
                       SUM(is_fraud) as fraud_count
                FROM transactions
                GROUP BY merchant_category
                ORDER BY fraud_count DESC
            ''')
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Query error: {e}")
            return None
        finally:
            conn.close()
    
    def get_fraud_by_location(self):
        """Get fraud statistics by location"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT location, COUNT(*) as count, 
                       SUM(is_fraud) as fraud_count
                FROM transactions
                GROUP BY location
                ORDER BY fraud_count DESC
                LIMIT 10
            ''')
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Query error: {e}")
            return None
        finally:
            conn.close()
    
    def get_recent_alerts(self, limit=50):
        """Get recent alerts"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT a.*, t.amount, t.location 
                FROM alerts a
                JOIN transactions t ON a.transaction_id = t.transaction_id
                ORDER BY a.created_at DESC
                LIMIT ?
            ''', (limit,))
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Query error: {e}")
            return None
        finally:
            conn.close()
    
    def save_prediction(self, prediction_data):
        """Save prediction"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO predictions
                (transaction_id, fraud_probability, risk_score, prediction, model_used, rf_score, xgb_score)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', prediction_data)
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Save error: {e}")
            return False
        finally:
            conn.close()
    
    def save_alert(self, alert_data):
        """Save alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO alerts
                (transaction_id, alert_type, alert_message, severity_level)
                VALUES (?, ?, ?, ?)
            ''', alert_data)
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Save error: {e}")
            return False
        finally:
            conn.close()
