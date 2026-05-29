"""
Home page - Streamlit multi-page app
"""
import streamlit as st

st.set_page_config(page_title="Fraud Detection - Home", layout="wide")

st.title("🏠 Welcome to Financial Fraud Detection System")

st.markdown("""
## Overview
This is an advanced fraud detection system that uses machine learning to identify
potentially fraudulent transactions in real-time.

### Key Features:
- 🤖 **ML Models**: Random Forest and XGBoost ensemble
- 📊 **Real-time Analytics**: Live monitoring dashboard
- 🔔 **Alerts**: Instant email notifications for suspicious activity
- 📈 **Reports**: Comprehensive fraud analysis reports
- 🔒 **Security**: Encrypted data storage

### Navigation:
Use the sidebar to navigate through different sections of the application.
""")

st.markdown("---")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Model Accuracy", "94.5%")
with col2:
    st.metric("Fraud Cases", "342")
with col3:
    st.metric("Detection Rate", "94.5%")
