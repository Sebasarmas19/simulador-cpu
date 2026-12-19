from typing import List
from Core.process import Process, ProcessState
from Core.scheduler import GanttBlock, Scheduler, SimulationResult


class SJFScheduler(Scheduler):
    name = "SJF (No Apropiativo)"

    def _schedule(self, processes: List[Process]) -> SimulationResult:
        pending = sorted(processes, key=lambda p: (p.arrival_time, p.burst_time, p.pid))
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
            ready.sort(key=lambda p: (p.burst_time, p.arrival_time, p.pid))
            proc = ready.pop(0)
            proc.start_time = current_time
            proc.state = ProcessState.RUNNING
            end_time = current_time + proc.burst_time
            self._append_gantt(gantt, proc.pid, current_time, end_time)
            proc.remaining_time = 0
            proc.completion_time = end_time
            proc.state = ProcessState.TERMINATED
            current_time = end_time
            completed.append(proc)

        return SimulationResult(self.name, completed, gantt, current_time)
