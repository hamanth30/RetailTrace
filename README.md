# RetailTrace

Every outlet. Every visit. Every insight.

## Controlled assessment demo

Use Windows PowerShell in the project root with Python 3.12, Node and an authorized private .env containing DATABASE_URL. The configured database must contain the four supplied datasets and migration 0004. Never commit source records or secrets. See [setup](docs/LOCAL_SETUP.md).

Install dependencies if needed.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt -c backend/constraints.txt
npm.cmd --prefix frontend ci
```

Start the local API with explicit demo access.

```powershell
$env:ASSESSMENT_DEMO = 'true'
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:factory --factory --env-file .env --host 127.0.0.1 --port 8000 --no-access-log
```

In another terminal run `npm.cmd --prefix frontend run dev`. Open http://127.0.0.1:5173 and choose a BDM. Exit Demo returns to selection. Manager Login requires a separate authenticated account. Omit the flag in a fresh terminal to disable selection.

Passwordless BDM selection is intentional for controlled assessment demonstrations. Anyone with local access can select any listed profile and perform real writes in its scope. Never publicly expose this mode with confidential data. Use one API worker with no public proxy or tunnel. A restart clears demo sessions. Login mode does not set field evidence mode.

Server-side authorization separates BDM access from read-only management. Production BDM identity authentication is deliberately excluded. A production release needs verified individual accounts, authoritative territory permissions and HTTPS. See [access rules](docs/RBAC.md) and [Phase 7.1](docs/PHASE_7_1.md).
