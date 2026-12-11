"""
Алгоритм Дейкстры: кратчайшие пути от вершины start до всех остальных.

Сложность простой реализации (без кучи) - O(V^2): на каждой из V итераций
перебираются все вершины для поиска ближайшей непосещённой.
"""

from core.result import AlgorithmResult

INFINITY = float("inf")


def dijkstra(graph, start, record_steps=True):
    graph.check_vertex(start)
    for edge in graph.edges:
        if edge[2] < 0:
            raise ValueError("Алгоритм Дейкстры не работает с отрицательными весами рёбер")

    result = AlgorithmResult("Алгоритм Дейкстры")
    n = graph.vertex_count
    distances = []
    previous = []
    visited = []
    for i in range(n):
        distances.append(INFINITY)
        previous.append(-1)
        visited.append(False)
    distances[start] = 0

    if record_steps:
        result.add_step("Начало: расстояние до вершины " + str(start) + " равно 0, до остальных - ∞",
                        make_state(-1, visited, distances, previous, []))

    for iteration in range(n):
        # 1. Выбираем непосещённую вершину с наименьшим расстоянием
        current = -1
        for v in range(n):
            result.add_operations(1)
            if not visited[v] and distances[v] != INFINITY:
                if current == -1 or distances[v] < distances[current]:
                    current = v
        if current == -1:
            break
        visited[current] = True

        # 2. Релаксация рёбер, выходящих из выбранной вершины
        relaxed = []
        for pair in graph.adjacency[current]:
            neighbor = pair[0]
            weight = pair[1]
            result.add_operations(1)
            if distances[current] + weight < distances[neighbor]:
                distances[neighbor] = distances[current] + weight
                previous[neighbor] = current
                relaxed.append(neighbor)

        if record_steps:
            text = "Вершина " + str(current) + " (расстояние " + str(distances[current]) + ") зафиксирована"
            if len(relaxed) > 0:
                names = []
                for vertex in relaxed:
                    names.append(str(vertex) + "→" + str(distances[vertex]))
                text = text + "; обновлены: " + ", ".join(names)
            result.add_step(text, make_state(current, visited, distances, previous, relaxed))

    if record_steps:
        parts = []
        for vertex in range(n):
            parts.append("d(" + str(vertex) + ")=" + distance_to_text(distances[vertex]))
        result.add_step("Готово: " + ", ".join(parts), make_state(-1, visited, distances, previous, []))

    result.answer = distances
    result.details["distances"] = distances
    result.details["previous"] = previous
    result.details["start"] = start
    return result


def make_state(current, visited, distances, previous, relaxed):
    """Копия состояния алгоритма для пошаговой визуализации."""
    return {
        "current": current,
        "visited": list(visited),
        "distances": list(distances),
        "previous": list(previous),
        "relaxed": list(relaxed),
    }


def get_path(previous, start, target):
    """Восстанавливает кратчайший путь start -> target по массиву предков."""
    if target != start and previous[target] == -1:
        return []
    path = []
    vertex = target
    while vertex != -1:
        path.append(vertex)
        if vertex == start:
            break
        vertex = previous[vertex]
    path.reverse()
    return path


def get_tree_edges(previous):
    """Рёбра дерева кратчайших путей (предок, вершина)."""
    edges = []
    for vertex in range(len(previous)):
        if previous[vertex] != -1:
            edges.append((previous[vertex], vertex))
    return edges


def distance_to_text(distance):
    if distance == INFINITY:
        return "∞"
    return str(distance)
