"""
Лексикографически первый обход в глубину (Lexicographically First DFS).

Обход в глубину из вершины start, в котором соседи всегда перебираются
по возрастанию номеров. Результат - порядок посещения вершин.

Задача «посетит ли такой обход вершину u раньше вершины v» P-полна
(Рейф, 1985). Сам обход выполняется за O(V + E) (плюс сортировка соседей).
"""

from core.result import AlgorithmResult


def lexicographic_dfs(graph, start, record_steps=True):
    graph.check_vertex(start)
    result = AlgorithmResult("Лексикографический DFS")
    n = graph.vertex_count

    sorted_neighbors = []
    for vertex in range(n):
        neighbors = graph.get_sorted_neighbors(vertex)
        sorted_neighbors.append(neighbors)
        result.add_operations(len(neighbors))

    visited = []
    next_index = []
    for i in range(n):
        visited.append(False)
        next_index.append(0)
    order = []
    tree_edges = []

    visited[start] = True
    order.append(start)
    stack = [start]
    if record_steps:
        result.add_step("Начинаем обход с вершины " + str(start),
                        make_state(start, stack, order, tree_edges, None))

    while len(stack) > 0:
        vertex = stack[-1]
        result.add_operations(1)
        if next_index[vertex] < len(sorted_neighbors[vertex]):
            neighbor = sorted_neighbors[vertex][next_index[vertex]]
            next_index[vertex] = next_index[vertex] + 1
            if not visited[neighbor]:
                visited[neighbor] = True
                order.append(neighbor)
                tree_edges.append((vertex, neighbor))
                stack.append(neighbor)
                if record_steps:
                    result.add_step("Переход " + str(vertex) + " → " + str(neighbor) + " (наименьший непосещённый сосед)",
                                    make_state(neighbor, stack, order, tree_edges, (vertex, neighbor)))
        else:
            stack.pop()
            if record_steps:
                text = "Все соседи вершины " + str(vertex) + " просмотрены - возврат"
                if len(stack) > 0:
                    text = text + " к вершине " + str(stack[-1])
                current = -1
                if len(stack) > 0:
                    current = stack[-1]
                result.add_step(text, make_state(current, stack, order, tree_edges, None))

    if record_steps:
        texts = []
        for vertex in order:
            texts.append(str(vertex))
        result.add_step("Обход завершён. Порядок посещения: " + ", ".join(texts),
                        make_state(-1, [], order, tree_edges, None))

    result.answer = order
    result.details["order"] = order
    result.details["tree_edges"] = tree_edges
    return result


def make_state(current, stack, order, tree_edges, new_edge):
    return {
        "current": current,
        "stack": list(stack),
        "order": list(order),
        "tree_edges": list(tree_edges),
        "new_edge": new_edge,
    }


def visited_before(order, first, second):
    """Ответ на P-полный вопрос: посещена ли вершина first раньше second."""
    if first not in order:
        return False
    if second not in order:
        return True
    return order.index(first) < order.index(second)
