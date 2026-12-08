"""Opt-in local diagnostic events; never used to make analysis decisions."""
from contextvars import ContextVar
from functools import wraps
import json
import logging
from pathlib import Path
from uuid import uuid4

_sink = ContextVar("evaluation_trace", default=None)

class EvaluationTrace:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.path = self.directory / ("trace-" + uuid4().hex + ".jsonl")
        self.failed = False
        self.sequence = 0

    def write(self, event, payload):
        if self.failed:
            return
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
            self.sequence += 1
            record = {"schema_version": 1, "sequence": self.sequence, "event": event, **payload}
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        except Exception:
            self.failed = True
            logging.getLogger(__name__).warning("Evaluation trace unavailable; analysis continues without tracing")

def emit(event, **payload):
    sink = _sink.get()
    if sink is not None:
        sink.write(event, payload)

def traced_analysis(function):
    @wraps(function)
    def wrapped(self, identifier, comparison):
        token = _sink.set(getattr(self, "evaluation_trace", None))
        try:
            emit("analysis_start", analysis_id=identifier, comparison=comparison.model_dump())
            return function(self, identifier, comparison)
        finally:
            emit("analysis_end", analysis_id=identifier)
            _sink.reset(token)
    return wrapped
