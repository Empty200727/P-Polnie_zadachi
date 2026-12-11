"""Страница «Максимальный поток»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P_COMPLETE, BADGE_COMPLEXITY
from app import theme
from core.structures.graph import parse_graph, graph_to_text
from core.text_format import get_int_parameter
from core.p_complete.max_flow import edmonds_karp
from core.analysis.generators import generate_flow_network
from visualization.layouts import flow_layout
from visualization.p_complete_scenes import draw_flow_step


class MaxFlowPage(AlgorithmPage):

    def __init__(self, master, app):
        self.graph = None
        self.positions = None
        self.source = 0
        self.sink = 0
        super().__init__(master, app)

    def get_title(self):
        return "Максимальный поток"

    def get_subtitle(self):
        return "Алгоритм Эдмондса - Карпа: увеличивающие пути, найденные обходом в ширину"

    def get_badges(self):
        return [("P-полная", BADGE_P_COMPLETE), ("O(V·E²)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "max_flow"

    def get_input_hint(self):
        return "Строка «u v c» - дуга u → v с пропускной способностью c. Параметры: source = 0 (исток), sink = 5 (сток)."

    def get_info_text(self):
        return ("Задача «больше ли максимальный поток числа k» P-полна (Голдшлагер, "
                "Шоу, Стейплс, 1982): к ней сводится монотонная CVP. По теореме "
                "Форда - Фалкерсона итоговый поток равен пропускной способности "
                "минимального разреза (красные пунктирные дуги на последнем шаге).")

    def generate_random_text(self, seed):
        network = generate_flow_network(7, 15, seed)
        text = "source = 0\nsink = " + str(network.vertex_count - 1) + "\n"
        return text + graph_to_text(network)

    def solve(self, text):
        graph, parameters = parse_graph(text, True)
        source = get_int_parameter(parameters, "source", 0)
        sink = get_int_parameter(parameters, "sink", graph.vertex_count - 1)
        result = edmonds_karp(graph, source, sink)
        self.graph = graph
        self.source = source
        self.sink = sink
        self.positions = flow_layout(graph, source, sink)
        return result

    def draw_step(self, axes, palette, step):
        draw_flow_step(axes, self.graph, self.positions, step.state, self.source, self.sink, palette)

    def get_stats(self, result):
        return [
            ("Максимальный поток", str(result.answer), theme.SUCCESS),
            ("Увеличивающих путей", str(result.get_step_count() - 2), theme.ACCENT),
            ("Дуг в мин. разрезе", str(len(result.details["cut_edges"])), theme.DANGER),
            ("Операций", str(result.operations), None),
        ]
