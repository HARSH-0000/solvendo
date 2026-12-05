# Problem A: Company Registry Reconciliation

## Approach
1. Normalize registry fields without imputing missing values.
2. Build three sorted indexes over the B registry: normalized name, sorted name tokens, and compact name.
3. For each A record, inspect a fixed neighbourhood around its insertion point in each index.
4. Rank the bounded candidate set with RapidFuzz and score the best candidates using available fields.
5. Enforce one-to-one assignments and write a two-column, headerless CSV.


This is a bounded-work design, not a hardware-independent wall-clock guarantee. The 90-second target must be confirmed on the assignment machine and full input files. Increasing radius/top_k improves candidate recall but increases runtime.

## Setup
From the repository root:
```bash
python -m pip install -r requirements.txt
```

Place `register_a.csv` and `register_b.csv` in `problem_a/data/`.

## Run
```bash
python problem_a/main.py --data-dir problem_a/data --output matches.csv
python problem_a/check_format.py matches.csv
```

