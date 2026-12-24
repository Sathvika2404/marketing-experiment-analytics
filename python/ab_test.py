"""A/B test analysis of the Hillstrom MineThatData e-mail experiment.

    python python/ab_test.py          # writes outputs/ab_results.json and outputs/tables/ab_*.csv

Design (from the publisher): 64,000 customers who bought in the last 12 months were randomly assigned
to one of three groups for a two-week campaign: Mens E-Mail, Womens E-Mail, No E-Mail (control).
Outcomes measured over the following two weeks: visit, conversion, spend.

Pre-specified analysis (written before looking at outcomes, see docs/01):
- Primary metric: conversion rate. Secondary: visit rate, spend per customer (incl. zeros).
- Comparisons: each e-mail vs control, plus Mens vs Womens head-to-head (3 comparisons x 3 metrics = 9 tests),
  Holm-corrected, alpha 0.05.
- Checks: sample-ratio mismatch (chi-square), covariate balance (standardized mean differences).
- Effect sizes: absolute difference with 95% CI, relative lift, Cohen's h (proportions).
- Spend: Welch t-test plus a percentile bootstrap CI, because spend is >99% zeros and heavily skewed.
- Power: minimum detectable effect at 80% power for the sample actually obtained.
- Segment effects (exploratory, labelled as such): by purchase channel, newbie flag and prior category.
- Business value uses ASSUMED cost per e-mail and margin, shown as a sensitivity grid, never as observed CAC.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

REPO = Path(__file__).resolve().parents[1]
RAW = REPO / "data" / "raw" / "hillstrom.csv"
OUT = REPO / "outputs"
TABLES = OUT / "tables"

CONTROL = "No E-Mail"
TREATMENTS = ["Mens E-Mail", "Womens E-Mail"]
BINARY = ["visit", "conversion"]
ALPHA = 0.05
SEED = 20080320
N_BOOT = 5000


def load() -> pd.DataFrame:
    df = pd.read_csv(RAW)
    expected = {"recency", "history_segment", "history", "mens", "womens", "zip_code", "newbie",
                "channel", "segment", "visit", "conversion", "spend"}
    missing = expected - set(df.columns)
    if missing:
        raise ValueError(f"unexpected file layout, missing {missing}")
    return df


def quality(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)),
        "null_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "spend_without_conversion": int(((df.spend > 0) & (df.conversion == 0)).sum()),
        "conversion_without_visit": int(((df.conversion == 1) & (df.visit == 0)).sum()),
        "negative_spend": int((df.spend < 0).sum()),
        "converters": int(df.conversion.sum()),
    }


def srm(df: pd.DataFrame) -> dict:
    counts = df.segment.value_counts().reindex([CONTROL, *TREATMENTS])
    chi2, p = stats.chisquare(counts.values)
    return {"counts": {k: int(v) for k, v in counts.items()}, "chi2": float(chi2), "p_value": float(p)}


def balance(df: pd.DataFrame) -> pd.DataFrame:
    """Standardized mean difference of each pre-treatment covariate, each arm vs control."""
    X = pd.get_dummies(df[["recency", "history", "mens", "womens", "newbie", "channel", "zip_code"]],
                       columns=["channel", "zip_code"], dtype=float)
    rows = []
    c = X[df.segment == CONTROL]
    for t in TREATMENTS:
        tr = X[df.segment == t]
        for col in X.columns:
            pooled = math.sqrt((tr[col].var() + c[col].var()) / 2)
            smd = (tr[col].mean() - c[col].mean()) / pooled if pooled else 0.0
            rows.append({"arm": t, "covariate": col, "treat_mean": tr[col].mean(),
                         "control_mean": c[col].mean(), "smd": smd})
    return pd.DataFrame(rows)


def prop_test(x1: int, n1: int, x0: int, n0: int) -> dict:
    p1, p0 = x1 / n1, x0 / n0
    diff = p1 - p0
    pooled = (x1 + x0) / (n1 + n0)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n0))
    z = diff / se_pooled
    p = 2 * stats.norm.sf(abs(z))
    se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    zc = stats.norm.ppf(1 - ALPHA / 2)
    return {"treat_rate": p1, "control_rate": p0, "diff": diff, "ci_low": diff - zc * se,
            "ci_high": diff + zc * se, "rel_lift": diff / p0, "cohens_h":
            2 * math.asin(math.sqrt(p1)) - 2 * math.asin(math.sqrt(p0)), "stat": z, "p_value": p}


def spend_test(t: np.ndarray, c: np.ndarray, rng: np.random.Generator) -> dict:
    res = stats.ttest_ind(t, c, equal_var=False)
    boots = np.empty(N_BOOT)
    for i in range(N_BOOT):
        boots[i] = rng.choice(t, t.size).mean() - rng.choice(c, c.size).mean()
    diff = t.mean() - c.mean()
    pooled_sd = math.sqrt((t.var(ddof=1) + c.var(ddof=1)) / 2)
    return {"treat_rate": t.mean(), "control_rate": c.mean(), "diff": diff,
            "ci_low": float(np.percentile(boots, 2.5)), "ci_high": float(np.percentile(boots, 97.5)),
            "rel_lift": diff / c.mean(), "cohens_d": diff / pooled_sd, "stat": float(res.statistic),
            "p_value": float(res.pvalue)}


def holm(pvals: list[float]) -> list[float]:
    order = np.argsort(pvals)
    m = len(pvals)
    adj = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * pvals[idx])
        adj[idx] = min(1.0, running)
    return adj.tolist()


def mde(p0: float, n1: int, n0: int, power: float = 0.80) -> float:
    za, zb = stats.norm.ppf(1 - ALPHA / 2), stats.norm.ppf(power)
    return (za + zb) * math.sqrt(p0 * (1 - p0) * (1 / n1 + 1 / n0))


def main_tests(df: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    c = df[df.segment == CONTROL]
    rows = []
    for t in TREATMENTS:
        tr = df[df.segment == t]
        for m in BINARY:
            r = prop_test(int(tr[m].sum()), len(tr), int(c[m].sum()), len(c))
            r["mde_80"] = mde(c[m].mean(), len(tr), len(c))
            rows.append({"arm": t, "metric": m, "n_treat": len(tr), "n_control": len(c), **r})
        r = spend_test(tr.spend.to_numpy(), c.spend.to_numpy(), rng)
        rows.append({"arm": t, "metric": "spend", "n_treat": len(tr), "n_control": len(c), **r})
    # head-to-head: which e-mail to send (Mens vs Womens; Womens is the reference)
    a, b = df[df.segment == TREATMENTS[0]], df[df.segment == TREATMENTS[1]]
    for m in BINARY:
        r = prop_test(int(a[m].sum()), len(a), int(b[m].sum()), len(b))
        r["mde_80"] = mde(b[m].mean(), len(a), len(b))
        rows.append({"arm": "Mens vs Womens", "metric": m, "n_treat": len(a), "n_control": len(b), **r})
    r = spend_test(a.spend.to_numpy(), b.spend.to_numpy(), rng)
    rows.append({"arm": "Mens vs Womens", "metric": "spend", "n_treat": len(a), "n_control": len(b), **r})
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out.p_value.tolist())
    out["significant"] = out.p_holm < ALPHA
    return out


def segment_effects(df: pd.DataFrame) -> pd.DataFrame:
    """Exploratory: conversion lift by pre-treatment segment. Holm across all cells."""
    df = df.assign(prior_category=np.select([(df.mens == 1) & (df.womens == 1), df.mens == 1, df.womens == 1],
                                            ["Both", "Mens only", "Womens only"], "Neither"),
                   newbie_label=np.where(df.newbie == 1, "New (last 12 months)", "Existing"))
    rows = []
    for dim in ["channel", "newbie_label", "prior_category", "history_segment"]:
        for level, g in df.groupby(dim):
            c = g[g.segment == CONTROL]
            for t in TREATMENTS:
                tr = g[g.segment == t]
                if len(tr) < 200 or len(c) < 200:
                    continue
                r = prop_test(int(tr.conversion.sum()), len(tr), int(c.conversion.sum()), len(c))
                rows.append({"dimension": dim, "level": level, "arm": t, "n_treat": len(tr),
                             "n_control": len(c), **r})
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out.p_value.tolist())
    out["significant"] = out.p_holm < ALPHA
    return out


def funnel(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("segment").agg(customers=("visit", "size"), visits=("visit", "sum"),
                                  conversions=("conversion", "sum"), revenue=("spend", "sum"))
    g["visit_rate"] = g.visits / g.customers
    g["conversion_given_visit"] = g.conversions / g.visits
    g["conversion_rate"] = g.conversions / g.customers
    g["spend_per_customer"] = g.revenue / g.customers
    g["avg_order_value"] = g.revenue / g.conversions
    return g.reindex([CONTROL, *TREATMENTS]).reset_index()


def value_grid(tests: pd.DataFrame) -> pd.DataFrame:
    """Incremental profit per 1,000 e-mails under ASSUMED margin and cost per e-mail (not observed)."""
    rows = []
    sp = tests[tests.metric == "spend"].set_index("arm")
    cv = tests[tests.metric == "conversion"].set_index("arm")
    for arm in TREATMENTS:
        inc_rev = sp.loc[arm, "diff"] * 1000
        inc_conv = cv.loc[arm, "diff"] * 1000
        for margin in (0.30, 0.40, 0.50):
            for cost in (0.01, 0.05, 0.10, 0.25):
                profit = inc_rev * margin - cost * 1000
                rows.append({"arm": arm, "assumed_margin": margin, "assumed_cost_per_email": cost,
                             "incremental_revenue_per_1000": inc_rev,
                             "incremental_conversions_per_1000": inc_conv,
                             "incremental_profit_per_1000": profit,
                             "cost_per_incremental_conversion": cost * 1000 / inc_conv})
    return pd.DataFrame(rows)


def main() -> dict:
    df = load()
    TABLES.mkdir(parents=True, exist_ok=True)
    q, s = quality(df), srm(df)
    bal = balance(df)
    tests = main_tests(df)
    seg = segment_effects(df)
    fun = funnel(df)
    grid = value_grid(tests)
    bal.to_csv(TABLES / "ab_balance.csv", index=False)
    tests.to_csv(TABLES / "ab_tests.csv", index=False)
    seg.to_csv(TABLES / "ab_segment_effects.csv", index=False)
    fun.to_csv(TABLES / "ab_funnel.csv", index=False)
    grid.to_csv(TABLES / "ab_value_grid_ASSUMPTIONS.csv", index=False)

    sp = tests[tests.metric == "spend"].set_index("arm")
    breakeven = {arm: {f"margin_{int(m*100)}": float(sp.loc[arm, "diff"] * m) for m in (0.30, 0.40, 0.50)}
                 for arm in TREATMENTS}
    results = {
        "quality": q, "srm": s,
        "max_abs_smd": float(bal.smd.abs().max()),
        "tests": tests.to_dict(orient="records"),
        "segments_significant": seg[seg.significant][["dimension", "level", "arm", "diff", "p_holm"]]
        .to_dict(orient="records"),
        "segment_cells": int(len(seg)),
        "funnel": fun.to_dict(orient="records"),
        "breakeven_cost_per_email": breakeven,
    }
    (OUT / "ab_results.json").write_text(json.dumps(results, indent=2, default=float), encoding="utf-8")
    return results


if __name__ == "__main__":
    r = main()
    print("rows", r["quality"]["rows"], "SRM p", round(r["srm"]["p_value"], 3), "max |SMD|", round(r["max_abs_smd"], 4))
    for t in r["tests"]:
        print(f"{t['arm']:14} {t['metric']:10} treat {t['treat_rate']:.4f} ctrl {t['control_rate']:.4f} "
              f"diff {t['diff']:+.4f} [{t['ci_low']:+.4f}, {t['ci_high']:+.4f}] lift {t['rel_lift']:+.1%} "
              f"p_holm {t['p_holm']:.2e}")
    print("significant segment cells:", len(r["segments_significant"]), "of", r["segment_cells"])
