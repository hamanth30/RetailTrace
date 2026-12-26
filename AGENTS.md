# RetailTrace – Retail Intelligence & Field Visit Management Platform

Every outlet. Every visit. Every insight.

## Working agreement

- Inspect existing files and read TASK.md fully before implementing features. If missing, request the original. Reconcile the brief with assessment rules and submission requirements. Surface conflicts before acting on them.
- Respect the current phase. Plan through Dec 28 night, 2026. Reserve Dec 29 for verification and authorized submission by 18:30 IST. Eight hours is the assessment estimate. Preserve working functionality and prioritize one complete BDM workflow. Avoid unrelated features and in-app AI.
- Keep PROJECT_PLAN.md current. Record assumptions and trade-offs in DECISIONS.md. Log actual AI contributions, errors, corrections and verification in AI-USAGE.md. Distinguish automated checks from human review.
- Never modify data/raw CSVs. Use supplied records. Keep unknowns explicit. Never invent business facts or expose secrets or personal data in logs and submissions.
- Obtain approval before installing system software, pushing or publishing.

## Product

Start with BDM selection, explain outlet priorities, plan a weekly beat and review billing and visit history. Support starting a visit, capturing location and outlet identity evidence, then completing up to five contextual checklist items. Record agreed actions, support, collections discussion and next order intent. Derive management visibility from completed visits without extra reporting.

Label simulated evidence wherever shown. GPS and QR scans cannot establish that a conversation happened. Make ranking deterministic and explain reasons in business terms.

Use mobile-first layouts, Inter with system fallbacks, primary #0F766E, secondary #0F172A and background #F8FAFC.

## Engineering

- Use React, Vite, TypeScript, Tailwind CSS, React Router, Recharts and Lucide React. Restrict Node.js to frontend development and compilation.
- Use Python 3.12 (Windows workspace interpreter `.venv\Scripts\python.exe`), FastAPI, Uvicorn, Pydantic, pydantic-settings, REST/OpenAPI, PostgreSQL 17, synchronous SQLAlchemy 2.x, Psycopg 3, Alembic and Pandas. Validate API inputs and use parameterized SQL. Keep a single application without alternative frameworks, databases, queues or microservices.
- Test with Pytest and HTTPX. Use the original PostgreSQL database and supplied records for read-only integration checks and Playwright for critical paths. Do not provision a test database or insert synthetic fixtures. Run relevant tests and builds after changes and disclose gaps.
- Deliver a multi-stage Docker build, Compose with persistent PostgreSQL storage and documented non-Docker startup.

Use pooled request-scoped sessions, transactions, dedicated non-superuser access and environment-only DATABASE_URL. Use NUMERIC for money, DATE for calendar dates and TIMESTAMPTZ for events. Use Haversine for proximity. No PostGIS, Redis, Celery or Kubernetes without approval. Design reusable accessible mobile and desktop components with loading, empty, error and success states.

## Scope and delivery

- TASK.md is the primary assessment source. If empty or absent, defer claims about assessment compliance. Keep project choices separate from assessment requirements.
- Phase 1 covers read-only profiling and business rules. Begin PostgreSQL schema work and ingestion in Phase 2. Stop at the requested phase boundary.
- Keep original datasets and derived databases out of Git. Document private input provisioning and test a clean checkout before handoff. Docker is optional for local development. Check submission rules separately.

## Assessment checks

TASK.md identifies itself as a reconstructed summary. Verify against the original email before implementation. See PROJECT_PLAN.md for the submission checklist. Use at most one clarification round with approval.

- Compare outlet performance with the previous month. Vary checklists by outlet type and cap each at five items including blockers, distributor support, collections and the order obtained or requirements.
- Make adjacent counters distinguishable beyond GPS. Show the owner visit evidence, outlet, discussion, prioritization and resulting actions through the BDM workflow.
- The stack, weekly planner UI and evidence mechanisms are project choices. TASK.md allows a live URL or one-command clean startup with evaluator access within 15 minutes. Test and time the chosen path.
- Keep a factual record of specific AI mistakes, detection and resolution. Prepare the README, GitHub link and approximately five-minute demo as detailed in the plan.

