"""Static charts (matplotlib) for the README and portfolio case study. These are Python charts, not Tableau."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
T, F = REPO / "outputs" / "tables", REPO / "outputs" / "figures"
NAVY, TEAL, GREY, ORANGE = "#1F3A5F", "#2A9D8F", "#9AA5B1", "#E07A5F"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def ab_lift():
    t = pd.read_csv(T / "ab_tests.csv")
    t = t[t.arm != "Mens vs Womens"]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3))
    for ax, (m, lab, scale) in zip(axes, [("visit", "Visit rate (pp)", 100), ("conversion", "Conversion rate (pp)", 100),
                                          ("spend", "Spend per customer ($)", 1)]):
        s = t[t.metric == m]
        y = range(len(s))
        ax.errorbar(s["diff"] * scale, y, xerr=[(s["diff"] - s.ci_low) * scale, (s.ci_high - s["diff"]) * scale],
                    fmt="o", color=NAVY, capsize=4)
        ax.axvline(0, color=GREY, lw=1)
        ax.set_yticks(list(y), s.arm)
        ax.set_title(lab, fontsize=10)
    fig.suptitle("Lift vs no e-mail, with 95% confidence intervals (Hillstrom, n = 64,000)", fontsize=11)
    fig.tight_layout()
    fig.savefig(F / "ab_lift.png", dpi=160)


def quartiles():
    q = pd.read_csv(T / "c03_efficiency_quartiles.csv")
    fig, ax = plt.subplots(figsize=(7, 3.2))
    x = q.efficiency_quartile
    ax.bar(x - 0.2, q.cost_share * 100, 0.4, color=GREY, label="Share of spend")
    ax.bar(x + 0.2, q.conversion_share * 100, 0.4, color=NAVY, label="Share of attributed conversions")
    ax.set_xticks(x, ["Q1 most efficient", "Q2", "Q3", "Q4 least efficient"])
    ax.set_ylabel("%")
    ax.legend(frameon=False)
    ax.set_title("259 campaigns ranked by cost per attributed conversion (Criteo)", fontsize=11)
    fig.tight_layout()
    fig.savefig(F / "campaign_quartiles.png", dpi=160)


def lag():
    d = pd.read_csv(T / "c08_time_to_convert.csv")
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(d.lag_band.str[2:], d.attributed_share * 100, color=TEAL)
    ax.invert_yaxis()
    ax.set_xlabel("% of post-click conversions credited to this channel")
    ax.set_title("Attribution credit falls as time from last click grows", fontsize=11)
    fig.tight_layout()
    fig.savefig(F / "attribution_lag.png", dpi=160)


if __name__ == "__main__":
    F.mkdir(parents=True, exist_ok=True)
    ab_lift(); quartiles(); lag()
    print("figures written")
