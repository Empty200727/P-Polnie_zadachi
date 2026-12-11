"""
Расчёт координат для рисования графов и схем.

Все функции возвращают список пар (x, y) - координаты вершин
(или гейтов) в порядке их номеров.
"""

import math


def circle_layout(count):
    """Вершины по окружности по часовой стрелке, начиная сверху."""
    positions = []
    if count == 1:
        positions.append((0.0, 0.0))
        return positions
    for i in range(count):
        angle = math.pi / 2 - 2 * math.pi * i / count
        positions.append((math.cos(angle), math.sin(angle)))
    return positions


def normalize_positions(positions):
    """Масштабирует координаты в квадрат [-1, 1] x [-1, 1]."""
    if len(positions) == 0:
        return positions
    min_x = positions[0][0]
    max_x = positions[0][0]
    min_y = positions[0][1]
    max_y = positions[0][1]
    for point in positions:
        min_x = min(min_x, point[0])
        max_x = max(max_x, point[0])
        min_y = min(min_y, point[1])
        max_y = max(max_y, point[1])
    width = max(max_x - min_x, 0.000001)
    height = max(max_y - min_y, 0.000001)
    scale = 2.0 / max(width, height)
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    result = []
    for point in positions:
        result.append(((point[0] - center_x) * scale, (point[1] - center_y) * scale))
    return result


def spring_layout(count, edges):
    """
    Силовой алгоритм Фрюхтермана - Рейнгольда: рёбра притягивают вершины,
    а все вершины отталкиваются друг от друга. Начальное положение -
    окружность, поэтому результат всегда одинаковый.
    """
    if count <= 2 or count > 150:
        return circle_layout(count)

    xs = []
    ys = []
    start = circle_layout(count)
    for i in range(count):
        # Небольшое смещение, чтобы нарушить симметрию окружности
        shift = 1.0 + ((i * 7) % 5) * 0.06
        xs.append(start[i][0] * shift)
        ys.append(start[i][1] * shift)

    ideal = 2.0 / math.sqrt(count)
    temperature = 0.25
    if count <= 40:
        iterations = 160
    else:
        iterations = 70

    for iteration in range(iterations):
        dx = [0.0] * count
        dy = [0.0] * count
        # Отталкивание всех пар вершин
        for i in range(count):
            for j in range(i + 1, count):
                delta_x = xs[i] - xs[j]
                delta_y = ys[i] - ys[j]
                distance = math.sqrt(delta_x * delta_x + delta_y * delta_y) + 0.01
                force = ideal * ideal / distance
                dx[i] = dx[i] + delta_x / distance * force
                dy[i] = dy[i] + delta_y / distance * force
                dx[j] = dx[j] - delta_x / distance * force
                dy[j] = dy[j] - delta_y / distance * force
        # Притяжение концов рёбер
        for edge in edges:
            u = edge[0]
            v = edge[1]
            if u == v:
                continue
            delta_x = xs[u] - xs[v]
            delta_y = ys[u] - ys[v]
            distance = math.sqrt(delta_x * delta_x + delta_y * delta_y) + 0.01
            force = distance * distance / ideal
            dx[u] = dx[u] - delta_x / distance * force
            dy[u] = dy[u] - delta_y / distance * force
            dx[v] = dx[v] + delta_x / distance * force
            dy[v] = dy[v] + delta_y / distance * force
        # Перемещение с ограничением шага («температурой»)
        for i in range(count):
            length = math.sqrt(dx[i] * dx[i] + dy[i] * dy[i]) + 0.000001
            step = min(length, temperature)
            xs[i] = xs[i] + dx[i] / length * step
            ys[i] = ys[i] + dy[i] / length * step
        temperature = temperature * 0.97

    positions = []
    for i in range(count):
        positions.append((xs[i], ys[i]))
    return normalize_positions(positions)


def spread_values(count, gap):
    """count значений с шагом gap, симметрично относительно нуля."""
    values = []
    for i in range(count):
        values.append((i - (count - 1) / 2.0) * gap)
    return values


def layered_layout(layer_of, edges, count):
    """
    Послойная укладка: x - номер слоя, внутри слоя вершины упорядочены
    по среднему положению их соседей из предыдущих слоёв (меньше пересечений).
    layer_of[i] - номер слоя вершины i.
    """
    layer_count = 0
    for layer in layer_of:
        if layer + 1 > layer_count:
            layer_count = layer + 1

    predecessors = []
    for i in range(count):
        predecessors.append([])
    for edge in edges:
        if layer_of[edge[0]] < layer_of[edge[1]]:
            predecessors[edge[1]].append(edge[0])
        elif layer_of[edge[1]] < layer_of[edge[0]]:
            predecessors[edge[0]].append(edge[1])

    ys = [0.0] * count
    for layer in range(layer_count):
        members = []
        for vertex in range(count):
            if layer_of[vertex] == layer:
                members.append(vertex)
        # Ключ упорядочивания - среднее y предшественников
        keys = []
        for vertex in members:
            if len(predecessors[vertex]) == 0:
                keys.append(-vertex * 0.001)
            else:
                total = 0.0
                for other in predecessors[vertex]:
                    total = total + ys[other]
                keys.append(total / len(predecessors[vertex]) - vertex * 0.000001)
        ordered = sort_by_keys(members, keys)
        values = spread_values(len(ordered), 1.0)
        for i in range(len(ordered)):
            ys[ordered[i]] = -values[i]

    positions = []
    for vertex in range(count):
        positions.append((layer_of[vertex] * 1.0, ys[vertex]))
    return positions


def sort_by_keys(items, keys):
    """Сортирует элементы по убыванию ключей (сортировка вставками)."""
    result_items = list(items)
    result_keys = list(keys)
    for i in range(1, len(result_items)):
        j = i
        while j > 0 and result_keys[j - 1] < result_keys[j]:
            # Меняем местами соседние элементы
            temp_key = result_keys[j - 1]
            result_keys[j - 1] = result_keys[j]
            result_keys[j] = temp_key
            temp_item = result_items[j - 1]
            result_items[j - 1] = result_items[j]
            result_items[j] = temp_item
            j = j - 1
    return result_items


def flow_layout(graph, source, sink):
    """Укладка сети: слои по расстоянию (в рёбрах) от истока, сток - в последнем слое."""
    n = graph.vertex_count
    distance = [-1] * n
    distance[source] = 0
    queue = [source]
    head = 0
    while head < len(queue):
        u = queue[head]
        head = head + 1
        for v in graph.get_neighbors(u):
            if distance[v] == -1:
                distance[v] = distance[u] + 1
                queue.append(v)
    max_distance = 0
    for value in distance:
        if value > max_distance:
            max_distance = value
    for vertex in range(n):
        if distance[vertex] == -1:
            distance[vertex] = max(1, max_distance // 2)
    if sink != source:
        for vertex in range(n):
            if vertex != sink and distance[vertex] >= max_distance:
                distance[vertex] = max(1, max_distance - 1)
        distance[sink] = max_distance
        if max_distance <= 1:
            distance[sink] = 2
    edges = []
    for edge in graph.edges:
        edges.append((edge[0], edge[1]))
    positions = layered_layout(distance, edges, n)
    return normalize_positions(positions)
