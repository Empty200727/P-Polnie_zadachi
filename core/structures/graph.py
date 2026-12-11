"""
Граф, заданный списками смежности.

Текстовый формат графа (одна строка - одно ребро):
    0 1 7        ребро 0 - 1 с весом 7
    1 2          ребро 1 - 2 с весом 1
    5            отдельная вершина 5 (может не иметь рёбер)
    directed = yes   ориентированный граф (по умолчанию - нет)
"""

from core.text_format import clean_lines, split_parameters, get_bool_parameter, parse_int


class Graph:
    """Граф с вершинами 0, 1, ..., n-1."""

    def __init__(self, vertex_count, directed=False):
        self.vertex_count = vertex_count
        self.directed = directed
        # Список рёбер в порядке добавления: (u, v, вес)
        self.edges = []
        # adjacency[u] - список пар (сосед, вес)
        self.adjacency = []
        for i in range(vertex_count):
            self.adjacency.append([])

    def check_vertex(self, vertex):
        if vertex < 0 or vertex >= self.vertex_count:
            raise ValueError("Вершина " + str(vertex) + " не существует (вершины 0.." + str(self.vertex_count - 1) + ")")

    def add_edge(self, u, v, weight=1):
        """Добавляет ребро (дугу, если граф ориентированный)."""
        self.check_vertex(u)
        self.check_vertex(v)
        self.edges.append((u, v, weight))
        self.adjacency[u].append((v, weight))
        if not self.directed:
            self.adjacency[v].append((u, weight))

    def get_neighbors(self, u):
        """Список соседей вершины u (без весов)."""
        neighbors = []
        for pair in self.adjacency[u]:
            neighbors.append(pair[0])
        return neighbors

    def get_sorted_neighbors(self, u):
        """Список соседей вершины u по возрастанию номера, без повторов."""
        neighbors = []
        for pair in self.adjacency[u]:
            if pair[0] not in neighbors:
                neighbors.append(pair[0])
        neighbors.sort()
        return neighbors

    def has_edge(self, u, v):
        for pair in self.adjacency[u]:
            if pair[0] == v:
                return True
        return False

    def get_edge_count(self):
        return len(self.edges)


def parse_graph(text, directed_by_default=False):
    """
    Создаёт граф по тексту. Возвращает пару (граф, параметры),
    где параметры - словарь строк вида 'ключ = значение'.
    """
    lines = clean_lines(text)
    data_lines, parameters = split_parameters(lines)
    directed = get_bool_parameter(parameters, "directed", directed_by_default)

    edge_list = []
    max_vertex = -1
    for line in data_lines:
        tokens = line.replace(",", " ").split()
        if len(tokens) == 1:
            vertex = parse_int(tokens[0], line)
            if vertex > max_vertex:
                max_vertex = vertex
        elif len(tokens) == 2 or len(tokens) == 3:
            u = parse_int(tokens[0], line)
            v = parse_int(tokens[1], line)
            weight = 1
            if len(tokens) == 3:
                weight = parse_int(tokens[2], line)
            if u < 0 or v < 0:
                raise ValueError("Номера вершин должны быть неотрицательными: " + line)
            edge_list.append((u, v, weight))
            if u > max_vertex:
                max_vertex = u
            if v > max_vertex:
                max_vertex = v
        else:
            raise ValueError("Строка ребра должна иметь вид 'u v' или 'u v вес': " + line)

    if max_vertex < 0:
        raise ValueError("Граф пуст: задайте хотя бы одно ребро или вершину")

    graph = Graph(max_vertex + 1, directed)
    for edge in edge_list:
        graph.add_edge(edge[0], edge[1], edge[2])
    return graph, parameters


def graph_to_text(graph, with_weights=True):
    """Переводит граф в текстовый формат."""
    lines = []
    if graph.directed:
        lines.append("directed = yes")
    used = []
    for i in range(graph.vertex_count):
        used.append(False)
    for edge in graph.edges:
        u = edge[0]
        v = edge[1]
        used[u] = True
        used[v] = True
        if with_weights:
            lines.append(str(u) + " " + str(v) + " " + str(edge[2]))
        else:
            lines.append(str(u) + " " + str(v))
    for vertex in range(graph.vertex_count):
        if not used[vertex]:
            lines.append(str(vertex))
    return "\n".join(lines)
