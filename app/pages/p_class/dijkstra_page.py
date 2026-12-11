"""Страница «Кратчайшие пути (алгоритм Дейкстры)»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P, BADGE_COMPLEXITY
from app import theme
from core.structures.graph import parse_graph, graph_to_text
from core.text_format import get_int_parameter
from core.p_class.dijkstra import dijkstra, INFINITY
from core.analysis.generators import generate_connected_graph
from visualization.layouts import spring_layout
from visualization.graph_drawer import get_edge_pairs
from visualization.p_class_scenes import draw_dijkstra_step


class DijkstraPage(AlgorithmPage):

    def __init__(self, master, app):
        self.graph = None
        self.positions = None
        super().__init__(master, app)

    def get_title(self):
        return "Кратчайшие пути"

    def get_subtitle(self):
        return "Алгоритм Дейкстры: расстояния от одной вершины до всех остальных"

    def get_badges(self):
        return [("класс P", BADGE_P), ("O(V²)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "dijkstra"

    def get_input_hint(self):
        return "Строка «u v вес» - ребро. Параметры: start = 0 (начальная вершина), directed = yes (ориентированный граф)."

    def get_info_text(self):
        return ("Классическая задача из P. На каждой итерации выбирается ближайшая "
                "необработанная вершина, и через неё улучшаются расстояния до соседей. "
                "V итераций по O(V) операций дают O(V²). Задача лежит и в NC: "
                "её можно решить параллельно через умножение матриц.")

    def generate_random_text(self, seed):
        graph = generate_connected_graph(7, 4, 15, seed)
        return "start = 0\n" + graph_to_text(graph)

    def solve(self, text):
        graph, parameters = parse_graph(text)
        start = get_int_parameter(parameters, "start", 0)
        result = dijkstra(graph, start)
        self.graph = graph
        self.positions = spring_layout(graph.vertex_count, get_edge_pairs(graph))
        return result

    def draw_step(self, axes, palette, step):
        draw_dijkstra_step(axes, self.graph, self.positions, step.state, palette)

    def get_stats(self, result):
        reachable = 0
        for distance in result.details["distances"]:
            if distance != INFINITY:
                reachable = reachable + 1
        return [
            ("Вершин / рёбер", str(self.graph.vertex_count) + " / " + str(self.graph.get_edge_count()), None),
            ("Достижимо вершин", str(reachable), theme.SUCCESS),
            ("Операций", str(result.operations), theme.ACCENT),
            ("Оценка V²", str(self.graph.vertex_count * self.graph.vertex_count), None),
        ]
