# 09 · Assumptions and limitations

- **Hillstrom** is a 2008 retail test with a two-week window; long-term effects (unsubscribes, later purchases) are
  unknown. No cost data: value is shown under assumed margins and send costs.
- **Segment effects** are exploratory: many cells, smaller samples; treat as hypotheses.
- **Criteo** is sub-sampled and anonymized: cost is transformed, CTR inflated, and there are no calendar dates, revenue
  or channels other than display. Efficiency is relative; nothing here is a real CAC or ROI.
- **Observational campaign data:** differences between campaigns may reflect audience, product or bidding strategy,
  not campaign quality.
- **Conversions touching two campaigns** were assigned to the lower campaign id (none occurred after keying by user).
- **Tableau workbook** is generated as XML and could not be opened on this machine (Tableau Desktop is not
  activated); see `tableau/README.md`.
