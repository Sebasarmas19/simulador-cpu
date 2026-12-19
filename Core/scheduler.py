from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List
from Core.process import Process


@dataclass
class GanttBlock:
    pid: str
    start: int
    end: int

    @property
    def duration(self) -> int:
        return self.end - self.start


@dataclass
class SimulationResult:
    algorithm_name: str
    processes: List[Process]
    gantt: List[GanttBlock]
    total_time: int


class Scheduler(ABC):
    name: str = "Base"

    def run(self, processes: List[Process]) -> SimulationResult:
        if not processes:
            raise ValueError("Debe proporcionar al menos un proceso para simular.")
        clones = [p.clone() for p in processes]
        return self._schedule(clones)

    @abstractmethod
    def _schedule(self, processes: List[Process]) -> SimulationResult:
        pass

    @staticmethod
    def _append_gantt(gantt: List[GanttBlock], pid: str, start: int, end: int) -> None:
        if start >= end:
            return
        if gantt and gantt[-1].pid == pid and gantt[-1].end == start:
            gantt[-1].end = end
        else:
            gantt.append(GanttBlock(pid=pid, start=start, end=end))
