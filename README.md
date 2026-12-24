# Marketing Campaign & A/B Testing Analytics

**Python · SciPy · DuckDB SQL · Statistics · Tableau**

Two questions, two datasets:
- **Does e-mail cause more purchases, and which e-mail should we send?** A randomized test on 64,000 customers
  (Hillstrom).
- **Where is display money wasted?** 16.5M ad impressions across 675 campaigns (Criteo).

![A/B lift](outputs/figures/ab_lift.png)

## Executive summary
- **Randomization holds** (sample ratio p = 0.90; covariates balanced, max |SMD| 0.014), so the e-mail effects are
  causal.
- **The Mens e-mail roughly doubles conversion:** 1.25% vs 0.57% (+0.68 pp, 95% CI 0.50–0.86); spend per customer
  +$0.77. **It beats the Womens e-mail head-to-head** on visits, conversions and spend (all Holm-adjusted p < 0.05).
- **The Womens e-mail only works for some customers** (exploratory): women-only buyers and new customers; for existing
  customers its lift is ~0.
- **Break-even (assumed 30–50% margin):** the Mens e-mail pays off below $0.23–$0.38 per e-mail sent. A threshold, not
  observed ROI.
- **Display spend is concentrated where it converts worst:** the least efficient quarter of campaigns takes 39% of
  spend for 10% of attributed conversions, at 31× the cost per conversion of the best quarter.
- **Display is credited with only 54% of the post-click conversions it touched**: 87% of those within an hour of the
  click, 26% of those after a week.
- **Proposals:** roll out the Mens e-mail with a holdout, test a targeted Womens e-mail, shift display budget
  gradually, test a frequency cap, measure display with a holdout ([docs/08](docs/08_recommendations.md)).

![Campaign efficiency](outputs/figures/campaign_quartiles.png)

## Statistical approach
Pre-specified hypotheses and metrics · sample-ratio and balance checks · two-proportion z-tests with 95% CIs ·
Welch t-test plus bootstrap CI for zero-inflated spend · Cohen's h / d · Holm correction · minimum detectable effect ·
exploratory segments flagged as hypotheses · value under explicit assumptions ([docs/01](docs/01_business_problem.md)).

## Dashboards
`tableau/MarketingAnalytics.twb` (8 sheets, 2 dashboards), generated from aggregate CSVs. **Not yet opened in
Tableau** (Tableau isn't activated on the build machine); see [tableau/README.md](tableau/README.md). The charts above
are matplotlib, not Tableau.

## Reproduce
```powershell
python -m venv .venv; .venv\Scripts\pip install -r requirements.txt
python etl/download_data.py; python python/ab_test.py; python python/run_pipeline.py
python python/make_figures.py; pytest -q
```

## Documentation
[Problem & plan](docs/01_business_problem.md) · [Dictionary](docs/02_data_dictionary.md) ·
[Quality](docs/03_data_quality.md) · [Pipeline](docs/04_cleaning_transformation.md) · [Model](docs/05_data_model.md) ·
[KPIs](docs/06_kpi_definitions.md) · [Findings](docs/07_findings.md) · [Recommendations](docs/08_recommendations.md) ·
[Limitations](docs/09_assumptions_limitations.md) · [Testing](docs/10_testing_validation.md) ·
[Learning package](learning/)

## Data and license
Raw data is **not** redistributed: Hillstrom has no stated license; Criteo is CC BY-NC-SA 4.0 (aggregates derived from
it carry the same license). See [DATA_LICENSE.md](DATA_LICENSE.md). Code: MIT. Built with AI assistance: see
[AUTHORSHIP.md](AUTHORSHIP.md).
