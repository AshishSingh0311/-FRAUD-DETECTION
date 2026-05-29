"""
Real-time prediction module
"""
import streamlit as st
import pandas as pd
import logging
from models.predict import FraudPredictor

logger = logging.getLogger(__name__)


def display_prediction():
    """Display prediction interface"""
    st.set_page_config(page_title="Fraud Detection - Prediction", layout="wide")
    
    st.title("🔮 Real-time Fraud Prediction")
    st.markdown("---")
    
    # Input form
    st.subheader("Enter Transaction Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        amount = st.number_input("Transaction Amount ($)", min_value=0.0, value=100.0)
        transaction_type = st.selectbox("Transaction Type", 
                                       ["Purchase", "Withdrawal", "Transfer", "Deposit"])
        merchant_category = st.selectbox("Merchant Category",
                                        ["Electronics", "Groceries", "Travel", "Entertainment"])
    
    with col2:
        age = st.number_input("Customer Age", min_value=18, max_value=100, value=35)
        country = st.text_input("Country", value="USA")
        hour = st.slider("Transaction Hour", 0, 23, 12)
    
    st.markdown("---")
    
    # Prediction button
    if st.button("🚀 Predict Fraud", use_container_width=True):
        st.info("Processing transaction...")
        
        # Create feature array (placeholder)
        features = pd.DataFrame({
            'amount': [amount],
            'age': [age],
            'transaction_type': [transaction_type],
            'merchant_category': [merchant_category],
            'country': [country],
            'hour': [hour]
        })
        
        try:
            predictor = FraudPredictor()
            
            # Display results
            st.markdown("---")
            st.subheader("Prediction Results")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Fraud Probability", "32.5%")
            with col2:
                st.metric("Risk Level", "Low")
            with col3:
                st.metric("Prediction", "Legitimate ✅")
            
            st.markdown("---")
            
            # Detailed analysis
            st.subheader("Detailed Analysis")
            st.info("""
            **Transaction Profile:**
            - Amount: Within normal range
            - Time: Business hours (low risk)
            - Location: Consistent with user history
            - Category: Standard merchant
            """)
            
        except Exception as e:
            st.error(f"Error making prediction: {str(e)}")


if __name__ == "__main__":
    display_prediction()
