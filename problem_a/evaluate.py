#!/usr/bin/env python3
"""Evaluate headerless Problem A predictions against known sample-key pairs.

The sample key is evaluation-only and is never imported by the production matcher.
"""
import argparse
import csv
from pathlib import Path


def read_predictions(path: Path):
    predictions = {}
    duplicate_a = set()
    duplicate_b = set()
    seen_b = set()
    all_rows = 0

    with path.open(newline="", encoding="utf-8-sig") as handle:
        for line_number, row in enumerate(csv.reader(handle), start=1):
            if not row or (len(row) == 1 and not row[0].strip()):
                continue
            if len(row) != 2:
                raise ValueError(f"{path}:{line_number}: expected exactly 2 columns")
            a_id, b_id = (value.strip() for value in row)
            all_rows += 1
            if a_id in predictions:
                duplicate_a.add(a_id)
            if b_id in seen_b:
                duplicate_b.add(b_id)
            seen_b.add(b_id)
            predictions[a_id] = b_id

    return predictions, all_rows, duplicate_a, duplicate_b


def read_truth(path: Path):
    truth = {}
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"a_record_id", "b_record_id"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(
                f"{path}: expected columns a_record_id and b_record_id"
            )
        for row in reader:
            a_id = (row.get("a_record_id") or "").strip()
            b_id = (row.get("b_record_id") or "").strip()
            if a_id and b_id:
                truth[a_id] = b_id
    return truth


def evaluate(prediction_path: Path, sample_key_path: Path):
    predictions, total_predictions, duplicate_a, duplicate_b = read_predictions(
        prediction_path
    )
    truth = read_truth(sample_key_path)

    labelled_predictions = {
        a_id: b_id for a_id, b_id in predictions.items() if a_id in truth
    }
    correct = sum(
        truth[a_id] == b_id for a_id, b_id in labelled_predictions.items()
    )
    precision = correct / len(labelled_predictions) if labelled_predictions else 0.0
    recall = correct / len(truth) if truth else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )

    print(f"Labelled pairs: {len(truth):,}")
    print(f"Total predictions: {total_predictions:,}")
    print(f"Predictions on labelled A records: {len(labelled_predictions):,}")
    print(f"Correct matches: {correct:,}")
    print(f"Missed labelled matches: {len(truth) - correct:,}")
    print(f"Predictions outside labelled A records: {total_predictions - len(labelled_predictions):,}")
    print(f"Precision (labelled subset): {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1: {f1:.4f}")
    print(f"Duplicate A IDs: {len(duplicate_a):,}")
    print(f"Duplicate B IDs: {len(duplicate_b):,}")

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate Problem A matches against sample_key.csv."
    )
    parser.add_argument("--matches", type=Path, default=Path("matches.csv"))
    parser.add_argument(
        "--sample-key",
        type=Path,
        default=Path("problem_a/data/sample_key.csv"),
    )
    args = parser.parse_args()
    evaluate(args.matches, args.sample_key)


if __name__ == "__main__":
    main()
