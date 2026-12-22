"""Evaluate a repeatable split of the same data used by the service."""

import argparse
import csv
import json
import os
from collections import Counter

from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from dataset import load_rows
from ml_core import features, fit
from telemetry import CHANNELS


def split_sessions(path, rows, holdout):
    if not path:
        raise ValueError("Use --csv and a session column with --holdout")
    train, test = [], []
    seen = set()
    with open(path, encoding="utf-8-sig", newline="") as file:
        for raw, row in zip(csv.DictReader(file), rows, strict=True):
            session = raw.get("session")
            if not session:
                raise ValueError("Missing session identifier")
            seen.add(session)
            (test if session in holdout else train).append(row)
    if set(holdout) - seen:
        raise ValueError("Unknown session in holdout")
    if not test or not train:
        raise ValueError("Hold out at least one session and leave training sessions")
    train_labels = {label for _, label in train}
    if len(train_labels) < 2 or any(label not in train_labels for _, label in test):
        raise ValueError("Training sessions must include at least two labels and cover test labels")
    return train, test


def evaluate(rows, path=None, holdout=None):
    labels = [label for _, label in rows]
    counts = Counter(labels)
    if holdout:
        train, test = split_sessions(path, rows, holdout)
    else:
        if min(counts.values()) < 2:
            raise ValueError("Evaluation needs at least two samples per label")
        train, test = train_test_split(
            rows,
            test_size=max(len(counts), round(len(rows) * 0.2)),
            stratify=labels,
            random_state=42,
        )
    classifier = fit(train)
    expected = [label for _, label in test]
    predicted = classifier.predict([features(data) for data, _ in test])
    order = sorted(counts)
    return {
        "feature_importance": dict(zip(CHANNELS, classifier.feature_importances_, strict=True)),
        "train_counts": dict(Counter(label for _, label in train)),
        "test_counts": dict(Counter(expected)),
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
    parser.add_argument("--holdout", nargs="+", help="Session IDs reserved for evaluation")
    args = parser.parse_args()
    try:
        result = evaluate(load_rows(args.csv), args.csv, args.holdout)
        result["holdout"] = args.holdout or "stratified random split"
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    result["source"] = "csv" if args.csv else "synthetic"
    print(json.dumps(result, indent=2))
