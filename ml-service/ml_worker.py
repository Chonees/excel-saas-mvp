import os
import json
import time
import redis
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import joblib
from sqlalchemy import create_engine, text
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres123@localhost:5432/excel_saas')
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')

# Initialize connections
redis_client = redis.from_url(REDIS_URL)
engine = create_engine(DATABASE_URL)

# Model storage
MODELS_DIR = '/app/models'
os.makedirs(MODELS_DIR, exist_ok=True)

class ExcelPredictor:
    def __init__(self):
        self.classifier = None
        self.regressor = None
        self.load_or_train_models()
    
    def load_or_train_models(self):
        """Load existing models or train new ones"""
        classifier_path = f"{MODELS_DIR}/document_classifier.joblib"
        regressor_path = f"{MODELS_DIR}/value_predictor.joblib"
        
        if os.path.exists(classifier_path):
            self.classifier = joblib.load(classifier_path)
            print("Loaded existing document classifier")
        else:
            self.train_document_classifier()
        
        if os.path.exists(regressor_path):
            self.regressor = joblib.load(regressor_path)
            print("Loaded existing value predictor")
        else:
            self.train_value_predictor()
    
    def train_document_classifier(self):
        """Train a document type classifier"""
        # Create a simple classifier with synthetic data for MVP
        print("Training document classifier...")
        
        # Synthetic training data
        features = []
        labels = []
        
        # Invoice features
        for _ in range(100):
            features.append([
                np.random.randint(5, 20),  # columns count
                np.random.randint(10, 100),  # rows count
                1,  # has_amount_column
                1,  # has_date_column
                0   # has_inventory_column
            ])
            labels.append('invoice')
        
        # Financial report features
        for _ in range(100):
            features.append([
                np.random.randint(10, 30),
                np.random.randint(50, 500),
                1,
                1,
                0
            ])
            labels.append('financial_report')
        
        # Inventory features
        for _ in range(100):
            features.append([
                np.random.randint(5, 15),
                np.random.randint(20, 200),
                0,
                0,
                1
            ])
            labels.append('inventory')
        
        X = np.array(features)
        y = np.array(labels)
        
        # Train model
        self.classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.classifier.fit(X, y)
        
        # Save model
        joblib.dump(self.classifier, f"{MODELS_DIR}/document_classifier.joblib")
        print("Document classifier trained and saved")
    
    def train_value_predictor(self):
        """Train a value predictor (for cost estimation, delays, etc.)"""
        print("Training value predictor...")
        
        # Synthetic training data for cost prediction
        features = []
        targets = []
        
        for _ in range(500):
            quantity = np.random.randint(1, 100)
            price_per_unit = np.random.uniform(10, 1000)
            discount = np.random.uniform(0, 0.3)
            
            features.append([quantity, price_per_unit, discount])
            targets.append(quantity * price_per_unit * (1 - discount))
        
        X = np.array(features)
        y = np.array(targets)
        
        # Train model
        self.regressor = GradientBoostingRegressor(n_estimators=100, random_state=42)
        self.regressor.fit(X, y)
        
        # Save model
        joblib.dump(self.regressor, f"{MODELS_DIR}/value_predictor.joblib")
        print("Value predictor trained and saved")
    
    def predict_document_type(self, file_data):
        """Predict document type based on file characteristics"""
        # Extract features from file data
        features = self.extract_document_features(file_data)
        
        # Predict
        prediction = self.classifier.predict([features])[0]
        probabilities = self.classifier.predict_proba([features])[0]
        confidence = max(probabilities)
        
        return prediction, confidence
    
    def predict_values(self, file_data):
        """Predict values (costs, delays, etc.) from file data"""
        predictions = []
        
        # Extract numeric data
        numeric_data = self.extract_numeric_data(file_data)
        
        if numeric_data:
            for row in numeric_data[:10]:  # Predict for first 10 rows
                try:
                    # Prepare features
                    features = self.prepare_regression_features(row)
                    if features:
                        # Predict
                        value = self.regressor.predict([features])[0]
                        predictions.append({
                            'type': 'cost_estimation',
                            'value': float(value),
                            'confidence': 0.75  # Fixed confidence for MVP
                        })
                except:
                    continue
        
        return predictions
    
    def extract_document_features(self, file_data):
        """Extract features for document classification"""
        # Default features
        features = [10, 50, 0, 0, 0]  # columns, rows, has_amount, has_date, has_inventory
        
        try:
            # Get structured data
            with engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT extracted_data, metadata 
                    FROM structured_data 
                    WHERE file_id = :file_id
                    LIMIT 1
                """), {"file_id": file_data['file_id']})
                row = result.fetchone()
                
                if row:
                    metadata = json.loads(row[1]) if row[1] else {}
                    data = json.loads(row[0]) if row[0] else {}
                    
                    # Extract actual features
                    shape = metadata.get('shape', [50, 10])
                    columns = metadata.get('columns', [])
                    
                    features[0] = len(columns)
                    features[1] = shape[0]
                    
                    # Check for specific column types
                    columns_lower = [col.lower() for col in columns]
                    features[2] = 1 if any('amount' in col or 'price' in col or 'cost' in col for col in columns_lower) else 0
                    features[3] = 1 if any('date' in col or 'time' in col for col in columns_lower) else 0
                    features[4] = 1 if any('inventory' in col or 'stock' in col or 'quantity' in col for col in columns_lower) else 0
        except:
            pass
        
        return features
    
    def extract_numeric_data(self, file_data):
        """Extract numeric data for value prediction"""
        numeric_data = []
        
        try:
            with engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT extracted_data 
                    FROM structured_data 
                    WHERE file_id = :file_id
                    LIMIT 1
                """), {"file_id": file_data['file_id']})
                row = result.fetchone()
                
                if row and row[0]:
                    data = json.loads(row[0])
                    sample = data.get('sample', [])
                    
                    for record in sample:
                        numeric_row = []
                        for key, value in record.items():
                            if isinstance(value, (int, float)):
                                numeric_row.append(value)
                        if numeric_row:
                            numeric_data.append(numeric_row)
        except:
            pass
        
        return numeric_data
    
    def prepare_regression_features(self, row):
        """Prepare features for regression model"""
        # Ensure we have at least 3 numeric values
        if len(row) >= 3:
            return row[:3]
        elif len(row) == 2:
            return row + [0]
        elif len(row) == 1:
            return row + [0, 0]
        return None

