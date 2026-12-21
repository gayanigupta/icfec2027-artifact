#!/usr/bin/env python3
"""Check: how much do feasible-run score means differ from all-run means?

The paper claims score curves average every run that returned a plan,
and that restricting to feasible runs changes the mean by at most
0.03 wherever feasible runs exist.  This recomputes both means per
(experiment, param, method) cell across every CSV behind Fig. 3 and
the revision result files.  Run from the repo root:

    python3 revisions/check_feasible_means.py
"""

import os
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RES = os.path.join(ROOT, "data", "results")
REV = os.path.join(ROOT, "revisions", "results", "2026-11-12")

def check(df, group_cols, name):
    df = df.dropna(subset=["score"])
    g = (df.groupby(group_cols)
           .agg(feas=("feasible", "mean"),
                score_all=("score", "mean"),
                n=("score", "size")))
    g["score_feas"] = (df[df.feasible == 1]
                       .groupby(group_cols)["score"].mean())
    g["delta"] = (g.score_feas - g.score_all).abs()
    print(f"--- {name}: {len(g)} cells, max|delta|={g.delta.max():.4f}")
    viol = g[g.delta > 0.03]
    if len(viol):
        print(viol.round(4).to_string())
    return g.delta.max()

worst = 0.0
for kind in ["slack", "nodes", "size", "failure", "bandwidth"]:
    p = os.path.join(RES, f"{kind}.csv")
    if not os.path.exists(p):
        continue
    df = pd.read_csv(p)
    b = os.path.join(REV, "dagmec_experiments.csv")
    if os.path.exists(b):
        bdf = pd.read_csv(b)
        bdf = bdf[bdf.experiment == kind]
        df = pd.concat([df, bdf[df.columns.intersection(bdf.columns)]],
                       ignore_index=True)
    worst = max(worst, check(df, ["param", "method"], kind))

tight = pd.concat(
    [pd.read_csv(os.path.join(REV, "alpha_below1.csv")),
     pd.read_csv(os.path.join(REV, "greedy_compare.csv"))],
    ignore_index=True)
worst = max(worst, check(tight, ["n_tasks", "alpha", "method"],
                         "tight (alpha_below1 + greedy_compare)"))

for extra in ["blind_experiments", "dagmec_compare", "seed_repeats"]:
    p = os.path.join(REV, f"{extra}.csv")
    if os.path.exists(p):
        df = pd.read_csv(p)
        if "feasible" in df and "score" in df:
            cols = [c for c in ["experiment", "param", "method"]
                    if c in df]
            worst = max(worst, check(df, cols, extra))

print(f"\nworst |delta| across all cells: {worst:.4f}")
