# Did the extraction keep both follow-up visits?

A model extracts one row from a clinical trial table. The counts look plausible,
but they belong to a different visit. What would a reviewer need to catch that?

This small NLP evaluation example checks structured output against a labeled
table. It isolates one failure mode from my work on LLM-assisted paper review.
All numbers and model outputs here are invented. No patient data, paper text,
model calls or external services are involved.

## Fictional source | Table 1

Participants who completed a study questionnaire, by follow-up visit.

| Source row | Visit | Group A | Group B |
| --- | --- | --- | --- |
| T1a | Week 4 | 12 of 50 | 10 of 50 |
| T1b | Week 12 | 18 of 48 | 15 of 50 |

The [reference CSV](reference.csv) is a manual transcription of the table.
Each group has an event count and a denominator. A correct extraction must keep
the source row, visit, counts and denominators together.

## Run locally

Python 3.10 or newer, standard library only. From the repository root, run

```sh
python review.py
python -m unittest -v
```

The replay starts with a [simulated extraction](merged.json) that labels the
week 12 counts as week 4 and omits the second row. Then it runs a
[corrected extraction](corrected.json).

| Candidate | Review outcome |
| --- | --- |
| Merged | Flag three mismatched values in T1a and the missing T1b. Withhold calculations. |
| Corrected | Group A minus group B is +4.0 percentage points at week 4 and +7.5 at week 12. |

The second difference is 100 times (18/48 minus 15/50). Reusing the first
denominator would produce a different answer. That is why the checker compares
the original fractions before computing differences.

## Check a new candidate

Copy `corrected.json`, change one value and run `python review.py candidate.json`.
A single candidate returns exit status 1 for a discrepancy and 0 for a match.
Use the same JSON array format. Each object must have one string row ID and five
integer fields as shown in the example. The checker ignores row order and flags
missing, duplicate, unexpected or changed rows. Values are checked against a
fixed labeled example, so a reviewer still needs to verify the labels.

This example evaluates extraction fidelity. It does not parse PDFs, measure
model accuracy, assess a paper's credibility or draw clinical conclusions.
