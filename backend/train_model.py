"""Evaluate a repeatable split of the same data used by the service."""

import argparse
import json
import os
from collections import Counter

from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from dataset import load_rows
from ml_core import features, fit


def evaluate(rows):
    labels = [label for _, label in rows]
    counts = Counter(labels)
    if min(counts.values()) < 2:
        raise ValueError("Evaluation needs at least two samples per label")
    train, test = train_test_split(
        rows, test_size=max(len(counts), round(len(rows) * 0.2)), stratify=labels, random_state=42
    )
    classifier = fit(train)
    expected = [label for _, label in test]
    predicted = classifier.predict([features(data) for data, _ in test])
    order = sorted(counts)
    return {
        "train_size": len(train),
        "test_size": len(test),
        "labels": order,
        "matrix": confusion_matrix(expected, predicted, labels=order).tolist(),
        "report": classification_report(
            expected, predicted, labels=order, output_dict=True, zero_division=0
        ),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", default=os.getenv("ENOSE_DATASET"), help="Labeled readings")
    args = parser.parse_args()
    try:
        result = evaluate(load_rows(args.csv))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    result["source"] = "csv" if args.csv else "synthetic"
    print(json.dumps(result, indent=2))
