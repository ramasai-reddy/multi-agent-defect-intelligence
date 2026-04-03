from __future__ import annotations

import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator


@dataclass
class TimerResult:
    start_time: float
    end_time: float
    elapsed_seconds: float


class Timer:
    def __init__(self) -> None:
        self.start_time: float | None = None
        self.end_time: float | None = None

    def start(self) -> None:
        self.start_time = time.perf_counter()

    def stop(self) -> TimerResult:
        if self.start_time is None:
            raise RuntimeError("Timer was not started.")
        self.end_time = time.perf_counter()
        return TimerResult(
            start_time=self.start_time,
            end_time=self.end_time,
            elapsed_seconds=self.end_time - self.start_time,
        )


@contextmanager
def timed_block() -> Iterator[Timer]:
    timer = Timer()
    timer.start()
    try:
        yield timer
    finally:
        timer.stop()