# Historical outlet recommendations · policy 3.0

Use one queue at a time. Recovery asks where observed business has fallen. Coverage asks where a conversation would fill a gap or maintain contact. Neither score predicts sales, confirms ownership or establishes whether a conversation happened.

## Historical boundary

HISTORICAL_REFERENCE_DATE defaults to 31 July 2026. Compare its calendar month with the immediately preceding month, even if an outlet's latest observation is older. Before month end withhold the current aggregate to avoid using later activity. July closure and currency are unknown. A month end is an eligibility cutoff, not confirmation that accounts are closed. Current master and territory labels are the only available snapshot. Historical owner changes cannot be reconstructed. Do not advance this anchor to the system date or mix future live sessions into it.

Use the monthly value and units independently. The absolute change is current minus previous. Percentage is 100 times change divided by a positive previous value. A zero baseline permits a delta only. A positive amount falling to explicit zero gives −100%. Missing records withhold both changes. A negative value or unit count in the eligible series requires review. Duplicate months fail validation. Neither amount nor credit terms establish receivables.

Count visits by separate Visit ID through the anchor, including repeats. Frequency is the number in the inclusive trailing 30 calendar days. Last visit uses the maximum Visit Date. No recorded visits means no evidence in the extract. Missing times, duration, remarks and absent GPS have no bearing on scoring.

## Eligibility and assignment

Reuse the Phase 2 alias mapping and normalized reporting_town. One territory match is inferred. A conflicting historical visitor makes that candidate ambiguous and adds a prompt to confirm responsibility. Multiple matching BDMs produce no chosen candidate. Unmapped outlets remain unassigned. Neither case receives a territory rank without a candidate. No inference grants permissions. All 820 lack authoritative assignment.

Recovery requires a positive-to-lower comparison, or an explicit current zero after positive prior history. The remaining outlets enter coverage, including growth and flat cases. A negative adjustment or an unavailable date for an existing visit count suspends scoring with Review. Ambiguity is independent of that label.

## Factor contract

|Factor and source|Normalization and weight|Missing or boundary behavior|Explanation|
|---|---|---|---|
|Loss, monthly_billing.value and month|Recovery 50 × (previous − current) / previous for a supported positive decline|Explicit current zero after positive history replaces decline with a single 50-point signal. It can apply across a missing prior month without asserting a percentage.|Signed change or recorded zero and a prompt to check the reason|
|Visit gap, historical_visits.visit_date|Recovery 30 × min(days / 30, 1). Coverage 80 × min(days / 60, 1)|Same day gives zero. No visits earns the maximum gap as a discovery assumption, with unknown elapsed days. Existing visits without a usable date require review.|Days since last recorded visit or request to confirm coverage|
|Potential, earlier monthly_billing.value|Both 20 × min(prior observed mean / 2,108,080, 1)|Include recorded zeros. Omit unreported months. With no history remove this weight. The frozen cap is the Phase 1 positive-mean P90, not a forecast.|Mean and number of months or missing average|

For each queue, sum weight × normalized input, multiply by 100 and divide by the sum of included weights. Decimal amounts remain exact. Use half-up rounding to two decimal places for percentages and final scores. Factor points are successive differences of rounded running totals so displayed points reconcile. The configured weights are nominal. If coverage has no prior average, its 80-point age factor receives the full 100-point range. This can favor a sparse record over an equally old low-average account. It avoids treating absent billing as poor performance. A recent visit alone keeps such a case low. The one never-recorded outlet merits checking with the territory manager before travel.

Evidence completeness counts available current month, previous month, usable prior average and last recorded date out of four. These indicators overlap. They measure data availability, not probability. Missing fields are returned by name. Score, evidence, territory status and category remain separate.

## Why depart from Phase 1

The frozen prototype replay and an independent Decimal calculation agree on the snapshot. No observed arithmetic bug. The 35/30/20/15 policy includes the 15-point zero indicator at value zero for positive pairs. That makes the positive-pair denominator 100, while an explicit current zero removes decline and usually uses 65. The code already avoids double counting. The problem is inconsistent treatment of two expressions of the same loss. For example, with full recency and potential a near-total positive decline approaches 85, but a small decline can still score above 50. A zero after a recent visit may score quite differently because the denominator changes. The 541 missing pairs all fall out of ranking, including long-unvisited accounts.

Version 3.0 pools the 35 and 15 into one capped loss budget, retaining 30 and 20. Coverage allocates the loss budget to recency and uses a longer horizon so a routine monthly gap alone is insufficient for High. At 30 days a territory check earns 40 before potential or 50 with no prior mean. Recovery can reach full recency points at 30 days because there is also direct billing evidence.

## Calibration limits

Keep the prototype High ≥75 and Medium ≥45 boundaries independently in each queue. There are no labeled outcomes to estimate better cutoffs. Different horizons already express different urgency. Compare ranks within the candidate BDM and category only. The list returns recovery first, then coverage. Within a queue order scored rows first, descending score, no recorded visit first on ties, then longer gaps and ascending outlet code. Filters retain full queue ranks.

