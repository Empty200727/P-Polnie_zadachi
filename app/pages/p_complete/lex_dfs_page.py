"""Страница «Лексикографически первый обход в глубину»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P_COMPLETE, BADGE_COMPLEXITY
from app import theme
from core.structures.graph import parse_graph, graph_to_text
from core.text_format import get_int_parameter
from core.p_complete.lex_dfs import lexicographic_dfs
from core.analysis.generators import generate_connected_graph
from visualization.layouts import spring_layout
from visualization.graph_drawer import get_edge_pairs
from visualization.p_complete_scenes import draw_dfs_step


class LexDfsPage(AlgorithmPage):

    def __init__(self, master, app):
        self.graph = None
        self.positions = None
        super().__init__(master, app)

    def get_title(self):
        return "Лексикографический DFS"

    def get_subtitle(self):
        return "Обход в глубину, при котором соседи всегда перебираются по возрастанию номеров"

    def get_badges(self):
        return [("P-полная", BADGE_P_COMPLETE), ("O(V + E)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "dfs"

    def get_input_hint(self):
        return "Строка «u v» - ребро. Параметры: start = 0 (начало обхода), directed = yes (ориентированный граф)."

    def get_info_text(self):
        return ("Вопрос «посетит ли такой обход вершину u раньше вершины v» P-полон "
                "(Рейф, 1985). Обход строго последователен: куда идти дальше, "
                "зависит от всего уже пройденного пути. Какое-нибудь дерево обхода в глубину "
                "можно построить рандомизированным параллельным алгоритмом (Аггарвал, Андерсон, 1988).")

    def generate_random_text(self, seed):
        graph = generate_connected_graph(9, 4, 1, seed)
        return "start = 0\n" + graph_to_text(graph, False)

    def solve(self, text):
        graph, parameters = parse_graph(text)
        start = get_int_parameter(parameters, "start", 0)
        result = lexicographic_dfs(graph, start)
        self.graph = graph
        self.positions = spring_layout(graph.vertex_count, get_edge_pairs(graph))
        return result

    def draw_step(self, axes, palette, step):
        draw_dfs_step(axes, self.graph, self.positions, step.state, palette)

    def get_stats(self, result):
        texts = []
        for vertex in result.answer:
            texts.append(str(vertex))
        order_text = ", ".join(texts)
        if len(order_text) > 18:
            order_text = order_text[:17] + "…"
        return [
            ("Порядок обхода", order_text, theme.ACCENT),
            ("Посещено вершин", str(len(result.answer)) + " из " + str(self.graph.vertex_count), theme.SUCCESS),
            ("Рёбер дерева обхода", str(len(result.details["tree_edges"])), None),
            ("Операций", str(result.operations), None),
        ]
