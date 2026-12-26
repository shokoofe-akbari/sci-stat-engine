# Statistics Engine

Get a first look at a scientific dataset before choosing a statistical model. Statistics Engine profiles each column in a CSV file, reports blank cells and descriptive summaries, and emits structured JSON for inspection or a downstream dashboard.

## Quick start

Requires Python 3.12; no third-party packages are needed. From the repository root, create a UTF-8 file named `example.csv` with these synthetic measurements:

```csv
measurement,group
1,A
2,B
3,A
,B
```

Then run:

```bash
python stat_engine.py example.csv | python -m json.tool
```

The report contains four rows. Selected fields from its `columns` array are:

| Column | Kind | Observed | Missing | Summary |
| --- | --- | ---: | ---: | --- |
| measurement | numeric | 3 | 1 | Mean 2.0, median 2.0, sample SD 1.0, Q1 1.5, Q3 2.5 |
| group | non_numeric | 4 | 0 | 2 distinct values: A (2) and B (2) |

For a machine-readable file rather than formatted terminal output, run `python stat_engine.py example.csv > report.json`. The output includes a schema version, method name, per-column summaries, and warnings.

## What the summary means

- Empty or whitespace-only cells count as missing; entirely blank columns have kind `empty`.
- A nonempty column is numeric only if every observed value parses to a finite number with absolute value at most 10^150. Numeric columns report mean, median, sample standard deviation (null for a single value), range, inclusive quartiles, and histogram counts.
- Other columns are summarized as non-numeric, with distinct-value count, up to 10 most common values and the count that could not be parsed as finite supported numbers.
- Types are inferred from the data, not declared by the user. Numeric identifiers and coded categories may need manual interpretation.

## Input and validation

The parser accepts UTF-8 CSV files (with or without a UTF-8 BOM). It requires 1–200 unique, nonempty column labels and rows matching the header width. Files are limited to 10 MB and 100,000 data rows. Malformed CSV or invalid headers and row widths are rejected.

## Tests

```bash
python -m unittest discover -v
```

The included test checks known numerical summaries, missingness, histogram counts, categorical distinct counts and rejection of duplicate headers.

## Scope and attribution

This is exploratory, descriptive analysis, not an automatic decision about statistical significance or regression. Study design, outcome, and assumptions must be specified before choosing an inferential test or model. The output is not a substitute for checking the data and its measurement scales.

Part of the private Scientific Dashboard prototype. Initial implementation is AI-assisted; automated tests are separate from authored contributions.
