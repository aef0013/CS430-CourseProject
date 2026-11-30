import json
import joblib
import pandas as pd
import sklearn

from pathlib import Path
from datetime import datetime, timezone

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "Phishing_Email.csv"

MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "phishing_model.joblib"
METRICS_PATH = MODEL_DIR / "metrics.json"


def train_model():

    print("Starting phishing model training...")

    # Verify dataset exists
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    # Load dataset
    print("\nLoading dataset...")

    df = pd.read_csv(DATA_PATH)

    print(f"Original records: {len(df):,}")

    # Select required columns
    df = df[["Email Text", "Email Type"]].copy()

    # Remove missing values
    df = df.dropna()

    # Rename columns
    df = df.rename(columns={
        "Email Text": "text",
        "Email Type": "label"
    })

    # Normalize email classifications
    df["label"] = df["label"].str.strip().map({
        "Safe Email": "Legitimate",
        "Phishing Email": "Phishing"
    })

    # Remove invalid classifications
    df = df.dropna(subset=["label"])

    # Normalize whitespace
    df["text"] = (
        df["text"]
        .astype(str)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # Remove empty emails
    df = df[df["text"].str.len() > 0].copy()

    # Limit unusually large email records
    df["text"] = df["text"].str.slice(0, 50000)

    # Create a normalized deduplication key
    df["text_key"] = df["text"].str.lower()

    # Remove identical emails with conflicting labels
    label_counts = df.groupby("text_key")["label"].transform(
        "nunique"
    )

    df = df[label_counts == 1]

    # Remove duplicate email text
    df = df.drop_duplicates(
        subset=["text_key"]
    )

    print(f"Cleaned records: {len(df):,}")

    print("\nClass distribution:")
    print(df["label"].value_counts())

    # Features and target
    X = df["text"]
    y = df["label"]

    # Split dataset into training and testing data
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(f"\nTraining records: {len(X_train):,}")
    print(f"Testing records: {len(X_test):,}")

    # Create machine learning pipeline
    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                max_features=30000,
                ngram_range=(1, 2),
                min_df=2,
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    # Train model
    print("\nTraining machine learning model...")

    model.fit(X_train, y_train)

    # Evaluate model
    print("\nEvaluating model...")

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test, predictions
    )

    precision = precision_score(
        y_test,
        predictions,
        pos_label="Phishing",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        pos_label="Phishing",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        pos_label="Phishing",
        zero_division=0
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=["Legitimate", "Phishing"]
    )

    print("\nModel Performance")
    print("-" * 40)

    print(f"Accuracy:  {accuracy:.2%}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall:    {recall:.2%}")
    print(f"F1 Score:  {f1:.2%}")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    print("\nConfusion Matrix:")
    print(matrix)

    # Create model directory
    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save the entire trained pipeline
    joblib.dump(
        model,
        MODEL_PATH,
        compress=3
    )

    # Save model statistics
    metrics = {
        "model_name": "Logistic Regression",
        "vectorizer": "TF-IDF",
        "dataset": "Phishing_Email.csv",
        "total_records": int(len(df)),
        "training_records": int(len(X_train)),
        "testing_records": int(len(X_test)),
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "confusion_matrix": matrix.tolist(),
        "class_labels": [
            "Legitimate",
            "Phishing"
        ],
        "sklearn_version": sklearn.__version__,
        "trained_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    with open(
        METRICS_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metrics,
            file,
            indent=4
        )

    print("\nTraining completed successfully!")

    print(f"Model saved to: {MODEL_PATH}")
    print(f"Metrics saved to: {METRICS_PATH}")


if __name__ == "__main__":
    train_model()