"""Run Problem A entity resolution."""
import argparse
import csv
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.matching import match_records
from src.normalization import normalize_frame

def read_registry(path: Path, prefix: str):
    frame = pd.read_csv(path, dtype="string", keep_default_na=True)
    required = {"record_id", "name", "jurisdiction", "city", "address_line", "incorporated", "registry_ref"}
    missing = required.difference(frame.columns)
    if missing: raise ValueError(f"{path} is missing required columns: {sorted(missing)}")
    frame = frame.drop_duplicates(subset=["record_id"], keep="first").copy()
    invalid = ~frame["record_id"].fillna("").str.match(rf"^{prefix}\d{{6}}$")
    if invalid.any(): raise ValueError(f"{path} contains {int(invalid.sum())} invalid record IDs")
    return normalize_frame(frame.fillna(""))

def main():
    parser = argparse.ArgumentParser(description="Resolve entities between two company registries.")
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=ROOT.parent / "matches.csv")
    parser.add_argument("--threshold", type=float, default=0.84)
    parser.add_argument("--top-k", type=int, default=30)
    args = parser.parse_args()
    a = read_registry(args.data_dir / "register_a.csv", "A")
    b = read_registry(args.data_dir / "register_b.csv", "B")
    matches = match_records(a, b, top_k=args.top_k, threshold=args.threshold)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    matches.to_csv(args.output, index=False, header=False, quoting=csv.QUOTE_MINIMAL)
    print(f"Loaded {len(a):,} A records and {len(b):,} B records.")
    print(f"Wrote {len(matches):,} one-to-one matches to {args.output}.")

if __name__ == "__main__": main()
