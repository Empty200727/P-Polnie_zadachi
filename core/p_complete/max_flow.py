"""
Задача о максимальном потоке.

Дано: ориентированная сеть с пропускными способностями дуг, исток s и сток t.
Найти: наибольшую величину потока из s в t.

Задача (в форме «верно ли, что поток больше k») P-полна
(Голдшлагер, Шоу и Стейплс, 1982).

Алгоритм Эдмондса - Карпа: пока в остаточной сети есть путь из s в t,
находим кратчайший такой путь обходом в ширину и пускаем по нему
максимально возможный поток. Число итераций - O(V·E).
"""

from core.result import AlgorithmResult


def find_augmenting_path(capacity, flow, source, sink, n, result):
    """Поиск в ширину пути из source в sink в остаточной сети. Возвращает список вершин."""
    parent = []
    for i in range(n):
        parent.append(-1)
    parent[source] = source
    queue = [source]
    head = 0
    while head < len(queue):
        u = queue[head]
        head = head + 1
        for v in range(n):
            result.add_operations(1)
            if parent[v] == -1 and capacity[u][v] - flow[u][v] > 0:
                parent[v] = u
                queue.append(v)
                if v == sink:
                    path = [sink]
                    vertex = sink
                    while vertex != source:
                        vertex = parent[vertex]
                        path.append(vertex)
                    path.reverse()
                    return path
    return []


def find_reachable(capacity, flow, source, n):
    """Вершины, достижимые из истока в остаточной сети (сторона минимального разреза)."""
    reachable = []
    for i in range(n):
        reachable.append(False)
    reachable[source] = True
    stack = [source]
    while len(stack) > 0:
        u = stack.pop()
        for v in range(n):
            if not reachable[v] and capacity[u][v] - flow[u][v] > 0:
                reachable[v] = True
                stack.append(v)
    return reachable


def copy_matrix(matrix):
    copy = []
    for row in matrix:
        copy.append(list(row))
    return copy


def edmonds_karp(graph, source, sink, record_steps=True):
    if not graph.directed:
        raise ValueError("Сеть для задачи о потоке должна быть ориентированной (directed = yes)")
    graph.check_vertex(source)
    graph.check_vertex(sink)
    if source == sink:
        raise ValueError("Исток и сток должны быть разными вершинами")
    for edge in graph.edges:
        if edge[2] < 0:
            raise ValueError("Пропускные способности должны быть неотрицательными")

    result = AlgorithmResult("Максимальный поток (Эдмондс - Карп)")
    n = graph.vertex_count
    capacity = []
    flow = []
    for i in range(n):
        capacity.append([0] * n)
        flow.append([0] * n)
    for edge in graph.edges:
        capacity[edge[0]][edge[1]] = capacity[edge[0]][edge[1]] + edge[2]

    total_flow = 0
    if record_steps:
        result.add_step("Начальный поток равен 0", make_state(flow, [], 0, total_flow, None))

    while True:
        path = find_augmenting_path(capacity, flow, source, sink, n, result)
        if len(path) == 0:
            break
        # Узкое место пути - минимальная остаточная пропускная способность
        bottleneck = -1
        for i in range(len(path) - 1):
            u = path[i]
            v = path[i + 1]
            residual = capacity[u][v] - flow[u][v]
            if bottleneck == -1 or residual < bottleneck:
                bottleneck = residual
        for i in range(len(path) - 1):
            u = path[i]
            v = path[i + 1]
            flow[u][v] = flow[u][v] + bottleneck
            flow[v][u] = flow[v][u] - bottleneck
            result.add_operations(1)
        total_flow = total_flow + bottleneck

        if record_steps:
            path_text = " → ".join(str_list(path))
            result.add_step("Путь " + path_text + ", добавлено " + str(bottleneck) + ", поток = " + str(total_flow),
                            make_state(flow, path, bottleneck, total_flow, None))

    reachable = find_reachable(capacity, flow, source, n)
    cut_edges = []
    for edge in graph.edges:
        if reachable[edge[0]] and not reachable[edge[1]]:
            cut_edges.append((edge[0], edge[1]))
    if record_steps:
        result.add_step("Путей больше нет. Максимальный поток = " + str(total_flow) +
                        ", минимальный разрез из " + str(len(cut_edges)) + " дуг",
                        make_state(flow, [], 0, total_flow, reachable))

    result.answer = total_flow
    result.details["flow"] = flow
    result.details["reachable"] = reachable
    result.details["cut_edges"] = cut_edges
    return result


def str_list(values):
    texts = []
    for value in values:
        texts.append(str(value))
    return texts


def make_state(flow, path, bottleneck, total_flow, reachable):
    reachable_copy = None
    if reachable is not None:
        reachable_copy = list(reachable)
    return {
        "flow": copy_matrix(flow),
        "path": list(path),
        "bottleneck": bottleneck,
        "total": total_flow,
        "reachable": reachable_copy,
    }
