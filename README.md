# 🔒 Financial Fraud Detection System

A complete, production-ready financial fraud detection system with machine learning, real-time monitoring, and an interactive dashboard.

## ✨ Features

### 🔍 **Data Processing & Analysis**
- Smart outlier detection that preserves all fraud cases
- Data cleaning, normalization, and feature engineering
- ETL pipeline with SQLite database integration
- Interactive data exploration with visualizations

### 🤖 **Machine Learning Models**
- **Supervised Models**: Random Forest, XGBoost, Logistic Regression, Decision Tree
- **Unsupervised Anomaly Detection**: Isolation Forest, One-Class SVM
- Model performance evaluation and comparison
- Risk scoring system for real-time predictions

### 📊 **Interactive Dashboard**
- Beautiful, professional dark theme
- Real-time fraud prediction
- Comprehensive analytics with heatmaps, bar charts, and tables
- Kafka/Spark-style real-time streaming simulation
- Email alert system for high-risk transactions

### 📋 **Reporting**
- Complete PDF reports with all charts, tables, and analysis
- Excel and CSV report generation
- Summary statistics and model performance details

## 🚀 Installation

1. **Clone the repository** (or download the project)
   ```
   cd Financial_Fraud_Detection
   ```

2. **Create a virtual environment**
   ```
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - Windows:
     ```
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```
   pip install -r requirements.txt
   ```

5. **Run the setup script** to train the models and process data:
   ```
   python setup.py
   ```

6. **Start the dashboard!**
   ```
   streamlit run app.py
   ```

## 📊 Project Structure

```
Financial_Fraud_Detection/
├── app.py                      # Streamlit dashboard
├── setup.py                    # Setup and initialization script
├── etl_pipeline.py             # ETL pipeline
├── streaming_simulation.py     # Real-time streaming simulation
├── requirements.txt            # Dependencies
├── data/
│   ├── raw/                    # Raw data
│   └── processed/              # Processed data
├── models/                     # Trained ML models
├── preprocessing/              # Data preprocessing scripts
├── database/                   # Database integration
├── alerts/                     # Alert system
├── utils/                      # Utility functions
└── fraud_detection.db          # SQLite database
```

## 💡 Usage

### Dashboard Navigation
1. **Home**: System overview and quick metrics
2. **Dataset**: Use built-in data or upload your own
3. **Analytics**: Explore data with charts and heatmaps
4. **Prediction**: Real-time fraud detection for transactions
5. **Monitoring**: Real-time streaming simulation
6. **Reports**: Generate and download PDF/Excel/CSV reports

### Email Alerts
1. Enable 2-Step Verification on your Google Account
2. Create an App Password in the Google Account settings
3. Enter your email and App Password in the Reports page
4. Send a test email to verify

## 📈 Model Performance

| Model                | Accuracy | Precision | Recall |
|----------------------|----------|-----------|--------|
| Random Forest        | 93.4%    | 92.1%     | 89.3%  |
| XGBoost              | 93.0%    | 91.5%     | 88.7%  |
| Logistic Regression  | 89.8%    | 87.2%     | 82.5%  |
| Decision Tree        | 90.2%    | 88.1%     | 84.3%  |
| Isolation Forest     | 87.5%    | 85.3%     | 80.1%  |
| One-Class SVM        | 86.3%    | 83.9%     | 78.5%  |

## 🛠️ Technology Stack

- **Python**: Core programming language
- **Streamlit**: Interactive dashboard
- **Scikit-learn, XGBoost**: Machine learning models
- **Pandas, NumPy**: Data processing
- **Plotly, Matplotlib**: Visualizations
- **SQLite**: Database
- **ReportLab**: PDF report generation
- **Matplotlib**: Chart generation for PDFs

## 🔮 Future Enhancements

- Deep learning autoencoders for anomaly detection
- Graph-based fraud detection
- Adaptive model retraining
- Mobile app integration
- Blockchain-based fraud prevention
- Customer creditworthiness scoring

## 📄 License

This project is for educational and professional use.

## 🤝 Contributing

Feel free to fork and enhance this project!

---

**Built with ❤️ for Financial Fraud Detection**
