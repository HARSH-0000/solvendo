"""Inspect the Problem A input datasets before building the matcher.

Run from the repository root:
    python problem_a/src/inspect_data.py
"""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "problem_a" / "data"
INPUT_FILES = ("register_a.csv", "register_b.csv", "sample_key.csv")


def inspect_csv(filename: str) -> None:
    path = DATA_DIR / filename

    print("\n" + "=" * 72)
    print(f"FILE: {filename}")
    print("=" * 72)

    if not path.is_file():
        print(f"Missing file: {path}")
        return

    try:
        # Read identifiers as strings so leading zeros are not lost.
        df = pd.read_csv(path, dtype="string")
    except Exception as exc:
        print(f"Could not read {path}: {exc}")
        return

    print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    print("\nColumns and data types:")
    print(df.dtypes.to_string())

    print("\nMissing values:")
    missing = pd.DataFrame(
        {
            "missing_count": df.isna().sum(),
            "missing_percent": (df.isna().mean() * 100).round(2),
        }
    )
    print(missing.to_string())

    print(f"\nExact duplicate rows: {df.duplicated().sum():,}")

    if "record_id" in df.columns:
        duplicate_ids = df["record_id"].duplicated().sum()
        print(f"Duplicate record_id values: {duplicate_ids:,}")

    print("\nFirst 5 records:")
    print(df.head().to_string(index=False))


def main() -> None:
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Data directory: {DATA_DIR}")

    for filename in INPUT_FILES:
        inspect_csv(filename)


if __name__ == "__main__":
    main()
