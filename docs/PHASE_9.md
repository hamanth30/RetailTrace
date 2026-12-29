# Phase 9 delivery review

## Recommended path

Use the local Windows launcher for the full assessment on an authorized machine. No hosting account is needed. The optional Render assessment below extends the local workflow with direct BDM selection. Treat the user-reported manual review as separate from automated checks. TASK.md is reconstructed and the original email was unavailable.

## Package

- start.py handles Python 3.12, the virtual environment, pinned dependencies, npm ci and npm run build. scripts/launch.py runs Uvicorn on 127.0.0.1 with untrusted proxy headers disabled. Run `python start.py` from the project root.
- backend/app/serve.py serves frontend/dist alongside API routes. The workspace allowlist handles page refresh. Static files do not replace API errors.
- Dockerfile builds the UI using Node 26 and copies the output into a non-root Python 3.12 image. backend/runtime.txt separates service requirements from the full backend/requirements.txt. .dockerignore limits context to application code, package metadata and build inputs.
- compose.yaml launches that single service with `docker compose up --build` on loopback port 8000. Neon stays external. The optional local database profile is unnecessary. The default local HTTP container disables demo selection because a bridged client is not a loopback peer. No Docker CLI was available to validate the image or Compose startup.
- .env.example, README, LOCAL_SETUP, SYSTEM_ARCHITECTURE, SUBMISSION_CHECKLIST, PROJECT_PLAN, DECISIONS and AI-USAGE document configuration, handoff and checks.

## Verification

144 pytest cases passed with VERIFY_ORIGINAL_PG=yes, including TLS, read-only source equality, keys and orphan checks. One Starlette TestClient deprecation warning remains. The import dry run verified all four original hashes and 8,878 rows. No source changes, imports, migrations or persistent session creation. Ruff, pip check, TypeScript and Vite production compilation passed.

The approved loopback probe uses `python start.py --smoke --port 18267` and exits after testing. It forces SQLAlchemy transactions read-only and uses a temporary in-memory selection. Health, readiness, compiled entry assets, workspace refresh paths, an unknown API path, 12 profiles, BDM009 selection, dashboard summary, OA0595 intelligence, schedules, visits, follow-ups and logout were checked. Management returned 401 before selection and 403 after. Automated guards cover read-only managers and disabled production demo access. Browser navigation and responsive captures are from [Phase 7.1](PHASE_7_1.md). No new device checks, live manager login or authenticated live management report in Phase 9.

## Render assessment

This revision supersedes earlier local-only deployment guidance for the assessment. The existing Dockerfile serves both workspaces. A single instance and one worker are required. No schema changes. Treat the deployed URL as public.

1. Push the reviewed changes manually to the connected branch before service creation. Verify the deployment commit. Use the repository root, Docker runtime, ./Dockerfile and the default Docker command. Set the HTTP health check to /api/v1/health.
2. Set APP_ENV=production, ASSESSMENT_DEMO=true, API_PREFIX=/api/v1 and CORS_ORIGINS=[]. Keep DATABASE_URL private with TLS enabled. Render supplies PORT and RENDER_EXTERNAL_HOSTNAME. The app uses the exact onrender.com HTTPS origin, overriding manual origins. Custom domains are unsupported. Render terminates HTTPS and the app sets Secure cookies even on the internal HTTP hop.
3. Open the service root in a private window. Check the dropdown, selection, refresh, management denial and Exit Demo. Manager Login requires separate credentials. Replace the weak manager password before deployment.
4. The hosted demo is publicly accessible. Anyone can choose any BDM, read their data and make persistent changes. Use only approved sample data. Service restarts clear temporary BDM sessions but retain database activity.
5. Disable ASSESSMENT_DEMO to turn off selection or suspend the service after evaluation. Health checks alone do not verify database connectivity.

[Render Web Services](https://render.com/docs/web-services) documents port binding. [Free service limits](https://render.com/docs/free) include idle spin-down after 15 minutes and 750 shared instance hours per workspace per month. Cold starts, build and bandwidth limits, Neon usage may affect evaluation.

## Repository and submission

Local main tracked origin/main at 3cf8023 before packaging. GitHub origin configured. A targeted history filename review found no actual .env, CSV, key or database dump matches. Tracked text checks found no matches for selected Neon credential, private key and token patterns. These checks cannot rule out every secret. The repository includes 45 PNG files. The authentication harness masks sensitive selectors. Review all images and history manually before publication. Remote visibility and evaluator permissions are unknown. No commit, push, account provisioning, hosting or video submission.

The owner should arrange approved private dataset access or a supervised run. For a clean evaluator environment use the four original files supplied privately and an independently authorized database. Do not distribute the owner's connection string. A separate manager credential must be replaced and delivered privately before evaluator access. See [submission checklist](SUBMISSION_CHECKLIST.md). Phase 10 remains on hold.

### Measured local run

The Python launcher finished the full smoke run in 402.8 seconds (6 minutes 43 seconds rounded), including npm ci, TypeScript, Vite, service startup, read-only checks and shutdown. The existing Python 3.12 environment, npm cache, private configuration and populated Neon database were available. This timing does not establish a clean checkout result.
Hosted revision verification supersedes the earlier local-only scope. 145 tests passed, one live Neon check skipped. Ruff, pip check, TypeScript, Vite and a simulated hosted entry, asset and refresh check passed. The owner pushed the earlier package. Hosted changes require a new push. Docker build, Render service and live hosted sign-in remain unverified.
