import json
import re
import joblib

from pathlib import Path
from functools import lru_cache


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR / "models" / "phishing_model.joblib"
)

METRICS_PATH = (
    BASE_DIR / "models" / "metrics.json"
)


def model_exists():
    """Check whether a trained model is available."""

    return MODEL_PATH.exists()


@lru_cache(maxsize=1)
def load_model():
    """Load the trained machine learning model."""

    if not model_exists():

        raise FileNotFoundError(
            "The phishing model has not been trained. "
            "Run training/train_model.py first."
        )

    return joblib.load(MODEL_PATH)


def get_model_metrics():
    """Retrieve saved model evaluation statistics."""

    if not METRICS_PATH.exists():
        return None

    with open(
        METRICS_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def analyze_email(subject, body):
    """Classify an email using local machine learning."""

    if not body or not body.strip():
        raise ValueError(
            "Email body cannot be empty."
        )

    model = load_model()

    # Combine subject and body
    email_text = f"{subject or ''}\n{body}"

    # Apply the same normalization used for training
    email_text = re.sub(
        r"\s+",
        " ",
        email_text
    ).strip()[:50000]

    # Predict classification
    prediction = model.predict(
        [email_text]
    )[0]

    # Retrieve model probabilities
    probabilities = model.predict_proba(
        [email_text]
    )[0]

    class_probabilities = {
        label: float(probability)
        for label, probability in zip(
            model.classes_,
            probabilities
        )
    }

    confidence = class_probabilities[prediction]

    return {
        "prediction": str(prediction),
        "confidence": confidence,
        "phishing_probability": (
            class_probabilities["Phishing"]
        ),
        "legitimate_probability": (
            class_probabilities["Legitimate"]
        )
    }