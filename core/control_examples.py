"""
Контрольные примеры - набор тестов с заранее известным (посчитанным вручную)
ответом. Показываются на странице «Тестирование» и проверяются модульными
тестами из папки tests.

Каждый пример хранит входные данные в текстовом виде, ожидаемый ответ
и функцию, которая решает задачу и возвращает ответ в виде строки.
"""

import time

from core.structures.graph import parse_graph
from core.structures.circuit import parse_circuit
from core.structures.horn_formula import parse_horn_formula
from core.structures.cnf_formula import parse_cnf_formula
from core.structures.grammar import parse_grammar_input
from core.text_format import clean_lines, split_parameters, get_int_parameter
from core.p_class.dijkstra import dijkstra, distance_to_text
from core.p_class.kruskal import kruskal
from core.p_class.two_sat import solve_2sat, check_assignment
from core.p_complete.circuit_value import evaluate_circuit
from core.p_complete.horn_sat import solve_horn_sat
from core.p_complete.lfmis import lexicographically_first_mis
from core.p_complete.lex_dfs import lexicographic_dfs
from core.p_complete.max_flow import edmonds_karp
from core.p_complete.cyk import cyk
from core.reductions.reduction_chain import run_horn_chain, run_lfmis_chain, check_reductions_on_random_circuits
from core.analysis.generators import generate_tree_circuit, generate_chain_circuit
from core.parallel.parallel_simulator import simulate


class ControlExample:
    """Один контрольный пример."""

    def __init__(self, problem, description, input_text, expected, solver):
        self.number = 0
        self.problem = problem          # название задачи
        self.description = description  # что проверяется
        self.input_text = input_text    # входные данные
        self.expected = expected        # ожидаемый ответ
        self.solver = solver            # функция: текст -> ответ (строка)
        self.actual = None
        self.passed = None
        self.seconds = 0.0

    def run(self):
        """Решает пример и сравнивает ответ с ожидаемым."""
        start = time.perf_counter()
        try:
            self.actual = self.solver(self.input_text)
        except ValueError as error:
            self.actual = "ошибка: " + str(error)
        self.seconds = time.perf_counter() - start
        self.passed = self.actual == self.expected
        return self.passed


# ----- Функции, решающие задачи и возвращающие ответ строкой -----

def join_numbers(values):
    texts = []
    for value in values:
        texts.append(str(value))
    return ", ".join(texts)


def solve_cvp_text(text):
    return str(evaluate_circuit(parse_circuit(text), False).answer)


def solve_horn_text(text):
    result = solve_horn_sat(parse_horn_formula(text), False)
    if result.answer:
        return "выполнима, модель {" + ", ".join(sorted(result.details["model"])) + "}"
    return "невыполнима"


def solve_lfmis_text(text):
    graph, parameters = parse_graph(text)
    return "{" + join_numbers(lexicographically_first_mis(graph, False).answer) + "}"


def solve_dfs_text(text):
    graph, parameters = parse_graph(text)
    start = get_int_parameter(parameters, "start", 0)
    return join_numbers(lexicographic_dfs(graph, start, False).answer)


def solve_flow_text(text):
    graph, parameters = parse_graph(text, True)
    source = get_int_parameter(parameters, "source", 0)
    sink = get_int_parameter(parameters, "sink", graph.vertex_count - 1)
    return str(edmonds_karp(graph, source, sink, False).answer)


def solve_cyk_text(text):
    grammar, word = parse_grammar_input(text)
    if cyk(grammar, word, False).answer:
        return "принадлежит"
    return "не принадлежит"


def solve_dijkstra_text(text):
    graph, parameters = parse_graph(text)
    start = get_int_parameter(parameters, "start", 0)
    distances = dijkstra(graph, start, False).answer
    texts = []
    for distance in distances:
        texts.append(distance_to_text(distance))
    return ", ".join(texts)


def solve_kruskal_text(text):
    graph, parameters = parse_graph(text)
    result = kruskal(graph, False)
    return "вес " + str(result.answer) + ", рёбер " + str(len(result.details["tree_edges"]))


