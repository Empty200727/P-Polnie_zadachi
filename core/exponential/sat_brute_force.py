"""
Решение задачи SAT полным перебором.

Для формулы с n переменными перебираются все 2^n наборов значений.
Задача SAT (и даже 3-SAT) NP-полна, полиномиальный алгоритм для неё
неизвестен. Алгоритм нужен для сравнения: время его работы растёт
экспоненциально, а у алгоритмов для задач из P - полиномиально.
"""

from core.result import AlgorithmResult


def clause_is_true(clause, assignment):
    for literal in clause:
        if literal > 0 and assignment[literal - 1] == 1:
            return True
        if literal < 0 and assignment[-literal - 1] == 0:
            return True
    return False


def next_assignment(assignment):
    """
    Следующий набор значений (как прибавление единицы к двоичному числу).
    Возвращает False, если наборы закончились.
    """
    position = len(assignment) - 1
    while position >= 0:
        if assignment[position] == 0:
            assignment[position] = 1
            return True
        assignment[position] = 0
        position = position - 1
    return False


def solve_sat_brute_force(formula, stop_at_first=False):
    """
    Перебирает все наборы. Если stop_at_first=False, перебор идёт до конца
    (так лучше видно экспоненциальный рост времени).
    """
    result = AlgorithmResult("SAT полным перебором")
    n = formula.get_variable_count()
    assignment = [0] * n
    found = None
    checked = 0
    while True:
        checked = checked + 1
        all_true = True
        for clause in formula.clauses:
            result.add_operations(1)
            if not clause_is_true(clause, assignment):
                all_true = False
                break
        if all_true and found is None:
            found = list(assignment)
            if stop_at_first:
                break
        if not next_assignment(assignment):
            break

    result.answer = found is not None
    result.details["assignment"] = found
    result.details["checked"] = checked
    return result
