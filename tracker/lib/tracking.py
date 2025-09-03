from __future__ import annotations

from contextlib import AbstractContextManager
import datetime
from typing import Optional, Dict, Any

from sqlalchemy import select, update

from ..db import make_session_factory
from ..models import Experiment, Run, Comment


class Tracker(AbstractContextManager):
    def __init__(self, experiment_name: str, run_name: str):
        self.experiment_name = experiment_name
        self.run_name = run_name
        self._session_factory = make_session_factory()
        self._session = None
        self._run: Optional[Run] = None

    def __enter__(self) -> "Tracker":
        self._session = self._session_factory()
        # transactional creation/retrieval
        with self._session.begin():
            exp = self._session.scalar(
                select(Experiment).where(Experiment.name == self.experiment_name).limit(1)
            )
            if exp is None:
                exp = Experiment(name=self.experiment_name)
                self._session.add(exp)
                self._session.flush()
            else:
                exp.updated_date = datetime.datetime.now(datetime.UTC)

            run = Run(
                experiment_id=exp.id,
                name=self.run_name,
            )
            self._session.add(run)
            self._session.flush()
            self._run = run
        return self

    # Parameters
    def set_parameters(self, params: Dict[str, Any]) -> None:
        self._ensure_open()
        with self._session.begin():
            current = dict(self._run.parameters or {})
            current.update(params)
            self._run.parameters = current
            self._session.add(self._run)

    def set_param(self, key: str, value: Any) -> None:
        self.set_parameters({key: value})

    # Results
    def set_results(self, results: Dict[str, Any]) -> None:
        self._ensure_open()
        with self._session.begin():
            current = dict(self._run.results or {})
            current.update(results)
            self._run.results = current
            self._session.add(self._run)

    def set_result(self, key: str, value: Any) -> None:
        self.set_results({key: value})

    # Comments
    def add_comment(self, text: str) -> None:
        self._ensure_open()
        with self._session.begin():
            c = Comment(run_id=self._run.id, text=text)
            self._session.add(c)

    # Introspection helpers
    @property
    def run_id(self) -> Optional[int]:
        return self._run.id if self._run is not None else None

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            if self._session is not None and self._run is not None:
                with self._session.begin():
                    self._run.finished_date = datetime.datetime.now(datetime.UTC)
                    self._session.add(self._run)
        finally:
            if self._session is not None:
                self._session.close()
                self._session = None

    def _ensure_open(self) -> None:
        if self._session is None or self._run is None:
            raise RuntimeError("Tracker context is not active")


def track(experiment_name: str, run_name: str) -> Tracker:
    return Tracker(experiment_name, run_name)