[Calibration tables](PRIORITY_ENGINE.md#scoring-validation) include sensitivity at 70/40 and 80/50. High recovery changes from 11 to 4 to 2 and High coverage from 27 to 21 to 15. All four High recovery outlets are Mobile Specialists. Check the influence of an absolute potential cap by channel before using bands for resource allocation. General Trade still has 69 ranked recovery candidates. None of the 50 cap-level outlets was excluded by the prototype. Of 328 outlets with no billing, only 14 reach High coverage. No target distribution was imposed. Validate horizons, relative channel potential and the unvisited convention with BDM feedback. No historical scores are stored.

## Scoring Validation

Policy 3.0. Rebuild with python -m scripts.calibrate. Local CSV replay uses all four audited originals and the production calculator. Ranks reset within each candidate territory and category. Scores across categories have different meanings.

## Distribution

Counts follow High / Medium / Low / Review. Sensitivity moves both cutoffs by five points without changing eligibility. Medians exclude unscored rows.

|Model|Evaluated|Scored|Min|Median|Max|70 / 40|75 / 45|80 / 50|
|---|---|---|---|---|---|---|---|
|Prototype|820|279|1.89|28.95|72.25|1 / 63 / 215 / 541|0 / 45 / 234 / 541|0 / 34 / 245 / 541|
|recovery|136|136|8.12|40.96|81.78|11 / 64 / 61 / 0|4 / 59 / 73 / 0|2 / 45 / 89 / 0|
|coverage|684|684|0.00|16.67|100.00|27 / 84 / 573 / 0|21 / 67 / 596 / 0|15 / 55 / 614 / 0|

## By candidate

|Group|Total|Prototype H/M/L/R|Recovery H/M/L/R|Coverage H/M/L/R|Ambiguous|
|---|---|---|---|---|---|
|BDM001|61|0 / 4 / 17 / 40|0 / 7 / 4 / 0|1 / 5 / 44 / 0|5|
|BDM002|67|0 / 3 / 17 / 47|1 / 3 / 4 / 0|2 / 5 / 52 / 0|8|
|BDM003|81|0 / 6 / 23 / 52|0 / 6 / 8 / 0|5 / 7 / 55 / 0|1|
|BDM004|55|0 / 3 / 22 / 30|1 / 5 / 9 / 0|0 / 2 / 38 / 0|2|
|BDM005|80|0 / 5 / 26 / 49|0 / 5 / 13 / 0|2 / 10 / 50 / 0|5|
|BDM006|51|0 / 0 / 15 / 36|0 / 2 / 3 / 0|0 / 0 / 46 / 0|4|
|BDM007|64|0 / 3 / 14 / 47|0 / 2 / 6 / 0|2 / 5 / 49 / 0|3|
|BDM008|85|0 / 8 / 19 / 58|0 / 8 / 4 / 0|5 / 8 / 60 / 0|4|
|BDM009|73|0 / 4 / 19 / 50|1 / 7 / 4 / 0|1 / 7 / 53 / 0|3|
|BDM010|66|0 / 1 / 14 / 51|0 / 6 / 3 / 0|1 / 5 / 51 / 0|4|
|BDM011|70|0 / 5 / 18 / 47|1 / 3 / 7 / 0|2 / 5 / 52 / 0|6|
|BDM012|67|0 / 3 / 30 / 34|0 / 5 / 8 / 0|0 / 8 / 46 / 0|1|

## By type

|Group|Total|Prototype H/M/L/R|Recovery H/M/L/R|Coverage H/M/L/R|Ambiguous|
|---|---|---|---|---|---|
|General Trade|444|0 / 19 / 144 / 281|0 / 29 / 40 / 0|12 / 31 / 332 / 0|23|
|Mobile Specialist|222|0 / 14 / 58 / 150|4 / 19 / 17 / 0|6 / 22 / 154 / 0|12|
|Multi-Yard|43|0 / 2 / 8 / 33|0 / 2 / 5 / 0|0 / 5 / 31 / 0|4|
|Premium Reseller|111|0 / 10 / 24 / 77|0 / 9 / 11 / 0|3 / 9 / 79 / 0|7|

## Evidence checks

|Cohort|Total|Previously unscored|Recovery|Coverage|High coverage|
|---|---|---|---|---|---|
|No billing|328|328|0|328|14|
|Missing either period|541|541|0|541|16|
|Potential at cap|50|0|25|25|3|
|No recorded visit|1|1|0|1|1|
|Ambiguous|46|39|4|42|0|
|Explicit current zero|6|0|6|0|0|

## Worked examples

Points use full precision before rounding. Only aggregate results and demonstration codes are included.

### OA0595 · BDM009 · Inferred

Prototype 72.25. recovery rank 1, High. decline 31.78 + recency 30.00 + potential 20.00 = 81.78.

Billing changed by -63.56% from the prior month. Last recorded visit 56 days ago. Prior average 2,114,200.00 over 5 observed months. Ask what changed in demand and what support would help.

### OA0363 · BDM004 · Inferred

Prototype 68.86. recovery rank 1, High. decline 38.37 + recency 22.00 + potential 20.00 = 80.37.

Billing changed by -76.74% from the prior month. Last recorded visit 22 days ago. Prior average 2,808,800.00 over 5 observed months. Ask what changed in demand and what support would help.

### OA0101 · BDM007 · Inferred

Prototype 54.29. recovery rank 1, Medium. explicit_zero 50.00 + recency 9.00 + potential 11.29 = 70.29.

Current billing explicitly records zero. Last recorded visit 9 days ago. Prior average 1,189,600.00 over 5 observed months. Check the zero entry and ask about next order requirements.

### OA0207 · BDM012 · Inferred

Prototype 44.07. recovery rank 4, Medium. decline 34.30 + recency 9.00 + potential 11.06 = 54.36.

Billing changed by -68.61% from the prior month. Last recorded visit 9 days ago. Prior average 1,165,800.00 over 5 observed months. Ask what changed in demand and what support would help.

### OA0057 · BDM003 · Inferred

Prototype Review. coverage rank 4, High. recency 80.00 + potential 4.12 = 84.12.

Billing unavailable for 2026-07, 2026-06. Last recorded visit 87 days ago. Prior average 434,000.00 over 1 observed months. Confirm recent billing and ask about current demand.
