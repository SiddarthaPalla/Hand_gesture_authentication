import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import os

# Path to dataset
DATASET_PATH = "dataset/gestures.csv"
MODEL_PATH = "models/gesture_model.pkl"

# Make sure models folder exists
os.makedirs("models", exist_ok=True)

# Load dataset
print("[INFO] Loading dataset...")
df = pd.read_csv(DATASET_PATH, header=None)

# First column is label, rest are features
y = df.iloc[:, 0]   # gesture labels
X = df.iloc[:, 1:]  # landmark features

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
print("[INFO] Training model...")
clf = RandomForestClassifier(n_estimators=200, random_state=42)
clf.fit(X_train, y_train)

# Evaluate
y_pred = clf.predict(X_test)
print("[INFO] Model Evaluation:")
print(classification_report(y_test, y_pred))
print("Accuracy:", accuracy_score(y_test, y_pred))

# Save model
joblib.dump(clf, MODEL_PATH)
print(f"[INFO] Model saved to {MODEL_PATH}")
