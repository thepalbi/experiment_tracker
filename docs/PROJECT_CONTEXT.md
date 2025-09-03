Project Context and Developer Notes

Overview

- Purpose: Minimal, transactional experiment tracker on SQLite using SQLAlchemy and Alembic.
- API: Context manager `tracker.track(experiment_name, run_name)` to log parameters, results, and comments.
- Concurrency: SQLite in WAL mode + foreign keys ON; all writes occur inside transactions.

Repository Layout

- `pyproject.toml`: Packaging, deps (SQLAlchemy 2.x, Alembic), console script `tracker-manage`.
- `.gitignore`: Ignores venv, caches, build artifacts, local DB.
- `alembic.ini`: Alembic config; DB URL falls back here but is normally read from `TRACKER_DB_URL`.
- `alembic/`: Migration env and scripts
  - `alembic/env.py`: Uses `TRACKER_DB_URL` (default from `alembic.ini`) and `tracker.models.Base.metadata`.
  - `alembic/versions/0001_create_core_tables.py`: Initial schema (experiments, runs, comments).
- `tracker/`:
  - `__init__.py`: Exposes `track`.
  - `db.py`: Engine + session factory. SQLite PRAGMA: WAL, synchronous=NORMAL, foreign_keys=ON.
  - `models.py`: SQLAlchemy models and relationships.
  - `lib/tracking.py`: Tracking context manager and user-facing methods.
  - `manager/cli.py`: CLI to run migrations (`upgrade`).

Database & Sessions

- URL Source: `TRACKER_DB_URL` (e.g., `sqlite:///./tracker.db`). Default is used if env var unset.
- Engine: Created in `tracker/db.py` with
  - `journal_mode=WAL`, `synchronous=NORMAL` for better concurrency.
  - `foreign_keys=ON` to enforce referential integrity.
  - `check_same_thread=False` (SQLite) to allow cross-thread use by the same connection.
- Sessions: `make_session_factory()` returns a factory with `autoflush=False`, `expire_on_commit=False`.

Models (tracker/models.py)

- Experiment
  - `name: str` (unique, indexed)
  - `created_date: datetime`
  - `updated_date: datetime`
  - Relationship: `runs`
- Run
  - `experiment_id: FK -> experiments.id`
  - `name: str`
  - `created_date: datetime`
  - `finished_date: Optional[datetime]`
  - `parameters: JSON` (default `{}`)
  - `results: JSON` (default `{}`)
  - Relationships: `experiment`, `comments`
- Comment
  - `run_id: FK -> runs.id`
  - `text: str`
  - `timestamp: datetime`
  - Relationship: `run`

Datetime Policy

- Use `datetime.datetime.now(datetime.UTC)` for all stored timestamps (UTC-aware).
- No `datetime.utcnow()` usages remain.

Tracking API (tracker/lib/tracking.py)

- Entry point: `from tracker import track`.
- Context manager creates/updates Experiment and creates a new Run inside a transaction.
- On `__exit__`, sets `finished_date` for the run inside a transaction.
- Methods (all transactional, merge semantics for dict fields):
  - `set_parameters(dict)` / `set_param(key, value)`
  - `set_results(dict)` / `set_result(key, value)`
  - `add_comment(text)`

CLI & Migrations

- Run migrations: `env/bin/python -m tracker.manager.cli upgrade` or `tracker-manage upgrade` if installed.
- Alembic reads DB URL via `TRACKER_DB_URL`; falls back to `alembic.ini`.
- Creating migrations (pattern):
  1) Update `tracker/models.py`.
  2) Generate a new revision (manually create under `alembic/versions/` here, or use Alembic locally if available).
  3) Apply with `upgrade`.

Coding Conventions & Preferences

- SQLAlchemy 2.x style (Declarative with `Mapped[...]` and 2.0 Engine).
- UTC-aware datetimes only (`datetime.datetime.now(datetime.UTC)`).
- Keep changes minimal and focused; avoid unrelated fixes.
- Commit messages: Conventional Commits style (feat, fix, chore, docs, refactor, etc.).
- Transactions: Use `session.begin()` for all writes; avoid partial updates outside of transactions.
- JSON fields: treat as immutable dicts and assign merged copies to trigger change tracking.

Common Operations

- Initialize/upgrade DB:
  - `TRACKER_DB_URL='sqlite:///./tracker.db' env/bin/python -m tracker.manager.cli upgrade`
- Programmatic usage:
  - See example in `README.md` under Usage.

Extending the Tracker (Guidance)

- New columns/relationships: Modify models, add Alembic migration, keep UTC timestamps and transactional writes.
- New APIs (e.g., list/query): Create read-only utilities in a new `tracker/lib/query.py` and/or add CLI commands.
- New backends: Abstract engine/session creation behind environment variable(s); keep Alembic configured to the active backend.
- Validation: Prefer lightweight smoke tests using `env/bin/python - <<PY ... PY` locally.

Ideas for Future Features

- Query helpers: list experiments, list runs, fetch run by ID/name.
- Tagging runs and experiments.
- Attach artifacts (paths or blobs) with integrity hashes.
- Simple HTML/CLI report for an experiment.
- Indexes for common queries (e.g., run name + experiment).

