import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
import os

# Paths
TRAIN_PATH = r"c:\RADHEE\HLCA_DEMO\train.csv"
TEST_PATH = r"c:\RADHEE\HLCA_DEMO\test.csv"
MODEL_SAVE_PATH = r"c:\RADHEE\HLCA_DEMO\backend\trained_model.joblib"

def train_model():
    print("Loading datasets...")
    # Load data (handling potential encoding issues)
    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)
    
    # Map labels: OFF -> 1, NOT -> 0
    y_train = train_df['subtask_a'].map({'OFF': 1, 'NOT': 0})
    y_test = test_df['subtask_a'].map({'OFF': 1, 'NOT': 0})
    
    # Clean NaN values
    train_df = train_df.dropna(subset=['tweet', 'subtask_a'])
    test_df = test_df.dropna(subset=['tweet', 'subtask_a'])
    
    X_train = train_df['tweet']
    X_test = test_df['tweet']
    
    print(f"Training on {len(X_train)} samples...")
    
    # Create a pipeline: TF-IDF + Logistic Regression
    # We use n-grams (1, 2) to capture context like "stupid idiot"
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=5000, stop_words='english', ngram_range=(1, 2))),
        ('clf', LogisticRegression(solver='liblinear'))
    ])
    
    # Fit
    pipeline.fit(X_train, y_train)
    
    # Evaluate
    print("Evaluating model...")
    y_pred = pipeline.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    # Save the model
    print(f"Saving model to {MODEL_SAVE_PATH}...")
    joblib.dump(pipeline, MODEL_SAVE_PATH)
    print("Training Complete!")

if __name__ == "__main__":
    # Ensure dependencies are installed
    # os.system("pip install pandas scikit-learn joblib")
    train_model()
