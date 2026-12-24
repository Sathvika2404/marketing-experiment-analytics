"""Independent checks of P5 results (re-derived differently from the main scripts)."""
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pytest
from scipy import stats

REPO = Path(__file__).resolve().parents[1]
AB = json.loads((REPO / "outputs" / "ab_results.json").read_text())
CR = json.loads((REPO / "outputs" / "criteo_results.json").read_text())
HILL = REPO / "data" / "raw" / "hillstrom.csv"
DB = REPO / "build" / "marketing.duckdb"
need_raw = pytest.mark.skipif(not HILL.exists(), reason="raw data not downloaded")
need_db = pytest.mark.skipif(not DB.exists(), reason="run python/run_pipeline.py first")


def _t(arm="Mens E-Mail", metric="conversion"):
    return next(t for t in AB["tests"] if t["arm"] == arm and t["metric"] == metric)


@need_raw
def test_conversion_rates_match_raw():
    df = pd.read_csv(HILL)
    rates = df.groupby("segment").conversion.mean()
    t = _t()
    assert rates["Mens E-Mail"] == pytest.approx(t["treat_rate"])
    assert rates["No E-Mail"] == pytest.approx(t["control_rate"])


@need_raw
def test_z_test_matches_chi_square():
    """A pooled two-proportion z-test squared equals the 2x2 chi-square (no continuity correction)."""
    df = pd.read_csv(HILL)
    sub = df[df.segment.isin(["Mens E-Mail", "No E-Mail"])]
    table = pd.crosstab(sub.segment, sub.conversion)
    chi2, p, _, _ = stats.chi2_contingency(table, correction=False)
    t = _t()
    assert t["stat"] ** 2 == pytest.approx(chi2, rel=1e-9)
    assert t["p_value"] == pytest.approx(p, rel=1e-6)


def test_holm_never_below_raw_and_monotone():
    ts = sorted(AB["tests"], key=lambda t: t["p_value"])
    adj = [t["p_holm"] for t in ts]
    assert all(t["p_holm"] >= t["p_value"] for t in ts)
    assert adj == sorted(adj)


def test_randomization_checks_pass():
    assert AB["srm"]["p_value"] > 0.05
    assert AB["max_abs_smd"] < 0.05


def test_ci_contains_point_estimate():
    for t in AB["tests"]:
        assert t["ci_low"] <= t["diff"] <= t["ci_high"]


@need_db
def test_criteo_conversion_count_independent():
    con = duckdb.connect(str(DB), read_only=True)
    n = con.execute("SELECT COUNT(*) FROM (SELECT DISTINCT uid, conversion_id FROM raw_criteo WHERE conversion = 1)").fetchone()[0]
    a = con.execute("SELECT COUNT(*) FROM (SELECT DISTINCT uid, conversion_id FROM raw_criteo WHERE attribution = 1)").fetchone()[0]
    assert n == CR["funnel"]["conversions"]
    assert a == CR["funnel"]["attributed_conversions"]


@need_db
def test_criteo_cost_total_and_quartiles():
    con = duckdb.connect(str(DB), read_only=True)
    assert con.execute("SELECT SUM(cost) FROM raw_criteo").fetchone()[0] == pytest.approx(CR["funnel"]["cost_units"])
    q = pd.DataFrame(CR["quartiles"])
    assert q.cost_share.sum() == pytest.approx(1)
    assert q.conversion_share.sum() == pytest.approx(1)
    assert list(q.cost_per_attributed_conversion) == sorted(q.cost_per_attributed_conversion)


def test_no_raw_data_committed_to_tableau_folder():
    for f in (REPO / "tableau" / "data").glob("*.csv"):
        assert f.stat().st_size < 200_000, f"{f.name} looks like row-level data"
