"""Build the Criteo campaign analysis in DuckDB and export tables for Tableau.

    python python/run_pipeline.py      # ~2 minutes; needs data/raw/criteo_attribution_dataset.tsv.gz

Outputs: build/marketing.duckdb (gitignored), outputs/tables/c0*.csv, outputs/criteo_results.json,
and tableau/data/*.csv (aggregates only; raw impressions are never exported).
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parents[1]
RAW = REPO / "data" / "raw" / "criteo_attribution_dataset.tsv.gz"
DB = REPO / "build" / "marketing.duckdb"
TABLES = REPO / "outputs" / "tables"
TABLEAU = REPO / "tableau" / "data"
EXPORTS = ["c01_funnel", "c02_campaigns", "c03_efficiency_quartiles", "c04_spend_pareto", "c05_frequency",
           "c06_daily", "c07_attribution", "c08_time_to_convert", "validation_results"]


def main() -> dict:
    DB.parent.mkdir(exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    TABLEAU.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB))
    have = con.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_name='raw_criteo'").fetchone()[0]
    if not have:
        con.execute("CREATE TABLE raw_criteo AS SELECT * FROM read_csv(?, delim='\t', header=true, sample_size=-1)",
                    [str(RAW)])
    for f in ["01_staging.sql", "02_analysis.sql", "03_validation.sql"]:
        con.execute((REPO / "sql" / f).read_text(encoding="utf-8"))
    for t in EXPORTS:
        df = con.execute(f"SELECT * FROM {t}").df()
        df.to_csv(TABLES / f"{t}.csv", index=False)
        if t != "validation_results":
            df.to_csv(TABLEAU / f"{t}.csv", index=False)
    errors = con.execute("SELECT * FROM validation_results WHERE severity='error' AND failures>0").fetchall()
    if errors:
        raise SystemExit(f"validation errors: {errors}")
    f = con.execute("SELECT * FROM c01_funnel").df().iloc[0].to_dict()
    q = con.execute("SELECT * FROM c03_efficiency_quartiles ORDER BY 1").df()
    res = {
        "funnel": {k: float(v) for k, v in f.items()},
        "ctr": f["clicks"] / f["impressions"],
        "conversions_per_click": f["conversions"] / f["clicks"],
        "attributed_share": f["attributed_conversions"] / f["conversions"],
        "cost_per_attributed_conversion": f["cost_units"] / f["attributed_conversions"],
        "ranked_campaigns": int(q.campaigns.sum()),
        "quartiles": q.to_dict(orient="records"),
        "q4_to_q1_cpa_ratio": float(q.cost_per_attributed_conversion.iloc[3] / q.cost_per_attributed_conversion.iloc[0]),
        "top10pct_campaign_cost_share": float(con.execute(
            "SELECT MAX(cum_cost_share) FROM c04_spend_pareto WHERE spend_rank <= (SELECT CEIL(COUNT(*)*0.1) FROM c04_spend_pareto)").fetchone()[0]),
        "frequency": con.execute("SELECT * FROM c05_frequency").df().to_dict(orient="records"),
        "attribution": con.execute("SELECT * FROM c07_attribution").df().to_dict(orient="records"),
        "time_to_convert": con.execute("SELECT * FROM c08_time_to_convert").df().to_dict(orient="records"),
        "validation": con.execute("SELECT * FROM validation_results").df().to_dict(orient="records"),
    }
    (REPO / "outputs" / "criteo_results.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    return res


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: v for k, v in r.items() if k not in ("frequency", "attribution", "time_to_convert", "quartiles")},
                     indent=1, default=float)[:2500])
    for k in ("quartiles", "frequency", "attribution", "time_to_convert"):
        print(k)
        for row in r[k]:
            print("  ", {a: (round(b, 4) if isinstance(b, float) else b) for a, b in row.items()})
