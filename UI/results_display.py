from typing import List
import matplotlib.pyplot as plt
from Core.metrics import SystemMetrics
from Core.scheduler import SimulationResult


def format_gantt_text(result: SimulationResult) -> str:
    return " | ".join(f"{b.pid} [{b.start}-{b.end}]" for b in result.gantt)


def plot_gantt_figure(result: SimulationResult):
    fig, ax = plt.subplots(figsize=(8, 2.6))
    for block in result.gantt:
        color = "#9aa0a6" if block.pid == "IDLE" else None
        ax.barh(0, block.duration, left=block.start, height=0.5, edgecolor="black", color=color)
        ax.text(
            block.start + block.duration / 2, 0, block.pid,
            ha="center", va="center",
            color="white" if block.pid == "IDLE" else "black",
            fontsize=8, fontweight="bold",
        )
    ax.set_yticks([])
    ax.set_xlabel("Tiempo (unidades de CPU)")
    ax.set_title(f"Diagrama de Gantt - {result.algorithm_name}")
    ax.set_xlim(0, max(1, result.total_time))
    fig.tight_layout()
    return fig


def plot_comparison_figure(metrics_list: List[SystemMetrics]):
    labels = [m.algorithm_name for m in metrics_list]
    avg_wait = [m.avg_waiting for m in metrics_list]
    avg_turn = [m.avg_turnaround for m in metrics_list]
    cpu_util = [m.cpu_utilization for m in metrics_list]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 3.4))
    x = range(len(labels))
    width = 0.36
    ax1.bar([i - width / 2 for i in x], avg_wait, width, label="Espera prom.")
    ax1.bar([i + width / 2 for i in x], avg_turn, width, label="Retorno prom.")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, rotation=15, ha="right", fontsize=8)
    ax1.set_ylabel("Unidades de tiempo")
    ax1.set_title("Espera vs Retorno Promedio")
    ax1.legend(fontsize=8)
    ax2.bar(list(x), cpu_util, width=0.5)
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(labels, rotation=15, ha="right", fontsize=8)
    ax2.set_ylabel("Porcentaje (%)")
    ax2.set_ylim(0, 105)
    ax2.set_title("Utilización de CPU")
    fig.tight_layout()
    return fig
