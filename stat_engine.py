"""Describe finite CSV data; no inferential test is selected automatically."""
import argparse, csv, json, math, statistics
from collections import Counter
from pathlib import Path

def number(value):
    try:
        n = float(value)
        return n if math.isfinite(n) and abs(n) <= 1e150 else None
    except (ValueError, TypeError):
        return None

def analyze(path):
    path = Path(path)
    if path.stat().st_size > 10_000_000:
        raise ValueError("CSV file exceeds 10 MB")
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, strict=True)
        headers = next(reader, [])
        if not headers or len(headers) > 200 or any(not h.strip() for h in headers) or len(set(headers)) != len(headers):
            raise ValueError("CSV requires 1–200 unique, nonempty column labels")
        rows = []
        for line in reader:
            if len(line) != len(headers):
                raise ValueError("Every row must match the header width")
            if len(rows) >= 100_000:
                raise ValueError("CSV exceeds 100000 rows")
            rows.append(line)
    columns = []
    for i, label in enumerate(headers):
        observed = [row[i].strip() for row in rows if row[i].strip()]
        values = [number(v) for v in observed]
        summary = {"name": label, "missing": len(rows) - len(observed), "observed": len(observed)}
        if not observed:
            summary.update(kind="empty")
        elif all(v is not None for v in values):
            lo, hi = min(values), max(values)
            bins = [0] * (1 if hi == lo else 10)
            for x in values:
                bins[0 if hi == lo else min(9, int((x-lo)/(hi-lo)*10))] += 1
            q = statistics.quantiles(values, n=4, method="inclusive") if len(values) > 1 else values * 3
            summary.update(kind="numeric", mean=statistics.mean(values), median=statistics.median(values),
                           sample_sd=statistics.stdev(values) if len(values) > 1 else None,
                           min=lo, max=hi, q1=q[0], q3=q[2],
                           histogram={"min": lo, "max": hi, "counts": bins})
        else:
            counts = Counter(observed)
            summary.update(kind="non_numeric", distinct=len(counts), top=counts.most_common(10),
                           unparsed_as_finite_numbers=sum(v is None for v in values))
        columns.append(summary)
    return {"schema_version": "1.0", "method": "csv_descriptives",
            "rows": len(rows), "columns": columns, "warnings": [
                "Column types are inferred. Check numeric IDs and coded categories.",
                "No hypothesis test or model selected: study design, outcome and assumptions are required."
            ]}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    print(json.dumps(analyze(p.parse_args().csv), ensure_ascii=False, allow_nan=False))
