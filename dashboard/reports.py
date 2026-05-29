"""
Reports generation module
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


def display_reports():
    """Display reports dashboard"""
    st.set_page_config(page_title="Fraud Detection - Reports", layout="wide")
    
    st.title("📋 Reports")
    st.markdown("---")
    
    # Report selection
    report_type = st.selectbox(
        "Select Report Type",
        ["Daily Summary", "Weekly Summary", "Monthly Analysis", "Custom Date Range"]
    )
    
    if report_type == "Custom Date Range":
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=7))
        with col2:
            end_date = st.date_input("End Date", value=datetime.now())
    
    st.markdown("---")
    
    # Sample report data
    report_data = pd.DataFrame({
        'Date': pd.date_range(start='2024-01-01', periods=7),
        'Total_Transactions': [1000, 1050, 980, 1100, 1020, 1150, 1080],
        'Fraudulent_Transactions': [30, 35, 28, 38, 32, 40, 35],
        'Fraud_Percentage': [3.0, 3.33, 2.86, 3.45, 3.14, 3.48, 3.24]
    })
    
    st.subheader(f"{report_type} Report")
    st.dataframe(report_data, use_container_width=True)
    
    # Summary statistics
    st.markdown("---")
    st.subheader("Summary Statistics")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Transactions", report_data['Total_Transactions'].sum())
    with col2:
        st.metric("Total Fraud Cases", report_data['Fraudulent_Transactions'].sum())
    with col3:
        st.metric("Average Fraud Rate", f"{report_data['Fraud_Percentage'].mean():.2f}%")
    
    # Download option
    st.markdown("---")
    if st.button("📥 Download Report as CSV"):
        csv = report_data.to_csv(index=False)
        st.download_button("Click here to download", csv, "report.csv", "text/csv")


if __name__ == "__main__":
    display_reports()
