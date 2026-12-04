# Problem B: Evidence-based claim verification

## Setup

Problem B uses only Python standard-library modules, so it has no third-party package dependencies. From the repository root, you can run the checker directly:

```bash
python problem_b/check_format.py problem_b/answers.json problem_b/claims.json
```

The repository-level `requirements.txt` installs the third-party dependencies needed by Problem A.

## Result

`answers.json` contains one verdict for each of the 30 supplied claims, evaluated as of **4 December 2026**. Verdicts are limited to `supported`, `contradicted`, and `unverifiable`. The `primary_source` field points to the controlling primary record where available. For claims that depend on private or confidential information, it records that no public primary evidence was identified.

## Verification rules

1. Prefer treaty depositary records, treaty texts, official organization membership records, and official government/organization statements.
2. Verify the claim as written, including dates, counts, legal action types, and qualifiers such as “currently”, “only once”, or “100th”. A statement that confuses signatories with parties is not treated as supported.
3. Use `contradicted` only where an authoritative record affirmatively conflicts with a material part of the claim.
4. Use `unverifiable` when the assertion depends on private statements, confidential annexes, unpublished internal assessments, or undocumented meeting records. Absence of public evidence is not treated as proof of falsity.
5. Confidence is the estimated probability that the assigned verdict is correct, not a measure of source prestige. Direct official records support higher confidence; claims whose truth cannot be established publicly receive lower confidence.

## Run the format checker

From the repository root:

```bash
python problem_b/check_format.py problem_b/answers.json problem_b/claims.json
```

The provided checker validates JSON shape and required fields only. It does not assess the accuracy of the verdicts or confidence calibration.

## Important count distinctions

- Rome Statute: 137 signatories, 125 States Parties.
- Arms Trade Treaty: 130 signatories, 118 States Parties.
- Treaty on the Prohibition of Nuclear Weapons: 96 signatories, 75 States Parties.
- BBNJ Agreement: 145 signatories, 117 Parties (UN Treaty Collection status dated 4 December 2026).
- WTO: 166 members; Comoros became the 165th and Timor-Leste the 166th.

These distinctions account for several deliberately similar-looking claims.
