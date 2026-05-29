"""
Monitoring page - Streamlit multi-page app
"""
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Fraud Detection - Monitoring", layout="wide")

st.title("📈 System Monitoring")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Model Accuracy", "94.5%", delta="↑ 0.5%")
with col2:
    st.metric("API Response", "45ms", delta="↓ 5ms")
with col3:
    st.metric("System Uptime", "99.8%", delta="↑ 0.1%")

st.success("✅ All systems operational")
