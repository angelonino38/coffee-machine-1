from __future__ import annotations

import json
import threading
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict


class StateStore(ABC):
    """Abstract store for machine state"""

    @abstractmethod
    def load(self) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def save(self, state: Dict[str, Any]) -> None:
        raise NotImplementedError


class InMemoryStateStore(StateStore):
    def __init__(self, initial_state: Dict[str, Any] | None = None):
        self._state: Dict[str, Any] = initial_state or {}
        self._lock = threading.RLock()

    def load(self) -> Dict[str, Any]:
        with self._lock:
            # Return a shallow copy so callers cannot mutate our cache directly.
            return self._state.copy()

    def save(self, state: Dict[str, Any]) -> None:
        with self._lock:
            self._state = state.copy()


class FileStateStore(StateStore):
    def __init__(self, path: Path):
        self._path = path
        self._lock = threading.RLock()
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> Dict[str, Any]:
        with self._lock:
            if not self._path.exists():
                return {}
            data = json.loads(self._path.read_text(encoding="utf-8"))
            return dict(data)

    def save(self, state: Dict[str, Any]) -> None:
        serialized = json.dumps(state, indent=2)
        with self._lock:
            tmp_path = self._path.with_suffix(".tmp")
            tmp_path.write_text(serialized, encoding="utf-8")
            tmp_path.replace(self._path)


