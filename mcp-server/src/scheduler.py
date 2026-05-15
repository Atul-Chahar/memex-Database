"""Simple task scheduler for periodic wiki maintenance."""

import logging
import time
from threading import Event, Thread
from typing import Callable

logger = logging.getLogger("memex")


class TaskScheduler:
    def __init__(self):
        self._tasks: list[tuple[int, Callable]] = []
        self._stop_event = Event()
        self._thread: Thread | None = None

    def schedule(self, interval_seconds: int, task: Callable):
        self._tasks.append((interval_seconds, task))
        logger.info(f"Scheduled task {task.__name__} every {interval_seconds}s")

    def start(self):
        if self._thread is not None:
            return
        self._stop_event.clear()
        self._thread = Thread(target=self._run_loop, daemon=True, name="memex-scheduler")
        self._thread.start()
        logger.info("TaskScheduler started")

    def stop(self):
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=5)
            self._thread = None
        logger.info("TaskScheduler stopped")

    def run_once(self):
        for interval_seconds, task in self._tasks:
            try:
                task()
            except Exception:
                logger.exception(f"Task {task.__name__} failed")

    def _run_loop(self):
        last_run: dict[int, float] = {}
        for i, (interval_seconds, _task) in enumerate(self._tasks):
            last_run[i] = 0

        while True:
            now = time.time()
            for i, (interval_seconds, task) in enumerate(self._tasks):
                if now - last_run[i] >= interval_seconds:
                    try:
                        task()
                    except Exception:
                        logger.exception("Task %s failed", task.__name__)
                    last_run[i] = now
            if self._stop_event.is_set():
                break
            self._stop_event.wait(1)
