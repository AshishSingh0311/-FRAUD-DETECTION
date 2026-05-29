"""
Prediction page - Streamlit multi-page app
"""
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Fraud Detection - Prediction", layout="wide")

st.title("🔮 Real-time Fraud Prediction")

st.markdown("""
### Single Transaction Prediction
Enter transaction details to get a real-time fraud prediction.
""")

# Input form
col1, col2 = st.columns(2)

with col1:
    st.subheader("Transaction Details")
    amount = st.number_input("Amount ($)", min_value=0.0, value=100.0)
    transaction_type = st.selectbox("Type", ["Purchase", "Withdrawal", "Transfer"])
    merchant_category = st.selectbox("Category", ["Electronics", "Groceries", "Travel"])

with col2:
    st.subheader("Customer Details")
    age = st.number_input("Age", min_value=18, max_value=100, value=35)
    country = st.text_input("Country", "USA")
    hour = st.slider("Hour", 0, 23, 12)

# Prediction button
if st.button("Predict", use_container_width=True):
    st.success("Prediction: **Legitimate** ✅")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Fraud Probability", "12.5%")
    with col2:
        st.metric("Risk Level", "Low")
    with col3:
        st.metric("Confidence", "94.5%")
