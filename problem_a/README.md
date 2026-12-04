# Problem A: Company Registry Reconciliation

## Approach
1. Preserve raw values and create normalized comparison fields.
2. Generate 30 likely candidates per A record using character n-gram TF-IDF.
3. Score name, jurisdiction, city, address, incorporation year, and registry reference.
4. Ignore missing comparisons and renormalize weights over observed fields.
5. Apply conservative acceptance rules and enforce one-to-one assignments.
6. Write the required two-column, headerless CSV.

## Setup
From the repository root:
```bash
python -m pip install -r problem_a/requirements.txt
```
Place `register_a.csv` and `register_b.csv` in `problem_a/data/`. Keep assignment datasets out of Git.

## Run
```bash
python problem_a/main.py
```
Optional:
```bash
python problem_a/main.py --threshold 0.84 --top-k 30 --output matches.csv
```
The default output is `matches.csv` at the repository root.

## Format validation
Run the assignment's checker:
```bash
python check_format.py matches.csv
```
The checker verifies format, not matching accuracy. `sample_key.csv` is for evaluation only and is not read by the production matcher.

## Constraints and design
- Offline; no API or language model.
- One CPU worker for candidate retrieval.
- No all-pairs comparison.
- Missing fields are not imputed or treated as mismatches.
- Ambiguous records are omitted rather than forced into incorrect pairs.
- Thresholds are configurable and should be calibrated against permitted labelled data.
