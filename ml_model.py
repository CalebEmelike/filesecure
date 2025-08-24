# ml_model.py

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib
import os

MODEL_PATH = "model/threat_detector.pkl"

# Cache the loaded model to avoid repeated disk I/O
_cached_model = None
_model_load_time = None

def train_model(data_path="synthetic_threat_data.csv"):
    df = pd.read_csv(data_path)

    # Encode label: suspicious -> 1, normal -> 0
    le = LabelEncoder()
    df['label'] = le.fit_transform(df['label'])

    X = df.drop(columns=["label"])
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Save the trained model
    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"[MODEL] Trained and saved at {MODEL_PATH}")

def get_cached_model():
    """Load model once and cache it for fast predictions"""
    global _cached_model, _model_load_time
    
    if not os.path.exists(MODEL_PATH):
        print("[ERROR] Model not trained yet.")
        return None
    
    # Check if we need to load/reload the model
    model_mtime = os.path.getmtime(MODEL_PATH)
    
    if _cached_model is None or _model_load_time != model_mtime:
        print("🔄 Loading ML model for fast predictions...")
        _cached_model = joblib.load(MODEL_PATH)
        _model_load_time = model_mtime
        print("✅ ML model cached and ready!")
    
    return _cached_model

def predict_threat(features: dict) -> str:
    """Fast threat prediction using cached model"""
    model = get_cached_model()
    
    if model is None:
        return "normal"  # Default to safe if model unavailable

    feature_vector = [
        features.get("file_size_kb", 0),
        features.get("name_entropy", 0),
        features.get("access_frequency", 0),
        features.get("is_off_hours", 0),
        features.get("num_special_chars", 0),
    ]

    try:
        prediction = model.predict([feature_vector])[0]
        return "suspicious" if prediction == 1 else "normal"
    except Exception as e:
        print(f"[ERROR] ML prediction failed: {e}")
        return "normal"  # Default to safe on error

if __name__ == "__main__":
    train_model()
