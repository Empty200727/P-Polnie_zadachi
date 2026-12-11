"""Страница «Минимальное остовное дерево (алгоритм Краскала)»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P, BADGE_COMPLEXITY
from app import theme
from core.structures.graph import parse_graph, graph_to_text
from core.p_class.kruskal import kruskal
from core.analysis.generators import generate_connected_graph
from visualization.layouts import spring_layout
from visualization.graph_drawer import get_edge_pairs
from visualization.p_class_scenes import draw_kruskal_step


class KruskalPage(AlgorithmPage):

    def __init__(self, master, app):
        self.graph = None
        self.positions = None
        super().__init__(master, app)

    def get_title(self):
        return "Минимальное остовное дерево"

    def get_subtitle(self):
        return "Алгоритм Краскала: дерево минимального веса, соединяющее все вершины"

    def get_badges(self):
        return [("класс P", BADGE_P), ("O(E log E)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "kruskal"

    def get_input_hint(self):
        return "Строка «u v вес» - неориентированное ребро. Параметры start и directed здесь не используются."

    def get_info_text(self):
        return ("Жадный алгоритм: рёбра просматриваются по возрастанию веса, ребро "
                "берётся, если не образует цикла. Проверка цикла - система "
                "непересекающихся множеств. Время определяет сортировка рёбер: O(E log E).")

    def generate_random_text(self, seed):
        graph = generate_connected_graph(7, 5, 20, seed)
        return graph_to_text(graph)

    def solve(self, text):
        graph, parameters = parse_graph(text)
        if graph.directed:
            raise ValueError("Для алгоритма Краскала граф должен быть неориентированным (уберите directed = yes)")
        result = kruskal(graph)
        self.graph = graph
        self.positions = spring_layout(graph.vertex_count, get_edge_pairs(graph))
        return result

    def draw_step(self, axes, palette, step):
        draw_kruskal_step(axes, self.graph, self.positions, step.state, palette)

    def get_stats(self, result):
        tree_size = len(result.details["tree_edges"])
        if result.details["is_spanning_tree"]:
            kind = "дерево"
            color = theme.SUCCESS
        else:
            kind = "лес"
            color = theme.WARNING
        return [
            ("Вес дерева", str(result.answer), theme.ACCENT),
            ("Рёбер в " + kind + "е", str(tree_size), color),
            ("Вершин / рёбер", str(self.graph.vertex_count) + " / " + str(self.graph.get_edge_count()), None),
            ("Операций", str(result.operations), None),
        ]
