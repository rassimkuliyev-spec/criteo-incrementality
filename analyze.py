"""Run with Python 3.11+ and dependencies listed in requirements.txt."""
import argparse
import random
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from math import hypot, sqrt
from statistics import NormalDist


def wilson(rate, users):
    z = NormalDist().inv_cdf(0.975)
    scale = 1 + z*z/users
    center = (rate + z*z/(2*users)) / scale
    margin = z * sqrt(rate*(1-rate)/users + z*z/(4*users**2)) / scale
    return center - margin, center + margin

ROOT = Path(__file__).resolve().parent
ROWS = 13_979_592
SAMPLE_SIZE = 100_000


def extract(path):
    positions = np.array(sorted(random.Random(42).sample(range(ROWS), SAMPLE_SIZE)))
    offset = 0
    totals = np.zeros((2, 2), dtype=np.int64)
    samples = []
    for chunk in pd.read_csv(path, compression="gzip", usecols=["treatment", "conversion"], chunksize=250_000):
        if not chunk.isin([0, 1]).all().all():
            raise ValueError("Missing or nonbinary indicator")
        np.add.at(totals, (chunk.treatment, chunk.conversion), 1)
        stop = offset + len(chunk)
        left, right = positions.searchsorted([offset, stop])
        samples.append(chunk.iloc[positions[left:right] - offset])
        offset = stop
    sample = pd.concat(samples, ignore_index=True)
    assert offset == ROWS and len(sample) == SAMPLE_SIZE
    with sqlite3.connect(":memory:") as db:
        sample.to_sql("criteo", db, index=False)
        grouped = pd.read_sql_query((ROOT / "conversion.sql").read_text(), db)
    records = []
    for group in (0, 1):
        records.append(("Full release", group, totals[group].sum(), totals[group, 1]))
    records.extend(("100k sample", r.treatment, r.users, r.conversions) for r in grouped.itertuples())
    pd.DataFrame(records, columns=["scope", "treatment", "users", "conversions"]).to_csv(ROOT / "counts.csv", index=False)


def summarize():
    counts = pd.read_csv(ROOT / "counts.csv")
    results = []
    for scope, subset in counts.groupby("scope", sort=False):
        groups = subset.set_index("treatment")
        control, treatment = groups.loc[0], groups.loc[1]
        a = control.conversions / control.users
        b = treatment.conversions / treatment.users
        a_low, a_high = wilson(a, int(control.users))
        b_low, b_high = wilson(b, int(treatment.users))
        low = b-a - hypot(b-b_low, a_high-a)
        high = b-a + hypot(b_high-b, a-a_low)
        results.append([scope, 100*a, 100*b, 100*(b-a), 100*(b/a-1), 100*low, 100*high])
    metrics = pd.DataFrame(results, columns=["scope", "control_pct", "treatment_pct", "difference_pp",
                                              "relative_difference_pct", "low95_pp", "high95_pp"])
    metrics.to_csv(ROOT / "results.csv", index=False, float_format="%.8f")
    fig, ax = plt.subplots(figsize=(8, 2.8), layout="constrained")
    ax.axvline(0, color="gray", linestyle="--", linewidth=1)
    for i, row in enumerate(metrics.itertuples()):
        ax.plot([row.low95_pp, row.high95_pp], [i, i], color="#16716a", linewidth=3)
        ax.plot(row.difference_pp, i, "o", color="#123848")
    ax.set_yticks(range(len(metrics)), metrics.scope)
    ax.set_ylim(len(metrics)-0.5, -0.5)
    ax.set_xlabel("Treatment minus control (percentage points)")
    ax.set_title("Conversion rate difference with 95% confidence intervals", loc="left")
    ax.spines[["right", "top", "left"]].set_visible(False)
    fig.savefig(ROOT / "conversion-gap.png", dpi=160)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", help="Path to the compressed v2.1 CSV")
    args = parser.parse_args()
    if args.source:
        extract(args.source)
    summarize()
