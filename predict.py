import os
import joblib
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(BASE_DIR, "complaint_classifier.pkl")
vectorizer_path = os.path.join(BASE_DIR, "vectorizer.pkl")

model = joblib.load(model_path)
vectorizer = joblib.load(vectorizer_path)


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9 ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def predict_category(text):
    cleaned_text = clean_text(text)

    vector = vectorizer.transform([cleaned_text])

    category = model.predict(vector)[0]
    confidence = model.predict_proba(vector).max() * 100

    return category, confidence