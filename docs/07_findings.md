# 07 · Findings (validated)

## Part A · E-mail A/B test (Hillstrom; randomized, so effects are causal)
Randomization checks pass (sample ratio p = 0.90; max covariate |SMD| 0.014). All 9 primary tests are significant
after Holm correction.

| Comparison | Visit rate | Conversion rate | Spend per customer |
|---|---|---|---|
| No e-mail (control) | 10.62% | 0.57% | $0.65 |
| **Mens e-mail** vs control | +7.66 pp [7.00, 8.32] | **+0.68 pp [0.50, 0.86], +119%** | +$0.77 [0.49, 1.05] |
| Womens e-mail vs control | +4.52 pp [3.89, 5.16] | +0.31 pp [0.15, 0.47], +54% | +$0.42 [0.16, 0.68] |
| **Mens vs Womens** | +3.14 pp | +0.37 pp (p_Holm 0.0006) | +$0.35 (p_Holm 0.03) |

1. **Both e-mails cause more visits, purchases and spend; the Mens e-mail roughly doubles conversion.**
2. **The Mens e-mail beats the Womens e-mail head-to-head** on all three metrics.
3. **"Small" effect, big business result.** Cohen's h for the Mens e-mail is 0.07 ("negligible" by textbook rules),
   yet it doubles purchases. Standardized effect sizes mislead when base rates are low; judge by the business metric.
4. **The test was well powered.** It could detect a 0.20 pp conversion difference at 80% power; the observed
   effects are about 1.5–3.3× that.

### Who responds (exploratory, Holm-corrected across 30 cells; hypotheses for the next test)
- The **Mens e-mail lifts conversion in every channel, for new and existing customers, and for every prior-category
  group** (including customers who only bought women's merchandise).
- The **Womens e-mail is significant only** for customers who previously bought only women's merchandise, for new
  customers, and in the lowest spend band. For **existing customers** its lift is +0.09 pp (p_Holm 1.0).

### Is it worth it? (assumption-based)
Break-even cost per e-mail = incremental spend × margin. At an assumed 30–50% margin: **Mens e-mail $0.23–$0.38**,
Womens e-mail $0.13–$0.21 per e-mail sent. No cost data exists in this dataset, so this is a threshold to compare with
the actual send cost, not an observed ROI (`outputs/tables/ab_value_grid_ASSUMPTIONS.csv`).

## Part B · Display campaigns (Criteo; observational)
30 days · 16.5M impressions · 6.1M users · 675 campaigns · 5.9M clicks · 438,730 post-click conversions.

5. **Spend is concentrated in inefficient campaigns.** Among the 259 campaigns with ≥100 attributed conversions
   (80% of spend, 93% of attributed conversions), the least efficient quarter takes **39.4% of spend for 9.9% of
   attributed conversions**; the most efficient quarter takes **6.0% of spend for 46.6%**. Cost per attributed
   conversion differs **31×** between the two. The top 10% of campaigns by spend account for 58.6% of all spend.
6. **More exposure converts more users, at a rising price.** Users who saw a campaign 21+ times converted at 41%,
   versus 1.6% after one impression, but cost per attributed user rises **5.6×** (0.016 → 0.090 cost units).
   This is correlational: engaged users both see more ads and buy more.
7. **Display gets credit for only 54% of the post-click conversions it touched**, and the credit depends on timing:
   **87%** of conversions within an hour of the click are credited, versus **26%** of those after 7+ days (26% of all
   conversions happen after a week). The credited share falls steadily as the lag grows; the data can't say whether display caused the slower conversions.

Absolute rates in the Criteo sample (e.g. a 36% CTR) reflect Criteo's sub-sampling and are not industry benchmarks;
the findings rely on comparisons within the data.
