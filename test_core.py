from Core.process import Process
from Core.algorithms.fcfs import FCFSScheduler
from Core.algorithms.sjf import SJFScheduler
from Core.algorithms.round_robin import RoundRobinScheduler
from Core.algorithms.priority import PriorityScheduler
from Core.metrics import calculate_metrics, recommend_best_algorithm

conjunto_1 = [
    Process("P1", arrival_time=0, burst_time=8, priority=3),
    Process("P2", arrival_time=1, burst_time=4, priority=1),
    Process("P3", arrival_time=2, burst_time=9, priority=4),
    Process("P4", arrival_time=3, burst_time=5, priority=2),
]

all_metrics = []
for sched in [FCFSScheduler(), SJFScheduler(), RoundRobinScheduler(2), PriorityScheduler(False)]:
    res = sched.run(conjunto_1)
    m = calculate_metrics(res)
    all_metrics.append(m)
    print(f"\n=== {m.algorithm_name} ===")
    print("Gantt:", " | ".join(f"{b.pid}[{b.start}-{b.end}]" for b in res.gantt))
    print(f"Avg Turnaround: {m.avg_turnaround} | Avg Waiting: {m.avg_waiting} | CPU: {m.cpu_utilization}%")

print("\n" + recommend_best_algorithm(all_metrics))
