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

[Calibration tables](SCORING_VALIDATION.md) include sensitivity at 70/40 and 80/50. High recovery changes from 11 to 4 to 2 and High coverage from 27 to 21 to 15. All four High recovery outlets are Mobile Specialists. Check the influence of an absolute potential cap by channel before using bands for resource allocation. General Trade still has 69 ranked recovery candidates. None of the 50 cap-level outlets was excluded by the prototype. Of 328 outlets with no billing, only 14 reach High coverage. No target distribution was imposed. Validate horizons, relative channel potential and the unvisited convention with BDM feedback. No historical scores are stored.
