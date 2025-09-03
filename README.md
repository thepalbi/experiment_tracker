This repository will contain a python module that creates, and manages, and exposes a library to interact with an experiment tracker.

creates / manages: 

starts the db, and does migrations.
DB should be sqlite, and all operations should be done transactional, to allow concurrent experiments writing to it


library to interact:

allows one to start a context like:
```
with lib.track(experiment_name, run_name) as tracker:
    // code
```

The heriarchy of objects should be:

Experiment(
    name: str,
    created_date: datetime,
    updated_date: datetime,
)

Run(
    name: str,
    created_date: datetime,
    finished_date: datetime,
    parameters: json,
    results: json,
)

this will be interacted with `tracker.set_paramaters(dict)` or `tracker.set_param(key, value)`
and 
`tracker.set_results(dict)` or `tracker.set_result(key, value)`


Comments(
    text: str,
    timestamp: datetime,
    of_run: Run,
)

this will be interacted with `tracker.add_comment(str)`

technologies:
python
alembic for migrations, and sqlalchemy for models

packages:
tracker/
    manager/
        create db and run migrations
    lib/
        tracking code that will be imported and executed from an experiment

Usage

- Initialize/upgrade the local SQLite database (creates `tracker.db`):
  - `env/bin/python -m tracker.manager.cli upgrade`
  - Or, if installed as a package: `tracker-manage upgrade`

- Track an experiment run from your code:
  ```python
  from tracker import track

  with track("my_experiment", "run_001") as t:
      t.set_parameters({"lr": 0.01, "batch": 32})
      t.set_param("seed", 42)
      # ... run your training/eval ...
      t.set_results({"acc": 0.91})
      t.set_result("loss", 0.23)
      t.add_comment("Good baseline")
  # on exit, the run's finished_date is set
  ```

Notes

- SQLite is configured with WAL mode and foreign keys enabled to better support concurrency.
- All writes happen inside SQLAlchemy transactional contexts (`session.begin()`).
- The database URL can be overridden via `TRACKER_DB_URL` environment variable.

Maintainer Notes

- For a deeper overview of the repo structure, design choices, conventions, and extension guidance, see `docs/PROJECT_CONTEXT.md`.
