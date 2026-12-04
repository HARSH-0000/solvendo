# Problem A: Company Registry Reconciliation

## Approach
1. Normalize registry fields without imputing missing values.
2. Build three sorted indexes over the B registry: normalized name, sorted name tokens, and compact name.
3. For each A record, inspect a fixed neighbourhood around its insertion point in each index.
4. Rank the bounded candidate set with RapidFuzz and score the best candidates using available fields.
5. Enforce one-to-one assignments and write a two-column, headerless CSV.

## Runtime design
Candidate generation does not build a 50,000 x 50,000 matrix and does not perform sparse matrix multiplication. With the default radius of 15, each A record inspects at most 3 x 31 = 93 B-record candidates before ranking. At 50,000 A records, this bounds candidate-ranking comparisons to at most 4.65 million, plus at most 1.5 million pair-scoring operations (top_k=30).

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

Optional tuning:
```bash
python problem_a/main.py --top-k 30 --threshold 0.84
```

The checker verifies output format, not match accuracy. `sample_key.csv` is used only for offline evaluation and is not read by the production matcher.
