from typing import List
from Core.process import Process, ProcessState
from Core.scheduler import GanttBlock, Scheduler, SimulationResult


class PriorityScheduler(Scheduler):
    def __init__(self, preemptive: bool = False) -> None:
        self.preemptive = preemptive
        mode = "Apropiativo" if preemptive else "No Apropiativo"
        self.name = f"Prioridades ({mode})"

    def _schedule(self, processes: List[Process]) -> SimulationResult:
        pending = sorted(processes, key=lambda p: (p.arrival_time, p.priority, p.pid))
        ready: List[Process] = []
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
            ready.sort(key=lambda p: (p.priority, p.arrival_time, p.pid))
            proc = ready.pop(0)
            if proc.start_time is None:
                proc.start_time = current_time
            proc.state = ProcessState.RUNNING
            if not self.preemptive:
                exec_time = proc.remaining_time
            else:
                if pending:
                    next_event = pending[0].arrival_time - current_time
                    exec_time = min(proc.remaining_time, max(1, next_event))
                else:
                    exec_time = proc.remaining_time
            end_time = current_time + exec_time
            self._append_gantt(gantt, proc.pid, current_time, end_time)
            proc.remaining_time -= exec_time
            current_time = end_time
            if proc.remaining_time == 0:
                proc.completion_time = current_time
                proc.state = ProcessState.TERMINATED
                completed.append(proc)
            else:
                proc.state = ProcessState.READY
                ready.append(proc)

        return SimulationResult(self.name, completed, gantt, current_time)
