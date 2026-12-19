from typing import List
from Core.process import Process


def parse_process_fields(pid: str, arrival: str, burst: str, priority: str) -> Process:
    try:
        arr_int, burst_int, prio_int = int(arrival), int(burst), int(priority)
    except ValueError as exc:
        raise ValueError("Llegada, ráfaga y prioridad deben ser números enteros.") from exc
    return Process(pid.strip(), arr_int, burst_int, prio_int)


def build_scheduler_suite(quantum: int, preemptive_priority: bool) -> List:
    from Core.algorithms.fcfs import FCFSScheduler
    from Core.algorithms.sjf import SJFScheduler
    from Core.algorithms.round_robin import RoundRobinScheduler
    from Core.algorithms.priority import PriorityScheduler
    return [FCFSScheduler(), SJFScheduler(), RoundRobinScheduler(quantum), PriorityScheduler(preemptive_priority)]
