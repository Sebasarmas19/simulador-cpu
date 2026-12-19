from collections import deque
from typing import Deque, List
from Core.process import Process, ProcessState
from Core.scheduler import GanttBlock, Scheduler, SimulationResult


class RoundRobinScheduler(Scheduler):
    def __init__(self, quantum: int = 2) -> None:
        if quantum <= 0:
            raise ValueError("El quantum debe ser un entero mayor que 0.")
        self.quantum = quantum
        self.name = f"Round Robin (Q={quantum})"

    def _schedule(self, processes: List[Process]) -> SimulationResult:
        pending = sorted(processes, key=lambda p: (p.arrival_time, p.pid))
        ready: Deque[Process] = deque()
        completed: List[Process] = []
        gantt: List[GanttBlock] = []
        current_time = 0

        while pending or ready:
            while pending and pending[0].arrival_time <= current_time:
                proc = pending.pop(0)
                proc.state = ProcessState.READY
                ready.append(proc)
            if not ready:
                next_arrival = pending[0].arrival_time
                self._append_gantt(gantt, "IDLE", current_time, next_arrival)
                current_time = next_arrival
                continue
            proc = ready.popleft()
            if proc.start_time is None:
                proc.start_time = current_time
            proc.state = ProcessState.RUNNING
            exec_time = min(self.quantum, proc.remaining_time)
            end_time = current_time + exec_time
            self._append_gantt(gantt, proc.pid, current_time, end_time)
            proc.remaining_time -= exec_time
            current_time = end_time
            while pending and pending[0].arrival_time <= current_time:
                arriving = pending.pop(0)
                arriving.state = ProcessState.READY
                ready.append(arriving)
            if proc.remaining_time == 0:
                proc.completion_time = current_time
                proc.state = ProcessState.TERMINATED
                completed.append(proc)
            else:
                proc.state = ProcessState.READY
                ready.append(proc)

        return SimulationResult(self.name, completed, gantt, current_time)
