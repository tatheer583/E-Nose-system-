"""Train from transparent inputs instead of deserializing a binary model."""

from sklearn.ensemble import RandomForestClassifier

from dataset import load_rows
from telemetry import CHANNELS


def features(data):
    return [data[key] for key in CHANNELS]


def fit(rows):
    return RandomForestClassifier(n_estimators=100, random_state=42).fit(
        [features(data) for data, _ in rows], [label for _, label in rows]
    )


class MLCore:
    def __init__(self, dataset=None):
        self.source = "csv" if dataset else "synthetic"
        rows = load_rows(dataset)
        self.samples = len(rows)
        self.model = fit(rows)

    def classify(self, data):
        scores = self.model.predict_proba([features(data)])[0]
        winner = scores.argmax()
        return str(self.model.classes_[winner]), round(float(scores[winner]), 4)

    def predict(self, data):
        return self.classify(data)[0]
