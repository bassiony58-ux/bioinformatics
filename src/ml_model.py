import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, classification_report

def train_and_evaluate(features_csv):
    if not os.path.exists(features_csv):
        print(f"Error: {features_csv} not found. Run feature_extraction.py first.")
        return
        
    # Load dataset
    df = pd.read_csv(features_csv)
    
    if len(df) < 2:
        print("Not enough samples for machine learning.")
        return
        
    print(f"Loaded {len(df)} samples.")
    
    # Preprocessing
    # Drop non-feature columns
    X = df.drop(columns=['Sample', 'Class Label'])
    y = df['Class Label']
    
    # Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    
    # Train Classifier
    print("Training Random Forest Classifier...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    # Predictions
    y_pred = clf.predict(X_test)
    
    # Evaluation
    acc = accuracy_score(y_test, y_pred)
    # Using macro average since we have Healthy and Disease classes and want overall precision/recall
    prec = precision_score(y_test, y_pred, average='macro', zero_division=0)
    rec = recall_score(y_test, y_pred, average='macro', zero_division=0)
    
    print("\n--- Model Evaluation Summary ---")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}\n")
    
    print("Detailed Classification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))

if __name__ == "__main__":
    results_dir = os.path.join(os.path.dirname(__file__), "..", "results")
    features_csv = os.path.join(results_dir, "features.csv")
    
    train_and_evaluate(features_csv)
