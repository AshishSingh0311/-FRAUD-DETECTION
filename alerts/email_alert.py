"""
Email alert system
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from utils.config import EMAIL_SENDER, EMAIL_PASSWORD, SMTP_SERVER, SMTP_PORT

logger = logging.getLogger(__name__)


class EmailAlert:
    """Handle email alerts for fraud detection"""
    
    def __init__(self):
        self.sender = EMAIL_SENDER
        self.password = EMAIL_PASSWORD
        self.smtp_server = SMTP_SERVER
        self.smtp_port = SMTP_PORT
    
    def send_alert(self, recipient, subject, message):
        """Send email alert"""
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender, self.password)
            
            msg = MIMEMultipart()
            msg['From'] = self.sender
            msg['To'] = recipient
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'html'))
            
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Alert sent to {recipient}")
            return True
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return False
    
    def send_fraud_alert(self, recipient, transaction_details):
        """Send fraud detection alert"""
        subject = "🚨 Fraud Alert - Suspicious Transaction Detected"
        
        message = f"""
        <html>
            <body>
                <h2>Fraud Detection Alert</h2>
                <p>A suspicious transaction has been detected:</p>
                <ul>
                    <li><strong>Transaction ID:</strong> {transaction_details.get('transaction_id')}</li>
                    <li><strong>Amount:</strong> ${transaction_details.get('amount')}</li>
                    <li><strong>Fraud Probability:</strong> {transaction_details.get('fraud_probability'):.2%}</li>
                    <li><strong>Timestamp:</strong> {transaction_details.get('timestamp')}</li>
                </ul>
                <p>Please review this transaction immediately.</p>
            </body>
        </html>
        """
        
        return self.send_alert(recipient, subject, message)
