"""
Analytics page - Streamlit multi-page app
"""
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Fraud Detection - Analytics", layout="wide")

st.title("📊 Analytics Dashboard")

# Sample data
data = pd.DataFrame({
    'Hour': range(24),
    'Transactions': [50 + i*10 for i in range(24)],
    'Fraud': [2 + i for i in range(24)]
})

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(data, x='Hour', y='Transactions', title='Transactions per Hour')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.line(data, x='Hour', y='Fraud', title='Fraud Cases per Hour')
    st.plotly_chart(fig, use_container_width=True)
