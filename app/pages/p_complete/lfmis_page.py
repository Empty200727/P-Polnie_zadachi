"""Страница «Лексикографически первое максимальное независимое множество»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P_COMPLETE, BADGE_COMPLEXITY
from app import theme
from core.structures.graph import parse_graph, graph_to_text
from core.p_complete.lfmis import lexicographically_first_mis
from core.analysis.generators import generate_connected_graph
from visualization.layouts import circle_layout
from visualization.p_complete_scenes import draw_lfmis_step


class LfmisPage(AlgorithmPage):

    def __init__(self, master, app):
        self.graph = None
        self.positions = None
        super().__init__(master, app)

    def get_title(self):
        return "LFMIS"

    def get_subtitle(self):
        return "Лексикографически первое максимальное независимое множество вершин"

    def get_badges(self):
        return [("P-полная", BADGE_P_COMPLETE), ("O(V + E)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "lfmis"

    def get_input_hint(self):
        return "Строка «u v» - неориентированное ребро. Вершины рассматриваются по возрастанию номеров (по часовой стрелке на рисунке)."

    def get_info_text(self):
        return ("Жадный алгоритм берёт вершину, если ни один её сосед ещё не взят. "
                "Какое-нибудь максимальное независимое множество можно найти параллельно "
                "(алгоритм Луби), а лексикографически первое - P-полная задача (Кук, 1985): "
                "решение о каждой вершине зависит от всех предыдущих.")

    def generate_random_text(self, seed):
        graph = generate_connected_graph(9, 5, 1, seed)
        return graph_to_text(graph, False)

    def solve(self, text):
        graph, parameters = parse_graph(text)
        if graph.directed:
            raise ValueError("Для задачи LFMIS граф должен быть неориентированным")
        result = lexicographically_first_mis(graph)
        self.graph = graph
        self.positions = circle_layout(graph.vertex_count)
        return result

    def draw_step(self, axes, palette, step):
        draw_lfmis_step(axes, self.graph, self.positions, step.state, palette)

    def get_stats(self, result):
        chosen = []
        for vertex in result.answer:
            chosen.append(str(vertex))
        text = "{" + ", ".join(chosen) + "}"
        if len(text) > 18:
            text = text[:16] + "…}"
        return [
            ("Размер множества", str(len(result.answer)), theme.SUCCESS),
            ("Множество", text, theme.ACCENT),
            ("Вершин / рёбер", str(self.graph.vertex_count) + " / " + str(self.graph.get_edge_count()), None),
            ("Операций", str(result.operations), None),
        ]
