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