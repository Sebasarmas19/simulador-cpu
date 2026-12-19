from __future__ import annotations
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Tuple
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from Core.metrics import SystemMetrics, calculate_metrics, recommend_best_algorithm
from Core.process import Process
from Core.scheduler import SimulationResult
from UI.results_display import format_gantt_text, plot_comparison_figure, plot_gantt_figure
from Utils.file_handler import load_processes_from_json, save_processes_to_json
from Utils.process_generator import build_scheduler_suite, parse_process_fields


class SchedulerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Simulador de Planificación de CPU - UCAB")
        self.geometry("1120x760")
        self.processes: List[Process] = []
        self.results_by_algo: Dict[str, Tuple[SimulationResult, SystemMetrics]] = {}
        self._build_ui()
        self._load_default_suite("data/conjunto_1.json")

    def _build_ui(self) -> None:
        top = ttk.LabelFrame(self, text="Panel de Control", padding=8)
        top.pack(fill="x", padx=10, pady=6)
        ttk.Label(top, text="PID:").grid(row=0, column=0, padx=2)
        self.ent_pid = ttk.Entry(top, width=6); self.ent_pid.grid(row=0, column=1, padx=2)
        ttk.Label(top, text="Llegada:").grid(row=0, column=2, padx=2)
        self.ent_arr = ttk.Entry(top, width=6); self.ent_arr.grid(row=0, column=3, padx=2)
        ttk.Label(top, text="Ráfaga:").grid(row=0, column=4, padx=2)
        self.ent_burst = ttk.Entry(top, width=6); self.ent_burst.grid(row=0, column=5, padx=2)
        ttk.Label(top, text="Prioridad:").grid(row=0, column=6, padx=2)
        self.ent_prio = ttk.Entry(top, width=6); self.ent_prio.insert(0, "1"); self.ent_prio.grid(row=0, column=7, padx=2)
        ttk.Button(top, text="Agregar/Actualizar", command=self._add_or_update_process).grid(row=0, column=8, padx=4)
        ttk.Button(top, text="Eliminar", command=self._delete_selected).grid(row=0, column=9, padx=2)
        ttk.Label(top, text="Quantum RR:").grid(row=1, column=0, columnspan=2, sticky="e", pady=6)
        self.ent_quantum = ttk.Entry(top, width=6); self.ent_quantum.insert(0, "2"); self.ent_quantum.grid(row=1, column=2, padx=2)
        self.var_preemptive = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="Prioridades apropiativo", variable=self.var_preemptive).grid(row=1, column=3, columnspan=3, sticky="w")
        ttk.Button(top, text="Cargar JSON", command=self._load_file_dialog).grid(row=1, column=6, padx=2)
        ttk.Button(top, text="Guardar JSON", command=self._save_file_dialog).grid(row=1, column=7, padx=2)
        ttk.Button(top, text="Ejecutar Simulación", command=self._run_simulation).grid(row=1, column=8, columnspan=2, padx=4)

        mid = ttk.PanedWindow(self, orient="horizontal")
        mid.pack(fill="both", expand=True, padx=10, pady=4)
        left = ttk.LabelFrame(mid, text="Procesos", padding=6)
        self.tree_procs = ttk.Treeview(left, columns=("pid", "arr", "burst", "prio"), show="headings", height=8)
        for col, text in [("pid", "PID"), ("arr", "Llegada"), ("burst", "Ráfaga"), ("prio", "Prioridad")]:
            self.tree_procs.heading(col, text=text); self.tree_procs.column(col, width=70, anchor="center")
        self.tree_procs.pack(fill="both", expand=True)
        self.tree_procs.bind("<<TreeviewSelect>>", self._on_select_process)
        mid.add(left, weight=1)

        right = ttk.LabelFrame(mid, text="Comparativa por Algoritmo", padding=6)
        self.tree_comp = ttk.Treeview(right, columns=("algo", "wait", "turn", "resp", "cpu"), show="headings", height=8)
        for col, text in [("algo", "Algoritmo"), ("wait", "Esp. Prom."), ("turn", "Ret. Prom."), ("resp", "Resp. Prom."), ("cpu", "CPU %")]:
            self.tree_comp.heading(col, text=text); self.tree_comp.column(col, width=110, anchor="center")
        self.tree_comp.pack(fill="both", expand=True)
        self.tree_comp.bind("<<TreeviewSelect>>", self._on_select_algorithm)
        mid.add(right, weight=2)

        self.lbl_conclusion = ttk.Label(self, text="", font=("TkDefaultFont", 10, "bold"))
        self.lbl_conclusion.pack(fill="x", padx=12, pady=2)
        self.lbl_gantt_text = ttk.Label(self, text="", font=("TkFixedFont", 9))
        self.lbl_gantt_text.pack(fill="x", padx=12, pady=2)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=6)
        self.tab_gantt = ttk.Frame(self.notebook)
        self.tab_comp = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_gantt, text="Diagrama de Gantt")
        self.notebook.add(self.tab_comp, text="Gráficos Comparativos")

    def _load_default_suite(self, path: str) -> None:
        try:
            self.processes = load_processes_from_json(path)
            self._refresh_proc_tree()
            self._run_simulation()
        except Exception:
            pass

    def _refresh_proc_tree(self) -> None:
        self.tree_procs.delete(*self.tree_procs.get_children())
        for p in self.processes:
            self.tree_procs.insert("", "end", values=(p.pid, p.arrival_time, p.burst_time, p.priority))

    def _on_select_process(self, _event) -> None:
        sel = self.tree_procs.selection()
        if not sel:
            return
        pid, arr, burst, prio = self.tree_procs.item(sel[0], "values")
        for ent, val in [(self.ent_pid, pid), (self.ent_arr, arr), (self.ent_burst, burst), (self.ent_prio, prio)]:
            ent.delete(0, "end"); ent.insert(0, val)

    def _add_or_update_process(self) -> None:
        try:
            proc = parse_process_fields(self.ent_pid.get(), self.ent_arr.get(), self.ent_burst.get(), self.ent_prio.get())
        except ValueError as exc:
            messagebox.showerror("Entrada inválida", str(exc)); return
        for i, existing in enumerate(self.processes):
            if existing.pid == proc.pid:
                self.processes[i] = proc; break
        else:
            self.processes.append(proc)
        self._refresh_proc_tree()

    def _delete_selected(self) -> None:
        sel = self.tree_procs.selection()
        if not sel:
            return
        pid = str(self.tree_procs.item(sel[0], "values")[0])
        self.processes = [p for p in self.processes if p.pid != pid]
        self._refresh_proc_tree()

    def _load_file_dialog(self) -> None:
        path = filedialog.askopenfilename(initialdir="data", filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            self.processes = load_processes_from_json(path)
            self._refresh_proc_tree()
            self._run_simulation()
        except Exception as exc:
            messagebox.showerror("Error al cargar", str(exc))

    def _save_file_dialog(self) -> None:
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if not path:
            return
        try:
            save_processes_to_json(path, self.processes)
            messagebox.showinfo("Guardado", "Procesos exportados correctamente.")
        except Exception as exc:
            messagebox.showerror("Error al guardar", str(exc))

    def _run_simulation(self) -> None:
        if not self.processes:
            messagebox.showwarning("Sin procesos", "Agrega o carga al menos un proceso."); return
        try:
            quantum = int(self.ent_quantum.get())
            if quantum <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Quantum inválido", "El quantum debe ser un entero mayor que 0."); return
        suite = build_scheduler_suite(quantum=quantum, preemptive_priority=self.var_preemptive.get())
        self.results_by_algo.clear()
        metrics_list: List[SystemMetrics] = []
        self.tree_comp.delete(*self.tree_comp.get_children())
        for sched in suite:
            res = sched.run(self.processes)
            m = calculate_metrics(res)
            self.results_by_algo[m.algorithm_name] = (res, m)
            metrics_list.append(m)
            self.tree_comp.insert("", "end", iid=m.algorithm_name, values=(m.algorithm_name, m.avg_waiting, m.avg_turnaround, m.avg_response, m.cpu_utilization))
        self.lbl_conclusion.config(text=recommend_best_algorithm(metrics_list))
        self._render_comparison_plot(metrics_list)
        first_algo = metrics_list[0].algorithm_name
        self.tree_comp.selection_set(first_algo)
        self._render_gantt(self.results_by_algo[first_algo][0])

    def _on_select_algorithm(self, _event) -> None:
        sel = self.tree_comp.selection()
        if not sel:
            return
        self._render_gantt(self.results_by_algo[sel[0]][0])

    def _render_gantt(self, result: SimulationResult) -> None:
        self.lbl_gantt_text.config(text=f"Gantt textual: {format_gantt_text(result)}")
        for w in self.tab_gantt.winfo_children():
            w.destroy()
        canvas = FigureCanvasTkAgg(plot_gantt_figure(result), master=self.tab_gantt)
        canvas.draw(); canvas.get_tk_widget().pack(fill="both", expand=True)

    def _render_comparison_plot(self, metrics_list: List[SystemMetrics]) -> None:
        for w in self.tab_comp.winfo_children():
            w.destroy()
        canvas = FigureCanvasTkAgg(plot_comparison_figure(metrics_list), master=self.tab_comp)
        canvas.draw(); canvas.get_tk_widget().pack(fill="both", expand=True)
