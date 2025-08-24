#!/usr/bin/env python3
"""
Enhanced ML model training with improved dataset
"""
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
import os
import numpy as np

def train_improved_threat_detection_model():
    """Train enhanced threat detection model with improved dataset"""
    print("🧠 Training Enhanced ML Threat Detection Model...")
    
    # Load improved training data
    improved_data_file = "synthetic_file_access_improved.csv"
    
    if os.path.exists(improved_data_file):
        df = pd.read_csv(improved_data_file)
        print(f"✅ Loaded {len(df)} improved training samples")
        data_source = "improved"
    else:
        # Fallback to original data
        df = pd.read_csv("synthetic_file_access.csv")
        print(f"⚠️  Using original dataset: {len(df)} samples")
        data_source = "original"
    
    # Encode labels: suspicious -> 1, normal -> 0
    le = LabelEncoder()
    df['label'] = le.fit_transform(df['label'])
    
    # Define features (matching what the live system uses)
    feature_columns = ['file_size_kb', 'name_entropy', 'access_frequency', 'is_off_hours', 'num_special_chars']
    
    # Check if all feature columns exist
    missing_cols = [col for col in feature_columns if col not in df.columns]
    if missing_cols:
        print(f"❌ Missing columns: {missing_cols}")
        return False
    
    X = df[feature_columns]
    y = df['label']
    
    print(f"📊 Features: {feature_columns}")
    print(f"📊 Target distribution:")
    print(f"   Normal: {sum(y == 0)} samples ({sum(y == 0)/len(y):.1%})")
    print(f"   Suspicious: {sum(y == 1)} samples ({sum(y == 1)/len(y):.1%})")
    
    # Feature analysis
    print(f"\n📈 Feature Statistics:")
    for col in feature_columns:
        print(f"   {col}:")
        print(f"     Normal: μ={X[y==0][col].mean():.2f}, σ={X[y==0][col].std():.2f}")
        print(f"     Suspicious: μ={X[y==1][col].mean():.2f}, σ={X[y==1][col].std():.2f}")
    
    # Split the data with stratification
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\n🔄 Training Enhanced Random Forest...")
    
    # Enhanced model with better hyperparameters
    model = RandomForestClassifier(
        n_estimators=200,          # More trees for better performance
        max_depth=15,              # Deeper trees but controlled
        min_samples_split=5,       # Prevent overfitting
        min_samples_leaf=3,        # Minimum samples per leaf
        max_features='sqrt',       # Feature sampling
        random_state=42,
        class_weight='balanced'    # Handle class imbalance
    )
    
    model.fit(X_train, y_train)
    
    # Comprehensive evaluation
    print(f"\n📊 Model Evaluation:")
    
    # Test set performance
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    test_accuracy = model.score(X_test, y_test)
    train_accuracy = model.score(X_train, y_train)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    
    print(f"✅ Test Accuracy: {test_accuracy:.3f}")
    print(f"📈 Train Accuracy: {train_accuracy:.3f}")
    print(f"🎯 ROC AUC Score: {roc_auc:.3f}")
    
    if train_accuracy - test_accuracy > 0.1:
        print("⚠️  Potential overfitting detected")
    else:
        print("✅ Good generalization")
    
    # Cross-validation
    cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='accuracy')
    print(f"🔄 Cross-validation accuracy: {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")
    
    # Classification report
    print(f"\n📈 Detailed Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Normal', 'Suspicious']))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    print(f"\n🎯 Confusion Matrix:")
    print(f"                Predicted")
    print(f"           Normal  Suspicious")
    print(f"Normal     {cm[0,0]:6d}  {cm[0,1]:10d}")
    print(f"Suspicious {cm[1,0]:6d}  {cm[1,1]:10d}")
    
    # Feature importance analysis
    print(f"\n🎯 Feature Importance Analysis:")
    feature_importance = list(zip(feature_columns, model.feature_importances_))
    feature_importance.sort(key=lambda x: x[1], reverse=True)
    
    for feature, importance in feature_importance:
        print(f"   {feature:20s}: {importance:.3f} {'█' * int(importance * 20)}")
    
    # Save the improved model
    model_dir = "model"
    os.makedirs(model_dir, exist_ok=True)
    
    if data_source == "improved":
        model_path = f"{model_dir}/threat_detector_v2.pkl"
        backup_path = f"{model_dir}/threat_detector_v1_backup.pkl"
        
        # Backup old model
        old_model_path = f"{model_dir}/threat_detector.pkl"
        if os.path.exists(old_model_path):
            os.rename(old_model_path, backup_path)
            print(f"💾 Backed up old model to {backup_path}")
        
        # Save new model
        joblib.dump(model, model_path)
        print(f"💾 Enhanced model saved to {model_path}")
        
        # Also save as main model
        joblib.dump(model, f"{model_dir}/threat_detector.pkl")
        print(f"💾 Model also saved as main threat_detector.pkl")
    else:
        model_path = f"{model_dir}/threat_detector_baseline.pkl"
        joblib.dump(model, model_path)
        print(f"💾 Baseline model saved to {model_path}")
    
    # Test with example patterns
    print(f"\n🧪 Testing with Example Patterns:")
    
    test_cases = [
        # [file_size_kb, name_entropy, access_frequency, is_off_hours, num_special_chars]
        ([500, 3.2, 2, 0, 0], "Normal business document"),
        ([50, 4.5, 1, 0, 0], "Moderately suspicious filename"),
        ([5, 4.8, 100, 1, 5], "Highly suspicious pattern"),
        ([2000, 2.5, 5, 0, 1], "Large normal file"),
        ([1, 4.9, 150, 1, 8], "Malware-like pattern"),
    ]
    
    for features, description in test_cases:
        pred = model.predict([features])[0]
        prob = model.predict_proba([features])[0]
        confidence = max(prob)
        result = "🚨 Suspicious" if pred == 1 else "✅ Normal"
        print(f"   {description:25s}: {result} (confidence: {confidence:.1%})")
    
    return True, model_path

if __name__ == "__main__":
    success, model_path = train_improved_threat_detection_model()
    if success:
        print(f"\n🎉 Enhanced ML Threat Detection Model Ready!")
        print(f"📁 Model saved: {model_path}")
        print(f"🔒 SecureVault now has improved AI security!")
        print(f"⚡ Ready for deployment with enhanced threat detection!")
    else:
        print(f"\n❌ Enhanced model training failed")