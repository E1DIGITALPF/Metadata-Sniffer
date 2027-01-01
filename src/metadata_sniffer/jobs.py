"""In-process extraction job state for the local web UI."""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Any

from metadata_sniffer.models import ExtractionResult


@dataclass
class JobState:
    status: str = "idle"
    phase: str = ""
    progress: int = 0
    total: int = 0
    message: str = ""
    error: str | None = None
    result: ExtractionResult | None = None
    artifacts: dict[str, Any] = field(default_factory=dict)
    stem: str = "forensic_metadata"


class JobStore:
    """Thread-safe holder for the current extraction."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._state = JobState()
        self._stop = threading.Event()

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            state = self._state
            payload: dict[str, Any] = {
                "status": state.status,
                "phase": state.phase,
                "progress": state.progress,
                "total": state.total,
                "message": state.message,
                "error": state.error,
                "stem": state.stem,
                "has_result": state.result is not None,
            }
            if state.result is not None:
                payload["custody"] = state.result.custody.to_dict()
                payload["demo"] = state.result.demo
            return payload

    def result(self) -> ExtractionResult | None:
        with self._lock:
            return self._state.result

    def artifacts(self) -> dict[str, Any]:
        with self._lock:
            return dict(self._state.artifacts)

    def begin(self, stem: str) -> None:
        with self._lock:
            if self._state.status == "running":
                raise RuntimeError("An extraction is already running.")
            self._stop.clear()
            self._state = JobState(status="running", stem=stem, message="Starting…")

    def update(self, phase: str, progress: int, total: int, message: str) -> None:
        with self._lock:
            if self._state.status != "running":
                return
            self._state.phase = phase
            self._state.progress = progress
            self._state.total = total
            self._state.message = message

    def complete(self, result: ExtractionResult, artifacts: dict[str, Any]) -> None:
        with self._lock:
            self._state.status = "completed"
            self._state.result = result
            self._state.artifacts = artifacts
            self._state.progress = len(result.files)
            self._state.total = len(result.files)
            self._state.phase = "completed"
            self._state.message = f"Extracted {len(result.files)} objects."
            self._state.error = None

    def fail(self, error: str) -> None:
        with self._lock:
            self._state.status = "error"
            self._state.error = error
            self._state.message = error

    def request_stop(self) -> None:
        self._stop.set()
        with self._lock:
            if self._state.status == "running":
                self._state.message = "Stopping…"

    def should_stop(self) -> bool:
        return self._stop.is_set()
