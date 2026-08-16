# Pre-ship validation checklist

Run before any metric, funnel, or dashboard figure reaches a stakeholder.

## Grain
- [ ] The grain (event / session / user / account) is stated in the definition
- [ ] Journey and conversion questions are answered at session or user grain, never raw event counts

## Method
- [ ] The number was computed by two structurally different queries
- [ ] Both methods return the same value

## Reconciliation
- [ ] The figure ties to a trusted baseline (source KPI, row counts, prior period)
- [ ] Dashboard visuals use the same event scope and filters as the definition

## Data quality
- [ ] NULL audit per column done
- [ ] Only byte-identical duplicates removed; repeated real events kept
- [ ] Values sanity-checked (negatives, zeros, min/max)
- [ ] Timestamps parse-validated before conversion

## AI-generated SQL (additional)
- [ ] Every table and column referenced actually exists
- [ ] Joins checked for fan-out before aggregation
- [ ] "Revenue" / "conversion" / "active" match the stakeholder's meaning
- [ ] NULL handling and date boundaries read line by line

## Communication
- [ ] Every percentage is reported with its n
- [ ] Small samples labelled directional
- [ ] The metric has a completed definition entry
