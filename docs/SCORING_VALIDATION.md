# Scoring validation · 31 July 2026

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
