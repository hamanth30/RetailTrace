# Phase 3 review · 25 December 2026

**Implemented and verified. Awaiting supervisor review.** The three historical recommendation endpoints use the original Neon PostgreSQL 18.7 database. The React directory continues to work. The ranking UI, weekly beats and visit capture remain outside Phase 3.

## Review guide

- [Scoring rules and assumptions](PRIORITY_ENGINE.md) includes loss, coverage, normalization, threshold choices, ties and evidence completeness.
- [Calibration and worked examples](SCORING_VALIDATION.md) includes both models, every BDM and channel, sensitivity and all five requested examples.
- [API contract and observed summary](API_REFERENCE.md) includes filters and the live BDM009 response.
- [Architecture and request flow](SYSTEM_ARCHITECTURE.md) includes relationship and module diagrams.

## Results

All 820 recommendations and territory ranks matched the independent CSV retrieval path, using the same domain functions. The original prototype was also reconstructed separately with Decimal and compared across the extract. Its weighted denominator follows its availability rule. No arithmetic discrepancy was observed. The eligibility rule left all 541 outlets missing either month without a score.

|Queue|Scored|High|Medium|Low|Review|Min / median / max|
|---|---:|---:|---:|---:|---:|---|
|Phase 1|279|0|45|234|541|1.89 / 28.95 / 72.25|
|Recovery|136|4|59|73|0|8.12 / 40.96 / 81.78|
|Coverage|684|21|67|596|0|0 / 16.67 / 100|

Recovery combines 50 points of supported decline or explicit zero after positive history, 30 for visit gap and 20 for potential. Coverage combines 80 for gap and 20 for available potential. Missing billing alone adds no points. An unavailable factor leaves the denominator. A score can be high with sparse evidence. Show completeness and assignment beside it. The 46 ambiguous cases still need confirmation. No outlet has authoritative ownership. Rank within category only.

At 31 July OA0595 was BDM009's first recovery candidate in Trichy, Mobile Specialist. June 2,212,000 fell to July 806,000, down 63.56%. The last visit on June 5 was 56 days earlier. The rating moved from 72.25 to 81.78. BDM003's OA0057 was fourth in coverage after 87 days with neither monthly record. These results suggest questions for a visit, without proving loss causes or permanent inactivity.

## Implementation inventory

Relevant file tree. A plus marks a new file. Other listed files changed.

~~~text
backend/
  app/
    main.py
    directory.py +
    params.py +
    domain/priority.py +
    priority_repository.py +
    priority_service.py +
    recommendations.py +
  tests/
    test_foundation.py
    test_priority.py +
frontend/src/
  main.tsx
  directory.ts +
scripts/
  calibrate.py +
  verify_priority.py +
docs/
  PRIORITY_ENGINE.md +
  SCORING_VALIDATION.md +
  SYSTEM_ARCHITECTURE.md +
  PHASE_3.md +
  BUSINESS_RULES.md
  API_REFERENCE.md
  DEMO_SCENARIOS.md
  DATABASE_DESIGN.md
.dockerignore
AGENTS.md
PROJECT_PLAN.md
DECISIONS.md
AI-USAGE.md
~~~

The existing OpenAPI count assertion now expects twelve routes. The original nine were regression-tested against Neon. No changes to TASK.md, source CSVs, migration metadata, schema or database records.

## Automated verification

The user explicitly approved credential use for read-only checks of the four original tables and the Phase 2 regression. These commands summarize execution from the repository root. Future live runs require separate approval. The live commands used a read-only session default and recommendation requests also set read-only repeatable-read transactions.

~~~powershell
git status --short
.\.venv\Scripts\python.exe -m scripts.calibrate
.\.venv\Scripts\ruff.exe check backend scripts/calibrate.py scripts/verify_priority.py
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m scripts.smoke
$env:PGOPTIONS='-c default_transaction_read_only=on'
$env:VERIFY_ORIGINAL_PG='yes'
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --tb=short tests backend/tests
.\.venv\Scripts\python.exe -m scripts.calibrate --live
.\.venv\Scripts\python.exe -m scripts.smoke --live
~~~

Use a dedicated shell and close it after verification. The CSV replay regenerates only SCORING_VALIDATION.md. The live comparison checks the returned JSON for every BDM list and five outlet details. It measured four SELECTs per BDM request and three per detail plus one transaction command. No per-outlet query loop, persisted score or new index. These measurements establish statement counts, not a latency or load guarantee.

- [x] Original 23 checks plus 33 additional cases passed. One Starlette HTTPX deprecation warning remains. The initial duplicate-field failure and fix are in AI-USAGE.md.
- [x] Verified 8,878 typed records, unchanged SHA-256 digests, 774 inferred and 46 ambiguous candidates.
- [x] Historical month boundaries, null versus zero, no visits, inactive signals, deterministic ranking, missing factors, explanations, filters, pagination, invalid requests and unavailable service checked.
- [x] PostgreSQL and CSV parity across all 12 territories. OA0595, OA0363, OA0101, OA0207 and OA0057 checked individually. No external inference or transfer to another service.
- [x] Ruff, TypeScript, Vite and Edge at 375 and 1280 px passed. The offline and connected browser checks cover the existing directory. Recommendations are API-only. The existing incidental favicon 404 remains.
- [ ] Human validation of provisional July closure, currency, territory assumptions and weights. All four High recovery results are Mobile Specialists. Review the absolute potential cap before using labels to allocate effort.
- [ ] Original assessment email, Docker and clean evaluator startup remain unverified. Invalid database writes remain deliberately untested. No commit, push or deployment.

Ready for supervisor review before Phase 4. No Phase 4 work started.