def solve_2sat_text(text):
    formula = parse_cnf_formula(text)
    result = solve_2sat(formula, False)
    if not result.answer:
        return "невыполнима"
    if check_assignment(formula, result.details["assignment"]):
        return "выполнима (набор проверен)"
    return "выполнима, но набор неверен"


def solve_horn_chain_text(text):
    data = run_horn_chain(parse_circuit(text))
    return ("CVP = " + str(data["original_value"]) + ", MCVP = " + str(data["monotone_value"]) +
            ", HORN-SAT → " + str(data["horn_value"]))


def solve_lfmis_chain_text(text):
    data = run_lfmis_chain(parse_circuit(text))
    return ("CVP = " + str(data["original_value"]) + ", NOR-CVP = " + str(data["nor_value"]) +
            ", LFMIS → " + str(data["lfmis_value"]))


def solve_random_check_text(text):
    lines, parameters = split_parameters(clean_lines(text))
    count = get_int_parameter(parameters, "count", 100)
    inputs = get_int_parameter(parameters, "inputs", 4)
    gates = get_int_parameter(parameters, "gates", 12)
    matches, total = check_reductions_on_random_circuits(count, inputs, gates, 2024)
    return "совпало " + str(matches) + " из " + str(total)


def solve_parallel_text(text):
    lines, parameters = split_parameters(clean_lines(text))
    size = get_int_parameter(parameters, "inputs", 16)
    processors = get_int_parameter(parameters, "processors", 8)
    if parameters.get("circuit", "") == "chain":
        circuit = generate_chain_circuit(size, 1)
    else:
        circuit = generate_tree_circuit(size, 1)
    stats = simulate(circuit, processors)
    return "W = " + str(stats["work"]) + ", D = " + str(stats["depth"]) + ", T_p = " + str(stats["time"])


# ----- Входные данные контрольных примеров -----

CIRCUIT_BASIC = """x1 = 1
x2 = 0
x3 = 1
g1 = AND x1 x2
g2 = NOT g1
g3 = OR g2 x3
g4 = NAND g3 x1
g5 = NOR g4 x2"""

CIRCUIT_XOR = """a = 1
b = 1
na = NOT a
nb = NOT b
t1 = AND a nb
t2 = AND na b
xor = OR t1 t2"""

CIRCUIT_ERROR = """x1 = 1
g1 = AND x1 x9"""

HORN_SAT = """-> a
-> b
a, b -> c
c -> d
d, a -> e
e, f -> g
g ->"""

HORN_UNSAT = """-> rain
rain -> wet
wet -> slippery
rain, cold -> snow
slippery, wet ->"""

HORN_ERROR = """-> a
a -> b c"""

LFMIS_PATH = """0 1
1 2
2 3
3 4
4 5
5 6"""

LFMIS_GRAPH = """0 3
0 4
1 2
1 4
2 5
3 6
4 5
4 7
5 8
6 7
7 8"""

DFS_GRAPH = """start = 0
0 1
0 2
1 3
1 4
2 4
2 5
3 6
4 6
5 7
6 7"""

FLOW_CLRS = """source = 0
sink = 5
0 1 16
0 2 13
1 3 12
2 1 4
2 4 14
3 2 9
3 5 20
4 3 7
4 5 4"""

CYK_BAABA = """S -> A B | B C
A -> B A | a
B -> C C | b
C -> A B | a
word = baaba"""

CYK_ANBN_BAD = """S -> A T | A B
T -> S B
A -> a
B -> b
word = aabbb"""

DIJKSTRA_GRAPH = """start = 0
0 1 7
0 2 9
0 5 14
1 2 10
1 3 15
2 3 11
2 5 2
3 4 6
4 5 9"""

DIJKSTRA_NEGATIVE = """start = 0
0 1 5
1 2 -3"""

KRUSKAL_GRAPH = """0 1 7
0 3 5
1 2 8
1 3 9
1 4 7
2 4 5
3 4 15
3 5 6
4 5 8
4 6 9
5 6 11"""

TWO_SAT_SAT = """a | b
-a | c
-b | -c
c | d
-d | b"""

TWO_SAT_UNSAT = """a | b
a | -b
-a | b
-a | -b"""


