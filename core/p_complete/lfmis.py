"""
Лексикографически первое максимальное независимое множество (LFMIS).

Независимое множество - множество вершин, никакие две из которых
не соединены ребром. Жадный алгоритм перебирает вершины 0, 1, 2, ...
и добавляет вершину, если ни один её сосед ещё не добавлен.

Найти какое-нибудь максимальное независимое множество можно параллельно
(алгоритм Луби, класс NC), но найти именно лексикографически первое -
P-полная задача (Кук, 1985). Причина - каждый выбор зависит от всех
предыдущих: в этом и состоит «внутренняя последовательность».
Сложность жадного алгоритма - O(V + E).
"""

from core.result import AlgorithmResult


def lexicographically_first_mis(graph, record_steps=True):
    result = AlgorithmResult("LFMIS (жадный алгоритм)")
    n = graph.vertex_count
    in_set = []
    blocked_by = []
    for i in range(n):
        in_set.append(False)
        blocked_by.append(-1)

    for vertex in range(n):
        can_add = True
        for pair in graph.adjacency[vertex]:
            neighbor = pair[0]
            result.add_operations(1)
            if in_set[neighbor]:
                can_add = False
                blocked_by[vertex] = neighbor
                break
        result.add_operations(1)
        if can_add:
            in_set[vertex] = True
            text = "Вершина " + str(vertex) + " добавлена: ни один сосед не выбран"
        else:
            text = "Вершина " + str(vertex) + " пропущена: её сосед " + str(blocked_by[vertex]) + " уже в множестве"
        if record_steps:
            result.add_step(text, {"current": vertex, "in_set": list(in_set), "blocked_by": list(blocked_by)})

    chosen = []
    for vertex in range(n):
        if in_set[vertex]:
            chosen.append(vertex)
    if record_steps and n > 0:
        texts = []
        for vertex in chosen:
            texts.append(str(vertex))
        result.add_step("Готово: LFMIS = {" + ", ".join(texts) + "}",
                        {"current": n - 1, "in_set": list(in_set), "blocked_by": list(blocked_by)})
    result.answer = chosen
    result.details["in_set"] = in_set
    result.details["blocked_by"] = blocked_by
    return result


def is_independent_set(graph, vertices):
    for edge in graph.edges:
        if edge[0] in vertices and edge[1] in vertices and edge[0] != edge[1]:
            return False
    return True


def is_maximal_independent_set(graph, vertices):
    """Проверяет, что множество независимо и к нему нельзя добавить вершину."""
    if not is_independent_set(graph, vertices):
        return False
    for vertex in range(graph.vertex_count):
        if vertex in vertices:
            continue
        has_chosen_neighbor = False
        for neighbor in graph.get_neighbors(vertex):
            if neighbor in vertices:
                has_chosen_neighbor = True
        if not has_chosen_neighbor:
            return False
    return True
