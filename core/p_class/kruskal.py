"""
Алгоритм Краскала: минимальное остовное дерево (лес) неориентированного графа.

Рёбра перебираются по возрастанию веса; ребро добавляется, если оно
соединяет разные компоненты связности. Компоненты хранятся в системе
непересекающихся множеств (DSU). Сложность - O(E log E).
"""

import math

from core.result import AlgorithmResult


class DisjointSetUnion:
    """Система непересекающихся множеств с эвристиками сжатия путей и рангов."""

    def __init__(self, size):
        self.parent = []
        self.rank = []
        for i in range(size):
            self.parent.append(i)
            self.rank.append(0)
        self.operations = 0

    def find(self, x):
        """Находит представителя множества, содержащего x."""
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
            self.operations = self.operations + 1
        # Сжатие путей: все вершины пути подвешиваем прямо к корню
        while self.parent[x] != root:
            next_vertex = self.parent[x]
            self.parent[x] = root
            x = next_vertex
        return root

    def union(self, a, b):
        """Объединяет множества. Возвращает False, если они уже совпадают."""
        root_a = self.find(a)
        root_b = self.find(b)
        if root_a == root_b:
            return False
        if self.rank[root_a] < self.rank[root_b]:
            self.parent[root_a] = root_b
        elif self.rank[root_a] > self.rank[root_b]:
            self.parent[root_b] = root_a
        else:
            self.parent[root_b] = root_a
            self.rank[root_a] = self.rank[root_a] + 1
        return True


def get_edge_weight(edge):
    """Ключ сортировки рёбер - вес."""
    return edge[2]


def kruskal(graph, record_steps=True):
    if graph.directed:
        raise ValueError("Алгоритм Краскала применяется к неориентированным графам")

    result = AlgorithmResult("Алгоритм Краскала")
    sorted_edges = sorted(graph.edges, key=get_edge_weight)
    edge_count = len(sorted_edges)
    if edge_count > 1:
        # Оценка числа сравнений при сортировке рёбер
        result.add_operations(int(edge_count * math.log2(edge_count)))

    dsu = DisjointSetUnion(graph.vertex_count)
    tree_edges = []
    rejected_edges = []
    total_weight = 0

    if record_steps:
        result.add_step("Рёбра отсортированы по весу, дерево пока пустое",
                        make_state(None, tree_edges, rejected_edges, total_weight))

    for edge in sorted_edges:
        result.add_operations(1)
        u = edge[0]
        v = edge[1]
        if dsu.union(u, v):
            tree_edges.append(edge)
            total_weight = total_weight + edge[2]
            text = "Ребро " + str(u) + "-" + str(v) + " (вес " + str(edge[2]) + ") добавлено в дерево"
        else:
            rejected_edges.append(edge)
            text = "Ребро " + str(u) + "-" + str(v) + " (вес " + str(edge[2]) + ") отброшено: образует цикл"
        if record_steps:
            result.add_step(text, make_state(edge, tree_edges, rejected_edges, total_weight))
        if len(tree_edges) == graph.vertex_count - 1:
            break

    if record_steps:
        result.add_step("Готово: в дереве " + str(len(tree_edges)) + " рёбер, суммарный вес " + str(total_weight),
                        make_state(None, tree_edges, rejected_edges, total_weight))

    result.add_operations(dsu.operations)
    result.answer = total_weight
    result.details["tree_edges"] = tree_edges
    result.details["total_weight"] = total_weight
    result.details["is_spanning_tree"] = len(tree_edges) == graph.vertex_count - 1
    return result


def make_state(current_edge, tree_edges, rejected_edges, total_weight):
    return {
        "current": current_edge,
        "tree": list(tree_edges),
        "rejected": list(rejected_edges),
        "weight": total_weight,
    }
