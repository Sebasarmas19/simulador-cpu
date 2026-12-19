from typing import List
from Core.process import Process, ProcessState
from Core.scheduler import GanttBlock, Scheduler, SimulationResult


class FCFSScheduler(Scheduler):
    name = "FCFS"

    def _schedule(self, processes: List[Process]) -> SimulationResult:
        ordered = sorted(processes, key=lambda p: (p.arrival_time, p.pid))
        gantt: List[GanttBlock] = []
        current_time = 0

        for proc in ordered:
            if current_time < proc.arrival_time:
                self._append_gantt(gantt, "IDLE", current_time, proc.arrival_time)
                current_time = proc.arrival_time
            proc.state = ProcessState.READY
            proc.start_time = current_time
            proc.state = ProcessState.RUNNING
            end_time = current_time + proc.burst_time
            self._append_gantt(gantt, proc.pid, current_time, end_time)
            proc.remaining_time = 0
            proc.completion_time = end_time
            proc.state = ProcessState.TERMINATED
            current_time = end_time

        return SimulationResult(self.name, ordered, gantt, current_time)
