"""
Задача HORN-SAT: выполнима ли хорновская формула.

HORN-SAT P-полна (к ней сводится монотонная задача о значении схемы).

Алгоритм пометок (Доулинг и Галье, 1984) работает за линейное время:
  - для каждого дизъюнкта хранится счётчик ещё не истинных посылок;
  - дизъюнкты со счётчиком 0 кладутся в очередь;
  - для дизъюнкта из очереди его заключение объявляется истинным,
    а счётчики дизъюнктов, где оно встречается в посылке, уменьшаются;
  - если из очереди извлечена цель (дизъюнкт без заключения), формула
    невыполнима; иначе истинные переменные образуют минимальную модель.
"""

from core.result import AlgorithmResult


def solve_horn_sat(formula, record_steps=True):
    result = AlgorithmResult("HORN-SAT (алгоритм пометок)")
    clauses = formula.clauses

    # Для каждой переменной - список дизъюнктов, где она стоит в посылке
    occurrences = {}
    for variable in formula.variables:
        occurrences[variable] = []
    counters = []
    queue = []
    for i in range(len(clauses)):
        counters.append(len(clauses[i].body))
        for variable in clauses[i].body:
            occurrences[variable].append(i)
            result.add_operations(1)
        if counters[i] == 0:
            queue.append(i)

    is_true = {}
    for variable in formula.variables:
        is_true[variable] = False
    true_order = []
    fired = []
    satisfiable = True
    conflict_clause = -1

    if record_steps:
        result.add_step("Начало: все переменные ложны, в очереди " + str(len(queue)) + " факт(ов)",
                        make_state(true_order, fired, -1))

    queue_head = 0
    while queue_head < len(queue):
        clause_index = queue[queue_head]
        queue_head = queue_head + 1
        clause = clauses[clause_index]
        result.add_operations(1)

        if clause.head is None:
            satisfiable = False
            conflict_clause = clause_index
            fired.append(clause_index)
            if record_steps:
                result.add_step("Все посылки цели " + clause.to_implication_text() + " истинны - противоречие, формула невыполнима",
                                make_state(true_order, fired, clause_index))
            break

        fired.append(clause_index)
        if is_true[clause.head]:
            continue
        is_true[clause.head] = True
        true_order.append(clause.head)

        for other_index in occurrences[clause.head]:
            counters[other_index] = counters[other_index] - 1
            result.add_operations(1)
            if counters[other_index] == 0:
                queue.append(other_index)

        if record_steps:
            result.add_step("Дизъюнкт " + clause.to_implication_text() + ": переменная " + clause.head + " становится истинной",
                            make_state(true_order, fired, clause_index))

    if satisfiable and record_steps:
        result.add_step("Очередь пуста - формула выполнима. Минимальная модель: {" + ", ".join(true_order) + "}",
                        make_state(true_order, fired, -1))

    result.answer = satisfiable
    result.details["model"] = true_order
    result.details["fired"] = fired
    result.details["conflict_clause"] = conflict_clause
    return result


def make_state(true_order, fired, current_clause):
    return {
        "true_variables": list(true_order),
        "fired": list(fired),
        "current": current_clause,
    }


def check_model(formula, true_variables):
    """Проверяет, что набор истинных переменных выполняет формулу."""
    for clause in formula.clauses:
        body_true = True
        for variable in clause.body:
            if variable not in true_variables:
                body_true = False
        if body_true:
            if clause.head is None or clause.head not in true_variables:
                return False
    return True
