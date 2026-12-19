from __future__ import annotations
from dataclasses import dataclass
from typing import List
from Core.scheduler import SimulationResult


@dataclass
class ProcessMetrics:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int
    start_time: int
    completion_time: int
    turnaround_time: int
    waiting_time: int
    response_time: int


@dataclass
class SystemMetrics:
    algorithm_name: str
    per_process: List[ProcessMetrics]
    avg_turnaround: float
    avg_waiting: float
    avg_response: float
    cpu_utilization: float


def calculate_metrics(result: SimulationResult) -> SystemMetrics:
    per_process: List[ProcessMetrics] = []
    for proc in sorted(result.processes, key=lambda p: p.pid):
        assert proc.start_time is not None and proc.completion_time is not None
        turnaround = proc.completion_time - proc.arrival_time
        waiting = turnaround - proc.burst_time
        response = proc.start_time - proc.arrival_time
        per_process.append(
            ProcessMetrics(
                proc.pid, proc.arrival_time, proc.burst_time, proc.priority,
                proc.start_time, proc.completion_time, turnaround, waiting, response,
            )
        )
    n = len(per_process)
    avg_turnaround = round(sum(m.turnaround_time for m in per_process) / n, 2)
    avg_waiting = round(sum(m.waiting_time for m in per_process) / n, 2)
    avg_response = round(sum(m.response_time for m in per_process) / n, 2)
    busy_time = sum(b.duration for b in result.gantt if b.pid != "IDLE")
    cpu_util = round((busy_time / result.total_time) * 100, 2) if result.total_time > 0 else 0.0
    return SystemMetrics(result.algorithm_name, per_process, avg_turnaround, avg_waiting, avg_response, cpu_util)


def recommend_best_algorithm(metrics_list: List[SystemMetrics]) -> str:
    best = min(metrics_list, key=lambda m: (m.avg_waiting, m.avg_turnaround, -m.cpu_utilization))
    return (
        f"Mejor algoritmo para este conjunto: {best.algorithm_name} "
        f"(Espera promedio: {best.avg_waiting:.2f}, "
        f"Retorno promedio: {best.avg_turnaround:.2f}, "
        f"Uso de CPU: {best.cpu_utilization:.2f}%)."
    )
