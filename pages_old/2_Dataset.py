"""
Dataset page - Streamlit multi-page app
"""
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Fraud Detection - Dataset", layout="wide")

st.title("📊 Dataset Management")

st.markdown("""
### Dataset Upload and Management
Upload your financial transaction dataset for analysis and fraud detection.
""")

# File uploader
uploaded_file = st.file_uploader("Choose a CSV file", type="csv")

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    
    st.success("File uploaded successfully!")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Records", len(df))
    with col2:
        st.metric("Total Features", len(df.columns))
    with col3:
        st.metric("Missing Values", df.isnull().sum().sum())
    
    st.subheader("Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)
    
    st.subheader("Dataset Statistics")
    st.dataframe(df.describe(), use_container_width=True)
else:
    st.info("Please upload a CSV file to proceed")
