#!/usr/bin/env python3
"""Validate the required Problem A matches.csv format."""
import csv
import re
import sys

A_RE = re.compile(r"^A\d{6}$")
B_RE = re.compile(r"^B\d{6}$")

def main(path):
    problems, seen, rows = [], set(), 0
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            for line, row in enumerate(csv.reader(handle), start=1):
                if not row or (len(row) == 1 and not row[0].strip()):
                    continue
                rows += 1
                if line == 1 and row[:2] == ["a_record_id", "b_record_id"]:
                    problems.append("line 1: matches.csv must not contain a header")
                    continue
                if len(row) != 2:
                    problems.append(f"line {line}: expected exactly 2 columns")
                    continue
                a_id, b_id = row[0].strip(), row[1].strip()
                if not A_RE.fullmatch(a_id): problems.append(f"line {line}: invalid A ID {a_id!r}")
                if not B_RE.fullmatch(b_id): problems.append(f"line {line}: invalid B ID {b_id!r}")
                if (a_id, b_id) in seen: problems.append(f"line {line}: duplicate pair")
                seen.add((a_id, b_id))
                if len(problems) > 20: break
    except FileNotFoundError:
        print(f"FAIL: no such file: {path}")
        return 1
    if not rows:
        print("FAIL: output is empty")
        return 1
    if problems:
        print("\n".join(problems))
        return 1
    print(f"OK: {len(seen):,} unique pairs; format only, not accuracy.")
    return 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python problem_a/check_format.py matches.csv")
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
