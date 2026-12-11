"""
Задача 2-SAT: выполнима ли формула в 2-КНФ (не более двух литералов в дизъюнкте).

В отличие от 3-SAT (NP-полная задача) задача 2-SAT лежит в классе P.
Алгоритм (Аспвалл, Пласс, Тарьян, 1979):
  1. Строится граф импликаций: дизъюнкт (a ∨ b) даёт дуги ¬a → b и ¬b → a.
  2. Находятся компоненты сильной связности (алгоритм Косарайю).
  3. Формула невыполнима, если x и ¬x в одной компоненте.
  4. Иначе x = 1, если компонента x идёт позже компоненты ¬x
     в топологическом порядке.
Сложность - O(n + m), где n - число переменных, m - число дизъюнктов.
"""

from core.result import AlgorithmResult


def literal_to_node(literal):
    """Литерал +i -> вершина 2(i-1), литерал -i -> вершина 2(i-1)+1."""
    if literal > 0:
        return 2 * (literal - 1)
    return 2 * (-literal - 1) + 1


def negate_node(node):
    """Вершина противоположного литерала."""
    if node % 2 == 0:
        return node + 1
    return node - 1


def build_implication_graph(formula):
    """Возвращает (число вершин, список смежности, список дуг)."""
    node_count = 2 * formula.get_variable_count()
    adjacency = []
    for i in range(node_count):
        adjacency.append([])
    arcs = []
    for clause in formula.clauses:
        if len(clause) == 1:
            a = literal_to_node(clause[0])
            b = a
        else:
            a = literal_to_node(clause[0])
            b = literal_to_node(clause[1])
        # (a ∨ b): ¬a -> b и ¬b -> a
        adjacency[negate_node(a)].append(b)
        arcs.append((negate_node(a), b))
        if a != b:
            adjacency[negate_node(b)].append(a)
            arcs.append((negate_node(b), a))
    return node_count, adjacency, arcs


def compute_finish_order(adjacency, node_count, counter):
    """Первый проход Косарайю: порядок выхода из вершин при обходе в глубину."""
    visited = []
    next_index = []
    for i in range(node_count):
        visited.append(False)
        next_index.append(0)
    order = []
    for start in range(node_count):
        if visited[start]:
            continue
        visited[start] = True
        stack = [start]
        while len(stack) > 0:
            v = stack[-1]
            counter[0] = counter[0] + 1
            if next_index[v] < len(adjacency[v]):
                u = adjacency[v][next_index[v]]
                next_index[v] = next_index[v] + 1
                if not visited[u]:
                    visited[u] = True
                    stack.append(u)
            else:
                stack.pop()
                order.append(v)
    return order


def find_components(adjacency, node_count, counter):
    """
    Алгоритм Косарайю. Компоненты нумеруются в топологическом порядке
    графа конденсации: если есть путь из компоненты A в B, то номер A меньше.
    """
    order = compute_finish_order(adjacency, node_count, counter)
    reverse_adjacency = []
    for i in range(node_count):
        reverse_adjacency.append([])
    for v in range(node_count):
        for u in adjacency[v]:
            reverse_adjacency[u].append(v)

    component = []
    for i in range(node_count):
        component.append(-1)
    component_count = 0
    position = len(order) - 1
    while position >= 0:
        start = order[position]
        position = position - 1
        if component[start] != -1:
            continue
        component[start] = component_count
        stack = [start]
        while len(stack) > 0:
            v = stack.pop()
            for u in reverse_adjacency[v]:
                counter[0] = counter[0] + 1
                if component[u] == -1:
                    component[u] = component_count
                    stack.append(u)
        component_count = component_count + 1
    return component, component_count


def solve_2sat(formula, record_steps=True):
    if not formula.is_2cnf():
        raise ValueError("Формула не является 2-КНФ: в каждом дизъюнкте должно быть не больше двух литералов")

    result = AlgorithmResult("2-SAT (граф импликаций)")
    node_count, adjacency, arcs = build_implication_graph(formula)
    result.add_operations(len(arcs))
    if record_steps:
        result.add_step("Построен граф импликаций: " + str(node_count) + " вершин, " + str(len(arcs)) + " дуг",
                        {"phase": "graph", "arcs": arcs, "component": None, "assignment": None, "conflict": -1})

    counter = [0]
    component, component_count = find_components(adjacency, node_count, counter)
    result.add_operations(counter[0])
    if record_steps:
        result.add_step("Найдено компонент сильной связности: " + str(component_count),
                        {"phase": "components", "arcs": arcs, "component": list(component), "assignment": None, "conflict": -1})

    satisfiable = True
    conflict_variable = -1
    assignment = []
    for variable in range(1, formula.get_variable_count() + 1):
        positive = literal_to_node(variable)
        negative = literal_to_node(-variable)
        result.add_operations(1)
        if component[positive] == component[negative]:
            satisfiable = False
            conflict_variable = variable
            break
        if component[positive] > component[negative]:
            assignment.append(1)
        else:
            assignment.append(0)

    if record_steps:
        if satisfiable:
            parts = []
            for i in range(len(assignment)):
                parts.append(formula.get_variable_name(i + 1) + "=" + str(assignment[i]))
            text = "Формула выполнима: " + ", ".join(parts)
        else:
            name = formula.get_variable_name(conflict_variable)
            text = "Формула невыполнима: " + name + " и ¬" + name + " в одной компоненте"
        result.add_step(text, {"phase": "answer", "arcs": arcs, "component": list(component),
                               "assignment": list(assignment), "conflict": conflict_variable})

    result.answer = satisfiable
    result.details["assignment"] = assignment
    result.details["component"] = component
    result.details["arcs"] = arcs
    result.details["conflict_variable"] = conflict_variable
    return result


def node_label(formula, node):
    """Подпись вершины графа импликаций: x или ¬x."""
    variable = node // 2 + 1
    name = formula.get_variable_name(variable)
    if node % 2 == 0:
        return name
    return "¬" + name


def check_assignment(formula, assignment):
    """Проверяет, что набор значений (assignment[i] для переменной i+1) выполняет формулу."""
    for clause in formula.clauses:
        clause_true = False
        for literal in clause:
            if literal > 0 and assignment[literal - 1] == 1:
                clause_true = True
            if literal < 0 and assignment[-literal - 1] == 0:
                clause_true = True
        if not clause_true:
            return False
    return True
