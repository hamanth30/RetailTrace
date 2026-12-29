# Endpoint inventory before Phase 7.1
All business routes previously lacked authentication. Implemented enforcement under /api/v1 follows.

- Public GET health and ready return status only. Login is public. Me and logout require a session. Disable public schema and documentation routes.
- GET bdms and outlets returned global directories. Restrict BDM results to self and candidate outlets. Managers can read all.
- GET bdms/{bdm_code}, its outlets, recommendations, recommendations/summary, beat-plans, beat-plans/{week}, visits and followups trusted path identity. Match authenticated BDM or permit manager reads. PUT weekly plan requires matching BDM.
- GET outlets/{outlet_code}, billing, visits, intelligence and priority lacked scope. Require a unique reporting-town candidate matching the account, including flagged ambiguous history. Imported timelines remain shared within that scope. Production needs authoritative assignments.
- GET planning-settings requires either role. GET management/overview requires manager.
- POST visits and PUT visits/{key} trusted body identity. PATCH followups/{key} likewise. Bind to account and retain owner predicates for visit evidence, landmarks, answers, completion, abandonment and action closure. GET visits/{key} checks query identity and owner. Managers have read-only access. Missing or foreign objects return 404, role or identity mismatches 403, missing sessions 401.

## Hybrid assessment revision
GET auth/profiles and POST auth/demo are assessment-only exceptions. They list profiles and start a BDM-only session on loopback. POST auth/login accepts managers only. Existing ownership checks remain mandatory. Anyone with demo access can switch profiles by exiting and selecting again.