# 2. Mandatory human approval policy

This is a permanent project-wide policy.

Update AGENTS.md to include this policy so that it applies to all future development phases and Codex sessions.

I want to retain control over sensitive operations, credentials, external accounts, confidential datasets and irreversible actions.

## 2.1 Operations permitted without additional approval

You may automatically:

- Inspect local project files.
- Read project documentation.
- Analyze the four original CSV files locally.
- Write and modify application source code.
- Create non-sensitive configuration templates.
- Create .env.example with placeholders.
- Install necessary project-level Python and npm dependencies.
- Write database models and migration files.
- Write ingestion scripts.
- Run non-destructive local tests.
- Run frontend builds and type checks.
- Run linting and formatting checks.
- Update technical documentation.
- Inspect Git status and diffs.
- Prepare deployment configuration without deploying.

## 2.2 Operations requiring explicit human approval

You must pause and obtain my explicit consent before:

- Creating an external account.
- Logging into my external accounts.
- Accessing the Neon console through browser automation.
- Creating a Neon project, branch, database or database role.
- Changing cloud database settings.
- Accessing, reading or modifying confidential credentials.
- Reading the contents of actual secret-bearing .env files.
- Creating or modifying actual .env files.
- Storing database passwords or connection strings.
- Executing migrations against cloud databases.
- Uploading or importing original assessment datasets into any external cloud service.
- Sending confidential data to external APIs.
- Deleting or truncating database tables.
- Deleting database records.
- Resetting a database.
- Performing destructive migration operations.
- Installing system-level software.
- Modifying operating system settings.
- Changing firewall or network settings.
- Creating Git commits.
- Pushing code to GitHub.
- Creating or modifying remote repositories.
- Deploying the application publicly.
- Enabling paid services.
- Performing operations that may incur financial charges.
- Sending emails or contacting assessment organizers.

Do not interpret general permission to execute Phase 2 as approval for any sensitive operation.

Approval must be specific to the described action and its intended target.

Do not reuse approval for unrelated sensitive actions.

## 2.3 Approval checkpoint procedure

Whenever a sensitive operation is required:

1. Stop before performing that operation.
2. Explain why the operation is necessary.
3. Explain exactly what will be created, accessed or modified.
4. Identify the target environment.
5. Explain any security, privacy or financial implications.
6. Provide manual instructions when appropriate.
7. Ask for explicit approval.
8. Wait for my response.

Use this format:

HUMAN APPROVAL REQUIRED

Checkpoint:
Required action:
Reason:
Target environment:
Data or credentials involved:
Security implications:
Expected cost:
Manual steps:
What can continue without approval:
Approval requested:

Do not bypass approval by using another tool, script, browser, subprocess or alternative service.

If unrelated non-sensitive tasks can continue safely, you may complete them while the sensitive task remains pending.

## 2.4 Credential handling

Never ask me to paste database passwords, API keys or complete secret connection strings into the Codex conversation.

Never print credentials in terminal output, application logs, documentation or completion reports.

Never hardcode credentials into source code.

Never include credentials in Git.

Never read or display secret-bearing environment files without explicit approval.

Prefer that I manually configure actual .env files using my local editor.

You may provide the expected variable names and placeholder formats.

Verify configuration through safe connection checks that do not display secret values.

Ensure all actual environment files are excluded from Git.



## Recommendation boundaries

Keep scoring deterministic and free of database calls. Preserve SQLAlchemy Core and request-scoped sessions. Separate HTTP filters, snapshot retrieval and domain policy. Rank within a territory and category. Document and replay policy changes. Use the configured historical anchor and keep live data separate. The current development target is Neon PostgreSQL 18.7.

## Planning safety

Normal BDM saves require an explicit review and confirmation. Phase 4 database migration, live verification and developer demonstration writes require separate scoped approvals. A beat plan is application activity, never imported history or proof of a completed visit.
