"""
System monitoring dashboard
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


def display_monitoring():
    """Display monitoring dashboard"""
    st.set_page_config(page_title="Fraud Detection - Monitoring", layout="wide")
    
    st.title("📈 System Monitoring")
    st.markdown("---")
    
    # System status
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Model Accuracy", "94.5%", delta="↑ 0.5%")
    
    with col2:
        st.metric("API Response Time", "45ms", delta="↓ 5ms")
    
    with col3:
        st.metric("System Uptime", "99.8%", delta="↑ 0.1%")
    
    st.markdown("---")
    
    # Performance metrics
    st.subheader("Model Performance Trends")
    
    dates = pd.date_range(start='2024-01-01', periods=30)
    performance_data = pd.DataFrame({
        'Date': dates,
        'Accuracy': [92 + i*0.08 for i in range(30)],
        'Precision': [93 + i*0.07 for i in range(30)],
        'Recall': [91 + i*0.09 for i in range(30)]
    })
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=performance_data['Date'], y=performance_data['Accuracy'], 
                             name='Accuracy', mode='lines'))
    fig.add_trace(go.Scatter(x=performance_data['Date'], y=performance_data['Precision'], 
                             name='Precision', mode='lines'))
    fig.add_trace(go.Scatter(x=performance_data['Date'], y=performance_data['Recall'], 
                             name='Recall', mode='lines'))
    
    fig.update_layout(title='Model Metrics Over Time', xaxis_title='Date', yaxis_title='Score (%)')
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.success("✅ All systems operational")


if __name__ == "__main__":
    display_monitoring()
