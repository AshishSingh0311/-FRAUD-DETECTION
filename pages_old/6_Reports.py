"""
Reports page - Streamlit multi-page app
"""
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Fraud Detection - Reports", layout="wide")

st.title("📋 Reports")

report_type = st.selectbox("Report Type", ["Daily", "Weekly", "Monthly"])

# Sample report data
data = pd.DataFrame({
    'Date': pd.date_range('2024-01-01', periods=7),
    'Total_Transactions': [1000 + i*50 for i in range(7)],
    'Fraudulent': [30 + i for i in range(7)],
    'Fraud_Rate': [3.0 + i*0.2 for i in range(7)]
})

st.dataframe(data, use_container_width=True)

if st.button("Download as CSV"):
    csv = data.to_csv(index=False)
    st.download_button("Click to download", csv, "report.csv", "text/csv")
