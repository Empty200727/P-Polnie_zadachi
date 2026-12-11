"""
Замеры времени работы и числа операций алгоритмов.

Каждый алгоритм описывается объектом BenchmarkTask:
  - prepare_function(n, seed) создаёт входные данные размера n;
  - run_function(data) запускает алгоритм и возвращает AlgorithmResult.
"""

import time

from core.analysis import generators
from core.p_class.dijkstra import dijkstra
from core.p_class.kruskal import kruskal
from core.p_class.two_sat import solve_2sat
from core.p_complete.circuit_value import evaluate_circuit
from core.p_complete.horn_sat import solve_horn_sat
from core.p_complete.lfmis import lexicographically_first_mis
from core.p_complete.lex_dfs import lexicographic_dfs
from core.p_complete.max_flow import edmonds_karp
from core.p_complete.cyk import cyk
from core.exponential.sat_brute_force import solve_sat_brute_force


class BenchmarkTask:
    """Описание алгоритма для замеров."""

    def __init__(self, key, name, group, complexity, size_name, sizes, prepare_function, run_function):
        self.key = key                     # короткий идентификатор
        self.name = name                   # название для интерфейса
        self.group = group                 # "P", "P-полная" или "NP-полная"
        self.complexity = complexity       # теоретическая оценка, например "O(V²)"
        self.size_name = size_name         # что означает n
        self.sizes = sizes                 # размеры входа по умолчанию
        self.prepare_function = prepare_function
        self.run_function = run_function


class Measurement:
    """Результат одного замера."""

    def __init__(self, size, seconds, operations):
        self.size = size
        self.seconds = seconds
        self.operations = operations


# ----- Подготовка входных данных -----

def prepare_graph(n, seed):
    return generators.generate_connected_graph(n, 2 * n, 50, seed)


def prepare_network(n, seed):
    return generators.generate_flow_network(n, 30, seed)


def prepare_circuit(n, seed):
    return generators.generate_random_circuit(max(2, n // 10), n, seed)


def prepare_horn(n, seed):
    return generators.generate_horn_formula(max(2, n // 3), n, seed)


def prepare_2sat(n, seed):
    return generators.generate_cnf_formula(n, 2 * n, 2, seed)


def prepare_3sat(n, seed):
    return generators.generate_cnf_formula(n, 4 * n, 3, seed)


def prepare_cyk(n, seed):
    return [generators.make_example_grammar(), generators.generate_word(n, ["a", "b"], seed)]


# ----- Запуск алгоритмов (без записи шагов) -----

def run_dijkstra(graph):
    return dijkstra(graph, 0, False)


def run_kruskal(graph):
    return kruskal(graph, False)


def run_2sat(formula):
    return solve_2sat(formula, False)


def run_cvp(circuit):
    return evaluate_circuit(circuit, False)


def run_horn(formula):
    return solve_horn_sat(formula, False)


def run_lfmis(graph):
    return lexicographically_first_mis(graph, False)


def run_dfs(graph):
    return lexicographic_dfs(graph, 0, False)


def run_max_flow(network):
    return edmonds_karp(network, 0, network.vertex_count - 1, False)


def run_cyk(data):
    return cyk(data[0], data[1], False)


def run_brute_force_sat(formula):
    return solve_sat_brute_force(formula, False)


def get_benchmark_tasks():
    """Список всех алгоритмов, доступных для замеров."""
    tasks = []
    tasks.append(BenchmarkTask("dijkstra", "Дейкстра", "P", "O(V²)", "V - число вершин",
                               [50, 100, 200, 300, 400, 600], prepare_graph, run_dijkstra))
    tasks.append(BenchmarkTask("kruskal", "Краскал", "P", "O(E log E)", "V - число вершин",
                               [200, 500, 1000, 2000, 4000, 8000], prepare_graph, run_kruskal))
    tasks.append(BenchmarkTask("2sat", "2-SAT", "P", "O(n + m)", "n - число переменных",
                               [200, 500, 1000, 2000, 4000, 8000], prepare_2sat, run_2sat))
    tasks.append(BenchmarkTask("cvp", "CVP", "P-полная", "O(n)", "n - число гейтов",
                               [500, 1000, 2000, 4000, 8000, 16000], prepare_circuit, run_cvp))
    tasks.append(BenchmarkTask("horn", "HORN-SAT", "P-полная", "O(N)", "n - число дизъюнктов",
                               [500, 1000, 2000, 4000, 8000, 16000], prepare_horn, run_horn))
    tasks.append(BenchmarkTask("lfmis", "LFMIS", "P-полная", "O(V + E)", "V - число вершин",
                               [500, 1000, 2000, 4000, 8000, 16000], prepare_graph, run_lfmis))
    tasks.append(BenchmarkTask("dfs", "Лекс. DFS", "P-полная", "O(V + E log E)", "V - число вершин",
                               [500, 1000, 2000, 4000, 8000, 16000], prepare_graph, run_dfs))
    tasks.append(BenchmarkTask("flow", "Макс. поток", "P-полная", "O(V³·E) (матрица)", "V - число вершин",
                               [10, 20, 40, 60, 80, 100], prepare_network, run_max_flow))
    tasks.append(BenchmarkTask("cyk", "CYK", "P-полная", "O(n³·|G|)", "n - длина слова",
                               [5, 10, 15, 20, 30, 40], prepare_cyk, run_cyk))
    tasks.append(BenchmarkTask("brute_sat", "SAT перебором", "NP-полная", "O(2ⁿ·m)", "n - число переменных",
                               [4, 6, 8, 10, 12, 14], prepare_3sat, run_brute_force_sat))
    return tasks


def find_task(key):
    for task in get_benchmark_tasks():
        if task.key == key:
            return task
    raise ValueError("Неизвестный алгоритм: " + key)


def measure(task, size, repeats, seed):
    """Замер для одного размера: минимальное время из repeats запусков."""
    data = task.prepare_function(size, seed)
    best_time = -1.0
    operations = 0
    for i in range(repeats):
        start_time = time.perf_counter()
        result = task.run_function(data)
        elapsed = time.perf_counter() - start_time
        if best_time < 0 or elapsed < best_time:
            best_time = elapsed
        operations = result.operations
    return Measurement(size, best_time, operations)


def run_benchmark(task, sizes, repeats, seed):
    """Замеры для всех размеров. Возвращает список объектов Measurement."""
    measurements = []
    for size in sizes:
        measurements.append(measure(task, size, repeats, seed))
    return measurements


def get_sizes(measurements):
    sizes = []
    for measurement in measurements:
        sizes.append(measurement.size)
    return sizes


def get_seconds(measurements):
    values = []
    for measurement in measurements:
        values.append(measurement.seconds)
    return values


def get_operations(measurements):
    values = []
    for measurement in measurements:
        values.append(measurement.operations)
    return values


def format_seconds(seconds):
    """Время в удобных единицах: мкс, мс или с."""
    if seconds < 0.001:
        return str(round(seconds * 1000000, 1)) + " мкс"
    if seconds < 1:
        return str(round(seconds * 1000, 2)) + " мс"
    return str(round(seconds, 3)) + " с"
