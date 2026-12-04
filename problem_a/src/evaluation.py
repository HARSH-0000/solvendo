"""Evaluate predictions against the supplied sample key."""
import pandas as pd

def evaluate(matches: pd.DataFrame, sample_key: pd.DataFrame):
    truth = sample_key.dropna(subset=["b_record_id"])
    predicted = matches.drop_duplicates(["a_record_id"])
    merged = truth.merge(predicted, on="a_record_id", how="left", suffixes=("_true", "_pred"))
    correct = int((merged["b_record_id_true"] == merged["b_record_id_pred"]).sum())
    return {"labelled_pairs": len(truth), "predicted_pairs": len(predicted), "correct_pairs_on_sample": correct,
            "sample_precision": correct / len(predicted) if len(predicted) else 0.0,
            "sample_recall": correct / len(truth) if len(truth) else 0.0}
