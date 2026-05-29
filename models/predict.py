"""
Enhanced Prediction Engine with Risk Scoring
Includes all models: Logistic Regression, Decision Tree, Random Forest, XGBoost,
                     Isolation Forest, One-Class SVM
"""
import pandas as pd
import numpy as np
import logging
import joblib
import os
from datetime import datetime
from sklearn.preprocessing import StandardScaler, LabelEncoder
from utils.config import (
    RANDOM_FOREST_MODEL, XGBOOST_MODEL,
    LOGISTIC_REGRESSION_MODEL, DECISION_TREE_MODEL,
    ISOLATION_FOREST_MODEL, ONE_CLASS_SVM_MODEL,
    FEATURES_PATH, SCALER_PATH,
    FRAUD_PROBABILITY_THRESHOLD
)

logger = logging.getLogger(__name__)


class EnhancedFraudPredictor:
    """Advanced fraud prediction with all models and risk scoring"""
    
    def __init__(self):
        self.models = {}
        self.scaler = None
        self.feature_names = None
        self.load_models()
    
    def load_models(self):
        """Load all pre-trained models"""
        # Load feature names first
        if os.path.exists(FEATURES_PATH):
            self.feature_names = joblib.load(FEATURES_PATH)
            logger.info("✅ Feature names loaded")
        
        # Load scaler
        if os.path.exists(SCALER_PATH):
            self.scaler = joblib.load(SCALER_PATH)
            logger.info("✅ Scaler loaded")
        
        # Load all models
        model_paths = [
            ('random_forest', RANDOM_FOREST_MODEL),
            ('xgboost', XGBOOST_MODEL),
            ('logistic_regression', LOGISTIC_REGRESSION_MODEL),
            ('decision_tree', DECISION_TREE_MODEL),
            ('isolation_forest', ISOLATION_FOREST_MODEL),
            ('one_class_svm', ONE_CLASS_SVM_MODEL)
        ]
        
        for name, path in model_paths:
            if os.path.exists(path):
                try:
                    self.models[name] = joblib.load(path)
                    logger.info(f"✅ {name.replace('_', ' ').title()} loaded")
                except Exception as e:
                    logger.warning(f"⚠️ Could not load {name}: {e}")
            else:
                logger.warning(f"⚠️ {name} model not found at {path}")
    
    def engineer_features(self, features_dict):
        """Apply feature engineering to raw features"""
        df = pd.DataFrame([features_dict])
        
        # Copy to avoid modifying original
        df = df.copy()
        
        # Drop non-feature columns
        cols_to_drop = [col for col in ['transaction_id', 'customer_id'] if col in df.columns]
        for col in cols_to_drop:
            if col in df.columns:
                df = df.drop(col, axis=1)
        
        # Time-based features
        if 'timestamp' in df.columns:
            try:
                df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
                df['hour'] = df['timestamp'].dt.hour.fillna(0).astype(int)
                df['day_of_week'] = df['timestamp'].dt.dayofweek.fillna(0).astype(int)
                df['month'] = df['timestamp'].dt.month.fillna(0).astype(int)
                df = df.drop('timestamp', axis=1)
            except:
                # If timestamp parsing fails, create default time features
                current_hour = datetime.now().hour
                current_day = datetime.now().weekday()
                current_month = datetime.now().month
                df['hour'] = current_hour
                df['day_of_week'] = current_day
                df['month'] = current_month
        else:
            # Default time features if not provided
            df['hour'] = datetime.now().hour
            df['day_of_week'] = datetime.now().weekday()
            df['month'] = datetime.now().month
        
        # Amount-based features
        if 'amount' in df.columns:
            df['log_amount'] = np.log1p(df['amount'].fillna(0))
        
        # Company-specific features
        if 'previous_transactions' in df.columns:
            df['previous_transactions'] = pd.to_numeric(df['previous_transactions'], errors='coerce').fillna(0)
        else:
            df['previous_transactions'] = 0
        
        if 'suspicious_keyword' in df.columns:
            df['suspicious_keyword_flag'] = df['suspicious_keyword'].astype(str).str.contains('Yes|yes', regex=True).astype(int)
            df = df.drop('suspicious_keyword', axis=1)
        else:
            df['suspicious_keyword_flag'] = 0
        
        # Encode categorical variables using one-hot encoding to match training
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            df = pd.get_dummies(df, columns=categorical_cols, drop_first=True)
        
        # Ensure all columns are numeric
        df = df.select_dtypes(include=[np.number])
        df = df.fillna(0)
        
        # Align with training feature set
        if self.feature_names is not None:
            for col in self.feature_names:
                if col not in df.columns:
                    df[col] = 0
            extra_cols = [col for col in df.columns if col not in self.feature_names]
            if extra_cols:
                df = df.drop(columns=extra_cols)
            df = df[self.feature_names]
        
        return df
    
    def calculate_risk_score(self, fraud_probability):
        """Calculate risk score (0-100)"""
        risk_score = fraud_probability * 100
        return round(risk_score, 2)
    
    def predict_with_ensemble(self, features_dict):
        """Make ensemble predictions with all available models"""
        try:
            # Apply feature engineering
            X = self.engineer_features(features_dict)
            
            if X is None or len(X) == 0:
                logger.error("Feature engineering returned empty data")
                return None
            
            predictions = {}
            
            # Get predictions from all available supervised models
            supervised_models = ['logistic_regression', 'decision_tree', 'random_forest', 'xgboost']
            for name in supervised_models:
                if name in self.models:
                    try:
                        if name in ['logistic_regression']:
                            X_scaled = self.scaler.transform(X) if self.scaler is not None else X
                            pred_proba = self.models[name].predict_proba(X_scaled)[:, 1]
                        else:
                            pred_proba = self.models[name].predict_proba(X)[:, 1]
                        predictions[name] = float(pred_proba[0])
                    except Exception as e:
                        logger.warning(f"Could not get prediction from {name}: {e}")
            
            # Get predictions from unsupervised models
            unsupervised_models = ['isolation_forest', 'one_class_svm']
            for name in unsupervised_models:
                if name in self.models:
                    try:
                        if name == 'one_class_svm':
                            X_scaled = self.scaler.transform(X) if self.scaler is not None else X
                            pred = self.models[name].predict(X_scaled)
                        else:
                            pred = self.models[name].predict(X)
                        # Convert to probability-like score (-1=anomaly -> 1.0, 1=legitimate -> 0.0)
                        anomaly_score = 1.0 if pred[0] == -1 else 0.0
                        predictions[name] = float(anomaly_score)
                    except Exception as e:
                        logger.warning(f"Could not get prediction from {name}: {e}")
            
            # Calculate ensemble average (use only supervised for main probability)
            supervised_preds = [predictions[name] for name in supervised_models if name in predictions]
            if supervised_preds:
                avg_probability = np.mean(supervised_preds)
            else:
                avg_probability = 0.5
            
            risk_score = self.calculate_risk_score(avg_probability)
            
            # Determine fraud status
            is_fraud = 1 if avg_probability > FRAUD_PROBABILITY_THRESHOLD else 0
            
            # Determine risk level
            if risk_score >= 80:
                risk_level = "🔴 HIGH RISK"
                recommendation = "🚫 Block Transaction"
            elif risk_score >= 50:
                risk_level = "🟠 MEDIUM RISK"
                recommendation = "⚠️ Review Required"
            else:
                risk_level = "🟢 SAFE"
                recommendation = "✅ Approve Transaction"
            
            return {
                'fraud_probability': avg_probability,
                'risk_score': risk_score,
                'is_fraud': is_fraud,
                'risk_level': risk_level,
                'recommendation': recommendation,
                'all_predictions': predictions,
                'features': X
            }
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return None
    
    def explain_prediction(self, features_dict):
        """Generate SHAP explanation for prediction (if available)"""
        try:
            if 'xgboost' not in self.models:
                logger.warning("XGBoost model not available for SHAP explanations")
                return None
            
            X = self.engineer_features(features_dict)
            explainer = None
            try:
                import shap
                explainer = shap.TreeExplainer(self.models['xgboost'])
                shap_values = explainer.shap_values(X)
                
                return {
                    'shap_values': shap_values,
                    'base_value': explainer.expected_value,
                    'features': X
                }
            except ImportError:
                logger.warning("SHAP library not available for explanations")
                return None
        except Exception as e:
            logger.error(f"Explanation error: {e}")
            return None
    
    def batch_predict(self, df):
        """Batch prediction on dataset"""
        predictions = []
        
        for idx, row in df.iterrows():
            features_dict = row.to_dict()
            pred = self.predict_with_ensemble(features_dict)
            if pred:
                predictions.append(pred)
        
        return predictions
