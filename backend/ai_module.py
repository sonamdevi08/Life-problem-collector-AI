"""
AI / NLP module (Step 4)
==========================
Ye woh part hai jo original project mein fake tha (sirf JS keyword
matching). Ab yahan real Python ML/NLP use ho raha hai:

- Category  -> trained scikit-learn TF-IDF + Naive Bayes classifier
- Frequency -> regex pattern detection (Hindi/English mixed text)
- Severity  -> regex pattern detection
- Sentiment -> VADER (rule-based sentiment intensity analyzer)
"""

import os
import re
import joblib
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "category_model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "model", "vectorizer.pkl")

_sentiment_analyzer = SentimentIntensityAnalyzer()
_model = None
_vectorizer = None


class ModelNotTrainedError(Exception):
    pass


def _load_model():
    global _model, _vectorizer
    if _model is None or _vectorizer is None:
        if not (os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH)):
            raise ModelNotTrainedError(
                "Category model not found. Run `python train_model.py` first."
            )
        _model = joblib.load(MODEL_PATH)
        _vectorizer = joblib.load(VECTORIZER_PATH)
    return _model, _vectorizer


def classify_category(text: str) -> str:
    model, vectorizer = _load_model()
    X = vectorizer.transform([text])
    return model.predict(X)[0]


FREQUENCY_RULES = [
    (r"roz|daily|every ?day|har roz", "Daily"),
    (r"hafte|weekly|har hafte|week", "Weekly"),
    (r"mahine|monthly|har mahine|month", "Monthly"),
]


def detect_frequency(text: str) -> str:
    lower = text.lower()
    for pattern, label in FREQUENCY_RULES:
        if re.search(pattern, lower):
            return label
    return "One Time"


def detect_severity(text: str) -> str:
    lower = text.lower()
    if re.search(r"emergency|serious|bahut|bohot|zyada|critical|khatarnak", lower):
        return "Critical"
    if re.search(r"thoda|kam|minor|small", lower):
        return "Low"
    return "Medium"


def analyze_sentiment(text: str) -> str:
    """VADER compound score se Positive/Negative/Neutral decide karta hai."""
    scores = _sentiment_analyzer.polarity_scores(text)
    compound = scores["compound"]
    if compound >= 0.05:
        return "Positive"
    if compound <= -0.05:
        return "Negative"
    return "Neutral"


def full_analysis(text: str) -> dict:
    return {
        "category": classify_category(text),
        "frequency": detect_frequency(text),
        "severity": detect_severity(text),
        "sentiment": analyze_sentiment(text),
    }
