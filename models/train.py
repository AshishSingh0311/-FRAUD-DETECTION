"""
Advanced Model Training with Ensemble Methods
Includes: Supervised (Logistic Regression, Decision Tree, Random Forest, XGBoost),
          Unsupervised (Isolation Forest, One-Class SVM)
"""
import pandas as pd
import numpy as np
import logging
import joblib
import os
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, 
    roc_curve, f1_score, precision_recall_curve, accuracy_score
)
import xgboost as xgb
from utils.config import (
    RANDOM_STATE, TEST_SIZE, RANDOM_FOREST_MODEL,
    XGBOOST_MODEL, SCALER_PATH, FEATURES_PATH,
    LOGISTIC_REGRESSION_MODEL, DECISION_TREE_MODEL,
    ISOLATION_FOREST_MODEL, ONE_CLASS_SVM_MODEL,
    MODEL_DIR
)

logger = logging.getLogger(__name__)

# Ensure model directory exists
os.makedirs(MODEL_DIR, exist_ok=True)


class AdvancedModelTrainer:
    """Advanced fraud detection model training"""
    
    def __init__(self):
        # Supervised Models
        self.logistic_regression = LogisticRegression(
            random_state=RANDOM_STATE,
            max_iter=1000,
            class_weight='balanced',
            n_jobs=-1
        )
        
        self.decision_tree = DecisionTreeClassifier(
            random_state=RANDOM_STATE,
            max_depth=10,
            class_weight='balanced'
        )
        
        self.rf_model = RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=RANDOM_STATE,
            n_jobs=-1,
            class_weight='balanced'
        )
        
        self.xgb_model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=8,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=RANDOM_STATE,
            eval_metric='logloss',
            tree_method='hist'
        )
        
        # Unsupervised Models
        self.isolation_forest = IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        
        self.one_class_svm = OneClassSVM(
            nu=0.05,
            kernel='rbf',
            gamma='scale'
        )
        
        self.scaler = StandardScaler()
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.feature_names = None
    
    def prepare_data(self, df, target_column='is_fraud', test_size=TEST_SIZE):
        """Prepare and split data"""
        logger.info("📊 Preparing training data...")
        
        # Handle missing values
        df = df.fillna(df.median(numeric_only=True))
        
        # Separate features and target
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Handle categorical variables if present
        categorical_cols = X.select_dtypes(include=['object']).columns
        X = pd.get_dummies(X, columns=categorical_cols, drop_first=True)
        
        # Save feature names for inference
        self.feature_names = X.columns.tolist()
        logger.info(f"✅ Feature columns: {len(self.feature_names)}")
        
        # Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=RANDOM_STATE, stratify=y
        )
        
        # Scale features for models that need it
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)
        
        logger.info(f"✅ Training set: {len(self.X_train)} | Test set: {len(self.X_test)}")
        logger.info(f"   Fraud cases: Train={self.y_train.sum()} Test={self.y_test.sum()}")
        
        return True
    
    def train_logistic_regression(self):
        """Train Logistic Regression model"""
        logger.info("📈 Training Logistic Regression...")
        self.logistic_regression.fit(self.X_train_scaled, self.y_train)
        logger.info("✅ Logistic Regression trained")
        return self.logistic_regression
    
    def train_decision_tree(self):
        """Train Decision Tree model"""
        logger.info("🌳 Training Decision Tree...")
        self.decision_tree.fit(self.X_train, self.y_train)
        logger.info("✅ Decision Tree trained")
        return self.decision_tree
    
    def train_random_forest(self):
        """Train Random Forest model"""
        logger.info("🌲 Training Random Forest...")
        self.rf_model.fit(self.X_train, self.y_train)
        logger.info("✅ Random Forest trained")
        return self.rf_model
    
    def train_xgboost(self):
        """Train XGBoost model"""
        logger.info("⚡ Training XGBoost...")
        self.xgb_model.fit(
            self.X_train, self.y_train,
            eval_set=[(self.X_test, self.y_test)],
            verbose=False
        )
        logger.info("✅ XGBoost trained")
        return self.xgb_model
    
    def train_isolation_forest(self):
        """Train Isolation Forest for anomaly detection"""
        logger.info("🎯 Training Isolation Forest...")
        # Train only on legitimate transactions
        X_train_legitimate = self.X_train[self.y_train == 0]
        self.isolation_forest.fit(X_train_legitimate)
        logger.info("✅ Isolation Forest trained")
        return self.isolation_forest
    
    def train_one_class_svm(self):
        """Train One-Class SVM for anomaly detection"""
        logger.info("🔍 Training One-Class SVM...")
        # Train only on legitimate transactions
        X_train_legitimate = self.X_train_scaled[self.y_train == 0]
        self.one_class_svm.fit(X_train_legitimate)
        logger.info("✅ One-Class SVM trained")
        return self.one_class_svm
    
    def evaluate_model(self, model, model_name, use_scaled=False):
        """Evaluate model with comprehensive metrics"""
        logger.info(f"📈 Evaluating {model_name}...")
        
        X = self.X_test_scaled if use_scaled else self.X_test
        y_pred = model.predict(X)
        
        # Handle Isolation Forest/One-Class SVM output (1=legitimate, -1=anomaly)
        if model_name in ["Isolation Forest", "One-Class SVM"]:
            y_pred = np.where(y_pred == -1, 1, 0)
        
        # Get probabilities if available
        try:
            y_pred_proba = model.predict_proba(X)[:, 1]
        except (AttributeError, IndexError):
            y_pred_proba = np.zeros_like(y_pred)
        
        # Metrics
        accuracy = accuracy_score(self.y_test, y_pred)
        try:
            precision = precision_score(self.y_test, y_pred, zero_division=0)
            recall = recall_score(self.y_test, y_pred, zero_division=0)
            f1 = f1_score(self.y_test, y_pred, zero_division=0)
        except NameError:
            from sklearn.metrics import precision_score, recall_score
            precision = precision_score(self.y_test, y_pred, zero_division=0)
            recall = recall_score(self.y_test, y_pred, zero_division=0)
            f1 = f1_score(self.y_test, y_pred, zero_division=0)
        
        roc_auc = roc_auc_score(self.y_test, y_pred_proba) if len(np.unique(y_pred_proba)) > 1 else 0.5
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba,
            'confusion_matrix': confusion_matrix(self.y_test, y_pred)
        }
        
        # Print report
        logger.info(f"\n{model_name} Performance:")
        logger.info(f"  ✅ Accuracy:  {accuracy:.4f}")
        logger.info(f"  🎯 Precision: {precision:.4f}")
        logger.info(f"  📊 Recall:    {recall:.4f}")
        logger.info(f"  ⭐ F1-Score:  {f1:.4f}")
        logger.info(f"  🔥 ROC-AUC:   {roc_auc:.4f}")
        
        print(f"\n{model_name} Classification Report:")
        print(classification_report(self.y_test, y_pred, 
              target_names=['Legitimate', 'Fraudulent']))
        
        return metrics
    
    def save_models(self):
        """Save all trained models"""
        try:
            # Supervised models
            joblib.dump(self.logistic_regression, LOGISTIC_REGRESSION_MODEL)
            logger.info(f"✅ Logistic Regression saved to {LOGISTIC_REGRESSION_MODEL}")
            
            joblib.dump(self.decision_tree, DECISION_TREE_MODEL)
            logger.info(f"✅ Decision Tree saved to {DECISION_TREE_MODEL}")
            
            joblib.dump(self.rf_model, RANDOM_FOREST_MODEL)
            logger.info(f"✅ Random Forest saved to {RANDOM_FOREST_MODEL}")
            
            joblib.dump(self.xgb_model, XGBOOST_MODEL)
            logger.info(f"✅ XGBoost saved to {XGBOOST_MODEL}")
            
            # Unsupervised models
            joblib.dump(self.isolation_forest, ISOLATION_FOREST_MODEL)
            logger.info(f"✅ Isolation Forest saved to {ISOLATION_FOREST_MODEL}")
            
            joblib.dump(self.one_class_svm, ONE_CLASS_SVM_MODEL)
            logger.info(f"✅ One-Class SVM saved to {ONE_CLASS_SVM_MODEL}")
            
            joblib.dump(self.scaler, SCALER_PATH)
            logger.info(f"✅ Scaler saved to {SCALER_PATH}")
            
            # Save feature names for prediction alignment
            if self.feature_names is not None:
                joblib.dump(self.feature_names, FEATURES_PATH)
                logger.info(f"✅ Feature names saved to {FEATURES_PATH}")
            
            return True
        except Exception as e:
            logger.error(f"❌ Save error: {e}")
            return False
    
    def train_all_models(self, df):
        """Train all models and evaluate"""
        logger.info("🚀 Starting comprehensive model training...")
        
        self.prepare_data(df)
        
        # Train supervised models
        self.train_logistic_regression()
        self.train_decision_tree()
        self.train_random_forest()
        self.train_xgboost()
        
        # Train unsupervised models
        self.train_isolation_forest()
        self.train_one_class_svm()
        
        # Evaluate
        lr_metrics = self.evaluate_model(self.logistic_regression, "Logistic Regression", use_scaled=True)
        dt_metrics = self.evaluate_model(self.decision_tree, "Decision Tree")
        rf_metrics = self.evaluate_model(self.rf_model, "Random Forest")
        xgb_metrics = self.evaluate_model(self.xgb_model, "XGBoost")
        if_metrics = self.evaluate_model(self.isolation_forest, "Isolation Forest")
        ocsvm_metrics = self.evaluate_model(self.one_class_svm, "One-Class SVM", use_scaled=True)
        
        # Save models
        self.save_models()
        
        logger.info("\n" + "="*60)
        logger.info("🎉 Model training completed successfully!")
        logger.info("="*60)
        
        return {
            'logistic_regression': lr_metrics,
            'decision_tree': dt_metrics,
            'random_forest': rf_metrics,
            'xgboost': xgb_metrics,
            'isolation_forest': if_metrics,
            'one_class_svm': ocsvm_metrics
        }
