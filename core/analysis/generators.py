"""
Генераторы случайных входных данных для всех задач проекта.

Все функции принимают seed - начальное значение генератора случайных
чисел, поэтому при одинаковом seed получаются одинаковые данные.
"""

import random

from core.structures.graph import Graph
from core.structures.circuit import Circuit, GATE_AND, GATE_OR, GATE_NOT, GATE_NOR, GATE_NAND
from core.structures.horn_formula import HornFormula
from core.structures.cnf_formula import CnfFormula
from core.structures.grammar import Grammar


def generate_connected_graph(vertex_count, extra_edges, max_weight, seed):
    """Связный неориентированный граф: случайное дерево плюс дополнительные рёбра."""
    rng = random.Random(seed)
    graph = Graph(vertex_count, False)
    used = set()
    for vertex in range(1, vertex_count):
        parent = rng.randint(0, vertex - 1)
        graph.add_edge(parent, vertex, rng.randint(1, max_weight))
        used.add((parent, vertex))
    attempts = 0
    added = 0
    while added < extra_edges and attempts < extra_edges * 20:
        attempts = attempts + 1
        u = rng.randint(0, vertex_count - 1)
        v = rng.randint(0, vertex_count - 1)
        if u == v:
            continue
        if u > v:
            temp = u
            u = v
            v = temp
        if (u, v) in used:
            continue
        used.add((u, v))
        graph.add_edge(u, v, rng.randint(1, max_weight))
        added = added + 1
    return graph


def generate_flow_network(vertex_count, max_capacity, seed):
    """
    Ориентированная сеть без циклов: исток 0, сток vertex_count-1.
    Дуги u -> u+1 есть всегда (сток достижим), остальные дуги u -> v (u < v)
    добавляются с вероятностью 1/4.
    """
    rng = random.Random(seed)
    graph = Graph(vertex_count, True)
    for u in range(vertex_count - 1):
        for v in range(u + 1, vertex_count):
            if v == u + 1 or rng.randint(1, 4) == 1:
                graph.add_edge(u, v, rng.randint(1, max_capacity))
    return graph


def generate_random_circuit(input_count, gate_count, seed):
    """Случайная схема из гейтов AND, OR, NOT, NOR, NAND."""
    rng = random.Random(seed)
    circuit = Circuit()
    for i in range(input_count):
        circuit.add_input("x" + str(i + 1), rng.randint(0, 1))
    gate_types = [GATE_AND, GATE_OR, GATE_AND, GATE_OR, GATE_NOT, GATE_NOR, GATE_NAND]
    for i in range(gate_count):
        size = circuit.get_size()
        gate_type = gate_types[rng.randint(0, len(gate_types) - 1)]
        # Чаще берём недавние гейты, чтобы схема получалась «глубокой»
        lowest = max(0, size - 6)
        a = rng.randint(lowest, size - 1)
        name = "g" + str(i + 1)
        if gate_type == GATE_NOT:
            circuit.add_gate(name, gate_type, [a])
        else:
            b = rng.randint(0, size - 1)
            while b == a and size > 1:
                b = rng.randint(0, size - 1)
            circuit.add_gate(name, gate_type, [a, b])
    return circuit


def generate_tree_circuit(input_count, seed):
    """
    Сбалансированное дерево из гейтов AND и OR: глубина ⌈log2 n⌉.
    Такие схемы хорошо распараллеливаются (типичный пример задачи из NC).
    """
    rng = random.Random(seed)
    circuit = Circuit()
    current = []
    for i in range(input_count):
        current.append(circuit.add_input("x" + str(i + 1), rng.randint(0, 1)))
    level = 1
    number = 1
    while len(current) > 1:
        next_level = []
        position = 0
        while position + 1 < len(current):
            if level % 2 == 1:
                gate_type = GATE_OR
            else:
                gate_type = GATE_AND
            index = circuit.add_gate("g" + str(number), gate_type, [current[position], current[position + 1]])
            number = number + 1
            next_level.append(index)
            position = position + 2
        if position < len(current):
            next_level.append(current[position])
        current = next_level
        level = level + 1
    return circuit


def generate_chain_circuit(input_count, seed):
    """
    Цепочка: g1 = x1 ∘ x2, g2 = g1 ∘ x3, ... - глубина n-1.
    Каждый гейт ждёт результат предыдущего, поэтому параллелизма нет.
    """
    rng = random.Random(seed)
    circuit = Circuit()
    inputs = []
    for i in range(input_count):
        inputs.append(circuit.add_input("x" + str(i + 1), rng.randint(0, 1)))
    previous = inputs[0]
    for i in range(1, input_count):
        if i % 2 == 1:
            gate_type = GATE_OR
        else:
            gate_type = GATE_AND
        previous = circuit.add_gate("g" + str(i), gate_type, [previous, inputs[i]])
    return circuit


def generate_horn_formula(variable_count, clause_count, seed):
    """Случайная хорновская формула с несколькими фактами и целями."""
    rng = random.Random(seed)
    formula = HornFormula()
    names = []
    for i in range(variable_count):
        names.append("p" + str(i + 1))
    fact_count = max(1, clause_count // 6)
    for i in range(fact_count):
        formula.add_clause([], names[rng.randint(0, variable_count - 1)])
    for i in range(clause_count - fact_count):
        body_size = rng.randint(1, 3)
        body = []
        for k in range(body_size):
            body.append(names[rng.randint(0, variable_count - 1)])
        if rng.randint(1, 10) == 1:
            head = None
        else:
            head = names[rng.randint(0, variable_count - 1)]
        formula.add_clause(body, head)
    return formula


def generate_cnf_formula(variable_count, clause_count, clause_size, seed):
    """Случайная КНФ с дизъюнктами из clause_size литералов."""
    rng = random.Random(seed)
    formula = CnfFormula()
    for i in range(variable_count):
        formula.get_variable_number("x" + str(i + 1))
    for i in range(clause_count):
        clause = []
        while len(clause) < clause_size:
            variable = rng.randint(1, variable_count)
            if variable in clause or -variable in clause:
                if variable_count < clause_size:
                    break
                continue
            if rng.randint(0, 1) == 0:
                clause.append(variable)
            else:
                clause.append(-variable)
        formula.add_clause(clause)
    return formula


def make_example_grammar():
    """Грамматика из классического примера к алгоритму CYK."""
    grammar = Grammar()
    grammar.add_binary_rule("S", "A", "B")
    grammar.add_binary_rule("S", "B", "C")
    grammar.add_binary_rule("A", "B", "A")
    grammar.add_terminal_rule("A", "a")
    grammar.add_binary_rule("B", "C", "C")
    grammar.add_terminal_rule("B", "b")
    grammar.add_binary_rule("C", "A", "B")
    grammar.add_terminal_rule("C", "a")
    return grammar


def generate_word(length, alphabet, seed):
    """Случайное слово заданной длины из символов alphabet."""
    rng = random.Random(seed)
    word = []
    for i in range(length):
        word.append(alphabet[rng.randint(0, len(alphabet) - 1)])
    return word
