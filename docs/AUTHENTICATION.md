# Hybrid authentication

Set ASSESSMENT_DEMO=true explicitly for the local assessment. The default is false. Production rejects profile access regardless of this flag. Both client and requested host must be loopback. Keep proxies and tunnels away from this service. GET /api/v1/auth/profiles exposes only code, name and territory when enabled. POST /api/v1/auth/demo accepts only bdm_code and validates it against the source directory. No account or database session is inserted. A random eight-hour cookie maps to a server-side digest and code in process memory. The registry is bounded to 256 entries. Selecting again invalidates the prior demo token. Exit Demo revokes it and unmounts the workspace. Sign out of a manager session before entering demo mode.

Profile selection is an assessment convenience with real scoped business writes. It proves no identity. It never grants manager access or changes visit evidence mode. The following password and persistent session rules apply to managers.

Use one origin. During development open http://127.0.0.1:5173 and run the FastAPI backend on 127.0.0.1:8000. Vite proxies /api. The container serves the built SPA and API together. Set APP_ENV=production, CORS_ORIGINS=[] and use HTTPS with trusted proxy and host restrictions in production. Do not configure a cross-origin VITE_API_BASE. Keep the assessment instance private.

POST /api/v1/auth/login accepts username and password only. Use JSON and X-RetailTrace set to 1 on all writes including login and logout. Requests from unexpected origins are rejected. This custom header forces cross-origin browser preflight. Credentialed CORS accepts explicit origins only. Use same-origin deployment and protect against XSS. No registration, password recovery or role selection.

Login accepts up to 4 KiB, usernames up to 64 characters and passwords up to 128. Lookup normalizes case and surrounding username whitespace. Argon2id uses argon2-cffi generated salts. Unknown and disabled accounts take a dummy verification and return the same 401 as incorrect passwords. The process admits ten attempts per client address and sixty overall per rolling minute, counting successes too. This resets on restart, is not shared between workers and can penalize users behind a proxy.

Each success issues 32 random bytes encoded as a URL-safe opaque cookie. Only the SHA-256 digest persists. HttpOnly, Strict SameSite, API path, no Domain and an eight-hour lifetime apply. Secure is enabled in production or on HTTPS. GET /api/v1/auth/me restores the profile. Every protected request checks the active account and unexpired, unrevoked session. POST /api/v1/auth/logout with an empty JSON object revokes that session and expires its cookie. Other devices have independent sessions. Expired rows are ignored. Cleanup requires separate authorization.

The UI gates protected content, checks the session every minute, clears account state on 401 and notifies other tabs of login and logout. Refresh preserves authorized routes. Fresh sign-in goes to the assigned workspace. Save drafts before logging out. Authentication role and visit evidence mode are independent.

Design references include the [OWASP session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [argon2-cffi API](https://argon2-cffi.readthedocs.io/en/stable/api.html).
## Hosted assessment exception

On Render, APP_ENV=production and ASSESSMENT_DEMO=true enable public BDM selection on the assigned hostname. Manager access still requires credentials. See [operational limits](PHASE_9.md#render-assessment).

## Rbac

All business routes previously lacked authentication. Implemented enforcement under /api/v1 follows.

- Public GET health and ready return status only. Login is public. Me and logout require a session. Disable public schema and documentation routes.
- GET bdms and outlets returned global directories. Restrict BDM results to self and candidate outlets. Managers can read all.
- GET bdms/{bdm_code}, its outlets, recommendations, recommendations/summary, beat-plans, beat-plans/{week}, visits and followups trusted path identity. Match authenticated BDM or permit manager reads. PUT weekly plan requires matching BDM.
- GET outlets/{outlet_code}, billing, visits, intelligence and priority lacked scope. Require a unique reporting-town candidate matching the account, including flagged ambiguous history. Imported timelines remain shared within that scope. Production needs authoritative assignments.
- GET planning-settings requires either role. GET management/overview requires manager.
- POST visits and PUT visits/{key} trusted body identity. PATCH followups/{key} likewise. Bind to account and retain owner predicates for visit evidence, landmarks, answers, completion, abandonment and action closure. GET visits/{key} checks query identity and owner. Managers have read-only access. Missing or foreign objects return 404, role or identity mismatches 403, missing sessions 401.

## Hybrid assessment revision
GET auth/profiles and POST auth/demo are assessment-only exceptions. They list profiles and start a BDM-only session on loopback. POST auth/login accepts managers only. Existing ownership checks remain mandatory. Anyone with demo access can switch profiles by exiting and selecting again.