def process_prediction_job(job_data):
    """Process ML prediction job"""
    file_id = job_data['file_id']
    tenant_id = job_data['tenant_id']
    
    print(f"Processing predictions for file {file_id}...")
    
    try:
        predictor = ExcelPredictor()
        
        # Predict document type
        doc_type, doc_confidence = predictor.predict_document_type(job_data)
        
        # Store document type prediction
        with engine.connect() as conn:
            conn.execute(text("""
                INSERT INTO predictions 
                (file_id, tenant_id, model_type, model_version, prediction_type, prediction_value, confidence_score, metadata)
                VALUES (:file_id, :tenant_id, :model_type, :model_version, :prediction_type, :prediction_value, :confidence_score, :metadata)
            """), {
                "file_id": file_id,
                "tenant_id": tenant_id,
                "model_type": "classification",
                "model_version": "1.0",
                "prediction_type": "document_type",
                "prediction_value": doc_type,
                "confidence_score": float(doc_confidence),
                "metadata": json.dumps({"timestamp": datetime.now().isoformat()})
            })
            conn.commit()
        
        # Predict values
        value_predictions = predictor.predict_values(job_data)
        
        for pred in value_predictions:
            with engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO predictions 
                    (file_id, tenant_id, model_type, model_version, prediction_type, prediction_value, confidence_score, metadata)
                    VALUES (:file_id, :tenant_id, :model_type, :model_version, :prediction_type, :prediction_value, :confidence_score, :metadata)
                """), {
                    "file_id": file_id,
                    "tenant_id": tenant_id,
                    "model_type": "regression",
                    "model_version": "1.0",
                    "prediction_type": pred['type'],
                    "prediction_value": str(pred['value']),
                    "confidence_score": pred['confidence'],
                    "metadata": json.dumps({"timestamp": datetime.now().isoformat()})
                })
                conn.commit()
        
        # Anomaly detection
        if doc_confidence < 0.5:
            with engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO predictions 
                    (file_id, tenant_id, model_type, model_version, prediction_type, prediction_value, confidence_score, metadata)
                    VALUES (:file_id, :tenant_id, :model_type, :model_version, :prediction_type, :prediction_value, :confidence_score, :metadata)
                """), {
                    "file_id": file_id,
                    "tenant_id": tenant_id,
                    "model_type": "anomaly_detection",
                    "model_version": "1.0",
                    "prediction_type": "anomaly",
                    "prediction_value": "unusual_document_format",
                    "confidence_score": 1 - doc_confidence,
                    "metadata": json.dumps({"timestamp": datetime.now().isoformat()})
                })
                conn.commit()
        
        print(f"Successfully processed predictions for file {file_id}")
        
    except Exception as e:
        print(f"Error processing predictions: {e}")

def main():
    """Main ML worker loop"""
    print("ML Worker started. Waiting for prediction jobs...")
    
    while True:
        try:
            # Get job from queue
            result = redis_client.brpop('ml_prediction_queue', timeout=5)
            
            if result:
                job_data = json.loads(result[1])
                process_prediction_job(job_data)
                
        except Exception as e:
            print(f"ML Worker error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
