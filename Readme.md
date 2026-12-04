Solvendo: Registry Reconciliation & Claim Verification
A two-part data engineering and verification assignment covering
company entity resolution and evidence-based factual claim
verification.
Overview
This repository contains solutions for:
1. Problem A -- The Reconciler: Match company records across two
   registries, handling inconsistent text, missing attributes, and
   one-to-one assignment constraints.
2. Problem B -- The Verifier: Assess 30 factual claims and classify
   each as supported, contradicted, or unverifiable using
   primary-source evidence.
Repository Structure
solvendo/
├── problem_a/
│   ├── data/
│   │   ├── register_a.csv
│   │   ├── register_b.csv
│   │   └── sample_key.csv
│   ├── src/
│   │   ├── normalization.py
│   │   ├── candidate_generation.py
│   │   ├── scoring.py
│   │   ├── matching.py
│   │   └── evaluation.py
│   ├── main.py
│   ├── evaluate.py
│   └── check_format.py
├── problem_b/
│   ├── claims.json
│   ├── answers.json
│   ├── evidence_register.md
│   └── check_format.py
├── requirements.txt
└── README.md
Problem A: The Reconciler
Objective
Identify matching companies between two registries, each containing
50,000 records, and produce a one-to-one mapping.
Approach
The matching pipeline consists of:
1. Normalization: Standardize company names and other textual
   attributes to reduce formatting differences.
2. Candidate generation: Use bounded sorted-neighbourhood indexes
   over normalized name representations to retrieve likely candidates
   efficiently.
3. Similarity scoring: Apply fuzzy string similarity with RapidFuzz
   and combine available field signals.
4. Missing-value handling: Score using available attributes rather
   than treating missing values as mismatches.
5. One-to-one assignment: Prevent an A record or B record from
   appearing in multiple output pairs.
The provided sample_key.csv is used for evaluation, not as an input to
the production matching process.
Run
From the repository root:
python problem_a/main.py --data-dir problem_a/data --output matches.csv
Validate Output Format
python problem_a/check_format.py matches.csv
The output file contains two columns, without a header, and is checked
for duplicate identifiers.
Evaluate
python problem_a/evaluate.py --matches matches.csv --sample-key problem_a/data/sample_key.csv
Evaluation reports labelled-subset precision, recall, F1, missed
labelled matches, and duplicate prediction identifiers.
Final Results
  Metric                                          Result
  Records in Registry A                           50,000
Records in Registry B                           50,000
Generated one-to-one matches                    27,560
Labelled pairs                                   1,580
Correct matches on labelled subset               1,265
Labelled-subset precision                       97.38%
Labelled-subset recall                          80.06%
Labelled-subset F1                              87.88%
Duplicate A identifiers                              0
Duplicate B identifiers                              0
Previously measured runtime            ~29.31 seconds

Evaluation note: Precision, recall, and F1 are calculated on the
provided labelled subset. They should not be interpreted as measurements
over all 50,000 records.
Problem B: The Verifier
Objective
Evaluate 30 factual claims and return a structured verdict supported by
source evidence.
Output Schema
Each answer in problem_b/answers.json contains:
- claim_id
- verdict
- confidence
- primary_source
- reasoning
Allowed verdicts:
- supported
- contradicted
- unverifiable
Final Verdict Distribution
  Verdict          Number of claims
  Supported                      13
Contradicted                   11
Unverifiable                    6
Total                  30
Validate
From the repository root:
python problem_b/check_format.py problem_b/answers.json problem_b/claims.json
The checker validates the JSON structure, required fields, verdict
values, confidence ranges, and claim coverage. It does not
independently verify factual correctness.

See [evidence_register.md](problem_b/evidence_register.md)
for the evidence register.
Dependencies
Install the project dependencies from the repository root:
python -m pip install -r requirements.txt
Use Python 3.10 or later unless the dependency configuration specifies a
narrower supported version.
Full Validation Workflow
Run the following commands from the repository root:
# Problem A: generate matches
python problem_a/main.py --data-dir problem_a/data --output matches.csv

# Problem A: validate output format
python problem_a/check_format.py matches.csv

# Problem A: evaluate against labelled sample
python problem_a/evaluate.py --matches matches.csv --sample-key problem_a/data/sample_key.csv

# Problem B: validate answer structure
python problem_b/check_format.py problem_b/answers.json problem_b/claims.json
