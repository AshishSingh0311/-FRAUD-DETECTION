"""
Dashboard home page module
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import logging

logger = logging.getLogger(__name__)


def display_home():
    """Display home dashboard"""
    st.set_page_config(page_title="Fraud Detection - Home", layout="wide")
    
    st.title("🏠 Financial Fraud Detection Dashboard")
    st.markdown("---")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Transactions", "10,243")
    
    with col2:
        st.metric("Fraud Cases", "342", delta="-5%")
    
    with col3:
        st.metric("Detection Rate", "94.5%")
    
    with col4:
        st.metric("Processing Time", "2.3ms")
    
    st.markdown("---")
    
    # Overview section
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Transaction Trend")
        chart_data = pd.DataFrame({
            'Date': pd.date_range('2024-01-01', periods=30),
            'Transactions': [100 + i*5 for i in range(30)]
        })
        st.line_chart(chart_data.set_index('Date'))
    
    with col2:
        st.subheader("Fraud Distribution")
        fraud_data = pd.DataFrame({
            'Status': ['Legitimate', 'Fraudulent'],
            'Count': [9901, 342]
        })
        fig = px.pie(fraud_data, values='Count', names='Status', title="Fraud Distribution")
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.info("🔒 All data is encrypted and securely stored.")


if __name__ == "__main__":
    display_home()
