# Phase 1 setup and verification

[Production plan](production-plan.html) · [Current settings](../.env.example)

## Scope

The existing local demo still runs with Python 3.9+ and SQLite. It includes the question report form and admin queue. Keep it local and use synthetic data. The FastAPI entry point is a separate preview of the same application logic. Public deployment remains blocked on authentication, permissions, privacy review, load tests, backup and recovery.

## Local FastAPI preview

Use Python 3.12. From the project root, use a dedicated virtual environment.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/python -m uvicorn asgi:create_app --factory --app-dir app --host 127.0.0.1 --port 8090
```

Stop any previous server on that port first. Open http://127.0.0.1:8090 using the exact configured origin. The new entry point uses a separate SQLite file by default. It expires attempts on the next API request using the original deadline. It does not run the demo's background timer. Keep one process for the initial preview.

| Variable | Behaviour |
|---|---|
| APP_ENV | local by default. staging and production require HTTPS and PostgreSQL. |
| APP_URL | Exact browser origin including the port. Defaults to http://127.0.0.1:8090 locally. |
| DATABASE_URL | Absolute SQLite filename locally or PostgreSQL URI. Default local file is student-data/phase1.sqlite3. Use a separate database for each environment. |
| ENABLE_DEMO_LOGIN | Defaults to false. Only enable for synthetic local testing on loopback. The local demo key is printed on startup when enabled. Compose forces this off. |
| POSTGRES_PASSWORD | Compose only. Use a unique URL-safe secret. Never commit it. |
| MARKMIGO_TEST_POSTGRES | Optional disposable PostgreSQL test database URL ending in /markmigo_test. The tests write synthetic rows. |

The standalone process reads environment variables. Compose reads its own .env file. The legacy app/main.py keeps its original demo behaviour and does not use these settings. Do not expose either entry point publicly. When sign-in is disabled only guest sessions are accepted. Do not reuse a demo database for staging.

## Local Compose rehearsal

Install Docker with Compose. Create a private .env from .env.example if one does not exist, set POSTGRES_PASSWORD to a unique random URL-safe value, then run

```sh
docker compose up --build -d
docker compose ps
curl -fsS http://127.0.0.1:8090/health/live
curl -fsS http://127.0.0.1:8090/health/ready
```

The database has no host port. The app binds to loopback on the host. PostgreSQL persists in the pgdata volume. Use `docker compose down` without deleting volumes. The application image contains private question files. Keep it in a private registry. The local Compose database owner is for rehearsal only. Separate schema ownership and runtime privileges before hosting. Paper publication needs persistent writable storage in Phase 6. The preview image is deliberately read-only to the app user for these files.

## Migrations and cutover

Startup applies ordered SQL files once per database under a transaction, then validates the paper catalog and syncs its registry. SQLite keeps its existing tables. Earlier registry columns are upgraded by papers.sync. PostgreSQL uses an identity column for new drafts and row locks for session and attempt updates. The adapter supports simple statements using positional question-mark placeholders. Migration files must use simple semicolon-delimited statements. Add a new numbered migration for each future change.

This creates an empty PostgreSQL installation with the prepared catalog. It does not copy existing SQLite accounts, answer sheets, reports, grades or sessions. Before any real cutover, freeze writes, back up SQLite with its backup API and preserve the exact paper catalog, master archives and images. Rehearse importing users, papers, attempts and reports in dependency order, excluding demo identities and sessions. Compare row counts, IDs, publication state, score totals and snapshot hashes. Test resuming timed exams, restore from backup and confirm rollback before switching traffic. Do not run two writable systems during the switch.

## Verification

```sh
.venv/bin/python -m unittest discover -s app -v
node --check app/static/ui.js
```

Check the test summary for skips. The HTTP test requires the test dependencies. The PostgreSQL test requires a dedicated empty markmigo_test database and the environment variable above. Run the full suite and a concurrent submission rehearsal before declaring Phase 1 complete. Confirm the browser cannot retrieve master JSON or login codes. Repeat the saved-attempt and report checks after a restart.

For the local demo, start a guest quick test, choose Report question, submit a reason, and confirm the timer and answer remain intact. In another browser session sign in as the local admin, view the reported question and resolve it. Verify a student cannot access the queue. Resolution records a reviewer and timestamp. Edit the master and revise affected papers separately if a report is confirmed.
