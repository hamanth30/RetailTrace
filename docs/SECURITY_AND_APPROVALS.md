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



## Current checkpoints

Phase 2 checkpoints A through C completed by the user. D and E authorized and verified on the development database. Revised F passed. No public distribution authorized. Use the template above for each action with the specific target, authority and cost. A covers manual Neon provisioning. B covers manual configuration and separate approval to use credentials. C covers read-only identity, version, TLS and privilege checks. D covers Alembic 0001 and structural checks only. E covers import, repeat and read-back of 8,878 private records only after cloud processing and redistribution permissions are resolved. These include contact, geographic, financial and historical free-text fields. F now uses read-only verification on the original database with supplied data. No approval carries over to the next step. See LOCAL_SETUP.md.

## Phase 4 approvals

The user separately approved read-only verification, Alembic revision 0002 and one UI-confirmed BDM009 demonstration for the empty week starting 28 December 2026. Write scope is OA0595 and a real coverage candidate, a move and a cancellation of the coverage stop. The plan and history must remain in place. No source changes, cleanup, other weeks or further demonstrations are authorized by these approvals.

## Guided visits

The existing approval rules remain in force. Schema, read-only checks, demo writes and linked completion are separate scopes. Real counter credentials require separate provisioning approval. Run locally with trusted users only. Origin checks and BDM filtering provide no authentication. Require access control, request throttling, credential rotation, consent and retention policies before public use. No background tracking, external mapping, AI transfer or photos. Do not log input, raw GPS, landmarks, tokens or private responses.

## Management access
Management reports are unauthenticated and include internal information. Keep both servers on trusted loopback. Demo identity selection and report filters provide no authorization. Require authenticated roles, server-enforced scope, audit, retention and access controls before any public use. The reporting endpoint supports GET only. Evidence projections exclude raw coordinates, training labels and identity tokens. Report URLs can include session IDs. Avoid sharing URLs or unmasked captures. Phase 7 approval covered only private read-only checks. Obtain new approval for future sensitive operations.

## Phase 7.1
Authentication supersedes earlier demo identity guidance. See AUTHENTICATION.md. Migration, provisioning and live checks require separate approvals. Keep .private out of Git, Docker and distribution.
