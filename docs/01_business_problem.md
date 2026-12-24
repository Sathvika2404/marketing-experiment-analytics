# 01 · Business problem, objectives and analysis plan

## Context
A retailer's marketing team has two questions it can't answer from dashboards alone:
1. **Does e-mail cause more purchases, and which e-mail should we send to whom?** It ran a randomized test (Hillstrom
   data: 64,000 recent customers split into Mens e-mail, Womens e-mail and no e-mail).
2. **Where is display-advertising money wasted?** It has 30 days of impression-level data across 675 campaigns
   (Criteo data), with clicks, conversions, attribution and (transformed) cost.

## Stakeholders and questions
| Stakeholder | Question | Answered in |
|---|---|---|
| CRM / e-mail manager | Did each e-mail lift visits, conversions and spend? Which one wins? For which customers? | Part A |
| Marketing finance | Is the lift worth the cost? At what cost per e-mail does it break even? | Part A, value grid (assumptions) |
| Performance marketing | Which campaigns turn spend into conversions efficiently? Is frequency too high? | Part B |
| Head of marketing | How much of the conversion credit does display really earn? | Part B, attribution |

## Analysis plan for the A/B test (fixed before looking at outcomes)
- **Primary metric:** conversion rate over two weeks. **Secondary:** visit rate, spend per customer (zeros included).
- **Hypotheses (each e-mail vs no e-mail):** H0: rate(e-mail) = rate(control); H1: they differ (two-sided).
  Plus Mens vs Womens head-to-head. 9 tests in total, Holm-corrected, α = 0.05.
- **Validity checks first:** sample-ratio mismatch and covariate balance. If either failed, effects would not be
  reported as causal.
- **Report:** effect with 95% CI, relative lift, standardized effect size, minimum detectable effect, and practical
  value under stated cost assumptions.
- **Segments:** exploratory only (channel, new vs existing, prior category, spend history), Holm-corrected, flagged as
  hypotheses for the next test.

## What this project does not claim
- No observed customer acquisition cost or ROI: neither dataset has real cost and revenue together. E-mail value uses
  **assumed** cost and margin; Criteo cost is transformed and reported only in relative "cost units".
- No causal claims from the Criteo data: it is observational.
