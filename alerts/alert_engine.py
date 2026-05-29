"""
Alert engine for fraud detection
"""
import logging
from datetime import datetime
from .email_alert import EmailAlert
from database.db import Database
from utils.config import DB_PATH, HIGH_RISK_THRESHOLD

logger = logging.getLogger(__name__)


class AlertEngine:
    """Manage alerts for detected fraud"""
    
    def __init__(self):
        self.email_alert = EmailAlert()
        self.db = Database(DB_PATH)
    
    def create_alert(self, transaction_id, alert_type, alert_message, severity_level):
        """Create and store alert in database"""
        try:
            self.db.connect()
            query = '''
                INSERT INTO alerts (transaction_id, alert_type, alert_message, severity_level)
                VALUES (?, ?, ?, ?)
            '''
            params = (transaction_id, alert_type, alert_message, severity_level)
            self.db.insert_record(query, params)
            logger.info(f"Alert created for transaction {transaction_id}")
            return True
        except Exception as e:
            logger.error(f"Error creating alert: {str(e)}")
            return False
        finally:
            self.db.disconnect()
    
    def trigger_alert(self, transaction_details, fraud_probability, user_email=None):
        """Trigger alert if fraud is detected"""
        logger.info(f"Processing alert for transaction {transaction_details.get('transaction_id')}")
        
        transaction_id = transaction_details.get('transaction_id')
        alert_type = 'HIGH_RISK' if fraud_probability > HIGH_RISK_THRESHOLD else 'MEDIUM_RISK'
        severity_level = 'HIGH' if fraud_probability > HIGH_RISK_THRESHOLD else 'MEDIUM'
        
        alert_message = f"Fraud probability: {fraud_probability:.2%}"
        
        # Create alert in database
        self.create_alert(transaction_id, alert_type, alert_message, severity_level)
        
        # Send email alert if email provided
        if user_email and fraud_probability > HIGH_RISK_THRESHOLD:
            transaction_details['fraud_probability'] = fraud_probability
            self.email_alert.send_fraud_alert(user_email, transaction_details)
    
    def get_alerts(self, limit=100):
        """Retrieve recent alerts"""
        try:
            self.db.connect()
            query = f'SELECT * FROM alerts ORDER BY created_at DESC LIMIT {limit}'
            alerts = self.db.execute_query(query)
            logger.info(f"Retrieved {len(alerts) if alerts else 0} alerts")
            return alerts
        except Exception as e:
            logger.error(f"Error retrieving alerts: {str(e)}")
            return None
        finally:
            self.db.disconnect()
