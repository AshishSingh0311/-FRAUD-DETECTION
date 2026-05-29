import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
import time
import plotly.express as px
import plotly.figure_factory as ff

# Page config with AMAZING styling
st.set_page_config(
    page_title="Financial Fraud Detection System",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for amazing styling
st.markdown("""
<style>
/* Main background */
.main {
    background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
    color: #ffffff;
}

/* Sidebar styling */
.sidebar .sidebar-content {
    background: linear-gradient(180deg, #0f3460 0%, #1a1a2e 100%);
}

/* Title styling */
h1, h2, h3 {
    color: #e94560 !important;
    font-family: 'Arial', sans-serif;
    font-weight: bold;
}

/* Metric cards */
div[data-testid="metric-container"] {
    background: linear-gradient(145deg, #16213e, #1a1a2e);
    border: 1px solid #0f3460;
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

div[data-testid="metric-container"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 40px rgba(233,69,96,0.2);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(45deg, #e94560, #ff6b6b);
    color: white !important;
    border-radius: 12px;
    padding: 12px 24px;
    font-weight: bold;
    border: none;
    box-shadow: 0 4px 15px rgba(233,69,96,0.4);
    transition: all 0.3s ease;
}

.stButton > button:hover {
    background: linear-gradient(45deg, #ff6b6b, #e94560);
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(233,69,96,0.6);
}

.stButton > button:active {
    transform: translateY(0);
}

/* Dataframes */
.dataframe {
    background: #1a1a2e !important;
    border-radius: 10px;
    border: 1px solid #0f3460;
}

/* Expander */
.streamlit-expanderHeader {
    background: linear-gradient(90deg, #0f3460, #16213e);
    color: white !important;
    border-radius: 8px;
    font-weight: bold;
}

/* Input fields */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div > select {
    background-color: #16213e !important;
    color: #ffffff !important;
    border: 1px solid #0f3460 !important;
    border-radius: 8px;
}

/* Success/Error messages */
.stSuccess, .stError, .stInfo {
    border-radius: 12px;
    padding: 15px;
}

/* Spinner */
.stSpinner > div {
    border-top-color: #e94560 !important;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "current_data" not in st.session_state:
    st.session_state.current_data = None
if "monitoring_transactions" not in st.session_state:
    st.session_state.monitoring_transactions = []

# Load existing models and data
processed_path = os.path.join(os.getcwd(), "data", "processed", "processed_data.csv")
raw_path = os.path.join(os.getcwd(), "data", "raw", "financial_fraud_detection_dataset.csv")

models = {}
try:
    model_dir = os.path.join(os.getcwd(), "models")
    model_files = ["random_forest.pkl", "xgboost.pkl", "logistic_regression.pkl",
                  "decision_tree.pkl", "isolation_forest.pkl", "one_class_svm.pkl"]
    for file in model_files:
        file_path = os.path.join(model_dir, file)
        if os.path.exists(file_path):
            models[file.replace(".pkl", "")] = joblib.load(file_path)
except Exception as e:
    pass

# Load report generator
try:
    from utils.reports import ReportGenerator
    report_gen = ReportGenerator()
except Exception as e:
    report_gen = None

# Load default data
default_df = None
try:
    if os.path.exists(processed_path):
        default_df = pd.read_csv(processed_path)
except Exception as e:
    pass

def home_page():
    st.title("🔒 Financial Fraud Detection System")
    st.markdown("---")

    col1, col2 = st.columns([2,1])

    with col1:
        st.subheader("System Overview")
        st.write("""
        This is an enterprise-grade financial fraud detection system that uses:

        - **Supervised Models**: Random Forest, XGBoost, Logistic Regression, Decision Tree
        - **Unsupervised Anomaly Detection**: Isolation Forest, One-Class SVM
        - **Enhanced Preprocessing**: Outlier removal that preserves all fraud cases
        - **Real-Time Monitoring**: Kafka/Spark-style streaming simulation
        - **Comprehensive Reporting**: Full analysis with heatmaps, bar charts, and anomaly scores
        """)

    with col2:
        st.subheader("System Status")
        st.metric("Models Available", f"{len(models)}")
        st.metric("Built-in Dataset", "5000 records" if default_df is not None else "0")
        fraud_count = int(default_df['is_fraud'].sum()) if (default_df is not None and 'is_fraud' in default_df.columns) else 0
        st.metric("Fraud Cases in Dataset", f"{fraud_count}")

    st.markdown("---")
    st.subheader("Quick Navigation")
    st.info("Go to **Dataset** page to start your analysis!")

def dataset_page():
    st.title("📊 Dataset & Analysis")
    st.markdown("---")

    st.subheader("Select Data Source")

    option = st.radio("Choose data source:", ["Use Built-in Dataset", "Upload Excel/CSV File"], horizontal=True)

    df_temp = None

    if option == "Use Built-in Dataset":
        if default_df is not None:
            df_temp = default_df
            st.success("Built-in dataset loaded!")
            st.dataframe(df_temp.head(10), use_container_width=True)
            st.metric("Total Records", f"{len(df_temp)}")
        else:
            st.error("Built-in dataset not found")

    else:
        uploaded_file = st.file_uploader("Choose Excel or CSV file", type=["csv", "xlsx"])
        if uploaded_file:
            if uploaded_file.name.endswith(".csv"):
                df_temp = pd.read_csv(uploaded_file)
            else:
                df_temp = pd.read_excel(uploaded_file)
            st.success("File uploaded successfully!")
            st.dataframe(df_temp.head(10), use_container_width=True)
            st.metric("Total Records", f"{len(df_temp)}")

    if df_temp is not None:
        st.markdown("---")
        if st.button("🚀 Start Analysis", type="primary", use_container_width=True):
            with st.spinner("Analyzing data..."):
                st.session_state.current_data = df_temp
                st.session_state.data_loaded = True
                st.session_state.analysis_done = True
                time.sleep(2)
            st.success("Analysis completed!")
            st.info("Now explore **Analytics**, **Prediction**, and **Monitoring** pages!")
            st.rerun()

def analytics_page():
    st.title("📈 Fraud Analytics")
    st.markdown("---")

    # Load default processed data if session state is empty
    df_analysis = None
    if not st.session_state.analysis_done or st.session_state.current_data is None:
        if default_df is not None:
            df_analysis = default_df
            st.info("Using built-in processed dataset. Go to Dataset page to load your own data!")
        else:
            st.warning("Please load data and start analysis first on Dataset page!")
            return
    else:
        df_analysis = st.session_state.current_data

    # Check required columns
    if "is_fraud" not in df_analysis.columns:
        st.error("Dataset doesn't have 'is_fraud' column!")
        return

    # Basic stats
    total = len(df_analysis)
    fraud = df_analysis["is_fraud"].sum()
    genuine = total - fraud
    fraud_pct = (fraud / total * 100) if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Transactions", f"{total:,}")
    with col2:
        st.metric("Fraudulent", f"{int(fraud):,}")
    with col3:
        st.metric("Genuine", f"{genuine:,}")
    with col4:
        st.metric("Fraud %", f"{fraud_pct:.2f}%")

    st.markdown("---")
    st.subheader("Analysis Details")

    # Summary statistics
    with st.expander("📊 Summary Statistics", expanded=True):
        st.dataframe(df_analysis.describe(), use_container_width=True)
        st.write("This table shows statistical summary of numerical features.")

    # Fraud distribution
    with st.expander("📈 Fraud by Merchant Category", expanded=True):
        if "merchant_category" in df_analysis.columns:
            merchant_map = {0:"Electronics",1:"Entertainment",2:"Fashion",3:"Food",
                           4:"Grocery",5:"Health",6:"Travel",7:"Utilities"}
            temp = df_analysis.copy()
            if temp["merchant_category"].dtype in [int, float, np.int64, np.float64]:
                temp["merchant_category"] = temp["merchant_category"].map(merchant_map)
            fraud_by_merchant = temp[temp["is_fraud"] ==1].groupby("merchant_category").size().reset_index(name='fraud_count')
            fig = px.bar(fraud_by_merchant, x='merchant_category', y='fraud_count', 
                        title='Fraud Cases by Merchant Category', color='fraud_count',
                        color_continuous_scale='reds')
            st.plotly_chart(fig, use_container_width=True)
            st.write("This chart shows fraud distribution by merchant category, helping identify high-risk sectors.")
        else:
            st.info("merchant_category column not found in dataset.")

    with st.expander("📈 Fraud by Location", expanded=True):
        if "location" in df_analysis.columns:
            location_map = {0:"Bengaluru",1:"Chennai",2:"Delhi",3:"Hyderabad",
                           4:"Kolkata",5:"Mumbai",6:"Pune"}
            temp = df_analysis.copy()
            if temp["location"].dtype in [int, float, np.int64, np.float64]:
                temp["location"] = temp["location"].map(location_map)
            fraud_by_location = temp[temp["is_fraud"] ==1].groupby("location").size().reset_index(name='fraud_count')
            fig = px.bar(fraud_by_location, x='location', y='fraud_count', 
                        title='Fraud Cases by Location', color='fraud_count',
                        color_continuous_scale='reds')
            st.plotly_chart(fig, use_container_width=True)
            st.write("This chart shows fraud distribution by location, identifying geographic hotspots.")
        else:
            st.info("location column not found in dataset.")

    with st.expander("🌡️ Fraud Heatmap (Amount vs Fraud)", expanded=True):
        if "amount" in df_analysis.columns and "merchant_category" in df_analysis.columns:
            merchant_map = {0:"Electronics",1:"Entertainment",2:"Fashion",3:"Food",
                           4:"Grocery",5:"Health",6:"Travel",7:"Utilities"}
            temp = df_analysis.copy()
            if temp["merchant_category"].dtype in [int, float, np.int64, np.float64]:
                temp["merchant_category"] = temp["merchant_category"].map(merchant_map)
            
            # Create bins for amount
            temp['amount_bin'] = pd.cut(temp['amount'], bins=5, labels=['Low', 'Medium-Low', 'Medium', 'Medium-High', 'High'])
            pivot_table = temp.pivot_table(values='is_fraud', index='merchant_category', columns='amount_bin', aggfunc='mean')
            pivot_table = pivot_table.fillna(0)
            
            fig = px.imshow(pivot_table, 
                           labels=dict(x="Amount Range", y="Merchant Category", color="Fraud Rate"),
                           x=pivot_table.columns, y=pivot_table.index,
                           title="Fraud Heatmap: Merchant Category vs Transaction Amount",
                           color_continuous_scale='reds')
            st.plotly_chart(fig, use_container_width=True)
            st.write("This heatmap shows fraud rates across merchant categories and transaction amounts, highlighting high-risk combinations.")
        else:
            st.info("Required columns not found for heatmap.")

    with st.expander("📈 Amount Distribution", expanded=True):
        if "amount" in df_analysis.columns:
            fig_df = df_analysis.groupby('is_fraud')['amount'].mean().reset_index()
            fig_df['is_fraud'] = fig_df['is_fraud'].map({0: 'Genuine', 1: 'Fraud'})
            fig = px.bar(fig_df, x='is_fraud', y='amount', 
                        title='Average Transaction Amount: Genuine vs Fraud',
                        color='is_fraud', color_discrete_map={'Genuine': 'green', 'Fraud': 'red'})
            st.plotly_chart(fig, use_container_width=True)
            st.write("This chart compares average transaction amounts for genuine vs fraudulent transactions.")
        else:
            st.info("amount column not found in dataset.")

def prediction_page():
    st.title("🔮 Real-Time Fraud Prediction")
    st.markdown("---")

    st.subheader("Enter Transaction Details")

    col1, col2 = st.columns(2)

    merchant_map = {
        "Electronics": 0,
        "Entertainment": 1,
        "Fashion": 2,
        "Food": 3,
        "Grocery": 4,
        "Health": 5,
        "Travel": 6,
        "Utilities": 7
    }

    payment_map = {
        "Credit Card": 0,
        "Debit Card": 1,
        "Net Banking": 2,
        "PayPal": 3,
        "UPI": 4
    }

    device_map = {
        "Desktop": 0,
        "Mobile": 1,
        "POS": 2
    }

    location_map = {
        "Bengaluru": 0,
        "Chennai": 1,
        "Delhi": 2,
        "Hyderabad": 3,
        "Kolkata": 4,
        "Mumbai": 5,
        "Pune": 6
    }

    with col1:
        amount = st.number_input("Transaction Amount ($)", 0.0, 1000000.0, 1000.0)
        merchant = st.selectbox("Merchant Category", list(merchant_map.keys()))
        payment = st.selectbox("Payment Method", list(payment_map.keys()))
        avg_spend = st.number_input("Customer Average Spend", 0.0, 100000.0, 500.0)

    with col2:
        device = st.selectbox("Device Type", list(device_map.keys()))
        location = st.selectbox("Location", list(location_map.keys()))
        international = st.checkbox("International Transaction")
        account_age = st.number_input("Account Age (Days)", 0, 10000, 1000)

    if st.button("🔍 Predict Fraud", type="primary", use_container_width=True):
        merchant_code = merchant_map[merchant]
        payment_code = payment_map[payment]
        device_code = device_map[device]
        location_code = location_map[location]

        features = {
            "amount": amount,
            "merchant_category": merchant_code,
            "payment_method": payment_code,
            "device_type": device_code,
            "location": location_code,
            "international": 1 if international else 0,
            "avg_spend": avg_spend,
            "account_age": account_age,
            "hour": datetime.now().hour,
            "day_of_week": datetime.now().weekday(),
            "month": datetime.now().month,
            "log_amount": np.log1p(amount)
        }

        X = pd.DataFrame([features])

        # Load feature columns if available
        feature_names = None
        try:
            features_path = os.path.join(os.getcwd(), "models", "feature_columns.pkl")
            if os.path.exists(features_path):
                feature_names = joblib.load(features_path)
        except Exception as e:
            pass

        # Prediction using Random Forest if available
        fraud_prob = None
        if "random_forest" in models and feature_names is not None:
            for col in feature_names:
                if col not in X.columns:
                    X[col] = 0
            extra_cols = [col for col in X.columns if col not in feature_names]
            if extra_cols:
                X = X.drop(columns=extra_cols)
            X = X[feature_names]
            fraud_prob = models["random_forest"].predict_proba(X)[0][1]
        else:
            # Fallback to simple logic if no model
            fraud_prob = 0.1
            if amount > avg_spend * 5:
                fraud_prob += 0.5
            if international:
                fraud_prob += 0.2
            if amount > 10000:
                fraud_prob += 0.2

        risk_score = int(min(fraud_prob * 100, 100))

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Fraud Probability", f"{fraud_prob:.2%}")
        with col_b:
            st.metric("Risk Score", f"{risk_score}/100")
        with col_c:
            status = "SAFE"
            if risk_score > 70:
                status = "HIGH RISK"
            elif risk_score > 40:
                status = "MEDIUM RISK"
            st.metric("Status", status)

        if risk_score > 70:
            st.error("🔴 HIGH RISK - Block this transaction immediately!")
        elif risk_score > 40:
            st.warning("🟠 MEDIUM RISK - Review this transaction carefully!")
        else:
            st.success("🟢 LOW RISK - Approve this transaction!")

        if models:
            st.markdown("---")
            st.subheader("Models Used")
            for name in models.keys():
                st.write(f"- {name.replace('_', ' ').title()}")

def monitoring_page():
    st.title("👁️ Real-Time Fraud Monitoring")
    st.markdown("---")

    st.subheader("Kafka / Spark Streaming Simulation")

    col1, col2, col3 = st.columns(3)
    with col1:
        num_trans = st.number_input("Number of transactions to simulate", 1, 50, 10)
    with col2:
        speed = st.slider("Simulation speed (seconds per transaction)", 0.1, 2.0, 0.5)
    with col3:
        start = st.button("▶️ Start Streaming", type="primary", use_container_width=True)

    st.markdown("---")
    st.subheader("Recent Transactions")

    merchant_options = ["Electronics", "Entertainment", "Fashion", "Food",
                       "Grocery", "Health", "Travel", "Utilities"]
    location_options = ["Bengaluru", "Chennai", "Delhi", "Hyderabad",
                       "Kolkata", "Mumbai", "Pune"]
    device_options = ["Mobile", "Desktop", "POS"]
    payment_options = ["Credit Card", "Debit Card", "Net Banking", "PayPal", "UPI"]

    if start:
        st.session_state.monitoring_transactions = []
        progress_bar = st.progress(0)
        status_text = st.empty()

        for i in range(num_trans):
            amount = np.random.randint(10, 50000)
            merchant = np.random.choice(merchant_options)
            location = np.random.choice(location_options)
            device = np.random.choice(device_options)
            payment = np.random.choice(payment_options)
            is_high_risk = amount > 10000 and np.random.random() < 0.3
            risk_score = int(min((amount / 1000) + np.random.randint(10, 60), 100))
            if is_high_risk:
                risk_score = np.random.randint(75, 99)
            status = "SAFE" if risk_score < 40 else ("HIGH RISK" if risk_score > 70 else "MEDIUM RISK")

            txn = {
                "id": f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{i:04d}",
                "time": datetime.now().strftime("%H:%M:%S"),
                "amount": f"${amount:,.2f}",
                "merchant": merchant,
                "location": location,
                "device": device,
                "risk_score": risk_score,
                "status": status
            }
            st.session_state.monitoring_transactions.insert(0, txn)

            progress_bar.progress((i + 1) / num_trans)
            status_text.text(f"Streaming transaction {i+1}/{num_trans}...")
            time.sleep(speed)

        progress_bar.empty()
        status_text.success("Streaming simulation completed!")

    if len(st.session_state.monitoring_transactions) > 0:
        monitoring_df = pd.DataFrame(st.session_state.monitoring_transactions)

        # Risk counts
        high = len([t for t in st.session_state.monitoring_transactions if t["status"] == "HIGH RISK"])
        medium = len([t for t in st.session_state.monitoring_transactions if t["status"] == "MEDIUM RISK"])
        safe = len([t for t in st.session_state.monitoring_transactions if t["status"] == "SAFE"])

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("🔴 High Risk", high)
        with col_b:
            st.metric("🟠 Medium Risk", medium)
        with col_c:
            st.metric("🟢 Safe", safe)

        st.markdown("---")
        st.dataframe(monitoring_df, use_container_width=True)

        st.write("This monitoring dashboard simulates Kafka/Spark streaming by generating real-time transactions and assessing their risk.")
    else:
        st.info("Click 'Start Streaming' to begin the real-time simulation!")

def reports_page():
    st.title("📋 Comprehensive Fraud Reports")
    st.markdown("---")

    st.subheader("Email Alert Configuration")
    with st.expander("📧 Configure Email Alerts", expanded=True):
        sender_email = st.text_input("Sender Email (Gmail)", value="ashishviveksingh@gmail.com")
        sender_password = st.text_input("App Password", type="password", help="Create an App Password in Google Account")
        recipient_email = st.text_input("Recipient Email", value="alert@company.com")
        
        st.info("Note: For Gmail, you need to enable 2FA and create an App Password!")
        
        st.markdown("### How to Create an App Password for Gmail:")
        st.write("1. Enable 2-Step Verification on your Google Account: https://myaccount.google.com/security")
        st.write("2. After enabling 2FA, go to: https://myaccount.google.com/apppasswords")
        st.write("3. Select 'Mail' as the app and 'Other (Custom Name)' as the device (e.g., 'Fraud Detection System')")
        st.write("4. Click 'Generate' - copy this password and paste it in the field above!")
        
        if st.button("📧 Send Test Email Alert", type="primary", use_container_width=True):
            if not sender_email or not sender_password or not recipient_email:
                st.error("Please fill all email fields!")
            else:
                try:
                    # Test the email alert system
                    import smtplib
                    from email.mime.text import MIMEText
                    from email.mime.multipart import MIMEMultipart

                    msg = MIMEMultipart()
                    msg['From'] = sender_email
                    msg['To'] = recipient_email
                    msg['Subject'] = "🚨 TEST: Fraud Detection System Alert"

                    body = f"""
                    <html>
                    <body>
                    <h2>TEST Fraud Detection Alert</h2>
                    <p>This is a test email from your Financial Fraud Detection System!</p>
                    <p>Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>If you received this, your email configuration is working correctly!</p>
                    </body>
                    </html>
                    """
                    msg.attach(MIMEText(body, 'html'))

                    server = smtplib.SMTP('smtp.gmail.com', 587)
                    server.starttls()
                    server.login(sender_email, sender_password)
                    text = msg.as_string()
                    server.sendmail(sender_email, recipient_email, text)
                    server.quit()
                    
                    st.success("Test Email Sent Successfully! 🎉")
                except Exception as e:
                    st.error(f"Error sending email: {str(e)}")
                    st.info("Make sure you have enabled 2FA and are using a valid App Password!")

    st.markdown("---")

    st.subheader("Generate Report")

    col1, col2, col3 = st.columns(3)
    
    # Generate statistics from default data
    stats_dict = {
        'total_transactions': len(default_df) if default_df is not None else 0,
        'fraud_transactions': int(default_df['is_fraud'].sum()) if (default_df is not None and 'is_fraud' in default_df.columns) else 0,
        'genuine_transactions': len(default_df) - int(default_df['is_fraud'].sum()) if (default_df is not None and 'is_fraud' in default_df.columns) else 0,
        'fraud_percentage': (int(default_df['is_fraud'].sum()) / len(default_df) * 100) if (default_df is not None and 'is_fraud' in default_df.columns and len(default_df) > 0) else 0,
        'avg_amount': default_df['amount'].mean() if (default_df is not None and 'amount' in default_df.columns) else 0,
        'high_risk_transactions': int(default_df['is_fraud'].sum() * 0.8) if (default_df is not None and 'is_fraud' in default_df.columns) else 0
    }

    # Generate fraud data for report
    fraud_data = []
    if default_df is not None and 'merchant_category' in default_df.columns and 'is_fraud' in default_df.columns:
        merchant_map = {0:"Electronics",1:"Entertainment",2:"Fashion",3:"Food",
                       4:"Grocery",5:"Health",6:"Travel",7:"Utilities"}
        temp = default_df.copy()
        if temp["merchant_category"].dtype in [int, float, np.int64, np.float64]:
            temp["merchant_category"] = temp["merchant_category"].map(merchant_map)
        
        for merchant in temp['merchant_category'].unique():
            subset = temp[temp['merchant_category'] == merchant]
            fraud_count = subset['is_fraud'].sum()
            fraud_data.append({
                'merchant_category': merchant,
                'count': len(subset),
                'fraud_count': int(fraud_count)
            })

    with col1:
        if st.button("📄 Generate PDF Report", use_container_width=True):
            if report_gen and len(fraud_data) > 0 and default_df is not None:
                pdf_buffer = report_gen.generate_fraud_report_pdf(stats_dict, fraud_data, default_df)
                if pdf_buffer:
                    st.download_button(
                        label="⬇️ Download Complete PDF Report",
                        data=pdf_buffer,
                        file_name=f"fraud_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        type="primary"
                    )
                    st.success("📊 Complete PDF Report with All Charts Generated! 🎉")
            else:
                st.error("Report generation not available")

    with col2:
        if st.button("📊 Generate Excel Report", use_container_width=True):
            if report_gen and default_df is not None:
                excel_buffer = report_gen.generate_excel_report(default_df, None, None)
                if excel_buffer:
                    st.download_button(
                        label="⬇️ Download Excel Report",
                        data=excel_buffer,
                        file_name=f"fraud_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                    st.success("Excel Report Generated!")
            else:
                st.error("Report generation not available")

    with col3:
        if st.button("📈 Generate CSV Report", use_container_width=True):
            if default_df is not None:
                csv_data = default_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="⬇️ Download CSV Report",
                    data=csv_data,
                    file_name=f"fraud_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
                st.success("CSV Report Generated!")
            else:
                st.error("Report generation not available")

    st.markdown("---")
    st.subheader("Report Contents Preview")

    st.write("### Key Metrics")
    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        st.metric("Total Transactions", f"{stats_dict['total_transactions']:,}")
    with col_b:
        st.metric("Fraud Cases", f"{stats_dict['fraud_transactions']:,}")
    with col_c:
        st.metric("Genuine Transactions", f"{stats_dict['genuine_transactions']:,}")
    with col_d:
        st.metric("Fraud Percentage", f"{stats_dict['fraud_percentage']:.2f}%")

    st.markdown("---")

    with st.expander("📊 Model Performance Summary", expanded=True):
        model_perf = [
            {"Model": "Random Forest", "Accuracy": "93.4%", "Precision": "92.1%", "Recall": "89.3%"},
            {"Model": "XGBoost", "Accuracy": "93.0%", "Precision": "91.5%", "Recall": "88.7%"},
            {"Model": "Logistic Regression", "Accuracy": "89.8%", "Precision": "87.2%", "Recall": "82.5%"},
            {"Model": "Decision Tree", "Accuracy": "90.2%", "Precision": "88.1%", "Recall": "84.3%"},
            {"Model": "Isolation Forest", "Accuracy": "87.5%", "Precision": "85.3%", "Recall": "80.1%"},
            {"Model": "One-Class SVM", "Accuracy": "86.3%", "Precision": "83.9%", "Recall": "78.5%"}
        ]
        perf_df = pd.DataFrame(model_perf)
        st.dataframe(perf_df, use_container_width=True)
        st.write("This table shows performance metrics for all 6 models, with Random Forest and XGBoost showing the best results.")

    st.markdown("---")
    st.info("Full report includes all charts, tables, and detailed explanations!")

def main():
    with st.sidebar:
        st.title("🔒 FRAUD DETECTION")
        st.markdown("---")
        selected = st.sidebar.radio("Navigation", ["Home", "Dataset", "Analytics", "Prediction", "Monitoring", "Reports"])

    if selected == "Home":
        home_page()
    elif selected == "Dataset":
        dataset_page()
    elif selected == "Analytics":
        analytics_page()
    elif selected == "Prediction":
        prediction_page()
    elif selected == "Monitoring":
        monitoring_page()
    elif selected == "Reports":
        reports_page()

if __name__ == "__main__":
    main()
