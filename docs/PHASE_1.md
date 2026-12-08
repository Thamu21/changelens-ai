# Phase 1 completion record

## Acceptance criteria

| Criterion | Evidence |
| --- | --- |
| Python virtual environment | Existing project venv runs CPython 3.13.1; installed packages inspected |
| Reproducible dependencies | 27 exact versions/hash pins; installed metadata, resolver hashes and cached artifact hashes agree; pip check passes |
| FastAPI startup | User ran scripts/verify_backend.py successfully in ordinary Windows PowerShell |
| Health endpoint | User observed status ok and database ok from live HTTP probe |
| SQLite initialization | Foundation tests passed; initialization, persistence, rollback and schema checks covered |
| Automated tests | User reports 13/13 passing in 1.88 seconds under pytest 9.2.0 |

Phase 1 accepted using normal-terminal runtime evidence plus agent artifact review. A second clean installation was not performed; reproducibility is scoped to the pinned Windows x64 CPython 3.13 artifacts. Full package audit: DEPENDENCY_AUDIT.md.

The restricted agent rerun produced one pass and twelve fixture-setup permission errors, before those application tests ran. This is recorded separately from the user's successful runtime result. A JSON audit read initially used Windows default encoding; explicit UTF-8 fixed it.

## Deprecation decision

Installed Starlette 1.10.0 first imports httpx2, falls back to httpx, then emits the warning. HTTPX 0.29.0 still works. Keep the verified dependency set and leave the warning visible. Review migration during a deliberate dependency update, then rerun all tests; do not install a package solely to hide a warning.

Sources: installed starlette/testclient.py lines 25?44; https://starlette.dev/testclient/ ; https://www.starlette.io/release-notes/ .

## Architecture and request lifecycle

Uvicorn binds to localhost and serves the ASGI application created by create_app. Pydantic settings validates defaults, root-relative .env and environment overrides. Lifespan creates the data directory, initializes the SQLAlchemy engine/schema and publishes a session factory. Shutdown disposes connections.

Requests pass through CORS, routing and schema validation. A synchronous health handler runs its database query through FastAPI's threadpool route handling. SQLite SELECT/readiness checks produce a typed JSON response: 200 for healthy, 503 for unavailable. Generic errors avoid returning SQL, filesystem paths or request content. OpenAPI describes the API; the docs UI uses external static assets by default.

SQLAlchemy separates connection/transaction management from routes. SQLite is an on-disk local database; foreign keys are enabled on every connection. The Phase 1 marker table has a primary key, schema revision and creation time. Repeated initialization is idempotent. Phase 2 subsequently adds domain tables and revision 2; the original Phase 1 test result predates that change.

Pytest isolates data with temporary paths, TestClient exercises lifespan/HTTP in-process, and a separate Uvicorn subprocess verifies the actual localhost launch. Mocking database failure checks the 503 path; a passing health test does not prove future LLM availability.

## Interview questions

1. Why use both a venv and a hash lock? Isolation and reproducible artifacts are distinct concerns.
2. Why initialize through lifespan? Resources are acquired before requests and disposed on shutdown.
3. Why test rollback? Failed operations must not leave committed partial records.
4. Why separate health from model status? Backend readiness and inference availability are independent.

The user conditionally approved Phase 2 after these checks; no additional phase approval was needed. Phase 3 remains gated.
