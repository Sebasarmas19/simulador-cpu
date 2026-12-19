from __future__ import annotations
import json
from pathlib import Path
from typing import List
from Core.process import Process


def load_processes_from_json(filepath: str | Path) -> List[Process]:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {path}")
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list) or not data:
        raise ValueError("El archivo JSON debe contener una lista no vacía de procesos.")
    processes: List[Process] = []
    seen_pids = set()
    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"Elemento #{idx} inválido.")
        pid = str(item["pid"]).strip()
        if pid in seen_pids:
            raise ValueError(f"ID de proceso duplicado: {pid}")
        seen_pids.add(pid)
        processes.append(
            Process(pid, int(item["arrival_time"]), int(item["burst_time"]), int(item.get("priority", 1)))
        )
    return processes


def save_processes_to_json(filepath: str | Path, processes: List[Process]) -> None:
    path = Path(filepath)
    payload = [
        {"pid": p.pid, "arrival_time": p.arrival_time, "burst_time": p.burst_time, "priority": p.priority}
        for p in processes
    ]
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