def get_control_examples():
    """Список всех контрольных примеров с номерами."""
    examples = [
        ControlExample("CVP", "Схема из 8 гейтов всех типов", CIRCUIT_BASIC, "1", solve_cvp_text),
        ControlExample("CVP", "Исключающее ИЛИ при a = b = 1", CIRCUIT_XOR, "0", solve_cvp_text),
        ControlExample("CVP", "Ссылка на необъявленный гейт", CIRCUIT_ERROR,
                       "ошибка: Гейт 'x9' не объявлен выше", solve_cvp_text),
        ControlExample("HORN-SAT", "Выполнимая формула, вывод по цепочке", HORN_SAT,
                       "выполнима, модель {a, b, c, d, e}", solve_horn_text),
        ControlExample("HORN-SAT", "Невыполнимая формула (выводится цель)", HORN_UNSAT,
                       "невыполнима", solve_horn_text),
        ControlExample("HORN-SAT", "Дизъюнкт с двумя заключениями", HORN_ERROR,
                       "ошибка: В хорновском дизъюнкте не больше одного заключения: a -> b c", solve_horn_text),
        ControlExample("LFMIS", "Путь из 7 вершин", LFMIS_PATH, "{0, 2, 4, 6}", solve_lfmis_text),
        ControlExample("LFMIS", "Граф из 9 вершин", LFMIS_GRAPH, "{0, 1, 5, 6}", solve_lfmis_text),
        ControlExample("Лекс. DFS", "Обход графа из 8 вершин от вершины 0", DFS_GRAPH,
                       "0, 1, 3, 6, 4, 2, 5, 7", solve_dfs_text),
        ControlExample("Макс. поток", "Сеть из учебника Кормена", FLOW_CLRS, "23", solve_flow_text),
        ControlExample("CYK", "Слово baaba выводится из грамматики", CYK_BAABA, "принадлежит", solve_cyk_text),
        ControlExample("CYK", "Слово aabbb не из языка aⁿbⁿ", CYK_ANBN_BAD, "не принадлежит", solve_cyk_text),
        ControlExample("Дейкстра", "Расстояния от вершины 0", DIJKSTRA_GRAPH, "0, 7, 9, 20, 20, 11",
                       solve_dijkstra_text),
        ControlExample("Дейкстра", "Отрицательный вес ребра", DIJKSTRA_NEGATIVE,
                       "ошибка: Алгоритм Дейкстры не работает с отрицательными весами рёбер", solve_dijkstra_text),
        ControlExample("Краскал", "Остовное дерево графа из 7 вершин", KRUSKAL_GRAPH, "вес 39, рёбер 6",
                       solve_kruskal_text),
        ControlExample("2-SAT", "Выполнимая 2-КНФ", TWO_SAT_SAT, "выполнима (набор проверен)", solve_2sat_text),
        ControlExample("2-SAT", "Невыполнимая 2-КНФ (все 4 дизъюнкта)", TWO_SAT_UNSAT, "невыполнима", solve_2sat_text),
        ControlExample("Сведение", "CVP → монотонная CVP → HORN-SAT", CIRCUIT_BASIC,
                       "CVP = 1, MCVP = 1, HORN-SAT → 1", solve_horn_chain_text),
        ControlExample("Сведение", "CVP → NOR-CVP → LFMIS", CIRCUIT_BASIC,
                       "CVP = 1, NOR-CVP = 1, LFMIS → 1", solve_lfmis_chain_text),
        ControlExample("Сведение", "Обе цепочки на 200 случайных схемах", "count = 200\ninputs = 4\ngates = 12",
                       "совпало 200 из 200", solve_random_check_text),
        ControlExample("Параллелизм", "Дерево из 16 входов, 8 процессоров",
                       "circuit = tree\ninputs = 16\nprocessors = 8", "W = 15, D = 4, T_p = 4", solve_parallel_text),
        ControlExample("Параллелизм", "Цепочка из 16 входов, 8 процессоров",
                       "circuit = chain\ninputs = 16\nprocessors = 8", "W = 15, D = 15, T_p = 15", solve_parallel_text),
    ]
    for i in range(len(examples)):
        examples[i].number = i + 1
    return examples
