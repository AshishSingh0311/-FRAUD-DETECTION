"""
Analytics dashboard module
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import logging

logger = logging.getLogger(__name__)


def display_analytics():
    """Display analytics dashboard"""
    st.set_page_config(page_title="Fraud Detection - Analytics", layout="wide")
    
    st.title("📊 Analytics Dashboard")
    st.markdown("---")
    
    # Create sample data
    df = pd.DataFrame({
        'Hour': range(24),
        'Transactions': [50 + i*10 for i in range(24)],
        'Fraud_Count': [2 + i for i in range(24)]
    })
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Hourly Transaction Volume")
        fig = px.bar(df, x='Hour', y='Transactions', title="Transactions per Hour")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Fraud Cases by Hour")
        fig = px.line(df, x='Hour', y='Fraud_Count', title="Fraud Cases per Hour")
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Category analysis
    st.subheader("Fraud by Category")
    category_data = pd.DataFrame({
        'Category': ['Electronics', 'Groceries', 'Travel', 'Entertainment', 'Other'],
        'Fraud_Percentage': [5.2, 1.3, 8.7, 3.1, 2.4]
    })
    
    fig = px.bar(category_data, x='Category', y='Fraud_Percentage', 
                 title="Fraud Rate by Merchant Category")
    st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    display_analytics()
