"""Lightweight psutil resource monitor for Windows CPU and process RSS memory."""

import os
import time
from dataclasses import dataclass
import psutil


@dataclass
class ResourceSnapshot:
    elapsed_seconds: float
    process_rss_mb: float
    system_memory_percent: float
    system_cpu_percent: float


class ResourceMonitor:
    """Captures start/end CPU and process RSS memory without excessive polling."""

    def __init__(self) -> None:
        self._proc = psutil.Process(os.getpid())
        self._t0: float = 0.0

    def start(self) -> None:
        self._t0 = time.perf_counter()
        psutil.cpu_percent(interval=None)

    def stop(self) -> ResourceSnapshot:
        elapsed = round(time.perf_counter() - self._t0, 3)
        rss_mb = round(self._proc.memory_info().rss / (1024 * 1024), 2)
        sys_mem = psutil.virtual_memory().percent
        sys_cpu = psutil.cpu_percent(interval=None)
        return ResourceSnapshot(
            elapsed_seconds=elapsed,
            process_rss_mb=rss_mb,
            system_memory_percent=sys_mem,
            system_cpu_percent=sys_cpu,
        )
